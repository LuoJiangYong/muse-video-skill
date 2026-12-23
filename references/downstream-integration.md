# 下游工具对接 — Downstream Integration

> **定位**：Muse Video 产出 Creative Package 后的下游工具路径。列出可选对接方案及选择指南。
> **更新纪律**：新增下游工具时更新此文件，保持工具列表与实际配置一致。

---

## 合成渲染

| 工具 | 类型 | 适用场景 | 前置条件 |
|------|------|---------|---------|
| **HyperFrames** | HTML 视频合成 | 场景动画、字幕、转场、配乐、渲染 MP4 | `npx hyperframes` 已安装 |
| **FFmpeg** | 命令行合成 | 简单拼接、字幕烧录、手动后期 | `ffmpeg` binary（几乎总是可用） |
| 手动制作 | — | 用导出的 HTML/Excel 作为拍摄参考 | 无 |

## AI 视频生成

> 完整模型方言矩阵见 `references/compilers/INDEX.md`；执行通道（官方直连 / 已实测聚合与算力平台 / 自定义网关）矩阵见 `references/providers/INDEX.md`。

### 执行通道选型对比（官方直连 vs 聚合 API / 算力平台）

| 执行通道 | 适用场景 | 接入方式 | 核心特点 |
|---|---|---|---|
| **官方直连（`official` · 默认一等通道）** | 商业精出、企业合规、需原生最新参数 | 各厂商原生 API Key / CLI / Web | 零中间跳、参数完整、账单直连 |
| **统一 API 聚合 / Remote MCP** | 单一 Key 试跑多模型、Agent 直连调用 | `MUSE_<PROVIDER>_API_KEY` 或 Remote MCP | 免多平台开号、跨模型对比快（上架前须过 `docs/PROVIDER_QA_BENCHMARK.md`） |
| **AI 算力 / 兼容中转** | 批量草稿试片、预算弹性调配 | 兼容 OpenAI / 视频异步 REST | 统一协议、支持阶梯计费（上架前须过 QA 实测） |
| **自定义兼容网关（`custom-openai`）** | 自建代理、私有部署、任意兼容网关 | `MUSE_BASE_URL` + `MUSE_API_KEY` | 开源内置范本 `adapters/providers/custom_openai.py`，默认 `--dry-run` |
| **Web 工作台 / 通用 Agent / 本地开源** | 可视化精调 / 桌面 Agent / 零云费用 | 操作卡 / 分场任务书 / ComfyUI | 零代码或全本地可控 |

### 已适配视频模型方言

| 工具 / 模型族 | 交付载体 | 适用场景 | 前置条件 |
|---|---|---|---|
| **火山方舟 Seedance 2.0 / 2.5** | `api_bundle`（`arkcli` / Ark SDK） | 强角色/产品一致性、4K 10-bit 精出、4–30s 长镜多幕、原生音画同步 | `npm i -g @volcengine/ark-cli` + API key |
| **Sand.ai MAGI-2** | `api_bundle`（原生 REST + Ark 兼容端点） | 4–30s 电影感 1080p 长镜、原生对白/声景控制、最多 10 图 + 5 视频参考 | `SAND_API_KEY`（`platform.sand.ai`） |
| **可灵 Kling（2.5 / 3.0 Omni / 4.0）** | `api_bundle` / `studio_runbook` | 精细 3D 参数化 `camera_control`、多元素 Omni 参考、4K HDR 商业片 | Kling API key 或网页端账号 |
| **阿里通义万相 Wan（2.6 / 2.7+）** | `api_bundle`（DashScope 异步 REST） | 中文语义理解、I2V 首尾帧与 R2V `characterN` 自动分流、原生 Multi-Shot | DashScope API key + OSS 公网 URL |
| **MiniMax 海螺（2.3 / H3 / S2V-01）** | `api_bundle` / `studio_runbook` | 15 官方方括号运镜精确控制、强动态表现、人物主体一致（S2V-01） | MiniMax API key 或网页端账号 |
| **Google Flow / Veo 3.1** | `studio_runbook`（Flow Web 操作卡） / `api_bundle`（`google-genai` SDK） | 浏览器端 Ingredients（≤3）+ Frames + SceneBuilder 精修，或 Veo 3.1 API 批跑 | Google AI / Flow 账号或 Gemini/Vertex API key |
| **通用执行 Agent（WorkBuddy 等）** | `agent_handoff`（一键复制分场任务书） | 带本地硬盘权限的桌面 Agent 按场自动批跑，自带本机素材绝对路径与落盘命名 | WorkBuddy / OpenClaw 等已配置 |
| **ComfyUI** | 本地/云端工作流 | 开源视频模型（Wan / Hunyuan）本地精细节点控制 | GPU ≥6GB 或 Comfy Cloud |

