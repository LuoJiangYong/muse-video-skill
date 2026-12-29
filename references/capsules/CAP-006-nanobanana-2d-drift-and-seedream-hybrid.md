---
id: CAP-006
title: "写实生图防 2D 漂移纪律 × Nano Banana 锚定 + Seedream 5.5 无水印混编"
severity: high
status: verified
trigger_phases: [3.5, 6]
trigger_models: [all]
trigger_scenes: [studio-ad, product-demo, sci-fi, custom]
tags:
  - Nano Banana
  - Seedream 5.5
  - 防2D漂移
  - 中文包装
  - 去水印
  - 多图混编
evidence_project: peach-oolong-wonderland
date: "2026-12-09"
---

# CAP-006 — 商业写实项目生图混编与防风格漂移纪律

## 典型症状（Symptom）
1. 写实商业片在 Phase 3.5 出世界观 Moodboard 时，提示词里顺手写了 `concept art` / `Miyazaki` / `anime-inspired`，结果出了带勾线的 2D 手绘插画，一旦混入下游视频 Ingredients 会导致成片在实拍与二次元间疯狂闪烁。
2. 用 Seedream 5.5 批量出图时，默认右下角带浅灰「AI生成」水印，且直接用 `@路径` 在 Windows 报 `invalid port`。

## 深层根因（Root Cause）
- 多模态生图模型对 `concept art`、`illustration`、`Ghibli/Miyazaki` 等艺术史标签权重极高，会压倒 `photorealistic`；而不同生图模型各有长短板（Nano Banana 强在商业人像三视图与无水印精准中文贴标，Seedream 5.5 强在 2.5K 批量并发与复杂物理流体 VFX）。

## 可执行硬规则（Fix Rule）
1. **写实项目词汇红线**：实拍电影感/商业广告项目，提示词**严禁出现 `concept art / Miyazaki / Ghibli / anime / illustration`**，改用实拍物理词（`ARRI Alexa 35`, `photorealistic VFX`, `physical refraction`, `real studio photography`）。
2. **黄金混编分工**：
   - Phase 3.5 锚点资产（角色三视图、含中文文案的产品标准瓶）→ 优先 **Nano Banana**；
   - Phase 6 批量 16:9（`2560x1440`）首帧连出 → 切 **Seedream 5.5** 多参考注入，加 **`--watermark=false`** 彻底关闭服务端水印；
   - Windows 下 `arkcli` 必须用 `--input "ref:file://D:/正斜杠路径"`，且每镜独立目录保存后立即改名防 `ark-gen.png` 覆盖。
3. **配额备援**：内置生图通道遇 429 冷却时，立即无缝切换 Seedream 5.5 或官方 API 备援，不卡死管线。

## 实证来源（Evidence）
- 项目《一口坠入桃韵奇境》Phase 3.5 质检拦截（`mood_wonderland_v1_anime_rejected.jpg`）与 Phase 6 批量 9 镜零水印/零乱码实测。
