---
name: muse-compiler
description: "多模型·多载体视频编译与交付控制台 — 当用户已有定稿分镜、首帧图或 Project State，需要直接编译为 Seedance / Google Flow·Veo / Kling / Wan / MiniMax / MAGI-2 / WorkBuddy 执行指令、交互交付控制台 HTML 与交接包时触发。可独立调用。"
version: 0.40.0
parent_skill: muse-video
license: MIT
platforms: [linux, macos, windows]
---

# Muse Compiler — 多模型·多载体编译与交付子技能

> **定位**：只读确定性编译与交付引擎。把已确认的分镜与资产注册表按 **「通用语义 IR × 7 模型方言 × 3 交付载体 × 多执行通道」** 编译为一键复制交付控制台与工程交接包；**绝不自动联网扣费、绝不篡改上游创意字段**。

## 输入与前置
- 包含确认分镜与顶层 `file_registry` 的 `project-state.json`（或用户提供的结构化分镜清单 + 本机素材路径）。

## 标准执行序列
1. **选定目标模型与交付载体**：
   - 读取 `references/compilers/INDEX.md` 与 `references/providers/INDEX.md`；
   - 确认两项：① 目标模型方言（`seedance` / `google-flow-veo` / `kling` / `alibaba-wan` / `minimax-hailuo` / `sand-magi2` / `generic-agent`）；② 交付载体（`api_bundle` / `studio_runbook` / `agent_handoff`）。
   - 按需运行 `python scripts/kb_search.py --domain capsules --phase 7.5 --model <compiler-id>` 加载对应模型实测硬规则（如 Flow 首帧互斥与光流锁死定律）。
2. **按需加载薄中枢 + 1 个方言 + 1 个载体**：
   - 仅加载 `references/model-compiler.md` + `references/compilers/<id>.md` + `references/channels/<channel>.md`（绝不同时加载全部适配器）。
3. **三层编译写入 `model_compilation`**：
   - Stage A：判定 `shot_intent`、`prompt_mode`（首帧已锁优先 `motion_first`）、`ordered_assets[]`、独立字幕 spec（绝不进视频 Prompt）与音频路线冲突检查；
   - Stage B：翻译目标方言、子模型路由、槽位裁剪与成本估算；
   - Stage C：生成 `execution` 载荷与本机路径映射。
4. **确定性干跑校验与交付导出**：
   - 必跑：`python scripts/validate_compilation.py --input <project-state.json>`；
   - 导出交互控制台：`python scripts/export_html.py --input <project-state.json> --compilation <exports/compilation-preview.html>`；
   - 导出交接包：`python scripts/export_handoff.py --input <project-state.json> --out-dir <exports/>`；
   - 如用户需命令行预检，提示手动运行 `python adapters/runner.py --input <project-state.json> --provider <id> --dry-run`（默认零费用，仅用户显式 `--execute` 才提交）。
