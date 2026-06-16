# ITU 下载与处理工具

本目录提供 Hermes agent 可调用的确定性工具层。Agent 负责选择目标来源和范围；脚本负责发现、下载、抽取、记录 manifest 和生成 raw wiki 页面，避免在 LLM prompt 中临时拼接下载逻辑。

Hermes 集成文件：

- `agents/itu-file-collector.md`：agent 行为说明和命令模式。
- `tools/hermes_tool_contract.json`：暴露给 agent runtime 的工具契约。
- `tools/hermes_itu_download.sh`：Docker 友好的下载 wrapper，读取 `WIKI_PATH`。
- `tools/hermes_itu_download_latest.sh`：预设范围的 ITU-R 最新出版物下载 wrapper。
- `tools/hermes_itu_process_manifest.sh`：Docker 友好的 manifest 处理 wrapper。
- `tools/itu_ingest_manifest.py`：下载后的文本抽取和 raw-source 页面 ingest。
- `tools/itu_import_download_state.py`：把历史 manifest 导入长期增量下载状态。
- `tools/itu_build_indexes.py`：从 `raw/` 页面生成 `indexes/` 二级索引。
- `tools/itu_daily_update.sh`：按 seed 逐个执行增量下载，并可选处理新增 manifest。

Hermes 在 Docker 中运行且 wiki 挂载到 `/wiki` 时，可使用：

```bash
tools/hermes_itu_download.sh --seed itu-r-publications --follow-keyword R-REC- --depth 1 --dry-run --trace-pages
```

## 常规用法

预览可发现的公开文件：

```bash
python3 tools/itu_download_agent.py --dry-run
```

如果 ITU 页面暴露无扩展名下载 URL，默认扩展名识别可能发现不了，可添加 `--probe-content-type` 做额外 HEAD 请求。

从配置 seed 下载文件：

```bash
python3 tools/itu_download_agent.py
```

只使用一个 seed：

```bash
python3 tools/itu_download_agent.py --seed brific-space-services --depth 1
```

列出当前登记的 seed：

```bash
python3 tools/itu_download_agent.py --list-seeds
```

查看某个 seed 合并 profile 后的实际 crawl 配置：

```bash
python3 tools/itu_download_agent.py --seed itu-r-publications --print-effective-config
```

按 tag 选择一组 seed：

```bash
python3 tools/itu_download_agent.py --tag itu-t --depth 1 --max-pages 30 --dry-run --trace-pages
```

从临时官方 ITU URL 开始：

```bash
python3 tools/itu_download_agent.py --url https://www.itu.int/en/ITU-R/Pages/default.aspx --dry-run
```

按主题跟进页面并发现文件：

```bash
python3 tools/itu_download_agent.py --seed itu-r-home --follow-keyword rnss --depth 1 --dry-run
```

RNSS 页面自身：

```bash
python3 tools/itu_download_agent.py --seed harmful-interference-rnss --depth 0 --dry-run
```

## 受控批量抓取

不要从整个 `itu.int` 域名开始无边界抓取。应使用一个官方入口页、URL 前缀、页面上限、文件上限和 dry run。

发现 ITU-R 页面下的公开文件：

```bash
python3 tools/itu_download_agent.py \
  --seed itu-r-home \
  --include-url-prefix https://www.itu.int/en/ITU-R/ \
  --depth 3 \
  --max-pages 500 \
  --max-files 200 \
  --dry-run
```

从 ITU-R home 查找 RNSS 相关公开文件：

```bash
python3 tools/itu_download_agent.py \
  --seed itu-r-home \
  --follow-keyword rnss \
  --depth 2 \
  --max-pages 50 \
  --dry-run
```

查找 ITU-R publications 页面 Latest Publications / Recommendations 相关文件：

```bash
python3 tools/itu_download_agent.py \
  --seed itu-r-publications \
  --include-url-prefix https://www.itu.int/en/publications/ITU-R/ \
  --include-url-prefix https://www.itu.int/rec/ \
  --include-url-prefix https://www.itu.int/pub/ \
  --include-url-prefix https://www.itu.int/dms_pub \
  --follow-keyword R-REC- \
  --depth 1 \
  --max-pages 20 \
  --dry-run
```

其他 publication family 可换用 publication code，例如 `--follow-keyword R-REP-` 或 `--follow-keyword R-HDB-`。

从 ITU-R publications 入口跟进“更多的”二级/三级页面时，提高 `--depth` 即可；同时用语言和格式规则把下载候选压窄。例如只保留中文/英文，且同一文档同一语言同时有 Word 和 PDF 时优先 Word：

