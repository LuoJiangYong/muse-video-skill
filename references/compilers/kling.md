---
id: "kling"
name: "可灵 Kling（2.5 / 3.0 / Omni / 4.0）"
provider: "kling"
models:
  - "kling-v3-omni"
  - "kling-v3"
  - "kling-v4"
  - "kling-v2-5"
adapter_status: "doc-inferred"
default_channel: "api_bundle"
supported_channels:
  - "api_bundle"
  - "studio_runbook"
  - "agent_handoff"
prompt_style: "电影叙事 + 结构化 camera_control + 负向约束"
capabilities:
  min_duration: 5
  max_duration: 30
  durations: []
  resolutions: ["720p", "1080p", "4k"]
  aspect_ratios: ["16:9", "9:16", "1:1"]
  max_image_refs: 10
  max_video_refs: 5
  max_audio_refs: 2
  supports_first_frame: true
  supports_last_frame: true
  supports_native_audio: true
  supports_multi_shot: true
  supports_camera_control: true
  supports_ref_weight: true
  supports_video_ref: true
  billing_unit: "seconds"
  currency: "CNY"
best_for: "精确 3D 参数化运镜、多主体元素参考（Omni）、高质量人物动态与 4K HDR 商业片"
---

# 模型适配：可灵 Kling（2.5 / 3.0 / Omni / 4.0）

> **模型 ID**：`kling-v3-omni`（多参考主力）/ `kling-v3` / `kling-v4`（长镜 4K HDR）/ `kling-v2-5`
> **默认载体**：`api_bundle`（异步 REST）；也可切换 `studio_runbook`（可灵 Web 端操作卡）或 `agent_handoff`。
> **实测状态**：📄 文档核实·未实测（2026-12-08 按官方文档整理；首镜试跑后升 ✅ 实测）

---

## 1. 版本能力分档

| 能力 | Kling 2.5 | Kling 3.0 / 3.0 Omni | Kling 4.0 / Flash |
|---|---|---|---|
| **时长** | 5s / 10s | 5–15s（支持多镜叙事 ≤6 镜） | **5–30s** |
| **分辨率** | 720p / 1080p | 1080p | **最高 4K + 10-bit HDR** |
| **多参考 / 元素** | `subject_image_list` 多图 | **Omni 多元素融合**（人物/道具/场景独立锚定） | 多关键帧（≤10）+ Omni 混合资产（≤15） |
| **原生音画同步** | ❌（需外部 R2） | ✅ 支持 | ✅ 支持 |
| **结构化运镜** | ✅ `camera_control` JSON | ✅ `camera_control` JSON | ✅ `camera_control` JSON |

---

## 2. Prompt 编译方言（含 `negative_prompt` 与 `camera_control`）

### 2.1 正向 Prompt（中英文均可，商业精细控镜推荐英文）
- **全量视觉模式**：`[Subject + Appearance/Action] + [Environment & Props] + [Lighting & Atmosphere] + [Cinematography & Texture]`，保留 Narrative Anchor 情绪锚点。
- **运动优先模式**：首帧锁定时精简外观描写，聚焦物理微动态、光影流动与运镜节奏。
- **负向约束（`negative_prompt`）**：自动写入镜头专属避坑项，默认骨架：
  `blurry, distorted anatomy, flickering texture, watermark, on-screen text, subtitles, sudden morphing`

### 2.2 特色能力：结构化 `camera_control` JSON 映射
可灵支持把 DP 运镜参数编译为**独立数值对象**写入 `shots[].camera_control`（而非只靠自然语言猜）：

| DP 运镜术语 | `camera_control` 建议对象 |
|---|---|
| 水平左摇 / 右摇 | `{"type": "pan_left", "horizontal": -40, "vertical": 0, "zoom": 0, "speed": "medium"}` / `horizontal: +40` |
| 缓慢推进 / 急推 | `{"type": "zoom_in", "horizontal": 0, "vertical": 0, "zoom": 25, "speed": "slow"}` / `zoom: 65, speed: "fast"` |
| 拉远 | `{"type": "zoom_out", "horizontal": 0, "vertical": 0, "zoom": -30, "speed": "medium"}` |
| 升 / 降 | `{"type": "tilt_up", "vertical": 35, "speed": "slow"}` / `tilt_down, vertical: -35` |
| 环绕 | `{"type": "orbit", "horizontal": 45, "speed": "slow"}` |
| 固定机位 | `{"type": "static", "horizontal": 0, "vertical": 0, "zoom": 0}` |

> 注意：具体字段名在可灵官方直连与三方网关间可能微调，执行前以当前账号所选网关文档核对字段；同时保留文字运镜描述作双保险。

---

## 3. 多模态引用映射

| Muse Video 槽位 | Kling API 字段 | 说明 |
|---|---|---|
| `first_frame_ref` | `image` / `first_frame_image` | 公网 URL 或 Base64，锁定起始构图 |
| `last_frame_ref` | `image_tail` / `last_frame_image` | 锁定结束帧，实现平滑首尾插值 |
| `image_refs[]`（角色/道具） | `subject_image_list[]` | 每项含 `subject_image` URL + `weight`（0.0–1.0），角色 0.85、道具 0.75 |
| `image_refs[]`（场景 mood） | `scene_image` | 独立环境背景锚定（Omni 模式） |

---

## 4. 执行模板（`api_bundle` + `studio_runbook`）

### 4.1 异步 REST 载荷（`POST` 提交 + `GET` 轮询）
- **鉴权**：`Authorization: Bearer <KLING_API_KEY>` + `Content-Type: application/json`
- **资产前置**：若本地图无公网 URL，在 `execution.upload_steps[]` 提示先上传至对象存储或转 Base64，登记至 `file_registry[].remote_refs.public_url`。

```json
{
  "model_name": "kling-v3-omni",
  "prompt": "<compiled_prompt>",
  "negative_prompt": "blurry, distorted, watermark, on-screen text, subtitles",
  "subject_image_list": [
    {
      "subject_image": "https://example.com/character-anchor.png",
      "weight": 0.85
    }
  ],
  "scene_image": "https://example.com/scene-mood.jpg",
  "duration": 5,
  "aspect_ratio": "16:9",
  "camera_control": {
    "type": "zoom_in",
    "horizontal": 0,
    "vertical": 0,
    "zoom": 20,
    "speed": "slow"
  }
}
```

### 4.2 可灵 Web 端操作卡（`studio_runbook`）
如用户使用可灵网页端（无 API Key）：
- Step 0 上传主体元素至「主体库 / 多图参考」，本机路径一键复制；
- 每镜标明「图生视频（首尾帧）」或「多图参考 / Omni」、对应运镜控制滑块数值、正向与负向提示词、质量档位（高品质/大师版）。

---

## 5. 成本估算与注意事项

- **计费落点**：按秒/品质档位计费，写入 `cost_estimate: { "unit": "seconds", "amount": <duration>, "currency": "CNY", "approx_display": "按秒/档位计费（<model_name> · <duration>s）" }`。
- **注意事项**：
  1. 选 `kling-v2-5` 且 `audio_gen.route == "native"` 时需降级警告切 R2 外部音频（3.0+ 才原生带音频）；
  2. 首尾帧模式下若首尾画面跳变过大，需调高时长至 ≥8s 或拆成 2 镜。
