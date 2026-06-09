# Wiki Log

> Chronological record of all wiki actions. Append-only.
> Format: `## [YYYY-MM-DD] action | subject`
> Actions: ingest, update, query, lint, create, archive, delete

## [2026-06-05] create | ITU public file download tool
- Created: tools/itu_download_agent.py
- Created: tools/itu_sources.json
- Created: tools/README.md
- Purpose: deterministic Hermes-agent callable layer for discovering and downloading public files linked from official ITU webpages
- Validation: dry-run against configured ITU seed pages discovered 12 public file links without downloading files

## [2026-06-05] update | Topic-focused ITU file discovery
- Revised: tools/itu_download_agent.py
- Revised: tools/itu_sources.json
- Revised: tools/README.md
- Added ad hoc URL seeds and topic keyword filtering for broad ITU entry pages
- Added configured seeds for ITU-R home and harmful interference to RNSS
- Validation: dry-run from the RNSS page and from ITU-R home with `--follow-keyword rnss --depth 1` both discovered 3 RNSS PDF links without downloading files

## [2026-06-07] update | Controlled bulk ITU file discovery
- Revised: tools/itu_download_agent.py
- Revised: tools/README.md
- Added crawl safety controls: `--include-url-prefix`, `--exclude-url-pattern`, `--max-files`, and `--delay`
- Validation: small dry-run from ITU-R home with URL-prefix scope, `--depth 2`, `--max-pages 5`, and `--max-files 10` discovered public PDF/DOCX links without downloading files

## [2026-06-07] update | ITU-R publications detail-page discovery
- Revised: tools/itu_download_agent.py
- Revised: tools/itu_sources.json
- Revised: tools/README.md
- Added configured seed for ITU-R publications
- Treated ITU `/rec/` and `/pub/` publication detail URLs as HTML pages even when their identifiers contain dots
- Validation: dry-run from ITU-R publications with `--follow-keyword R-REC- --depth 1` visited Latest Recommendations detail pages and discovered 20 PDF/DOCX links without downloading files

## [2026-06-08] create | Hermes ITU file collector instructions
- Created: agents/itu-file-collector.md
- Created: tools/hermes_tool_contract.json
- Revised: tools/README.md
- Purpose: define how Hermes should use the deterministic ITU downloader to dry-run, review scope, download files, and hand off manifest output
- Validation: parsed `tools/hermes_tool_contract.json` with `python3 -m json.tool`

## [2026-06-08] create | Docker-friendly Hermes downloader wrapper
- Created: tools/hermes_itu_download.sh
- Revised: agents/itu-file-collector.md
- Revised: tools/hermes_tool_contract.json
- Revised: tools/README.md
- Purpose: allow Hermes running in Docker to call the ITU downloader from `WIKI_PATH`
- Validation: ran `tools/hermes_itu_download.sh --help` with `WIKI_PATH` pointing to the local wiki

## [2026-06-08] create | ITU manifest ingest tool
- Created: tools/itu_ingest_manifest.py
- Revised: tools/README.md
- Revised: agents/itu-file-collector.md
- Revised: tools/hermes_tool_contract.json
- Purpose: extract downloaded files from `manifest.jsonl`, write `ingest-report.jsonl`, and optionally create conservative `raw/*.md` source pages
- Validation: parsed `tools/hermes_tool_contract.json`, compiled `tools/itu_ingest_manifest.py`, and ran extract-only plus raw-page generation against a local fixture manifest

## [2026-06-08] update | Doc-agent2-inspired file processing fields
- Revised: tools/itu_ingest_manifest.py
- Created: tools/hermes_itu_process_manifest.sh
- Revised: tools/README.md
- Revised: agents/itu-file-collector.md
- Revised: tools/hermes_tool_contract.json
- Revised: SCHEMA.md
- Purpose: add parsed Markdown output and richer raw-source pages with document metadata, candidate references, involved entities, possible impact placeholders, and verification questions
- Validation: parsed `tools/hermes_tool_contract.json`, compiled `tools/itu_ingest_manifest.py`, verified `tools/hermes_itu_process_manifest.sh --help`, and ran fixture manifest processing with extracted text, parsed Markdown, ingest report, and raw page generation

