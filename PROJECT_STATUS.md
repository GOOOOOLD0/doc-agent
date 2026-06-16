# ITU LLM Wiki 项目状态

更新时间: 2026-06-16

## 项目目标

本项目用于自动收集、下载、解析 ITU 官网公开文件，并把结果整理为 Markdown wiki。当前工作重点是用 Hermes agent 调用本地确定性工具，从受控 seed 页面出发，增量发现公开文件，下载到本地，再抽取文本并生成 `raw/` wiki 页面。

## 当前结论

第一轮受控爬取已经完成。项目已经覆盖用户筛选出的主要 ITU-R、ITU-T、ITU-D、Publications Hub、News、Events、RNSS 等入口，并对宽入口做了 dry-run、范围收紧和增量下载。

当前本地统计:

| 项目 | 数量 |
| --- | ---: |
| 配置 seed | 19 |
| raw wiki 页面 | 960 |
| concept 页面 | 3 |
| 增量状态记录 | 1090 |
| 下载 manifest 批次 | 28 |
| ingest report 批次 | 32 |

质量检查结果:

- `tools/itu_download_agent.py` 和 `tools/itu_ingest_manifest.py` 通过 Python 编译检查。
- `tools/itu_sources.json` 和 `tools/hermes_tool_contract.json` 通过 JSON 校验。
- `raw/` 没有空文件。
- `raw/` 没有重复 slug。
- `raw/`、`index.md` 和最近批次 parsed/extracted 中没有 `unsupported`、`missing PDF extractor` 或 `�` 乱码占位符。
- 已生成 `indexes/` 二级索引，用于按部门、文件类型、年份和标签浏览 raw 页面；RNSS 在部门索引中归入 ITU-R，并在标签索引中保留 `rnss` 专题入口。
- macOS launchd 已切换为 `daily-light` 定时任务，默认每天 09:30 运行轻量增量检查。

## 已实现能力

下载与发现:

- 从 seed 页面出发发现 ITU 官网文件。
- 支持 dry-run，不下载，只输出发现文件 JSONL。
- 支持 `--trace-pages` 输出实际访问过的页面。
- 支持 `--depth`、`--max-pages`、`--max-files` 防止无边界爬取。
- 支持 `--include-url-prefix`、`--exclude-url-pattern` 控制页面范围。
- 支持 `--include-file-pattern`、`--exclude-file-pattern` 控制文件类型或路径。
- 支持 `--follow-keyword` 主题过滤。
- 支持中文/英文过滤: `--language-code C --language-code E`。
- 支持同一文档同时存在 Word 和 PDF 时优先 Word: `--prefer-word-over-pdf`。
- 支持增量下载: `--skip-known` 读取 `downloads/itu/download_state.jsonl`。
- 支持 `daily-light` 日常巡检 profile：只检查重点出版物入口，并默认排除 ZIP/MDB 数据包；RNSS 保留为按需运行的专题 seed。
- 支持 ITU Hub publication 页面自动映射到旧版 `/pub/<publication-id>` 详情页，以发现公开 `dms_pub` 文件链接。

处理与入库:

- 生成 `manifest.jsonl`，记录 URL、来源页、本地路径、content type、大小、SHA256 和状态。
- 支持 PDF 文本抽取。Codex 本地使用 bundled Python + `pypdf`。
- 支持 DOCX 文本抽取。macOS 可用 `textutil`，也有 DOCX stdlib fallback。
- 生成 extracted text、parsed Markdown 和 raw wiki 页面。
- raw 页面包含来源元数据、下载路径、SHA256、候选条款、实体和 provenance。
- 文本清洗会移除 PDF 抽取中的 U+FFFD 乱码占位符。
- `--overwrite` 已修复，不会误覆盖其他批次同名 raw 页面。

## Seed 覆盖表

