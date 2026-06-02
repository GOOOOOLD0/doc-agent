"""读取 config/links.csv, 下载未处理过的文档并记录下载状态。"""

import csv
import hashlib
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import requests


BASE_DIR = Path(__file__).resolve().parent.parent

LINKS_PATH = BASE_DIR / "config" / "links.csv"

RAW_PDF_DIR = BASE_DIR / "raw" / "pdf"
RAW_DOCX_DIR = BASE_DIR / "raw" / "docx"
RAW_HTML_DIR = BASE_DIR / "raw" / "html"
RAW_TXT_DIR = BASE_DIR / "raw" / "txt"

LOGS_DIR = BASE_DIR / "logs"
DOWNLOAD_LOG_PATH = LOGS_DIR / "download_log.csv"


def init_dirs() -> None:
    RAW_PDF_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DOCX_DIR.mkdir(parents=True, exist_ok=True)
    RAW_HTML_DIR.mkdir(parents=True, exist_ok=True)
    RAW_TXT_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)


def safe_filename(name: str) -> str:
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, "_")

    name = name.strip()
    if not name:
        name = "untitled"

    return name


def url_hash(url: str) -> str:
    return hashlib.md5(url.encode("utf-8")).hexdigest()[:8]


def relative_path(path: Path) -> str:
    return path.relative_to(BASE_DIR).as_posix()


def guess_suffix(url: str, doc_type: str) -> str:
    doc_type = doc_type.lower().strip()

    if doc_type == "pdf":
        return ".pdf"
    if doc_type == "docx":
        return ".docx"
    if doc_type == "html":
        return ".html"
    if doc_type == "txt":
        return ".txt"

    path = urlparse(url).path.lower()

    if path.endswith(".pdf"):
        return ".pdf"
    if path.endswith(".docx"):
        return ".docx"
    if path.endswith(".txt"):
        return ".txt"

    return ".html"


def get_target_dir(suffix: str) -> Path:
    if suffix == ".pdf":
        return RAW_PDF_DIR
    if suffix == ".docx":
        return RAW_DOCX_DIR
    if suffix == ".txt":
        return RAW_TXT_DIR

    return RAW_HTML_DIR


def load_downloaded_urls() -> set[str]:
    if not DOWNLOAD_LOG_PATH.exists():
        return set()

    downloaded_urls = set()

    with DOWNLOAD_LOG_PATH.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)

        for row in reader:
            if row.get("url") and row.get("status") == "success":
                downloaded_urls.add(row["url"])

    return downloaded_urls


def append_download_log(
    title: str,
    url: str,
    source: str,
    doc_type: str,
    local_path: str,
    status: str,
    message: str = "",
) -> None:
    file_exists = DOWNLOAD_LOG_PATH.exists()

    with DOWNLOAD_LOG_PATH.open("a", encoding="utf-8", newline="") as f:
        fieldnames = [
            "time",
            "title",
            "url",
            "source",
            "doc_type",
            "local_path",
            "status",
            "message",
        ]

        writer = csv.DictWriter(f, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        writer.writerow(
            {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "title": title,
                "url": url,
                "source": source,
                "doc_type": doc_type,
                "local_path": local_path,
                "status": status,
                "message": message,
            }
        )


def read_links() -> list[dict]:
    if not LINKS_PATH.exists():
        raise FileNotFoundError(f"links.csv 不存在：{relative_path(LINKS_PATH)}")

    with LINKS_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    required_fields = {"title", "url", "source", "doc_type", "topic", "date"}
    fieldnames = set(reader.fieldnames or [])

    missing_fields = required_fields - fieldnames
    if missing_fields:
        raise ValueError(f"links.csv 缺少字段：{missing_fields}")

    return rows


def download_one(row: dict, downloaded_urls: set[str]) -> None:
    title = safe_filename(row.get("title", "untitled"))
    url = row.get("url", "").strip()
    source = row.get("source", "").strip()
    doc_type = row.get("doc_type", "").strip().lower()

    if not url:
        print(f"跳过：{title}，URL 为空")
        append_download_log(title, url, source, doc_type, "", "failed", "URL 为空")
        return

    if url in downloaded_urls:
        print(f"跳过已下载：{title}")
        return

    suffix = guess_suffix(url, doc_type)
    target_dir = get_target_dir(suffix)

    output_path = target_dir / f"{title}_{url_hash(url)}{suffix}"

    print(f"开始下载：{title}")
    print(f"URL：{url}")

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0 Safari/537.36"
        )
    }

    try:
        response = requests.get(url, headers=headers, timeout=60)
        response.raise_for_status()

        if suffix in {".html", ".txt"}:
            response.encoding = response.encoding or "utf-8"
            output_path.write_text(response.text, encoding="utf-8")
        else:
            output_path.write_bytes(response.content)

        append_download_log(
            title=title,
            url=url,
            source=source,
            doc_type=doc_type,
            local_path=relative_path(output_path),
            status="success",
            message="",
        )

        print(f"下载完成：{relative_path(output_path)}")

    except Exception as e:
        append_download_log(
            title=title,
            url=url,
            source=source,
            doc_type=doc_type,
            local_path=relative_path(output_path),
            status="failed",
            message=str(e),
        )

        print(f"下载失败：{title}")
        print(f"错误信息：{e}")


def main() -> None:
    init_dirs()

    rows = read_links()
    downloaded_urls = load_downloaded_urls()

    if not rows:
        print("links.csv 中没有文档链接。")
        return

    for row in rows:
        download_one(row, downloaded_urls)

    print("文档下载流程完成。")


if __name__ == "__main__":
    main()