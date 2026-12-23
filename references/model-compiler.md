# Model Compiler（多模型·多载体编译器中枢）

> **角色**：读取 Project State 中所有创意角色的产出，按「**通用语义 IR → 模型方言适配器 → 交付载体发射器**」三层正交管线，编译为目标视频模型或执行工具的调用指令 / 操作卡 / Agent 任务书。
> **边界声明**：本编译器只产出**可一键复制或落盘的执行交付物**（CLI 命令、API JSON、Python SDK、Web 工作台操作卡、通用 Agent 任务书），**不执行网络请求、不修改上游数据、不代生成视频/音频**。
> **宪法位置**：`references/model-compiler.md` — 薄中枢；模型方言按需加载 `references/compilers/<id>.md`（`references/compilers/INDEX.md`）；载体按需加载 `references/channels/<channel>.md`；执行通道声明见 `references/providers/INDEX.md`（可选用户手动执行器见 `adapters/`，本编译器绝不自动调用）。
> **最后更新**：2026-12-23 | v0.38.0

---

## 边界声明

1. **只读消费者**：编译器读取 Project State 的上游字段（`script` / `cinematography` / `visual_dev` / `sound` / `storyboard` / `subtitles` / `audio_gen` / `file_registry`），绝不修改任何上游产出。
2. **不执行网络请求**：不自动调 API、不代上传文件。注册表双轨解析：优先读顶层 `file_registry`（权威源），回退 `model_compilation.file_registry`（旧路径兼容）。
3. **不替代创意判断**：只做格式转换、方言翻译与约束告警，不擅自改写 Writer 的剧情或 DP 的运镜选择。
4. **质量标记不阻塞（`INSUFFICIENT` 除外）**：`GOOD` / `DEGRADED` 正常产出并附警告；`INSUFFICIENT` 暂停等用户确认。

---

## 输入（从 Project State 读取的字段）

| 字段路径 | 用途 | 映射到 |
|---|---|---|
| `project.scene_type` / `aspect_ratio` / `language` | 策略选择与基础规格 | `slot_allocation` / 目标比例 |
| `director_notes.vision` / `has_characters` | 创意方向与分配策略 | `character_driven` vs `product_driven` vs `graphic_driven` |
| `script.scenes[]`（`location` / `action` / `dialogue` / `camera`） | 画面主体、动作、镜头与灯光 | 通用语义 IR + 镜头运动翻译表 |
| `visual_dev.palette[]` / `visual_cause` / `mood` / `style_direction` | 光影物理原因与整体美学 | Lighting + Style 语义段 |
| `visual_dev.characters[]` / `scene_composition[]` | 角色外观与空间布局 | Subject + Scene 语义段（遵守参考图不重述纪律） |
| `cinematography.camera_style` / `movement_language` | 全局摄影与运动偏好 | 运镜翻译消歧 |
| `sound.*` + `audio_gen.route` | 音频方向与路线（`native`/`external`/`mixed`/`none`） | 音频编译分支 + 目标模型原生音频冲突检查 |
| `storyboard[]` | 分镜面板（`panel_id` / `prompt` / `generated_url` / `refs_used`） | `first_frame_ref` 解析 + `shot_intent` 判定 |
| `subtitles[]` | 独立字幕层 | `model_compilation.subtitles[]` 烧录 spec（**绝不进 video prompt**） |
| 顶层 `file_registry` | 参考图/生成图/音轨注册表（含 `local_path` / `remote_refs` / `asset`） | `ordered_assets[]` + `multimodal_refs` + 本机绝对路径解析 |

---

## 三层正交编译管线

