#!/usr/bin/env python3
"""
从 manifest 中读取已下载的 ITU 文件，抽取文本，并可选创建 raw wiki 页面。

下载器负责发现和传输文件。本脚本负责下载成功后的第一步 ingest：
读取 manifest.jsonl，在本地工具允许时抽取纯文本，写出 ingest report，
并在用户要求时创建保守的 raw source 页面。
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable
from urllib.parse import unquote, urlparse
from xml.etree import ElementTree


TEXT_EXTENSIONS = {".csv", ".json", ".txt", ".xml"}
WORD_EXTENSIONS = {".doc", ".docx", ".rtf"}
EXCEL_EXTENSIONS = {".xlsx", ".xls"}
MAX_RAW_EXCERPT_CHARS = 1200
MAX_PARSED_TEXT_CHARS = 120000
MAX_SLUG_CHARS = 120
GENERIC_LINK_TITLES = {
    "word 2007",
    "pdf (acrobat)",
    "pdf",
    "word",
    "docx",
    "download",
    "word for windows",
    "more",
    "more...",
    "more……",
    "learn more",
}
KEY_REFERENCE_PATTERNS = [
    r"\bArticle\s+\d+",
    r"\bAppendix\s+\d+[A-Z]?\b",
    r"\bResolution\s+\d+",
    r"\bRecommendation\s+ITU-R\b",
    r"\bR-REC-[A-Z0-9.-]+",
    r"\bWRC[-\s]?\d{2}\b",
    r"\bRadio Regulations\b",
    r"\bMIFR\b",
    r"\bBR IFIC\b",
    r"\bcoordination\b",
    r"\bnotification\b",
    r"\binterference\b",
    r"\bEPFD\b",
    r"\b\d+(?:\.\d+)?\s*(?:MHz|GHz)\b",
]
ENTITY_PATTERNS = [
    ("ITU-R", r"\bITU-R\b"),
    ("ITU", r"\bITU\b"),
    ("Radiocommunication Bureau", r"\bRadiocommunication Bureau\b"),
    ("BR", r"\bBR\b"),
    ("WRC", r"\bWRC[-\s]?\d{2}\b"),
    ("World Radiocommunication Conference", r"\bWorld Radiocommunication Conference\b"),
    ("MIFR", r"\bMIFR\b"),
    ("BR IFIC", r"\bBR IFIC\b"),
]


@dataclass(frozen=True)
class ManifestItem:
    url: str
    source_page: str
    source_link_text: str
    downloaded_at: str
    path: Path
    status: str
    content_type: str
    size_bytes: int | None
    sha256: str


@dataclass(frozen=True)
class Extraction:
    status: str
    text: str
    method: str
    error: str = ""


def read_jsonl(path: Path) -> Iterable[dict[str, object]]:
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError as exc:
                raise SystemExit(f"{path}:{line_number}: invalid JSONL: {exc}") from exc


def resolve_download_path(raw_path: str, manifest_path: Path, repo_root: Path) -> Path:
    path = Path(raw_path)
    if path.is_absolute():
        return path
    repo_candidate = repo_root / path
    if repo_candidate.exists():
        return repo_candidate
    cwd_candidate = Path.cwd() / path
    if cwd_candidate.exists():
        return cwd_candidate
    return manifest_path.parent / path


def load_manifest(manifest_path: Path, repo_root: Path) -> list[ManifestItem]:
    items: list[ManifestItem] = []
    for raw in read_jsonl(manifest_path):
        status = str(raw.get("status", ""))
        if status != "downloaded":
            continue
        raw_path = str(raw.get("path", ""))
        if not raw_path:
            continue
        items.append(
            ManifestItem(
                url=str(raw.get("url", "")),
                source_page=str(raw.get("source_page", "")),
                source_link_text=str(raw.get("source_link_text", "")),
                downloaded_at=str(raw.get("downloaded_at", "")),
                path=resolve_download_path(raw_path, manifest_path, repo_root),
                status=status,
                content_type=str(raw.get("content_type", "")),
                size_bytes=int(raw["size_bytes"]) if "size_bytes" in raw else None,
                sha256=str(raw.get("sha256", "")),
            )
        )
    return items


def item_match_values(item: ManifestItem) -> list[str]:
    return [
        os.fspath(item.path),
        item.path.name,
        item.url,
        item.source_page,
        item.source_link_text,
        item.content_type,
    ]


def matches_any_pattern(values: Iterable[str], patterns: list[str]) -> bool:
    if not patterns:
        return False
    return any(re.search(pattern, value) for pattern in patterns for value in values if value)


def filter_manifest_items(
    items: list[ManifestItem],
    include_path_patterns: list[str],
    exclude_path_patterns: list[str],
) -> tuple[list[ManifestItem], list[ManifestItem]]:
    selected: list[ManifestItem] = []
    skipped: list[ManifestItem] = []
    for item in items:
        values = item_match_values(item)
        included = not include_path_patterns or matches_any_pattern(values, include_path_patterns)
        excluded = matches_any_pattern(values, exclude_path_patterns)
        if included and not excluded:
            selected.append(item)
        else:
            skipped.append(item)
    return selected, skipped


def read_text(path: Path) -> Extraction:
    data = path.read_bytes()
    for encoding in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            return Extraction("extracted", data.decode(encoding), f"text:{encoding}")
        except UnicodeDecodeError:
            continue
    return Extraction("error", "", "text", "unable to decode text file")


def extract_pdf(path: Path) -> Extraction:
    pdftotext = shutil.which("pdftotext")
    if pdftotext:
        result = subprocess.run(
            [pdftotext, "-layout", os.fspath(path), "-"],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        if result.returncode == 0:
            return Extraction("extracted", result.stdout, "pdftotext")
        return Extraction("error", "", "pdftotext", result.stderr.strip())

    if importlib.util.find_spec("pypdf"):
        from pypdf import PdfReader  # type: ignore[import-not-found]

        reader = PdfReader(os.fspath(path))
        pages = [page.extract_text() or "" for page in reader.pages]
        return Extraction("extracted", "\n\n".join(pages), "pypdf")

    return Extraction(
        "unsupported",
        "",
        "pdf",
        "missing PDF extractor: install poppler/pdftotext or Python package pypdf",
    )


def extract_word(path: Path) -> Extraction:
    textutil = shutil.which("textutil")
    if textutil:
        result = subprocess.run(
            [textutil, "-convert", "txt", "-stdout", os.fspath(path)],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        if result.returncode == 0:
            return Extraction("extracted", result.stdout, "textutil")
        return Extraction("error", "", "textutil", result.stderr.strip())

    if path.suffix.lower() == ".docx" and importlib.util.find_spec("docx"):
        import docx  # type: ignore[import-not-found]

        document = docx.Document(os.fspath(path))
        paragraphs = [paragraph.text for paragraph in document.paragraphs]
        return Extraction("extracted", "\n".join(paragraphs), "python-docx")

    if path.suffix.lower() == ".docx":
        try:
            return extract_docx_stdlib(path)
        except (ElementTree.ParseError, KeyError, zipfile.BadZipFile) as exc:
            return Extraction("error", "", "docx-stdlib", str(exc))

    return Extraction(
        "unsupported",
        "",
        "word",
        "missing Word extractor: install textutil support or Python package python-docx",
    )


def extract_docx_stdlib(path: Path) -> Extraction:
    xml_parts = [
        "word/document.xml",
        "word/footnotes.xml",
        "word/endnotes.xml",
    ]
    paragraphs: list[str] = []
    with zipfile.ZipFile(path) as archive:
        for xml_part in xml_parts:
            if xml_part not in archive.namelist():
                continue
            root = ElementTree.fromstring(archive.read(xml_part))
            paragraphs.extend(docx_paragraphs(root))
    text = "\n".join(paragraph for paragraph in paragraphs if paragraph.strip())
    if not text.strip():
        return Extraction("error", "", "docx-stdlib", "no text found in DOCX XML")
    return Extraction("extracted", text, "docx-stdlib")


def docx_paragraphs(root: ElementTree.Element) -> list[str]:
    namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    paragraphs: list[str] = []
    for paragraph in root.findall(".//w:p", namespace):
        parts: list[str] = []
        for element in paragraph.iter():
            tag = element.tag.rsplit("}", 1)[-1]
            if tag == "t" and element.text:
                parts.append(element.text)
            elif tag == "tab":
                parts.append("\t")
            elif tag in {"br", "cr"}:
                parts.append("\n")
        line = "".join(parts)
        line = re.sub(r"[ \t]+\n", "\n", line)
        line = re.sub(r"\n[ \t]+", "\n", line)
        paragraphs.append(line.strip())
    return paragraphs


def extract_excel(path: Path) -> Extraction:
    if path.suffix.lower() == ".xls":
        return Extraction(
            "unsupported",
            "",
            "excel",
            "old .xls workbook requires xlrd or conversion to .xlsx",
        )
    if not importlib.util.find_spec("openpyxl"):
        return Extraction(
            "unsupported",
            "",
            "excel",
            "missing Excel extractor: install Python package openpyxl",
        )

    import openpyxl  # type: ignore[import-not-found]

    workbook = openpyxl.load_workbook(os.fspath(path), read_only=True, data_only=True)
    lines: list[str] = []
    for sheet in workbook.worksheets:
        lines.append(f"# Sheet: {sheet.title}")
        for row in sheet.iter_rows(values_only=True):
            values = ["" if value is None else str(value) for value in row]
            if any(values):
                lines.append("\t".join(values))
    return Extraction("extracted", "\n".join(lines), "openpyxl")


def extract_file(path: Path) -> Extraction:
    if not path.exists():
        return Extraction("error", "", "filesystem", f"file not found: {path}")

    extension = path.suffix.lower()
    if extension == ".pdf":
        return extract_pdf(path)
    if extension in WORD_EXTENSIONS:
        return extract_word(path)
    if extension in EXCEL_EXTENSIONS:
        return extract_excel(path)
    if extension in TEXT_EXTENSIONS:
        return read_text(path)
    return Extraction("unsupported", "", extension.lstrip(".") or "unknown", "unsupported file type")


def clean_extracted_text(text: str) -> str:
    """清理抽取器常见噪声，避免 raw 页面出现乱码占位符。"""
    text = text.replace("\x00", "")
    text = re.sub(r"\ufffd{2,}", " ... ", text)
    text = text.replace("\ufffd", "")
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"\n{4,}", "\n\n\n", text)
    return text.strip()


def first_nonempty_lines(text: str, limit: int = 8) -> list[str]:
    lines: list[str] = []
    for raw_line in text.splitlines():
        line = re.sub(r"\s+", " ", raw_line).strip()
        if line:
            lines.append(line)
        if len(lines) >= limit:
            break
    return lines


def title_from_item(item: ManifestItem) -> str:
    link_title = item.source_link_text.strip()
    if link_title and normalize_for_title(link_title) not in GENERIC_LINK_TITLES:
        title = item.source_link_text.strip()
    else:
        title = item.path.stem or Path(unquote(urlparse(item.url).path)).stem
    title = re.sub(r"\s+", " ", title).strip()
    return title or item.path.stem


def normalize_for_title(value: str) -> str:
    return re.sub(r"\s+", " ", value.casefold()).strip()


def slugify(value: str) -> str:
    value = value.casefold()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = re.sub(r"-+", "-", value).strip("-")
    return value or "itu-source"


def slug_with_suffix(base_slug: str, suffix: str = "", index: int | None = None) -> str:
    extra = ""
    if suffix:
        extra += f"-{suffix}"
    if index is not None:
        extra += f"-{index}"
    prefix_limit = max(1, MAX_SLUG_CHARS - len(extra))
    prefix = base_slug[:prefix_limit].strip("-") or "itu-source"
    return f"{prefix}{extra}"


def unique_slug(base_slug: str, used: set[str], url: str) -> str:
    suffix = hashlib.sha256(url.encode("utf-8")).hexdigest()[:8]
    slug = slug_with_suffix(
        base_slug,
        suffix if len(base_slug) > MAX_SLUG_CHARS else "",
    )
    if slug not in used:
        used.add(slug)
        return slug
    slug = slug_with_suffix(base_slug, suffix)
    index = 2
    while slug in used:
        slug = slug_with_suffix(base_slug, suffix, index)
        index += 1
    used.add(slug)
    return slug


def source_sector_tag(item: ManifestItem) -> str:
    haystack = " ".join([item.url, item.source_page, item.source_link_text]).casefold()
    if "harmful-interference-to-rnss" in haystack:
        return "rnss"
    if "itu-t" in haystack or "/dms_pub/itu-t" in haystack or "/pub/t-" in haystack:
        return "itu-t"
    if "itu-d" in haystack or "/dms_pub/itu-d" in haystack or "/pub/d-" in haystack:
        return "itu-d"
    if "itu-r" in haystack or "/dms_pub/itu-r" in haystack or "/pub/r-" in haystack:
        return "itu-r"
    return "itu"


def infer_tags(item: ManifestItem, text: str) -> list[str]:
    haystack = " ".join([item.url, item.source_page, item.source_link_text, text[:2000]]).casefold()
    tags = [source_sector_tag(item)]
    tag_rules = [
        ("rnss", "rnss"),
        ("br-ific", "br ific"),
        ("br-ific", "brific"),
        ("space-service", "space service"),
        ("space-service", "space services"),
        ("satellite-filing", "satellite network"),
        ("coordination", "coordination"),
        ("notification", "notification"),
        ("mifr", "mifr"),
        ("interference", "interference"),
        ("frequency-band", "frequency"),
        ("radio-regulations", "radio regulations"),
        ("article-9", "article 9"),
        ("article-11", "article 11"),
    ]
    for tag, needle in tag_rules:
        if needle in haystack and tag not in tags:
            tags.append(tag)
    return tags


def yaml_list(values: list[str]) -> str:
    return "[" + ", ".join(values) + "]"


def yaml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def markdown_escape(value: str) -> str:
    return value.replace("\n", " ").strip()


def display_path(path: Path, repo_root: Path) -> str:
    try:
        return path.resolve().relative_to(repo_root).as_posix()
    except ValueError:
        return path.as_posix()


def file_type_label(item: ManifestItem) -> str:
    extension = item.path.suffix.lower().lstrip(".")
    if extension:
        return extension.upper()
    if item.content_type:
        return item.content_type
    return "unknown"


def source_organization(item: ManifestItem) -> str:
    haystack = " ".join([item.url, item.source_page, item.source_link_text]).casefold()
    if "itu-t" in haystack or "/dms_pub/itu-t" in haystack or "/pub/t-" in haystack:
        return "ITU-T"
    if "itu-d" in haystack or "/dms_pub/itu-d" in haystack or "/pub/d-" in haystack:
        return "ITU-D"
    if "itu-r" in haystack or "/dms_pub/itu-r" in haystack or "/pub/r-" in haystack:
        return "ITU-R"
    if "itu.int" in haystack:
        return "ITU"
    return "unknown"


def publication_date_candidate(item: ManifestItem, text: str) -> str:
    text_prefix = text[:5000]
    month_year = re.search(r"\((0[1-9]|1[0-2])/(20\d{2})\)", text_prefix)
    if month_year:
        month, year = month_year.groups()
        return f"{year}-{month} (month only; verify against source)"

    values = [item.path.name, item.url, text_prefix]
    link_title = item.source_link_text.strip()
    if link_title and normalize_for_title(link_title) not in GENERIC_LINK_TITLES:
        values.append(link_title)

    for value in values:
        match = re.search(r"\b(20\d{2}|19\d{2})[-_/ ](0[1-9]|1[0-2])[-_/ ]([0-2]\d|3[01])\b", value)
        if match:
            return "-".join(match.groups())
        match = re.search(r"\b(20\d{2})(0[1-9]|1[0-2])\b", value)
        if match:
            year, month = match.groups()
            return f"{year}-{month} (month only; verify against source)"
        match = re.search(r"\b(20\d{2}|19\d{2})\b", value)
        if match:
            return f"{match.group(1)} (year only; verify against source)"
    return "not identified"


def unique_preserving_order(values: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    results: list[str] = []
    for value in values:
        normalized = re.sub(r"\s+", " ", value).strip()
        key = normalized.casefold()
        if normalized and key not in seen:
            seen.add(key)
            results.append(normalized)
    return results


def candidate_reference_lines(text: str, limit: int = 12) -> list[str]:
    if not text:
        return []
    pattern = re.compile("|".join(KEY_REFERENCE_PATTERNS), re.IGNORECASE)
    candidates: list[str] = []
    for raw_line in text.splitlines():
        line = re.sub(r"\s+", " ", raw_line).strip()
        if 20 <= len(line) <= 320 and pattern.search(line):
            candidates.append(line)
        if len(candidates) >= limit:
            break
    return unique_preserving_order(candidates)[:limit]


def involved_entities(item: ManifestItem, text: str) -> list[str]:
    haystack = "\n".join([item.url, item.source_page, item.source_link_text, text[:5000]])
    entities: list[str] = []
    for label, pattern in ENTITY_PATTERNS:
        if re.search(pattern, haystack, re.IGNORECASE):
            entities.append(label)
    return unique_preserving_order(entities)[:12]


def related_concepts(tags: list[str]) -> list[str]:
    labels = {
        "br-ific": "[[concepts/brific-space-services]]",
        "space-service": "[[concepts/space-networks-regulatory-hub]]",
        "satellite-filing": "卫星网络申报",
        "coordination": "协调程序",
        "notification": "通知程序",
        "mifr": "Master International Frequency Register",
        "interference": "干扰管理",
        "frequency-band": "频段和分配",
        "radio-regulations": "Radio Regulations",
        "article-9": "Article 9 程序",
        "article-11": "Article 11 程序",
    }
    concepts = [labels[tag] for tag in tags if tag in labels]
    return concepts or ["待后续分析确定"]


def markdown_bullets(values: list[str], empty: str) -> list[str]:
    if not values:
        return [f"- {empty}"]
    return [f"- {value}" for value in values]


def one_sentence_summary(item: ManifestItem, title: str) -> str:
    organization = source_organization(item)
    return (
        f"{title} 是已下载的 {organization} 来源文件，记录用于后续 ITU 卫星监管分析；"
        "实质性结论仍需对照抽取文本进一步核查。"
    )


def parsed_page_markdown(
    item: ManifestItem,
    extraction: Extraction,
    title: str,
    slug: str,
    today: str,
    repo_root: Path,
) -> str:
    tags = infer_tags(item, extraction.text)
    references = candidate_reference_lines(extraction.text)
    entities = involved_entities(item, extraction.text)
    text = extraction.text
    truncated_note = ""
    if len(text) > MAX_PARSED_TEXT_CHARS:
        text = text[:MAX_PARSED_TEXT_CHARS].rstrip()
        truncated_note = f"\n\n[为便于 Markdown 存储，已在 {MAX_PARSED_TEXT_CHARS} 字符处截断。完整内容请查看 extracted text。]"

    lines = [
        "---",
        f"title: {yaml_string(title + ' 解析文本')}",
        f"created: {today}",
        f"updated: {today}",
        "type: raw_source",
        f"tags: {yaml_list(tags)}",
        "sources: []",
        "confidence: medium",
        "---",
        "",
        f"# {title} 解析文本",
        "",
        "## 来源元数据",
        f"- Source URL: {item.url}",
        f"- Source page: {item.source_page}",
        f"- 下载文件: {display_path(item.path, repo_root)}",
        f"- 文件类型: {file_type_label(item)}",
        f"- 来源机构: {source_organization(item)}",
        f"- 发布日期候选: {publication_date_candidate(item, extraction.text)}",
        f"- SHA256: {item.sha256 or 'unknown'}",
        f"- 抽取状态: {extraction.status} via {extraction.method}",
        "",
        "## 候选关键引用",
        *markdown_bullets(references, "规则化处理未检测到候选条款或技术引用。"),
        "",
        "## 候选实体",
        *markdown_bullets(entities, "规则化处理未检测到实体。"),
        "",
        "## 完整抽取文本",
        text if text else f"没有可用的抽取文本。抽取说明: {markdown_escape(extraction.error)}",
        truncated_note,
        "",
    ]
    return "\n".join(lines)


def raw_page_markdown(
    item: ManifestItem,
    extraction: Extraction,
    extracted_path: Path | None,
    parsed_path: Path | None,
    title: str,
    slug: str,
    today: str,
    repo_root: Path,
) -> str:
    tags = infer_tags(item, extraction.text)
    lines = first_nonempty_lines(extraction.text)
    references = candidate_reference_lines(extraction.text)
    entities = involved_entities(item, extraction.text)
    concepts = related_concepts(tags)
    excerpt = "\n".join(lines)
    if len(excerpt) > MAX_RAW_EXCERPT_CHARS:
        excerpt = excerpt[:MAX_RAW_EXCERPT_CHARS].rstrip() + "..."

    relative_download = display_path(item.path, repo_root)
    relative_extract = display_path(extracted_path, repo_root) if extracted_path else ""
    relative_parsed = display_path(parsed_path, repo_root) if parsed_path else ""
    size = item.size_bytes if item.size_bytes is not None else "unknown"
    sha = item.sha256 or "unknown"

    return "\n".join(
        [
            "---",
            f"title: {yaml_string(title)}",
            f"created: {today}",
            f"updated: {today}",
            "type: raw_source",
            f"tags: {yaml_list(tags)}",
            "sources: []",
            "confidence: medium",
            "---",
            "",
            f"# {title}",
            "",
            "## 文档元数据",
            f"- 文档标题: {title}",
            f"- 来源机构: {source_organization(item)}",
            f"- 发布日期: {publication_date_candidate(item, extraction.text)}",
            f"- 文件类型: {file_type_label(item)}",
            f"- Source URL: {item.url}",
            f"- Source page: {item.source_page}",
            f"- 下载文件: {relative_download}",
            f"- 抽取文本: {relative_extract or 'not available'}",
            f"- 解析文本页面: {relative_parsed or 'not available'}",
            f"- Content type: {item.content_type or 'unknown'}",
            f"- Size: {size} bytes",
            f"- SHA256: {sha}",
            f"- Collection timestamp: {item.downloaded_at or 'unknown'}",
            f"- Ingest page slug: raw/{slug}",
            "",
            "## 一句话导读",
            one_sentence_summary(item, title),
            "",
            "## 原始记录说明",
            f"- 本页记录本地 ITU collection workflow 下载的官方 ITU 来源文件。",
            f"- 文本抽取状态: {extraction.status} via {extraction.method}.",
            f"- 相关 wiki 链接: [[index]], [[log]]",
            "",
            "## 核心内容",
            "以下内容来自抽取文本预览，不是完整分析摘要。",
            "",
            excerpt if excerpt else f"没有可用的文本预览。抽取说明: {markdown_escape(extraction.error)}",
            "",
            "## 候选条款或技术点",
            *markdown_bullets(references, "规则化处理未检测到候选条款或技术引用。"),
            "",
            "## 涉及概念",
            *markdown_bullets(concepts, "规则化处理未检测到概念。"),
            "",
            "## 涉及机构或实体",
            *markdown_bullets(entities, "规则化处理未检测到实体。"),
            "",
            "## 可能影响",
            "- 在得出监管结论前，需要后续分析 pass。",
            "- 候选影响应对照完整抽取文本和相关 ITU 来源文件核查。",
            "",
            "## Provenance Observations",
            f"- 文件发现自官方 ITU 页面: {item.source_page}.",
            f"- 下载文件 URL: {item.url}.",
            f"- 本地 manifest 记录 SHA256 `{sha}`。",
            "",
            "## 待核查问题",
            "- 在后续分析 pass 中识别该文件在 ITU-R 监管程序中的准确作用。",
            "- 判断该来源应更新现有 concept 页面，还是创建新的 concept/entity 页面。",
            "- 对照官方 ITU 来源核查发布日期、文档版本和是否被后续文件替代。",
            "",
        ]
    )


def write_report_entry(path: Path, entry: dict[str, object]) -> None:
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")


def existing_report_slugs(report_path: Path) -> dict[str, str]:
    if not report_path.exists():
        return {}
    slugs: dict[str, str] = {}
    for entry in read_jsonl(report_path):
        url = str(entry.get("url", ""))
        slug = str(entry.get("slug", ""))
        if url and slug:
            slugs[url] = slug
    return slugs


def page_count(repo_root: Path) -> int:
    count = 0
    for directory in ("raw", "entities", "concepts", "comparisons", "queries"):
        root = repo_root / directory
        if root.exists():
            count += len(list(root.glob("*.md")))
    return count


def update_index(repo_root: Path, page_entries: list[tuple[str, str]]) -> None:
    if not page_entries:
        return
    index_path = repo_root / "index.md"
    text = index_path.read_text(encoding="utf-8")
    today = dt.date.today().isoformat()
    text = re.sub(r"Last updated: [0-9-]+", f"Last updated: {today}", text)
    text = re.sub(r"Total pages: [0-9]+", f"Total pages: {page_count(repo_root)}", text)

    existing_lines = set(text.splitlines())
    new_lines = [
        f"- [[raw/{slug}]] - 已下载 ITU 来源文件：{title}"
        for slug, title in page_entries
        if f"- [[raw/{slug}]] - 已下载 ITU 来源文件：{title}" not in existing_lines
    ]
    if not new_lines:
        index_path.write_text(text, encoding="utf-8")
        return

    marker = "\n## 实体" if "\n## 实体" in text else "\n## Entities"
    insertion = "\n".join(new_lines) + "\n"
    if marker in text:
        text = text.replace(marker, insertion + marker, 1)
    else:
        text = text.rstrip() + "\n\n## 原始来源\n\n" + insertion
    index_path.write_text(text, encoding="utf-8")


def update_log(repo_root: Path, manifest_path: Path, page_entries: list[tuple[str, str]], report_path: Path) -> None:
    log_path = repo_root / "log.md"
    today = dt.date.today().isoformat()
    lines = [
        "",
        f"## [{today}] ingest | ITU manifest raw-source ingest",
        f"- Source manifest: {manifest_path}",
        f"- Ingest report: {report_path}",
        f"- Created raw pages: {len(page_entries)}",
    ]
    for slug, title in page_entries:
        lines.append(f"- Created: raw/{slug}.md ({title})")
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="downloads/itu/<timestamp>/manifest.jsonl 的路径。")
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--extract-dir", type=Path, default=None)
    parser.add_argument("--parsed-dir", type=Path, default=None)
    parser.add_argument("--report", type=Path, default=None)
    parser.add_argument("--create-raw-pages", action="store_true")
    parser.add_argument("--no-write-parsed", action="store_true")
    parser.add_argument(
        "--include-path-pattern",
        action="append",
        default=[],
        help="只处理本地路径、文件名、URL、来源页、链接文本或 content type 匹配该 Python 正则表达式的 manifest item；可重复传入。",
    )
    parser.add_argument(
        "--exclude-path-pattern",
        action="append",
        default=[],
        help="跳过本地路径、文件名、URL、来源页、链接文本或 content type 匹配该 Python 正则表达式的 manifest item；可重复传入。",
    )
    parser.add_argument("--no-update-index", action="store_true")
    parser.add_argument("--no-update-log", action="store_true")
    parser.add_argument("--overwrite", action="store_true", help="覆盖已生成的 raw 页面和抽取文本文件。")
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    manifest_path = args.manifest.resolve()
    extract_dir = args.extract_dir or (manifest_path.parent / "extracted")
    parsed_dir = args.parsed_dir or (manifest_path.parent / "parsed")
    report_path = args.report or (manifest_path.parent / "ingest-report.jsonl")
    extract_dir.mkdir(parents=True, exist_ok=True)
    if not args.no_write_parsed:
        parsed_dir.mkdir(parents=True, exist_ok=True)
    preserved_slugs = existing_report_slugs(report_path) if args.overwrite else {}
    if args.overwrite and report_path.exists():
        report_path.unlink()

    all_items = load_manifest(manifest_path, repo_root)
    if not all_items:
        raise SystemExit(f"No downloaded items found in {manifest_path}")
    items, skipped_items = filter_manifest_items(
        all_items,
        include_path_patterns=args.include_path_pattern,
        exclude_path_patterns=args.exclude_path_pattern,
    )
    if not items:
        raise SystemExit(f"No downloaded items matched filters in {manifest_path}")
    skipped_report_path = report_path.with_name(f"{report_path.stem}-skipped{report_path.suffix}")
    if args.overwrite and skipped_report_path.exists():
        skipped_report_path.unlink()
    for skipped in skipped_items:
        write_report_entry(
            skipped_report_path,
            {
                "url": skipped.url,
                "source_page": skipped.source_page,
                "path": os.fspath(skipped.path),
                "title": title_from_item(skipped),
                "status": "skipped_by_filter",
            },
        )

    raw_dir = repo_root / "raw"
    if args.create_raw_pages:
        raw_dir.mkdir(parents=True, exist_ok=True)

    used_slugs = {path.stem for path in raw_dir.glob("*.md")} if raw_dir.exists() else set()
    if args.overwrite:
        used_slugs.difference_update(preserved_slugs.values())
    page_entries: list[tuple[str, str]] = []
    extracted_count = 0
    error_count = 0
    unsupported_count = 0
    today = dt.date.today().isoformat()

    for item in items:
        title = title_from_item(item)
        base_slug = slugify(title)
        preserved_slug = preserved_slugs.get(item.url, "")
        if preserved_slug and preserved_slug not in used_slugs:
            slug = preserved_slug
            used_slugs.add(slug)
        else:
            slug = unique_slug(base_slug, used_slugs, item.url)
        try:
            extraction = extract_file(item.path)
        except Exception as exc:  # 避免单个损坏文件中断整个批次。
            extraction = Extraction("error", "", "extractor", str(exc))
        if extraction.text:
            extraction = Extraction(
                extraction.status,
                clean_extracted_text(extraction.text),
                extraction.method,
                extraction.error,
            )
        if extraction.status == "extracted":
            extracted_count += 1
        elif extraction.status == "unsupported":
            unsupported_count += 1
        else:
            error_count += 1

        extracted_path: Path | None = None
        if extraction.text:
            extracted_path = extract_dir / f"{slug}.txt"
            if extracted_path.exists() and not args.overwrite:
                extracted_path = extract_dir / f"{slug}-{hashlib.sha256(item.url.encode('utf-8')).hexdigest()[:8]}.txt"
            extracted_path.write_text(extraction.text, encoding="utf-8")

        parsed_path: Path | None = None
        if not args.no_write_parsed:
            parsed_path = parsed_dir / f"{slug}.md"
            if parsed_path.exists() and not args.overwrite:
                parsed_path = parsed_dir / f"{slug}-{hashlib.sha256(item.url.encode('utf-8')).hexdigest()[:8]}.md"
            parsed_path.write_text(
                parsed_page_markdown(item, extraction, title, slug, today, repo_root),
                encoding="utf-8",
            )

        raw_page_path: Path | None = None
        if args.create_raw_pages:
            raw_page_path = raw_dir / f"{slug}.md"
            if raw_page_path.exists() and not args.overwrite:
                raw_page_path = raw_dir / f"{slug}-{hashlib.sha256(item.url.encode('utf-8')).hexdigest()[:8]}.md"
                slug = raw_page_path.stem
            raw_page_path.write_text(
                raw_page_markdown(item, extraction, extracted_path, parsed_path, title, slug, today, repo_root),
                encoding="utf-8",
            )
            page_entries.append((slug, title))

        write_report_entry(
            report_path,
            {
                "url": item.url,
                "source_page": item.source_page,
                "path": os.fspath(item.path),
                "title": title,
                "slug": slug,
                "extraction_status": extraction.status,
                "extraction_method": extraction.method,
                "extraction_error": extraction.error,
                "extracted_text_path": os.fspath(extracted_path) if extracted_path else "",
                "parsed_text_path": os.fspath(parsed_path) if parsed_path else "",
                "raw_page_path": os.fspath(raw_page_path) if raw_page_path else "",
                "text_characters": len(extraction.text),
            },
        )

    if args.create_raw_pages and not args.no_update_index:
        update_index(repo_root, page_entries)
    if args.create_raw_pages and not args.no_update_log:
        update_log(repo_root, manifest_path, page_entries, report_path)

    print(f"manifest items: {len(items)}")
    print(f"skipped by filters: {len(skipped_items)}")
    print(f"extracted: {extracted_count}")
    print(f"unsupported: {unsupported_count}")
    print(f"errors: {error_count}")
    print(f"report: {report_path}")
    if skipped_items:
        print(f"skipped report: {skipped_report_path}")
    if not args.no_write_parsed:
        print(f"parsed dir: {parsed_dir}")
    if args.create_raw_pages:
        print(f"raw pages: {len(page_entries)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
