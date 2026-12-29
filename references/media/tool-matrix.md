# 工具矩阵 — Tool Selection Matrix

> **定位**：帮助 Agent 和用户决定「这个项目/这个阶段用哪个工具？」。不是工具教程——是决策指南。
> **覆盖工具**：Seedance 2.0/2.5 / Sand.ai MAGI-2 / 可灵 Kling / 阿里通义万相 Wan / MiniMax 海螺 / Google Flow (Omni 1.2 Flash · Veo 3.1) / WorkBuddy 通用 Agent / Seedream 5.5 / Nano Banana / ComfyUI / HyperFrames / MiniMax Music / DoubaoVoice / Suno。
> 完整视频编译器能力矩阵见 `references/compilers/INDEX.md`；执行通道（官方直连 vs 聚合 API vs 自定义网关）见 `references/providers/INDEX.md`。
> **宪法约束**：Muse Video 不自动执行视频/音频渲染——只产出 Creative Package、调用指令与交付控制台。

---

## 工具能力总览

| 阶段 | 工具 | 能做 | 边界 / 注意 | 成本模式 |
|------|------|------|------------|---------|
| **视频生成** | **Seedance 2.0 / 2.5（火山方舟）** | 4K 10-bit 商业出片、4–30s 长镜多幕、强角色/产品锚定、原生音画同步、`draft_mode` 预演 | 支持 `arkcli`/SDK + `agent_handoff` | 按 token 计费 |
| **视频生成** | **Google Flow (Omni 1.2 Flash / Veo 3.1)** | 浏览器端 Ingredients(≤3)+Frames+SceneBuilder 导演精修、720p→1080p 重塑、原视频多轮局部编辑 | 纯 Web 沙盒（无直读本地路径）；首帧与参考图互斥 | Flow Credits / 按秒 |
| **视频生成** | **Sand.ai MAGI-2** | 4–30s 电影感 1080p 长镜、原生对白/声景同步、10 图 + 5 视频参考、原生/Ark 兼容双 API | 分辨率锁定 1080p | 按秒计费 |
| **视频生成** | **可灵 Kling（3.0 Omni / 4.0）** | 结构化 3D `camera_control`、多元素 Omni 参考、4K HDR、原生音频 | — | 按秒/档位付费 |
| **视频生成** | **阿里通义万相 Wan（2.6 / 2.7+）** | 中文语义强、I2V 首尾帧与 R2V `characterN` 自动分流、原生 Multi-Shot | 需公网/OSS URL | 按秒计费 |
| **视频生成** | **MiniMax 海螺（2.3 / H3 / S2V-01）** | 15 官方方括号运镜控制、强动态表现、人物主体一致（S2V-01） | 1080P 锁 6s；主力 I2V 需外部配音配乐 | 按次付费 |
| **Agent 批跑** | **WorkBuddy / OpenClaw 等通用 Agent** | 直接读本机硬盘按场批量出片，一键复制分场任务书（`agent_handoff`） | 底层路由较黑盒，靠有序参考图与运动优先词控稳 | 按宿主套餐 |
| **生图锚定** | **Nano Banana × Seedream 5.5** | Nano Banana 专攻商业人像三视图与无水印精准中文包装；Seedream 5.5 专攻 2.5K 多参考批量首帧（`--watermark=false`） | 详见 `references/image-gen-routing.md` | 按张计费 |
| **本地生图** | **ComfyUI（Flux / LoRA / ControlNet）** | 静帧生图、定制 LoRA 一致性、深度/线稿精确构图控制、开源视频工作流 | 节点学习曲线陡，需本地 GPU | 本地免费 |
| **合成精剪** | **HyperFrames / DaVinci / 剪映 / FFmpeg** | 字幕烧录、动态图形合成、音频混音对轨、多镜裁切精剪与统一调色（LUT） | 合成与剪辑器，不负责 AI 画面生成 | 本地免费 |
| **音乐配音** | **MiniMax Music / DoubaoVoice / Suno** | 风格化配乐生成、词级时间戳配音（`seed-audio-1.0`）、原生音频补全 | 商用前须核验授权条款，见 `references/audio-gen-routing.md` | 按量/订阅 |

---

## 决策树：从 Creative Package 到下游工具

