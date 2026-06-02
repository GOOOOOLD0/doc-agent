# Doc Agent

AI Doc Agent 是一个本地文档处理工具。给定一个官方 PDF 链接后，它会自动下载文档、解析文本、调用大模型生成结构化 Markdown Wiki 页面。

该项目可以作为 Hermes agent 的本地工具入口，由 Hermes 调用 `scripts/agent_runner.py` 执行完整处理流程。

## Quick Start

安装依赖：
pip install -r requirements.txt


创建本地环境变量文件：
copy .env.example .env


在 `.env` 中填入自己的配置：
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4.1-mini


运行：
python .\scripts\agent_runner.py --url "<PDF_URL>"

## 输出结果

生成结果主要在：

```
wiki/sources/
wiki/index.md
```

运行日志在：

```
logs/agent_runner_log.txt
logs/pipeline_log.csv
logs/download_log.csv
logs/ingest_log.csv
```

## Project Layout

```
config/       # 输入配置
raw/          # 下载的原始文件
parsed/       # 解析后的中间文件，默认不提交
logs/         # 运行日志，默认不提交
scripts/      # 流水线脚本
wiki/         # 生成的 Wiki 页面
```

## Notes

- 当前主流程支持直接 PDF 链接。
- DOCX、HTML、TXT 解析和自动网站检索功能待完善。
