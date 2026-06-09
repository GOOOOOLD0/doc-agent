# ITU 下载与处理工具

本目录提供 Hermes agent 可调用的确定性工具层。Agent 负责选择目标来源和范围；脚本负责发现、下载、抽取、记录 manifest 和生成 raw wiki 页面，避免在 LLM prompt 中临时拼接下载逻辑。

Hermes 集成文件：

- `agents/itu-file-collector.md`：agent 行为说明和命令模式。
- `tools/hermes_tool_contract.json`：暴露给 agent runtime 的工具契约。
- `tools/hermes_itu_download.sh`：Docker 友好的下载 wrapper，读取 `WIKI_PATH`。
- `tools/hermes_itu_process_manifest.sh`：Docker 友好的 manifest 处理 wrapper。
- `tools/itu_ingest_manifest.py`：下载后的文本抽取和 raw-source 页面 ingest。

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

- `--include-url-prefix`：限制 crawl/download 的栏目范围。
- `--exclude-url-pattern`：跳过噪声或无关 URL。
- `--max-pages`：HTML 页面访问硬上限。
- `--max-files`：发现文件硬上限。
- `--delay`：HTML 请求之间的礼貌延迟。
- `--probe-content-type`：用 HEAD 请求识别无扩展名下载 URL。

每次下载会写入 `downloads/itu/<UTC timestamp>/`，并生成 `manifest.jsonl`。manifest 记录来源页、URL、本地路径、status、content type、byte size 和 SHA256。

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

## Agent Contract

1. 从 `tools/itu_sources.json` 选择一个或多个 seed ID。
2. 宽泛页面必须添加 `--follow-keyword` 保持聚焦。
3. 批量抓取必须添加 `--include-url-prefix`、`--max-pages` 和 `--max-files`。
4. 先运行 `--dry-run` 并检查 discovered URLs。
5. 范围合理后再正式下载。
6. 将 `manifest.jsonl` 交给抽取/处理步骤。
7. 按 wiki schema 创建或更新 `raw/*.md`，引用官方 URL 和下载路径。
8. raw pages 和 extracted text 用于后续概念/实体综合；collection 步骤不要生成无来源结论。

保持 allow-list 狭窄。只有确认某个 ITU 子域确实托管项目所需官方公开文件后，才扩大范围。
