# Studio Ad Full — 棚拍商业广告全链路标杆案例（v0.42.0）

> **项目**：「光影之间」— 奢侈品级智能腕表棚拍广告
> **场景类型**：`studio-ad` ｜ **绑定品牌档案**：`minimalist-tech-saas`
> **管线**：`default`（8+1 阶段全流程，含 Phase 7.5 编译与 Phase 8 复盘/NLE 交接）
> **时长**：30s（7 镜精确卡点） ｜ **画幅**：16:9
> **导演风格 DNA 混合**：60% `apple-marcom`（编剧 / 剪辑 / 声音）× 40% `luxury-maison`（DP / 美术）
> **下游编译目标**：`google-flow-omni1.2-flash`（`studio_runbook` · ✅ 实测适配器 · 720p→1080p 高清重塑）
> **质检状态**：Schema Draft 2020-12 ✅ ｜ `lint_creative.py` **0 P0 / 0 P1 / 0 P2**（含品牌红线守门）｜ 四席评审会 ✅ Approved

---

## 创意 Brief

「光影之间」是一支 30 秒的奢侈品级黑钛智能腕表棚拍广告。核心视觉策略：**减法单一光源 + 90% 纯黑负空间 + 材质微距光传递**。

遵循 `minimalist-tech-saas` 品牌档案红线：AI 视频专注物理金属/小牛皮/蓝宝石光学质感与干净负空间，**所有可读数字 UI、双语字幕与结尾品牌 Logo 全部解耦至独立 `subtitles[]` 与 HyperFrames 矢量合成层**，杜绝视频模型文字乱码。

---

## 管线执行记录（v0.42.0 全链路）

| 阶段 | 角色 | 核心产出 | 审核 / 门禁 |
|------|------|----------|-------------|
| Phase 1: 需求与品牌绑定 | Director | `project.brand_kit_ref` (`minimalist-tech-saas`) + `style_dna` + `production_feasibility` | ✅ Approved |
| Phase 2: 内容梳理 | Writer → Director | `script.synopsis` + 5 场线性渴望累积结构 | ✅ Approved |
| Phase 3: 视觉开发 | Art Director → Director | 5 色板（含 `visual_cause`）+ `scene_composition`（锁定右上→左下主光向量与表冠 3 点方位）+ `prop_assets` | ✅ Approved |
| Phase 3.5: 生图路线 | Art Director | `image_gen`（Nano Banana 产品三视图 + Seedream 5.5 棚拍微距首帧）+ `file_registry` | ✅ Approved |
| Phase 4: 脚本与摄影 | Writer → DP → Director | 5 场极简脚本（仅 4 字落版旁白「光影之间。」）+ `cinematography.*` | ✅ Approved |
| Phase 5: 声音与剪辑 | Sound + Editor | `sound.narration` / `audio_gen`（mixed 路线）+ 96 BPM `editorial.cut_plan` & `spotting_sheet` | ✅ Approved |
| Phase 6: 分镜与质检 | Storyboard + VFX + Continuity | 7 格微距分镜 + `subtitles[]` + `continuity_ledger[]` + `lint_creative.py` (0/0/0) + `review_council` | ✅ Approved |
| Phase 7: 组装与预演 | Director | Creative Pack + **HTML 分镜（内置 ▶ Animatic 零元动态预演 + 语音试听）** | ✅ 终审通过 |
| Phase 7.5: 模型编译 | Model Compiler | `model_compilation`（Google Flow `studio_runbook` · ≤3 项槽位校验）+ 交互式三层交付控制台 | ✅ `validate_compilation` PASS |
| Phase 8: 复盘与 NLE 交接 | Editor / Director | `renders/take-log.csv`（6 KEEP / 1 TRIM_ONLY）+ FCPXML / 剪映 / HyperFrames | ✅ 工程交接就绪 |

---

## 产出清单

