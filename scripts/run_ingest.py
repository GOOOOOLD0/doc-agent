"""
读取 parsed Markdown, 调用大模型生成结构化 Wiki 页面并更新索引。
加了分块处理。
"""

from pathlib import Path
import time

from llm_client import call_llm
from wiki_writer import (
    init_dirs,
    load_processed_files,
    save_wiki_page,
    append_log,
    update_index,
    relative_path,
)


BASE_DIR = Path(__file__).resolve().parent.parent
PARSED_DIR = BASE_DIR / "parsed"


CHUNK_SIZE = 12000
CHUNK_OVERLAP = 800


def read_markdown_file(file_path: Path) -> str:
    try:
        return file_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return file_path.read_text(encoding="gbk", errors="ignore")


def split_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = min(start + chunk_size, text_length)
        chunk = text[start:end]
        chunks.append(chunk)

        if end == text_length:
            break

        start = end - overlap

    return chunks


def build_chunk_prompt(document_name: str, chunk_text: str, chunk_id: int, total_chunks: int) -> str:
    prompt = f"""你现在是一个官方文档分析 Agent。

下面是一篇长文档的第 {chunk_id}/{total_chunks} 个片段。
请只基于该片段内容，提取与 ITU、FCC、频率协调、卫星通信、频谱管理、NGSO/GSO 保护相关的信息。

要求：
1. 不要编造片段中没有的信息。
2. 如果片段中没有相关信息，请写“本片段未明确”。
3. 保留条款编号、章节编号、文件编号、频段、机构名称、日期等关键信息。
4. 区分“文档事实”和“初步分析判断”。
5. 输出为简洁 Markdown。

文档名称：{document_name}

请按照下面结构输出：

## 片段 {chunk_id}/{total_chunks} 摘要

### 1. 本片段核心内容

### 2. 关键条款或关键观点

### 3. 涉及频率协调的信息

### 4. 涉及机构、国家或企业

### 5. 涉及概念

### 6. 可能影响

### 7. 待核查问题

下面是文档片段内容：

{chunk_text}
"""
    return prompt


def build_final_wiki_prompt(document_name: str, chunk_summaries: list[str]) -> str:
    summaries_text = "\n\n".join(chunk_summaries)

    prompt = f"""你现在是一个官方文档分析 Agent，任务是把一篇长文档的多个片段摘要，合并整理成一篇结构化 Wiki 页面。

注意：
下面不是原始全文，而是该文档分块后的多个片段摘要。
请基于这些片段摘要进行整合，不要编造摘要中没有的信息。

文档名称：{document_name}

总体要求：
1. 不要编造。
2. 如果无法判断发布时间、来源机构、文件类型等信息，请写“未明确”。
3. 保留条款编号、章节编号、文件编号、频段、机构名称、日期等关键信息。
4. 区分“文档事实”和“分析判断”。
5. 不确定的地方请标注“待核查”。
6. 输出内容应适合保存到 wiki/sources/ 目录。

请按照下面结构输出：

# {document_name}

## 1. 基本信息

- 文档名称：
- 来源机构：
- 发布时间：
- 文件类型：
- 原始文件名或来源链接：
- 涉及议题：
- 涉及频段：
- 涉及业务或系统：

## 2. 一句话总结

## 3. 文档事实

## 4. 核心内容

## 5. 关键条款或关键观点

## 6. 涉及概念

## 7. 涉及机构、国家或企业

## 8. 与频率协调相关的信息

请重点整理：
- 频率协调对象
- 保护对象
- 干扰约束
- 功率限制
- 申报或协调流程
- 适用范围
- 例外条件
- 生效时间或执行时间

## 9. 文档类型特有信息

## 10. 分析判断

## 11. 与其他文档的关系

## 12. 其他重要信息

## 13. 待核查问题

下面是各片段摘要：

{summaries_text}
"""
    return prompt


def process_document(document_name: str, document_text: str) -> str:
    chunks = split_text(document_text)

    if len(chunks) == 1:
        final_prompt = build_final_wiki_prompt(document_name, [document_text])
        return call_llm(final_prompt, max_output_tokens=4000)

    print(f"文档较长，已切分为 {len(chunks)} 个片段。")

    chunk_summaries = []

    for i, chunk in enumerate(chunks, start=1):
        print(f"正在处理片段 {i}/{len(chunks)} ...")

        chunk_prompt = build_chunk_prompt(
            document_name=document_name,
            chunk_text=chunk,
            chunk_id=i,
            total_chunks=len(chunks),
        )

        summary = call_llm(chunk_prompt, max_output_tokens=2500)
        chunk_summaries.append(summary)

        time.sleep(3)

    print("正在合并所有片段摘要，生成最终 Wiki 页面...")

    final_prompt = build_final_wiki_prompt(document_name, chunk_summaries)
    final_wiki = call_llm(final_prompt, max_output_tokens=5000)

    return final_wiki


def main() -> None:
    init_dirs()

    if not PARSED_DIR.exists():
        print(f"错误：parsed 文件夹不存在：{relative_path(PARSED_DIR)}")
        return

    parsed_files = sorted(PARSED_DIR.glob("*.md"))

    if not parsed_files:
        print(f"错误：没有找到 parsed Markdown 文件：{relative_path(PARSED_DIR)}")
        return

    processed_files = load_processed_files()

    for md_path in parsed_files:
        source_file = md_path.name

        if source_file in processed_files:
            print(f"跳过已处理文件：{source_file}")
            continue

        print(f"开始处理：{source_file}")

        try:
            document_name = md_path.stem
            document_text = read_markdown_file(md_path)

            wiki_content = process_document(document_name, document_text)
            wiki_path = save_wiki_page(document_name, wiki_content)

            append_log(
                source_file=source_file,
                wiki_file=wiki_path,
                status="success",
                message="",
            )

            print(f"已生成 Wiki 页面：{relative_path(wiki_path)}")

        except Exception as e:
            append_log(
                source_file=source_file,
                wiki_file="",
                status="failed",
                message=str(e),
            )

            print(f"处理失败：{source_file}")
            print(f"错误信息：{e}")

    update_index()
    print("index.md 已更新。")


if __name__ == "__main__":
    main()