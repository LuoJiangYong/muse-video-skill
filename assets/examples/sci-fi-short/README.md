# Sci-Fi Short — 科幻短片全链路标杆案例（v0.42.0）

> **项目**：「最后的记忆贩」— 赛博朋克概念短片
> **场景类型**：`sci-fi`
> **管线**：`default`（8+1 阶段全流程，含 Phase 7.5 编译与 Phase 8 复盘/NLE 交接）
> **时长**：90s（成片 85s + 5s 头尾黑场静默） ｜ **画幅**：2.39:1（16:9 生成 + NLE 遮幅裁切）
> **导演风格 DNA 混合**：75% `denis-villeneuve`（DP / 美术 / 声音）× 25% `ridley-scott`（美术 / VFX）
> **下游编译目标**：`doubao-seedance-2-0-260128`（`api_bundle` · ✅ 实测适配器）
> **质检状态**：Schema Draft 2020-12 ✅ ｜ `lint_creative.py` **0 P0 / 0 P1 / 0 P2** ｜ 四席评审会 ✅ Approved

---

## 创意 Brief

「最后的记忆贩」是一支 90 秒赛博朋克概念短片。故事设定在 2089 年尘橙天空下的洛杉矶废墟——记忆贩子 Kael 在回收和贩卖他人记忆的日常中，偶然发现了一段不该存在的记忆片段：关于真实绿色、树木与未被污染的蓝天。

**核心视觉策略**：单一物理光源（3000K 尘橙大气散射 / 6500K 室内终端冷蓝光）+ 巨物建筑尺度反差 + 永远有微粒在飘 + 残破扫描线全息；**全部生图与视频 Prompt 均已完成去导演/片名物理光学转译（无 `DNA-001` 与画质咒语污染）**。

**叙事策略**：全片仅 1 句台词（「这不是模拟。」），通过画面动作、环境音景、4 处结构性静默与独立烧录字幕层传递信息。

---

## 管线执行记录（v0.42.0 全链路）

| 阶段 | 角色 | 核心产出 | 审核 / 门禁 |
|------|------|----------|-------------|
| Phase 1: 需求与可行性 | Director | `project.*` / `director_notes.style_dna` / `production_feasibility` | ✅ Approved |
| Phase 2: 内容梳理 | Writer → Director | `script.synopsis` / `character_bible` (`char_kael`) / 三幕八场 | ✅ Approved |
| Phase 3: 视觉开发 | Art Director → Director | 8 色板（含 `visual_cause` 物理光因）+ `scene_composition`（含空间合同）+ `prop_assets` | ✅ Approved |
| Phase 3.5: 生图路线 | Art Director | `image_gen`（Nano Banana 三视图锚点 + Seedream 5.5 批跑）+ `file_registry` | ✅ Approved |
| Phase 4: 脚本与摄影 | Writer → DP → Director | 8 场完整动作与镜头 + `cinematography.*` | ✅ Approved |
| Phase 5: 声音与剪辑 | Sound + Editor | `sound.narration` / `audio_gen`（mixed 路线）+ `editorial.cut_plan` & `spotting_sheet` | ✅ Approved |
| Phase 6: 分镜与质检 | Storyboard + VFX + Continuity | 8 格分镜 + `subtitles[]` + `continuity_ledger[]` + `lint_creative.py` (0/0/0) + `review_council` | ✅ Approved |
| Phase 7: 组装与预演 | Director | Creative Pack + **HTML 分镜（内置 ▶ Animatic 零元动态预演 + 语音试听）** | ✅ 终审通过 |
| Phase 7.5: 模型编译 | Model Compiler | `model_compilation`（Seedance 2.0 `api_bundle`）+ 交互式三层交付控制台 | ✅ `validate_compilation` PASS |
| Phase 8: 复盘与 NLE 交接 | Editor / Director | `renders/take-log.csv`（6 KEEP / 2 TRIM_ONLY）+ FCPXML / 剪映 / HyperFrames | ✅ 工程交接就绪 |

---

## 产出清单

