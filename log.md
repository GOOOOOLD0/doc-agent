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

## [2026-06-09] update | ITU publication 下载语言和格式过滤
- Revised: tools/itu_download_agent.py
- Revised: tools/README.md
- Revised: agents/itu-file-collector.md
- Revised: tools/hermes_tool_contract.json
- Added: `--language-code` for ITU publication language suffix filtering, such as `C` and `E`
- Added: `--prefer-word-over-pdf` to keep Word when the same document/language also has PDF
- Added: `--include-file-pattern` and `--exclude-file-pattern` for file URL filtering without changing page traversal
- Purpose: 支持从 ITU-R publications 的“更多的”页面继续进入详情页，同时只下载中文/英文，并在 Word/PDF 同时存在时优先 Word
- Validation: compiled tools/itu_download_agent.py, verified `--help`, parsed tools/hermes_tool_contract.json, and dry-ran ITU-R publications with depth 3; discovered 7 Chinese/English Word candidates and no duplicate PDFs

## [2026-06-10] update | ITU-R 最新出版物自动下载 wrapper
- Added: tools/hermes_itu_download_latest.sh
- Revised: tools/itu_download_agent.py
- Revised: tools/README.md
- Revised: agents/itu-file-collector.md
- Added: `--keep-unlabeled-files` so language filtering can keep software packages, databases, ZIP files, or other files without ITU language suffixes
- Purpose: 为“自动下载 ITU-R publications 当前最新公开文件”提供一条固定入口命令，默认中文/英文、Word 优先、保留无语言后缀文件
- Validation: compiled tools/itu_download_agent.py, parsed tools/hermes_tool_contract.json, verified wrapper executable bit, and dry-ran tools/hermes_itu_download_latest.sh with max-pages 5 against ITU-R publications

## [2026-06-10] update | ITU tracked seed registry
- Revised: tools/itu_sources.json
- Revised: tools/itu_download_agent.py
- Revised: tools/README.md
- Revised: agents/itu-file-collector.md
- Revised: tools/hermes_tool_contract.json
- Added tracked but default-disabled seed entries for ITU events, ITU-R software/space/terrestrial/study groups, ITU-T home/publications/resources/study groups, ITU-D home/publications/regional presence, ITU news hub, and ITU publications hub
- Added: `--tag`, `--all-seeds`, and `--list-seeds`
- Purpose: 让长期跟踪入口集中登记在 sources 文件中，但避免无参数命令自动扫描所有宽泛栏目
- Validation: parsed tools/itu_sources.json and tools/hermes_tool_contract.json, compiled tools/itu_download_agent.py, verified `--help`, listed all 19 seeds, and confirmed the ITU-T tag selects 4 seeds

## [2026-06-10] update | Incremental download state
- Revised: tools/itu_download_agent.py
- Revised: tools/README.md
- Revised: agents/itu-file-collector.md
- Revised: tools/hermes_tool_contract.json
- Added: `--state-file`, defaulting to downloads/itu/download_state.jsonl
- Added: `--skip-known` to skip URLs that already have a successful downloaded record in the state file
- Purpose: support scheduled repeated runs that download only newly discovered files while writing each run's manifest separately
- Validation: compiled tools/itu_download_agent.py, parsed JSON configs, verified CLI help, tested state loading with a temporary JSONL file, and dry-ran ITU-R latest wrapper with `--skip-known` against a temporary known URL

## [2026-06-10] update | Final-stage max-files behavior
- Revised: tools/itu_download_agent.py
- Revised: tools/hermes_itu_download_latest.sh
- Revised: tools/README.md
- Revised: agents/itu-file-collector.md
- Changed: `--max-files` no longer stops page scanning early; it now limits only the final dry-run output or download list after filtering, Word/PDF preference, and sorting
- Changed: latest publications wrapper default `--max-files` from 200 to 500
- Purpose: avoid missing later files on ITU publications pages because an early file count limit was reached before all in-scope pages were scanned
- Validation: compiled tools/itu_download_agent.py, verified CLI help, and confirmed ITU read timeouts are handled as skip fetch errors instead of terminating the run

## [2026-06-11] update | ITU-R latest dry-run tuning
- Revised: tools/itu_download_agent.py
- Revised: tools/hermes_itu_download_latest.sh
- Changed: publication file parser now recognizes both `!!MSW-E.docx` and `-MSW-E.docx` / `-PDF-E.pdf` naming forms
- Changed: latest wrapper excludes `parent=R-RES-R.*` historical resolution sublists so page budget is not spent on deep resolution archives
- Purpose: make Word-over-PDF preference work for ITU `/opb/` publication files and keep the latest dry-run focused

## [2026-06-11] create | Historical manifest state importer
- Added: tools/itu_import_download_state.py
- Revised: tools/README.md
- Purpose: import old `manifest.jsonl` records into downloads/itu/download_state.jsonl so `--skip-known` does not re-download files collected before the incremental state mechanism existed

## [2026-06-11] update | R-REP targeted crawl cleanup
- Revised: tools/itu_download_agent.py
- Revised: tools/hermes_itu_download_latest.sh
- Changed: `--skip-known` with Word-over-PDF now treats lower-priority formats as known when a preferred format for the same document/language is already in state
- Changed: latest wrapper excludes `parent=R-REP-[A-Z]+.*` historical report sublists after latest report detail pages have been discovered
- Purpose: avoid downloading PDF variants after the Word version is already known and keep ITU-R report crawl focused on latest report detail pages

## [2026-06-11] update | Seed profile crawl configuration
- Revised: tools/itu_sources.json
- Revised: tools/itu_download_agent.py
- Revised: tools/README.md
- Revised: agents/itu-file-collector.md
- Revised: tools/hermes_tool_contract.json
- Added: per-seed crawl profile fields for depth, page/file limits, include prefixes, exclude patterns, language filtering, unlabeled file handling, and Word-over-PDF preference
- Added: `--print-effective-config` to inspect the final merged crawl configuration before dry-run or download
- Purpose: support ITU-wide monitoring by treating each selected ITU URL as a configured regulatory tracking entry whose embedded pages are crawled under explicit boundaries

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

## [2026-06-11] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T054711Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T054711Z/ingest-report-raw-docx.jsonl
- Created raw pages: 2
- Created: raw/r-hdb-45-2026-msw-e.md (R-HDB-45-2026-MSW-E)
- Created: raw/r-rep-rs-2566-2026-msw-e.md (R-REP-RS.2566-2026-MSW-E)

## [2026-06-11] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T064028Z/manifest.jsonl
- Ingest report: /Users/fish/itu-llm-wiki/downloads/itu/20260611T064028Z/ingest-report.jsonl
- Created raw pages: 3
- Created: raw/r-rep-ra-2126-2-2026-msw-e.md (R-REP-RA.2126-2-2026-MSW-E)
- Created: raw/r-rep-ra-2567-2026-msw-e.md (R-REP-RA.2567-2026-MSW-E)
- Created: raw/r-rep-rs-2313-1-2026-msw-e.md (R-REP-RS.2313-1-2026-MSW-E)

## [2026-06-11] update | ITU seed boundary tuning
- Updated: tools/itu_sources.json
- Removed broad `https://www.itu.int/pub/` traversal from space-focused seeds.
- Kept direct official file prefixes `https://www.itu.int/dms_pub` and `https://www.itu.int/dms_pubrec`.
- Added publication archive and SharePoint mode exclusions to `space-networks-hub`.
- Verified `itu-r-space` dry-run stays inside ITU-R space pages while still discovering direct files.

## [2026-06-11] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T081523Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T081523Z/ingest-report.jsonl
- Created raw pages: 17
- Created: raw/handbook-on-radio-astronomy.md (Handbook on Radio Astronomy)
- Created: raw/report-itu-r-sa-2425.md (Report ITU-R SA.2425​)
- Created: raw/report-itu-r-sa-2426.md (Report ITU-R-SA.2426)
- Created: raw/report-on-the-implementation-of-the-strategic-plan-and-the-activities-of-the-union-2022-2026.md (Report on the implementation of the Strategic plan and the activities of the Union, 2022 - 2026)
- Created: raw/presentation-on-how-to-prepare-and-submit-an-api.md (​Presentation on how to prepare and submit an API)
- Created: raw/presentation-on-how-to-capture-diagrams-in-gims-format.md (Presentation on how to capture diagrams in GIMs format​)
- Created: raw/itu-r-cr-303-letter-related-to-amateur-satellite-service.md (ITU-R CR/303 letter related to Amateur-satellite service)
- Created: raw/cr-420-application-of-no-9-3-of-the-radio-regulations-in-the-bands-2-025-2-110-mhz-earth-to-space-and-2-200-2-290-mhz-space-to-earth.md (CR/420 - Application of No. 9.3 of the Radio Regulations in the bands 2 025-2 110 MHz (Earth-to-space) and 2 200-2 290 MHz (space-to-Earth)​)
- Created: raw/guideline-of-the-conversion-from-api-to-notification.md (Guideline of the conversion from API to Notification​)
- Created: raw/guidance-on-space-object-registration-and-frequency-management-for-small-and-very-small-satellites.md (Guidance on space object registration and frequency management for small and very small satellites)
- Created: raw/submission-of-inter-satellite-links.md (Submission of inter-satellite links)
- Created: raw/more.md (More​​……)
- Created: raw/guideline-of-capturing-diagrams-and-attachments-for-non-gso.md (Guideline of capturing diagrams and attachments for non-GSO)
- Created: raw/guideline-of-capturing-orbital-information.md (​Guideline of capturing orbital information)
- Created: raw/guideline-of-capturing-information-relating-to-beam-orbit-links.md (Guideline of​ capturing information relating to beam/orbit links​​)
- Created: raw/more-31c6d62f.md (More……​)
- Created: raw/report-itu-r-sa-2312-characteristics-definitions-and-spectrum-requirements-of-nanosatellites-and-picosatellites-as-well-as-systems-composed-of-such-satellites.md (Report ITU-R SA.2312 Characteristics, definitions and spectrum requirements of nanosatellites and picosatellites, as well as systems composed of such satellites)

