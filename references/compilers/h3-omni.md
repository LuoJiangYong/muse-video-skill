---
id: "h3-omni"
name: "H3-Omni 本机产线（MiniMaxH3ReferenceToVideo + AddGuide · ComfyUI 8188 · DenseMetal 定版）"
provider: "minimax-local"
models:
  - "MiniMaxH3ReferenceToVideo"
  - "MiniMaxH3Omni"
adapter_status: "doc-inferred"
default_channel: "api_bundle"
supported_channels:
  - "api_bundle"
  - "agent_handoff"
prompt_style: "H3 官方六段结构 + 四类标签（<Subject>/<Picture>/<Video>/<Audio>）+ 任务前缀 [reference generation]"
capabilities:
  min_duration: 4              # 官方三源 4–15s 定案；duration=2 报 unsupported
  max_duration: 15.083         # 362f @24fps = 15.083s（本机实测分毫不差）
  durations: []                # 非离散秒档：帧数走 5+17n 网格（见 §1），脚本秒级区间校验不到网格，需 shots[].frames 人工机检
  resolutions: ["1344x576", "1280x704", "1152x640", "960x416"]
  aspect_ratios: ["7:3", "16:9", "9:5"]
  max_image_refs: 10           # ref_images.ref_image_0..9 键域；生效槽数存在两账冲突，见 §4 生效性警告
  max_video_refs: 1            # ref_videos 原始帧直灌不可用，仅 RefMod 压缩参考通路
  max_audio_refs: 3            # ref_audios ≤3 段·单段 2-15s·总≤15s
  supports_first_frame: true   # AddGuide(frame_idx=0) 首帧硬锚（软约束，见 §4）
  supports_last_frame: false   # 现役 R2V 节点无 first/last_frame 输入；硬首尾帧在 MiniMaxH3ImageToVideo（flf）
  supports_native_audio: true  # 原生立体声双音轨（最高 2K/15s），模型内建非后配
  supports_multi_shot: false
  supports_camera_control: false
  supports_ref_weight: false   # 无显式权重参数；槽位序≈影响力序，canonical 排 0-1 号槽
  supports_video_ref: true     # 仅 RefMod 链（MiniMaxH3RefModExtract→Apply→StepCurve）
  billing_unit: "runs"         # 本机 MPS GPU，按次排队，零现金成本
  currency: "CREDITS"
  max_frames: 362              # 官方时长天花板 362f（trained range ~124-362f "longer is untested"），不设探顶实验
  fps: 24
  frame_grid: "5+17n"          # 合法帧档 22/39/56/73/90/107/124/141/158/175/192/209/226/243/260/277/294/311/328/345/362
  distillation:
    steps: 8                   # fasth3_omniref 8-step pruned int8，工作流内固化禁改
    cfg: 1.0                   # cfg 1.0；真负向分支不可用（cfg1.5 OOM / cfg1.0 跳过）→ 负面词改正向禁止式并入主 prompt
  resolution_area_cap: 1028352 # 单边 32 倍数 × 面积硬上限 768×1344=1,028,352px；2688×1344 直出炸 MPSGraph INT_MAX
best_for: "本机零成本多参考角色一致性、首帧锚锁构图、原生音频台词镜（<d>[Chinese]</d>）、拆子镜批量抽卡"
---

# 模型适配：H3-Omni 本机产线（ComfyUI 8188 · DenseMetal 定版）

> **模型 ID**：`MiniMaxH3ReferenceToVideo`（R2V 主力）+ `MiniMaxH3AddGuide`（首帧锚）+ ASO Quick 加速｜**执行通道**：本机 ComfyUI HTTP API `http://127.0.0.1:8188`｜**实测状态**：📄 文档核实·按本厂正典（`h3-shot-construction` skill + 《引擎沟通词典》路4）起草；干跑校验已过（见评估报告），点火出片后升 ✅ 实测
> **产线实况**：8188 ComfyUI API｜8 步蒸馏·cfg 1.0｜1344×576 定版｜ref_images 0-9 槽｜362f 顶格

---

## 1. 能力边界与硬约束

