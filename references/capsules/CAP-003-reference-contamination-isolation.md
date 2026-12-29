---
id: CAP-003
title: "参考图污染隔离：单轨/局部连续镜头严禁混入含冲突元素的全局概览图"
severity: critical
status: verified
trigger_phases: [3.5, 6, 7.5]
trigger_models: [all]
trigger_scenes: [studio-ad, product-demo, sci-fi, custom]
tags:
  - 参考图污染
  - 跨镜连续性
  - 资产隔离
  - 多图注入
  - 世界观一致性
evidence_project: peach-oolong-wonderland
date: "2026-12-09"
---

# CAP-003 — 参考图污染隔离原则

## 典型症状（Symptom）
- 明明在 Prompt 里强调“只有一条单轨 / 全是纯白桃缆车 / 不要玻璃吊舱”，生图模型每次仍反复生成多条交叉轨道或多余的异形道具，导致连续镜头之间世界观互相打架。

## 深层根因（Root Cause）
- 多参考图生图（Seedream 5.5 / Nano Banana 等）对图像像素先验的服从度远高于文字负向约束。当把**包含多条交叉轨道、玻璃吊舱或杂乱元素的全局概览图（Moodboard Overview）**继续塞进局部连续镜头的 `--input` 参考列表时，参考图本身成了污染源。

## 可执行硬规则（Fix Rule）
1. **源头洁净**：Phase 3.5 的全局 Moodboard 必须先排查冲突元素（多余道具/异形结构），不达标宁可淘汰重做。
2. **相邻已定稿首帧替代全局图**：拍摄连续空间段落（如 S05→S06→S07）时，从参考列表**移除高噪全局概览图**，改用**相邻已定稿的干净分镜首帧（如 `storyboard_p6.png`）**作为空间连续性锚点，可一次性锁定 180° 轴线、地标方位与载具造型。
3. **最小必要参考集**：每镜只传入该镜真正需要的参考图（角色锚 + 关键产品 + 1 张干净空间锚），不机械全量塞满槽位。

## 实证来源（Evidence）
- 项目《一口坠入桃韵奇境》S04/S05/S07 实测：移除 `mood_wonderland_overview.png` 改以 `storyboard_p6.png` 作为连续性参考后，多轨交叉与玻璃吊舱污染立刻清零，180° 轴线与车型 100% 统一。