```bash
python3 tools/itu_download_agent.py \
  --seed itu-r-publications \
  --include-url-prefix https://www.itu.int/en/publications/ITU-R/ \
  --include-url-prefix https://www.itu.int/rec/ \
  --include-url-prefix https://www.itu.int/pub/ \
  --include-url-prefix https://www.itu.int/dms_pub \
  --exclude-url-pattern /_layouts/ \
  --depth 3 \
  --max-pages 80 \
  --max-files 200 \
  --language-code C \
  --language-code E \
  --prefer-word-over-pdf \
  --dry-run \
  --trace-pages
```

如果目标是某一类出版物，继续添加 `--follow-keyword`，例如建议书 `R-REC-`、报告 `R-REP-`、手册 `R-HDB-`。`--language-code` 依赖 ITU publication 文件名中的语言后缀，例如 `!!MSW-E.docx`、`!!PDF-C.pdf`；无法识别语言代码的文件会被跳过。

如果目标是自动收集 ITU-R publications 入口当前列出的最新公开文件，可以使用预设 wrapper。它会跟进 publications 首页、各“更多的”栏目页、`/rec/` 和 `/pub/` 详情页，并默认只保留中文/英文语言版本；对于软件包、数据库等没有语言后缀的文件，会用 `--keep-unlabeled-files` 保留：

```bash
tools/hermes_itu_download_latest.sh --dry-run --trace-pages
```

确认 dry run 输出合理后正式下载：

```bash
tools/hermes_itu_download_latest.sh
```

定期巡检时使用增量下载，跳过已经成功下载过的 URL：

```bash
tools/hermes_itu_download_latest.sh --skip-known
```

需要扩大或缩小范围时，可在 wrapper 后追加参数覆盖默认值，例如：

```bash
tools/hermes_itu_download_latest.sh --max-pages 150 --max-files 400 --dry-run --trace-pages
```

dry run 检查通过后，去掉 `--dry-run` 下载：

```bash
python3 tools/itu_download_agent.py \
  --seed itu-r-home \
  --include-url-prefix https://www.itu.int/en/ITU-R/ \
  --depth 3 \
  --max-pages 500 \
  --max-files 200
```

常用安全参数：

- `--seed`：选择一个明确入口；适合可重复任务。
- `--tag`：选择一组带同类标签的入口，例如 `itu-r`、`itu-t`、`itu-d`、`publications`。
- `--all-seeds`：使用所有登记入口，包括默认关闭的宽泛入口；只适合很小深度和严格 dry run。
- `--list-seeds`：列出已登记入口。
- `--print-effective-config`：输出 seed profile 和命令行参数合并后的实际 crawl 配置。
- `--no-seed-profile`：忽略 seed 中的默认范围规则，只使用命令行参数。
- `--state-file`：指定长期下载状态 JSONL；默认是下载根目录下的 `download_state.jsonl`。
- `--skip-known`：跳过 state 中已经成功下载过的 URL，用于定时增量下载。
- `--include-url-prefix`：限制 crawl/download 的栏目范围。
- `--exclude-url-pattern`：跳过噪声或无关 URL。
- `--include-file-pattern` / `--exclude-file-pattern`：只过滤最终文件 URL，不影响页面跟进。
- `--language-code`：按 ITU publication 文件名语言代码保留文件，例如 `E` 英文、`C` 中文。
- `--keep-unlabeled-files`：启用语言过滤时，仍保留无语言后缀文件，适合软件包、数据库或 ZIP。
- `--prefer-word-over-pdf`：同一文档同一语言同时存在 Word/PDF 时只保留 Word。
- `--max-pages`：HTML 页面访问硬上限。
- `--max-files`：最终 dry-run 输出或下载数量上限；工具会先完成受控页面扫描，再排序、去重和截断。
- `--delay`：HTML 请求之间的礼貌延迟。
- `--probe-content-type`：用 HEAD 请求识别无扩展名下载 URL。

每次下载会写入 `downloads/itu/<UTC timestamp>/`，并生成 `manifest.jsonl`。manifest 记录来源页、URL、本地路径、status、content type、byte size 和 SHA256。

增量状态默认记录在 `downloads/itu/download_state.jsonl`。正式下载成功或失败后，工具会追加一条状态记录；`--skip-known` 只把已经有成功下载记录的 URL 视为已知文件。这样每天运行时，本次 `manifest.jsonl` 只包含新发现后实际尝试下载的文件。

如果项目中已经有旧下载批次，应先导入历史 manifest：

```bash
python3 tools/itu_import_download_state.py downloads/itu/<UTC timestamp>/manifest.jsonl
```

