#!/usr/bin/env python3
"""
从 raw wiki 页面生成二级索引。

本脚本只读取 `raw/*.md`，根据 front matter 和“文档元数据”区块提取标题、
来源机构、文件类型、发布日期、标签和官方 URL，然后写入 `indexes/`。
它不修改 raw 页面，也不生成新的分析结论。
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse


INDEX_DIR = "indexes"
UNKNOWN = "未标注"
SECTOR_TAGS = {"itu-r", "itu-t", "itu-d", "itu", "rnss"}


@dataclass(frozen=True)
class RawPage:
    slug: str
    title: str
    path: Path
    tags: tuple[str, ...]
    source_org: str
    published: str
    file_type: str
    source_url: str
    source_page: str
    updated: str

    @property
    def link(self) -> str:
        return f"[[raw/{self.slug}]]"


def parse_front_matter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end == -1:
        return {}
    result: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        result[key.strip()] = value.strip().strip('"')
    return result


def parse_tags(raw_value: str) -> tuple[str, ...]:
    if not raw_value:
        return ()
    value = raw_value.strip()
    if value.startswith("[") and value.endswith("]"):
        value = value[1:-1]
    return tuple(tag.strip().strip('"').strip("'") for tag in value.split(",") if tag.strip())


def parse_metadata(text: str) -> dict[str, str]:
    metadata: dict[str, str] = {}
    in_metadata = False
    for line in text.splitlines():
        if line.strip() == "## 文档元数据":
            in_metadata = True
            continue
        if in_metadata and line.startswith("## "):
            break
        if not in_metadata or not line.startswith("- ") or ":" not in line:
            continue
        key, value = line[2:].split(":", 1)
        metadata[key.strip()] = value.strip()
    return metadata


def first_heading(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return ""


def normalize_file_type(value: str, source_url: str) -> str:
    file_type = value.strip().upper()
    if file_type:
        return file_type
    suffix = Path(urlparse(source_url).path).suffix.lower().lstrip(".")
    return suffix.upper() if suffix else UNKNOWN


def normalize_year(value: str) -> str:
    match = re.search(r"(19|20)\d{2}", value)
    return match.group(0) if match else UNKNOWN


def sector_from_values(
    source_org: str,
    title: str,
    source_url: str,
    source_page: str,
    tags: tuple[str, ...],
) -> str:
    url_haystack = " ".join([source_url, source_page]).lower()
    title_haystack = " ".join([title, source_org]).lower()
    tag_haystack = " ".join(tags).lower()
    if "harmful-interference-to-rnss" in url_haystack or "rnss" in title_haystack:
        return "ITU-R"
    if "/itu-t/" in url_haystack or "/pub/t-" in url_haystack or re.search(r"\bt-(rec|res|tut|handbook|reg)\b", title_haystack):
        return "ITU-T"
    if "/itu-d/" in url_haystack or "/pub/d-" in url_haystack or re.search(r"\bd-(gen|pref|tdc|str|ind)\b", title_haystack):
        return "ITU-D"
    if "/itu-r/" in url_haystack or "/pub/r-" in url_haystack or re.search(r"\br-(rec|rep|hdb|reg|act|res|soft)\b", title_haystack):
        return "ITU-R"
    if "itu-t" in tag_haystack:
        return "ITU-T"
    if "itu-d" in tag_haystack:
        return "ITU-D"
    if "itu-r" in tag_haystack:
        return "ITU-R"
    return source_org or "ITU"


def classify_sector(page: RawPage) -> str:
    return sector_from_values(page.source_org, page.title, page.source_url, page.source_page, page.tags)


def sector_tag(sector: str) -> str:
    mapping = {
        "ITU-R": "itu-r",
        "ITU-T": "itu-t",
        "ITU-D": "itu-d",
        "RNSS": "rnss",
        "ITU": "itu",
    }
    return mapping.get(sector, "itu")


def normalize_tags(tags: tuple[str, ...], sector: str, is_rnss: bool = False) -> tuple[str, ...]:
    normalized = [tag for tag in tags if tag not in SECTOR_TAGS]
    leading_tag = sector_tag(sector)
    if is_rnss or any("rnss" in tag.lower() for tag in tags) or "rnss" in " ".join(normalized).lower():
        normalized.insert(0, "rnss")
    return tuple([leading_tag] + [tag for tag in normalized if tag != leading_tag])


def load_raw_pages(repo_root: Path) -> list[RawPage]:
    raw_dir = repo_root / "raw"
    pages: list[RawPage] = []
    for path in sorted(raw_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        front_matter = parse_front_matter(text)
        metadata = parse_metadata(text)
        title = (
            metadata.get("文档标题")
            or front_matter.get("title")
            or first_heading(text)
            or path.stem
        )
        source_url = metadata.get("Source URL", "")
        source_page = metadata.get("Source page", "")
        raw_tags = parse_tags(front_matter.get("tags", ""))
        source_org = metadata.get("来源机构", "")
        published = metadata.get("发布日期", "")
        file_type = normalize_file_type(metadata.get("文件类型", ""), source_url)
        sector = sector_from_values(source_org, title, source_url, source_page, raw_tags)
        is_rnss = "rnss" in " ".join([title, source_url, source_page]).lower()
        pages.append(
            RawPage(
                slug=path.stem,
                title=title,
                path=path,
                tags=normalize_tags(raw_tags, sector, is_rnss=is_rnss),
                source_org=source_org,
                published=published,
                file_type=file_type,
                source_url=source_url,
                source_page=source_page,
                updated=front_matter.get("updated", ""),
            )
        )
    return pages


def group_by(pages: list[RawPage], key_func) -> dict[str, list[RawPage]]:
    groups: dict[str, list[RawPage]] = {}
    for page in pages:
        key = key_func(page) or UNKNOWN
        groups.setdefault(key, []).append(page)
    return groups


def sorted_pages(pages: list[RawPage]) -> list[RawPage]:
    return sorted(pages, key=lambda page: (page.title.lower(), page.slug))


def page_line(page: RawPage) -> str:
    detail_parts = []
    if page.file_type and page.file_type != UNKNOWN:
        detail_parts.append(page.file_type)
    if page.published:
        detail_parts.append(page.published)
    if page.source_org:
        detail_parts.append(page.source_org)
    detail = f" ({'; '.join(detail_parts)})" if detail_parts else ""
    return f"- {page.link} - {page.title}{detail}"


def write_group_index(path: Path, title: str, description: str, groups: dict[str, list[RawPage]], today: str) -> None:
    lines = [
        f"# {title}",
        "",
        f"> 自动生成于 {today}。{description}",
        "",
    ]
    for group_name in sorted(groups):
        pages = sorted_pages(groups[group_name])
        lines.extend([f"## {group_name} ({len(pages)})", ""])
        lines.extend(page_line(page) for page in pages)
        lines.append("")
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def write_recent_index(path: Path, pages: list[RawPage], today: str, limit: int) -> None:
    recent_pages = sorted(
        pages,
        key=lambda page: (normalize_year(page.published), page.updated, page.title.lower()),
        reverse=True,
    )[:limit]
    lines = [
        "# 最近来源",
        "",
        f"> 自动生成于 {today}。按 raw 页面中的发布日期和更新时间粗略排序，最多显示 {limit} 条。",
        "",
    ]
    lines.extend(page_line(page) for page in recent_pages)
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def write_root_index(index_dir: Path, pages: list[RawPage], today: str) -> None:
    sectors = group_by(pages, classify_sector)
    file_types = group_by(pages, lambda page: page.file_type or UNKNOWN)
    years = group_by(pages, lambda page: normalize_year(page.published))
    tag_count = sum(len(page.tags) for page in pages)
    lines = [
        "# ITU Wiki 二级索引",
        "",
        f"> 自动生成于 {today}。这些索引从 `raw/` 页面提取元数据，用于浏览和后续分析分流。",
        "",
        "## 总览",
        "",
        f"- raw 页面: {len(pages)}",
        f"- 来源部门分组: {len(sectors)}",
        f"- 文件类型分组: {len(file_types)}",
        f"- 发布年份分组: {len(years)}",
        f"- 标签记录: {tag_count}",
        "",
        "## 索引文件",
        "",
        "- [[indexes/by-sector]] - 按 ITU-R、ITU-T、ITU-D 等来源部门分组；RNSS 归入 ITU-R。",
        "- [[indexes/by-file-type]] - 按 PDF、DOCX、XLSX 等文件类型分组。",
        "- [[indexes/by-year]] - 按可识别的发布日期年份分组。",
        "- [[indexes/by-tag]] - 按 raw front matter 标签分组。",
        "- [[indexes/recent]] - 最近发布或最近更新的来源。",
        "",
        "## 使用建议",
        "",
        "- 找某个部门的材料，先看 `by-sector`。",
        "- 找 Word/PDF 抽取质量问题，先看 `by-file-type`。",
        "- 做专题分析时，先从 `by-tag` 选候选 raw 页面，再沉淀到 `concepts/` 或 `entities/`。",
    ]
    (index_dir / "index.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def build_indexes(repo_root: Path, recent_limit: int) -> None:
    pages = load_raw_pages(repo_root)
    if not pages:
        raise SystemExit("raw/ 中没有可索引的 Markdown 页面")
    today = dt.date.today().isoformat()
    index_dir = repo_root / INDEX_DIR
    index_dir.mkdir(parents=True, exist_ok=True)

    write_root_index(index_dir, pages, today)
    write_group_index(
        index_dir / "by-sector.md",
        "按来源部门索引",
        "根据来源机构、标题、URL 和标签推断来源部门；RNSS 作为无线电导航卫星业务归入 ITU-R。",
        group_by(pages, classify_sector),
        today,
    )
    write_group_index(
        index_dir / "by-file-type.md",
        "按文件类型索引",
        "根据 raw 页面“文档元数据”中的文件类型分组。",
        group_by(pages, lambda page: page.file_type or UNKNOWN),
        today,
    )
    write_group_index(
        index_dir / "by-year.md",
        "按发布年份索引",
        "根据 raw 页面“发布日期”中可识别的年份分组；未识别年份会放入“未标注”。",
        group_by(pages, lambda page: normalize_year(page.published)),
        today,
    )

    tag_groups: dict[str, list[RawPage]] = {}
    for page in pages:
        tags = page.tags or (UNKNOWN,)
        for tag in tags:
            tag_groups.setdefault(tag, []).append(page)
    write_group_index(
        index_dir / "by-tag.md",
        "按标签索引",
        "根据 raw 页面 front matter 中的 tags 分组。",
        tag_groups,
        today,
    )
    write_recent_index(index_dir / "recent.md", pages, today, recent_limit)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--recent-limit", type=int, default=100)
    args = parser.parse_args()
    build_indexes(args.repo_root.resolve(), args.recent_limit)
    print(f"indexes written: {args.repo_root / INDEX_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
