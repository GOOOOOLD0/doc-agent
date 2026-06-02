"""将单个文档链接规范化后追加到 config/links.csv。"""

import argparse
import csv
import hashlib
from pathlib import Path
from urllib.parse import urlparse


BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = BASE_DIR / "config"
LINKS_PATH = CONFIG_DIR / "links.csv"


FIELDNAMES = ["title", "url", "source", "doc_type", "topic", "date"]


def relative_path(path: Path) -> str:
    return path.relative_to(BASE_DIR).as_posix()


def safe_filename(name: str) -> str:
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, "_")

    name = name.replace(" ", "_").strip()
    return name or "untitled"


def infer_doc_type(url: str) -> str:
    lower_url = url.lower()

    if lower_url.endswith(".pdf") or ".pdf" in lower_url:
        return "pdf"
    if lower_url.endswith(".docx") or ".docx" in lower_url:
        return "docx"
    if lower_url.endswith(".txt") or ".txt" in lower_url:
        return "txt"

    return "html"


def infer_title_from_url(url: str) -> str:
    path = urlparse(url).path
    filename = Path(path).stem

    if filename:
        return safe_filename(filename)

    short_hash = hashlib.md5(url.encode("utf-8")).hexdigest()[:8]
    return f"document_{short_hash}"


def ensure_links_file() -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    if not LINKS_PATH.exists():
        with LINKS_PATH.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()


def ensure_trailing_newline() -> None:
    if not LINKS_PATH.exists() or LINKS_PATH.stat().st_size == 0:
        return

    with LINKS_PATH.open("rb+") as f:
        f.seek(-1, 2)
        if f.read(1) not in {b"\n", b"\r"}:
            f.write(b"\n")


def load_existing_urls() -> set[str]:
    ensure_links_file()

    urls = set()

    with LINKS_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)

        for row in reader:
            url = row.get("url", "").strip()
            if url:
                urls.add(url)

    return urls


def append_link(
    title: str,
    url: str,
    source: str,
    doc_type: str,
    topic: str,
    date: str,
) -> bool:
    ensure_links_file()
    ensure_trailing_newline()

    existing_urls = load_existing_urls()

    if url in existing_urls:
        print(f"链接已存在于 links.csv，跳过写入：{url}")
        return False

    row = {
        "title": safe_filename(title),
        "url": url.strip(),
        "source": source.strip(),
        "doc_type": doc_type.strip().lower(),
        "topic": topic.strip(),
        "date": date.strip(),
    }

    with LINKS_PATH.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writerow(row)

    print(f"已写入 links.csv：{row['title']}")
    print(f"路径：{relative_path(LINKS_PATH)}")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Add one document link to config/links.csv")

    parser.add_argument("--url", required=True, help="Document URL")
    parser.add_argument("--title", default="", help="Document title")
    parser.add_argument("--source", default="Unknown", help="Source organization, e.g., FCC, ITU")
    parser.add_argument("--doc_type", default="", help="pdf/html/docx/txt")
    parser.add_argument("--topic", default="", help="Document topic")
    parser.add_argument("--date", default="", help="Document release date")

    args = parser.parse_args()

    url = args.url.strip()

    if not url:
        raise ValueError("URL 不能为空。")

    title = args.title.strip() or infer_title_from_url(url)
    doc_type = args.doc_type.strip() or infer_doc_type(url)

    append_link(
        title=title,
        url=url,
        source=args.source,
        doc_type=doc_type,
        topic=args.topic,
        date=args.date,
    )


if __name__ == "__main__":
    main()