## [2026-06-08] update | Dependency-free DOCX extraction fallback
- Revised: tools/itu_ingest_manifest.py
- Purpose: allow Hermes/container processing to extract `.docx` files without macOS `textutil` or Python `python-docx`
- Added standard-library DOCX extraction via zip/XML parsing
- Improved title inference to ignore generic download labels such as `Word 2007` and `PDF (acrobat)`
- Improved publication date candidate inference to avoid treating `Word 2007` as a publication date
- Validation: simulated a no-`textutil` environment and processed `downloads/itu/20260608T094002Z/manifest.jsonl` into `extracted-v2/`, `parsed-v2/`, and `ingest-report-v2.jsonl`; 10 DOCX files extracted, 10 PDF files remained unsupported

## [2026-06-08] update | Manifest item filtering for selective raw ingest
- Revised: tools/itu_ingest_manifest.py
- Revised: tools/README.md
- Revised: agents/itu-file-collector.md
- Revised: tools/hermes_tool_contract.json
- Purpose: allow Hermes to process or create raw pages for a subset of manifest items, such as English `MSW-E` DOCX files only
- Added: `--include-path-pattern` and `--exclude-path-pattern`
- Added skipped-item report output next to the selected-item ingest report
- Validation: filtered `downloads/itu/20260608T094002Z/manifest.jsonl` with `--include-path-pattern 'MSW-E' --exclude-path-pattern 'PDF'`; selected 5 English DOCX files, skipped 15 other files, and extracted all 5 selected files

## [2026-06-09] create | BSS sound spectrum management concept
- Source: raw/r-rec-bo-1504-1-202603-i-msw-e.md
- Source: raw/r-rec-bo-789-3-202603-i-msw-e.md
- Created: concepts/bss-sound-spectrum-management.md
- Type: concept
- Tags: itu-r, space-service, frequency-band, interference, radio-regulations, plan
- Purpose: record a medium-priority peripheral concept for ITU-R BO Series BSS (sound) spectrum/orbit efficiency and digital sound broadcasting context
- Decision: kept R-REC-M.2174-0, R-REC-M.2175-0, and R-REC-M.585-10 as raw-only because the current evidence points to terrestrial IMT or maritime mobile topics rather than core satellite network regulation
- Updated: index.md (added to Concepts section)

## [2026-06-09] update | Wiki-readable Chinese documentation pass
- Revised: SCHEMA.md
- Revised: index.md
- Revised: tools/README.md
- Revised: agents/itu-file-collector.md
- Revised: raw/brific-space-services.md
- Revised: raw/space-networks-regulatory-hub.md
- Revised: raw/r-rec-bo-1504-1-202603-i-msw-e.md
- Revised: raw/r-rec-bo-789-3-202603-i-msw-e.md
- Revised: raw/r-rec-m-2174-0-202604-i-msw-e.md
- Revised: raw/r-rec-m-2175-0-202604-i-msw-e.md
- Revised: raw/r-rec-m-585-10-202604-i-msw-e.md
- Revised: concepts/brific-space-services.md
- Revised: concepts/bss-sound-spectrum-management.md
- Revised: concepts/space-networks-regulatory-hub.md
- Purpose: convert human-facing wiki pages and operating documentation to Chinese while preserving file names, CLI commands, URLs, SHA256 values, tags, sources, and implementation files
- Decision: left Python, shell, JSON, manifest, extracted, and parsed source-output files unchanged to avoid affecting tool behavior and provenance

