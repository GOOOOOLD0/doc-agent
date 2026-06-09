# Wiki Schema

## 领域范围

本 wiki 记录 ITU（International Telecommunication Union）卫星网络和无线电通信监管相关知识，重点关注 ITU-R（Radiocommunication Sector）下的国际监管框架，包括频率协调、通知程序、卫星网络申报、BR IFIC、GSO/NGSO、空间业务工具和相关技术/程序问题。

## 写作约定

- 文件名使用小写字母和连字符，不使用空格，例如 `itu-r-structure.md`。
- 每个 wiki 页面都以 YAML frontmatter 开头。
- 正文默认使用简体中文；ITU 文件标题、Recommendation 编号、机构名、法规名和关键术语可以保留英文原文。
- 页面之间使用 `[[wikilinks]]` 互相链接；每页至少保留 2 个出站链接。
- 更新页面时必须更新 `updated` 日期。
- 新增页面必须加入 `index.md` 的对应章节。
- 重要操作必须追加到 `log.md`。
- **来源标记：** 综合 3 个以上来源的页面，应在具体段落末尾添加 `^[raw/source-file.md]`，标明该段依据的来源。

## Frontmatter

```yaml
---
title: Page Title
created: YYYY-MM-DD
updated: YYYY-MM-DD
type: raw_source | entity | concept | comparison | query | summary
tags: [from taxonomy below]
sources: [raw/source-name.md]
# Optional quality signals:
confidence: high | medium | low
contested: true
contradictions: [other-page-slug]
---
```

## 标签分类

### 监管机构
- itu-r - ITU Radiocommunication Sector
- br - Radiocommunication Bureau
- wrc - World Radiocommunication Conference
- rsgb - Radiocommunication Study Groups

### 法律和规则文件
- radio-regulations - ITU Radio Regulations
- cs - Constitution and Convention
- cv - Constitution
- cs-cv - CS/CV combined references

### 空间业务和轨道
- space-service - 通用空间无线电通信业务
- gso - Geostationary Satellite Orbit
- ngso - Non-Geostationary Satellite Orbit
- leo - Low Earth Orbit
- meo - Medium Earth Orbit
- geo - Geostationary Orbit

### 申报、协调和通知
- satellite-filing - 卫星网络申报
- coordination - 协调程序
- notification - 通知程序
- mifr - Master International Frequency Register
- assignment - 频率指配

### 地球站和地面业务
- earth-station - 地球站相关
- terrestrial - 地面业务
- coordination-area - 协调区
- epfd - Equivalent Power Flux Density

### 工具和系统
- spaceexplorer - SpaceExplorer 工具
- sns - Space Network Systems (SNS)
- br-ific - BR IFIC publications
- sam - Space Application Module
- gfs - Graphical Frequency Simulator

### 技术主题
- frequency-band - 频段和分配
- interference - 干扰管理
- compatibility - 兼容性分析
- allotment - allotment plans
- plan - planned vs non-planned services

### 程序主题
- procedure - 程序性事项
- appendix-30 - Appendix 30/30A/30B 程序
- article-9 - Article 9 程序
- article-11 - Article 11 程序
- deadline - 监管期限
- cost-recovery - 成本回收

## 页面创建标准

- **创建页面：** 某个实体或概念出现在 2 个以上来源中，或是单个来源的核心主题。
- **更新现有页面：** 新来源提到的内容已被现有页面覆盖时，优先更新现有页面。
- **不创建页面：** 仅为顺带提及、细枝末节或领域外主题，不创建独立页面。
- **拆分页面：** 页面超过约 200 行或主题混杂时拆分。
- **归档页面：** 内容被新页面完全替代时归档，并从 `index.md` 中移除。

## 实体页面

实体页面用于记录组织、监管机构、卫星运营商、频段、标准文件等。应包含：

- 概览/定义
- 关键事实和日期
- 与其他实体或概念的关系
- 来源引用

## 概念页面

概念页面用于解释长期概念或专题。应包含：

- 定义
- 当前认识
- 相关规则或来源
- 开放问题或争议
- 相关概念链接

## 原始来源页面

Raw source 页面记录一个官方来源，例如 ITU 网页、PDF、DOCX、数据库说明或出版时间表。Raw source 页面不得做无来源综合；解释性内容应进入 concept、entity、comparison 或 query 页面。

对于下载文件，raw source 页面应包含：

- 文档元数据：标题、来源机构、发布日期（如已知）、文件类型、source URL、source page、本地文件路径、extracted/parsed 文本路径、content type、size、SHA256、collection timestamp
- 一句话导读：只说明文档身份和用途，不做未经核查的结论
- 核心内容摘录或中文导读，并明确它不是全文翻译
- 候选关键条款或技术点
- 涉及概念、机构和实体
- 可能影响和待核查问题

## 比较页面

比较页面用于并列分析。应包含：

- 比较对象和比较目的
- 比较维度，优先使用表格
- 初步结论或综合判断
- 来源引用

## 更新策略

当新信息与已有内容冲突时：

1. 先检查日期；通常较新的来源优先于较旧来源。
2. 如果确实矛盾，同时记录双方说法，并标明日期和来源。
3. 在 frontmatter 中标记：`contradictions: [page-name]`。
4. 在 lint 或人工复核阶段提示用户检查。

## 基本原则

- 不编造原文没有的信息。
- 重要结论必须能追溯到 raw source。
- 不确定内容标注“待核查”。
- 区分“文档事实”和“模型/人工推断”。
- parsed/extracted 原文可以保留英文；wiki 导读和分析页面优先使用中文。
