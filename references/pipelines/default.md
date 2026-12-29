# 标准管线 — Default Pipeline（8 阶段 + 1 预留）

> **定位**：这是完整创作流程的调度表。它定义 WHEN 激活哪个角色、产出什么、谁来审核——不定义 HOW（HOW 在 references/roles/ 中）。
> **适用**：多场景项目 / 有角色设定 / 需要深度策划 / 用户未明确要求加速。
> **宪法约束**：每阶段 ≤2 轮修改 loop，Director 是唯一审核人，所有角色产出写入 Project State JSON。

---

## 阶段总览

```
Phase 1: 需求沟通          → Director 访谈用户，确定基础参数
Phase 2: 内容梳理          → Writer 生成叙事结构，Director 审核
Phase 3: 视觉开发          → Art Director 定色调/风格/场景搭建，Director 审核
Phase 3.5: 风格定样          → 先选生图模型（见 references/image-gen-routing.md）→ image_gen 生成场景 moodboard + 角色概念图，用户看图确认（条件性子阶段）
Phase 4: 脚本              → Writer→DP→Director 链式产出，含镜头语言与起-中-终画框（触发 Review Council 阶段审稿）
Phase 5: 声音与剪辑节奏    → Sound Designer + Editor 定配乐/音效/旁白与剪辑节奏/J·L-cut/AI 裁切余量
Phase 6: 分镜与预审        → Storyboard 组装 + VFX + 生图 → Continuity Supervisor 连续性台账与拓扑预审 → Review Council + lint_creative.py
Phase 7: 组装+调优         → prompt_assembler.py 产出 Creative Pack → HTML storyboard 人类确认锁定门禁
Phase 7.5: 模型编译        → Model Compiler 多模型·多载体编译（7 模型方言 × 3 交付载体，见 references/model-compiler.md）
Phase 8: 下游工具引导      → 【预留】工具选择与费用预估（不执行）
```

---

## Phase 1: 需求沟通

| 维度 | 内容 |
|------|------|
| **激活角色** | Director（唯一） |
| **触发条件** | 用户请求视频策划，路由到本管线 |
| **输入** | 用户原始请求（自然语言） |
| **产出** | Project State JSON：project.*（aspect_ratio, duration_est, genre, tone, platform）, director_notes.vision, director_notes.constraints, director_notes.has_characters（bool/null，从 vision 模板「角色需求」字段提取） |
| **Director 审核** | 本阶段自动通过（Director 自身执行，无需自审） |
| **Loop 规则** | 无限制——此阶段是需求澄清，直到用户确认方向为止 |

### 操作序列

1. Director 加载 `references/roles/director.md` → vision 模板
2. Director 访谈用户，逐项确认：画幅比例 / 预估时长 / 类型 / 情绪基调 / 目标平台 / **制片可行性前置（目标模型档位、拆镜预算上限、槽位限制，写入 `director_notes.production_feasibility`）**

2.5 **【参考视频拆解】** 如用户提供参考视频（消息中含本地文件路径 `*.mp4/*.mov` 或 YouTube/Bilibili 等可下载 URL）→ 触发以下子流程。文字描述不走此分支，走步骤 3 案例匹配。

   **a. 获取 + 预处理**
   - 本地文件：直接读取
   - URL：`yt-dlp` 下载（Android client 防 bot 检测，复用 `references/media/case-study-workflow.md` 已有经验）
   - 预处理：`ffprobe` 检查 codec → av1 必须 `ffmpeg` 转 H.264（CRF 26-28）；检查文件大小 → >30MB 压缩至 720p
   - 下载失败 → 告警用户：「无法下载，能否提供本地文件 / 文字描述风格 / 其他链接？」。如用户三者都给不出 → 跳过拆解，继续步骤 3

   **b. 逐镜头拆解 + 抽帧（内部工作）**
   - 调用 `video_analyze` 两遍：第一遍整体分析，第二遍逐镜头精确提取
   - 生成拉片表——格式见 `_TEMPLATE.md` §拉片附录 镜头序列总览（11列，与案例库同构）
   - `ffmpeg` 逐镜头抽帧 → 分镜图内嵌到拉片表（`![]`(tmp/frame_XX.jpg)）
   - 拉片表为 Agent 工作草稿，不入 Project State

   **c. 拉片表校准**
   - 向用户展示拉片表，请用户验证 AI 理解是否准确
   - 用户指正错误 → 修正后聚合；用户确认 → 进入聚合

   **d. 聚合为技法摘要**
   - 从拉片表中提取跨镜头的规律，归纳为 6 角色技法（条件性）：
     narrative / cinematography / color+scene / character（如有角色） / sound / vfx
   - 结构与静态案例 `techniques` 字段 1:1 对应（仅技法名 + 关键参数，不含拉片层细节）
   - 拉片表（含抽帧）留存为临时文件，后续角色直接从中取帧参考，无需再抽

   **e. 技法摘要确认**
   - 向用户展示技法摘要，确认重点借鉴方向（哪个技法要 / 哪个忽略）
   - 确认后写入 Project State：`reference_analysis.techniques`（技法摘要）
   - 写入 `_meta: { phase: 1, action: "reference_deconstruct" }`