```text
Project State (Phase 1–7)
        │
        ▼
[Stage A · 通用语义 IR（模型无关，本文件定义）]
  1. 镜头意图判定（shot_intent）：first_frame_lock / subject_fidelity / multi_shot / free_generation
  2. 双模式 Prompt 语义抽取：
     - prompt_mode: "motion_first"（首帧已锁 → 聚焦运镜/速度/节奏/物理变化 + 锁定声明，避免重绘漂移）
     - prompt_mode: "full_visual" （无锁定首帧 → 完整六要素 + Narrative Anchor 情绪锚点）
  3. 资产优先级排座（ordered_assets[]）：canonical 优先、用户原照 > 生成图 + 防文字重述检查
  4. 字幕解耦 spec（subtitles[]）+ 音频路线核对（audio_gen.route）
  5. 跨镜衔接拓扑（shot_chain）：cut / first_last_bridge / video_ref / extend / jump_to / multi_shot_pack
        │
        ▼
[Stage B · 模型方言适配器（按需加载 1 个 references/compilers/<id>.md）]
  - 能力校验（时长/分辨率/比例/槽位上限/原生音频冲突）
  - Prompt 方言翻译（六段式 / MAGI-2 导演式 / Wan characterN / MiniMax [方括号] / Kling camera_control / Flow 英文叙事 / 通用运动版）
  - 槽位裁剪与溢出记录（slot_allocation.allocated + overflow）
  - 子模型路由（如 Wan I2V vs R2V、MiniMax I2V vs S2V、Flow Frames vs Ingredients）与成本估算
        │
        ▼
[Stage C · 交付载体发射器（按需加载 1 个 references/channels/<channel>.md）]
  - api_bundle     → CLI / REST JSON / Python SDK + 资产上传前置步骤（references/channels/api-bundle.md）
  - studio_runbook → Web 工作台一键复制操作卡（Google Flow 等，references/channels/studio-runbook.md）
  - agent_handoff  → 通用执行 Agent 分场任务书（WorkBuddy 等，自带本机绝对路径，references/channels/agent-handoff.md）
        │
        ▼
[Stage D · 确定性校验与导出]
  1. python scripts/validate_compilation.py --input <project-state.json>
  2. python scripts/export_html.py --input <project-state.json> --compilation <out.html>
  3. python scripts/export_handoff.py --input <project-state.json> --out-dir <exports/>
```

---

## 模型与载体选择（Phase 7 子步骤 6.5 前置执行）

> **铁律**：先定「目标模型」和「交付载体」，再进入 Phase 7.5 编译。完整已适配能力矩阵见 `references/compilers/INDEX.md`（由 `scripts/build_index.py` 自动维护）。

### 选择流程
1. **收集候选**：读取 `references/compilers/INDEX.md` 的已适配列表 + 用户明确指定的模型或执行工具（如 WorkBuddy / Google Flow）。
2. **询问规则**：
   - 展示 ≤4 个最贴合项目的组合推荐 + 「其他模型/工具」+ 「帮我推荐」；
   - 同时确认**交付载体**：API/CLI 工程包（`api_bundle`）、Web 工作台操作卡（`studio_runbook`）、还是通用 Agent 一键复制任务书（`agent_handoff`，如 WorkBuddy）。
3. **快速推荐路由**：
   - **强角色/产品一致 + 4K 精出 / 长镜多幕** → Seedance 2.0 / 2.5（`references/compilers/seedance.md`）
   - **长时长 4–30s 电影感 + 原生音频 + 兼容 Ark/原生 API** → Sand.ai MAGI-2（`references/compilers/sand-magi2.md`）
   - **精细 3D 运镜参数 / 多元素参考 / 4K HDR** → 可灵 Kling（`references/compilers/kling.md`）
   - **中文多镜序列 / 性价比 API / 首尾帧与 R2V 混用** → 阿里通义万相 Wan（`references/compilers/alibaba-wan.md`）
   - **明确方括号运镜控制 / 动态张力** → MiniMax 海螺（`references/compilers/minimax-hailuo.md`）
   - **浏览器时间轴精修（Ingredients + SceneBuilder）或 Gemini 生态** → Google Flow / Veo 3.1（`references/compilers/google-flow-veo.md`）
   - **交给 WorkBuddy / OpenClaw 等桌面通用 Agent 直接批跑** → 通用 Agent 交接包（`references/compilers/generic-agent.md` + `agent_handoff`）
4. **未适配模型处理**：由 **Agent**（非编译器）读取官方文档提炼「模型 ID / 接口与鉴权 / 多模态槽位 / 时长分辨率比例 / 原生音频与计费」→ 构建临时适配参数传入编译器，标 `_quality.overall = DEGRADED` + `adapter_status = "doc-inferred"`。
5. **多目标重编译**：同一份 Creative Package 如需输出多个目标（如一份给 WorkBuddy 试跑、一份给 MAGI-2 精出），可将历史目标存入 `model_compilation.compilations["<provider>__<channel>"]`，当前主字段始终保存最新激活目标。

