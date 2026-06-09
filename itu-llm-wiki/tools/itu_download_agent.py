#!/usr/bin/env python3
"""
发现并下载 ITU 网页中链接的公开文件。

本脚本设计为 agent 可调用的确定性工具：agent 选择 seed 页面，
脚本负责 robots.txt 检查、域名 allow-list、文件发现、下载、
哈希计算和 manifest 生成。
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import mimetypes
import os
import re
import sys
import time
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterable
from urllib import robotparser
from urllib.error import HTTPError, URLError
from urllib.parse import urldefrag, urljoin, urlparse, unquote
from urllib.request import Request, urlopen


USER_AGENT = "itu-llm-wiki/0.1 (+local research agent; contact: user-run)"
DOWNLOAD_EXTENSIONS = {
    ".pdf",
    ".zip",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".csv",
    ".txt",
    ".xml",
    ".json",
    ".mdb",
    ".accdb",
}
DOWNLOAD_CONTENT_TYPES = {
    "application/pdf",
    "application/zip",
    "application/msword",
    "application/vnd.ms-excel",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "text/csv",
    "text/plain",
    "application/xml",
    "text/xml",
    "application/json",
}


@dataclass(frozen=True)
class Link:
    href: str
    text: str


class LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[Link] = []
        self._active_href: str | None = None
        self._active_text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "a":
            return
        for key, value in attrs:
            if key.lower() == "href" and value:
                self._active_href = value
                self._active_text = []

    def handle_data(self, data: str) -> None:
        if self._active_href is not None:
            self._active_text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "a" and self._active_href is not None:
            text = " ".join(part.strip() for part in self._active_text if part.strip())
            self.links.append(Link(href=self._active_href, text=text))
            self._active_href = None
            self._active_text = []


@dataclass(frozen=True)
class Seed:
    id: str
    title: str
    url: str
    tags: list[str]


@dataclass
class DiscoveredFile:
    url: str
    source_page: str
    depth: int
    source_link_text: str = ""


def load_config(path: Path) -> tuple[list[str], int, Path, list[Seed]]:
    with path.open("r", encoding="utf-8") as handle:
        raw = json.load(handle)
    seeds = [
        Seed(
            id=item["id"],
            title=item.get("title", item["id"]),
            url=item["url"],
            tags=item.get("tags", []),
        )
        for item in raw.get("seeds", [])
    ]
    return (
        raw.get("allowed_domains", ["www.itu.int", "itu.int"]),
        int(raw.get("default_depth", 1)),
        Path(raw.get("default_output_dir", "downloads/itu")),
        seeds,
    )


def request(url: str, method: str = "GET") -> Request:
    return Request(url, method=method, headers={"User-Agent": USER_AGENT})


def normalize_url(base_url: str, href: str) -> str | None:
    if href.startswith(("mailto:", "tel:", "javascript:")):
        return None
    absolute = urljoin(base_url, href)
    clean, _fragment = urldefrag(absolute)
    parsed = urlparse(clean)
    if parsed.scheme not in {"http", "https"}:
        return None
    return clean


def is_allowed_domain(url: str, allowed_domains: Iterable[str]) -> bool:
    host = urlparse(url).netloc.lower()
    allowed = {domain.lower() for domain in allowed_domains}
    return host in allowed or any(host.endswith("." + domain) for domain in allowed)


def file_extension(url: str) -> str:
    path = unquote(urlparse(url).path)
    return Path(path).suffix.lower()


def looks_like_download(url: str) -> bool:
    return file_extension(url) in DOWNLOAD_EXTENSIONS


def looks_like_html_page(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.netloc.lower().endswith("itu.int") and parsed.path.startswith(("/rec/", "/pub/")):
        return True
    ext = file_extension(url)
    return ext in {"", ".aspx", ".html", ".htm"}


def normalize_for_match(value: str) -> str:
    return re.sub(r"\s+", " ", value.casefold())


def matches_keywords(values: Iterable[str], keywords: list[str]) -> bool:
    if not keywords:
        return True
    normalized_values = [normalize_for_match(value) for value in values if value]
    normalized_keywords = [normalize_for_match(keyword) for keyword in keywords]
    return any(
        keyword in value
        for keyword in normalized_keywords
        for value in normalized_values
    )


def matches_url_prefix(url: str, prefixes: list[str]) -> bool:
    if not prefixes:
        return True
    return any(url.startswith(prefix) for prefix in prefixes)


def matches_exclude_pattern(url: str, patterns: list[str]) -> bool:
    return any(re.search(pattern, url) for pattern in patterns)


def is_in_scope(
    url: str,
    allowed_domains: Iterable[str],
    include_url_prefixes: list[str],
    exclude_url_patterns: list[str],
) -> bool:
    return (
        is_allowed_domain(url, allowed_domains)
        and matches_url_prefix(url, include_url_prefixes)
        and not matches_exclude_pattern(url, exclude_url_patterns)
    )


def fetch_html(url: str, timeout: int) -> str:
    with urlopen(request(url), timeout=timeout) as response:
        content_type = response.headers.get_content_type()
        if content_type not in {"text/html", "application/xhtml+xml"}:
            return ""
        charset = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(charset, errors="replace")


def head_content_type(url: str, timeout: int) -> str:
    try:
        with urlopen(request(url, method="HEAD"), timeout=timeout) as response:
            return response.headers.get_content_type()
    except (HTTPError, URLError, TimeoutError):
        return ""


def can_fetch(url: str, parsers: dict[str, robotparser.RobotFileParser], timeout: int) -> bool:
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    parser = parsers.get(robots_url)
    if parser is None:
        parser = robotparser.RobotFileParser()
        parser.set_url(robots_url)
        try:
            with urlopen(request(robots_url), timeout=timeout) as response:
                lines = response.read().decode("utf-8", errors="replace").splitlines()
            parser.parse(lines)
        except (HTTPError, URLError, TimeoutError):
            return False
        parsers[robots_url] = parser
    return parser.can_fetch(USER_AGENT, url)


def discover_files(
    seeds: list[Seed],
    allowed_domains: list[str],
    max_depth: int,
    timeout: int,
    respect_robots: bool,
    max_pages: int,
    max_files: int | None,
    delay_seconds: float,
    probe_content_type: bool,
    follow_keywords: list[str],
    include_url_prefixes: list[str],
    exclude_url_patterns: list[str],
    trace_pages: bool,
) -> list[DiscoveredFile]:
    robots: dict[str, robotparser.RobotFileParser] = {}
    files: dict[str, DiscoveredFile] = {}
    visited_pages: set[str] = set()
    queued_pages: set[str] = set()
    queue: list[tuple[str, str, int]] = [
        (seed.url, seed.url, 0) for seed in seeds
    ]
    queued_pages.update(seed.url for seed in seeds)

    while queue and len(visited_pages) < max_pages:
        page_url, source_page, depth = queue.pop(0)
        if page_url in visited_pages:
            continue
        if not is_in_scope(page_url, allowed_domains, include_url_prefixes, exclude_url_patterns):
            continue
        if respect_robots and not can_fetch(page_url, robots, timeout):
            print(f"skip robots: {page_url}", file=sys.stderr)
            continue

        visited_pages.add(page_url)
        if trace_pages:
            print(f"visited page: {page_url}", file=sys.stderr)
        try:
            html = fetch_html(page_url, timeout)
        except (HTTPError, URLError, TimeoutError) as exc:
            print(f"skip fetch error: {page_url} ({exc})", file=sys.stderr)
            continue

        parser = LinkParser()
        parser.feed(html)
        for parsed_link in parser.links:
            link_url = normalize_url(page_url, parsed_link.href)
            if not link_url or not is_in_scope(link_url, allowed_domains, include_url_prefixes, exclude_url_patterns):
                continue

            candidate_values = [link_url, parsed_link.text, page_url]
            if looks_like_download(link_url):
                if matches_keywords(candidate_values, follow_keywords):
                    files.setdefault(
                        link_url,
                        DiscoveredFile(link_url, page_url, depth, parsed_link.text),
                    )
                    if max_files is not None and len(files) >= max_files:
                        return sorted(files.values(), key=lambda item: item.url)
                continue

            if (
                depth < max_depth
                and looks_like_html_page(link_url)
                and matches_keywords([link_url, parsed_link.text], follow_keywords)
                and link_url not in queued_pages
            ):
                queue.append((link_url, page_url, depth + 1))
                queued_pages.add(link_url)
                continue

            if probe_content_type:
                content_type = head_content_type(link_url, timeout)
                if content_type in DOWNLOAD_CONTENT_TYPES and matches_keywords(candidate_values, follow_keywords):
                    files.setdefault(
                        link_url,
                        DiscoveredFile(link_url, page_url, depth, parsed_link.text),
                    )
                    if max_files is not None and len(files) >= max_files:
                        return sorted(files.values(), key=lambda item: item.url)

        time.sleep(delay_seconds)

    return sorted(files.values(), key=lambda item: item.url)


def safe_filename(url: str, fallback_index: int) -> str:
    parsed = urlparse(url)
    basename = Path(unquote(parsed.path)).name
    if not basename:
        basename = f"download-{fallback_index}"
    basename = re.sub(r"[^A-Za-z0-9._-]+", "-", basename).strip(".-")
    if not Path(basename).suffix:
        guessed = mimetypes.guess_extension(parsed.path) or ""
        basename = f"{basename}{guessed}"
    return basename or f"download-{fallback_index}"


def unique_path(directory: Path, filename: str) -> Path:
    candidate = directory / filename
    if not candidate.exists():
        return candidate
    stem = candidate.stem
    suffix = candidate.suffix
    index = 2
    while True:
        candidate = directory / f"{stem}-{index}{suffix}"
        if not candidate.exists():
            return candidate
        index += 1


def download_file(url: str, target: Path, timeout: int) -> tuple[int, str, str]:
    hasher = hashlib.sha256()
    total = 0
    with urlopen(request(url), timeout=timeout) as response:
        content_type = response.headers.get_content_type()
        with target.open("wb") as handle:
            while True:
                chunk = response.read(1024 * 256)
                if not chunk:
                    break
                handle.write(chunk)
                hasher.update(chunk)
                total += len(chunk)
    return total, hasher.hexdigest(), content_type


def write_manifest_entry(manifest_path: Path, entry: dict[str, object]) -> None:
    with manifest_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")


def select_seeds(all_seeds: list[Seed], names: list[str]) -> list[Seed]:
    if not names:
        return all_seeds
    by_id = {seed.id: seed for seed in all_seeds}
    missing = [name for name in names if name not in by_id]
    if missing:
        raise SystemExit(f"Unknown seed id(s): {', '.join(missing)}")
    return [by_id[name] for name in names]


def ad_hoc_seeds(urls: list[str]) -> list[Seed]:
    seeds = []
    for index, url in enumerate(urls, start=1):
        seeds.append(
            Seed(
                id=f"ad-hoc-{index}",
                title=url,
                url=url,
                tags=[],
            )
        )
    return seeds


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("tools/itu_sources.json"))
    parser.add_argument("--seed", action="append", default=[], help="配置文件中的 seed id；可重复传入。")
    parser.add_argument("--url", action="append", default=[], help="临时官方 seed URL；可重复传入。")
    parser.add_argument("--depth", type=int, default=None, help="从 seed 页面开始跟进 HTML 链接的深度。")
    parser.add_argument("--out", type=Path, default=None, help="下载根目录。")
    parser.add_argument("--timeout", type=int, default=30)
    parser.add_argument("--max-pages", type=int, default=50)
    parser.add_argument("--max-files", type=int, default=None)
    parser.add_argument("--delay", type=float, default=0.5, help="HTML 页面请求之间的延迟秒数。")
    parser.add_argument("--dry-run", action="store_true", help="只列出发现的文件，不下载。")
    parser.add_argument("--ignore-robots", action="store_true", help="关闭 robots.txt 检查。")
    parser.add_argument(
        "--probe-content-type",
        action="store_true",
        help="使用 HEAD 请求识别没有已知文件扩展名的可下载 URL。",
    )
    parser.add_argument(
        "--follow-keyword",
        action="append",
        default=[],
        help="只跟进或收集 URL、链接文本或来源页匹配该关键词的链接；可重复传入。",
    )
    parser.add_argument(
        "--include-url-prefix",
        action="append",
        default=[],
        help="只 crawl/download 以该前缀开头的 URL；可重复传入。",
    )
    parser.add_argument(
        "--exclude-url-pattern",
        action="append",
        default=[],
        help="跳过匹配该 Python 正则表达式的 URL；可重复传入。",
    )
    parser.add_argument(
        "--trace-pages",
        action="store_true",
        help="将每个访问过的 HTML 页面打印到 stderr，便于审计 crawl 范围。",
    )
    args = parser.parse_args()

    allowed_domains, default_depth, default_out, all_seeds = load_config(args.config)
    seeds = select_seeds(all_seeds, args.seed) if args.seed else []
    seeds.extend(ad_hoc_seeds(args.url))
    if not seeds:
        seeds = all_seeds
    depth = default_depth if args.depth is None else args.depth
    out_root = args.out or default_out

    discovered = discover_files(
        seeds=seeds,
        allowed_domains=allowed_domains,
        max_depth=depth,
        timeout=args.timeout,
        respect_robots=not args.ignore_robots,
        max_pages=args.max_pages,
        max_files=args.max_files,
        delay_seconds=args.delay,
        probe_content_type=args.probe_content_type,
        follow_keywords=args.follow_keyword,
        include_url_prefixes=args.include_url_prefix,
        exclude_url_patterns=args.exclude_url_pattern,
        trace_pages=args.trace_pages,
    )

    if args.dry_run:
        for item in discovered:
            print(json.dumps(item.__dict__, ensure_ascii=False, sort_keys=True))
        return 0

    run_date = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = out_root / run_date
    run_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = run_dir / "manifest.jsonl"

    for index, item in enumerate(discovered, start=1):
        filename = safe_filename(item.url, index)
        target = unique_path(run_dir, filename)
        entry: dict[str, object] = {
            "url": item.url,
            "source_page": item.source_page,
            "source_link_text": item.source_link_text,
            "discovered_depth": item.depth,
            "downloaded_at": run_date,
            "path": os.fspath(target),
            "status": "pending",
        }
        try:
            size, sha256, content_type = download_file(item.url, target, args.timeout)
            entry.update(
                {
                    "status": "downloaded",
                    "size_bytes": size,
                    "sha256": sha256,
                    "content_type": content_type,
                }
            )
            print(f"downloaded {target}")
        except (HTTPError, URLError, TimeoutError) as exc:
            entry.update({"status": "error", "error": str(exc)})
            print(f"error {item.url}: {exc}", file=sys.stderr)
        write_manifest_entry(manifest_path, entry)

    print(f"manifest: {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
