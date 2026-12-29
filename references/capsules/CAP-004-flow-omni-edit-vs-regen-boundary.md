---
id: CAP-004
title: "Google Flow (Omni 1.2 Flash) 光流锁死定律：编辑 vs 重生成 vs 裁切决策"
severity: high
status: verified
trigger_phases: [7.5]
trigger_models: [google-flow-veo]
trigger_scenes: [studio-ad, product-demo, sci-fi, custom]
tags:
  - Google Flow
  - Omni 1.2 Flash
  - 原视频编辑
  - 光流锁死
  - 局部修复
  - 省点数
evidence_project: peach-oolong-wonderland
date: "2026-12-09"
---

# CAP-004 — Omni 1.2 Flash 视频编辑能力边界与修复决策

## 典型症状（Symptom）
- 对已出片视频使用 Flow 底部 `描述如何编辑此视频...` 进行多轮迭代时，有些瑕疵（瓶盖颜色、水印、补扶手）一次修好，但想扭转镜头飞行轨迹或凭空插入复杂手部动作时屡屡失败白烧点数。

## 深层根因（Root Cause）
- **光流轨迹锁死定律**：Omni 1.2 Flash 的原视频编辑会强继承原视频的整体摄像机运动与主体光流骨架。它极其擅长像素/外观级局部编辑，但不会推翻既定空间轨迹。

## 可执行硬规则（Fix Rule）
按瑕疵类型严格三选一，拒绝盲目返工：
1. **走原视频编辑（极简指令 + `Keep everything else the same.`）**：局部物体移除（去瓶盖/去水印）、补充静态附属道具（加金色扶手）、激活静止人物微表情/微动作、局部换色。
2. **必须回退重生成（必要时先修首帧）**：镜头飞行路径跑偏、运动方向反向、主体拓扑分裂、或缺失复杂双手交互起手势。
3. **零成本剪辑裁切（最省钱）**：前 80% 画面极佳、仅开头或末尾 ~1 秒穿帮的快切镜头（如 S06 仅尾段 4.7–5.9s 脱轨）→ **直接 1080p 下载，后期剪辑裁掉穿帮端（0 额外 Credits）**。

## 实证来源（Evidence）
- 项目《一口坠入桃韵奇境》9 镜全片 1080p 抽帧 QA 复盘（S05/S06/S08/S09 原视频编辑实测对比）。
