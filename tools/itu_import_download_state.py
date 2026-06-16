#!/usr/bin/env python3
"""
将已有 manifest.jsonl 导入长期下载状态文件。

用途：在新增 `--skip-known` 增量下载机制后，把历史下载批次登记到
`downloads/itu/download_state.jsonl`，避免后续定时任务重复下载旧 URL。
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
from pathlib import Path


def read_jsonl(path: Path) -> list[dict[str, object]]:
    items: list[dict[str, object]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                items.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise SystemExit(f"invalid JSONL {path}:{line_number}: {exc}") from exc
    return items


def load_known_success_urls(state_path: Path) -> set[str]:
    if not state_path.exists():
        return set()
    known: set[str] = set()
    for item in read_jsonl(state_path):
        url = item.get("url")
        if isinstance(url, str) and item.get("status") == "downloaded":
            known.add(url)
    return known


def append_jsonl(path: Path, entries: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        for entry in entries:
            handle.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")


def import_manifest(manifest_path: Path, state_path: Path, known_urls: set[str]) -> tuple[int, int]:
    imported: list[dict[str, object]] = []
    skipped = 0
    recorded_at = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    for item in read_jsonl(manifest_path):
        url = item.get("url")
        if not isinstance(url, str) or item.get("status") != "downloaded":
            skipped += 1
            continue
        if url in known_urls:
            skipped += 1
            continue

        state_entry = dict(item)
        state_entry.update(
            {
                "state_recorded_at": recorded_at,
                "run_dir": os.fspath(manifest_path.parent),
                "manifest_path": os.fspath(manifest_path),
            }
        )
        imported.append(state_entry)
        known_urls.add(url)

    append_jsonl(state_path, imported)
    return len(imported), skipped


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", nargs="+", type=Path, help="一个或多个历史 manifest.jsonl。")
    parser.add_argument(
        "--state-file",
        type=Path,
        default=Path("downloads/itu/download_state.jsonl"),
        help="要写入的长期下载状态 JSONL。",
    )
    args = parser.parse_args()

    known_urls = load_known_success_urls(args.state_file)
    total_imported = 0
    total_skipped = 0
    for manifest_path in args.manifest:
        imported, skipped = import_manifest(manifest_path, args.state_file, known_urls)
        total_imported += imported
        total_skipped += skipped
        print(f"manifest: {manifest_path} imported={imported} skipped={skipped}")

    print(f"state: {args.state_file}")
    print(f"total imported: {total_imported}")
    print(f"total skipped: {total_skipped}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