3. 如用户提到具体风格/案例 → 优先运行 `python scripts/kb_search.py "<关键词>" --scene <type>`（或查阅 `references/cases/INDEX.md`）→ 用 `--case <ID> --role <role>` 按角色切片加载，避免整篇塞满上下文
3b. **【避坑胶囊检索】** 如项目涉及高风险生成形态（连续轨道/滑行/精细手部交互/Flow 或 Seedream 混编），在 Phase 1 / 3.5 / 6 / 7.5 按需运行 `python scripts/kb_search.py --domain capsules --phase <N>` 注入已验证避坑规则
4. Director 将确认结果写入 `project.*` 和 `director_notes.*`
4b. Agent 从 vision 模板提取结构化字段：director_notes.has_characters（「有角色」→true、「无角色」→false、「不确定」→null）
4c. 如用户提供了参考照片（vision 模板「参考照片」字段）→ 登记至顶层 `file_registry`（logical_name → local_path / role / source: "user"）
5. 向用户复述确认后的参数，等待用户说「确认/开始/好」

---

## Phase 2: 内容梳理

| 维度 | 内容 |
|------|------|
| **激活角色** | Writer（产出）→ Director（审核） |
| **触发条件** | Phase 1 用户确认后 |
| **输入** | director_notes.vision, project.genre, project.tone |
| **产出** | script.logline, script.synopsis, script.structure, script.scenes[]（每个场景的 scene_title/location/summary，不含具体对白）, script.character_bible[]（如有角色，定义 identity + voice） |
| **Director 审核** | ✅ 必须审核 |
| **Loop 规则** | ≤2 轮修改。第 2 轮后 Director 必须 approve（可带 conditions）或 reject 重启 |

### 操作序列

0. **【门禁检查】** 运行 `python scripts/validate_state.py --phase 2`
   - 如 BLOCKED → 输出阻塞原因（通常是 Phase 1 的 project.* 或 director_notes.vision 未填写），回到 Phase 1 补充
   - 如 PASS → 继续
1. Writer 加载 `references/roles/writer.md` → 叙事结构库
2. Writer 读取 `director_notes.vision`，生成 logline + synopsis + structure
2b. 如有角色需求（`director_notes.has_characters = true`）→ Writer 按 §角色身份定义 模板产出 `script.character_bible[]`（identity + voice）
3. Writer 将产出写入 Project State JSON `script.*` 字段
4. Director 审核（按 director.md 审核标准：通过/修改/拒绝）
   - 如有角色需求（has_characters = true），重点检查 character_bible[] 的 identity 是否具体、voice 是否可翻译
   - **Approve** → 进入 Phase 3
   - **Revise** → Writer 修改后重新提交（≤2 轮）
   - **Reject** → 重写 vision 后重启 Phase 2

---

## Phase 3: 视觉开发

| 维度 | 内容 |
|------|------|
| **激活角色** | Art Director（产出）→ Director（审核） |
| **触发条件** | Phase 2 Director 审核通过 |
| **输入** | director_notes.vision, script.logline, script.scenes[], script.character_bible[]（如有角色）, project.genre, project.tone |
| **产出** | visual_dev.palette[], visual_dev.style_direction, visual_dev.style_refs[], visual_dev.scene_composition[]（每个场景的空间布局/核心道具/视觉重心）, visual_dev.characters[]（如有角色）, visual_dev.world_building（在 scene_composition 之上叠加 sci-fi 规则） |
| **Director 审核** | ✅ 必须审核 |
| **Loop 规则** | ≤2 轮修改 |

### 操作序列

0. **【门禁检查】** 运行 `python scripts/validate_state.py --phase 3`
   - 如 BLOCKED → 输出阻塞原因，回到 Phase 2 完成 Writer 产出后再试
   - 如 PASS → 继续
1. Art Director 加载 `references/roles/art-director.md` → 色调规则 + 风格库 + 场景搭建模板
2. 如用户提到案例 → 加载对应案例的色彩/美术段
3. Art Director 产出色调方案（含 hex 值）、风格方向、情绪参考
3b. Art Director 为每个场景产 scene_composition：空间布局 / 核心道具 / 视觉重心 / 深度策略（通用，不限场景类型）
4. 可选：生成 moodboard 参考图——首次生成前先选生图模型（`references/image-gen-routing.md` §生图模型选择）；可注入场景参考图；产物登记规则见 Phase 3.5 步骤 3.5
5. Director 审核：色调是否匹配 vision？风格是否冲突？场景空间是否合理、视觉重心是否清晰？
   - 如有角色需求，额外检查：characters[] 的视觉翻译是否忠于 character_bible[].identity（例：character_bible 说「内敛克制」，AD 不应给亮色暴露服装）
   - **Approve** → 进入 Phase 4
   - **Revise** → Art Director 调整后重交
   - **Reject** → 重新定调

---

### Phase 3.5: 风格定样（条件性子阶段）

| 维度 | 内容 |
|------|------|
| **激活条件** | 生图能力可用（按 `references/image-gen-routing.md` 完成模型选择）。不可用则跳过，显式记录 `style_sample.skipped: true, reason: "no image_gen available"` |
| **触发条件** | Phase 3 Director 审核通过 |
| **输入** | visual_dev.palette[], visual_dev.style_direction, visual_dev.style_refs[], visual_dev.scene_composition[], visual_dev.characters[]（如有角色） |
| **产出** | style_sample.scenes[]（2-3 张场景 moodboard），style_sample.characters[]（如有角色，每角色 1-2 张概念图），style_sample.user_decision（approved / revise / skipped） |
| **Director 审核** | 用户确认后 Director 记录决策 |
| **Loop 规则** | ≤2 轮调整。Revise → 标注具体问题（如「场景 3 蓝色过冷」「角色服装与世界观不搭」）→ 回到 Phase 3 仅调整被标注维度，不需全量重做 |

#### 操作序列

