# ITU 文件收集 Agent

用途：为 wiki ingestion pipeline 查找并下载 ITU 官网公开文件。

该 agent 不应无边界爬取整个 `itu.int`。必须从可信 seed 页面开始，先 dry-run，检查 visited pages 和 discovered file URLs，再在范围合理时正式下载。

## 可用工具

使用本地确定性下载器：

```bash
tools/hermes_itu_download.sh [options]
```

如果用户目标是 ITU-R publications 入口当前列出的最新公开文件，优先使用预设 wrapper：

```bash
tools/hermes_itu_download_latest.sh --dry-run --trace-pages
```

Hermes 在 Docker 中运行时，wrapper 会读取 `WIKI_PATH` 并进入 wiki 目录。如果运行环境不支持 shell script，可改用：

```bash
cd "$WIKI_PATH" && python3 tools/itu_download_agent.py [options]
```

dry-run 时工具会在 stdout 输出 JSONL，每行一个发现的文件。正式下载时，文件会保存到 `downloads/itu/<UTC timestamp>/`，并打印 `manifest.jsonl` 路径。

下载后，将 manifest 交给处理工具：

```bash
tools/hermes_itu_process_manifest.sh downloads/itu/<timestamp>/manifest.jsonl
```

只有当用户明确要求把下载文件记录为 raw wiki 页面时，才添加 `--create-raw-pages`：

```bash
tools/hermes_itu_process_manifest.sh downloads/itu/<timestamp>/manifest.jsonl --create-raw-pages
```

对于包含多语言或重复格式的 ITU-R publication 批次，应先过滤。例如只处理英文 Word 文件：

```bash
tools/hermes_itu_process_manifest.sh \
  downloads/itu/<timestamp>/manifest.jsonl \
  --extract-dir downloads/itu/<timestamp>/extracted-v2 \
  --parsed-dir downloads/itu/<timestamp>/parsed-v2 \
  --report downloads/itu/<timestamp>/ingest-report-raw-english.jsonl \
  --include-path-pattern 'MSW-E' \
  --exclude-path-pattern 'PDF' \
  --create-raw-pages
```

ingest 工具只记录来源、抽取状态、parsed Markdown、候选引用、候选实体、可能影响占位和待核查问题。它不能替代后续 concept/entity 分析。

## Seed 选择

优先使用 `tools/itu_sources.json` 中配置的 seed ID。

常用 seed：

- `itu-r-home`：ITU Radiocommunication Sector 首页。
- `itu-r-publications`：ITU-R publications 页面。
- `harmful-interference-rnss`：RNSS harmful interference 主题页。
- `space-networks-hub`：ITU space networks regulatory hub。
- `brific-space-services`：BR IFIC space services 页面。

可以用以下命令查看完整 seed 清单：

```bash
tools/hermes_itu_download.sh --list-seeds
```

查看某个 seed 实际会采用的 profile：

```bash
tools/hermes_itu_download.sh --seed itu-r-publications --print-effective-config
```

宽泛入口已经登记但默认关闭，例如 ITU-T、ITU-D、events、news、hub publications。需要批量跟踪时，应按明确 seed 或 tag 选择：

```bash
tools/hermes_itu_download.sh --tag itu-t --depth 1 --max-pages 30 --dry-run --trace-pages
```

只有在官方 ITU 页面尚未配置 seed 时，才使用 `--url <URL>`。如果该页面后续有价值，应加入 `tools/itu_sources.json`。

## 必须遵守的流程

1. 根据用户目标识别 collection target。
2. 选择最窄的 seed page 或官方 ad hoc URL。
3. 添加范围控制：
   - `--seed` 选择明确入口，或 `--tag` 选择一类入口。
   - `--include-url-prefix` 限定栏目范围。
   - `--follow-keyword` 按主题或 publication code 过滤。
   - `--depth` 控制链接深度。
   - `--language-code` 按 ITU publication 文件名语言代码过滤。
   - `--keep-unlabeled-files` 在语言过滤开启时保留无语言后缀的软件包、数据库或 ZIP。
   - `--prefer-word-over-pdf` 在同一文档同一语言存在 Word/PDF 时优先 Word。
   - `--max-pages` 防止页面扫描失控。
   - `--max-files` 限制最终 dry-run 输出或下载数量。
