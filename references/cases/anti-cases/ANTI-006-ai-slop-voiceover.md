---
id: ANTI-006
title: 大模型翻案腔旁白、窒息语速与零静默音轨堆砌
severity: high
category: copy_slop
trigger_phases: ["2", "4", "5", "6"]
trigger_models: ["all"]
related_capsules: ["CAP-008"]
linter_rule: COPY-001
evidence_project: general-commercial-audit
date: "2026-12-29"
---

# ANTI-006 — 大模型翻案腔旁白、窒息语速与零静默音轨堆砌

> **一句话教训**：再昂贵的 4K 画面，只要配上「这不是一杯茶，而是一场关于破茧重生的旅程」的 6 字/秒满屏播音腔 + 从头吵到尾的史诗配乐，3 秒内就会被观众划走并贴上廉价 AI 广告标签。

## 一、翻车现象与制作代价（Symptom）

- LLM 初稿剧本极易高频产出「不是 A，而是 B」「不仅 X，更是 Y」「光影交织、赋能未来、颠覆想象、一场关于……的旅程」等典型 AI 套话。
- 同时在一个 4 秒镜头里硬塞 24 个汉字旁白（6 字/秒，远超自然呼吸上限 3.5–4.0 字/秒），且配乐全程满格零停顿，令观众听觉窒息、毫无高级感。

## 二、原始错误解剖（Before — Broken Copy & Sound）

```text
[错误旁白与声音配置]
Scene 1 (4s):
  VO: "这不仅仅是一瓶饮品，而是一场关于光影交织与破茧重生的极致体验，重新定义你的夏日未来！" (39 字 / 4s = 9.75 字/秒!)
  Sound: 全程激昂史诗交响乐铺满，无任何静默留白（silence_usage 为空）。
```

## 三、底层根因诊断（Root Cause）

- 通用大模型默认倾向用「安全、宏大、对称排比」的抽象书面语替代具体可拍的感官画面，违背影视第一铁律 **Show, Don't Tell**；同时缺乏对中文自然播报速率与商业片呼吸留白（`silence_usage`）的硬约束。

## 四、修正后对照（After — Verified Fix）

```text
[修正后商业片级写法]
Scene 1 (4s):
  画面动作: 冰块坠入琥珀茶汤，水珠顺着冷玻璃瓶身滑落。
  VO: "一口，入夏。"（4 字，留 2.8 秒给清脆冰块撞击与开瓶气泡 ASMR）
  Sound: 环境微风 -22dB → 冰块落杯 -6dB → 入口前 0.5s 全轨静默（silence_usage）→ 轻灵拨弦切入。
```

- **为何质感瞬间跃升**：把 39 字空洞形容词删到只剩 4 字具象钩子，让视觉质感与 ASMR 音效替品牌说话。

## 五、剧组自动防线（Guardrails）

- **反 AI 味红线**：`references/meta/anti-slop-rubric.md`
- **零 LLM Linter**：`scripts/lint_creative.py`（`COPY-001` 翻案腔 / `COPY-002` 广告黑话 / `COPY-003` 语速超标 / `COPY-004` 长句 / `GOV-003` 静默缺失）
- **责任角色**：`references/roles/writer.md`、`references/roles/sound-designer.md` & `references/pipelines/review-council.md`（反套路工艺席位）