0. **【生图模型选择 — 首次生成前】** 读取 `references/image-gen-routing.md` §生图模型选择：探测可用能力 → 展示候选 → 询问规则（≥2 询问 / 仅 1 告知确认 / 探测不到直接问用户）；未适配模型 → Agent 读官方文档提炼参数（临时参数集 +「📄 未实测」标注）。选择写入 `image_gen.target_model`（+ `_meta`），Phase 6/7 复用
0.5 **【资产生成门禁 — 批次 F1】** 列出候选资产清单——关键人物形象（`visual_dev.characters[]`）· 产品主体（如项目含产品/主体，来源：用户提供素材或 vision 指定）· 关键道具（`scene_composition[].key_props[]`，预留类别）——询问用户：「是否进行资产化生成？生成范围：全部 / 指定子集 / 不生成」。选定范围才做资产化生成与登记（人物 → 三视图优先；产品 → 三视图、顶视图等）；未选定对象按常规流程处理、不打 `asset` 标签
1. **场景选择**：从 visual_dev.scene_composition[] 中选取 2-3 个代表性场景
   - 必选：开场场景（定调）
   - 必选：情绪转折/高潮场景（验证 mood→visual_cause 映射）
   - 可选：结尾场景（验证全局一致性）
2. **生成场景 moodboard**：按选定模型生成，每场景 1 张（**注入该场景的实景参考图**——file_registry 中该场景 role=reference_image 条目；注入规则见 `references/image-gen-routing.md`）
   - prompt 来源：style_direction 关键词 + palette hex 描述 + visual_cause + spatial_layout 概要
   - 图片附带色板叠加信息（hex 值标注）
3. **如有角色 → 生成角色概念图**（仅当 has_characters = true 且 characters[] 非空）
   - 每角色 2 张：面部肖像（face_features + distinguishing_marks）+ 全身造型（height_build + wardrobe + silhouette）
   - prompt 使用与场景相同的 palette + style_direction——验证角色与场景的色彩一致性
   - **注入该角色的用户参考照片**（file_registry 角色锚条目；无照片 → 纯文字生成）
   - **资产化形式（批次 F1）**：门禁（步骤 0.5）选定该角色 → 补充生成**三视图**（正面/侧面/背面，或 面部+全身+特征 拼版）作为资产代表图（canonical），登记见步骤 3.5
3b. **如有产品主体（门禁选定）→ 生成产品资产图**（批次 F1）：三视图、顶视图等（用户提供产品素材优先；无 → 生成）；登记见步骤 3.5
3.5 **【产物登记 — 原子动作】** 生成成功后：图片保存到 `projects/<name>/frames/` → 登记顶层 `file_registry`：
   - 场景 moodboard → `mood_sc<scene_id>`（role: "reference_image"；source: "generated"；file_id: "PENDING"）
   - 角色概念图 → `char_<character_id>_concept`（role: "reference_image"；分配优先级：用户原照 > 概念图）
   - **资产化产物（批次 F1）**：三视图 → `char_<character_id>_3view`；产品资产图 → `prod_<slug>_<视图>`（如 `_3view` / `_top`）——均 role: "reference_image"、source: "generated"，并追加 `asset` 键（`{asset_type: "character"|"product", asset_id: "char_<character_id>"|"prod_<slug>", is_canonical: …}`）。**canonical 规则**：资产已有用户原照 → 原照条目补 `is_canonical: true`（生成图仅作补充，不得顶替原照充当 image_ref）；无原照 → 三视图/资产图 `is_canonical: true`
   - 既有 `style_sample.*` 正常写入（登记为编译链引用来源）
4. **呈现给用户**（结构化格式）：
   ```
   [风格定样]

   场景 moodboard：
   - [场景名]：[图片] + 色板 + visual_cause

   角色概念（如有）：
   - [角色名]：[面部肖像] [全身造型] + 设计来源

   请确认：
   - ✅ 色调/风格方向正确 → Phase 4
   - 🔄 需要调整：[具体哪个场景/角色的哪个维度]
   - ⏭ 跳过样本，直接进入 Phase 4（不推荐——Phase 6 返工成本更高）
   ```
5. **门禁**：
   - Approved → `style_sample.user_decision = "approved"` → 进入 Phase 4
   - Revise → 标注具体问题 → 回到 Phase 3 调整被标注维度 → 调整后重新定样（≤2 轮）
   - Skipped（用户 insist）→ 显式警告：`「Phase 6 才发现风格跑偏的话，Phase 4-5 需重做」` → 记录后进入 Phase 4
6. **成本透明**：生成前告知用户预算（2-4 张图 ≈ $0.02-0.10），用户确认后执行

#### 跳过降级规则

| 场景 | 行为 |
|------|------|
| image_gen 全不可用 | 跳过 Phase 3.5，`style_sample.skipped: true, reason: "no image_gen available"`。不阻塞管线 |
| image_gen 可用，用户要求跳过 | Agent 必须推送警告后记录。用户 insist 后跳过 |
| 角色图生成失败（但场景图成功） | 场景图正常定样，角色图标注 `generation_failed`，Phase 4 Writer 基于文字 characters 继续 |
| 模型不支持参考图注入 | 降级纯文字生成 + 显式警告（见 `references/image-gen-routing.md` §参考图注入规则） |
| Fast-Track 管线 | Phase 3.5 不激活——快速管线默认接受首次 AD 产出 |

---

## Phase 4: 脚本

