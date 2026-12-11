# 模型编译器索引 — Compilers Index

> 本文件由 `scripts/build_index.py --write` 从 `references/compilers/<id>.md` 的 YAML Frontmatter 自动生成。
> **禁止手动编辑**——新增模型适配只需复制 `references/compilers/_TEMPLATE.md` 并重新运行 `build_index.py --write`。

---

## 一、已适配模型方言矩阵

| ID | 模型族 | 代表模型 ID | 状态 | 默认载体 | Prompt 方言 | 时长 | 图槽上限 | 原生音频 | 多镜 | 适用场景 | 适配文件 |
|------|------|------|------|------|------|------|------|------|------|------|------|
| `generic-agent` | 通用执行 Agent（WorkBuddy / OpenClaw 等） | `workbuddy-generic`, `generic-video-agent` | ✅ 实测 | `agent_handoff` | 运动优先 / 通用结构化 | 3–30s | 5 | ✅ | — | 交给 WorkBuddy 等本地通用 Agent 按场批量执行，自动适配首帧/多参考双通道 | `references/compilers/generic-agent.md` |
| `google-flow-veo` | Google Flow (Omni 1.2 Flash / Veo 3.1)（双轨：工作台操作卡 + API） | `google-flow-omni1.2-flash`, `google-flow-veo3.1` (+3) | ✅ 实测 | `studio_runbook` | Flow / Veo 电影导演式英文叙事 | 4s/6s/8s | 3 | ✅ | — | 电影级光影质感、浏览器端批量入库 + 首帧锁定/参考图兜底 + SceneBuilder 导演精修，或 Gemini/Vertex Veo 3.1 API 批跑 | `references/compilers/google-flow-veo.md` |
| `seedance` | Seedance 2.0 / 2.5（火山方舟） | `doubao-seedance-2-0-260128`, `doubao-seedance-2.5` (+1) | ✅ 实测 | `api_bundle` | 六段式 / 多幕叙事 | 4–30s | 30 | ✅ | ✅ | 强角色/产品一致性、原生音画同步、4K 精出与长镜多幕叙事 | `references/compilers/seedance.md` |
| `alibaba-wan` | 阿里通义万相 Wan（2.6 / 2.7+ · DashScope） | `wan2.7-i2v`, `wan2.7-r2v` (+3) | 📄 文档核实 | `api_bundle` | Wan I2V/R2V 子路由 + characterN 位置标签 / Multi-Shot | 5–15s | 5 | ✅ | ✅ | 中文语义理解、I2V 首尾帧与 R2V 角色参考灵活分流、原生多镜（Multi-Shot）与高性价比 API | `references/compilers/alibaba-wan.md` |
| `h3-omni` | H3-Omni 本机产线（MiniMaxH3ReferenceToVideo + AddGuide · ComfyUI 8188 · DenseMetal 定版） | `MiniMaxH3ReferenceToVideo`, `MiniMaxH3Omni` | 📄 文档核实 | `api_bundle` | H3 官方六段结构 + 四类标签（<Subject>/<Picture>/<Video>/<Audio>）+ 任务前缀 [reference generation] | 4–15.083s | 10 | ✅ | — | 本机零成本多参考角色一致性、首帧锚锁构图、原生音频台词镜（<d>[Chinese]</d>）、拆子镜批量抽卡 | `references/compilers/h3-omni.md` |
| `kling` | 可灵 Kling（2.5 / 3.0 / Omni / 4.0） | `kling-v3-omni`, `kling-v3` (+2) | 📄 文档核实 | `api_bundle` | 电影叙事 + 结构化 camera_control + 负向约束 | 5–30s | 10 | ✅ | ✅ | 精确 3D 参数化运镜、多主体元素参考（Omni）、高质量人物动态与 4K HDR 商业片 | `references/compilers/kling.md` |
| `minimax-hailuo` | MiniMax 海螺（Hailuo 2.3 / H3 / S2V-01） | `MiniMax-Hailuo-2.3`, `MiniMax-Hailuo-2.3-Fast` (+3) | 📄 文档核实 | `api_bundle` | MiniMax 15 方括号运镜指令（[Push in] 等） | 6s/10s | 2 | ❌ | — | 强动作张力、精确方括号语法运镜控制、首尾帧过渡与人物主体一致（S2V-01） | `references/compilers/minimax-hailuo.md` |
| `sand-magi2` | Sand.ai MAGI-2 | `magi-2`, `sand-ai/magi-2/image-to-video` (+1) | 📄 文档核实 | `api_bundle` | MAGI-2 导演式六要素（含原声指示） | 4–30s | 10 | ✅ | ✅ | 4–30s 电影感长镜、原生对白/声景同步、支持原生与 Ark 兼容双 API 接入 | `references/compilers/sand-magi2.md` |

---

## 二、正交交付载体（Delivery Channels）

| 载体 ID | 定位 | 适用执行方式 | 规范文件 |
|------|------|------|------|
| `api_bundle` | CLI / REST / SDK 工程包 | 程序化批跑（Seedance / MAGI-2 / Kling / Wan / MiniMax / Veo API） | `references/channels/api-bundle.md` |
| `studio_runbook` | Web 创作台操作卡 | 浏览器点选工作台（Google Flow / 即梦 Web / 可灵 Web / 海螺 Web） | `references/channels/studio-runbook.md` |
| `agent_handoff` | 通用执行 Agent 交接包 | WorkBuddy / OpenClaw / Claude Code 等带本地硬盘读写能力的 Agent | `references/channels/agent-handoff.md` |

---

## 三、确定性校验与导出命令

```bash
python scripts/validate_compilation.py --input <project-state.json>
python scripts/export_html.py --input <project-state.json> --compilation <exports/compilation-preview.html>
python scripts/export_handoff.py --input <project-state.json> --out-dir <exports/>
```

---

*自动生成于 2026-12-11 | build_index.py v0.2.0 | 编译器适配器总数：8*