| 维度 | 约束 | 校验处理 |
|---|---|---|
| **帧数** | **5+17n 网格**（17k+5 对齐）：合法档 22/39/56/73/90/107/124/141/158/175/192/209/226/243/260/277/294/311/328/345/362f；时长=帧/24 实长分毫不差 | `validate_compilation.py` 只查秒区间 [4, 15.083]，**网格合法性脚本查不到**——shots[] 必须带 `frames` 字段，编译 Agent 按 17k+5 机检 |
| **时长天花板** | 官方三源 4–15s（HF 模型卡/节点文档/平台 API）；362f 即设计天花板 | `duration > 15.083` → FAIL |
| **分辨率** | 宽高 32 倍数，面积 ≤1,028,352px；定版 1344×576（2.33:1）；16:9 适配 1280×704；清晰度拐点 1152×640 | 白名单校验（frontmatter `resolutions`）；白名单外 → FAIL |
| **采样** | 8 步蒸馏 + cfg 1.0 固化；负面词分支真不可用 | 载荷中 `steps/cfg` 在 workflow JSON 内层，脚本校验不到 → §6 陷阱人工机检 |
| **审核墙** | 1026/safety system 拒判否定式比喻（「绝不能像雕像一样静止」）；暴力词墙 | 编译时把一切否定式改写为正向行为句（这是 prompt 方言义务，不是可选项） |

---

## 2. Prompt 编译方言（H3 官方六段结构，非自由散文）

Muse 的 `full_visual`/`motion_first` 双模式映射到 H3 方言：

### 2.1 六段结构（官方契约）
```
subject_definitions → summary → retention_analysis → detailed_description → overall_soundscape → non_diegetic_music
```
- `summary` 首行带任务类型前缀：`[reference generation]` / `[keyframe completion]` / `[video editing]` / `[video continuation]`（多关系 `+` 组合）。
- 四类标签：`<Subject N>`（可复用视觉内容）/ `<Picture N>`（帧锚/分镜板）/ `<Video N>`（整片级关系）/ `<Audio N>`；仅定义主体/风格的图不单独立 `<Picture N>`。
- 台词：`<d>[Chinese]台词</d>` 完整执行；中文大白话可经本机 Writer8B Rewriter 转英文初稿，**必过编造细节清查**。
- Muse「Narrative Anchor 情绪锚点词」必须落进 `detailed_description` 的逐秒节拍轴，不得抽象压缩。

### 2.2 节拍三定律（编译 motion 段的硬规则）
1. **秒点前移 0.5–1s**（引擎抢拍天性）；
2. 事件先后写因果句两段式（"A 期间 B 预备、A 完成后 B 才发生"）；
3. 关键静止拍单独硬锁句 + 到位后凝定硬锁（"...remains held through the very last frame"）。

### 2.3 事件链容量（选档决策）
56f（2.33s）装不下 ≥3 事件+运镜 → 107f 长档宽景有效/特写微交互仍崩 → **终解=拆子镜，每子镜 ≤2 事件**。编译器在 Phase 7.5 遇到 56f 以下多事件镜头应直接标 `INSUFFICIENT` 等用户拆镜。

### 2.4 运镜词汇
- **不认 Hailuo-02 的 15 条方括号指令**（那是 02 代方言）。官方 H3 只背书 3 个简化括号词 `[pan]` / `[zoom]` / `[static]`，且链式使用会被 expander 拆镜——运镜主体走自然语言，括号词至多单个使用。
- 沿用 `references/model-compiler.md` 通用英文翻译表；微位移定式：幅度量化（half a body-width）+ deliberately + settle。

---

## 3. 子模型/节点路由

| 镜头需求 | 通路 | 说明 |
|---|---|---|
| 多参考角色一致（`subject_fidelity`） | `MiniMaxH3ReferenceToVideo` + ref_images | 主力线 |
| 首帧构图锁（`first_frame_lock`） | + `AddGuide(frame_idx=0)`，KSampler.positive 改挂 `[AddGuide,0]` | 无引导镜不得挂（400 KeyError）；`frame_idx` 支持负数从尾数起算（object_info tooltip：-1=末帧）；**硬锚是软约束**：锚与 prompt 景别冲突时模型服从 prompt 抛锚——锚图必须与本镜起幅同景别同内容 |
| 硬首尾帧 | 换 `MiniMaxH3ImageToVideo`（flf）节点 | R2V 现役节点无 first/last_frame 输入 |
| 视频参考 | `MiniMaxH3RefModExtract`→`Apply`→`StepCurve` | ref_videos 原始帧直灌两次全败，禁走 |
| 声纹锚 | ref_audios（≤3 段） | 一镜一角只说一轮才可靠；锚里别带台词（会被念出） |

