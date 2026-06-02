# AI Doc Agent Tool Instructions

This project is a local AI document collection and analysis pipeline for official regulatory documents.

## Goal

Given a direct PDF URL from an official regulatory website, process it into a structured Markdown Wiki page.

The assistant should not directly analyze the PDF. The assistant should call the local Python tool and then report the result.

## Project directory

Run all commands from the project root directory, where this `AGENT.md` file is located.

All relative paths in this document are relative to the project root.

## Main command

Use PowerShell on Windows. From the project root, run exactly one processing command:

```powershell
python .\scripts\agent_runner.py --url "<PDF_URL>"
```

Example:

```powershell
python .\scripts\agent_runner.py --url "https://docs.fcc.gov/public/attachments/DA-25-207A1.pdf"
```

Do not combine this command with environment setup, dependency installation, or shell fallbacks.

## Environment preflight

Before running the main command, confirm which Python interpreter Hermes will use:

```powershell
python -c "import sys; print(sys.executable)"
```

If this command fails, stop and report that Python is not available to Hermes. Do not create a virtual environment or install dependencies unless the user explicitly asks for setup help.

If this command succeeds but the main command later fails with `ModuleNotFoundError`, stop and report that Hermes is using a Python environment that does not contain the required dependencies.

## What the command does

The command runs the local document-processing pipeline:

1. Adds the URL to `config/links.csv`
2. Downloads the PDF into `raw/pdf/`
3. Parses the PDF into `parsed/`
4. Calls GPT-4.1 through `run_ingest.py`
5. Writes a structured Wiki page into `wiki/sources/`
6. Updates `wiki/index.md`
7. Writes logs into `logs/`

## Important constraints

- Only process direct PDF URLs at this stage.
- Do not attempt ITU login.
- Do not search websites automatically.
- Do not scrape arbitrary pages.
- Do not analyze the PDF directly.
- Do not modify unrelated project files.
- Use the local tool `agent_runner.py` as the only entry point.
- Run the command from the project root so relative paths resolve correctly.
- Use PowerShell commands only. Do not use `bash`, `bash -lc`, Linux path syntax, or `/dev/null`.
- Do not run setup commands such as `pip install`, `pip install -e .`, `pip install --upgrade pip`, or virtual-environment activation unless the user explicitly asks.
- Do not chain setup and execution with `&&`, `|| true`, or fallback commands. Run only the documented preflight and main command.
- Use the Python interpreter resolved by the `python` command. Do not require a local `.venv` directory.
- If Python or dependencies are missing, stop, inspect the relevant log files if they exist, and report the problem.
- If the command fails, check the log files.

## Log files

After running the command, inspect these files if needed:

- `logs/agent_runner_log.txt`
- `logs/pipeline_log.csv`
- `logs/download_log.csv`
- `logs/ingest_log.csv`

## Expected final response

After running the command, summarize:

1. Whether processing succeeded
2. The generated Wiki file path
3. The relevant log file paths
4. Any error message if the task failed