| 维度 | 内容 |
|------|------|
| **激活角色** | Writer（文本）→ DP（镜头）→ Director（审核），链式顺序 |
| **触发条件** | Phase 3 Director 审核通过 |
| **输入** | Phase 2 产出的 script.* + Phase 3 产出的 visual_dev.* |
| **产出** | script.scenes[].dialogue, script.scenes[].action, subtitles[]（顶层字幕层——dialogue 派生默认 / design 手写；字体族/位置/语言属性，批次 F2）, cinematography.shot_list[], cinematography.camera_notes[]（每个场景的 shot type/movement/lens/lighting） |
| **Director 审核** | ✅ 必须审核 |
| **Loop 规则** | ≤2 轮修改 |

### 操作序列

0. **【门禁检查】** 运行 `python scripts/validate_state.py --phase 4`
   - 如 BLOCKED → 输出阻塞原因（通常是 Phase 3 的 visual_dev 色调方案未完成），回到 Phase 3 完成后再试
   - 如 PASS → 继续
1. Writer 基于 Phase 2 的叙事结构，为每个场景补充：对白 / 动作描述 / 时长估算
1b. **字幕层（批次 F2）**：Writer 从 dialogue 派生字幕条目（source: "dialogue"；属性：字体族 serif/sans · 位置 bottom/top/center · 语言 zh/en/bilingual——未指定时用默认或询问）；设计性字幕（片头卡/标语）以 source: "design" 手写；旁白同步可选 source: "narration"。写入顶层 subtitles[]（panel_id 留待 Phase 6 绑定）
2. DP 加载 `references/roles/dp.md` → 镜头语言 + 灯光模板
3. DP 为每个场景的每个镜头补充：shot type / movement / lens / lighting setup
4. **注意**：Writer 和 DP 串行执行（DP 依赖 Writer 的场景结构，但 DP 不改对白）
5. Director 审核：脚本节奏是否合理？镜头语言是否匹配情绪？
   - 如有角色需求，额外检查：对白风格是否与 character_bible[].voice 一致？（不能所有角色同一种语气）
   - 字幕检查（批次 F2）：错别字 / 翻译质量 / 与对白一致性（source=dialogue 时文本须与 scenes[].dialogue 一致或显式标注改写）
   - **Approve** → 进入 Phase 5
   - **Revise** → 标注问题，Writer/DP 分别修改
   - **Reject** → 回到 Phase 2 重写 vision（罕见）

---

## Phase 5: 声音方向

| 维度 | 内容 |
|------|------|
| **激活角色** | Sound Designer（产出）→ Director（审核） |
| **触发条件** | Phase 4 Director 审核通过 |
| **输入** | 完整 script.* + project.tone + visual_dev.* |
| **产出** | sound.music_style, sound.music_refs[], sound.sfx_notes[]（场景→音效映射）, sound.narration_tone, sound.narration_language, sound.silence_usage, sound.narration（旁白参数对象——批次 F3） |
| **Director 审核** | ✅ 必须审核 |
| **Loop 规则** | ≤2 轮修改 |

### 操作序列

0. **【门禁检查】** 运行 `python scripts/validate_state.py --phase 5`
   - 如 BLOCKED → 输出阻塞原因（通常是 Phase 4 的 script.scenes 或 cinematography 未完成），回到 Phase 4 完成后再试
   - 如 PASS → 继续
1. Sound Designer 加载 `references/roles/sound-designer.md`
2. 读取每个场景的情绪基调 → 匹配配乐风格 → 映射音效类型
3. 产出声音方向（不是最终音轨，是方向性指导）
3a. **【剪辑节奏协同】** 多镜头商业广告/品牌美学短片按需加载 `references/roles/editor.md`，基于剧本情绪曲线、DP 景别运镜与配乐 BPM，产出 `editorial.*`（全片节奏曲线、切镜动机、J/L-cut、Spotting Sheet 与 AI 裁切余量），确保拍得出来也剪得顺畅
3b. **【音频路线询问 — 批次 F3】**（Phase 5 末尾）按 `references/audio-gen-routing.md` §音频路线选择 询问音频路线：R1 视频模型原生（Seedance 2.0/2.5、MAGI-2、Veo 3.1、Wan 2.6/2.7+、Kling 3.0+ 等原生音画同步，零额外成本；Phase 7.5 选模时由 `validate_compilation.py` 自动核对原生音频兼容性）/ R2 外部生成（音乐 + 配音）/ R3 无音频 / R4 混合（须明示分工）。选择写入 `audio_gen.route`（+ `_meta`）；R2 / R4 的模型选择在 Phase 7.5 编译后询问引导（步骤 7b）
4. Director 审核：声音方向是否增强而非分散注意力？
   - 如有角色需求，额外检查：配乐动机是否从 character_bible[].voice 推导（非 visual_profile 逆推）？每个角色是否有独立声音签名？
   - **Approve** → 进入 Phase 6
   - **Revise** → Sound Designer 调整
   - **Reject** → 重新定调

---

## Phase 6: 分镜

| 维度 | 内容 |
|------|------|
| **激活角色** | Storyboard 组装（集成角色）→ VFX（特效标注）→ Director（审核） |
| **触发条件** | Phase 5 Director 审核通过 |
| **输入** | 全部前置产出：script.* + subtitles[]（批次 F2） + cinematography.* + visual_dev.* + vfx.* |
| **产出** | storyboard.panels[]（每个 panel：编号 / 关联 scene / shot 描述 / camera / lighting / vfx / image_prompt / 参考图 URL / refs_used；字幕绑定——顶层 subtitles[] 条目 panel_id 填写，批次 F2） |
| **Director 审核** | ✅ 必须审核 |
| **Loop 规则** | ≤2 轮修改 |

### 操作序列

0. **【门禁检查】** 运行 `python scripts/validate_state.py --phase 6`
   - 如 BLOCKED → 输出阻塞原因（通常是 Phase 5 的 sound.music_style 未填写），回到 Phase 5 完成后再试
   - 如 PASS → 继续
