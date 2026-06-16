# ITU LLM Wiki

本项目用于自动收集、下载、解析 ITU 官网公开文件，并整理成可追溯的 Markdown wiki。

当前重点是用确定性工具配合 Hermes agent，从受控 seed 页面出发，增量发现公开文件，下载到本地，抽取文本并生成 `raw/` wiki 页面。

## 当前状态

详见 [PROJECT_STATUS.md](PROJECT_STATUS.md)。

当前已完成：

- 19 个 ITU seed 入口配置。
- 960 个 raw wiki 页面。
- ITU-R、ITU-T、ITU-D、RNSS、Publications Hub 等主要入口的第一轮受控爬取。
- PDF/DOCX 文本抽取和 raw 页面生成。
- `indexes/` 二级索引，可按部门、文件类型、年份、标签浏览。
- macOS launchd 定时任务模板，每天 09:30 运行轻量增量检查。

## 重要目录

- `tools/`：下载、处理、索引和定时更新工具。
- `raw/`：自动生成的官方来源记录页。
- `indexes/`：自动生成的二级索引。
- `concepts/`：人工沉淀的概念页。
- `agents/`：Hermes agent 行为说明。
- `downloads/`：本地下载原件和中间产物，默认不上传 Git。

## 日常更新

自动更新由 macOS launchd 调用：

```bash
tools/itu_daily_update.sh --profile daily-light --trace-pages --process
```

`daily-light` 只巡检重点出版物入口：

- `itu-r-publications`
- `itu-t-publications`
- `itu-d-publications`
- `itu-publications-hub`

RNSS 保留为按需专题 seed，不参与每日自动巡检。

## 常用命令

查看 seed：

```bash
python3 tools/itu_download_agent.py --list-seeds
```

预览日常更新：

```bash
tools/itu_daily_update.sh --profile daily-light --dry-run --trace-pages
```

刷新二级索引：

```bash
python3 tools/itu_build_indexes.py
```

查看定时任务：

```bash
tools/install_daily_update_launchd.sh status
```

## 上传说明

建议上传代码、Markdown wiki、索引和配置文件。

不建议上传：

- `downloads/itu/` 下载原件和抽取中间产物。
- `logs/`
- `.DS_Store`
- `__pycache__/`

这些内容已在 `.gitignore` 中排除。