---

## Stage A 通用编译规则（所有模型共享）

### 1. 镜头意图（`shot_intent`）与双模式 Prompt（`prompt_mode`）
- **`first_frame_lock` → 默认 `motion_first`**：该镜已生成并确认 `first_frame_p<panel_id>`，且核心诉求是保持构图/产品/画风 100% 从首帧平滑动起来。此时 Prompt **少写首帧已定死的外观**，专注写「运镜方式、速度曲线、画面节奏、物理变化、不改变主体/构图的锁定句」。
- **`subject_fidelity` → 默认 `full_visual`**：无锁定首帧，或主体动作幅度大、角度大变，需依赖多张角色/产品参考图重新构图。写入完整视觉要素，并严守 `references/reference-image-over-text.md`（不文字重述参考图已有面部/建筑细节）。
- **`multi_shot`**：仅当目标模型 `supports_multi_shot: true` 且用户选择多镜打包时启用，写入 `panel_ids[]` 并采用目标模型的时间戳分幕语法。
- **`free_generation`**：纯文生视频，走 `full_visual`。

### 2. Narrative Anchor 情绪锚点保留规则
Writer 的 `script.scenes[].action` 若含以下情绪锚点词，**必须**在编译后的 Prompt 中保留对应英文表现力，禁止抽象压缩掉悬念或停顿：
```text
情绪锚点词库：愣住 / 迟疑 / 猛然 / 缓缓 / 颤抖 / 凝视 / 屏息 / 倒退 / 冲 / 扑 / 僵 / 怔 / 呆
```
- ✅ `A man pushes open a door. He freezes, stunned.`
- ❌ `A man enters a room.`

### 3. 通用镜头运动术语翻译表（默认英文自然语言）
> 适用于采用自然语言运镜的模型（Seedance / MAGI-2 / Wan / Veo / Generic Agent）；MiniMax 使用专属方括号表，可灵可同步映射为 `camera_control` JSON（见各自适配器）。

| DP 术语 | 通用英文表达 | 备注 / 标志 |
|---|---|---|
| 推（推进） | `Dolly in toward subject, smooth forward movement` | `product-demo` 覆盖为 `Smooth zoom in on product`；`logo-animation` 为 `Elegant push-in toward logo center` |
| 拉（拉远） | `Dolly back, camera retreating from subject` | — |
| 摇（水平摇镜） | `Panning left` / `Panning right` | — |
| 移（横移） | `Lateral tracking shot, camera moving sideways` | — |
| 跟（跟拍） | `Following subject, steady tracking shot` | 受 `movement_language` 消歧（`dolly precision` / `handheld intimate` / `steadicam smooth`） |
| 升 / 降 | `Crane up, camera rising vertically` / `Crane down, camera descending vertically` | — |
| 仰拍 / 俯拍 | `Low angle shot, camera looking upward` / `High angle shot, camera looking downward` | — |
| 特写 / 中景 / 全景 | `Close-up shot`（`Extreme close-up`） / `Medium shot, waist-up framing` / `Wide establishing shot` | — |
| 固定 | `Static camera, locked off tripod` | Seedance 加 `--camera-fixed`；`logo-animation` 为 `Camera locked off, centered composition` |
| 手持 | `Handheld camera, subtle natural camera shake` | `handheld intimate` 强化为 `Natural handheld, documentary-style micro-jitter` |
| 环绕 | `Orbiting camera, circling around subject` | `product-demo` 覆盖为 `Product turntable rotation, camera orbiting slowly` |
| 急推 / 慢推 | `Snap zoom, rapid push-in` / `Slow creep zoom, barely perceptible forward motion` | — |
| 过肩 / POV / 鸟瞰 | `Over-the-shoulder shot` / `POV subjective camera, first person perspective` / `Bird's eye view, top-down aerial shot` | — |

未覆盖的术语 → 附加 `[TRANSLATION_AMBIGUITY]` 警告提醒用户审查。