1. 为每个脚本场景生成 1-3 个关键分镜 panel
2. 每个 panel 从 Project State JSON 中提取对应信息：
   - script（对白/动作）→ panel.description
   - cinematography（镜头/灯光）→ panel.camera, panel.lighting
   - visual_dev（色调/风格/场景搭建）→ panel.art_direction
   - vfx（特效标注）→ panel.vfx_notes
2b. **字幕绑定（批次 F2）**：将顶层 subtitles[] 条目按画面进度绑定到 panel（填写 panel_id；一个 panel 可挂 0-N 条）；无对应 panel 的条目在 Phase 7 提示为未绑定
3. VFX 加载 `references/roles/vfx.md` → 为需要特效的 panel 补充材质/粒子/转场说明
4. 为每个 panel 生成 `image_prompt`（可注入 image_gen 的完整 prompt）
4.5 **【实景参考图获取 — 可选】** 如分镜需要真实场景参照（地标 / 建筑 / 自然景观）且用户未提供实景照片：
   - 按 `references/free-image-sources.md` 降级链搜索：Wikimedia Commons（免 key）→ Unsplash / Pexels / Pixabay（会话级 key）→ 兜底提示用户补充
   - 命中 → 下载到 `projects/<name>/frames/`（不直接嵌远程 URL）→ 注册顶层 `file_registry`（source: "search" + credit）
   - 图片可用于 panel 配图，并进入 Phase 7.5 `image_ref` 模型引用路径（2026-09-28 裁定）
   - 限流纪律：≤10 次 API 调用/管线 + 同关键词 1h 缓存；超限不阻塞，降级为提示
   - 未命中 → 提示用户提供照片，或 AI 生成 moodboard 代替（⚠️ 可能与实景存在偏差）
5. **【显式确认：分镜图生成】** 向用户展示已组装的分镜面板摘要（panel 数量 / 关键画面描述 / 镜头参数）。
   询问用户：「是否调用 image_gen 为关键分镜面板生成参考图？（生成后 Phase 7 的 HTML storyboard 将包含实际画面预览）」
   - 选择「**生成**」→ 为 storyboard 中标记为 `layout: "wide"` 或 `"establishing"` 的 panel 生成配图（生成时注入参考图：角色 panel ← 角色锚 + 场景 refs；空镜 ← 场景 refs）
   - 选择「**跳过**」→ 继续。Phase 7 HTML storyboard 将使用文字占位符
   - 提示：如跳过，Phase 7 确认时仍可返回本步骤定向重生成（不丢失已确认的剧本和分镜结构）
5b. **【产物登记 — 原子动作，不可跳过】** 每个生成成功的 panel 图：保存/改名到 `projects/<name>/frames/` → 写入 `storyboard[panel].generated_url`（本地相对路径）→ **登记顶层 `file_registry`**：`first_frame_p<panel_id>`（role: "first_frame"；source: "generated"；file_id: "PENDING"）→ 记录注入的参考图逻辑名到 `storyboard[panel].refs_used` → 追加 `asset` 键（批次 F1）：`{asset_type: "key_shot", asset_id: "shot_p<panel_id>", is_canonical: true}`（关键分镜资产）
6. **【场记连续性与拓扑预审 + 多智能体评审团】**
   - 多镜头/连续空间项目加载 `references/roles/continuity-supervisor.md`，产出 `continuity_ledger[]`，逐镜核验 180° 轴线、道具状态继承、参考图污染隔离（`CAP-003`）与首帧动力学拓扑（`CAP-001/002/007`）；
   - 运行确定性反 AI 味与质量审计：`python scripts/lint_creative.py --input <project-state.json>`；
   - 按 `references/pipelines/review-council.md` 启动四席评审团（宿主支持 Subagent 时并行隔离审稿）交叉审计，Director 裁决并记录 `review_council[]`：
   - **Approve**（0 个未闭环 P0）→ 进入 Phase 7
   - **Revise** → 调整 panel 描述/prompt 或重生成拓扑有硬伤的首帧图
   - **Reject** → 回到 Phase 4 重写关键场景

---

## Phase 7: 组装+调优

| 维度 | 内容 |
|------|------|
| **激活角色** | Director（调优） |
| **触发条件** | Phase 6 Director 审核通过 |
| **输入** | 完整 Project State JSON（所有 phase 的产出） |
| **产出** | 完整 Creative Package（JSON + 分镜图集），含 tuning_notes.* |
| **Director 审核** | 本阶段是终审，Director 自身执行 |

### 操作序列

0. **【门禁检查】** 运行 `python scripts/validate_state.py --phase 7`
   - 如 BLOCKED → 输出阻塞原因（分镜未完成/未审批/缺失），回到 Phase 6 修复后再试
   - 如 PASS → 继续
1. 检查 Project State JSON 完整性：所有 `_meta.director_approved` = true
2. 加载 `references/meta/verification-checklist.md` 逐项检查
3. 运行 `scripts/prompt_assembler.py` → 产出 Creative Pack JSON
3b. Director 添加 `tuning_notes.*`：调色建议 / 节奏调整 / 特效微调 / 最终确认

4. **【HTML Storyboard 确认门禁 — 唯一最终确认关卡】**
   运行 `scripts/export_html.py --storyboard <out.html>` 生成完整分镜预览 HTML。
   向用户展示 HTML storyboard 路径 + 关键参数摘要（总镜数 / 总时长 / 分辨率建议）。
   显式提示：「请查看 HTML storyboard，确认**分镜内容**（镜头顺序 / 构图描述 / 景别 / 运镜 / 时长 / 节奏 / 字幕标注）。HTML 排版为自动生成，仅用于快速预览，不代表最终视觉质量。**您确认的每一张参考图将直接进入 Phase 7.5 模型编译，最终喂给 AI 视频模型。**」

