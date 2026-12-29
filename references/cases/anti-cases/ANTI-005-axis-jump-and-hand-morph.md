---
id: ANTI-005
title: 跨镜越轴跳戏与双手拧瓶盖精细穿帮
severity: high
category: continuity_blocking
trigger_phases: ["4", "6"]
trigger_models: ["all"]
related_capsules: ["CAP-007"]
linter_rule: DYN-003
evidence_project: peach-oolong-wonderland
date: "2026-12-29"
---

# ANTI-005 — 跨镜越轴跳戏与双手拧瓶盖精细穿帮

> **一句话教训**：连续两镜没锁 180° 轴线会让观众瞬间出戏；而在 4 秒镜头里硬塞「单手拿瓶 + 另一手拧开瓶盖 + 举杯畅饮」三连精细动作，100% 触发六指穿模与瓶盖凭空消失。

## 一、翻车现象与制作代价（Symptom）

- **问题 1（越轴）**：S01 主角向右追跑、窗光从画面左侧打来；切到 S02 特写时未锁空间合同，主角突然面向左跑、光从右侧打来，剪在一起像两个完全无关的时空。
- **问题 2（精细动作过载）**：脚本在一个 4 秒镜头里要求「少女单手稳拿玻璃瓶、右手用力拧开金属瓶盖、顺势仰头喝一口露出微表情」。视频模型手指与瓶盖螺纹扭曲成一团，连带面部微表情时间被挤干。

## 二、原始错误解剖（Before — Broken Blocking）

```text
[错误分镜动作]
Panel 7 (4s): "Girl holds closed glass bottle, twists open the metal cap with right hand,
lifts bottle to lips, takes a refreshing sip and smiles into golden backlight."
（无 axis_side / screen_direction / state_in 约束）
```

- **致命缺陷点**：
  1. 单镜塞入 3 个高难度物理状态切换（拧盖旋转力学 + 瓶口开合拓扑改变 + 喝水液体倾倒）；
  2. 缺少前后镜 `screen_direction` 与光照方向锁定。

## 三、底层根因诊断（Root Cause）

- 多指绕圆柱体精细旋转（拧盖/系鞋带/切菜）是当前扩散视频模型最脆弱的高自由度接触物理盲区；而缺乏显式空间合同（`space_contract`）和 `continuity_ledger[]` 会让相邻镜头各自独立随机生成方向与光位。

## 四、修正后对照（After — Verified Fix）

```text
[修正后动作与轴线契约]
- 物理状态拆解（遵循 CAP-007）：
  选项 A（最稳）：首帧玻璃瓶已处于「敞口冒着细微冷气」状态，4 秒全部预算留给「举瓶轻啜 → 发丝逆光 → 闭眼舒展微笑」高情绪价值微表情（对应 SHOT-42）。
  选项 B（若必拍开盖）：拆出独立 2 秒极近手部微距插入镜（瓶盖已半旋起起手势，只做最后 15° 轻提释放气泡声），再硬切人物畅饮。
- 场记锁轴（continuity_ledger）：
  锁定 axis_side="camera-left-of-path", screen_direction="L->R", key_light="back-left 3200K"。
```

## 五、剧组自动防线（Guardrails）

- **经验胶囊**：`references/capsules/CAP-007-complex-hand-interaction-start-pose.md`
- **零 LLM Linter**：`scripts/lint_creative.py`（规则 `DYN-003` 自动预警拧盖/开盖高穿帮手部动作）
- **责任角色**：`references/roles/continuity-supervisor.md` & `references/craft/framing-and-axis.md`