## [2026-06-11] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T082443Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T082443Z/ingest-report.jsonl
- Created raw pages: 28
- Created: raw/report-itu-r-sa-2348-current-practice-and-procedures-for-notifying-space-networks-currently-applicable-to-nanosatellites-and-picosatellites.md (Report ITU-R SA.2348 Current practice and procedures for notifying space networks currently applicable to nanosatellites and picosatellites)
- Created: raw/resolution-itu-r-68-2015-improving-the-dissemination-of-knowledge-concerning-the-applicable-regulatory-procedures-for-small-satellites-including-nanosatellites-and-picosatellites.md (RESOLUTION ITU-R 68 (2015) Improving the dissemination of knowledge concerning the applicable regulatory procedures for small satellites, including nanosatellites and picosatellites)
- Created: raw/itu-source.md (​)
- Created: raw/table.md (table)
- Created: raw/four-stages.md (four stages)
- Created: raw/resolution-35-rev-wrc-23.md (Resolution 35 (REV. WRC-23))
- Created: raw/guide-to-submit-res-35-information.md (Guide to submit RES 35 information)
- Created: raw/guide-to-create-a-res-35-xml-file.md (Guide to create a RES 35 XML file)
- Created: raw/resolution-8-wrc-23.md (​​​​​​​​​​Resolution 8 (WRC-23)​)
- Created: raw/guide-to-submit-res-8-information.md (Guide to submit RES 8 information)
- Created: raw/guide-to-create-a-res-8-xml-file.md (Guide to create a RES 8​ XML file)
- Created: raw/excel-template-for-reporting-discontinuation-of-use.md (Excel template for reporting discontinuation of use)
- Created: raw/resolution-32-wrc-19-regulatory-procedures-for-frequency-assignments-to-non-geostationary-satellite-networks-or-systems-identified-as-short-duration-mission-not-subject-to-the-application-of-section-ii-of-article-9.md (RESOLUTION 32 (WRC-19) Regulatory procedures for frequency assignments to non-geostationary-satellite networks or systems identified as short-duration mission not subject to the application of Section II of Article 9)
- Created: raw/presentation-on-non-gso-satellite-networks-identified-as-short-duration-mission.md (Presentation on non-GSO satellite networks identified as short-duration mission)
- Created: raw/table-6.md (Table 6)
- Created: raw/excel-template-for-submitting-distances-to-the-apogee-and-perigee.md (Excel template for submitting distances to the apogee and perigee)
- Created: raw/active-and-passive-space-sensors.md (Active and passive space sensors)
- Created: raw/detailed-g-uideline-of-the-conversion-of-service-areas-from-the-notice-database-to-the-diagram-databa-se-via-gims.md (Detailed g​uideline of the conversion of service areas from the notice database to the diagram databa​se via GIMS)
- Created: raw/introduction-scenario-example.md (Introduction Scenario Example)
- Created: raw/https-www-itu-int-en-itu-r-space-preface-preface-e-pdf.md (https://www.itu.int/en/ITU-R/space/Preface/preface_e.pdf)
- Created: raw/radio-as-tronomy-ser-vice-frequency-allocations-table.md (Radio as​tronomy ser​vice frequency allocations table​)
- Created: raw/questions-answers-about-sirrs.md (Questions & Answers about SIRRS)
- Created: raw/quick-guide-for-submitting-a-report-and-response-using-sirrs.md (Quick Guide for Submitting a Report and Response using SIRRS)
- Created: raw/regulatory-procedures-for-satellite-networks-not-subject-to-coordination.md (Regulatory procedures for satellite networks not subject to coordination)
- Created: raw/submission-of-api.md (Submission of API​)
- Created: raw/submission-of-coordination-requests.md (Submission of coordination requests)
- Created: raw/capture-and-validation-coordination-requests.md (Capture and validation - coordination requests)
- Created: raw/graphical-interface-management-system.md (Graphical Interface Management System)

## [2026-06-11] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T085031Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T085031Z/ingest-report.jsonl
- Created raw pages: 17
- Created: raw/br-space-software-and-database-v9-1-cr-493.md (BR Space software and database V9.1 (CR/493))
- Created: raw/r-rec-rs-2106-0-201707-i-msw-c.md (R-REC-RS.2106-0-201707-I-MSW-C)
- Created: raw/r-rec-rs-2106-0-201707-i-msw-e.md (R-REC-RS.2106-0-201707-I-MSW-E)
- Created: raw/new-status-in-e-submission-published-in-br-ific.md (New status in e-Submission - “Published in BR IFIC”)
- Created: raw/br-ific-2968.md (BR IFIC 2968)
- Created: raw/exercise-e-submission.md (Exercise: e-Submission)
- Created: raw/e-submission-of-satellite-network-filings.md (e-Submission of satellite network filings)
- Created: raw/coordination-requests-examination-gibc-pfd.md (Coordination requests examination (GIBC/PFD))
- Created: raw/coordination-between-geostationary-satellite-networks.md (Coordination between geostationary satellite networks)
- Created: raw/ap8-exercise-files.md (AP8 exercise files)
- Created: raw/carrier-to-interference-c-i-ratio-gso-vs-gso-calculations-basics.md (Carrier to Interference (C /I ratio) GSO vs GSO calculations basics)
- Created: raw/introduction-to-coordination-identification-under-nos-9-11a-9-21-and-9-11-through-gibc-frequency-overlap-program.md (Introduction to coordination identification under Nos. 9.11A, 9.21 and 9.11 through GIBC frequency overlap program)
- Created: raw/broadcasting-satellite-service-and-associated-feeder-link-plan-list.md (Broadcasting-satellite service and associated feeder-link Plan/List)
- Created: raw/ap30-30a-submissions-and-publications.md (AP30/30A submissions and publications)
- Created: raw/examination-of-results-of-ap30-30a.md (Examination of results of AP30/30A)
- Created: raw/implementation-of-resolution-559-wrc-19.md (Implementation of Resolution 559 (WRC-19))
- Created: raw/ap30b-submissions-and-publications.md (AP30B submissions and publications)

## [2026-06-11] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T090338Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T090338Z/ingest-report.jsonl
- Created raw pages: 219
- Created: raw/ap30b-examinations.md (AP30B examinations)
- Created: raw/wrc-19-decisions-concerning-ap30b.md (WRC-19 decisions concerning AP30B)
- Created: raw/e-submission-of-satellite-network-filings-660fc886.md (e-Submission of satellite network filings)
- Created: raw/coordination-of-earth-stations-appendix-7.md (Coordination of earth stations (Appendix 7))
- Created: raw/exercise-on-coordination-and-notification-of-earth-stations.md (Exercise on coordination and notification of earth stations)
- Created: raw/non-geostationary-satellite-systems-and-networks.md (Non-geostationary satellite systems and networks)
- Created: raw/submission-of-coordination-requests-08bd44cf.md (Submission of Coordination Requests)
- Created: raw/e-communication.md (e-Communication)
- Created: raw/notification-and-recording-of-frequency-assignments.md (Notification and recording of frequency assignments)
- Created: raw/bringing-into-use-of-gso-and-ngso-satellite-networks.md (Bringing into use of GSO and NGSO satellite networks)
- Created: raw/br-space-services-data-online-exploration.md (BR space services data online exploration)
- Created: raw/commenting-on-special-sections.md (Commenting on Special Sections)
- Created: raw/commenting-on-special-sections-api.md (Commenting on Special Sections API)
- Created: raw/commenting-on-cr-c-special-sections.md (Commenting on CR/C Special Sections)
- Created: raw/commenting-on-special-sections-of-ap30-30a-30b.md (Commenting on Special Sections of AP30/30A/30B)
- Created: raw/technical-and-regulatory-assistance-by-the-bureau.md (Technical and regulatory assistance by the Bureau)
- Created: raw/administrative-due-diligence-resolution-49.md (Administrative due diligence: Resolution 49)
- Created: raw/improvements-in-ngso-orbital-information-support.md (Improvements in NGSO orbital information support)
- Created: raw/bela-rus.md (Bela​rus)
- Created: raw/brazil.md (Brazil)
- Created: raw/china.md (China)
- Created: raw/germany.md (Germany​)
- Created: raw/republic-of-korea.md (Republic of Korea ​)
- Created: raw/qatar.md (Qatar ​)
- Created: raw/gree-ce.md (Gree ce ​)
- Created: raw/sultanate-of-oman.md (Sultanate of Oman​)
- Created: raw/pakistan.md (Pakistan​)
- Created: raw/vietnam.md (Vietnam​)
- Created: raw/release-notes-user-guides.md (Release Notes (User Guides))
- Created: raw/release-note-v3.md (Release_Note_v3)
- Created: raw/resolution-907-rev-wrc-15.md (Resolution 907 (rev WRC-15))
- Created: raw/user-guides.md (User Guides)
- Created: raw/presentation-material-at-wrs-22-space-workshops-25-10-2022.md (Presentation material at WRS-22 Space Workshops (25.10.2022))
- Created: raw/presentation-material-at-wrs-22-space-workshops-25-10-2022-96e85a80.md (Presentation material at WRS-22 Space Workshops (25.10.2022))
- Created: raw/10-users-support.md (​ 10. Users Support)
- Created: raw/1-gener-al-pr-ocedure-to-sub-mit-filings.md (1. Gener al pr ocedure to sub mit filings​​)
- Created: raw/quick-start-guide.md (Quick Start Guide)
- Created: raw/2-applicable-provisions.md (2. Applicable provisions)
- Created: raw/general-information.md (General Information)
- Created: raw/3-how-to-upload-and-validate-filings.md (3. How to upload and validate filings)
- Created: raw/how-to-log-in-out.md (How to log in/out)
- Created: raw/4-how-administrations-receive-submissions-and-submit-to-the-br.md (4. How Administrations receive submissions and submit to the BR)
- Created: raw/guide-on-user-s-account-management.md (Guide on User's Account Management​)
- Created: raw/user-guide-for-user-management.md (USER GUIDE for User Management)
- Created: raw/5-after-submission.md (5. After submission)
- Created: raw/6-how-to-add-modify-or-remove-attached-documents-after-validation.md (​ ​ 6. How to add, modify or remove attached documents after validation)
- Created: raw/7-acknowledgements-and-timestamp.md (7. Acknowledgements and timestamp)
- Created: raw/8-withdrawal.md (​ 8. Withdrawal)
- Created: raw/9-other-main-functions.md (​ 9. Other main functions)
- Created: raw/user-m-anual-for-submitting-filings.md (User M​anual for submitting filings)
- Created: raw/5-user-manualforsubmitfilingsv1-old.md (5_USER_MANUALforSubmitFilingsV1_old)
- Created: raw/resolution-908-rev-wrc-15.md (Resolution 908 (Rev.WRC-15))
- Created: raw/res-908-rev-wrc-15.md (Res.908 (rev. WRC-15))
- Created: raw/user-manual-was-updated-12-11-2020.md (User Manual was updated (12.11.2020))
- Created: raw/small-satellites.md (Small Satellites)
- Created: raw/radiomonitoring.md (Radiomonitoring)
- Created: raw/non-planned-services.md (Non-planned Services)
- Created: raw/ap30b-reference-situation.md (AP30B_Reference_situation)
- Created: raw/ap30b-reference-situation-2015may.md (AP30B_reference-situation_2015MAY)
- Created: raw/screens.md (Screens)
- Created: raw/9-ap30-30a-30b-comments-on-special-sections.md (9. AP30/30A/30B Comments on Special Sections)
- Created: raw/3-ap30-30a-technical-examination.md (3. AP30/30A Technical Examination)
- Created: raw/7-ap30b-technical-examination-exercise.md (7. AP30B Technical Examination Exercise)
- Created: raw/8-ap30b-exercise-to-analyze-gibc-results.md (8. AP30B Exercise to Analyze GIBC results)
- Created: raw/1-ap30-30a-regulation.md (1. AP30/30A Regulation)
- Created: raw/10-ap30-30a-spacecom.md (10. AP30/30A SpaceCom)
- Created: raw/5-ap30b-regulation.md (5. AP30B Regulation)
- Created: raw/13-ap30-30a-30b-exercise-on-res49.md (13. AP30/30A/30B Exercise on RES49)
- Created: raw/11-ap30-30a-30b-web-and-br-ific.md (11. AP30/30A/30B Web and BR IFIC)
- Created: raw/2-ap30-30a-submission-exercise.md (2. AP30/30A Submission Exercise)
- Created: raw/4-ap30-30a-exercise-on-sps-reports.md (4. AP30/30A Exercise on SPS_REPORTs)
- Created: raw/6-ap30b-submission-exercise.md (6. AP30B Submission Exercise)
- Created: raw/12-ap30-30a-30b-exercise-on-br-ific.md (12. AP30/30A/30B Exercise on BR IFIC)
- Created: raw/0-introduction.md (0. Introduction)
- Created: raw/7-ap30-30a-30b-comments-on-special-sections.md (7. AP30/30A/30B Comments on Special Sections)
- Created: raw/3-ap30-30a-technical-examination-a19ced6f.md (3. AP30/30A Technical Examination)
- Created: raw/4-ap30-30a-exercise-on-sps-reports-4d89bdd5.md (4. AP30/30A Exercise on SPS_REPORTs)
- Created: raw/1-ap30-30a-regulation-93b480db.md (1. AP30/30A Regulation)
- Created: raw/8-ap30-30a-spacecom.md (8. AP30/30A SpaceCom)
- Created: raw/5-ap30b-regulation-a47c9413.md (5. AP30B Regulation)
- Created: raw/br-seminar-powerpoint-presentation.md (BR Seminar PowerPoint Presentation)
- Created: raw/10-ap30-30a-30b-when-br-ific-is-issued.md (10. AP30/30A/30B when BR IFIC is issued)
- Created: raw/ws-a3030a30b-web-brific-av.md (WS_A3030A30B_Web_BRIFIC_AV)
- Created: raw/2-ap30-30a-submission-exercise-3387c194.md (2. AP30/30A Submission Exercise)
- Created: raw/gibc-ap30b.md (GIBC AP30B)
- Created: raw/ap30b-submission-exercise.md (AP30B Submission Exercise)
- Created: raw/0-introduction-5ca6bd89.md (0. Introduction)
- Created: raw/9-1-ap30-30a-30b-administrative-due-diligence-res49.md (9.1. AP30/30A/30B Administrative Due Diligence (RES49))
- Created: raw/2-ap30-30a-technical-examination.md (2. AP30/30A Technical Examination)
- Created: raw/5-ap30-30a-30b-comments-on-special-sections.md (5. AP30/30A/30B Comments on Special Sections)
- Created: raw/6-ap30-30a-spacecom.md (6. AP30/30A SpaceCom)
- Created: raw/1-ap30-30a-submission-exercise.md (1. AP30/30A Submission Exercise)
- Created: raw/3-ap30-30a-exercise-on-sps-reports.md (3. AP30/30A Exercise on SPS_REPORTs)
- Created: raw/7-ap30-30a-30b-web-and-br-ific.md (7. AP30/30A/30B Web and BR IFIC)
- Created: raw/ap30b-exercise-on-technical-examination-gibc.md (AP30B Exercise on technical examination / GIBC)
- Created: raw/9-2-ap30-30a-30b-exercise-on-new-res49.md (9.2. AP30/30A/30B Exercise on new RES49)
- Created: raw/9-3-ap30-30a-30b-exercise-to-modify-a-res49.md (9.3. AP30/30A/30B Exercise to modify a RES49)
- Created: raw/8-ap30-30a-30b-when-br-ific-is-issued.md (8. AP30/30A/30B when BR IFIC is issued)
- Created: raw/0-introduction-to-workshop.md (0. Introduction to Workshop)
- Created: raw/0-introduction-to-bss-and-fss-plans.md (0. Introduction to BSS and FSS Plans)
- Created: raw/1-summary-of-wrc-15-decisions-on-plans.md (1. Summary of WRC-15 decisions on Plans)
- Created: raw/2-ap30-30a-submission-exercise-eb6c6f39.md (2. AP30/30A Submission Exercise)
- Created: raw/3-ap30b-submission-exercise.md (3. AP30B Submission Exercise)
- Created: raw/ap30-30a-analysis-of-technical-examination-results.md (AP30/30A Analysis of Technical Examination results)
- Created: raw/5-ap30b-analysis-of-technical-examination-results.md (5. AP30B Analysis of Technical Examination results)
- Created: raw/6-1-ap30-30a-30b-commenting-procedure-for-plans.md (6.1 AP30/30A/30B Commenting procedure for Plans)
- Created: raw/6-2-ap30-30a-exercise-on-spacecom.md (6.2 AP30/30A Exercise on SpaceCom)
- Created: raw/0-introduction-to-bss-and-fss-plans-ccc02ea3.md (0. Introduction to BSS and FSS Plans)
- Created: raw/1-plan-and-list-procedure.md (1. Plan and List Procedure)
- Created: raw/2-ap30-30a-submission-exercise-df60658d.md (2. AP30/30A Submission Exercise)
- Created: raw/3-ap30b-submission-exercise-87564c78.md (3. AP30B Submission Exercise)
- Created: raw/ap30b-analysis-of-technical-examination-results.md (AP30B Analysis of Technical Examination results)
- Created: raw/5-ap30-30a-analysis-of-technical-examination-results.md (5. AP30/30A Analysis of Technical Examination results)
- Created: raw/6-ap30-30a-part-b-submission.md (6 AP30/30A Part B submission)
- Created: raw/7-ap30b-part-b-submission.md (7 AP30B Part B submission)
- Created: raw/8-considerations-on-part-a-and-part-b-submissions.md (8 Considerations on Part A and Part B submissions)
- Created: raw/9-commenting-procedures.md (9 Commenting procedures)
- Created: raw/itu-r-report-2171.md (ITU-R Report 2171)
- Created: raw/itu-r-report-2233.md (ITU-R Report 2233​)
- Created: raw/resolution-155-wrc-15.md (Resolution 155 (WRC-15))
- Created: raw/sns-ref-list-2022-annexes.md (SNS-ref-list-2022-annexes)
- Created: raw/sns-ref-list-2022-a.md (SNS-ref-list-2022_a)
- Created: raw/sns-ref-list-2022-c.md (SNS-ref-list-2022_c)
- Created: raw/sns-ref-list-2022-e.md (SNS-ref-list-2022_e)
- Created: raw/sns-ref-list-2022-f.md (SNS-ref-list-2022_f)
- Created: raw/sns-ref-list-2022-r.md (SNS-ref-list-2022_r)
- Created: raw/sns-ref-list-2022-s.md (SNS-ref-list-2022_s)
- Created: raw/sns-ref-list-2023-annexes-2023.md (SNS-ref-list-2023-annexes-2023)
- Created: raw/sns-ref-list-2023-a.md (SNS-ref-list-2023_a)
- Created: raw/sns-ref-list-2023-c.md (SNS-ref-list-2023_c)
- Created: raw/sns-ref-list-2023-e.md (SNS-ref-list-2023_e)
- Created: raw/sns-ref-list-2023-f.md (SNS-ref-list-2023_f)
- Created: raw/sns-ref-list-2023-r.md (SNS-ref-list-2023_r)
- Created: raw/sns-ref-list-2023-s.md (SNS-ref-list-2023_s)
- Created: raw/sns-ref-list-2024-annexes.md (SNS-ref-list-2024-annexes)
- Created: raw/sns-ref-list-2024-a.md (SNS-ref-list-2024_a)
- Created: raw/sns-ref-list-2024-c.md (SNS-ref-list-2024_c)
- Created: raw/sns-ref-list-2024-e.md (SNS-ref-list-2024_e)
- Created: raw/sns-ref-list-2024-f.md (SNS-ref-list-2024_f)
- Created: raw/sns-ref-list-2024-r.md (SNS-ref-list-2024_r)
- Created: raw/sns-ref-list-2024-s.md (SNS-ref-list-2024_s)
- Created: raw/sns-ref-list-2025-annexes.md (SNS-ref-list-2025-annexes)
- Created: raw/sns-ref-list-2025-a.md (SNS-ref-list-2025_a)
- Created: raw/sns-ref-list-2025-c.md (SNS-ref-list-2025_c)
- Created: raw/sns-ref-list-2025-e.md (SNS-ref-list-2025_e)
- Created: raw/sns-ref-list-2025-f.md (SNS-ref-list-2025_f)
- Created: raw/sns-ref-list-2025-r.md (SNS-ref-list-2025_r)
- Created: raw/sns-ref-list-2025-s.md (SNS-ref-list-2025_s)
- Created: raw/click-here-for-a-list-of-geostationary-satellite-networks-in-the-broadcasting-satellite-service-bss-and-its-associated-feeder-links-notified-and-published-in-application-of-the-provisions-of-article-5-of-appendices-30-and-30a-of-the-radio-regulations.md (Click here for a list of geostationary-satellite networks in the broadcasting-satellite Service (BSS) and its associated feeder links notified and published in application of the provisions of Article 5 of Appendices 30 and 30A of the Radio Regulations.)
- Created: raw/click-here-for-a-list-of-geostationary-satellite-networks-in-the-fixed-satellite-service-fss-notified-and-published-in-application-of-the-provisions-of-article-8-of-appendix-30b-of-the-radio-regulations.md (Click here for a list of geostationary-satellite networks in the fixed-satellite Service (FSS) notified and published in application of the provisions of Article 8 of Appendix 30B of the Radio Regulations.)
- Created: raw/final-act.md (Final Act)
- Created: raw/resolution-1.md (Resolution 1)
- Created: raw/resolution-2.md (Resolution 2)
- Created: raw/space-protocol.md (Space Protocol)
- Created: raw/procedure-in-e-submission.md (Procedure in e-Submission)
- Created: raw/types-of-resubmission-and-required-actions.md (Types of Resubmission and required actions)
- Created: raw/first-notification.md (First notification​)
- Created: raw/request-for-no-11-32-examination.md (Request for No. 11.32 examination)
- Created: raw/request-for-no-11-32a-examination.md (Request for No. 11.32A examination​)
- Created: raw/request-for-no-11-32a-or-no-11-41.md (Request for No.11.32A or No. 11.41)
- Created: raw/capture-of-coordination-agreement-with-administrations-at-group-level.md (Capture of coordination agreement with administrations at group level​)
- Created: raw/user-interface.md (User interface)
- Created: raw/user-interface-737b0683.md (User interface)
- Created: raw/procedure-in-br-sis-validation.md (Procedure in BR-SIS Validation​)
- Created: raw/gso-ap30b-esi-m-resolution-121-wrc-23.md (GSO ​ AP30B- ESI​M - Resolution 121 (WRC-23))
- Created: raw/guide-to-capture-of-steerable-beams-for-compliance-with-rop-no-21-16.md (Guide to capture of steerable beams for compliance with ROP No.21.16)
- Created: raw/inter-satellite-link-resolution-679-wrc-23.md (Inter-satellite link - Resolution 679 (WRC-23))
- Created: raw/new-spacecap-interface-for-satellite-networks-subject-to-epfd-limits.md (New SpaceCap interface for satellite networks subject to EPFD limits)
- Created: raw/6-1-c-8-b-3-c-necessary-bandwidth-for-active-sensors.md (6.1. ​​​​​​​ C.8.b.3.c Necessary bandwidth for Active Sensors​)
- Created: raw/guideline-of-capturing-service-area-by-latitude.md (Guideline of capturing service area by latitude)
- Created: raw/guide-to-capture-of-steerable-beams-for-compliance-with-rop-no-21-16-e83a4ff3.md (Guide to capture of steerable beams for compliance with ROP No.21.16​)
- Created: raw/guideline-on-how-to-merge-api-and-cr-into-one-notification-notice.md (Guideline on how to merge API and CR into one Notification notice​)
- Created: raw/simplified-guideline-on-how-to-capture-convert-service-area-from-srs-in-to-gims.md (Simplified guideline on how to capture (convert) service area (from SRS) in/to GIMS)
- Created: raw/liaison-statement-to-working-parties-4c-5a-7b-and-7c.md (Liaison statement to Working Parties 4C, 5A, 7B and 7C​)
- Created: raw/guide-on-rr5fatviewer-for-space-services.md (Guide on RR5FATViewer for Space Services)
- Created: raw/rr5fatviewer-users-guide.md (RR5FATViewer Users Guide​)
- Created: raw/programme.md (Programme)
- Created: raw/list-of-participants.md (List of Participants)
- Created: raw/registration-procedure.md (Registration Procedure)
- Created: raw/speakers-bios.md (Speakers' Bios)
- Created: raw/mr-alexandre-vallet.md (Mr. Alexandre Vallet)
- Created: raw/mr-bharat-dudhia.md (Mr. Bharat Dudhia)
- Created: raw/dick-tauber.md (Dick Tauber)
- Created: raw/mr-ethan-lavan.md (Mr. Ethan Lavan)
- Created: raw/moderated-by-guido-baraglia-director-sales-marketing-emea-sat-corp.md (( Moderated by Guido Baraglia, Director, Sales & Marketing, EMEA – SAT corp))
- Created: raw/howard-feldman.md (Howard Feldman)
- Created: raw/mrs-julie-zoller.md (Mrs Julie Zoller)
- Created: raw/lisa-hobbs.md (Lisa Hobbs)
- Created: raw/mark-rawlins.md (Mark Rawlins)
- Created: raw/martin-coleman.md (Martin Coleman)
- Created: raw/mr-mehdi-siasifar.md (Mr. Mehdi Siasifar)
- Created: raw/nicolas-dubik.md (Nicolas Dubik)
- Created: raw/mr-nigel-fry.md (Mr. Nigel Fry)
- Created: raw/mrs-harrison-patricia.md (Mrs. Harrison Patricia)
- Created: raw/pierre-berta.md (Pierre Berta)
- Created: raw/dr-rob-rideout.md (Dr. Rob Rideout)
- Created: raw/roland-smith.md (Roland Smith)
- Created: raw/mrs-tanja-masson-zwaa-n.md (Mrs. Tanja Masson - Zwaa n)
- Created: raw/thierry-balanche.md (Thierry Balanche)
- Created: raw/mr-victor-vasiliev.md (Mr. Victor Vasiliev)
- Created: raw/mr-yasir-hassan.md (Mr. Yasir Hassan)
- Created: raw/dr-ibrahim-oz.md (Dr. Ibrahim Oz)
- Created: raw/prague-declaration-on-small-satellite-regulation-and-communication-systems.md (Prague Declaration on Small Satellite Regulation and Communication Systems)
- Created: raw/english.md (English)
- Created: raw/fran-ais.md (Français)
- Created: raw/espa-ol.md (Español)
- Created: raw/practical-information-about-argentina.md (Practical Information about Argentina)
- Created: raw/keynote-speech-by-yvon-henri-itu.md (Keynote Speech by Yvon Henri - ITU)
- Created: raw/opening-speech-by-hector-huici-secretary-icts-argentina.md (Opening Speech by Hector Huici - Secretary ICTs Argentina)
- Created: raw/english-bfbc5dc1.md (English)
- Created: raw/fran-ais-dfc2a030.md (Français)
- Created: raw/espa-ol-802945a8.md (Español)
- Created: raw/practical-information-about-argentina-1bd460ec.md (Practical Information about Argentina)
- Created: raw/list-of-participants-42eef7e9.md (List of Participants)
- Created: raw/opening-by-mr-maniewicz-director-br.md (Opening by Mr. Maniewicz, Director BR)
- Created: raw/hotel-padma-resort-booking-form.md (Hotel Padma Resort Booking Form)
- Created: raw/symposium-programme.md (Symposium Programme)
- Created: raw/invitation.md (Invitation)
- Created: raw/speaker-guidelines.md (Speaker Guidelines)

## [2026-06-11] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T092925Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T092925Z/ingest-report.jsonl
- Created raw pages: 1
- Created: raw/interference-to-space-services.md (Interference to Space Services)

## [2026-06-11] download+ingest | ITU-R Space Services document batch
- Seed: `itu-r-space`
- Scope: `--max-pages 60`, skipped known files, excluded ZIP/MDB data packages.
- Downloaded/recorded successful files in state: 276 for this space document batch.
- Remaining discovered but not downloadable in this pass: 3 official links returning 401/404.
- Processed manifests:
  - downloads/itu/20260611T081523Z/manifest.jsonl
  - downloads/itu/20260611T082443Z/manifest.jsonl
  - downloads/itu/20260611T085031Z/manifest.jsonl
  - downloads/itu/20260611T090338Z/manifest.jsonl
  - downloads/itu/20260611T092925Z/manifest.jsonl
- Ingest result: 282 newly processed manifest items, all extracted successfully; no unsupported files and no empty extracted text.
- Extraction methods used: pypdf, textutil, openpyxl, and built-in UTF-8 text decoding.

## [2026-06-11] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T054711Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T054711Z/ingest-report-pdf-retry.jsonl
- Created raw pages: 1
- Created: raw/publication-catalogue.md (Publication Catalogue)

## [2026-06-11] download+ingest | Space Networks Hub document batch
- Seed: `space-networks-hub`
- Scope: `--max-pages 80`, skipped known files, excluded ZIP/MDB data packages.
- Download manifest: downloads/itu/20260611T110000Z/manifest.jsonl
- Downloaded files: 11
- Ingest report: downloads/itu/20260611T110000Z/ingest-report.jsonl
- Created raw pages: 11
- Verification: follow-up dry-run found 107 known files and only one remaining known 401 URL.

## [2026-06-11] update | Terrestrial seed language and boundary filtering
- Updated: tools/itu_sources.json
- Removed broad `https://www.itu.int/pub/` traversal from `itu-r-terrestrial`.
- Kept direct official file prefixes `https://www.itu.int/dms_pub` and `https://www.itu.int/dms_pubrec`.
- Updated: tools/itu_download_agent.py
- Added generic filename language suffix detection for files such as `_E`, `_ZH`, `_FR`, `_S`, and full language names.
- Added source link text language filtering so explicit non-C/E links such as `Español` and `Français` are skipped.

## [2026-06-11] download+ingest | ITU-R Terrestrial Services document batch
- Seed: `itu-r-terrestrial`
- Scope: `--max-pages 60`, skipped known files, excluded ZIP/MDB data packages.
- Download manifests:
  - downloads/itu/20260611T111504Z/manifest.jsonl
  - downloads/itu/20260611T112611Z/manifest.jsonl
- Download result: 210 successful files and 2 official 404 errors.
- Ingest result: 207 raw pages created, all extracted successfully.
- Skipped during ingest: 3 files with explicit non-C/E link text.
- Verification: follow-up dry-run found 210 known files and only 2 remaining official 404 URLs.

## [2026-06-11] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T110000Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T110000Z/ingest-report.jsonl
- Created raw pages: 11
- Created: raw/br-ific-3009-correction-to-br-ific-2999.md (BR IFIC 3009: Correction to BR IFIC 2999)
- Created: raw/br-ific-3006-update-of-e-submission-system.md (BR IFIC 3006: Update of e-Submission system)
- Created: raw/br-ific-3012-br-ific-online.md (BR IFIC 3012: BR IFIC online)
- Created: raw/br-ific-3013-br-ific-online.md (BR IFIC 3013: BR IFIC online​)
- Created: raw/presentation-of-the-br-ific-space-services.md (Presentation of the BR IFIC (Space services)​)
- Created: raw/explanation.md (Explanation)
- Created: raw/sns-v9-1-diagram.md (SNS V9.1 diagram)
- Created: raw/how-to-consult-exceedingly-large-notices.md (How to consult exceedingly large notices​)
- Created: raw/br-ific-user-guide.md (BR IFIC user guide)
- Created: raw/sns-v9-1.md (SNS V9.1)
- Created: raw/itu-r-contribution-to-the-report-on-the-long-term-sustainability-of-outer-space-activities.md (ITU-R Contribution to the Report on the Long-term sustainability of outer space activities)

## [2026-06-11] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T111504Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T111504Z/ingest-report.jsonl
- Created raw pages: 96
- Created: raw/publication-notice.md (Publication notice)
- Created: raw/parts1-2-3.md (Parts1/2/3)
- Created: raw/parts1-2-3-29d8d5aa.md (Parts1/2/3)
- Created: raw/parts1-2-3-ba3aebe2.md (Parts1/2/3)
- Created: raw/parts1-2-3-c089a735.md (Parts1/2/3)
- Created: raw/parts1-2-3-c0cab354.md (Parts1/2/3)
- Created: raw/parts1-2-3-7ca02f98.md (Parts1/2/3)
- Created: raw/parts1-2-3-438f3cbb.md (Parts1/2/3)
- Created: raw/parts1-2-3-d512b580.md (Parts1/2/3)
- Created: raw/parts1-2-3-be8ad4d4.md (Parts1/2/3)
- Created: raw/parts1-2-3-12c4a467.md (Parts1/2/3)
- Created: raw/using-the-br-ific-with-other-br-tools.md (Using the BR IFIC with other BR tools)
- Created: raw/t-he-master-international-frequency-register-mifr-including-all-the-frequencies-prescribed-for-common-use.md (t​he Master International Frequency Register (MIFR) (including all the frequencies prescribed for common use)​;)
- Created: raw/itu-source-c7425b2c.md (前言)
- Created: raw/readme.md (ReadMe)
- Created: raw/readme-ac20989c.md (ReadMe)
- Created: raw/readme-5b97cc0a.md (ReadMe)
- Created: raw/readme-09152873.md (ReadMe)
- Created: raw/readme-8f146454.md (ReadMe)
- Created: raw/readme-a1f29717.md (ReadMe)
- Created: raw/readme-3128213e.md (ReadMe)
- Created: raw/readme-9296f761.md (ReadMe)
- Created: raw/readme-a85f1d1f.md (ReadMe)
- Created: raw/readme-0ab8765b.md (ReadMe)
- Created: raw/239.md (239)
- Created: raw/240.md (240)
- Created: raw/241.md (241)
- Created: raw/242.md (242)
- Created: raw/243.md (243)
- Created: raw/156.md (156)
- Created: raw/157.md (157)
- Created: raw/158.md (158)
- Created: raw/159.md (159)
- Created: raw/160.md (160)
- Created: raw/161.md (161)
- Created: raw/162.md (162)
- Created: raw/163.md (163)
- Created: raw/164.md (164)
- Created: raw/165.md (165)
- Created: raw/225.md (225)
- Created: raw/226.md (226)
- Created: raw/227.md (227)
- Created: raw/228.md (228)
- Created: raw/229.md (229)
- Created: raw/230.md (230)
- Created: raw/359.md (359)
- Created: raw/360.md (360)
- Created: raw/361.md (361)
- Created: raw/362.md (362)
- Created: raw/363.md (363)
- Created: raw/1092-1093-1094.md (1092, 1093 & 1094)
- Created: raw/1095-1096.md (1095 & 1096)
- Created: raw/1097-1098-1099-1100.md (1097, 1098, 1099 & 1100)
- Created: raw/1101-1102.md (1101 & 1102)
- Created: raw/1103.md (1103)
- Created: raw/1104-1105-1106.md (1104, 1105 & 1106)
- Created: raw/1107-1108.md (1107 & 1108)
- Created: raw/1109-1110-1111-1112-1113-1114.md (1109, 1110, 1111, 1112, 1113 & 1114)
- Created: raw/525-526.md (525 & 526)
- Created: raw/527-528.md (527 & 528)
- Created: raw/529-530.md (529 & 530)
- Created: raw/531.md (531)
- Created: raw/532-533-534-535.md (532, 533, 534 & 535)
- Created: raw/536.md (536)
- Created: raw/537-538.md (537 & 538)
- Created: raw/english-338fdeef.md (English)
- Created: raw/english-3f7b9857.md (English)
- Created: raw/english-e2e20e53.md (English)
- Created: raw/engl-ish.md (Engl​ish)
- Created: raw/general-criteria-conditions-approved-by-the-1st-frequency-coordination-meeting-on-ge8-4-plan-optimization-for-africa.md (General criteria/conditions approved by the 1st Frequency Coordination Meeting on GE8​​4 Plan optimization for Africa)
- Created: raw/general-criteria-conditions-to-be-approved-by-the-1st-frequency-coordination-meeting-on-ge84-plan-optimization-for-africa.md (General criteria/conditions to be approved by the 1st frequency coordination meeting on GE84 Plan optimization for Africa)
- Created: raw/preliminary-program.md (Preliminary Program)
- Created: raw/english-7ab2f8c8.md (English)
- Created: raw/info-ge84opt-1.md (INFO / GE84Opt-1)
- Created: raw/info-ge84opt-2-it-u-tools-for-preparation-and-validation-of-requirements.md (INFO / GE84Opt-2 - IT​U Tools for preparation and Validation of requirements)
- Created: raw/invitation-letter.md (Invitation Letter​)
- Created: raw/ge84-optimization-tool-in-etools.md (GE84 Optimization tool in eTools)
- Created: raw/ge84-optimization-tool-in-etools-5956feaa.md (GE84 Optimization tool in eTools)
- Created: raw/ge84-plan-optimization-project-general-overview.md (GE84 Plan optimization project general overview)
- Created: raw/compatibility-analysis-for-new-frequency-requirements.md (Compatibility analysis for new frequency requirements)
- Created: raw/compatibility-analysis-for-new-frequency-requirements-a129bdab.md (Compatibility analysis for new frequency requirements)
- Created: raw/installation-of-the-br-software.md (Installation of the BR software)
- Created: raw/tools-for-preparation-and-validation-of-requirements.md (Tools for preparation and validation of requirements)
- Created: raw/overview-of-the-ebroadcasting-platform.md (Overview of the eBroadcasting platform)
- Created: raw/propagation-model-tools-using-rec-itu-r-p-1812-and-p-1546.md (Propagation model tools using Rec. ITU-R P.1812 and P.1546)
- Created: raw/general-criteria-conditions-as-approved-by-the-1st-frequency-coordination-meeting-on-ge84-plan-optimization-for-africa.md (General criteria/conditions as approved by the 1st frequency coordination meeting on GE84 Plan optimization for Africa)
- Created: raw/invitation-letter-c0a92119.md (Invitation Letter​)
- Created: raw/preliminary-program-9378a3ad.md (Preliminary Program)
- Created: raw/invitation-letter-cd45cd63.md (Invitation Letter)
- Created: raw/practical-session-groups.md (Practical session Groups)
- Created: raw/circular-letter-cr-448.md (Circular ​Letter CR/448)
- Created: raw/compatibility-analysis-on-etools.md (Compatibility analysis on eTools)
- Created: raw/optimization-on-etools.md (Optimization on eTools)
- Created: raw/english-a4b5c66e.md (English)
- Created: raw/english-cc71bffb.md (English)
- Created: raw/fran-ais-f6cab7ed.md (Franç​ais)

## [2026-06-11] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T112611Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T112611Z/ingest-report.jsonl
- Created raw pages: 111
- Created: raw/ge84-optimization-project.md (GE84 Optimization Project)
- Created: raw/ge84-plan-optimization-project-general-overview-52118ef2.md (GE84 Plan optimization project general overview)
- Created: raw/ge84-plan-procedures.md (GE84 Plan Procedures)
- Created: raw/brief-status-of-atu-r-main-programs.md (Brief Status of ATU-R Main Programs)
- Created: raw/digital-audio-broadcasting-in-the-uk.md (Digital Audio Broadcasting in the UK)
- Created: raw/digital-audio-broadcasting-in-france.md (Digital Audio Broadcasting in France)
- Created: raw/ge84-calculations-on-etools.md (GE84 calculations on eTools)
- Created: raw/ge84-optimization-tool-new-features.md (GE84 Optimization tool - New features)
- Created: raw/search-for-new-fm-frequencies.md (Search for new FM frequencies)
- Created: raw/ebroadcasting.md (eBroadcasting)
- Created: raw/propagation-model-tools-rec-itu-r-p-1812-and-itu-r-p-1546.md (Propagation model tools - Rec. ITU-R P.1812 and ITU-R P.1546)
- Created: raw/article-5-flowchart.md (Article 5 - flowchart))
- Created: raw/faq-on-the-transition-period.md (FAQ on the transition period)
- Created: raw/article-4-flowchart.md (Article 4 - flowchart)
- Created: raw/article-4-flowchart-c5f7f3ab.md (Article 4 - flowchart)
- Created: raw/article4-flowchart.md (Article4 - flowchart)
- Created: raw/article-4-flowchart-7c000540.md (Article 4 - flowchart)
- Created: raw/article-4-flowchart-fe92ce4d.md (Article 4 - flowchart)
- Created: raw/article-5-flowchart-1fbfe177.md (Article 5 - flowchart)
- Created: raw/technical-data-used-by-european-vhf-uhf-broadcasting-conference-1961.md (Technical Data used by European VHF/UHF Broadcasting Conference, 1961)
- Created: raw/list-of-administrations.md (List of Administrations)
- Created: raw/recommendation-itu-r-m-1874-technical-and-operational-characteristics-of-oceanographic-radars-operating-in-sub-bands-within-the-frequency-range-3-50-mhz.md (Recommendation ITU-R M.1874 Technical and operational characteristics of oceanographic radars operating in sub-bands within the frequency range 3-50 MHz)
- Created: raw/report-itu-r-m-2234-the-feasibility-of-sharing-sub-bands-between-oceanographic-radars-operating-in-the-radiolocation-service-and-fixed-and-mobile-services-within-the-frequency-band-3-50-mhz.md (Report ITU-R M.2234 The feasibility of sharing sub-bands between oceanographic radars operating in the radiolocation service and fixed and mobile services within the frequency band 3-50 MHz)
- Created: raw/resolutions-612-wrc-12.md (Resolutions 612 (WRC-12))
- Created: raw/flowchart-on-coordination-procedure-for-other-primary-services-under-article-4-of-regional-agreement-ge06.md (Flowchart on coordination procedure for other primary services under Article 4 of Regional Agreement GE06)
- Created: raw/flowchart-on-notification-procedure-for-other-primary-services-under-article-5-of-regional-agreement-ge06.md (Flowchart on notification procedure for other primary services under Article 5 of Regional Agreement GE06)
- Created: raw/ge06-procedures-for-primary-terrestrial-services-other-than-broadcasting-in-the-planning-area-and-bands-governed-by-the-regional-agreement-ge06.md (GE06 procedures for primary terrestrial services other than broadcasting in the planning area and bands governed by the Regional Agreement GE06)
- Created: raw/ge06l-original-list-of-assignments-to-other-primary-terrestrial-services-as-of-17-06-2006.md (GE06L - original List of assignments to other primary terrestrial services (as of 17.06.2006))
- Created: raw/appendix-25-to-rr.md (Appendix 25 to RR)
- Created: raw/appendix-26-to-rr.md (​Appendix 26 to RR)
- Created: raw/appendix-27-to-rr.md (Appendix 27 to RR)
- Created: raw/terrestrial-stations-non-shared-non-planned-bands.md (Terrestrial stations (non-shared, non-planned bands);)
- Created: raw/terrestrial-stations-operating-in-the-bands-above-100-mhz-shared-with-space-services-shared-bands.md (Terrestrial stations operating in the bands above 100 MHz shared with Space services (shared bands);)
- Created: raw/transmitting-or-receiving-coast-radiotelephone-stations-in-the-exclusive-maritime-mobile-bands-between-4-000-and-27-500-khz-rr-appendix-25.md (Transmitting or receiving coast radiotelephone stations in the exclusive Maritime mobile bands between 4 000 and 27 500 kHz (RR Appendix 25);)
- Created: raw/aeronautical-stations-in-the-exclusive-aeronautical-mobile-or-bands-between-3-025-and-18-030-khz-rr-appendix-26.md (Aeronautical stations in the exclusive aeronautical mobile (OR) bands between 3 025 and 18 030 kHz (RR Appendix 26);)
- Created: raw/aeronautical-stations-in-the-exclusive-aeronautical-mobile-r-bands-between-2-850-and-22-000-khz-rr-appendix-27.md (Aeronautical stations in the exclusive aeronautical mobile (R) bands between 2 850 and 22 000 kHz (RR Appendix 27);)
- Created: raw/maritime-radionavigation-service-stations-in-the-european-maritime-area-in-the-frequency-band-283-5-315-khz-submitted-by-parties-to-the-agreement-ge85-ema.md (Maritime radionavigation service stations in the European Maritime Area in the frequency band 283.5 - 315 kHz, submitted by parties to the Agreement (GE85-EMA);)
- Created: raw/aeronautical-radionavigation-stations-in-the-european-maritime-area-in-the-band-283-5-315-khz-submitted-by-parties-to-the-agreement-ge85-ema.md (Aeronautical radionavigation stations in the European Maritime Area in the band 283.5-315 kHz, submitted by parties to the Agreement (GE85-EMA);)
- Created: raw/maritime-mobile-and-aeronautical-radionavigation-stations-in-frequency-bands-415-435-435-495-505-526-5-1-606-5-1-625-1-635-1-800-2-045-2-160-khz-submitted-by-parties-to-the-agreement-ge85-mm-r1.md (Maritime mobile and aeronautical radionavigation stations in frequency bands 415 - 435, 435 - 495, 505 - 526.5, 1 606.5 - 1 625, 1 635 - 1 800, 2 045 - 2 160 kHz, submitted by parties to the Agreement (GE85-MM-R1);)
- Created: raw/fixed-and-land-mobile-stations-in-frequency-bands-1-606-5-1-625-khz-1-635-1-800-khz-submitted-by-parties-to-the-agreement-ge85-mm-r1.md (Fixed and land mobile stations in frequency bands 1 606.5 - 1 625 kHz, 1 635 - 1 800 kHz, submitted by parties to the Agreement (GE85-MM-R1).)
- Created: raw/coordination-procedure-under-the-provision-of-rr9-21.md (Coordination procedure under the provision of RR9.21)
- Created: raw/section-i-general-provisions.md (Section I - General provisions)
- Created: raw/section-ii-allocation-of-international-series-and-assignment-of-call-signs.md (Section II - Allocation of international series and assignment of call signs)
- Created: raw/section-iii-formation-of-call-signs.md (Section III - Formation of call signs)
- Created: raw/section-iv-identification-of-stations-using-radiotelephony.md (Section IV - Identification of stations using radiotelephony)
- Created: raw/section-v-selective-call-numbers-in-the-maritime-mobile-service.md (Section V - Selective call numbers in the maritime mobile Service)
- Created: raw/section-vi-maritime-mobile-service-identities-in-the-maritime-mobile-service-and-the-maritime-mobile-satellite-service.md (Section VI - Maritime mobile service identities in the maritime mobile service and the maritime mobile-satellite service)
- Created: raw/section-vii-special-provisions.md (Section VII - Special provisions)
- Created: raw/table-of-call-sign-formation-possibilities.md (​Table of call sign formation possibilities)
- Created: raw/coordination-of-terrestrial-stations-operating-in-the-bands-shared-with-space-services.md (Coordination of terrestrial stations operating in the bands shared with space services:)
- Created: raw/examination-with-respect-to-conformity-with-coordination-procedures.md (Examination with respect to conformity with coordination procedures;)
- Created: raw/examination-with-respect-to-conformity-with-a-world-or-regional-plan.md (Examination with respect to conformity with a world or regional plan;)
- Created: raw/resolution-5-of-ge85-mm-r1.md (Resolution 5 of GE85-MM-R1)
- Created: raw/overview-of-frequency-allotment-and-assignment-plans.md (​ Overview of frequency allotment and assignment Plans)
- Created: raw/regulatory-examination.md (Regulatory examination;)
- Created: raw/rr5-15.md (RR5.15)
- Created: raw/technical-examination-e-g-probability-of-harmful-interference.md (Technical examination (e.g. probability of harmful interference).)
- Created: raw/article-6-of-the-radio-regulations.md (Article 6 of the Radio Regulations)
- Created: raw/1-st.md (​ 1​ st)
- Created: raw/documents-with-which-stations-on-board-ship-and-aircraft-shall-be-provided-appendix-16.md (Documents with which stations on board ship and aircraft shall be provided (Appendix 16))
- Created: raw/aton-e.md (AtoN-E)
- Created: raw/example-of-notification-file-multiple-ship-stations.md (Example of notification file (multiple ship stations))
- Created: raw/data-elements-for-electronic-submission-pdf.md (Data elements for electronic submission (PDF))
- Created: raw/example.md (Example ​)
- Created: raw/example-c564d4e5.md (Example)
- Created: raw/example-cb9873e6.md (Example)
- Created: raw/description-of-fields.md (Description of fields)
- Created: raw/manufacturer-ids-for-devices-using-a-freeform-number-identity.md (​Manufacturer IDs for devices using a freeform number identity)
- Created: raw/ais-automatic-identification-system-service.md (AIS - Automatic Identification System service)
- Created: raw/ces-cp-systems-in-the-maritime-mobile-satellite-service-that-provide-a-public-correspondence-service.md (CES-CP - Systems in the maritime mobile satellite service that provide a public correspondence service)
- Created: raw/ces-coast-earth-stations.md (CES - Coast earth stations)
- Created: raw/cp-public-correspondence-service.md (CP - Public correspondence service)
- Created: raw/example-dsc-watch-service-form.md (Example DSC Watch Service form​)
- Created: raw/dsc-watch-watch-keeping-using-digital-selective-calling-techniques.md (DSC-WATCH - Watch-keeping using digital selective calling techniques ​)
- Created: raw/med-advice-transmitting-medical-advice.md (MED-ADVICE - Transmitting medical advice ​)
- Created: raw/meteo-meteo-bulletins.md (METEO - Meteo bulletins)
- Created: raw/navarea-navarea-coordinators.md (NAVAREA Navarea coordinators ​)
- Created: raw/navinfo-transmitting-to-ships-navigational-and-meteorological-warnings-and-urgent-information-msi.md (NAVINFO - Transmitting to ships navigational and meteorological warnings and urgent information (MSI ​)
- Created: raw/notice-nav-transmitting-notices-to-navigators.md (NOTICE-NAV - Transmitting notices to navigators)
- Created: raw/pilot-pilot-stations.md (PILOT - Pilot stations)
- Created: raw/portinfo-port-stations.md (PORTINFO - Port stations ​)
- Created: raw/rcc-s-rescue-coordination-centres-mrcc-rcc-mrsc-jrcc.md (RCC(s) - Rescue coordination centres (MRCC, RCC, MRSC, JRCC) ​)
- Created: raw/sar-agency.md (SAR AGENCY)
- Created: raw/utc-radio-time-signals.md (UTC - Radio time signals ​)
- Created: raw/vts-vts-vessel-traffic-services-stations.md (VTS - VTS (Vessel Traffic Services) stations)
- Created: raw/user-guide-and-reference-tables.md (User Guide and Reference Tables)
- Created: raw/frequently-asked-questions.md (Frequently asked questions)
- Created: raw/preparation-and-amendment-of-service-publications-and-online-information-systems-provisions-20-15-to-20-17.md (Preparation and amendment of service publications and online information systems (provisions 20.15 to 20.17))
- Created: raw/provisions-of-the-radio-regulations-concerning-ship-stations-radio-licences-pdf.md (Provisions of the Radio Regulations concerning ship stations radio licences.pdf)
- Created: raw/resolution-356-wrc-07.md (Resolution 356 (WRC-07))
- Created: raw/reference-tables.md (Reference tables​)
- Created: raw/notification-form-msword.md (Notification form (MSWord))
- Created: raw/standard-form-for-ship-station-licence-recommendation-7-rev-wrc-97.md (Standard form for ship station Licence -RECOMMENDATION 7 (REV.WRC-97))
- Created: raw/terminology-used-in-the-accounting-of-the-maritime-mobiles-services.md (Terminology used in the Accounting of the Maritime Mobiles Services >)
- Created: raw/list-v-user-guide.md (​​List V User Guide)
- Created: raw/notification-form-ms-word.md (Notification form (MS Word))
- Created: raw/notification-form-ms-word-4a3b4165.md (Notification form (MS Word))
- Created: raw/example-8ab4368f.md (Example)
- Created: raw/data-elements-for-electronic-notification-pdf.md (​ Data elements for electronic notification (PDF))
- Created: raw/electronic-data-format.md (electronic data format​)
- Created: raw/resolution-205-rev-wrc-19.md (Resolution 205 (Rev.WRC-19))
- Created: raw/preface.md (Preface >)
- Created: raw/appendix-10-of-the-rr.md (Appendix 10 of the RR)
- Created: raw/appendix-9-of-the-rr.md (Appendix 9 of the RR)
- Created: raw/article-15-of-the-rr.md (Article 15 of the RR)
- Created: raw/fxm-submission-guidelines.md (FXM Submission guidelines)
- Created: raw/guidelines.md (Guidelines)
- Created: raw/how-to-use-evalidation.md (How to use eValidation)
- Created: raw/lfmf-guidelines.md (LFMF Guidelines)
- Created: raw/learn-more.md (Learn more)
- Created: raw/os-guide-guidelines-for-ge06-submissions-related-to-terrestrial-services-other-than-broadcasting.md (OS-Guide (Guidelines for GE06 submissions related to terrestrial services other than broadcasting))

## [2026-06-11] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T120225Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T120225Z/ingest-report.jsonl
- Created raw pages: 260
- Created: raw/more-f9e8fe11.md (More)
- Created: raw/more-05379ee4.md (More)
- Created: raw/download-itu-smpte-agreement.md (Download ITU-SMPTE Agreement)
- Created: raw/download-itu-iec-agreement.md (Download ITU-IEC Agreement)
- Created: raw/download-itu-iso-agreement.md (Download ITU-ISO Agreement)
- Created: raw/template.md (Template)
- Created: raw/7-rev-wrc-97.md (7 (Rev.WRC-97)​)
- Created: raw/8-warc-79.md (8 (WARC-79)​)
- Created: raw/9-warc-79.md (9 (WARC-79)​)
- Created: raw/16-rev-wrc-19.md (16 (Rev.WRC-19))
- Created: raw/34-rev-wrc-23.md (34 (Rev.WRC-23))
- Created: raw/36-rev-wrc-19.md (36 (Rev.WRC-19)​​)
- Created: raw/37-rev-wrc-23.md (37 (Rev.WRC-23)​)
- Created: raw/63-rev-wrc-19.md (63 (Rev.WRC-19))
- Created: raw/71-warc-79.md (71 (WARC-79)​​)
- Created: raw/75-rev-wrc-15.md (75 (Rev.WRC-15)​​)
- Created: raw/76-wrc-12.md (76 (WRC-12))
- Created: raw/100-rev-wrc-03.md (100 (Rev.WRC-03)​​)
- Created: raw/206-rev-wrc-23.md (206 (Rev.WRC-23))
- Created: raw/207-re-v-wrc-19.md (207 (Re​v.WRC-19)​)
- Created: raw/208-wrc-19.md (208 (WRC-19)​)
- Created: raw/316-rev-wrc-19.md (316 (Rev.WRC-19)​)
- Created: raw/401-warc-79.md (401 (WARC-79))
- Created: raw/503-rev-wrc-19.md (503 (Rev.WRC-19))
- Created: raw/506-warc-79.md (506 (WARC-79)​)
- Created: raw/520-warc-92.md (520 (WARC-92))
- Created: raw/522-wrc-97.md (​​522 (WRC-97)​)
- Created: raw/608-rev-wrc-07.md (608 (Rev.WRC-07))
- Created: raw/622-wrc-97.md (​​622 (WRC-97)
- Created: raw/707-rev-wrc-23.md (707 (Rev.WRC-23)​)
- Created: raw/724-wrc-07.md (724 (WRC-07)​​)
- Created: raw/1-rev-wrc-97.md (​1 (Rev.WRC-97))
- Created: raw/2-rev-wrc-03.md (​​2 (Rev.WRC-03)​)
- Created: raw/7-rev-wrc-19.md (7 (Rev.WRC-19))
- Created: raw/10-rev-wrc-2000.md (​​ 10 (Rev.WRC-2000)​)
- Created: raw/13-rev-wrc-97.md (13 (Rev.WRC-97))
- Created: raw/15-rev-wrc-03.md (​​​15 (Rev.WRC-03)​)
- Created: raw/405-warc-79.md (405 (WARC-79))
- Created: raw/416-wrc-07.md (​​ 416 (WRC-07)​)
- Created: raw/417-rev-wrc-15.md (​​ 417 (Rev.WRC-15)​​)
- Created: raw/418-rev-wrc-19.md (418 (Rev.WRC-19))
- Created: raw/422-wrc-12.md (​​ 422 (WRC-12)​)
- Created: raw/425-rev-wrc-19.md (​​ 425 (Rev.WRC-19)​)
- Created: raw/20-rev-wrc-03.md (​​ 20 (Rev.WRC-03))
- Created: raw/506-rev-wrc-97.md (506 (Rev.WRC-97))
- Created: raw/507-rev-wrc-19.md (​​507 (Rev.WRC-19))
- Created: raw/517-rev-wrc-19.md (​​517 (Rev.WRC-19))
- Created: raw/526-rev-wrc-12.md (526 (Rev.WRC-12))
- Created: raw/528-rev-wrc-19.md (​​ 528 (Rev.WRC-19)​)
- Created: raw/536-wrc-97.md (536 (WRC-97))
- Created: raw/539-rev-wrc-19.md (539 (Rev.WRC-19))
- Created: raw/543-rev-wrc-19.md (​​ 543 (Rev.WRC-19)​)
- Created: raw/548-rev-wrc-12.md (548 (Rev.WRC-12))
- Created: raw/550-rev-wrc-19.md (​​ 550 (Rev.WRC-19)​​)
- Created: raw/554-wrc-12.md (​​554 (WRC-​12))
- Created: raw/558-wrc-19.md (​ 558 (WRC-19)​​)
- Created: raw/559-wrc-19.md (559 (WRC-19))
- Created: raw/608-rev-wrc-19.md (​​ 608 (Rev.WRC-19)​)
- Created: raw/609-rev-wrc-07.md (609 (Rev.WRC-07))
- Created: raw/610-rev-wrc-19.md (​​ 610 (Rev.WRC-19)​​)
- Created: raw/612-rev-wrc-12.md (​​ 612 (Rev.WRC-12)​)
- Created: raw/642-warc-79.md (642 (WARC-79))
- Created: raw/646-rev-wrc-19.md (​​ 646 (Rev.WRC-19)​)
- Created: raw/647-rev-wrc-19.md (647 (Rev.WRC-19))
- Created: raw/660-wrc-19.md (​​ 660 (WRC-19)​)
- Created: raw/703-rev-wrc-07.md (703 (Rev.WRC-07))
- Created: raw/705-rev-wrc-15.md (​​ 705 (Rev.WRC-15)​​)
- Created: raw/729-rev-wrc-07.md (729 (Rev.WRC-07))
- Created: raw/27-rev-wrc-19.md (27 (Rev.WRC-19))
- Created: raw/732-rev-wrc-12.md (​​​ 732 (Rev.WRC-12)​​)
- Created: raw/739-rev-wrc-19.md (​​ 739 (Rev.WRC-19)​)
- Created: raw/741-rev-wrc-15.md (741 (Rev.WRC-15))
- Created: raw/743-wrc-03.md (​​ 743 (WRC-03)​​)
- Created: raw/748-rev-wrc-19.md (​​ 748 (Rev.WRC-19))
- Created: raw/750-rev-wrc-19.md (750 (Rev.WRC-19))
- Created: raw/751-wrc-07.md (​​ 751 (WRC-07)​)
- Created: raw/itu-source-94623eac.md (​​)
- Created: raw/759-wrc-15.md (​759 (WRC-15))
- Created: raw/761-rev-wrc-19.md (761 (Rev.WRC-19))
- Created: raw/762-wrc-15.md (​​ 762 (WRC-15)​)
- Created: raw/768-wrc-19.md (768 (WRC-19))
- Created: raw/769-wrc-19.md (​​​ 769 (WRC-19)​)
- Created: raw/771-wrc-19.md (​​ 771 (WRC-19)​)
- Created: raw/34-rev-wrc-19.md (34 (Rev.WRC-19))
- Created: raw/901-rev-wrc-15.md (​​ 901 (Rev.WRC-15)​)
- Created: raw/903-rev-wrc-19.md (​​ 903 (Rev.WRC-19)​​​)
- Created: raw/906-rev-wrc-15.md (​​ 906 (Rev.WRC-15)​)
- Created: raw/4-rev-wrc-03.md (4 (Rev.WRC-03))
- Created: raw/40-rev-wrc-19.md (40 (Rev.WRC-19))
- Created: raw/42-rev-wrc-19.md (42 (Rev.WRC-19)​​)
- Created: raw/63-rev-wrc-12.md (63 (Rev.WRC-12))
- Created: raw/72-rev-wrc-19.md (​72 (Rev.WRC-19)​)
- Created: raw/74-rev-wrc-03.md (74 (Rev.WRC-03))
- Created: raw/80-rev-wrc-07.md (​ 80 (Rev.WRC-07)​)
- Created: raw/81-rev-wrc-15.md (81 (Rev.WRC-15)​)
- Created: raw/86-rev-wrc-07.md (86 (Rev.WRC-07))
- Created: raw/95-rev-wrc-19.md (​​95 (Rev.WRC-19)​)
- Created: raw/111-orb-88.md (111 (Orb-88))
- Created: raw/114-rev-wrc-15.md (114 (Rev.WRC 15))
- Created: raw/122-rev-wrc-19.md (122 (Rev.WRC-19))
- Created: raw/125-rev-wrc-12.md (125 (Rev.WRC-12))
- Created: raw/143-rev-wrc-19.md (​​143 (Rev.WRC-19))
- Created: raw/144-rev-wrc-15.md (​​144 (Rev.WRC-15))
- Created: raw/145-rev-wrc-19.md (145 (Rev.WRC-19)​)
- Created: raw/147-wrc-07.md (​147 (WRC-07)​)
- Created: raw/148-rev-wrc-15.md (​148 (Rev.WRC-15)​)
- Created: raw/149-rev-wrc-12.md (​149 (Rev.WRC-12)​)
- Created: raw/150-wrc-12.md (150 (WRC-12)​​​​)
- Created: raw/154-rev-wrc-15.md (154 (Rev.WRC-15))
- Created: raw/155-rev-wrc-19.md (155 (Rev.WRC-19)​​​)
- Created: raw/163-wrc-15.md (​​163 (WRC-15)​​)
- Created: raw/164-wrc-15.md (​​164 (WRC-15)​​​)
- Created: raw/205-rev-wrc-19.md (​​205 (Rev.WRC-19)​​)
- Created: raw/207-re-v-wrc-15.md (​207 (Re​v.WRC-15)​​)
- Created: raw/215-rev-wrc-12.md (215 (Rev.WRC-12))
- Created: raw/240-wrc-19.md (​240 (WRC-19)​)
- Created: raw/331-rev-wrc-12.md (​​331 (Rev.WRC-12)​)
- Created: raw/339-rev-wrc-07.md (​​339 (Rev.WRC-07)​)
- Created: raw/343-rev-wrc-12.md (​343 (Rev.WRC-12))
- Created: raw/344-rev-wrc-19.md (344 (Rev.WRC-19))
- Created: raw/352-wrc-03.md (352 (WRC-03))
- Created: raw/356-rev-wrc-19.md (356 (Rev.WRC-19))
- Created: raw/5-rev-wrc-23.md (5 (Rev.WRC-23))
- Created: raw/8-wrc-23.md (​8 (WRC-23)​​​)
- Created: raw/12-rev-wrc-23.md (12 (Rev.WRC-23)​​​​)
- Created: raw/18-rev-wrc-23.md (18 (Rev.WRC-23))
- Created: raw/22-rev-wrc-23.md (​22 (Rev.WRC-23)​)
- Created: raw/25-rev-wrc-23.md (25 (Rev.WRC-23))
- Created: raw/32-rev-wrc-23.md (32 (Rev.WRC-23))
- Created: raw/35-rev-wrc-23.md (​35 (Rev.WRC-23)​)
- Created: raw/49-rev-wrc-23.md (49 (Rev.WRC-23)​)
- Created: raw/55-rev-wrc-23.md (​55 (Rev.WRC-23)​)
- Created: raw/76-rev-wrc-23.md (76 (Rev.WRC-23))
- Created: raw/85-rev-wrc-23.md (​85 (Rev.WRC-23)​)
- Created: raw/99-rev-wrc-23.md (99 (Rev.WRC-23)​​​​​​)
- Created: raw/121-wrc-23.md (121 (WRC-23))
- Created: raw/123-wrc-23.md (123 (WRC-23))
- Created: raw/126-wrc-23.md (126 (WRC-23)​​)
- Created: raw/140-rev-wrc-23.md (140 (Rev.WRC-23)​​​​​)
- Created: raw/156-rev-wrc-23.md (156 (Rev.WRC-23)​​​)
- Created: raw/165-rev-wrc-23.md (​165 (Rev.WRC-23)​​​)
- Created: raw/166-rev-wrc-23.md (166 (Rev.WRC-23)​​)
- Created: raw/167-rev-wrc-23.md (167 (Rev.WRC-23)​​​​​​)
- Created: raw/168-rev-wrc-23.md (168 (Rev.WRC-23))
- Created: raw/169-rev-wrc-23.md (​​169 (Rev.WRC-23)​)
- Created: raw/170-rev-wrc-23.md (​170 (Rev.WRC-23)​)
- Created: raw/212-rev-wrc-23.md (​​212 (Rev.WRC-23))
- Created: raw/213-wrc-23.md (213 (WRC-23)​)
- Created: raw/217-rev-wrc-23.md (​217 (Rev.WRC-23)​)
- Created: raw/218-wrc-23.md (218 (WRC-23))
- Created: raw/219-wrc-23.md (219 (WRC-23))
- Created: raw/220-wrc-23.md (220 (WRC-23))
- Created: raw/221-rev-wrc-23.md (221 (Rev.WRC-23)​​)
- Created: raw/222-rev-wrc-23.md (​222 (Rev.WRC-23))
- Created: raw/223-rev-wrc-23.md (​223 (Rev.WRC-23))
- Created: raw/224-rev-wrc-23.md (224 (Rev.WRC-23))
- Created: raw/225-rev-wrc-23.md (225 (Rev.WRC-23))
- Created: raw/229-rev-wrc-23.md (229 (Rev.WRC-23)​)
- Created: raw/235-rev-wrc-23.md (​235 (Rev.WRC-23)​)
- Created: raw/241-rev-wrc-23.md (​241 (Rev.WRC-23))
- Created: raw/242-rev-wrc-23.md (​242 (Rev.WRC-23)​)
- Created: raw/243-rev-wrc-23.md (243 (Rev.WRC-23)​)
- Created: raw/244-rev-wrc-23.md (​​ 244 (Rev.WRC-23)​)
- Created: raw/251-rev-wrc-23.md (​​251 (Rev.WRC-23)​​)
- Created: raw/349-rev-w-rc-23.md (​349 (Rev.W​RC-23)​)
- Created: raw/354-rev-wrc-23.md (​354 (Rev.WRC-23))
- Created: raw/363-rev-wrc-23.md (363 (Rev.WRC-23))
- Created: raw/364-wrc-23.md (364 (WRC-23)​​)
- Created: raw/365-wrc-23.md (365 (WRC-23))
- Created: raw/366-wrc-23.md (366 (WRC-23)​)
- Created: raw/406-wrc-23.md (406 (WRC-23)​​​)
- Created: raw/411-wrc-23.md (411 (WRC-23))
- Created: raw/413-rev-wrc-23.md (​ 413 (Rev.WRC-23)​)
- Created: raw/424-rev-wrc-23.md (424 (Rev.WRC-23))
- Created: raw/535-rev-wrc-23.md (535 (Rev.WRC-23))
- Created: raw/552-rev-wrc-23.md (552 (Rev.WRC-23))
- Created: raw/553-rev-wrc-23.md (​​ 553 (Rev.WRC-23)​)
- Created: raw/655-rev-wrc-23.md (​​ 655 (Rev.WRC-23)​​​)
- Created: raw/664-rev-wrc-23.md (​​ 664 (Rev.WRC-23)​)
- Created: raw/673-rev-wrc-23.md (​​​ 673 (Rev.WRC-23))
- Created: raw/675-wrc-23.md (675 (WRC-23))
- Created: raw/676-wrc-23.md (676 (WRC-23))
- Created: raw/677-wrc-23.md (677 (WRC-23)​)
- Created: raw/678-wrc-23.md (678 (WRC-23)​)
- Created: raw/679-wrc-23.md (679 (WRC-23))
- Created: raw/716-rev-wrc-23.md (​​​ 716 (Rev.WRC-23)​)
- Created: raw/721-wrc-23.md (721 (WRC-23)​)
- Created: raw/722-wrc-23.md (722 (WRC-23)​)
- Created: raw/731-rev-wrc-23.md (​​ 731 (Rev.WRC-23)​)
- Created: raw/744-rev-wrc-23.md (​​ 744 (Rev.WRC-23)​)
- Created: raw/749-rev-wrc-23.md (749 (Rev.WRC-23))
- Created: raw/760-rev-wrc-23.md (760 (Rev.WRC-23)​)
- Created: raw/770-wrc-23.md (​​ 770 (WRC-23)​​)
- Created: raw/804-rev-wrc-23.md (​​ 804 (Rev.WRC-23)​)
- Created: raw/902-rev-wrc-23.md (902 (Rev.WRC-23))
- Created: raw/910-wrc-23.md (910 (WRC-23)​)
- Created: raw/how-to-use.md (How to use)
- Created: raw/user-guide.md (User guide)
- Created: raw/working-party-5d-workshop-research-views-on-imt-beyond-2020-february-2014.md (Working Party 5D Workshop - Research views on IMT beyond 2020 (February 2014))
- Created: raw/status-of-the-studies.md (Status of the studies)
- Created: raw/ceatec-japan-2015-international-workshop-on-5g-mobile-communication-systems.md (CEATEC JAPAN 2015 - International Workshop on 5G Mobile Communication Systems)
- Created: raw/res-809-wrc-15.md (Res.809 (WRC-15))
- Created: raw/res-238-wrc-15.md (Res.238 (WRC-15))
- Created: raw/terms-of-reference.md (Terms of Reference)
- Created: raw/open-source-implementation-of-recommendation-itu-r-m-2101.md (Open-source implementation of Recommendation ITU-R M.2101​)
- Created: raw/more-details-s-ee-here.md (More details, s​ee here)
- Created: raw/more-details-for-the-programme-s-ee-here.md (More details for the programme, s​ee here)
- Created: raw/here.md (here​)
- Created: raw/list-of-itu-r-recommendations-and-reports-on-imt.md (List of ITU-R Recommendations and Reports on IMT)
- Created: raw/format-of-itu-r-recommendations.md (Format of ITU-R Recommendations)
- Created: raw/mou-between-itu-association-of-radio-industries-and-business-china-communications-standards-association-telecom-6110245d.md (MoU between ITU, Association of Radio Industries and Business, China Communications Standards Association, Telecommunications Technology Association and Telecommunication Technology Committee)
- Created: raw/moc-between-the-international-civil-aviation-organization-icao-and-the-international-telecommunication-union-it-bfbcb1fd.md (MoC between the International Civil Aviation Organization (ICAO) and the International Telecommunication Union (ITU) for providing a framework for enhanced cooperation regarding the protection of the global navigation satellite system from harmful interference with a potential impact on aviation safety)
- Created: raw/template-669da85e.md (Template)
- Created: raw/categorization-of-the-w-a-rc-resolutions-in-force.md (Categorization of the W(A)RC Resolutions ​in force)
- Created: raw/categorization-of-the-w-a-rc-recommendations-in-force.md (Categorization of the W(A)RC Recommendations in force)
- Created: raw/itu-r-outputs-approved-during-the-2019-2023-study-period.md (ITU-R outputs approved during the 2019-2023 study period​​)
- Created: raw/recently-approved-itu-r-outputs-2023-2027-study-period.md (Recently approved ITU-R outputs (2023-2027 study period))
- Created: raw/guidelines-for-registration-and-access-to-virtual-sessions.md (Guidelines for registration and access to Virtual sessions​​​)
- Created: raw/176-rev-wrc-23.md (176 (Rev.WRC-23)​​​)
- Created: raw/129-wrc-23.md (129 (WRC-23))
- Created: raw/130-wrc-23.md (130 (WRC-23))
- Created: raw/726-wrc-23.md (726 (WRC-23)​)
- Created: raw/14-wrc-23.md (14 (WRC-23)​​​​)
- Created: raw/131-wrc-23.md (131 (WRC-23)​)
- Created: raw/663-rev-wrc-23.md (663 (Rev.WRC-23))
- Created: raw/775-rev-wrc-23.md (​​ 775 (Rev.WRC-23)​)
- Created: raw/249-rev-wrc-23.md (​249 (Rev.WRC-23)​)
- Created: raw/252-wrc-23.md (252 (WRC-23)​​)
- Created: raw/253-wrc-23.md (​​​​​253 (WRC-23)​)
- Created: raw/254-wrc-23.md (254 (WRC-23))
- Created: raw/680-wrc-23.md (680 (WRC-23)​)
- Created: raw/681-wrc-23.md (681 (WRC-23)​)
- Created: raw/682-wrc-23.md (682 (WRC-23)​)
- Created: raw/712-wrc-23.md (712 (WRC-23))
- Created: raw/674-wrc-23.md (674 (WRC-23)​​)
- Created: raw/26-rev-wrc-23.md (​​26 (Rev.WRC-23)​)
- Created: raw/813-wrc-23.md (813 (WRC-23)​​​)
- Created: raw/133-wrc-23.md (133 (WRC-23))
- Created: raw/255-wrc-23.md (255 (WRC-23)​)
- Created: raw/256-wrc-23.md (256 (WRC-23)​)
- Created: raw/683-wrc-23.md (683 (WRC-23)​)
- Created: raw/684-wrc-23.md (684 (WRC-23)​)
- Created: raw/685-wrc-23.md (685 (WRC-23)​)
- Created: raw/686-wrc-23.md (686 (WRC-23))
- Created: raw/814-wrc-23.md (814 (WRC-23))
- Created: raw/assignment-of-texts-to-working-party-5d.md (Assignment of texts to Working Party 5D)
- Created: raw/imt-family-history.md (​IMT Family History​​​)
- Created: raw/summaries-of-the-progress-of-the-studies-requested-in-the-itu-r-resolutions-relevant-to-study-group-5-and-of-ot-cb13cee7.md (Summaries of the progress of the studies requested in the ITU-R Resolutions relevant to Study Group 5 and of other activities in relation to the ITU-R Resolutions​​)
- Created: raw/working-party-5d-work-related-to-wrc-27-agenda-items-and-or-as-requested-by-wrc-23-and-cpm27-1.md (Working Party 5D work related to WRC-27 agenda items and/or as requested by WRC-23 and CPM27-1​)
- Created: raw/itu-r-working-party-5d-planned-meeting-schedule-for-years-2015-2020.md (ITU-R Working Party 5D Planned Meeting Schedule for Years 2015-2020)
- Created: raw/extract-from-wp-5d-liaison-statement-to-task-group-5-1-document-5-1-36-att-1.md (Extract from WP 5D Liaison Statement to Task Group 5/1 (Document 5-1/36, Att. 1))
- Created: raw/5g-india-forum.md (5G India Forum)
- Created: raw/arib-imt-2020-evaluation-group.md (ARIB IMT-2020 Evaluation Group)
- Created: raw/additional-details-associated-with-figure-1-above-including-a-table-of-the-anticipated-imt-2020-related-deliverables.md (Additional details associated with Figure 1 above including a table of the anticipated IMT-2020 related deliverables)
- Created: raw/wireless-world-research-forum.md (​​Wireless World Research Forum)
- Created: raw/here-ecc5ebc9.md (here)
- Created: raw/here-a515c7ec.md (here​)
- Created: raw/here-8dce9666.md (here​)
- Created: raw/here-673f054c.md (here)
- Created: raw/evaluation-group-registration-form.md (Evaluation Group registration form)

## [2026-06-11] crawl+ingest | ITU-R study groups batch
- Seed: `itu-r-study-groups`.
- Download manifest: `downloads/itu/20260611T120225Z/manifest.jsonl`.
- Download result: 261 files downloaded; follow-up dry-run with `--skip-known` reported all 261 files already recorded.
- Ingest result: 260 files extracted into raw wiki pages; 1 old `.xls` workbook was skipped by filter because the current extractor requires `xlrd` or conversion to `.xlsx` for legacy Excel files.
- Tooling fix: capped generated ingest slugs at 120 characters with URL-hash suffixes for long ITU document titles.
- Tooling fix: legacy `.xls` files are now reported as unsupported with a precise dependency message instead of surfacing as generic extraction errors.
- Quality checks: raw pages have no empty files, no duplicate slugs, no replacement-character mojibake, and no unsupported marker pages.

## [2026-06-11] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T134309Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T134309Z/ingest-report.jsonl
- Created raw pages: 5
- Created: raw/res-609-tor-m16.md (res-609_ToR_M16)
- Created: raw/presentation.md (presentation​)
- Created: raw/recommendation-608-rev-wrc-07.md (Recommendation 608 (Rev. WRC-07))
- Created: raw/resolution-609-rev-wrc-07.md (Resolution 609 (Rev. WRC-07))
- Created: raw/resolution-610-rev-wrc-19.md (Resolution 610 (Rev. WRC-19))

## [2026-06-11] crawl review | ITU-R publications and software entries
- Seed: `itu-r-publications`.
- Dry-run scope: entered the ITU-R publication category pages including `R-REG`, `R-ACT`, `R-RES`, `R-REC`, `R-REP`, `R-HDB`, `R-OP`, `R-QUE`, `R-SP`, `R-GEN`, `R-SOFT`, and `R-TER`.
- Dry-run result: discovered 6 currently accessible document candidates; all were already recorded in `downloads/itu/download_state.jsonl`.
- Observation: several `https://www.itu.int/rec/...` pages returned HTTP 500 from the ITU server during the check; no local tool failure was observed.
- Seed: `itu-r-software-publications`.
- Dry-run result: discovered only the already-recorded Publication Catalogue after excluding unsupported software/package formats.

## [2026-06-11] crawl+ingest | BR IFIC Space Services follow-up
- Seed: `brific-space-services`.
- Download manifest: `downloads/itu/20260611T134309Z/manifest.jsonl`.
- Download result: 5 files downloaded; 3 official ITU links returned 401/404.
- Ingest result: 5 files extracted into raw wiki pages; no unsupported files and no extraction errors.
- Follow-up dry-run: 254 known files skipped; only the same 3 official 401/404 links remained as unresolved candidates.
- Quality checks: raw pages have no empty files, no duplicate slugs, no replacement-character mojibake, and no unsupported marker pages.

## [2026-06-11] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T135900Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T135900Z/ingest-report.jsonl
- Created raw pages: 77
- Created: raw/t-reg-wtsadraft-2024-pdf-c.md (T-REG-WTSADRAFT-2024-PDF-C)
- Created: raw/t-reg-wtsadraft-2024-pdf-e.md (T-REG-WTSADRAFT-2024-PDF-E)
- Created: raw/dfs-security-audit-guidelines.md (DFS security audit guidelines)
- Created: raw/security-audit-of-various-dfs-applications.md (Security audit of various DFS applications)
- Created: raw/fstp-acc-rempart.md (FSTP-ACC-RemPart)
- Created: raw/download-report.md (Download report)
- Created: raw/itu-mainstream-accessibility-flyer.md (ITU Mainstream Accessibility - Flyer)
- Created: raw/download-report-02857501.md (Download report)
- Created: raw/download-report-76021ad0.md (Download report)
- Created: raw/english-54d79eaf.md (English)
- Created: raw/download-report-01bff1c1.md (Download report)
- Created: raw/download-report-7ce21726.md (Download report)
- Created: raw/download-report-6c913b08.md (Download report)
- Created: raw/download-report-77c192cd.md (Download report)
- Created: raw/download-report-76d54201.md (Download report)
- Created: raw/download-report-c2b9b69c.md (Download report)
- Created: raw/download-report-07936771.md (Download report)
- Created: raw/download-report-36f2a065.md (Download report)
- Created: raw/download-report-b03631e7.md (Download report)
- Created: raw/download-report-84521e63.md (Download report)
- Created: raw/download-report-ef00a1a6.md (Download report)
- Created: raw/download-report-654c8cce.md (Download report)
- Created: raw/download-report-0d415784.md (Download report)
- Created: raw/download-report-6f123c4b.md (Download report)
- Created: raw/download-report-b371f874.md (Download report)
- Created: raw/download-report-e52884fd.md (Download report)
- Created: raw/list-of-activities-on-the-implementation-of-the-itu-c-i-action-plan.md (List of activities on the implementation of the ITU C&I Action plan)
- Created: raw/programme-40de4871.md (Programme)
- Created: raw/programme-69d58770.md (Programme)
- Created: raw/network-of-women-in-itu-t-terms-of-reference-2025.md (Network-of-Women-in-ITU-T_Terms-of-Reference_2025)
- Created: raw/terms-of-reference-053315fc.md (Terms of Reference​)
- Created: raw/presentation-1.md (Presentation 1)
- Created: raw/presentation-2.md (Presentation 2)
- Created: raw/presentation-dfdb86cf.md (Presentation)
- Created: raw/myworkspace.md (MyWorkspace)
- Created: raw/voluntary-contributions.md (Voluntary contributions)
- Created: raw/final-list-of-participants.md (Final List of Participants)
- Created: raw/programme-committee.md (Programme Committee​​)
- Created: raw/rules-for-presentation-of-itu-t-iso-iec-common-texts.md (Rules for presentation of ITU-T | ISO/IEC common texts)
- Created: raw/view-emf-guide-summary-presentation.md (View EMF Guide summary presentation)
- Created: raw/info-sheet.md (Info Sheet)
- Created: raw/download-report-ef8ce4b2.md (Download report)
- Created: raw/access-to-the-brochure.md (​Access to the brochure)
- Created: raw/cyber-security-resilience-assessment-toolkit-for-dfs-critical-infrastructure.md (Cyber Security Resilience​ Assessment toolkit for DFS Critical Infrastructure)
- Created: raw/security-recommendations-for-regulators-and-dfs-providers-developed-under-figi.md (Security recommendations for regulators and DFS providers developed under FIGI)
- Created: raw/presentation-4619b49e.md (presentation​)
- Created: raw/emf-flyer.md (EMF Flyer)
- Created: raw/session-chairs.md (session chairs)
- Created: raw/users.md (users)
- Created: raw/mou-among-itu-t-ilac-and-iaf.md (MoU among ITU-T, ILAC and IAF)
- Created: raw/information-note.md (Information Note​)
- Created: raw/dfs-consumer-competency-framework.md (DFS consumer competency framework)
- Created: raw/security-testing-for-ussd-and-stk-based-dfs-applications.md (Security testing for USSD- and STK-based DFS applications​)
- Created: raw/implementation-of-secure-authentication-technologies-for-dfs.md (Implementation of secure authentication technologies for DFS)
- Created: raw/piloting-the-methodology-for-measurement-of-qos-kpis-for-digital-financial-services-in-ghana.md (Piloting the methodology for measurement of QoS KPIs for digital financial services in Ghana)
- Created: raw/methodology-for-measurement-of-quality-of-service-qos-key-performance-indicators-kpis-for-digital-financial-services.md (Methodology for measurement of quality of service (QoS) key performance indicators (KPIs) for digital financial services)
- Created: raw/methodology-for-measurement-of-qos-kpis-for-inter-operator-and-cross-border-peer-to-peer-money-transfer.md (Methodology for measurement of QoS KPIs for inter-operator and cross-border peer-to-peer money transfer)
- Created: raw/unlicensed-digital-investment-schemes.md (Unlicensed digital investment schemes)
- Created: raw/guidelines-and-template-for-question-texts.md (Guidelines and template for Question texts)
- Created: raw/c.md (C)
- Created: raw/e.md (E)
- Created: raw/c-bd0e517e.md (C)
- Created: raw/e-f7e57343.md (E)
- Created: raw/guidance-for-e-164-and-e212-applicants.md (Guidance for E.164 and E212 applicants)
- Created: raw/academia-members-benefits-at-itu-t.md (Academia members’ benefits at ITU-T)
- Created: raw/presentation-27b21d98.md (Presentation)
- Created: raw/pdf-version.md (​PDF version)
- Created: raw/jointly-administered-oid-registers.md (Jointly Administered OID Registers)
- Created: raw/sg5-meeting-highlights.md (SG5 meeting Highlights)
- Created: raw/itu-source-ad891d37.md (​)
- Created: raw/fellowship-request-form.md (fellowship request form​)
- Created: raw/introductory-presentation-on-sg5.md (Introductory presentation on SG5​​)
- Created: raw/working-methods-for-the-collaboration-between-itu-t-sg5-and-etsi-tc-ee.md (Working methods for the collaboration between ITU-T SG5 and ETSI TC EE​)
- Created: raw/itu-t-guideline.md (ITU-T Guideline)
- Created: raw/asn-1-per-encoding-instructions-2011-edition.md (ASN.1 PER Encoding Instructions (2011 Edition))
- Created: raw/brooklyn-6g-summit-excerpt-2-november-2023.md (Brooklyn 6G Summit (Excerpt), 2 November 2023)
- Created: raw/com-itu-25-may-2023.md (Com-ITU, 25 May 2023​)

## [2026-06-11] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T143049Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T143049Z/ingest-report.jsonl
- Created raw pages: 25
- Created: raw/wtsa-16-resolution-32.md (WTSA-16 Resolution 32)
- Created: raw/tsag.md (TSAG)
- Created: raw/sg2.md (SG2)
- Created: raw/sg3.md (SG3)
- Created: raw/sg5.md (SG5)
- Created: raw/sg11.md (SG11)
- Created: raw/sg12.md (SG12)
- Created: raw/sg13.md (SG13)
- Created: raw/sg15.md (SG15)
- Created: raw/sg17.md (SG17)
- Created: raw/sg20.md (SG20)
- Created: raw/sg21.md (SG21)
- Created: raw/more-info.md (more info)
- Created: raw/ensure-that-you-only-print-through-the-proton-and-neutron-print-servers.md (ensure that you only print through the proton and neutron print servers)
- Created: raw/remote-participation-overview-pdf.md (Remote-Participation-Overview.pdf)
- Created: raw/itu-t-focus-group-document-template.md (ITU-T Focus Group document template)
- Created: raw/itu-t-iso-iec-common-text-skeleton-template.md (ITU-T | ISO/IEC common text skeleton template)
- Created: raw/itu-t-recommendation-skeleton-template.md (ITU-T Recommendation skeleton template)
- Created: raw/itu-t-supplement-skeleton-template.md (ITU-T Supplement skeleton template)
- Created: raw/itu-t-implementer-s-guide-template.md (ITU-T Implementer's Guide template)
- Created: raw/itu-t-technical-paper-template.md (ITU-T Technical Paper template)
- Created: raw/itu-t-technical-report-template.md (ITU-T Technical Report template)
- Created: raw/a-1-justification-template-for-new-recommendations.md (A.1 justification template for new Recommendations)
- Created: raw/a-13-justification-template-for-new-non-normative-work-items.md (A.13 justification template for new non-normative work items)
- Created: raw/a-25-justification-template-for-incorporating-text-from-other-organizations.md (A.25 justification template for incorporating text from other organizations)

## [2026-06-11] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T150152Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T150152Z/ingest-report.jsonl
- Created raw pages: 23
- Created: raw/5g-proof-of-concept-demonstrations.md (5G Proof-of-Concept Demonstrations​)
- Created: raw/fellowship-form.md (Fellowship form​)
- Created: raw/04-2025.md (04-2025)
- Created: raw/11-2025.md (11-2025​)
- Created: raw/fellowships-form.md (Fellowships Form)
- Created: raw/fellowship-form-4e9df438.md (Fellowship form)
- Created: raw/itu-source-336eeb12.md (​)
- Created: raw/file.md (File​)
- Created: raw/use-of-the-ieee-assigned-organizationally-unique-identif-i-er-for-itu-t-with-ieee-std-802-local-and-metropolita-267e16d2.md (Use of the IEEE assigned Organizationally Unique Identif​i​er for ITU-T with IEEE Std 802 Local and Metropolitan Area Networks (2025-10-24)​)
- Created: raw/invitation-letter-request-form.md (Invitation letter request form​)
- Created: raw/montreal-information.md (Montreal information​)
- Created: raw/presentations.md (Presentations​)
- Created: raw/presentations-4c9626ec.md (Presentations​)
- Created: raw/fellowship-form-95444018.md (Fellowship form​)
- Created: raw/information-on-requirements-to-enter-into-canada.md (Information on requirements to enter into Canada)
- Created: raw/introductory-presentation-on-sg20.md (Introductory presentation on SG20​)
- Created: raw/2025-01.md (2025-01)
- Created: raw/2025-07.md (2025-07)
- Created: raw/2025-10.md (2025-10)
- Created: raw/2026-03.md (2026-03)
- Created: raw/2026-05.md (2026-05)
- Created: raw/fellowship-form-f3b1e2f1.md (Fellowship form)
- Created: raw/using-zoom-in-tsag.md (Using Zoom in TSAG)

## [2026-06-11] crawl+ingest | ITU-T publications/resources/study groups
- Seeds: `itu-t-publications`, `itu-t-resources`, and `itu-t-study-groups-2025-2028`.
- ITU-T publications manifest: `downloads/itu/20260611T135900Z/manifest.jsonl`; 77 files downloaded and 77 raw pages extracted.
- ITU-T resources manifest: `downloads/itu/20260611T143049Z/manifest.jsonl`; 25 files downloaded and 25 raw pages extracted.
- ITU-T study groups manifest: `downloads/itu/20260611T150152Z/manifest.jsonl`; 23 files downloaded and 23 raw pages extracted.
- Filtering: excluded ZIP/MDB/EXE/MSI/legacy Excel, Spanish/French patterns, ITU-D publication files, historical CTO/SCV archives, WTSA-24 tutorial slide paths, and older ITU-T study-group cycle paths where they were not part of the current tracking target.
- Follow-up check: `itu-t-publications` dry-run reported 79 candidates already recorded after the batch; one `ITU-T/ITS` page had an SSL handshake timeout during the check.
- Cleanup: removed replacement-character mojibake from two raw preview pages generated by PDF extraction.
- Quality checks: raw pages have no empty files, no duplicate slugs, no replacement-character mojibake, and no unsupported marker pages.

## [2026-06-11] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T153930Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T153930Z/ingest-report.jsonl
- Created raw pages: 25
- Created: raw/d-pref-bb-2021-01-pdf-e.md (D-PREF-BB-2021-01-PDF-E)
- Created: raw/d-pref-ef-brazil-2025-pdf-e.md (D-PREF-EF.BRAZIL-2025-PDF-E)
- Created: raw/d-pref-ef-ts-nigeria-2024-pdf-e.md (D-PREF-EF.TS_NIGERIA-2024-PDF-E)
- Created: raw/d-pref-them-35-2025-pdf-e.md (D-PREF-THEM.35-2025-PDF-E)
- Created: raw/d-pref-tracker-2026-pdf-e.md (D-PREF-TRACKER-2026-PDF-E)
- Created: raw/d-str-brazil-2025-pdf-e.md (D-STR-BRAZIL-2025-PDF-E)
- Created: raw/pd-f.md (PD​F)
- Created: raw/d-tdc-wtdc-2025-pdf-c.md (D-TDC-WTDC-2025-PDF-C)
- Created: raw/d-tdc-wtdc-2025-pdf-e.md (D-TDC-WTDC-2025-PDF-E)
- Created: raw/ebat-2502307-protection-through-online-participation-v9-no-foreword.md (eBat-2502307_Protection-Through-Online-Participation-v9-NO-FOREWORD)
- Created: raw/digital-transformation-approach.md (Digital Transformation Approach)
- Created: raw/the-national-strategy-for-connected-schools-in-brazil-case-study.md (The-national-strategy-for-connected-schools-in-brazil-case-study)
- Created: raw/g20-drr-input-paper-itu.md (G20-DRR-input-paper_ITU)
- Created: raw/national-emergency-telecommunication-plan-netp-model-framework-for-west-africa.md (National emergency telecommunication plan (NETP): Model framework for West Africa​)
- Created: raw/english-rem-2021-cis-georgia-web-final-nov-24-pages.md (English_REM_2021_CIS-GEORGIA_WEB_final_nov_24_pages)
- Created: raw/rem-latam-2022-eng-final.md (REM_LATAM_2022_ENG_Final)
- Created: raw/gdc-2025-key-highlights.md (GDC 2025 Key highlights​)
- Created: raw/greening-digital-companies-2025-monitoring-emissions-and-climate-commitments.md (Greening Digital Companies 2025: Monitoring emissions and climate commitments)
- Created: raw/downloa-d-the-report-s-key-highlights.md (Downloa​d the report's key highlights​)
- Created: raw/here-ec9f9d94.md (here​)
- Created: raw/itu-source-882b2069.md (​)
- Created: raw/do-wnload-the-full-report.md (Do​wnload the full report​)
- Created: raw/national-e-waste-management-strategy-for-botswana.md (National E-waste Management Strategy for Botswana​)
- Created: raw/d-inno-malta-2025-pdf-e.md (D-INNO-MALTA-2025-PDF-E)
- Created: raw/itu-ericsson-white-paper-bridging-the-digital-divide-cpp.md (ITU-Ericsson-White-paper-Bridging-the-digital-divide-CPP)

## [2026-06-12] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T160553Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T160553Z/ingest-report.jsonl
- Created raw pages: 3
- Created: raw/concept-note-and-agenda.md (Concept Note and Agenda)
- Created: raw/e-government-systems-for-agriculture-sector-in-albania-in-the-context-of-eu-pre-accession-requirements.md (E-Government Systems for Agriculture Sector in Albania in the Context of EU Pre-Accession Requirements)
- Created: raw/clean-closing-rural-connectivity-gap-policy-paper-june-2025.md (Clean_Closing-Rural-Connectivity-Gap-Policy-Paper-_June-2025)

## [2026-06-12] crawl+ingest | ITU-D publications and regional presence
- Seeds: `itu-d-publications` and `itu-d-regional-presence`.
- ITU-D publications manifest: `downloads/itu/20260611T153930Z/manifest.jsonl`; 25 files downloaded and 25 raw pages extracted.
- ITU-D regional presence manifest: `downloads/itu/20260611T160553Z/manifest.jsonl`; 3 files downloaded and 3 raw pages extracted.
- Filtering: excluded ZIP/MDB/EXE/MSI/legacy Excel, Spanish/French/Arabic/Russian/Portuguese patterns, old WTDC 2002/2006/2010/2014 files, WTDC17 and older conference material, TIES protected operational reports, broad spectrum/broadband legacy pages, Year in Review pages, and generic hub/news privacy material.
- Follow-up check: `itu-d-publications` dry-run reported 27 candidates already recorded after the batch; only ITU placeholder pages returned 404.
- Cleanup: removed replacement-character mojibake from two raw preview pages generated by PDF extraction.
- Quality checks: raw pages have no empty files, no duplicate slugs, no replacement-character mojibake, and no unsupported marker pages.

## [2026-06-12] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T164031Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T164031Z/ingest-report.jsonl
- Created raw pages: 17
- Created: raw/d-gen-global-rep-2026-pdf-e.md (D-GEN-GLOBAL_REP-2026-PDF-E)
- Created: raw/d-gen-indonesia-2026-pdf-e.md (D-GEN-INDONESIA-2026-PDF-E)
- Created: raw/d-gen-netp-2026-pdf-e.md (D-GEN-NETP-2026-PDF-E)
- Created: raw/d-ind-ict-mdd-2022-pdf-e.md (D-IND-ICT_MDD-2022-PDF-E)
- Created: raw/d-ind-ict-mdd-2023-1-pdf-e.md (D-IND-ICT_MDD-2023-1-PDF-E)
- Created: raw/d-ind-ict-mdd-2023-2-r1-pdf-e.md (D-IND-ICT_MDD-2023-2-R1-PDF-E)
- Created: raw/d-ind-ict-mdd-2024-3-pdf-e.md (D-IND-ICT_MDD-2024-3-PDF-E)
- Created: raw/d-pref-brazil-2026-pdf-e.md (D-PREF-BRAZIL-2026-PDF-E)
- Created: raw/d-pref-gems-2026-pdf-e.md (D-PREF-GEMS-2026-PDF-E)
- Created: raw/d-str-cyb-pop-2026-pdf-c.md (D-STR-CYB_POP-2026-PDF-C)
- Created: raw/d-str-cyb-pop-2026-pdf-e.md (D-STR-CYB_POP-2026-PDF-E)
- Created: raw/official-announcement.md (Official Announcement)
- Created: raw/s-conf-cl-2024-pdf-c.md (S-CONF-CL-2024-PDF-C)
- Created: raw/s-conf-cl-2024-pdf-e.md (S-CONF-CL-2024-PDF-E)
- Created: raw/s-conf-plen-2022-pdf-c.md (S-CONF-PLEN-2022-PDF-C)
- Created: raw/s-conf-plen-2022-pdf-e.md (S-CONF-PLEN-2022-PDF-E)
- Created: raw/t-tut-smartcity-2019-2-pdf-e.md (T-TUT-SMARTCITY-2019-2-PDF-E)

## [2026-06-12] crawl+ingest | ITU Publications Hub
- Seed: `itu-publications-hub`.
- Downloader improvement: hub publication detail pages such as `/hub/publication/d-pref-gems-2026/` now synthesize the matching `/pub/D-PREF-GEMS-2026` page so the crawler can discover public `dms_pub` files without touching form or CAPTCHA downloads.
- Scope control: excluded hub news, membership, events, tags, categories, shopping cart pages, `post_type=post`, `/rec/`, and `/pub/R-REC` recommendation indexes for this hub pass.
- Manifest: `downloads/itu/20260611T164031Z/manifest.jsonl`; 17 files downloaded and 1 known file skipped.
- Ingest: `downloads/itu/20260611T164031Z/ingest-report.jsonl`; 17 PDF files extracted with bundled Python `pypdf`, 17 raw pages created.
- Tooling: `tools/hermes_itu_process_manifest.sh` now supports `PYTHON_BIN=...` so a Python with PDF dependencies can be selected explicitly.
- Cleanup: PDF extracted text now removes U+FFFD replacement-character noise before writing extracted, parsed, and raw pages.
- Quality checks: raw pages have no empty files, no duplicate slugs, no replacement-character mojibake, and no unsupported marker pages.

## [2026-06-12] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260611T170052Z/manifest.jsonl
- Ingest report: downloads/itu/20260611T170052Z/ingest-report.jsonl
- Created raw pages: 1
- Created: raw/433330e.md (433330E)

## [2026-06-12] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260612T010852Z/manifest.jsonl
- Ingest report: downloads/itu/20260612T010852Z/ingest-report.jsonl
- Created raw pages: 3
- Created: raw/itu-constitution-relevant-provisions-pdf.md (ITU Constitution Relevant Provisions .pdf)
- Created: raw/itu-radio-regulations-relevant-provisions-pdf.md (ITU Radio Regulations Relevant Provisions .pdf)
- Created: raw/itu-icao-imo-joint-statement-on-protecting-rnss-pdf.md (ITU-ICAO-IMO Joint Statement on Protecting RNSS .pdf)

## [2026-06-12] crawl+ingest | ITU News, Events, and RNSS follow-up
- `itu-news-hub` dry-run visited current news pages and found no downloadable public files; seed exclusions were tightened to avoid publications, events, membership, tags, categories, and shopping-cart branches.
- `itu-events` dry-run found one public PDF from the events landing page; manifest `downloads/itu/20260611T170052Z/manifest.jsonl` downloaded 1 file and created `raw/433330e.md`.
- `harmful-interference-rnss` dry-run found 3 public RNSS PDFs; manifest `downloads/itu/20260612T010852Z/manifest.jsonl` downloaded 3 files and created 3 raw pages.
- Tooling fix: generic link text such as `more...` and `learn more` is no longer used as the document title; the ingest overwrite path now preserves existing slugs from the current report only and avoids overwriting unrelated raw pages.
- Recovery: restored the earlier `raw/more.md` small-satellite handbook page after the events pass exposed the generic-link slug collision.
- Quality checks: code and JSON validation pass; raw pages have no empty files, no duplicate slugs, no replacement-character mojibake, and no unsupported marker pages.

## [2026-06-12] crawl+ingest | ITU-R home safety sweep
- Seed: `itu-r-home`.
- Dry-run result: the ITU-R home page mostly led to already-covered ITU-R software, space, terrestrial, study-group, WRC/RA/RRB, and seminar pages; it also exposed a large historical Director speeches branch.
- Scope decision: speeches were not bulk-downloaded from the home sweep because they are numerous historical remarks and should be treated as a separate optional collection target if needed.
- Targeted download: limited formal download to `/dms_pub/itu-r/opb/(hdb|reg)/` publication files discovered from `/pub/` pages.
- Manifest: `downloads/itu/20260612T011718Z/manifest.jsonl`; 7 files downloaded and 11 known files skipped.
- Ingest: `downloads/itu/20260612T011718Z/ingest-report.jsonl`; 7 files extracted, 7 raw pages created, no unsupported files.

## [2026-06-12] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260612T011718Z/manifest.jsonl
- Ingest report: downloads/itu/20260612T011718Z/ingest-report.jsonl
- Created raw pages: 7
- Created: raw/r-hdb-52-2026-msw-e.md (R-HDB-52-2026-MSW-E)
- Created: raw/r-reg-rop-2025-pdf-c.md (R-REG-ROP-2025-PDF-C)
- Created: raw/r-reg-rop-2025-pdf-e.md (R-REG-ROP-2025-PDF-E)
- Created: raw/r-reg-rop-2025-r1-pdf-c.md (R-REG-ROP-2025-R1-PDF-C)
- Created: raw/r-reg-rop-2025-r1-pdf-e.md (R-REG-ROP-2025-R1-PDF-E)
- Created: raw/r-reg-rop-2025-u1-pdf-c.md (R-REG-ROP-2025-U1-PDF-C)
- Created: raw/r-reg-rop-2025-u1-pdf-e.md (R-REG-ROP-2025-U1-PDF-E)

## [2026-06-12] crawl+ingest | ITU-T and ITU-D home safety sweep
- `itu-t-home` dry-run mostly led to already-covered ITU-T publications, resources, study groups, workshops, and thematic pages; it also exposed broad CTO/SCV historical meeting material.
- `itu-t-home` targeted download was limited to `/dms_pub/itu-t/opb/res/`; manifest `downloads/itu/20260612T012901Z/manifest.jsonl` downloaded 1 formal resolution and skipped 55 known files.
- `itu-d-home` dry-run visited ITU-D publications, projects, TDAG, WTDC, regional pages, hub news/membership, Year in Review, TIES protected reports, broadband, and spectrum pages.
- `itu-d-home` did not download files in this pass because the newly exposed candidates were old WTDC reports, Year in Review pages, TIES protected operational reports, older broadband/spectrum topical material, or hub privacy/news material.
- Scope control: `itu-d-home` exclusions now block observed noise paths such as `Pages/TBC`, hub news/membership/publication/category/tag branches, `YearInReview`, `TIES_Protected`, old WTDC reports, and privacy notice files.
- Quality checks: code and JSON validation pass; raw pages have no empty files, no duplicate slugs, no replacement-character mojibake, and no unsupported marker pages.

## [2026-06-12] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260612T012901Z/manifest.jsonl
- Ingest report: downloads/itu/20260612T012901Z/ingest-report.jsonl
- Created raw pages: 1
- Created: raw/resolution-68-rev-new-delhi-2024.md (Resolution 68 (Rev. New Delhi 2024)​)

## [2026-06-12] organize+automation | 二级索引和日更入口
- Added `tools/itu_build_indexes.py` to generate `indexes/` from raw page metadata without modifying raw pages.
- Generated `indexes/index.md`, `indexes/by-sector.md`, `indexes/by-file-type.md`, `indexes/by-year.md`, `indexes/by-tag.md`, and `indexes/recent.md`.
- Added `tools/itu_daily_update.sh` to run incremental download seed-by-seed with `--skip-known`; it can optionally process new manifests and refresh indexes.
- Updated future ingest tagging so new ITU-T, ITU-D, ITU-R, and RNSS raw pages receive the correct sector tag based on official source URLs.
- Updated `index.md`, `tools/README.md`, and `PROJECT_STATUS.md` with the new workflow.
- Validation: Python compile checks pass, shell syntax checks pass, JSON validation passes, raw/indexes have no empty files, duplicate slugs, unsupported markers, or replacement-character mojibake.

## [2026-06-12] organize | RNSS 归入 ITU-R
- Updated generated sector classification so RNSS is treated as an ITU-R topic instead of a peer sector.
- Regenerated `indexes/`; `indexes/by-sector.md` now has ITU-D, ITU-R, and ITU-T groups, with RNSS pages under ITU-R.
- Kept `rnss` as a topic tag in `indexes/by-tag.md` so RNSS documents remain easy to find.

## [2026-06-16] automation | macOS launchd 定时任务模板
- Added `tools/launchd/com.itu-llm-wiki.daily-update.plist` for a daily 09:30 local update job.
- Added `tools/install_daily_update_launchd.sh` to install, uninstall, inspect, and manually trigger the launchd job.
- The scheduled job runs `tools/itu_daily_update.sh --process`, which performs seed-by-seed incremental download, processes new manifests, and refreshes indexes.
- launchd stdout/stderr goes to `logs/launchd/`; per-seed run logs remain under `downloads/itu/daily-runs/<timestamp>/`.
- Validation: shell syntax checks pass and the launchd plist passes `plutil -lint`.

## [2026-06-16] ingest | ITU manifest raw-source ingest
- Source manifest: /Users/fish/itu-llm-wiki/downloads/itu/20260616T031445Z/manifest.jsonl
- Ingest report: downloads/itu/20260616T031445Z/ingest-report.jsonl
- Created raw pages: 9
- Created: raw/new-dawn-27-1.md (NEW DAWN 27-1)
- Created: raw/odyssey-150w.md (ODYSSEY-150W)
- Created: raw/uknetsat-124-9w.md (UKNETSAT-124.9W)
- Created: raw/uknetsat-143w.md (UKNETSAT-143W)
- Created: raw/usasat-55e-2.md (USASAT-55E-2)
- Created: raw/usasat-61b.md (USASAT-61B)
- Created: raw/usasat-61c.md (USASAT-61C)
- Created: raw/usasat-80a.md (USASAT-80A)
- Created: raw/usasat-85a.md (USASAT-85A)

## [2026-06-16] automation | daily-light 定时巡检
- Replaced the launchd command with `tools/itu_daily_update.sh --profile daily-light --trace-pages --process`.
- `daily-light` tracks only `itu-r-publications`, `itu-t-publications`, `itu-d-publications`, and `itu-publications-hub`.
- `harmful-interference-rnss` remains available as an on-demand topic seed instead of a daily scheduled source.
- `daily-light` limits each seed to `--max-pages 35 --max-files 80` and excludes `.zip`/`.mdb` data packages by default.
- Fixed URL normalization in `tools/itu_download_agent.py` so ITU links with leading/trailing whitespace do not crash discovery.
- Removed 9 unsupported ZIP raw pages created by the earlier broad `core` launchd test and regenerated `indexes/`.
- Validation: Python compile checks pass, shell syntax checks pass, launchd plist lint passes, raw/indexes have no unsupported markers, replacement-character mojibake, empty files, or duplicate slugs.