5. **【用户操作 — 四选项 + 默认】**

   ┌─────────────────────────────────────────────────────────────────┐
   │ **选项 A：「确认，进入编译」**                                      │
   │   → 批准 storyboard._meta.director_approved = true               │
   │   → 锁定分镜（确认后只读，修改需走选项 D 完整回退）                   │
   │   → 进入步骤 6 导出交付物                                          │
   │                                                                 │
   │ **选项 B：「修改分镜文本/顺序」（第一层 — 就地修改）**                │
   │   → 用户指定要修改的 panel_id + 修改内容                           │
   │   → Director 直接编辑 storyboard[].prompt / scenes[].duration     │
   │   → ⚠️ 可修改：prompt 文本 / 时长 / panel 顺序 / tuning_notes      │
   │   → ❌ 不可修改：camera.movement / palette / 场景叙事结构（需选项 D） │
   │   → 修改完成 → 重新导出 HTML → 回到步骤 4 确认门禁                  │
   │                                                                 │
   │ **选项 C：「重新生成某个画面」（第二层 — 定向重生成）**                │
   │   → 用户指定 panel_id（可多选，如 S03, S05）                       │
   │   → 回到 Phase 6 步骤 5（含注入 + 5b 登记），仅对指定 panel 重新生成 │
   │   → 新图写入 generated_url；first_frame 同键覆盖（旧 file_id 作废） │
   │   → ⚠️ 相邻 panel 可能风格不一致 → 提示但不禁用                      │
   │   → 重生成完成 → 重新导出 HTML → 回到步骤 4 确认门禁                │
   │                                                                 │
   │ **选项 D：「调整运镜/色调/结构」（第三层 — 完整回退）**                │
   │   → 用户描述不满意的维度                                           │
   │   → Director 判断回退目标 Phase（3/4/5/6）                         │
   │   → 执行「保留式回退」：仅修改受影响 scene/panel，不推翻全部          │
   │   → 回退到 Phase 3（色调）→ AD 重定 palette → 级联到 Phase 6/7      │
   │   → 回退到 Phase 4（运镜/剧本）→ Writer/DP 重写 → 级联到 Phase 6/7  │
   │   → 级联更新完成 → 回到步骤 4 确认门禁                              │
   │                                                                 │
   │ **默认（30s 无操作）** → 等同于选项 A，自动进入步骤 6                │
   │   → 编译为确定性转换，不产生费用，可在 Phase 7.5 质量标记中发现问题   │
   └─────────────────────────────────────────────────────────────────┘

6. 确认通过 → Director 批准 storyboard._meta.director_approved = true
   → 进入步骤 6.5（模型选择）

6.5 **【模型与载体选择 — 编译前置】** 读取 `references/model-compiler.md` §模型与载体选择 及 `references/compilers/INDEX.md`：
   - 显式询问用户确认两项：① **目标模型/执行工具**（Seedance 2.0/2.5 / Sand.ai MAGI-2 / 可灵 Kling / 阿里通义万相 Wan / MiniMax 海螺 / Google Flow·Veo 3.1 / WorkBuddy 通用 Agent，或「帮我推荐」）；② **交付载体**（`api_bundle` CLI·REST·SDK 工程包 / `studio_runbook` Web 工作台操作卡 / `agent_handoff` 通用 Agent 一键复制任务书）
   - 未适配模型 → Agent 读取官方文档提炼参数后传入编译器（编译器保持「不执行网络请求」边界，标 `adapter_status: "doc-inferred"` + `DEGRADED`）
   - 选择结果写入 `model_compilation.target_model`、`provider`、`delivery_channel`（同步 `_meta`）；如需一次策划输出多目标，历史编译可归档至 `model_compilation.compilations`
   - 子步骤说明：不占用审核 loop、不改变阶段总数
   - 完成后 → 进入步骤 7（导出交付物）

7. **【导出交付物 — 显式确认】**
   向用户展示可用的导出选项（HTML storyboard 已在确认门禁中生成，不重复）：

   ┌─────────────────────────────────────────────────────────────┐
   │ ✅ HTML 分镜预览            — 已生成（步骤 4 确认门禁产出）       │
   │                                                             │
   │ 可选导出：                                                    │
   │ 📊 分镜技术表 Excel          — `export_xlsx.py` 镜号/景别/运镜/灯光/VFX │
   │ 📜 文学剧本 HTML             — `export_html.py --literary <out>` │
   │ 🎬 视频封面（3:4 视频号 / 4:3 小红书）— cover-design-guide.md      │
   │    建议在发布到视频号/小红书前生成。当前已具备所有封面素材（标题/标签  │
   │    /配色/关键帧），生成的 HTML 封面可直接截图使用。                   │
   └─────────────────────────────────────────────────────────────┘

   询问用户：「是否需要生成以上导出文件？」
   - 根据用户选择逐项运行对应脚本
   - 将生成的文件路径返回到会话中
   - 用户可选择「全部跳过」→ 直接进入 Phase 7.5

8. 进入 Phase 7.5（模型编译）

---

## Phase 7.5: 模型编译

