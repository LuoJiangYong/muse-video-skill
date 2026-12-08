---
id: "sand-magi2"
name: "Sand.ai MAGI-2"
provider: "sand-ai"
models:
  - "magi-2"
  - "sand-ai/magi-2/image-to-video"
  - "magi-2/text-to-video"
adapter_status: "doc-inferred"
default_channel: "api_bundle"
supported_channels:
  - "api_bundle"
  - "agent_handoff"
prompt_style: "MAGI-2 导演式六要素（含原声指示）"
capabilities:
  min_duration: 4
  max_duration: 30
  durations: []
  resolutions: ["1080p"]
  aspect_ratios: ["16:9", "9:16", "1:1", "4:3", "3:4", "21:9"]
  max_image_refs: 10
  max_video_refs: 5
  max_audio_refs: 5
  supports_first_frame: true
  supports_last_frame: true
  supports_native_audio: true
  supports_multi_shot: true
  supports_camera_control: false
  supports_ref_weight: false
  supports_video_ref: true
  billing_unit: "seconds"
  currency: "USD"
best_for: "4–30s 电影感长镜、原生对白/声景同步、支持原生与 Ark 兼容双 API 接入"
---

# 模型适配：Sand.ai MAGI-2

> **模型 ID**：`magi-2`｜**默认载体**：`api_bundle`｜**实测状态**：📄 文档核实·未实测（2026-12-08 按官方文档整理；首镜试跑后升 ✅ 实测）
> **官方文档**：https://platform.sand.ai/docs/get-started/
> **双通道亮点**：除原生 API（`https://api.sand.ai`）外，Sand.ai 官方提供 **Ark SDK 兼容端点**（`https://api.sand.ai/compatible/ark/api/v3`），已接入火山方舟的工作流可平滑复用。

---

## 1. 能力边界与硬约束

| 维度 | 约束 | 备注 |
|---|---|---|
| **时长** | `4`–`30` 秒（整数秒） | 支持单镜长叙事或按时间戳多镜连续演绎 |
| **分辨率** | **仅 `1080p`**（25 FPS, MP4 H.264） | 不可传 `720p` / `4k`；省略默认 `1080p` |
| **画面比例** | `16:9` / `9:16` / `1:1` / `4:3` / `3:4` / `21:9` | `aspectRatio` 必填，原生支持电影宽屏 `21:9` |
| **多模态 `parts[]`** | 1–21 项（按输入顺序） | 必含恰好 1 个 `text` 块 + ≤10 个 `reference_image` + ≤5 个 `reference_video`（及可选参考音频） |
| **原生音频** | ✅ 默认开启（`generateAudio: true`） | 对白、环境音效与配乐同步生成；纯视觉/外部配乐项目显式设 `generateAudio: false` |
| **Prompt 上限** | 最高 15,000 字符 | 支持 `enhancePrompt`（自动扩写开关）与 `seed`（固定整数可复现，`-1` 随机） |

---

## 2. Prompt 编译方言（导演式顺序）

### 2.1 全量视觉模式（`prompt_mode: "full_visual"`）
MAGI-2 推荐采用自然连贯的**导演式六要素顺序**：
**Subject → Scene / Environment → Action → Lighting → Camera Movement → Sound Description**

- **Subject + Action**：保留 Narrative Anchor 情绪锚点词；有参考图时直接指代画面主体，不文字重述面部细节。
- **Camera**：直接复用 `references/model-compiler.md` 通用镜头运动英文翻译表。
- **Sound Description（关键优势）**：
  - 当 `audio_gen.route == "native"` 时，把精确对白放入英文双引号（如 `She whispers, "Are you still awake?"`），显式写出环境音效（`rain tapping on window glass, distant traffic hum`）；不需要配乐时写明 `no background music`。
  - 当 `audio_gen.route` 为 `external` / `none` 时，API 设 `"generateAudio": false`，Prompt 末尾不写配乐描述。

### 2.2 运动优先模式（`prompt_mode: "motion_first"`）
当 `shot_intent == "first_frame_lock"` 且传入首帧参考图时：
- 开头明确锁定语句：`Keep the exact framing, subject, lighting, and composition of the reference image.`
- 紧跟精确运镜轨迹、物理变化与节奏控制，不重绘外观。

---

## 3. 多模态引用与资产上传通道

MAGI-2 原生接口使用**两步资产机制**（与火山 Files API 同构，无需公网图床）：

| Muse Video 槽位 | MAGI-2 原生映射 | 说明 |
|---|---|---|
| `first_frame_ref` | `parts[]` 第 1 张 `reference_image`（或网关首帧字段 `image`） | 在 `text` 中注明保留首帧构图；排序最靠前权重最高 |
| `last_frame_ref` | 尾帧参考图（网关 `last_image` / 末位 `reference_image`） | 仅在需要首尾插值时启用 |
| `image_refs[]` | `parts[]` 中 `{"type": "reference_image", "image": {"assetId": "<ID>"}}` | 最多 10 张，按 `ordered_assets[]` 优先级顺序排列 |
| `video_ref` | `parts[]` 中 `{"type": "reference_video", "video": {"assetId": "<ID>"}}` | 最多 5 段，用于动作节奏或风格延续 |

---

## 4. 执行模板（`api_bundle`）

### Step 1 · 资产上传前置命令（写入 `execution.upload_steps[]`）
> Windows 下 `curl -F "file=@..."` 路径统一使用正斜杠并加双引号（如 `D:/.../storyboard_p1.png`）。

```bash
# 上传本地参考图 → 获取数字 assetId
ASSET_ID_1=$(curl -fsS "https://api.sand.ai/v1/assets" \
  -H "Authorization: Bearer $SAND_API_KEY" \
  -F "file=@D:/<project_root>/frames/storyboard_p1.png" \
  | python -c "import json,sys; print(json.load(sys.stdin)['id'])")
```

### Step 2 · 原生生成请求（`POST https://api.sand.ai/v2/generations`）
写入 `execution.command_or_payload`（`format: "http_json"` 或 `cli`）：

```json
{
  "model": "magi-2",
  "parts": [
    {
      "type": "text",
      "text": "<compiled_prompt>"
    },
    {
      "type": "reference_image",
      "image": {
        "assetId": "<ASSET_ID_1>"
      }
    }
  ],
  "duration": 6,
  "aspectRatio": "16:9",
  "resolution": "1080p",
  "generateAudio": true,
  "enhancePrompt": false,
  "seed": -1
}
```

### 备选通道 · Ark SDK 兼容端点
如果团队已有 `volcenginesdkarkruntime` 批跑脚本，只需切换 `base_url` 与 `api_key`：
```python
import os
from volcenginesdkarkruntime import Ark

client = Ark(
    base_url="https://api.sand.ai/compatible/ark/api/v3",
    api_key=os.environ["SAND_API_KEY"],
)
```

---

## 5. 成本估算与已知注意事项

- **计费落点**：写入 `cost_estimate: { "unit": "seconds", "amount": <duration>, "currency": "USD", "approx_display": "按秒计费（1080p / <N>s，以 Sand.ai 控制台定价为准）" }`。
- **已知注意事项**：
  1. `resolution` 仅支持 `1080p`（如需 4K 终片需后期超分或改用 Seedance 2.5 / Kling 4.0）；
  2. `parts[]` 中**必须且只能有 1 个** `type: "text"` 项；
  3. 精细控制分镜时建议关闭 `"enhancePrompt": false`，避免平台自动扩写改掉导演的灯光/运镜指令；
  4. `audio_gen.route != "native"` 时务必显式写 `"generateAudio": false`（因平台默认 `true`）。