| 文件 | 说明 |
|------|------|
| [`project-state.json`](project-state.json) | 完整 v0.42.0 Project State（覆盖全部 19 个顶层 Schema 字段） |
| [`sci-fi-storyboard.html`](sci-fi-storyboard.html) | 分镜展示 HTML（**内置 ▶ Animatic 零元动态预演播放器**，并与交付控制台双向联动） |
| [`compilation-console.html`](compilation-console.html) | Phase 7.5 交互式三层交付控制台（逐镜 API/CLI · WorkBuddy 分场任务书 · Web 操作卡 · 通道切换） |
| [`sci-fi-literary.html`](sci-fi-literary.html) | 文学剧本 HTML（好莱坞 Courier 标准格式，打印优化） |
| [`tech-breakdown.xlsx`](tech-breakdown.xlsx) | 分镜技术表 Excel（5 Sheet：分镜表 / 项目概要 / 色调 / 特效 / 声音） |
| [`creative-pack.json`](creative-pack.json) / [`creative-pack.md`](creative-pack.md) | 组装后的完整 Creative Package |
| [`script.md`](script.md) / [`storyboard.md`](storyboard.md) | Markdown 格式剧本与 3×3 分镜网格 |
| [`renders/take-log.csv`](renders/take-log.csv) | Phase 8 拍片复盘样板（演示 6 KEEP + 2 TRIM_ONLY 零算力裁切分流） |
| [`handoff/timeline.fcpxml`](handoff/timeline.fcpxml) | DaVinci Resolve / Final Cut Pro 可导入的 FCPXML v1.10 时间轴（已应用 TRIM_ONLY 裁切点） |
| [`handoff/draft_muse_timeline.json`](handoff/draft_muse_timeline.json) | 剪映（Jianying）时间轴骨架 JSON |
| [`handoff/hyperframes-manifest.json`](handoff/hyperframes-manifest.json) | HyperFrames 后期合成与字幕烧录清单 |
| [`handoff/`](handoff/) | 全套可复制交付包（`api-bundle-seedance.md` / `runbook-seedance.md` / `handoff-workbuddy-*.md`） |

> **说明**：本目录为轻量化、无外部大图的纯文本完整范本（`file_registry` 为待生成占位槽位，Animatic 播放器支持直接用文本分镜卡 + 字幕 + 本地语音预演节奏）。如需查看含真实生图与 1080p 有声成片的在线交互预览，请打开仓库根目录 README 中的「实测成片」与「项目实测」。

---

## 一键校验与再生

```bash
# 1. 状态、反 AI 味与编译干跑校验
python scripts/validate_state.py -i assets/examples/sci-fi-short/project-state.json --phase 7
python scripts/lint_creative.py -i assets/examples/sci-fi-short/project-state.json --strict
python scripts/validate_compilation.py -i assets/examples/sci-fi-short/project-state.json
python scripts/take_review.py --diagnose -i assets/examples/sci-fi-short/project-state.json --take-log assets/examples/sci-fi-short/renders/take-log.csv

# 2. 重新导出全部文本、HTML（含 Animatic 与交付控制台）、Excel 与 NLE 工程
python scripts/format_script.py -i assets/examples/sci-fi-short/project-state.json -o assets/examples/sci-fi-short/script.md
python scripts/storyboard_grid.py -i assets/examples/sci-fi-short/project-state.json -o assets/examples/sci-fi-short/storyboard.md
python scripts/prompt_assembler.py -i assets/examples/sci-fi-short/project-state.json -o assets/examples/sci-fi-short/creative-pack.json -m assets/examples/sci-fi-short/creative-pack.md -f both
python scripts/export_xlsx.py -i assets/examples/sci-fi-short/project-state.json -o assets/examples/sci-fi-short/tech-breakdown.xlsx
python scripts/export_html.py -i assets/examples/sci-fi-short/project-state.json \
  --literary assets/examples/sci-fi-short/sci-fi-literary.html \
  --storyboard assets/examples/sci-fi-short/sci-fi-storyboard.html \
  --compilation assets/examples/sci-fi-short/compilation-console.html \
  --storyboard-href sci-fi-storyboard.html \
  --compilation-href compilation-console.html \
  --project-root assets/examples/sci-fi-short
python scripts/export_handoff.py -i assets/examples/sci-fi-short/project-state.json \
  -o assets/examples/sci-fi-short/handoff --format all \
  --take-log assets/examples/sci-fi-short/renders/take-log.csv \
  --project-root assets/examples/sci-fi-short
```

---

*Refreshed for Muse Video Skill v0.42.0 — Full 8+1 Pipeline Reference Example*
