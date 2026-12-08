---
id: "minimax-hailuo"
name: "MiniMax 海螺（Hailuo 2.3 / H3 / S2V-01）"
provider: "minimax"
models:
  - "MiniMax-Hailuo-2.3"
  - "MiniMax-Hailuo-2.3-Fast"
  - "MiniMax-Hailuo-02"
  - "S2V-01"
  - "MiniMax-H3"
adapter_status: "doc-inferred"
default_channel: "api_bundle"
supported_channels:
  - "api_bundle"
  - "studio_runbook"
  - "agent_handoff"
prompt_style: "MiniMax 15 方括号运镜指令（[Push in] 等）"
capabilities:
  min_duration: 6
  max_duration: 10
  durations: [6, 10]
  resolutions: ["768P", "1080P"]
  aspect_ratios: ["16:9", "9:16", "1:1", "4:3", "3:4"]
  max_image_refs: 2
  max_video_refs: 0
  max_audio_refs: 0
  supports_first_frame: true
  supports_last_frame: true
  supports_native_audio: false
  supports_multi_shot: false
  supports_camera_control: true
  supports_ref_weight: false
  supports_video_ref: false
  billing_unit: "runs"
  currency: "CNY"
best_for: "强动作张力、精确方括号语法运镜控制、首尾帧过渡与人物主体一致（S2V-01）"
---

# 模型适配：MiniMax 海螺（Hailuo 2.3 / H3 / S2V-01）

> **模型族**：`MiniMax-Hailuo-2.3`（主力 I2V/T2V）｜`MiniMax-Hailuo-2.3-Fast`（快速迭代）｜`MiniMax-Hailuo-02`（首尾帧）｜`S2V-01`（主体一致）｜`MiniMax-H3`（新一代统一多模态 `content[]`）
> **API 端点**：`POST https://api.minimax.io/v1/video_generation`（国内可用对应开放平台域名）｜轮询 `GET /v1/query/video_generation?task_id=<id>`
> **实测状态**：📄 文档核实·未实测（2026-12-08 按官方文档整理；首镜试跑后升 ✅ 实测）

---

## 1. 硬约束与音频联动警告（关键！）

| 维度 | 硬约束 | 校验处理 |
|---|---|---|
| **时长×分辨率强绑定** | **`1080P` 仅支持 `6` 秒**；**`768P` 支持 `6` 秒或 `10` 秒**（24 FPS） | 若编出 `1080P` + `10s`，`validate_compilation.py` 直接 **FAIL** 拦截，提示降 `768P` 或切 `6s` |
| **Prompt 上限** | ≤ 2,000 字符 | 精炼表达，避免冗长铺垫 |
| **参考图规格** | JPG / JPEG / PNG / WebP，≤ 20MB，短边 > 300px，宽高比 2:5–5:2 | 输出画面比例默认跟随 `first_frame_image` |
| **原生音频** | ❌ 主力 Hailuo 2.3 / 02 / S2V 接口无原生同步音 | 若 `audio_gen.route == "native"` → 强制触发 `DEGRADED` 冲突警告，提示改走 `external`（参考 `references/audio-gen-routing.md`） |

---

## 2. 核心特色：15 个官方方括号运镜指令映射表

MiniMax Hailuo 原生解析内嵌在 `prompt` 字符串中的 **15 个方括号镜头命令**。编译时必须将 DP 运镜术语转换为官方方括号指令（而非冗长自然语言）：

| DP 术语 | MiniMax 方括号指令 | 含义 |
|---|---|---|
| 推（推进） | `[Push in]` | 物理机位前推 |
| 拉（拉远） | `[Pull out]` | 物理机位后拉 |
| 急推 / 变焦推 | `[Zoom in]` | 镜头光学拉近 |
| 变焦拉远 | `[Zoom out]` | 镜头光学拉远 |
| 左摇 / 右摇 | `[Pan left]` / `[Pan right]` | 机位不动水平摇镜 |
| 左横移 / 右横移 | `[Truck left]` / `[Truck right]` | 机位整体水平移动 |
| 上升 / 下降 | `[Pedestal up]` / `[Pedestal down]` | 机位垂直升降 |
| 上仰摇 / 下俯摇 | `[Tilt up]` / `[Tilt down]` | 镜头垂直仰俯 |
| 跟拍 | `[Tracking shot]` | 动态跟随主体 |
| 手持抖动 | `[Shake]` | 手持纪实微抖 |
| 固定机位 | `[Static shot]` | 锁死三脚架不动 |

### 组合语法规则
- **同时执行**：合并进同一组方括号，**最多 3 个指令**（避免物理轨道打架），如 `[Pan left, Pedestal up]`；
- **先后衔接**：拆成多组方括号穿插在动作句子间，如 `... [Push in] She turns slowly toward the light [Static shot]`；
- **推荐结构**：`[Subject & Action] + [Setting & Lighting] + [Bracketed Camera Command]`，并可同步把解析后的指令数组记入 `shots[].camera_control: {"brackets": ["Push in", "Tilt down"]}` 供审计。

---

## 3. 子模型路由与多模态载荷（`api_bundle`）

| 镜头需求 | `sub_model` | 多模态字段 |
|---|---|---|
| 单首帧图生视频（`first_frame_lock`） | `MiniMax-Hailuo-2.3`（草稿用 `MiniMax-Hailuo-2.3-Fast`） | `first_frame_image`（公网 URL） |
| 首帧 + 尾帧定向插值 | `MiniMax-Hailuo-02`（或 H3 `content[]`） | `first_frame_image` + `last_frame_image` |
| 人物面部跨镜一致（`subject_fidelity`） | `S2V-01` | `subject_reference: [{"type": "character", "image": ["<URL>"]}]` |

### 3.1 I2V 示例（`MiniMax-Hailuo-2.3`）
```json
{
  "model": "MiniMax-Hailuo-2.3",
  "prompt": "A close-up of a craftsman examining a translucent red flip-flop strap under warm 3200K tungsten light, subtle reflections gliding across the surface. [Push in, Tilt down]",
  "first_frame_image": "https://example.com/frames/storyboard_p1.png",
  "duration": 6,
  "resolution": "1080P"
}
```

### 3.2 主体一致示例（`S2V-01`）
```json
{
  "model": "S2V-01",
  "prompt": "The character pushes open the wooden door and freezes in surprise, warm dusk light spilling across the room. [Push in]",
  "subject_reference": [
    {
      "type": "character",
      "image": [
        "https://example.com/reference/char_01.jpg"
      ]
    }
  ]
}
```

---

## 4. 成本估算与注意事项

- **计费落点**：写入 `cost_estimate: { "unit": "runs", "amount": 1, "currency": "CNY", "approx_display": "按次计费（<sub_model> · <resolution> · <duration>s）" }`。
- **注意事项**：
  1. 分镜原时长若为 4s 或 5s，编译到 Hailuo 时自动向上对齐到 `6s`（并在 `_quality.warnings` 注明「时长从 4s 调整为 6s，后期裁切」）；
  2. 首帧模式不支持额外权重多参考图（槽位上限 = 首帧 + 尾帧共 2 张），其余参考图归入 `slot_allocation.overflow`；
  3. 仅接受公网 URL，`upload_steps[]` 提示先传图床/OSS 并更新 `remote_refs.public_url`。