| 维度 | 内容 |
|------|------|
| **激活角色** | Model Compiler |
| **触发条件** | Phase 7 Creative Package 完成 + Director 确认 |
| **输入** | Project State（script + subtitles + cinematography + visual_dev + sound + storyboard + audio_gen（如有）） |
| **产出** | model_compilation JSON（编译后的模型调用指令 + 字幕合成 spec + 音频生成指引（如有）） |
| **Director 审核** | 可选 — 编译器产出为确定性转换。用户可选择「信任编译器」跳过审查，或逐镜检查 prompt_trace |
| **Loop 规则** | 不适用 — 编译为确定性转换，无创意判断。如用户对编译结果不满意 → 调整上游 Phase 3/4/5/6 产出后重新编译 |

### 操作序列

1. Model Compiler 加载薄中枢 `references/model-compiler.md` + 选定的 1 个模型适配器 `references/compilers/<provider>.md` + 选定的 1 个载体规范 `references/channels/<delivery_channel>.md`（按需加载，不同时载入全部适配器）
2. 读取 Project State 中所有相关字段（见 `references/model-compiler.md` §输入）
3. **Stage A（通用语义 IR）**：判定每镜 `shot_intent`（`first_frame_lock` / `subject_fidelity` / `multi_shot` / `free_generation`）与双模式 `prompt_mode`（`motion_first` 首帧锁定运动优先 vs `full_visual` 全量视觉）；保留 Narrative Anchor；排定 `ordered_assets[]` 优先级；编译 `model_compilation.subtitles[]`（不进视频 Prompt）；核对 `audio_gen.route`
4. **Stage B（模型方言适配）**：按所选适配器规则逐镜编译 `compiled_prompt`、镜头运动（自然语言 / MiniMax 方括号 / Kling `camera_control` JSON）、`sub_model` 子路由（如 Wan I2V vs R2V、Flow Frames vs Ingredients）、槽位裁剪与溢出、跨镜衔接 `shot_chain`、质量标记与多币种成本估算 `cost_estimate`
5. **Stage C（交付载体发射）**：写入 `shots[].execution`（`api_bundle` CLI/JSON/SDK + `upload_steps`；`studio_runbook` Web 工作台操作指引；`agent_handoff` 分场任务书元数据 `batch_groups`；Seedance 2.0 同步保留 `arkcli_command` 向后兼容）
6. **确定性干跑校验**：运行 `python scripts/validate_compilation.py --input <project-state.json>`，校验磁盘本地路径真实性、目标模型时长/分辨率/比例/槽位硬约束、原生音频冲突、JSON 载荷语法与字幕挂载
7. **导出交互式交付控制台 + 可复制交接包**：
   - 运行 `python scripts/export_html.py --input <project-state.json> --compilation <exports/compilation-preview.html>` 渲染多载体交互控制台（支持一键复制 Prompt / 本机绝对路径 / API 命令 / WorkBuddy 整场任务书 / Flow 操作卡 + 进度勾选）
   - 运行 `python scripts/export_handoff.py --input <project-state.json> --out-dir <exports/>` 同步落盘 Markdown 任务书 / Web 操作卡 / API 工程包
   - 向用户展示：HTML 与交接包路径 + 摘要（目标模型 / 载体 / 实测状态 / 总时长 / 预估成本 / 质量标记）
7b. **【音频模型引导询问 — 批次 F3】**（仅 route = external / mixed）编译完成后，按 `references/audio-gen-routing.md` 询问并引导用户选定音乐与配音模型（首批音乐适配：MiniMax Music 3.0；配音规划：火山方舟——专项待开）；选择写入 `audio_gen.music.target_model` / `audio_gen.voice.target_tool`

8. **【用户二次确认 — 基于编译交付控制台 HTML】**
   核对：编译后 Prompt / 本机素材路径映射 / 执行载荷或交接任务书 / 成本估算 / 字幕 spec（如有）。
   - **确认** → 批准 `model_compilation._meta.director_approved = true`（「信任编译器」可直接确认）
   - **不满意** → 返回上游 Phase 调整，或切换目标模型/载体重新编译（历史目标可保留至 `model_compilation.compilations`）
9. 如任何 shot 的 `_quality.overall = INSUFFICIENT` → **暂停**，要求用户确认后继续

---

## Phase 8: 下游工具引导（预留 — 未建设）

> **状态**：⚠️ 预留阶段，不建设。当前管线在 Phase 7.5 后结束，用户自行选择下游工具执行。
> **设计原则**：Phase 8 是「机场指示牌」——告诉你哪个登机口，不替你登机。

| 维度 | 内容 |
|------|------|
| **激活角色** | Tool Guide（待建） |
| **触发条件** | Phase 7.5 编译完成 + Director 确认（待定） |
| **输入** | `model_compilation` JSON |
| **产出** | 工具选项菜单（费用预估 / 时间预估 / 适用场景 / 推荐方案） |
| **边界** | **仅引导选择，不执行工具**。执行权交给 `volcengine-ark` / `hyperframes` / `comfyui` 等 skill |

### 建设时必须遵守的约束

1. **不执行工具**。Phase 8 不调用 arkcli、不触发 HyperFrames 合成、不启动 ComfyUI
2. **不重复 skill 功能**。`volcengine-ark` skill 已有完整的 arkcli 执行流程，Phase 8 只做「选择 + 引导」
3. **费用预估必须保守**。用 `model_compilation` 中的 `estimated_cost_cny` 作为参考
4. **预留多工具路由**。未来支持：Seedance → HyperFrames 合成、直接 arkcli 执行、ComfyUI 本地生成

---

## Loop 规则速查

