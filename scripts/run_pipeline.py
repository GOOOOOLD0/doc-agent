"""按顺序执行下载、PDF 解析和 Wiki 入库三个步骤。"""

import csv
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = BASE_DIR / "scripts"
LOGS_DIR = BASE_DIR / "logs"
PIPELINE_LOG_PATH = LOGS_DIR / "pipeline_log.csv"

LOGS_DIR.mkdir(parents=True, exist_ok=True)


def subprocess_env() -> dict[str, str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    return env


def relative_path(path: Path) -> str:
    return path.relative_to(BASE_DIR).as_posix()


def ensure_trailing_newline(path: Path) -> None:
    if not path.exists() or path.stat().st_size == 0:
        return

    with path.open("rb+") as f:
        f.seek(-1, 2)
        if f.read(1) not in {b"\n", b"\r"}:
            f.write(b"\n")


def append_pipeline_log(step: str, status: str, message: str = "") -> None:
    file_exists = PIPELINE_LOG_PATH.exists()
    ensure_trailing_newline(PIPELINE_LOG_PATH)

    with PIPELINE_LOG_PATH.open("a", encoding="utf-8", newline="") as f:
        fieldnames = ["time", "step", "status", "message"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        writer.writerow(
            {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "step": step,
                "status": status,
                "message": message,
            }
        )


def run_script(script_name: str) -> bool:
    script_path = SCRIPTS_DIR / script_name

    if not script_path.exists():
        print(f"脚本不存在：{relative_path(script_path)}")
        append_pipeline_log(script_name, "failed", "script not found")
        return False

    print("=" * 80)
    print(f"开始执行：{script_name}")
    print("=" * 80)

    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=str(BASE_DIR),
            text=True,
            capture_output=True,
            encoding="utf-8",
            errors="ignore",
            env=subprocess_env(),
        )

        if result.stdout:
            print(result.stdout)

        if result.stderr:
            print("stderr:")
            print(result.stderr)

        if result.returncode == 0:
            print(f"执行成功：{script_name}")
            append_pipeline_log(script_name, "success", "")
            return True

        print(f"执行失败：{script_name}")
        append_pipeline_log(script_name, "failed", result.stderr or result.stdout)
        return False

    except Exception as e:
        print(f"执行异常：{script_name}")
        print(f"错误信息：{e}")
        append_pipeline_log(script_name, "failed", str(e))
        return False


def main() -> None:
    steps = [
        "collect_docs.py",
        "parse_pdf.py",
        "run_ingest.py",
    ]

    print(" PDF 指定链接处理 pipeline 开始。")

    for step in steps:
        success = run_script(step)

        if not success:
            print(f"流水线在 {step} 处失败，后续步骤停止。")
            sys.exit(1)

    print("=" * 80)
    print("PDF 指定链接处理 pipeline 全部完成。")
    print("=" * 80)


if __name__ == "__main__":
    main()