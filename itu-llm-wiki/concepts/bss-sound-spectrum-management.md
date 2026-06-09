---
title: BSS Sound Spectrum Management
created: 2026-06-09
updated: 2026-06-09
type: concept
tags: [itu-r, space-service, frequency-band, interference, radio-regulations, plan]
sources: [raw/r-rec-bo-1504-1-202603-i-msw-e.md, raw/r-rec-bo-789-3-202603-i-msw-e.md]
confidence: medium
---

# BSS Sound Spectrum Management

## 定义

这里的 BSS (sound) spectrum management 指 ITU-R 关于 broadcasting-satellite service (sound) 的指导材料，特别是 1 400-2 700 MHz 范围内数字声音广播系统，以及相关 spectrum/orbit 资源的高效利用问题。当前 wiki 证据来自两份 ITU-R BO Series Recommendations：BO.1504-1 和 BO.789-3。^[raw/r-rec-bo-1504-1-202603-i-msw-e.md] ^[raw/r-rec-bo-789-3-202603-i-msw-e.md]

## 为什么重要

该主题与 satellite delivery 和空间无线电通信业务有关，但比当前 wiki 的核心主题更专门化。当前核心主题包括卫星网络申报、[[brific-space-services]]、GSO/NGSO 网络监管和 [[space-networks-regulatory-hub]]。除非后续来源能证明 BSS (sound) 与 filing、coordination、notification 或 BR publication workflow 有更直接关系，否则该页应作为中等优先级的外围概念维护。^[raw/r-rec-bo-1504-1-202603-i-msw-e.md]

## 来源地图

| 来源 | 在本概念中的作用 | 状态 |
|------|------------------|------|
| [[raw/r-rec-bo-1504-1-202603-i-msw-e]] | 1 400-2 700 MHz BSS (sound) 频段的 spectrum/orbit efficiency 指南 | 主要来源 |
| [[raw/r-rec-bo-789-3-202603-i-msw-e]] | 数字声音广播 BSS/BS (sound) 系统的技术和操作特性 | 技术背景来源 |

## 当前认识

Recommendation ITU-R BO.1504-1 描述了在 1 400-2 700 MHz 频率范围内高效使用 BSS (sound) spectrum/orbit resources 的指导原则。raw 来源显示，该文件涉及 Resolution 528 (Rev.WRC-19)、BSS (sound) planning、外部干扰、RR Appendix 3 中 space stations 的 spurious-domain emission limits，以及卫星和 complementary terrestrial sound broadcasting services 共存带来的管理复杂性。^[raw/r-rec-bo-1504-1-202603-i-msw-e.md]

Recommendation ITU-R BO.789-3 描述了面向车载、便携和固定接收机的数字声音广播 BSS/BS (sound) 发射/接收组件的技术和操作特性。它还引用 Recommendation ITU-R BO.1130 作为系统示例来源，并提到 Recommendation ITU-R BS.774 与 terrestrial digital sound broadcasting 有关。^[raw/r-rec-bo-789-3-202603-i-msw-e.md]

两份来源合起来说明，BSS (sound) 同时涉及监管层面的频谱管理问题和技术系统特性。对本 wiki 来说，BO.1504-1 更相关，因为它讨论 spectrum/orbit resources 的高效使用和规划指南；BO.789-3 更适合作为 BSS/BS (sound) 系统实现的技术背景。^[raw/r-rec-bo-1504-1-202603-i-msw-e.md] ^[raw/r-rec-bo-789-3-202603-i-msw-e.md]

## 与核心范围的关系

BSS (sound) 属于 ITU-R satellite delivery 材料，因此并未超出本 wiki 领域。但当前已入库的 BO 来源并未直接说明 satellite network filing、BR IFIC publication procedures、MIFR recording、Article 9 coordination、Article 11 notification 或 GSO/NGSO regulatory processing。因此，本页应作为连接 [[space-networks-regulatory-hub]] 和 [[brific-space-services]] 的外围概念，而不是核心组织页面。

## 当前不纳入本概念的来源

同一批下载中的以下 M Series raw 页面暂不作为本概念来源：

- [[raw/r-rec-m-2174-0-202604-i-msw-e]] - IMT-2020 base-station unwanted emissions；当前保持 raw only。
- [[raw/r-rec-m-2175-0-202604-i-msw-e]] - IMT-2020 mobile-station unwanted emissions；当前保持 raw only。
- [[raw/r-rec-m-585-10-202604-i-msw-e]] - maritime mobile service identities；当前保持 raw only。

这些文档未来可用于 query 或 comparison 页面，但当前证据不足以将其纳入核心卫星网络监管概念体系。

## 待核查问题

- Resolution 528 下的 BSS (sound) planning 是否连接到某个具体的 filing、coordination、notification 或 plan procedure？
- BSS (sound) 应归入未来更宽泛的 broadcasting-satellite service 概念，还是保留为声音广播子主题？
- 是否存在 ITU-R 或 Radio Regulations 官方来源，说明 BSS (sound) 系统如何进入 BR publication 或相关数据库？
- BO.1504-1、BO.789-3、Recommendation ITU-R BO.1130 与 WRC planning outputs 之间的准确关系是什么？