| 规则 | 说明 |
|------|------|
| **每阶段最多 2 轮修改** | Phase 2-6 统一适用。第 1 轮 Revise→修改重交；第 2 轮 Revise→Director 必须 approve（可带 conditions）或 reject 重启 |
| **NITPICK 不消耗 loop** | 仅有 [NITPICK] 无 [CRITICAL]/[SUGGESTION] 的轮次不计入 2 轮配额——Director 应直接 APPROVE 附带 NITPICK |
| **Reject 的后果** | 该阶段产出丢弃，回到该阶段的「触发条件」重新执行。一般不允许跨阶段回退 |
| **Phase 7 跨阶段回退（例外）** | 用户在 Phase 7 确认门禁选择「选项 D：完整回退」时，Director 可回退到 Phase 3/4/5/6。执行「保留式回退」——仅修改受影响 scene/panel，不推翻全部。此为用户主动触发的例外，优先级高于通用 Reject 规则 |
| **Director 自身不审核** | Phase 1 和 Phase 7 是 Director 自行执行的阶段，无需自审。但 Phase 7 的 HTML storyboard 确认门禁是用户确认关卡（非 Director 自审） |
| **Approve with conditions** | Director 可以 approve 但附加条件（如「色调 approve，但场景 3 的蓝色饱和度降低 10%」），条件在后续阶段执行 |

---

## 角色激活矩阵

| 角色 | Phase 1 | Phase 2 | Phase 3 | Phase 3.5 | Phase 4 | Phase 5 | Phase 6 | Phase 7 | Phase 7.5 | Phase 8 |
|------|:-------:|:-------:|:-------:|:---------:|:-------:|:-------:|:-------:|:-------:|:---------:|:-------:|
| Director | 🟢 执行 | 🟡 审核 | 🟡 审核 | 🟡 审核 | 🟡 审核 | 🟡 审核 | 🟡 审核 | 🟢 执行 | 🟡 审核 | — |
| Writer | — | 🟢 产出 | — | — | 🟢 产出 | — | — | — | — | — |
| Art Director | — | — | 🟢 产出 | — | — | — | — | — | — | — |
| DP | — | — | — | — | 🟢 产出 | — | — | — | — | — |
| Sound Designer | — | — | — | — | — | 🟢 产出 | — | — | — | — |
| Editor（按需） | — | — | — | — | — | 🟢 节奏/切点 | 🟡 复核 | — | — | — |
| VFX | — | — | — | — | — | — | 🟢 产出 | — | — | — |
| Continuity Supervisor（按需） | — | — | — | — | 🟡 轴线 | — | 🟢 台账/拓扑 | — | — | — |
| Review Council（4席并行/串行） | — | — | — | 🟡 定样 | 🟡 交叉审 | — | 🟡 总审 | 🟡 终审 | — | — |
| Model Compiler | — | — | — | — | — | — | — | — | 🟢 执行 | — |
| Tool Guide / Post-Review | — | — | — | — | — | — | — | — | — | 🟢 复盘/NLE交接 |

🟢 = 执行/产出 &nbsp;&nbsp; 🟡 = 审核 &nbsp;&nbsp; — = 不激活

---

## 混合模式局部切入（Modular Direct-Entry）

> 当用户已持有部分现成材料（剧本 / 参考视频 / 分镜 / Project State），无需从 Phase 1 重走全流程——可通过根目录路由或独立子技能（`skills/INDEX.md`）直接切入：
> - 仅拉片拆解参考视频 → `skills/muse-deconstruct/SKILL.md`
> - 已有剧本直接做分镜与摄影配方 → `skills/muse-storyboard-dp/SKILL.md`
> - 仅做场记连戏与首帧拓扑预审 → `skills/muse-continuity/SKILL.md`
> - 仅请四席多智能体评审团挑刺审计 → `skills/muse-review-council/SKILL.md`
> - 已有定稿分镜直接编译多模型控制台 → `skills/muse-compiler/SKILL.md`

---

## 跨阶段依赖

- Phase 3 可读取 Phase 2 的 `script.scenes[]`（场景列表），但不读取 Phase 4 的对白
- Phase 4 串行：Writer 先产出 → DP 再叠加镜头（防止 DP 影响对白）
- Phase 5 可读取 Phase 4 的完整产出（声音需知道每个场景的情绪）
- Phase 6 读取全部前置产出（集成点）
- VFX 在 Phase 6 被激活，其标注叠加到分镜 panel 上
- Phase 7.5 读取 Phase 3/4/5/6 的全部产出，不修改任何上游字段
- Phase 7.5 的 first_frame_ref 依赖 Phase 6 步骤 5b 的登记（file_registry `first_frame_p<panel_id>`）；未登记的 shot → 干跑警告
- Phase 7 确认门禁支持返回 Phase 6 步骤 5（定向重生成，选项 C）或回退 Phase 3/4（完整回退，选项 D）。回退时执行「保留式」——未受影响部分不丢弃
- Phase 8 拍片复盘、局部修复闭环与剪辑工程交接（不自动执行付费生成）：
  - 下游出片后运行 `scripts/take_review.py --init` 生成 `renders/take-log.csv`，回填实拍结果后运行 `--diagnose` 按 `references/media/repair-decision-matrix.md` 确定性归类为 `KEEP` / `TRIM_ONLY`（0 算力裁切）/ `VIDEO_EDIT` / `REGEN_VIDEO` / `REGEN_FRAME`；
  - 验收定稿后运行 `scripts/export_handoff.py --format nle` 一键导出 **FCPXML v1.10**（Final Cut Pro / DaVinci Resolve / Premiere）、**剪映时间轴骨架 JSON** 与 **HyperFrames 合成清单**，并将新踩坑经验反哺沉淀至 `references/capsules/`、`references/cases/anti-cases/` 或 `references/directors/`。
