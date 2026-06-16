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
import http.client
import json
import mimetypes
import os
import re
import socket
import sys
import time
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterable
from urllib import robotparser
from urllib.error import HTTPError, URLError
from urllib.parse import urldefrag, urljoin, urlparse, unquote, quote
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
WORD_EXTENSIONS = {".doc", ".docx", ".rtf"}
WORD_FORMAT_CODES = {"MSW", "DOC", "DOCX", "WORD"}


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
    enabled_by_default: bool = True
    default_depth: int | None = None
    max_pages: int | None = None
    max_files: int | None = None
    follow_keywords: list[str] | None = None
    include_url_prefixes: list[str] | None = None
    exclude_url_patterns: list[str] | None = None
    include_file_patterns: list[str] | None = None
    exclude_file_patterns: list[str] | None = None
    language_codes: list[str] | None = None
    keep_unlabeled_files: bool = False
    prefer_word_over_pdf: bool = False


@dataclass
class DiscoveredFile:
    url: str
    source_page: str
    depth: int
    source_link_text: str = ""


@dataclass(frozen=True)
class PublicationFileInfo:
    document_key: str
    format_code: str
    language_code: str
    extension: str


def load_config(path: Path) -> tuple[list[str], int, Path, list[Seed]]:
    with path.open("r", encoding="utf-8") as handle:
        raw = json.load(handle)
    seeds = [
        Seed(
            id=item["id"],
            title=item.get("title", item["id"]),
            url=item["url"],
            tags=item.get("tags", []),
            enabled_by_default=bool(item.get("enabled_by_default", True)),
            default_depth=item.get("default_depth"),
            max_pages=item.get("max_pages"),
            max_files=item.get("max_files"),
            follow_keywords=item.get("follow_keywords", []),
            include_url_prefixes=item.get("include_url_prefixes", []),
            exclude_url_patterns=item.get("exclude_url_patterns", []),
            include_file_patterns=item.get("include_file_patterns", []),
            exclude_file_patterns=item.get("exclude_file_patterns", []),
            language_codes=item.get("language_codes", []),
            keep_unlabeled_files=bool(item.get("keep_unlabeled_files", False)),
            prefer_word_over_pdf=bool(item.get("prefer_word_over_pdf", False)),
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
    return Request(url.strip(), method=method, headers={"User-Agent": USER_AGENT})


def normalize_url(base_url: str, href: str) -> str | None:
    href = href.strip()
    if not href:
        return None
    if href.startswith(("mailto:", "tel:", "javascript:")):
        return None
    absolute = urljoin(base_url, href)
    clean, _fragment = urldefrag(absolute.strip())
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


def hub_publication_pub_link(url: str) -> Link | None:
    """把 ITU Hub 出版物详情页映射到旧版 /pub/ 详情页。

    ITU Hub 上的下载按钮经常藏在表单或验证码后面，但同一出版物编号
    通常仍有 /pub/<编号> 页面，并在该页面公开 dms_pub 文件链接。
    """
    parsed = urlparse(url)
    if parsed.netloc.lower() not in {"www.itu.int", "itu.int"}:
        return None
    match = re.match(r"^/hub/publication/(?P<slug>[^/?#]+)/?$", parsed.path)
    if not match:
        return None

    publication_id = unquote(match.group("slug")).upper()
    if not re.match(r"^[A-Z]-[A-Z0-9][A-Z0-9._-]*-\d{4}(?:[._-][A-Z0-9]+)*$", publication_id):
        return None

    href = f"https://www.itu.int/pub/{quote(publication_id, safe='._-')}"
    return Link(href=href, text="旧版 /pub 出版物详情页")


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


def matches_url_pattern(url: str, patterns: list[str]) -> bool:
    decoded = unquote(url)
    return any(re.search(pattern, url) or re.search(pattern, decoded) for pattern in patterns)


def publication_file_info(url: str) -> PublicationFileInfo | None:
    path = unquote(urlparse(url).path)
    basename = Path(path).name
    extension = Path(basename).suffix.lower()
    bang_match = re.match(
        r"^(?P<document>.+?)!!(?P<format>[A-Za-z0-9]+)-(?P<language>[A-Za-z]+)(?P<extension>\.[A-Za-z0-9]+)$",
        basename,
    )
    parent = str(Path(path).parent)
    if bang_match:
        return PublicationFileInfo(
            document_key=f"{parent}/{bang_match.group('document')}",
            format_code=bang_match.group("format").upper(),
            language_code=bang_match.group("language").upper(),
            extension=bang_match.group("extension").lower(),
        )

    suffix_match = re.match(
        r"^(?P<document>.+)-(?P<format>MSW|PDF|DOC|DOCX|WORD)-(?P<language>[A-Za-z]+)(?P<extension>\.[A-Za-z0-9]+)$",
        basename,
        flags=re.IGNORECASE,
    )
    if not suffix_match:
        generic_match = re.match(
            r"^(?P<document>.+?)(?:[-_ ]+)(?P<language>E|C|F|S|R|A|AR|EN|ENG|ZH|CH|FR|FRA|ES|SPA|RU|ENGLISH|FRENCH|FRANCAIS|FRANÇAIS|SPANISH|ESPANOL|ESPAÑOL|RUSSIAN|ARABIC|CHINESE)(?:[-_ ]*)\.[A-Za-z0-9]+$",
            basename,
            flags=re.IGNORECASE,
        )
        if not generic_match:
            return None
        language_aliases = {
            "EN": "E",
            "ENG": "E",
            "ENGLISH": "E",
            "ZH": "C",
            "CH": "C",
            "CHINESE": "C",
            "FR": "F",
            "FRA": "F",
            "FRENCH": "F",
            "FRANCAIS": "F",
            "FRANÇAIS": "F",
            "ES": "S",
            "SPA": "S",
            "SPANISH": "S",
            "ESPANOL": "S",
            "ESPAÑOL": "S",
            "RU": "R",
            "RUSSIAN": "R",
            "AR": "A",
            "ARABIC": "A",
        }
        language_code = generic_match.group("language").upper()
        return PublicationFileInfo(
            document_key=f"{parent}/{generic_match.group('document')}",
            format_code=extension.lstrip(".").upper(),
            language_code=language_aliases.get(language_code, language_code),
            extension=extension,
        )
    return PublicationFileInfo(
        document_key=f"{parent}/{suffix_match.group('document')}",
        format_code=suffix_match.group("format").upper(),
        language_code=suffix_match.group("language").upper(),
        extension=suffix_match.group("extension").lower(),
    )


def matches_language_codes(url: str, language_codes: list[str], keep_unlabeled_files: bool) -> bool:
    if not language_codes:
        return True
    info = publication_file_info(url)
    if info is None:
        return keep_unlabeled_files
    allowed = {code.upper() for code in language_codes}
    return info.language_code in allowed


def link_text_language_code(text: str) -> str:
    normalized = " ".join(text.strip().upper().split())
    aliases = {
        "ARABIC": "A",
        "العربية": "A",
        "CHINESE": "C",
        "中文": "C",
        "前言": "C",
        "ENGLISH": "E",
        "ENGL ISH": "E",
        "FRENCH": "F",
        "FRANCAIS": "F",
        "FRANÇAIS": "F",
        "PRÉFACE": "F",
        "PREFACE": "E",
        "RUSSIAN": "R",
        "РУССКИЙ": "R",
        "ПРЕДИСЛОВИЕ": "R",
        "SPANISH": "S",
        "ESPANOL": "S",
        "ESPAÑOL": "S",
        "PREFACIO": "S",
    }
    return aliases.get(normalized, "")


def matches_link_text_language(text: str, language_codes: list[str]) -> bool:
    if not language_codes:
        return True
    language_code = link_text_language_code(text)
    if not language_code:
        return True
    return language_code in {code.upper() for code in language_codes}


def matches_file_filters(
    url: str,
    include_file_patterns: list[str],
    exclude_file_patterns: list[str],
    language_codes: list[str],
    keep_unlabeled_files: bool,
    link_text: str = "",
) -> bool:
    return (
        matches_language_codes(url, language_codes, keep_unlabeled_files)
        and matches_link_text_language(link_text, language_codes)
        and (not include_file_patterns or matches_url_pattern(url, include_file_patterns))
        and not matches_url_pattern(url, exclude_file_patterns)
    )


def file_preference_rank(url: str) -> int:
    info = publication_file_info(url)
    ext = file_extension(url)
    if ext in WORD_EXTENSIONS or (info and info.format_code in WORD_FORMAT_CODES):
        return 0
    if ext == ".pdf" or (info and info.format_code == "PDF"):
        return 10
    return 50


def publication_preference_key(url: str) -> tuple[str, str] | None:
    info = publication_file_info(url)
    if info is None:
        return None
    return (info.document_key, info.language_code)


def known_preference_ranks(urls: Iterable[str]) -> dict[tuple[str, str], int]:
    ranks: dict[tuple[str, str], int] = {}
    for url in urls:
        key = publication_preference_key(url)
        if key is None:
            continue
        rank = file_preference_rank(url)
        if key not in ranks or rank < ranks[key]:
            ranks[key] = rank
    return ranks


def select_preferred_files(files: Iterable[DiscoveredFile], prefer_word_over_pdf: bool) -> list[DiscoveredFile]:
    ordered = sorted(files, key=lambda item: item.url)
    if not prefer_word_over_pdf:
        return ordered

    selected: dict[tuple[str, str], DiscoveredFile] = {}
    for item in ordered:
        info = publication_file_info(item.url)
        if info is None:
            key = (item.url, "")
        else:
            key = (info.document_key, info.language_code)
        current = selected.get(key)
        if current is None:
            selected[key] = item
            continue
        item_rank = file_preference_rank(item.url)
        current_rank = file_preference_rank(current.url)
        if item_rank < current_rank or (item_rank == current_rank and item.url < current.url):
            selected[key] = item

    return sorted(selected.values(), key=lambda item: item.url)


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


NETWORK_ERRORS = (
    HTTPError,
    URLError,
    TimeoutError,
    socket.timeout,
    http.client.RemoteDisconnected,
    ConnectionResetError,
)


def head_content_type(url: str, timeout: int) -> str:
    try:
        with urlopen(request(url, method="HEAD"), timeout=timeout) as response:
            return response.headers.get_content_type()
    except NETWORK_ERRORS:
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
        except NETWORK_ERRORS:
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
    include_file_patterns: list[str],
    exclude_file_patterns: list[str],
    language_codes: list[str],
    keep_unlabeled_files: bool,
    prefer_word_over_pdf: bool,
    known_file_urls: set[str],
    known_file_preference_ranks: dict[tuple[str, str], int],
    skipped_known_urls: set[str],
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
        except NETWORK_ERRORS as exc:
            print(f"skip fetch error: {page_url} ({exc})", file=sys.stderr)
            continue

        parser = LinkParser()
        parser.feed(html)
        parsed_links = list(parser.links)
        synthetic_pub_link = hub_publication_pub_link(page_url)
        if synthetic_pub_link is not None:
            parsed_links.append(synthetic_pub_link)

        for parsed_link in parsed_links:
            link_url = normalize_url(page_url, parsed_link.href)
            if not link_url or not is_in_scope(link_url, allowed_domains, include_url_prefixes, exclude_url_patterns):
                continue

            candidate_values = [link_url, parsed_link.text, page_url]
            if looks_like_download(link_url):
                if link_url in known_file_urls:
                    skipped_known_urls.add(link_url)
                    continue
                preference_key = publication_preference_key(link_url)
                if (
                    prefer_word_over_pdf
                    and preference_key in known_file_preference_ranks
                    and known_file_preference_ranks[preference_key] <= file_preference_rank(link_url)
                ):
                    skipped_known_urls.add(link_url)
                    continue
                if matches_keywords(candidate_values, follow_keywords) and matches_file_filters(
                    link_url,
                    include_file_patterns,
                    exclude_file_patterns,
                    language_codes,
                    keep_unlabeled_files,
                    parsed_link.text,
                ):
                    files.setdefault(
                        link_url,
                        DiscoveredFile(link_url, page_url, depth, parsed_link.text),
                    )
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
                if link_url in known_file_urls:
                    skipped_known_urls.add(link_url)
                    continue
                preference_key = publication_preference_key(link_url)
                if (
                    prefer_word_over_pdf
                    and preference_key in known_file_preference_ranks
                    and known_file_preference_ranks[preference_key] <= file_preference_rank(link_url)
                ):
                    skipped_known_urls.add(link_url)
                    continue
                if (
                    content_type in DOWNLOAD_CONTENT_TYPES
                    and matches_keywords(candidate_values, follow_keywords)
                    and matches_file_filters(
                        link_url,
                        include_file_patterns,
                        exclude_file_patterns,
                        language_codes,
                        keep_unlabeled_files,
                        parsed_link.text,
                    )
                ):
                    files.setdefault(
                        link_url,
                        DiscoveredFile(link_url, page_url, depth, parsed_link.text),
                    )

        time.sleep(delay_seconds)

    selected_files = select_preferred_files(files.values(), prefer_word_over_pdf)
    if max_files is not None:
        return selected_files[:max_files]
    return selected_files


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
    # Encode URL to handle non-ASCII characters in path
    parsed = urlparse(url)
    # Encode path with safe characters that are valid in URLs
    encoded_path = quote(parsed.path, safe='/~!@#$%^&*()_+-=[]{}|;:,.<>?')
    encoded_url = parsed._replace(path=encoded_path).geturl()
    
    hasher = hashlib.sha256()
    total = 0
    with urlopen(request(encoded_url), timeout=timeout) as response:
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


def load_download_state(state_path: Path) -> dict[str, dict[str, object]]:
    if not state_path.exists():
        return {}
    known: dict[str, dict[str, object]] = {}
    with state_path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError as exc:
                print(f"skip invalid state line {state_path}:{line_number} ({exc})", file=sys.stderr)
                continue
            url = entry.get("url")
            if isinstance(url, str) and entry.get("status") == "downloaded":
                known[url] = entry
    return known


def write_state_entry(state_path: Path, entry: dict[str, object]) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    with state_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")


def select_seeds(all_seeds: list[Seed], names: list[str]) -> list[Seed]:
    by_id = {seed.id: seed for seed in all_seeds}
    missing = [name for name in names if name not in by_id]
    if missing:
        raise SystemExit(f"Unknown seed id(s): {', '.join(missing)}")
    return [by_id[name] for name in names]


def select_seed_tags(all_seeds: list[Seed], tags: list[str]) -> list[Seed]:
    selected = []
    requested = {tag.casefold() for tag in tags}
    for seed in all_seeds:
        seed_tags = {tag.casefold() for tag in seed.tags}
        if requested & seed_tags:
            selected.append(seed)
    return selected


def dedupe_seeds(seeds: Iterable[Seed]) -> list[Seed]:
    selected: dict[str, Seed] = {}
    for seed in seeds:
        selected.setdefault(seed.id, seed)
    return list(selected.values())


def print_seed_list(seeds: Iterable[Seed]) -> None:
    for seed in seeds:
        print(
            json.dumps(
                {
                    "id": seed.id,
                    "title": seed.title,
                    "url": seed.url,
                    "tags": seed.tags,
                    "enabled_by_default": seed.enabled_by_default,
                    "default_depth": seed.default_depth,
                    "max_pages": seed.max_pages,
                    "max_files": seed.max_files,
                    "follow_keywords": seed.follow_keywords or [],
                    "include_url_prefixes": seed.include_url_prefixes or [],
                    "exclude_url_patterns": seed.exclude_url_patterns or [],
                    "include_file_patterns": seed.include_file_patterns or [],
                    "exclude_file_patterns": seed.exclude_file_patterns or [],
                    "language_codes": seed.language_codes or [],
                    "keep_unlabeled_files": seed.keep_unlabeled_files,
                    "prefer_word_over_pdf": seed.prefer_word_over_pdf,
                },
                ensure_ascii=False,
                sort_keys=True,
            )
        )


def print_effective_config(config: dict[str, object]) -> None:
    print(json.dumps(config, ensure_ascii=False, sort_keys=True))


def extend_unique(values: list[str], additions: Iterable[str] | None) -> list[str]:
    for value in additions or []:
        if value not in values:
            values.append(value)
    return values


def profile_list(seeds: Iterable[Seed], attr: str) -> list[str]:
    values: list[str] = []
    for seed in seeds:
        extend_unique(values, getattr(seed, attr) or [])
    return values


def profile_max(seeds: Iterable[Seed], attr: str, fallback: int | None) -> int | None:
    values = [getattr(seed, attr) for seed in seeds if getattr(seed, attr) is not None]
    if values:
        return max(values)
    return fallback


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
    parser.add_argument("--tag", action="append", default=[], help="选择包含该 tag 的 seed；可重复传入。")
    parser.add_argument("--url", action="append", default=[], help="临时官方 seed URL；可重复传入。")
    parser.add_argument("--all-seeds", action="store_true", help="使用配置文件中的全部 seed，包括默认关闭的宽泛入口。")
    parser.add_argument("--list-seeds", action="store_true", help="以 JSONL 输出可用 seed 后退出。")
    parser.add_argument("--no-seed-profile", action="store_true", help="不读取 seed 中的默认范围规则，只使用命令行参数。")
    parser.add_argument("--print-effective-config", action="store_true", help="输出合并 seed profile 后的实际 crawl 配置并退出。")
    parser.add_argument("--depth", type=int, default=None, help="从 seed 页面开始跟进 HTML 链接的深度。")
    parser.add_argument("--out", type=Path, default=None, help="下载根目录。")
    parser.add_argument("--timeout", type=int, default=30)
    parser.add_argument("--max-pages", type=int, default=None)
    parser.add_argument("--max-files", type=int, default=None)
    parser.add_argument(
        "--state-file",
        type=Path,
        default=None,
        help="长期下载状态 JSONL；默认是下载根目录下的 download_state.jsonl。",
    )
    parser.add_argument(
        "--skip-known",
        action="store_true",
        help="跳过 state-file 中已经成功下载过的 URL，用于增量下载。",
    )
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
        "--include-file-pattern",
        action="append",
        default=[],
        help="只保留文件 URL 匹配该 Python 正则表达式的下载候选；可重复传入。",
    )
    parser.add_argument(
        "--exclude-file-pattern",
        action="append",
        default=[],
        help="排除文件 URL 匹配该 Python 正则表达式的下载候选；可重复传入。",
    )
    parser.add_argument(
        "--language-code",
        action="append",
        default=[],
        help="只保留 ITU publication 文件名中的语言代码，例如 E 英文、C 中文；可重复传入。",
    )
    parser.add_argument(
        "--keep-unlabeled-files",
        action="store_true",
        help="启用语言过滤时，仍保留无法从文件名识别语言代码的文件，适合软件包或数据库文件。",
    )
    parser.add_argument(
        "--prefer-word-over-pdf",
        action="store_true",
        help="同一 ITU publication 文档同一语言同时存在 Word 和 PDF 时，只保留 Word。",
    )
    parser.add_argument(
        "--trace-pages",
        action="store_true",
        help="将每个访问过的 HTML 页面打印到 stderr，便于审计 crawl 范围。",
    )
    args = parser.parse_args()

    allowed_domains, default_depth, default_out, all_seeds = load_config(args.config)
    if args.list_seeds:
        print_seed_list(all_seeds)
        return 0

    seeds = []
    if args.seed:
        seeds.extend(select_seeds(all_seeds, args.seed))
    if args.tag:
        seeds.extend(select_seed_tags(all_seeds, args.tag))
    seeds.extend(ad_hoc_seeds(args.url))
    if not seeds:
        if args.all_seeds:
            seeds = all_seeds
        else:
            seeds = [seed for seed in all_seeds if seed.enabled_by_default]
    seeds = dedupe_seeds(seeds)
    use_profiles = not args.no_seed_profile
    profile_depth = profile_max(seeds, "default_depth", default_depth) if use_profiles else default_depth
    depth = profile_depth if args.depth is None else args.depth
    max_pages = args.max_pages
    if max_pages is None:
        max_pages = profile_max(seeds, "max_pages", 50) if use_profiles else 50
    max_files = args.max_files
    if max_files is None and use_profiles:
        max_files = profile_max(seeds, "max_files", None)
    follow_keywords = list(args.follow_keyword)
    include_url_prefixes = list(args.include_url_prefix)
    exclude_url_patterns = list(args.exclude_url_pattern)
    include_file_patterns = list(args.include_file_pattern)
    exclude_file_patterns = list(args.exclude_file_pattern)
    language_codes = list(args.language_code)
    keep_unlabeled_files = args.keep_unlabeled_files
    prefer_word_over_pdf = args.prefer_word_over_pdf
    if use_profiles:
        extend_unique(follow_keywords, profile_list(seeds, "follow_keywords"))
        extend_unique(include_url_prefixes, profile_list(seeds, "include_url_prefixes"))
        extend_unique(exclude_url_patterns, profile_list(seeds, "exclude_url_patterns"))
        extend_unique(include_file_patterns, profile_list(seeds, "include_file_patterns"))
        extend_unique(exclude_file_patterns, profile_list(seeds, "exclude_file_patterns"))
        if not language_codes:
            extend_unique(language_codes, profile_list(seeds, "language_codes"))
        keep_unlabeled_files = keep_unlabeled_files or any(seed.keep_unlabeled_files for seed in seeds)
        prefer_word_over_pdf = prefer_word_over_pdf or any(seed.prefer_word_over_pdf for seed in seeds)
    out_root = args.out or default_out
    state_path = args.state_file or (out_root / "download_state.jsonl")
    if args.print_effective_config:
        print_effective_config(
            {
                "seeds": [seed.id for seed in seeds],
                "depth": depth,
                "max_pages": max_pages,
                "max_files": max_files,
                "follow_keywords": follow_keywords,
                "include_url_prefixes": include_url_prefixes,
                "exclude_url_patterns": exclude_url_patterns,
                "include_file_patterns": include_file_patterns,
                "exclude_file_patterns": exclude_file_patterns,
                "language_codes": language_codes,
                "keep_unlabeled_files": keep_unlabeled_files,
                "prefer_word_over_pdf": prefer_word_over_pdf,
                "state_file": os.fspath(state_path),
                "skip_known": args.skip_known,
                "dry_run": args.dry_run,
                "trace_pages": args.trace_pages,
                "use_seed_profile": use_profiles,
            }
        )
        return 0
    known_downloads = load_download_state(state_path) if args.skip_known else {}
    known_ranks = known_preference_ranks(known_downloads) if args.skip_known else {}
    skipped_known_urls: set[str] = set()

    discovered = discover_files(
        seeds=seeds,
        allowed_domains=allowed_domains,
        max_depth=depth,
        timeout=args.timeout,
        respect_robots=not args.ignore_robots,
        max_pages=max_pages,
        max_files=max_files,
        delay_seconds=args.delay,
        probe_content_type=args.probe_content_type,
        follow_keywords=follow_keywords,
        include_url_prefixes=include_url_prefixes,
        exclude_url_patterns=exclude_url_patterns,
        include_file_patterns=include_file_patterns,
        exclude_file_patterns=exclude_file_patterns,
        language_codes=language_codes,
        keep_unlabeled_files=keep_unlabeled_files,
        prefer_word_over_pdf=prefer_word_over_pdf,
        known_file_urls=set(known_downloads),
        known_file_preference_ranks=known_ranks,
        skipped_known_urls=skipped_known_urls,
        trace_pages=args.trace_pages,
    )
    if args.skip_known:
        print(
            f"skip known: {len(skipped_known_urls)} file(s) already recorded in {state_path}",
            file=sys.stderr,
        )

    if args.dry_run:
        for item in discovered:
            print(json.dumps(item.__dict__, ensure_ascii=False, sort_keys=True))
        return 0

    run_date = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = out_root / run_date
    run_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = run_dir / "manifest.jsonl"
    manifest_path.touch()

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
        except NETWORK_ERRORS as exc:
            entry.update({"status": "error", "error": str(exc)})
            print(f"error {item.url}: {exc}", file=sys.stderr)
        write_manifest_entry(manifest_path, entry)
        state_entry = dict(entry)
        state_entry.update(
            {
                "state_recorded_at": dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
                "run_dir": os.fspath(run_dir),
                "manifest_path": os.fspath(manifest_path),
            }
        )
        write_state_entry(state_path, state_entry)

    print(f"manifest: {manifest_path}")
    if args.skip_known:
        print(f"skipped known: {len(skipped_known_urls)}", file=sys.stderr)
    print(f"state: {state_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