## 下载后处理

下载后将 manifest 交给处理工具：

```bash
tools/hermes_itu_process_manifest.sh downloads/itu/<UTC timestamp>/manifest.jsonl
```

工具会生成：

- `downloads/itu/<UTC timestamp>/extracted/*.txt`：可抽取文本。
- `downloads/itu/<UTC timestamp>/parsed/*.md`：包含来源元数据、候选引用、候选实体和抽取文本的 Markdown。
- `downloads/itu/<UTC timestamp>/ingest-report.jsonl`：每个下载文件一条处理结果。

如需创建 conservative raw wiki 页面并更新 `index.md` 和 `log.md`：

```bash
tools/hermes_itu_process_manifest.sh \
  downloads/itu/<UTC timestamp>/manifest.jsonl \
  --create-raw-pages
```

对于多语言或重复格式批次，应先过滤。例如只处理英文 ITU-R Word 文件：

```bash
tools/hermes_itu_process_manifest.sh \
  downloads/itu/<UTC timestamp>/manifest.jsonl \
  --extract-dir downloads/itu/<UTC timestamp>/extracted-v2 \
  --parsed-dir downloads/itu/<UTC timestamp>/parsed-v2 \
  --report downloads/itu/<UTC timestamp>/ingest-report-raw-english.jsonl \
  --include-path-pattern 'MSW-E' \
  --exclude-path-pattern 'PDF' \
  --create-raw-pages
```

如果过滤跳过了 manifest items，工具会在 selected-item report 旁边写出 `*-skipped.jsonl`。

ingest 工具借鉴了 `doc-agent2` 的 source-page 字段结构，但保留本 wiki 的 provenance 规则。它记录文档元数据、下载来源、抽取状态、中文导读、候选关键引用、候选机构/实体、可能影响和待核查问题。它不负责生成最终 concept/entity 结论；后续分析应基于 raw pages、parsed Markdown 和 extracted text 更新 `concepts/`、`entities/`、`comparisons/` 或 `queries/`。

当前抽取支持：

- PDF：`pdftotext` from Poppler，或 Python `pypdf`。
- DOC/DOCX/RTF：macOS `textutil`；DOCX 还支持无需依赖的 zip/XML fallback。
- XLSX/XLS：Python `openpyxl`。
- TXT/CSV/XML/JSON：内置文本解码。

unsupported 文件会记录在 `ingest-report.jsonl` 中，不会中断整个批次。

## 二级索引

raw 页面数量变多后，不建议只依赖根目录 `index.md` 浏览。可以随时重新生成分类索引：

```bash
python3 tools/itu_build_indexes.py
```

生成结果位于 `indexes/`：

- `indexes/index.md`：二级索引总入口。
- `indexes/by-sector.md`：按 ITU-R、ITU-T、ITU-D 等来源部门分组；RNSS 归入 ITU-R。
- `indexes/by-file-type.md`：按 PDF、DOCX、XLSX 等文件类型分组。
- `indexes/by-year.md`：按发布日期年份分组。
- `indexes/by-tag.md`：按 raw front matter 标签分组。
- RNSS 作为 ITU-R 下的无线电导航卫星专题，在 `indexes/by-tag.md` 里保留 `rnss` 标签入口。
- `indexes/recent.md`：最近发布或最近更新的来源。

## 定期增量更新

日常巡检可使用：

```bash
tools/itu_daily_update.sh --profile daily-light --dry-run --trace-pages
```

确认 dry-run 合理后，执行正式增量下载：

```bash
tools/itu_daily_update.sh --profile daily-light
```

下载后自动处理新增 manifest 并刷新二级索引：

```bash
tools/itu_daily_update.sh --profile daily-light --trace-pages --process
```

只巡检某个入口：

```bash
tools/itu_daily_update.sh --seed itu-t-publications --dry-run --trace-pages
```

默认 `daily-light` profile 会按 seed 逐个运行，并自动加 `--skip-known`。它只巡检重点出版物入口，适合每天自动运行：

```text
itu-r-publications
itu-t-publications
itu-d-publications
itu-publications-hub
```

`daily-light` 还会把每个 seed 限制到 `--max-pages 35 --max-files 80`，并默认排除 `.zip`、`.mdb` 数据包，避免每天跑完整大范围 crawl。

RNSS 保留为专题 seed，按需单独运行：

```bash
tools/itu_daily_update.sh --seed harmful-interference-rnss --dry-run --trace-pages
```

如果需要覆盖更多 ITU-R/ITU-T/ITU-D 入口，可手动运行 `core` profile：

