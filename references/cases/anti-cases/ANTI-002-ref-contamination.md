---
id: ANTI-002
title: 脏参考图池引发跨镜多主体污染与服装串戏
severity: critical
category: ref_contamination
trigger_phases: ["3.5", "6", "7.5"]
trigger_models: ["seedream-5.5", "google-flow-veo", "seedance", "kling"]
related_capsules: ["CAP-003", "CAP-005"]
linter_rule: "—"
evidence_project: peach-oolong-wonderland
date: "2026-12-29"
---

# ANTI-002 — 脏参考图池引发跨镜多主体污染与服装串戏

> **一句话教训**：把「带无关背景/带路人/带第二角色」的整张分镜图塞进多参考图槽位，是导致主角衣服变色、画面凭空多出一只猫或脸部融合的头号元凶。

## 一、翻车现象与制作代价（Symptom）

- 在多参考图生图（Seedream 5.5）或参考图生视频（Google Flow Ingredients）时，若直接传入「已含人物 + 橘猫 + 复杂森林背景」的旧分镜图去生成一个「只需要纯产品特写」或「更换新场景」的新镜头，模型会把旧图里的猫耳朵、碎花裙摆或树影污染进新画面。
- 甚至在 Google Flow 中同时硬塞「Start Frame + 3 张参考图」触发模式冲突，导致首帧构图完全跑偏。

## 二、原始错误解剖（Before — Broken Setup）

```text
[错误传参配置]
Shot S08（纯产品瓶身逆光微距特写）却挂载：
  - ref_1: shot_p2_frame.png (含主角全身 + 橘猫 + 草地)
  - ref_2: char_sheet_full.png (含人物三视图)
  - ref_3: bottle_anchor.png
```

- **致命缺陷点**：给一个**无人出现的纯产品微距镜头**传入了人物与草地参考图，强迫扩散注意力在瓶身玻璃里映射出畸形人影与杂乱绿叶。

## 三、底层根因诊断（Root Cause）

- 多模态参考注意力机制（Multi-Reference Cross-Attention）不会「聪明地忽略无关像素」——只要参考图进了槽位，其色彩分布、纹理特征和显著主体就会争夺画面权重。

## 四、修正后对照（After — Verified Fix）

```text
[修正后传参纪律 — 最小洁净参考原则]
1. 锚点资产必须干净隔离：人物三视图用纯灰/纯白背景，瓶身锚点独立无路人无水印（Nano Banana 生成）。
2. 按镜头实际出场清单精准挂载：
   - 无人物产品镜 → 只传 bottle_anchor.png（严禁带人物图）
   - Google Flow 优先走「纯单张首帧图生视频」；仅当人物脸漂时才切「参考图模式（分镜首帧 + ≤2 张洁净锚点卡）」
3. 严禁把上一镜复杂背景图当新场景人物参考图复用。
```

- **为何一次过**：参考槽位信噪比拉满，瓶身中文标签、主角五官与服装色彩跨 9 镜高度锁死。

## 五、剧组自动防线（Guardrails）

- **经验胶囊**：`references/capsules/CAP-003-reference-contamination-isolation.md`、`references/capsules/CAP-005-flow-first-frame-vs-ingredients-mutex.md`
- **确定性干跑**：`scripts/validate_compilation.py`（槽位上限与路径校验）
- **责任角色**：`references/roles/continuity-supervisor.md`（`ref_isolation_check` 逐镜隔离核查）