> **火山方舟专题指南**：`references/volcano-engine-integration.md`；**通用编译与载体规范**：`references/model-compiler.md`。

## AI 图片生成

| 工具 | 类型 | 适用场景 | 前置条件 |
|------|------|---------|---------|
| **ComfyUI** | 本地/云端 | 分镜图、moodboard、角色概念图 | GPU ≥6GB |
| **FAL.ai / image_gen** | 云端 API | 快速出图（FLUX 等） | API key |
| **火山引擎 Seedream** | 云端 CLI | 高质量角色图/场景图 | `arkcli` + API key |

> **生图模型路由**：模型选择 / 参考图注入 / 适配参数，见 `references/image-gen-routing.md`。

## 音频

| 工具 | 类型 | 适用场景 | 前置条件 |
|------|------|---------|---------|
| **HyperFrames Media** | 本地 | Kokoro TTS（54 种声音）+ Whisper 字幕 | HyperFrames 已安装 |
| **Suno AI** | 云端 API | AI 音乐生成 | Suno 账号 |
| **HeartMuLa** | 本地 | 开源音乐生成 | GPU ≥8GB |
| 免版税素材 | 免费 | archive.org / Free Music Assembly | 无 |
| **MiniMax Music 3.0** | 云端 API / 开源 | 音乐生成（**首批适配**·📄 文档已核实；⚠️ API 自 2026-08-20 不对新用户开放——替代：MiniMax Audio / 开源模型自部署） | 账号核验 / ModelScope·HF |
| **火山方舟·豆包语音**（配音规划） | 云端 API | 音频生成 / TTS（`seed-audio-1.0`·📄 文档已核实；专项待开） | X-Api-Key（新版控制台） |

> **音频路由**：路线选择（R1 原生 / R2 外部 / R4 混合 / R3 无）与模型适配，见 `references/audio-gen-routing.md`（批次 F3）；对轨纪律：按实际视频时长裁切 / loop，**不承诺帧级同步**。

## 封面设计

| 工具 | 类型 | 适用场景 | 前置条件 |
|------|------|---------|---------|
| **cover-design-guide** | HTML 模板 | 视频号 3:4 + 小红书 4:3 封面 | 见 `references/cover-design-guide.md` |

> **触发时机**：Phase 7 确认分镜后（步骤 7 导出交付物）。所有封面数据（标题/标签/配色/配图）在 Phase 7 确认时已就绪，无需等待 Phase 7.5 编译。封面为本地 HTML 渲染，零费用。

---

## 选择指南

1. **有精细分镜 + 需要程序化批跑** → 选 `api_bundle`：强角色/4K 选 **Seedance 2.5**；4–30s 电影感原声选 **MAGI-2**；3D 参数运镜选 **可灵 Kling**；中文多镜/性价比选 **阿里 Wan**；方括号精确运镜选 **MiniMax 海螺**
2. **偏好浏览器可视化精调时间轴** → 选 `studio_runbook`：**Google Flow**（Ingredients + Frames + SceneBuilder 操作卡）或可灵/即梦网页端
3. **交给 WorkBuddy 等桌面通用 Agent 批跑** → 选 `agent_handoff`：一键复制含本机绝对路径的分场任务书
4. **本地优先 / 零成本** → ComfyUI（需 GPU）或 HyperFrames + 免版税素材 + 本地 TTS
