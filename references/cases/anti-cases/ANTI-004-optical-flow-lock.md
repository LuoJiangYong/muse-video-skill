---
id: ANTI-004
title: 视频二次编辑误触发光流锁死（编辑 vs 重生成 vs 裁切误判）
severity: high
category: video_workflow
trigger_phases: ["7.5", "8"]
trigger_models: ["google-flow-veo", "seedance", "kling"]
related_capsules: ["CAP-004"]
linter_rule: "—"
evidence_project: peach-oolong-wonderland
date: "2026-12-29"
---

# ANTI-004 — 视频二次编辑误触发光流锁死（编辑 vs 重生成 vs 裁切误判）

> **一句话教训**：不要试图用「视频编辑（Video Edit）」去大改一条已有视频的运动轨迹或修复穿模——视频编辑默认锁死原片光流，只会越改越糊；该重生成就重生成，该剪辑切掉尾帧 1 秒就别花钱重跑！

## 一、翻车现象与制作代价（Symptom）

- 生成一条 5 秒镜头后，前 3.5 秒极度惊艳，但第 4.2 秒末端出现轻微手部变形或物体多闪了一下；或者整条轨道动作卡顿。
- 新手下意识拿去跑 3–4 轮「Video-to-Video 二次编辑」试图让模型“把动作改流畅”，结果模型被原片运动轨迹（Optical Flow Lock）死死绑住，不仅没救活穿模，反而连原本清晰的前 3.5 秒画质都二次衰减发糊。

## 二、原始错误解剖（Before — Broken Decision）

```text
[错误修片决策]
- 场景 A：5 秒成片前 3.6 秒完美，最后 1.2 秒轻微畸变 → 错误选择：全片重新生成 5 遍，结果再也没随机出那么好的前 3.6 秒表情。
- 场景 B：主体轨道方向走错/动作僵死 → 错误选择：拿原视频反复做 Video Edit 试图掰弯动作轨迹。
```

## 三、底层根因诊断（Root Cause）

- AI 视频的「原片编辑」底层高度锚定原始帧间光流场，仅擅长**局部材质替换、调色打光、去除小瑕疵**，几乎无法推翻底层的物理动力学与主体大位移轨迹。

## 四、修正后对照（After — Verified Repair Decision Matrix）

| 缺陷类型 | 正确决策 | 执行动作 |
|---|---|---|
| **仅前 0.5s 起势僵硬或尾段 1s 畸变，中段 3s 极佳** | **✂️ 剪辑裁切（零成本保留）** | 配合 `editor.md` Head/Action/Tail 缓冲规则，直接裁取完美中段，0 额外算力浪费 |
| **动作节奏完美，仅局部色温/光晕/小杂物需微调** | **🎨 原片局部编辑（Video Edit）** | 保持光流不动，只改局部外观属性 |
| **运动轨迹错误、拓扑死胡同、人脸/瓶身首帧起歪** | **🔄 修正首帧后全新重生成** | 绝不反复 Video Edit！先改首帧几何与提示词动力学描述，再重新生成 |

## 五、剧组自动防线（Guardrails）

- **经验胶囊**：`references/capsules/CAP-004-flow-omni-edit-vs-regen-boundary.md`
- **责任角色**：`references/roles/editor.md`（预留 Head/Action/Tail 生成缓冲时长）& `references/roles/director.md`（出片复盘裁决）