---

## 4. 多模态引用与槽位（含生效性警告）

| Muse Video 槽位 | 本产线字段 | 说明 |
|---|---|---|
| `image_refs[]` | `ref_images.ref_image_N`（N=0..9） | **API 键=扁平点号、从 0 起连续**；写成嵌套对象或跳号=**静默丢弃照常出片无警告**（ComfyUI #15667）。首次启用做同 seed 挂/不挂对照（逐帧 MAD 判据：生效≈52 vs 基线≈8） |
| `first_frame_ref` | AddGuide `frame_idx=0` 锚图 | 经视频 VAE 编码进 `minimax_keyframes`；帧 0 锁死余帧自由 |
| `last_frame_ref` | ❌ R2V 不支持 | 编译到 R2V 镜头携带 last_frame_ref → 警告，需改 flf 节点 |
| `audio_refs[]` | `ref_audios.ref_audio_N`（0..2） | ≤3 段·单段 2-15s·总≤15s；SPEAKER LOCK 写法 |

> ⚠ **槽数生效性两账冲突（候裁决）**：微交互子镜实证「仅 ref_image_0/1 两槽有效，2/3/4 死键（md5 同串）」vs 班81 五槽五兽群像 362f 出片过验。两条实证条件不同，边界未裁决——**编译器对 >2 槽镜头必须附「先做同 seed 对照验证」提示，不默认全槽生效**。

---

## 5. 执行载体模板（`api_bundle` → ComfyUI HTTP API）

```jsonc
"execution": {
  "format": "http_json",
  "endpoint": "POST http://127.0.0.1:8188/prompt",
  "upload_steps": [
    "curl -fsS -F 'image=@frames/storyboard_p1.png' -F 'overwrite=true' http://127.0.0.1:8188/upload/image"
  ],
  "command_or_payload": "{\"client_id\":\"<uuid>\",\"prompt\":{ <workflow_api JSON：R2V 节点六段 prompt；AddGuide frame_idx=0；LoadImage→ref_images.ref_image_0..N 扁平键；KSampler steps=8, cfg=1.0, positive←[AddGuide,0]> }}",
  "output_filename": "shot_p1.mp4",
  "output_dir": "renders/s1",
  "notes": "POST /prompt 返回 prompt_id → 轮询 GET /history/<prompt_id> → /view 取二进制；**入队 200 ≠ 出片成功**，必轮询 /history"
}
```

---

## 6. 成本估算与已知陷阱

- **成本**：本机 MPS 零现金，按机时计（8 步·ASO Quick 线实测）：22f≈3min / 56f≈7min / 107f≈12min / 192f≈21min / 243f≈28min / 362f≈58min（单角色）~71min（五槽群像）。估算公式 = Σ 镜数 × 档位机时 × 抽卡轮次（经验 2-4 轮/镜）。
- **陷阱**：
  1. **静默丢参考**：ref 键名/嵌套不符照常出片无警告——首镜必做 MAD 对照；
  2. **362f 显存与机时**：顶格镜 58-71min，多镜并发 OOM，逐镜串行提交；
  3. **空转废镜**：画面干净+锚咬住+事件全缺 = 低幅微动空转（全帧差均<3 峰<6），先升 107f 再定性；
  4. **材质蜡化**只在原分辨率单帧显形——≥3 项精细材质元素压 5s 内；
  5. **steps/cfg 藏在 workflow 内层**，干跑脚本查不到，出载荷后人工机检一遍；
  6. 末段逐帧差分核验（帧差<2=凝滞）：多事件镜收尾事件最易丢，联系表必含末帧；
  7. **INT8 片尾 morphing**：8-step pruned int8 蒸馏在片尾（约最后 0.5-1s）易现形变/融化感——关键静止拍后移出末段，或末帧差分核验时单查片尾；
  8. **音频收敛慢**：原生音轨对台词/声景的收敛明显滞后于画面，短档（≤56f）台词镜易出现画面已动、语音未起——台词镜优先 107f 以上档位，并在节拍轴为语音起播留余量；
  9. **构图重置风险**：跨镜连拍时若锚图与上一镜末态构图不一致，模型会在镜内自行「重置构图」回锚图景别——同场连拍复用同锚或让锚图承接上一镜末帧。