| Seed | 入口 | 当前状态 | 说明 |
| --- | --- | --- | --- |
| `itu-r-home` | ITU-R 首页 | 已 dry-run + 定向下载 | 首页会暴露大量 Director speeches；正式下载只限 `/dms_pub/itu-r/opb/(hdb\|reg)/` 出版物，最近批次下载 7 个文件。 |
| `itu-r-publications` | ITU-R publications | 已下载/处理 | 已覆盖 Latest Recommendations 和相关出版物页；支持 `/rec/`、`/pub/`、`dms_pub`。 |
| `harmful-interference-rnss` | RNSS harmful interference 专题页 | 已下载/处理 | 下载 3 个 RNSS 相关 PDF。该页也可从 `itu-r-home --follow-keyword rnss` 跳转发现。 |
| `space-networks-hub` | Space Networks Hub | 已下载/处理 | 已处理空间网络监管 hub 相关公开文件。 |
| `brific-space-services` | BR IFIC Space Services | 已下载/处理 | 已下载/处理可访问文件；官方 401/404 保留为不可访问记录，不绕过权限。 |
| `itu-events` | ITU Events | 已 dry-run + 少量下载 | 事件入口发现 1 个公开 PDF，已生成 `raw/433330e.md`。 |
| `itu-r-software-publications` | ITU-R software publications | 已 dry-run/检查 | 未发现新的目标文档；排除软件包、数据库、安装包等非文档文件。 |
| `itu-r-space` | ITU-R Space Services | 已下载/处理 | 已处理空间业务、seminar、support 页面中受控发现的文件。 |
| `itu-r-terrestrial` | ITU-R Terrestrial Services | 已下载/处理 | 已完成第一轮受控处理。 |
| `itu-r-study-groups` | ITU-R Study Groups | 已下载/处理 | 已完成第一轮受控处理。 |
| `itu-d-regional-presence` | ITU-D Regional Presence | 已下载/处理 | 下载并处理 3 个目标文件。 |
| `itu-t-home` | ITU-T 首页 | 已 dry-run + 定向下载 | 首页暴露 CTO/SCV 历史会议材料；正式下载只限 `/dms_pub/itu-t/opb/res/`，最近下载 Resolution 68。 |
| `itu-t-publications` | ITU-T Publications | 已下载/处理 | 下载并处理 77 个文件。 |
| `itu-t-resources` | ITU-T Resources | 已下载/处理 | 下载并处理 25 个文件。 |
| `itu-t-study-groups-2025-2028` | ITU-T Study Groups 2025-2028 | 已下载/处理 | 下载并处理 23 个文件。 |
| `itu-d-home` | ITU-D 首页 | 已 dry-run/不下载 | 候选多为旧 WTDC、Year in Review、TIES protected、旧专题材料或 hub 新闻/隐私材料；已收紧排除规则。 |
| `itu-d-publications` | ITU-D Publications | 已下载/处理 | 下载并处理 25 个文件。 |
| `itu-news-hub` | ITU News Hub | 已 dry-run/不下载 | 当前新闻页未发现可下载公开文件；已排除 publications/events/membership/tag/category 等扩散分支。 |
| `itu-publications-hub` | ITU Publications Hub | 已下载/处理 | 已增加 Hub publication 到 `/pub/` 的映射；下载并处理 17 个文件。 |

## 关键产物

核心工具:

- `tools/itu_download_agent.py`：下载/发现主工具。
- `tools/itu_sources.json`：seed 配置和范围控制。
- `tools/hermes_itu_download.sh`：Hermes 调用下载工具的 wrapper。
- `tools/itu_ingest_manifest.py`：manifest 处理、文本抽取、raw 页面生成。
- `tools/hermes_itu_process_manifest.sh`：Hermes 调用 ingest 工具的 wrapper，支持 `PYTHON_BIN=...`。
- `tools/itu_build_indexes.py`：从 `raw/` 页面生成 `indexes/` 二级索引。
- `tools/itu_daily_update.sh`：按 seed 逐个执行增量下载，并可选处理新增 manifest；默认 `daily-light` profile 用于每天自动运行。
- `tools/launchd/com.itu-llm-wiki.daily-update.plist`：macOS launchd 定时任务模板。
- `tools/install_daily_update_launchd.sh`：安装、卸载、查看和手动触发 launchd 任务的 helper。

Wiki 产物:

- `index.md`：总索引。
- `log.md`：操作日志。
- `raw/`：自动生成的原始来源页。
- `concepts/`：概念页。
- `indexes/`：自动生成的二级索引。
- `SCHEMA.md`：wiki schema。

