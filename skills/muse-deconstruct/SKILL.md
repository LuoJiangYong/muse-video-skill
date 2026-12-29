---
name: muse-deconstruct
description: "商业广告与品牌美学短片专业拉片拆解引擎 — 当用户提供参考视频（本地 mp4/mov 或视频链接）要求逐镜拉片、抽帧分析、提取六角色技法或沉淀入案例库时触发。可独立使用，也可作为 muse-video Phase 1 拉片入口。"
version: 0.41.0
parent_skill: muse-video
license: MIT
platforms: [linux, macos, windows]
---

# Muse Deconstruct — 专业拉片拆解与技法入库子技能

> **定位**：独立可调用的影视拉片引擎。将任意商业广告、品牌短片或电影片段拆解为**逐镜 11 列拉片表 + 精选抽帧 + 六角色受控规范技法摘要**，既可直接注入策划管线，也可一键规范入库成为 `T1_frame_verified` 标杆案例。

## 输入与触发
- 本地视频路径（`*.mp4` / `*.mov`）或可下载链接（YouTube / Bilibili / 品牌官网直链）。
- 明确用户目标：① **仅出拉片报告与技法摘要**；② **写入当前项目 `reference_analysis` 转策划**；③ **沉淀为新标杆案例入库 `references/cases/`**。

## 标准执行序列
1. **获取与预处理**（按 `references/media/case-study-workflow.md`）：
   - `ffprobe` 检查编码：`av1` 必须先转 `H.264`（CRF 26–28），避免 400/413 失败；>30MB 压至 720p。
   - 链接下载优先 `yt-dlp --extractor-args "youtube:player_client=android"`；遇保利威等加密源 2 次失败即报阻断，不空耗轮次。
2. **双遍交叉视频分析**（杜绝单遍幻觉）：
   - 第一遍：整体结构、时长、情绪曲线、配乐/旁白/音效、品牌策略；
   - 第二遍：逐镜精确时间码、景别、运镜、构图、hex 色谱、转场与文字层。
3. **逐镜抽帧与视觉校准**：
   - 先将时间码与 11 列拉片草表交用户校准，再按确认时间码用 `ffmpeg` 逐镜抽帧；
   - 视觉逐帧复核关键画面，纠正项在单元格以 `★` 标注（参考 `references/cases/_TEMPLATE.md` §拉片附录）。
4. **受控规范技法映射**：
   - 运行 `python scripts/kb_search.py --domain taxonomy "<描述>"` 将拆出的技法映射到 `metadata/taxonomy.yaml` 受控规范词（个案精彩细节写入正文，不污染交叉索引）。
5. **收束交付与活体反哺**：
   - 转策划 → 写入 `project-state.json` 的 `reference_analysis.techniques`；
   - 入案例库 → 按 `_TEMPLATE.md` 写入 `references/cases/<ID>.md`（标 `evidence_tier: T1_frame_verified`、`ai_replicability` 与 `director_dna_ref`）；
   - **反哺导演 DNA（可持续更新）** → 若该导演已在 `references/directors/INDEX.md` 中，追加 `signature_cases` 并将 `evidence_status` 升至 `deconstruct_verified`；若是新导演/品牌流派，复制 `references/directors/_TEMPLATE.md` 建档；
   - 统一校验 → 运行 `python scripts/build_index.py --write --deps` 与 `python scripts/build_gallery.py` 确认 **0 errors / 0 warnings** 并同步选片台。
