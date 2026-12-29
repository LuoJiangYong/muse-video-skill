---
name: muse-storyboard-dp
description: "商业摄影分镜与影视工艺配方师 — 当用户已有剧本、脚本或创意简报，需要直接拆分镜、设计 180° 轴线与起-中-终三态画框、注入原子镜头/布光/影调配方卡及剪辑节奏表时触发。可独立调用，无需重走 Phase 1–3。"
version: 0.40.0
parent_skill: muse-video
license: MIT
platforms: [linux, macos, windows]
---

# Muse Storyboard & DP — 商业摄影分镜与工艺配方子技能

> **定位**：面向已有故事骨架或商业 Brief 的快速专业分镜引擎。将文字脚本转化为带**180° 轴线约束、起-中-终三态画框、AI 可实现度评级、物理布光 `visual_cause` 与剪辑节奏呼吸**的生产级分镜方案。

## 输入与前置
- 已有剧本、分场大纲、商业 Brief，或既有 `project-state.json`（从 Phase 4/6 局部接续）。
- 确认三项硬边界：画幅比例、目标时长与目标下游模型（按 `CAP-008` 倒推合理总镜数，45s 商业片建议 8–12 镜）。

## 标准执行序列
1. **召回原子影视工艺配方**（零依赖毫秒检索，绝不盲写通用模板）：
   - 查镜头卡：`python scripts/kb_search.py --domain craft --sub shot "<情绪/场景>" --ai-min 4`
   - 查布光卡：`python scripts/kb_search.py --domain craft --sub lighting "<光影氛围>"`
   - 查影调卡：`python scripts/kb_search.py --domain craft --sub look "<色调/品牌气质>"`
   - 查案例切片：`python scripts/kb_search.py "<风格参考>" --role dp` → `--case <ID> --role dp`
2. **摄影与空间语法叠加**（按需加载 `references/roles/dp.md` + `references/craft/framing-and-axis.md` + `references/craft/camera-motion-diagnostics.md`）：
   - 为每场定义 `shot_type / lens / movement / lighting` 与物理光源动机；
   - 避开 AI 必崩红区运镜（如连续 360° 绕拍人脸、多房间高速甩镜），遇高危需求主动提供降级方案；
   - 为关键镜头写清「起态（首帧）→ 中态（运动演进）→ 终态（衔接切点）」三态描述与人物活态微动作（`references/craft/performance-blocking.md`）。
3. **剪辑节奏与裁切余量对齐**（按需加载 `references/roles/editor.md`）：
   - 产出 `editorial.*`：BPM 节奏基准、切镜动机（Match-on-Action / Eyeline Match / J·L-cut / Cloud Wipe）、`target_edit_s` vs `generation_s`（预留 0.8–1.5s 安全裁切余量）。
4. **分镜面板组装与导出**：
   - 遵守 `references/reference-image-over-text.md`（参考图已有外貌/地标不文字重述）；
   - 运行 `python scripts/lint_creative.py --input <state.json>` 初筛节奏单调与高危运镜；
   - 运行 `python scripts/export_html.py --input <state.json> --storyboard <out.html>` 与 `scripts/export_xlsx.py` 交付可视化分镜板与技术表。