### 4. 通用资产优先级排座（`ordered_assets[]`）
1. 角色/产品资产优先取 `file_registry[].asset.is_canonical == true`；角色资产**用户原照 > 生成图**（绝不以生成图顶替原照充当身份参考）。
2. 首帧构图锚始终解析 `first_frame_p<panel_id>`；尾帧对称解析 `last_frame_p<panel_id>`。
3. 先按通用策略（`character_driven` / `product_driven` / `graphic_driven`）排出完整优先级队列，再由目标模型适配器按其 `max_image_refs` 截断，溢出项记入 `slot_allocation.overflow`。
4. 每项写入 `ordered_assets[]` 时，同步记录 `priority`、`registry_key`、`role`、`model_slot`、`weight_hint`、`local_path`（导出脚本自动补全本机绝对路径 `abs_path`）。

### 5. 稀疏输入处理与质量标记
| 级别 | 条件 | 行为 |
|---|---|---|
| `GOOD` | 核心语义段齐备，≤1 个软警告 | 正常产出 |
| `DEGRADED` | 2 个以上软警告、使用默认值、采用未实测适配器或发生能力降级（如原生音频冲突/槽位截断） | 正常产出 + 警告列表（HTML 自动展开） |
| `INSUFFICIENT` | ≥3 个语义段缺失占位，或存在无法自动降级的硬冲突 | **暂停**，等用户确认后继续 |

### 6. 字幕合成 Spec（批次 F2）与音频编译（批次 F3）
- **字幕**：顶层 `subtitles[]` → 编译为 `model_compilation.subtitles[]`（按 `shots[].duration` 累计名义时间轴 `start_s`/`end_s`，附 `style_note`），**绝不写入视频 Prompt**，交由 HyperFrames / FFmpeg 后期烧录。
- **音频**：按 `audio_gen.route` 分支处理：
  - `native` → 检查目标适配器 `supports_native_audio`：为 `true` 则启用原生音频参数/提示词声景控制；为 `false` 则报 `DEGRADED` 警告并提示切 `external`（参考 `references/audio-gen-routing.md`）。
  - `external` / `mixed` → 明确关闭视频模型原生音频（或在提示词/任务书声明静音），并产出外部配乐/配音/音效指引与段落级对轨提示；音轨产物登记顶层 `file_registry`（`asset_type: "audio"`）。
  - `none` → 静音生成，跳过音轨指引。

---

## 干跑验证（确定性脚本优先）

编译完成后，必须先运行确定性校验脚本，再导出预览与交接包：

```bash
# 1. 确定性干跑校验（校验磁盘路径、模型能力硬约束、音频冲突、JSON 载荷与字幕挂载）
python scripts/validate_compilation.py --input <project-state.json>

# 2. 导出交互式编译控制台 HTML（带一键复制、本机绝对路径与进度勾选）
python scripts/export_html.py --input <project-state.json> --compilation <exports/compilation-preview.html>

# 3. 导出可复制 Markdown 任务包 / 操作卡 / API 脚本骨架
python scripts/export_handoff.py --input <project-state.json> --out-dir <exports/>

# 4. （可选，仅由用户在终端手动执行；默认 --dry-run 零费用预检）
python adapters/runner.py --input <project-state.json> --provider <provider-id> --dry-run
```

---

## 禁止事项

- ❌ 修改上游任何角色的产出字段
- ❌ 自动执行网络请求或调用付费生成 API（只产出文本/脚本/操作卡）
- ❌ 在 `prompt_trace` 中改写 `original` 原始文本
- ❌ 把字幕文案写进视频生成 Prompt
- ❌ 在没有用户确认的情况下跳过 `INSUFFICIENT` 镜头
- ❌ 引用 `file_registry` 中不存在的素材键，或在 Windows 下对 `arkcli` 生成 `--input @本地文件` 语法
- ❌ 手动编辑 `references/compilers/INDEX.md`（由 `scripts/build_index.py --write` 自动生成）

---

## 扩展指南（新增视频模型 = 1 文件）

1. 复制 `references/compilers/_TEMPLATE.md` 为 `references/compilers/<id>.md`；
2. 完整填写顶部 YAML Frontmatter（模型 ID、实测状态、能力边界、支持载体）与正文 6 节；
3. 运行 `python scripts/build_index.py --write --deps` 自动更新 `references/compilers/INDEX.md` 并校验无死链；
4. 用真实项目运行 `validate_compilation.py`、`export_html.py --compilation` 与 `export_handoff.py` 验证通过；单镜实测后将 `adapter_status` 从 `doc-inferred` 升级为 `measured`。
