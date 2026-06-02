"""批量解析 raw/pdf 中的 PDF, 并将提取文本保存为 parsed Markdown。"""

from pathlib import Path
import fitz  # pymupdf


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_PDF_DIR = BASE_DIR / "raw" / "pdf"
PARSED_DIR = BASE_DIR / "parsed"

PARSED_DIR.mkdir(parents=True, exist_ok=True)


def relative_path(path: Path) -> str:
    return path.relative_to(BASE_DIR).as_posix()


def parse_pdf(pdf_path: Path) -> str:
    doc = fitz.open(pdf_path)
    pages = []

    for i, page in enumerate(doc, start=1):
        text = page.get_text()
        pages.append(f"\n\n## Page {i}\n\n{text}")

    return "\n".join(pages)


def main() -> None:
    if not RAW_PDF_DIR.exists():
        print(f"PDF 文件夹不存在：{relative_path(RAW_PDF_DIR)}")
        return

    pdf_files = sorted(RAW_PDF_DIR.glob("*.pdf"))

    if not pdf_files:
        print(f"没有找到 PDF 文件：{relative_path(RAW_PDF_DIR)}")
        return

    for pdf_path in pdf_files:
        output_path = PARSED_DIR / f"{pdf_path.stem}.md"

        if output_path.exists():
            print(f"跳过已解析 PDF：{pdf_path.name}")
            continue

        print(f"正在解析 PDF：{pdf_path.name}")

        text = parse_pdf(pdf_path)

        content = f"""# {pdf_path.stem}

## Source Information

- File Name: {pdf_path.name}
- File Type: PDF
- Local Path: {relative_path(pdf_path)}

---

## Extracted Content

{text}
"""

        output_path.write_text(content, encoding="utf-8")

        print(f"已生成：{relative_path(output_path)}")

    print("PDF 解析完成。")


if __name__ == "__main__":
    main()