```bash
tools/itu_daily_update.sh --profile core --dry-run --trace-pages
```

如果需要覆盖所有已登记 seed，可在人工监督下使用：

```bash
tools/itu_daily_update.sh --profile all --dry-run --trace-pages
```

### macOS launchd 定时任务

本项目提供 macOS `launchd` 配置模板：

- `tools/launchd/com.itu-llm-wiki.daily-update.plist`
- `tools/install_daily_update_launchd.sh`

默认计划是每天 09:30 执行：

```bash
cd /Users/fish/itu-llm-wiki
tools/itu_daily_update.sh --profile daily-light --trace-pages --process
```

安装定时任务：

```bash
tools/install_daily_update_launchd.sh install
```

查看状态：

```bash
tools/install_daily_update_launchd.sh status
```

立即触发一次，用于测试：

```bash
tools/install_daily_update_launchd.sh run-now
```

卸载定时任务：

```bash
tools/install_daily_update_launchd.sh uninstall
```

launchd 标准输出和错误日志写入 `logs/launchd/`，每次具体 seed 的运行日志仍写入 `downloads/itu/daily-runs/<timestamp>/`。这些日志和下载原件默认不上传 GitHub。

## Agent Contract

1. 从 `tools/itu_sources.json` 选择一个或多个 seed ID。
2. 宽泛页面必须显式指定 `--seed` 或 `--tag`，并添加范围控制；不要依赖无参数默认行为。
3. 批量抓取必须添加 `--include-url-prefix`、`--max-pages` 和 `--max-files`。
4. 先运行 `--dry-run` 并检查 discovered URLs。
5. 范围合理后再正式下载。
6. 定时或重复运行时添加 `--skip-known`，避免重复下载旧 URL。
7. 将 `manifest.jsonl` 交给抽取/处理步骤。
8. 按 wiki schema 创建或更新 `raw/*.md`，引用官方 URL 和下载路径。
9. raw pages 和 extracted text 用于后续概念/实体综合；collection 步骤不要生成无来源结论。

保持 allow-list 狭窄。只有确认某个 ITU 子域确实托管项目所需官方公开文件后，才扩大范围。

## Seed Profile

`tools/itu_sources.json` 不只是 URL 清单，也保存每个监管入口的默认 crawl profile。常用字段：

- `default_depth`：该入口默认跟进 HTML 链接的深度。
- `max_pages` / `max_files`：页面扫描和最终文件输出上限。
- `include_url_prefixes`：该入口允许继续访问和下载的 URL 前缀。
- `exclude_url_patterns`：排除登录、SharePoint 系统页、历史归档子列表等噪声 URL。
- `language_codes`：出版物语言过滤，例如 `C` 中文、`E` 英文。
- `keep_unlabeled_files`：保留没有语言后缀的软件包、数据库或 ZIP。
- `prefer_word_over_pdf`：同一文档同一语言同时存在 Word/PDF 时优先 Word。

长期监管时，每个入口应先单独 dry-run：

```bash
tools/hermes_itu_download.sh --seed itu-t-publications --dry-run --trace-pages
```

确认 visited pages 和 discovered files 合理后，再正式增量下载：

```bash
tools/hermes_itu_download.sh --seed itu-t-publications --skip-known
```

不要把所有 seed 混在一个正式下载命令里。`--tag tracking` 或 `--all-seeds` 适合浅层巡检，不适合作为默认下载方式。

## 文档批次与数据批次

ITU 页面里会同时出现两类公开文件：

- 可直接进入 wiki 处理流程的文档：PDF、DOC、DOCX、XLS、XLSX、CSV、TXT、XML、JSON。
- 监管数据包或软件材料：ZIP、MDB、安装包、示例数据库等。

下载工具默认会记录页面里发现的公开文件；是否进入正式下载，应由本次任务决定。若目标是生成 Markdown wiki，建议先跑“文档批次”，临时排除大型数据包：

```bash
tools/hermes_itu_download.sh \
  --seed itu-r-space \
  --skip-known \
  --exclude-file-pattern '\.zip($|[?#])' \
  --exclude-file-pattern '\.mdb($|[?#])'
```

若目标是监管留痕或后续专门分析数据包，再为 ZIP/MDB 单独开一批：

```bash
tools/hermes_itu_download.sh \
  --seed itu-r-space \
  --skip-known \
  --include-file-pattern '\.(zip|mdb)($|[?#])'
```

空间业务 seed 已经避免继续进入宽泛的 `/pub/` 出版物入口；出版物总库应由 `itu-r-publications`、`itu-publications-hub` 或更细的出版物 seed 处理。