```text
我的 Creative Package 中有 [X]，该用什么工具？

1. 角色三视图 / 产品包装锚定图（Phase 3.5）
   ├─ 含中文文字/品牌包装、追求零水印写实 → Google Nano Banana
   ├─ 电影级流体/复杂 VFX 氛围、批量多参考 → Seedream 5.5（--watermark=false）
   └─ 零预算本地/长期 IP 需练 LoRA → ComfyUI (Flux + LoRA)

2. 分镜首帧图批量生成（Phase 6）
   ├─ 云端批量多参考图注入（首选） → Seedream 5.5（ref:file:// 混编）
   └─ 本地可控构图/姿态 → ComfyUI (Flux + ControlNet/IP-Adapter)

3. 动态视频生成（Phase 7.5）
   ├─ 强角色/产品一致 + 4K 商业精出 → Seedance 2.0 / 2.5
   ├─ 浏览器可视化精修 + 原视频局部改道具/去水印 → Google Flow (Omni 1.2 Flash / Veo 3.1)
   ├─ 精确 3D 参数化运镜 + 多主体交互 → 可灵 Kling 3.0 Omni / 4.0
   ├─ 4–30s 长镜电影感 + 原生对白/声景 → Sand.ai MAGI-2
   ├─ 中文多镜叙事 / 高性价比 API → 阿里通义万相 Wan 2.6 / 2.7+
   ├─ 强动态张力 + 方括号运镜语法 → MiniMax 海螺
   ├─ 跨模型单 Key 试镜与压测 → 通过 QA 验收的聚合通道（见 references/providers/INDEX.md）
   └─ 桌面 Agent 自动读盘批跑 → WorkBuddy（agent_handoff）

4. 剪辑拼接 + 字幕烧录 + 调色统一
   ├─ 代码化动效/片头字幕/数据可视化 → HyperFrames
   └─ 实拍感商业片精剪/调色/多轨混音 → DaVinci Resolve / 剪映 / FFmpeg

5. 配乐 / 配音 / 音效
   ├─ 快速低成本且模型支持原生音画 → 视频模型原生（mixed 路线可关 BGM 留 Foley）
   └─ 商业定制音乐与精准口播 → MiniMax Music / Suno + DoubaoVoice (seed-audio-1.0) + 音效库
```

---

## 各场景类型推荐工具链

| 场景类型 | 锚点与分镜首帧 | 视频片段 | 合成 / 字幕 / 剪辑 | 音频路线 |
|---------|---------------|---------|-------------------|---------|
| **棚拍广告 / 品牌美学片** | Nano Banana（人/瓶三视图）+ Seedream 5.5（批量首帧） | Seedance 2.5 / Google Flow / Kling Omni | DaVinci / 剪映 + HyperFrames | `mixed`（原生环境/Foley + 外部精配 BGM） |
| **产品演示** | Nano Banana（中文包装/屏幕）+ Seedream 5.5 | Seedance 2.0/2.5 / Kling（3D 环绕） | HyperFrames（UI 标注+动效） | `external`（配音 + 机械/UI 拟音） |
| **LOGO 演绎** | Seedream 5.5 / Flux 概念帧 | HyperFrames（代码动效）/ Seedance / Kling | HyperFrames | `external`（材质同步 Design SFX） |
| **科幻设定** | Seedream 5.5 / ComfyUI Flux | MAGI-2（长镜）/ Seedance 2.5 / Veo 3.1 | DaVinci（统一 LUT）+ HyperFrames | `native` 或 `mixed`（工业环境音优先） |

---

## 实战切换与修复信号

| 场景信号 | 根因判断 | 推荐切换 / 处理动作 |
|---------|---------|-------------------|
| 生图出现 2D 动画/手绘漂移 | 提示词混入 `concept art / Miyazaki` 等风格词 | 清理风格词并强调实拍机身/物理光因（见 `CAP-006`） |
| 首帧好看但视频轨迹分裂/脱轨 | 静态图存在拓扑死胡同或滑道断层 | 回退 Phase 6 重做首帧并清理污染参考图（见 `CAP-001/002/003`） |
| Flow 成片仅局部道具/水印有瑕疵 | 整体光流与表演已达标 | 使用 Flow 原视频编辑极简指令 + `Keep everything else the same.`（见 `CAP-004`） |
| Flow 成片仅尾部 1 秒飞行轨迹跑偏 | 原视频编辑受光流锁死，改不动轨迹 | 零成本方案：直接 1080p 下载并在剪辑期裁切尾部 1 秒（见 `CAP-004`） |
| 需横向盲测 3–4 个视频模型选最佳 | 逐家开号切 Key 成本高 | 在交付控制台切换至已实测聚合通道统一试跑（见 `references/providers/INDEX.md`） |

---

## Creative Package → 工具输入映射

| Creative Package 字段 | 下游消费方 | 映射方式 |
|----------------------|----------|---------|
| `file_registry`（`asset.is_canonical`） | 生图与视频模型 | 作为角色/产品锚点与首帧路径，遵循参考图不重述纪律 |
| `storyboard[].prompt` | Seedream 5.5 / Nano Banana / Flux | 生成 2K 首帧底图并登记为 `first_frame_p<N>` |
| `visual_dev.palette[]` + `visual_cause` | 生图提示词 / DaVinci LUT / HyperFrames CSS | 锁定物理光因与全局色温基准 |
| `model_compilation.shots[]` | 7 大视频模型 / 交互控制台 / `adapters/runner.py` | 按目标方言与载体一键复制或 `--dry-run` 预检执行 |
| `model_compilation.subtitles[]` | HyperFrames / 剪映 / FFmpeg | 独立字幕烧录 spec（绝不混入视频 Prompt） |
| `sound.*` + `audio_gen.*` | MiniMax Music / Suno / DoubaoVoice / 音效库 | 音乐风格 Prompt、旁白参数与分段对轨指引 |

---

## Agent 注入 Prompt 段落

```text
当用户需要选择下游工具时：

1. 优先读取 `references/compilers/INDEX.md` 与 `references/providers/INDEX.md` 获取最新实测状态
2. 按「生图锚定 → 视频生成 → 剪辑合成 → 音频」四环节用决策树匹配工具链
3. 至少给出「性价比试跑方案」与「商业精出方案」两个选项，不替用户决定预算
4. 如涉及已知高频坑点，顺手运行 `python scripts/kb_search.py --domain capsules --model <id>` 提示风险
```