| 文件 | 说明 |
|------|------|
| [`project-state.json`](project-state.json) | 完整 v0.42.0 Project State（覆盖全部 19 个顶层 Schema 字段） |
| [`studio-ad-storyboard.html`](studio-ad-storyboard.html) | 分镜展示 HTML（**内置 ▶ Animatic 零元动态预演播放器**，并与交付控制台双向联动） |
| [`compilation-console.html`](compilation-console.html) | Phase 7.5 交互式三层交付控制台（Google Flow 逐镜操作卡 · WorkBuddy 任务书 · API/CLI 详单） |
| [`studio-ad-literary.html`](studio-ad-literary.html) | 文学剧本 HTML（好莱坞 Courier 标准格式，打印优化） |
| [`tech-breakdown.xlsx`](tech-breakdown.xlsx) | 分镜技术表 Excel（5 Sheet：分镜表 / 项目概要 / 色调 / 特效 / 声音） |
| [`creative-pack.json`](creative-pack.json) / [`creative-pack.md`](creative-pack.md) | 组装后的完整 Creative Package |
| [`script.md`](script.md) / [`storyboard.md`](storyboard.md) | Markdown 格式剧本与 2×3/3×3 分镜网格 |
| [`renders/take-log.csv`](renders/take-log.csv) | Phase 8 拍片复盘样板（演示 6 KEEP + 1 TRIM_ONLY 零算力节奏精修） |
| [`handoff/timeline.fcpxml`](handoff/timeline.fcpxml) | DaVinci Resolve / Final Cut Pro 可导入的 FCPXML v1.10 时间轴 |
| [`handoff/draft_muse_timeline.json`](handoff/draft_muse_timeline.json) | 剪映（Jianying）时间轴骨架 JSON |
| [`handoff/hyperframes-manifest.json`](handoff/hyperframes-manifest.json) | HyperFrames 矢量 Logo、表盘 UI 与字幕叠层合成清单 |
| [`handoff/`](handoff/) | 全套可复制交付包（`runbook-google-flow-veo.md` / `api-bundle-google-flow-veo.md` / `handoff-workbuddy-*.md`） |

> **说明**：本目录为轻量化、无外部大图的纯文本完整范本（`file_registry` 为待生成占位槽位，Animatic 播放器支持直接用文本分镜卡 + 字幕 + 本地语音预演 30s 节奏）。如需查看含真实生图与 1080p 有声成片的在线交互预览，请打开仓库根目录 README 中的「实测成片」与「项目实测」。

---

## 一键校验与再生

```bash
# 1. 状态、品牌红线/反 AI 味与编译干跑校验
python scripts/validate_state.py -i assets/examples/studio-ad-full/project-state.json --phase 7
python scripts/lint_creative.py -i assets/examples/studio-ad-full/project-state.json --strict
python scripts/validate_compilation.py -i assets/examples/studio-ad-full/project-state.json
python scripts/take_review.py --diagnose -i assets/examples/studio-ad-full/project-state.json --take-log assets/examples/studio-ad-full/renders/take-log.csv

# 2. 重新导出全部文本、HTML（含 Animatic 与交付控制台）、Excel 与 NLE 工程
python scripts/format_script.py -i assets/examples/studio-ad-full/project-state.json -o assets/examples/studio-ad-full/script.md
python scripts/storyboard_grid.py -i assets/examples/studio-ad-full/project-state.json -o assets/examples/studio-ad-full/storyboard.md
python scripts/prompt_assembler.py -i assets/examples/studio-ad-full/project-state.json -o assets/examples/studio-ad-full/creative-pack.json -m assets/examples/studio-ad-full/creative-pack.md -f both
python scripts/export_xlsx.py -i assets/examples/studio-ad-full/project-state.json -o assets/examples/studio-ad-full/tech-breakdown.xlsx
python scripts/export_html.py -i assets/examples/studio-ad-full/project-state.json \
  --literary assets/examples/studio-ad-full/studio-ad-literary.html \
  --storyboard assets/examples/studio-ad-full/studio-ad-storyboard.html \
  --compilation assets/examples/studio-ad-full/compilation-console.html \
  --storyboard-href studio-ad-storyboard.html \
  --compilation-href compilation-console.html \
  --project-root assets/examples/studio-ad-full
python scripts/export_handoff.py -i assets/examples/studio-ad-full/project-state.json \
  -o assets/examples/studio-ad-full/handoff --format all \
  --take-log assets/examples/studio-ad-full/renders/take-log.csv \
  --project-root assets/examples/studio-ad-full
```

---

*Refreshed for Muse Video Skill v0.42.0 — Full 8+1 Pipeline Reference Example*
