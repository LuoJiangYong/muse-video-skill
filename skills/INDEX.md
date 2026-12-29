# Hybrid 混合模式独立子技能目录 — Standalone Sub-Skills Index

> 本文件由 `scripts/build_index.py --write` 从 `skills/*/SKILL.md` 自动生成。
> **混合模式架构（v0.40.0）**：根目录 `SKILL.md` 作为全流程总控；下方 5 个薄子技能共享仓库 `references/` 与 `scripts/` 单一真源（零重复拷贝），既可在全流程中被单呼，也可按需单独安装或半途切入。

---

## 一、已注册独立子技能清单

| 子技能 ID | 版本 | 定位与独立触发场景 | 字符数 | 入口文件 |
|------|------|------|------|------|
| `muse-compiler` | v0.40.0 | 多模型·多载体视频编译与交付控制台 — 当用户已有定稿分镜、首帧图或 Project State，需要直接编译为 Seedance / Google Flow·Veo / Kling / Wan / MiniMax / MAGI-2 / WorkBuddy 执行指令、交互交付控制台 HTML 与交接包时触发。可独立调用。 | 1799 / 3000 | `skills/muse-compiler/SKILL.md` |
| `muse-continuity` | v0.40.0 | 剧组场记与首帧动力学/拓扑预审专员 — 当用户已有分镜表、参考图或刚生成首帧图，需要检查跨镜连戏、180° 轴线、参考图污染隔离及轨道/滑道/手部交互可拍性时触发。可独立调用。 | 1193 / 3000 | `skills/muse-continuity/SKILL.md` |
| `muse-deconstruct` | v0.41.0 | 商业广告与品牌美学短片专业拉片拆解引擎 — 当用户提供参考视频（本地 mp4/mov 或视频链接）要求逐镜拉片、抽帧分析、提取六角色技法或沉淀入案例库时触发。可独立使用，也可作为 muse-video Phase 1 拉片入口。 | 1776 / 3000 | `skills/muse-deconstruct/SKILL.md` |
| `muse-review-council` | v0.40.0 | 多智能体剧组评审团 — 当用户需要用商业广告与电影级标准对剧本、美术、分镜或 Project State 进行多视角独立挑刺、反 AI 味审计与冲突裁决时触发。支持并行多 Subagent 隔离审稿与单会话分席降级。 | 1344 / 3000 | `skills/muse-review-council/SKILL.md` |
| `muse-storyboard-dp` | v0.40.0 | 商业摄影分镜与影视工艺配方师 — 当用户已有剧本、脚本或创意简报，需要直接拆分镜、设计 180° 轴线与起-中-终三态画框、注入原子镜头/布光/影调配方卡及剪辑节奏表时触发。可独立调用，无需重走 Phase 1–3。 | 1769 / 3000 | `skills/muse-storyboard-dp/SKILL.md` |

---

## 二、两种安装方式

- **一体化总控模式（默认推荐）**：链接整个 `muse-video-skill/` 仓库至 Agent skills 目录。
- **独立子技能模式（Hybrid 模块化）**：将 `skills/muse-<name>/` 单独链接至宿主 Agent skills 目录（确保可访问仓库根目录脚本与参考文档）。

---

*自动生成于 2026-12-29 | build_index.py v0.7.0 | 独立子技能总数：5*
