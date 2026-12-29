---
id: CAP-NNN
title: "一句话标题：核心坑点与硬规则"
severity: high # critical | high | medium
status: verified # verified | provisional
trigger_phases: [6, 7.5]
trigger_models: [all] # 具体 compiler id（如 google-flow-veo / seedance / kling）或 all
trigger_scenes: [studio-ad, product-demo, sci-fi, logo-animation, custom]
tags:
  - 关键词1
  - 关键词2
evidence_project: "<项目名或实测记录>"
date: "YYYY-MM-DD"
---

# CAP-NNN — 一句话标题

## 典型症状（Symptom）
- 现象描述（生成结果具体哪里翻车、浪费了多少成本/返工几轮）。

## 深层根因（Root Cause）
- 为什么会触发（物理/拓扑/模型机制/上下文污染原因）。

## 可执行硬规则（Fix Rule）
1. **前置检查**：在对应 Phase 必须做什么检查。
2. **修正动作**：触发后怎么最小成本修正。
3. **禁止模式**：明确不要做什么。

## 实证来源（Evidence）
- 来源项目与实测对照记录。
