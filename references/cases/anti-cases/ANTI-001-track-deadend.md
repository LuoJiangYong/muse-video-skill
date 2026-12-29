---
id: ANTI-001
title: 首帧轨道/滑道拓扑死胡同与空间穿模
severity: critical
category: physics_topology
trigger_phases: ["6", "7.5"]
trigger_models: ["google-flow-veo", "seedance", "kling", "alibaba-wan", "minimax-hailuo"]
related_capsules: ["CAP-001", "CAP-002"]
linter_rule: DYN-002
evidence_project: peach-oolong-wonderland
date: "2026-12-29"
---

# ANTI-001 — 首帧轨道/滑道拓扑死胡同与空间穿模

> **一句话教训**：视频模型不会自动替你补修首帧里的「死胡同轨道」——首帧一旦出现多岔路、封闭护栏或底部起滑，生成 10 遍都会穿模倒滑或原地卡死。

## 一、翻车现象与制作代价（Symptom）

- 在《一口坠入桃韵奇境》P5/P6 桃木茶叶滑道穿梭镜头中，生图模型画出了视觉极华丽的「双岔悬空枝干轨道 + 前方被巨大桃枝封闭 + 角色站在滑道低洼底端」构图。
- 送入视频模型后：角色沿轨道前进 1.5 秒即一头撞进死胡同树枝发生空间融化穿模，或违背重力倒滑上坡，导致连续返工重画首帧并浪费多轮视频积分。

## 二、原始错误解剖（Before — Broken Prompt / Frame）

```text
[错误首帧写法]
"Girl riding a fantasy wooden roller coaster twisting through giant peach branches,
intricate overlapping multi-layer tracks looping across the frame, dramatic crowded forest foreground."
```

- **致命缺陷点**：
  1. `overlapping multi-layer tracks` 诱发生图画出错综复杂、互不连通的立体交叉死轨道；
  2. 未锁定「角色位于滑道高位起点」与「单条连续开放出口直达目标水面」，让视频模型失去前向重力矢量。

## 三、底层根因诊断（Root Cause）

- 当前一代 I2V 视频模型（Omni 1.2 Flash / Seedance / Kling / Wan）严格遵循首帧几何光流做短程运动推演：它们能沿着**一条清晰开放的前向通道**丝滑推进，但无法凭空「凿穿前景障碍物」或「自动重构 3D 连续轨道路线」。

## 四、修正后对照（After — Verified Fix）

```text
[修正后首帧写法]
"Single continuous wide translucent tea-leaf slide sloping smoothly downward from upper-left
high launch point directly into an open golden tea pool at lower-right; zero branching tracks,
zero blocking foreground branches, clear unobstructed forward corridor; protagonist poised at
the elevated top edge leaning forward into the downhill descent."
```

- **为何一次过**：单轨无岔 + 高位起点 + 末端肉眼直连落点，视频模型顺着明确下坡几何与重力线一次生成丝滑俯冲。

## 五、剧组自动防线（Guardrails）

- **经验胶囊**：`references/capsules/CAP-001-static-topology-escher-track.md`、`references/capsules/CAP-002-slide-launch-runway-continuity.md`
- **零 LLM Linter**：`scripts/lint_creative.py`（规则 `DYN-002` 自动拦截未登记拓扑预审的轨道/滑道/过山车镜头）
- **责任角色**：`references/roles/continuity-supervisor.md`（Phase 6 首帧动力学拓扑预审）
