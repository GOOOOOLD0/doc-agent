"""Hermes 调用入口：接收单个 PDF URL, 写入links.csv 并启动 run_pipeline。"""

import argparse
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = Path("scripts")
WIKI_SOURCES_DIR = Path("wiki") / "sources"
LOGS_DIR = Path("logs")
AGENT_RUNNER_LOG_PATH = LOGS_DIR / "agent_runner_log.txt"


def project_path(path: Path) -> Path:
    return PROJECT_ROOT / path


def display_path(path: Path) -> str:
    try:
        return str(path.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(path)


def subprocess_env() -> dict[str, str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    return env


def log(message: str) -> None:
    project_path(LOGS_DIR).mkdir(parents=True, exist_ok=True)

    time_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{time_str}] {message}"

    print(message)

    with project_path(AGENT_RUNNER_LOG_PATH).open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def extract_first_url(text: str) -> str:
    pattern = r"https?://[^\s，,。)）]+"
    matches = re.findall(pattern, text)
    return matches[0].strip() if matches else ""


def infer_source(url: str) -> str:
    lower_url = url.lower()

    if "fcc.gov" in lower_url:
        return "FCC"
    if "itu.int" in lower_url:
        return "ITU"
    if "ofcom.org.uk" in lower_url:
        return "Ofcom"

    return "Unknown"


def infer_doc_type(url: str) -> str:
    lower_url = url.lower()

    if ".pdf" in lower_url:
        return "pdf"
    if ".docx" in lower_url:
        return "docx"
    if ".txt" in lower_url:
        return "txt"

    return "html"


def infer_title(url: str) -> str:
    path = url.split("?")[0].rstrip("/")
    filename = Path(path).stem

    if filename:
        return filename.replace("-", "_")

    return "agent_added_document"


def run_command(command: list[str], step_name: str) -> bool:
    log("=" * 80)
    log(f"开始执行：{step_name}")
    log("=" * 80)

    try:
        result = subprocess.run(
            command,
            cwd=str(PROJECT_ROOT),
            text=True,
            capture_output=True,
            encoding="utf-8",
            errors="ignore",
            env=subprocess_env(),
        )

        if result.stdout:
            log(result.stdout)

        if result.stderr:
            log("stderr:")
            log(result.stderr)

        if result.returncode == 0:
            log(f"执行成功：{step_name}")
            return True

        log(f"执行失败：{step_name}")
        return False

    except Exception as e:
        log(f"执行异常：{step_name}")
        log(f"错误信息：{e}")
        return False


def list_recent_wiki_files(limit: int = 5) -> list[Path]:
    wiki_sources_path = project_path(WIKI_SOURCES_DIR)

    if not wiki_sources_path.exists():
        return []

    return sorted(
        wiki_sources_path.glob("*.md"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )[:limit]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the AI document processing pipeline for one document URL."
    )

    parser.add_argument(
        "--url",
        required=False,
        default="",
        help="PDF document URL to process.",
    )

    parser.add_argument(
        "--task",
        required=False,
        default="",
        help="Natural language task containing a document URL.",
    )

    parser.add_argument(
        "--topic",
        required=False,
        default="Agent Added PDF",
        help="Topic written into links.csv.",
    )

    parser.add_argument(
        "--date",
        required=False,
        default="",
        help="Document date written into links.csv.",
    )

    args = parser.parse_args()

    url = args.url.strip()

    if not url and args.task:
        url = extract_first_url(args.task)

    if not url:
        log("错误：未提供 URL。请使用 --url 或在 --task 中包含链接。")
        sys.exit(1)

    doc_type = infer_doc_type(url)

    if doc_type != "pdf":
        log(f"错误：当前最小 Hermes 接入版本只处理 PDF。识别到类型：{doc_type}")
        sys.exit(1)

    source = infer_source(url)
    title = infer_title(url)

    log("Hermes Agent Runner 开始处理任务。")
    log(f"URL：{url}")
    log(f"来源机构：{source}")
    log(f"文件类型：{doc_type}")
    log(f"标题：{title}")

    add_link_cmd = [
        sys.executable,
        str(SCRIPTS_DIR / "add_link.py"),
        "--title",
        title,
        "--url",
        url,
        "--source",
        source,
        "--doc_type",
        doc_type,
        "--topic",
        args.topic,
        "--date",
        args.date,
    ]

    if not run_command(add_link_cmd, "add_link.py"):
        log("任务失败：写入 links.csv 失败。")
        sys.exit(1)

    pipeline_cmd = [
        sys.executable,
        str(SCRIPTS_DIR / "run_pipeline.py"),
    ]

    if not run_command(pipeline_cmd, "run_pipeline.py"):
        log("任务失败：流水线执行失败。")
        sys.exit(1)

    recent_wikis = list_recent_wiki_files()

    log("=" * 80)
    log("任务完成。")
    log("=" * 80)

    if recent_wikis:
        log("最近生成或更新的 Wiki 文件：")
        for path in recent_wikis:
            log(display_path(path))
    else:
        log("警告：未找到 Wiki 文件，请检查 run_ingest.py 和 ingest_log.csv。")

    log("相关日志：")
    log(str(LOGS_DIR / "download_log.csv"))
    log(str(LOGS_DIR / "ingest_log.csv"))
    log(str(LOGS_DIR / "pipeline_log.csv"))
    log(str(AGENT_RUNNER_LOG_PATH))


if __name__ == "__main__":
    main()