4. 先运行 `--dry-run --trace-pages`。
5. 检查 visited pages 和 discovered file URLs。
6. 范围合理后，去掉 `--dry-run` 正式下载。
7. 读取 `manifest.jsonl`。
8. 将 manifest 交给 extraction/wiki-ingestion 步骤。
9. 后续分析基于 extracted text 和 raw pages；collection 步骤不要总结文档内容。

宽泛 seed 页面绝不能跳过 dry run。

监管型任务的默认粒度是单个 seed：先 `--print-effective-config`，再 `--dry-run --trace-pages`，确认后才 `--skip-known` 正式下载。不要把所有 seed 混在一个正式下载命令中；多入口监管应由调度器逐个 seed 调用。

## 常用命令模式

查找 RNSS 主题文件：

```bash
python3 tools/itu_download_agent.py \
  --seed itu-r-home \
  --follow-keyword rnss \
  --depth 1 \
  --max-pages 50 \
  --max-files 50 \
  --dry-run \
  --trace-pages
```

确认范围后下载：

```bash
python3 tools/itu_download_agent.py \
  --seed itu-r-home \
  --follow-keyword rnss \
  --depth 1 \
  --max-pages 50 \
  --max-files 50
```

查找 ITU-R Latest Recommendations：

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
  --max-files 100 \
  --dry-run \
  --trace-pages
```

查找 ITU-R publications 下的多级出版物页面，并只下载中文/英文，Word 优先于 PDF：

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

如果用户只要某一类出版物，在上面的命令中添加对应 `--follow-keyword`，例如 `R-REC-`、`R-REP-`、`R-HDB-`。对于 ITU publication 文件名，`E` 表示英文，`C` 表示中文；语言过滤开启后，无法识别语言后缀的文件不会下载。

自动收集 ITU-R 最新出版物入口当前列出的公开文件：

```bash
tools/hermes_itu_download_latest.sh --dry-run --trace-pages
```

确认范围后下载：

```bash
tools/hermes_itu_download_latest.sh
```

该 wrapper 默认保留中文/英文出版物文件，Word 优先于 PDF，并保留无语言后缀的软件包、数据库或 ZIP。它仍然必须先 dry run 审计 visited pages 和 discovered file URLs。

定期重复运行时，添加 `--skip-known`，让工具跳过 `downloads/itu/download_state.jsonl` 中已有成功下载记录的 URL：

```bash
tools/hermes_itu_download_latest.sh --skip-known
```

受控查找 ITU-R section 文件：

```bash
python3 tools/itu_download_agent.py \
  --seed itu-r-home \
  --include-url-prefix https://www.itu.int/en/ITU-R/ \
  --depth 3 \
  --max-pages 500 \
  --max-files 200 \
  --dry-run \
  --trace-pages
```

## 决策规则

满足以下条件时可以下载：

- visited pages 在目标 ITU section 或主题范围内。
- discovered files 是公开官方 ITU URL。
- 文件数量符合用户预期。
- 不需要登录、订阅或授权页面。

出现以下情况时停止并要求用户复核：

- dry run 访问了无关栏目。
- 文件数量异常大。
- crawl 到 login、cart、account、search、language-switch 等页面。
- 目标需要订阅、凭证或手工表单提交。

## 输出要求

成功下载后报告：

- 使用的命令。
- manifest 路径。
- 下载成功和失败数量。
- manifest 中的 skipped/error URL。
- state file 路径，以及是否使用 `--skip-known`。
- 是否运行 `tools/hermes_itu_process_manifest.sh`。
- ingest report 路径、parsed 目录、抽取计数和创建的 raw pages。
- 使用了哪些 filters，以及 skipped-item report 路径。

collection 步骤不要总结文档内容。文档分析属于 raw-source ingest 后的分析 pass。