增量状态:

- `downloads/itu/download_state.jsonl`：已下载文件状态表，用于 `--skip-known`。

注意: `downloads/itu/*` 已在 `.gitignore` 中忽略。下载原件和抽取中间产物默认只保留本地，不建议直接上传 GitHub。

## 常用命令

启动 Hermes Docker:

```bash
docker run -it --rm \
  -v ~/.hermes:/opt/data \
  -v ~/itu-llm-wiki:/wiki \
  -e WIKI_PATH=/wiki \
  nousresearch/hermes-agent:latest
```

Hermes 内部应调用:

```bash
cd /wiki
tools/hermes_itu_download.sh --seed <seed-id> --dry-run --trace-pages
```

本机 dry-run 示例:

```bash
env WIKI_PATH=/Users/fish/itu-llm-wiki tools/hermes_itu_download.sh \
  --seed itu-publications-hub \
  --depth 3 \
  --max-pages 60 \
  --max-files 120 \
  --skip-known \
  --dry-run \
  --trace-pages
```

正式下载示例:

```bash
env WIKI_PATH=/Users/fish/itu-llm-wiki tools/hermes_itu_download.sh \
  --seed harmful-interference-rnss \
  --depth 1 \
  --max-pages 30 \
  --max-files 100 \
  --skip-known
```

处理 manifest 示例:

```bash
PYTHON_BIN=/Users/fish/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 \
env WIKI_PATH=/Users/fish/itu-llm-wiki tools/hermes_itu_process_manifest.sh \
  downloads/itu/<timestamp>/manifest.jsonl \
  --create-raw-pages \
  --extract-dir downloads/itu/<timestamp>/extracted \
  --parsed-dir downloads/itu/<timestamp>/parsed \
  --report downloads/itu/<timestamp>/ingest-report.jsonl \
  --overwrite
```

## 推荐工作流

1. 先选择 seed。
2. 对宽入口必须先 `--dry-run --trace-pages`。
3. 检查 visited pages 和 discovered file URLs。
4. 如果发现新闻、会员、历史会议、TIES protected、软件包等噪声，先加 exclude 规则。
5. 范围合理后去掉 `--dry-run` 正式下载。
6. 下载后处理 `downloads/itu/<timestamp>/manifest.jsonl`。
7. 跑质量检查，确认没有空页、重复 slug、unsupported、乱码。
8. 运行 `python3 tools/itu_build_indexes.py` 刷新二级索引。
9. 更新 `log.md` 或本状态文件。

## GitHub 上传建议

建议上传:

- `PROJECT_STATUS.md`
- `SCHEMA.md`
- `index.md`
- `log.md`
- `raw/`
- `concepts/`
- `indexes/`
- `tools/`
- `agents/`
- `.gitignore`

不建议上传:

- `downloads/itu/` 下载原件和抽取中间产物。
- `.DS_Store`
- `tmp/`
- 本地缓存或临时测试文件。

原因:

- ITU 原始 PDF/DOCX 文件数量多、体积大，容易让 Git 仓库变重。
- 大文件后续改动会让 Git 历史膨胀，不适合普通 GitHub 仓库。
- 现在 manifest、raw 页面和 SHA256 已经足够记录 provenance；需要时可用工具重新下载。

## 剩余建议

下一阶段不建议继续扩大爬取范围，而是进入整理和自动化:

- 二级索引已生成；后续可继续细化专题索引，例如 ITU-R Space、ITU-T Study Groups、ITU-D Publications。
- `tools/itu_daily_update.sh` 已增加；后续可接入 macOS launchd 或 cron，每天或隔天按重点 seed 运行 `--skip-known` 增量检查。
- macOS launchd 模板已增加；默认每天 09:30 运行 `tools/itu_daily_update.sh --profile daily-light --trace-pages --process`。
- 把部分宽入口拆成可选专题 seed，例如 ITU-R Director speeches、ITU-T CTO/SCV meeting materials、ITU-D old WTDC/Year in Review archive。
- 对核心 raw 页面做人工分析，逐步沉淀到 `concepts/`、`entities/` 和 `comparisons/`。
