"""开发维护工具：删除 ingest_log.csv, 让文档可重新入库处理。"""

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
LOG_PATH = BASE_DIR / "logs" / "ingest_log.csv"


def relative_path(path: Path) -> str:
    return path.relative_to(BASE_DIR).as_posix()


def main() -> None:
    if LOG_PATH.exists():
        LOG_PATH.unlink()
        print(f"已删除日志文件：{relative_path(LOG_PATH)}")
    else:
        print("日志文件不存在，无需删除。")


if __name__ == "__main__":
    main()