## [2026-06-09] update | Repository cleanup for GitHub upload
- Deleted: `.DS_Store` files
- Deleted: tmp/
- Deleted: doc-agent2-main/
- Deleted: empty raw subdirectories
- Deleted: downloads/itu/20260608T094002Z/parsed/ and old unsupported ingest-report.jsonl
- Created: .gitignore
- Purpose: keep the GitHub upload focused on wiki, tools, and agent instructions while leaving downloaded ITU source files local
- Decision: keep downloads/itu/20260608T094002Z locally but ignore downloads/itu/* in Git, except downloads/itu/.gitkeep

## [2026-06-09] update | 工具代码注释和帮助文本中文化
- Revised: tools/itu_download_agent.py
- Revised: tools/itu_ingest_manifest.py
- Revised: .gitignore
- Purpose: 将人读的模块说明、CLI help 文案、少量代码注释和未来 raw/parsed 页面模板改为中文
- Decision: 保留函数名、CLI 参数名、manifest JSON 字段、工具契约 JSON 字段和执行逻辑不变，避免影响 Hermes 调用
- Validation: compiled tools/itu_download_agent.py and tools/itu_ingest_manifest.py, verified both `--help` outputs, and parsed tools/hermes_tool_contract.json

## [2026-05-28] update | Conservative wording revision for BR IFIC concept page
- Revised concepts/brific-space-services.md: made wording more conservative and closer to raw source
- Revised log.md: removed unsupported total page count from BR IFIC concept creation entry

## [2026-05-28] create | BR IFIC Space Services (concept)
- Source: raw/brific-space-services.md
- Created: concepts/brific-space-services.md
- Type: concept
- Tags: br-ific, itu-r, space-service, radio-regulations, mifr, gso, ngso, assignment
- Updated: index.md (added to Concepts section)

## [2026-05-28] update | Conservative wording revision for BR IFIC raw source
- Revised raw/brific-space-services.md: made wiki link descriptions more conservative

## [2026-05-28] ingest | BR IFIC Space Services
- Source: https://www.itu.int/en/ITU-R/space/brific/Pages/default.aspx
- Type: official_itu_webpage
- Created: raw/brific-space-services.md
- Updated: index.md (added to Raw Sources section)

## [2026-05-28] update | Concept page quality revision and log cleanup
- Revised concepts/space-networks-regulatory-hub.md: made tool descriptions more conservative to avoid unsupported claims
- Revised log.md: updated raw/ directory description for clarity

## [2026-05-28] create | Space Networks Regulatory Hub (concept)
- Source: raw/space-networks-regulatory-hub.md
- Created: concepts/space-networks-regulatory-hub.md
- Type: concept
- Tags: itu-r, space-service, spaceexplorer, br-ific, radio-regulations, ngso, gso
- Updated: index.md (added to Concepts section)

## [2026-05-28] ingest | ITU Space Networks Regulatory Hub
- Source: https://www.itu.int/space-networks-hub/
- Type: official_itu_webpage
- Created: raw/space-networks-regulatory-hub.md
- Updated: index.md (added Raw Sources section)

## [2026-05-28] update | Schema revisions
- Added `raw_source` to Frontmatter type enum
- Changed source path examples from `raw/articles/source-file.md` to `raw/source-file.md`
- Added new section: Raw Source Pages (for recording single-source information without synthesis)

## [2026-05-28] create | Wiki initialized
- Domain: ITU satellite networks and radiocommunication regulation
- Coverage: ITU-R, Radio Regulations, Space Services, BR IFIC, SpaceExplorer/SNS,
  GSO/NGSO, Earth stations, frequency assignments, coordination, notification,
  MIFR, satellite network filings
- Structure created:
  - SCHEMA.md (domain schema and conventions)
  - index.md (content catalog)
  - log.md (this file)
  - raw/ (official source pages, PDFs, database descriptions, publication schedules, and other original materials)
  - entities/
  - concepts/
  - comparisons/
  - queries/

## [2026-06-08] ingest | ITU manifest raw-source ingest
- Source manifest: /wiki/downloads/itu/20260608T094002Z/manifest.jsonl
- Ingest report: downloads/itu/20260608T094002Z/ingest-report-raw-english.jsonl
- Created raw pages: 5
- Created: raw/r-rec-bo-1504-1-202603-i-msw-e.md (R-REC-BO.1504-1-202603-I-MSW-E)
- Created: raw/r-rec-bo-789-3-202603-i-msw-e.md (R-REC-BO.789-3-202603-I-MSW-E)
- Created: raw/r-rec-m-2174-0-202604-i-msw-e.md (R-REC-M.2174-0-202604-I-MSW-E)
- Created: raw/r-rec-m-2175-0-202604-i-msw-e.md (R-REC-M.2175-0-202604-I-MSW-E)
- Created: raw/r-rec-m-585-10-202604-i-msw-e.md (R-REC-M.585-10-202604-I-MSW-E)
