---
title: "Example"
created: 2026-06-11
updated: 2026-06-11
type: raw_source
tags: [itu-r, notification]
sources: []
confidence: medium
---

# Example

## 文档元数据
- 文档标题: Example
- 来源机构: ITU-R
- 发布日期: not identified
- 文件类型: PDF
- Source URL: https://www.itu.int/en/ITU-R/terrestrial/mars/Documents/Example_SAR%20aircraft.pdf
- Source page: https://www.itu.int/en/ITU-R/terrestrial/mars/Pages/SARaircraft_submissionofdata.aspx
- 下载文件: downloads/itu/20260611T112611Z/Example_SAR-aircraft.pdf
- 抽取文本: downloads/itu/20260611T112611Z/extracted/example-c564d4e5.txt
- 解析文本页面: downloads/itu/20260611T112611Z/parsed/example-c564d4e5.md
- Content type: application/pdf
- Size: 98091 bytes
- SHA256: 3292a0b5c7b61825225a7d8bb5df3f32278de7c553aa704c563ea7f0e0f4329a
- Collection timestamp: 20260611T112611Z
- Ingest page slug: raw/example-c564d4e5

## 一句话导读
Example 是已下载的 ITU-R 来源文件，记录用于后续 ITU 卫星监管分析；实质性结论仍需对照抽取文本进一步核查。

## 原始记录说明
- 本页记录本地 ITU collection workflow 下载的官方 ITU 来源文件。
- 文本抽取状态: extracted via pypdf.
- 相关 wiki 链接: [[index]], [[log]]

## 核心内容
以下内容来自抽取文本预览，不是完整分析摘要。

Batch file: the action code (AC) may be A (addition), M (modification) or S (suppression), depending on
what action is requested for the notification line concerned.
A;111219100;DNK;OY-MST;XX;Tue Friis-Hansen, , - DK,;AIS
M;111219502;DNK;M502;HC;Forsvarets Materieltjeneste, Duty Ops. ESK722, Herningvej 30 - DK - 7470 Karup J, +4597101550;AIS
A;111219504;DNK;M504;HC;Forsvarets Materieltjeneste, Duty Ops. ESK722, Herningvej 30 - DK - 7470 Karup J, +4597101550;AIS
S;111219507;DNK;M507;HC;Forsvarets Materieltjeneste, Duty Ops. ESK722, Herningvej 30 - DK - 7470 Karup J, +4597101550;AIS
Reload file: the action code (AC) is always A (addition), and the complete list of SAR aircraft is notified as a
replacement of the existing list for the Administration concerned.

## 候选条款或技术点
- what action is requested for the notification line concerned.

## 涉及概念
- 通知程序

## 涉及机构或实体
- ITU-R
- ITU

## 可能影响
- 在得出监管结论前，需要后续分析 pass。
- 候选影响应对照完整抽取文本和相关 ITU 来源文件核查。

## Provenance Observations
- 文件发现自官方 ITU 页面: https://www.itu.int/en/ITU-R/terrestrial/mars/Pages/SARaircraft_submissionofdata.aspx.
- 下载文件 URL: https://www.itu.int/en/ITU-R/terrestrial/mars/Documents/Example_SAR%20aircraft.pdf.
- 本地 manifest 记录 SHA256 `3292a0b5c7b61825225a7d8bb5df3f32278de7c553aa704c563ea7f0e0f4329a`。

## 待核查问题
- 在后续分析 pass 中识别该文件在 ITU-R 监管程序中的准确作用。
- 判断该来源应更新现有 concept 页面，还是创建新的 concept/entity 页面。
- 对照官方 ITU 来源核查发布日期、文档版本和是否被后续文件替代。
