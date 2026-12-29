---
id: CAP-008
title: "模型能力前置反推拆镜数：Phase 1 按单镜时长与槽位上限浓缩核心名场面"
severity: high
status: verified
trigger_phases: [1, 2, 4]
trigger_models: [all]
trigger_scenes: [studio-ad, product-demo, sci-fi, logo-animation, custom]
tags:
  - 拆镜预算
  - 制片前置
  - 拉片转译
  - 成本控制
  - 漂移控制
evidence_project: peach-oolong-wonderland
date: "2026-12-09"
---

# CAP-008 — 下游模型能力反推前期拆镜数

## 典型症状（Symptom）
- 拉片参考了一条 45 秒含 25–30 个 1–2 秒快切镜头的实拍广告后，如果机械 1:1 拆出 27 个 AI 分镜，不仅生图和视频生成费用暴涨 3 倍，而且每个镜头都需要重新锁人物/场景，导致跨镜漂移风险和人工返工量指数级失控。

## 深层根因（Root Cause）
- 实拍商业片靠多机位一次拍完再剪碎；而 AI 视频模型单次生成最小颗粒度通常是 **4s / 5s / 6s / 8s**（且有 2–5 张参考图槽位上限）。把 1.5 秒碎镜强行硬拍成 27 支 4 秒视频，会造成大量废片与一致性崩塌。

## 可执行硬规则（Fix Rule）
1. **Phase 1 制片约束前置**：在 Phase 1 确认目标执行档位（如 Google Flow 4/6/8s + 3-Ingredient 上限，或 Seedance 2.0 5 槽位），先定**目标总镜数预算**。
2. **「碎镜浓缩为高密度名场面」公式**：将 45–60 秒参考片的 20–30 个碎镜，提炼合并为 **8–12 个高信息密度核心镜头（4–6s/镜）**——保留全部情绪爆点与标志转场，后期剪辑期再从 4–6 秒高质量素材中精选最稳的 2–4 秒卡点剪接。
3. **资产数严控**：核心 canonical 资产（人物 + 主产品 + 世界观锚点）在 Phase 3.5 控制在目标模型槽位上限内（如 Flow 严控 3 张核心 Ingredients）。

## 实证来源（Evidence）
- 项目《一口坠入桃韵奇境》Phase 1 决策：将 46s 参考片的 ~27 个碎镜浓缩为 9 镜（3×3）× 3 核心 Ingredients，1 人极低成本跑通全片 1080p 零漂移成片。
