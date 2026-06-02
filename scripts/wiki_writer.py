"""提供 Wiki 文件写入、索引刷新和入库日志管理的辅助函数。"""

import csv
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

WIKI_DIR = BASE_DIR / "wiki"
WIKI_SOURCES_DIR = WIKI_DIR / "sources"
WIKI_CONCEPTS_DIR = WIKI_DIR / "concepts"
WIKI_REPORTS_DIR = WIKI_DIR / "reports"

LOGS_DIR = BASE_DIR / "logs"
INGEST_LOG_PATH = LOGS_DIR / "ingest_log.csv"

INDEX_PATH = WIKI_DIR / "index.md"


def init_dirs() -> None:
    WIKI_DIR.mkdir(parents=True, exist_ok=True)
    WIKI_SOURCES_DIR.mkdir(parents=True, exist_ok=True)
    WIKI_CONCEPTS_DIR.mkdir(parents=True, exist_ok=True)
    WIKI_REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)


def safe_filename(name: str) -> str:
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, "_")
    return name.strip()


def relative_path(path: Path) -> str:
    return path.relative_to(BASE_DIR).as_posix()


def load_processed_files() -> set[str]:
    if not INGEST_LOG_PATH.exists():
        return set()

    processed_files = set()

    with INGEST_LOG_PATH.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)

        for row in reader:
            if row.get("source_file") and row.get("status") == "success":
                processed_files.add(row["source_file"])

    return processed_files


def save_wiki_page(document_name: str, content: str) -> Path:
    safe_name = safe_filename(document_name)
    output_path = WIKI_SOURCES_DIR / f"{safe_name}.md"
    output_path.write_text(content, encoding="utf-8")
    return output_path


def append_log(source_file: str, wiki_file: Path | str, status: str, message: str = "") -> None:
    file_exists = INGEST_LOG_PATH.exists()
    wiki_file_value = relative_path(wiki_file) if isinstance(wiki_file, Path) else wiki_file

    with INGEST_LOG_PATH.open("a", encoding="utf-8", newline="") as f:
        fieldnames = ["time", "source_file", "wiki_file", "status", "message"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        writer.writerow(
            {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "source_file": source_file,
                "wiki_file": wiki_file_value,
                "status": status,
                "message": message,
            }
        )


def update_index() -> None:
    source_files = sorted(WIKI_SOURCES_DIR.glob("*.md"))

    lines = []
    lines.append("# AI Doc Agent Wiki")
    lines.append("")
    lines.append("这是一个用于官方文档收集、整理和分析的本地知识库。")
    lines.append("")
    lines.append("## Source Pages")
    lines.append("")

    if not source_files:
        lines.append("暂无文档。")
    else:
        for path in source_files:
            relative_path = path.relative_to(WIKI_DIR).as_posix()
            lines.append(f"- [{path.stem}]({relative_path})")

    lines.append("")
    lines.append("## Concept Pages")
    lines.append("")
    lines.append("暂未自动生成。")
    lines.append("")
    lines.append("## Reports")
    lines.append("")
    lines.append("暂未自动生成。")
    lines.append("")

    INDEX_PATH.write_text("\n".join(lines), encoding="utf-8")