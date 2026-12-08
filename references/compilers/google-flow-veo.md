---
id: "google-flow-veo"
name: "Google Flow / Veo 3.1（双轨：工作台操作卡 + API）"
provider: "google-flow"
models:
  - "google-flow-veo3.1"
  - "veo-3.1-generate-001"
  - "veo-3.1-fast-generate-001"
adapter_status: "doc-inferred"
default_channel: "studio_runbook"
supported_channels:
  - "studio_runbook"
  - "api_bundle"
  - "agent_handoff"
prompt_style: "Flow / Veo 电影导演式英文叙事"
capabilities:
  min_duration: 4
  max_duration: 8
  durations: [4, 6, 8]
  resolutions: ["720p", "1080p", "4k"]
  aspect_ratios: ["16:9", "9:16"]
  max_image_refs: 3
  max_video_refs: 1
  max_audio_refs: 0
  supports_first_frame: true
  supports_last_frame: true
  supports_native_audio: true
  supports_multi_shot: false
  supports_camera_control: false
  supports_ref_weight: false
  supports_video_ref: true
  billing_unit: "credits"
  currency: "CREDITS"
best_for: "电影级光影质感、浏览器端 Ingredients + Frames + SceneBuilder 导演精修，或 Gemini/Vertex Veo 3.1 API 批跑"
---

# 模型适配：Google Flow / Veo 3.1（双轨适配）

> **双轨定位**：
> - **轨 A（默认）：`studio_runbook` — Google Flow Web 创作台操作卡**（无公开 Flow API；输出 Step 0 Ingredients 上传表 + 逐镜 Frames/Ingredients 一键复制卡 + SceneBuilder 衔接卡，全部自带本机绝对路径）。
> - **轨 B：`api_bundle` — Veo 3.1 API（Gemini API / Vertex AI `google-genai` SDK）**，面向自动化批跑。
> **实测状态**：📄 文档核实·未实测（2026-12-08 按官方文档整理；首镜试跑后升 ✅ 实测）

---

## 1. 能力边界与硬约束

| 维度 | 约束 | 备注 |
|---|---|---|
| **单次时长** | 离散档位 **`4s` / `6s` / `8s`** | 超过 8s 的镜头须拆镜或在 SceneBuilder / API 中走 **Extend** 延长 |
| **画面比例** | **`16:9`**（横屏电影） / **`9:16`**（竖屏短视频） | 不支持 1:1 / 4:3 / 21:9（需按 16:9 或 9:16 生成后裁切） |
| **Ingredients 参考上限** | **最多 3 张**参考资产图 | 从 `ordered_assets[]` 严格截取 Top 3（角色/产品锚 > 场景 mood > 风格）；其余写入 `slot_allocation.overflow` |
| **Frames 首尾帧** | ✅ Start Frame + End Frame 插值 | 跨镜无痕转场推荐将上一镜尾帧作为下一镜 Start Frame |
| **原生音画同步** | ✅ Veo 3.1 原生支持对白、环境音效与配乐 | 外部配乐项目可在 Prompt 中注明 `ambient sound only, no background music` 或后期静音轨替换 |

---

## 2. Prompt 编译方言（电影导演英文叙事）

Veo 3.1 / Flow 对**连贯自然电影英语**响应最佳（无需 XML 标签，避免堆砌生图关键词）：

### 2.1 全量视觉模式（`Ingredients to Video` / `Text to Video`）
推荐句式结构：
`[Shot type & camera movement] of [Subject & subtle emotion/Narrative Anchor] [performing Action] in [Scene/Environment]. [Lighting & color cause]. [Lens/texture aesthetic]. [Audio cue if native].`

- 示例：
  `A slow dolly-in medium close-up of a craftsman examining a translucent red plastic flip-flop on a matte charcoal workbench. Warm 3200K tungsten softbox light catches the ridged texture while shallow depth of field softens the background. Cinematic 35mm film texture, crisp studio foley of plastic flexing, no background music.`

### 2.2 运动优先模式（`Frames to Video`，锁定 Start Frame）
当选择 `Frames to Video` 且传入 `first_frame_ref` 时：
- 重点描写**从起始帧到结束状态之间的物理过渡与镜头运动**，避免重绘画面主体；
- 若同时传入 `last_frame_ref`，明确交代中段动作路径（例如 `Smoothly transition from the wide silhouette to the sunlit macro texture as the camera glides forward at an even pace.`）。

---

## 3. 轨 A：Google Flow Web 工作台操作卡（`studio_runbook`，默认）

遵循 `references/channels/studio-runbook.md` 三段动线：
1. **Step 0 · Ingredients 资产抽屉**：由 `export_html.py` / `export_handoff.py` 自动去重列出全片所有非首尾帧参考图，带缩略图 + 本机 Windows 绝对路径 +「📋 复制路径」按钮。
2. **Step 1..N · 逐镜卡片**：
   - 自动判定 `sub_model`：有 `first_frame_ref` → **`Frames to Video`**；无锁定首帧但有角色/产品参考 → **`Ingredients to Video`**；
   - 列出 Start Frame / End Frame 本机绝对路径一键复制；
   - 列出勾选的 ≤3 张 Ingredients（标注溢出项）；
   - 提供纯文本一键复制 Prompt 与 `shot_p<N>.mp4` 归档建议。
3. **Step 末尾 · SceneBuilder 拼装卡**：
   - 在 `model_compilation.shot_chain` 中按镜标明 `Hard Cut` / `Extend`（>8s 续拍） / `Jump To`（场景无缝跳转）策略。

---

## 4. 轨 B：Veo 3.1 API 模板（`api_bundle` · `google-genai` SDK）

当用户选择 `delivery_channel: "api_bundle"` 时，写入 `execution`（`format: "python_sdk"`）：

```python
import time
from google import genai
from google.genai import types

client = genai.Client()  # 读取环境变量 GEMINI_API_KEY

operation = client.models.generate_videos(
    model="veo-3.1-generate-001",  # 快速预览可用 veo-3.1-fast-generate-001
    prompt="<compiled_prompt>",
    config=types.GenerateVideosConfig(
        negative_prompt="blurry, distorted, watermark, on-screen text, subtitles",
        aspect_ratio="16:9",
        resolution="1080p",
        duration_seconds=6,  # 4 | 6 | 8
    ),
)

while not operation.done:
    time.sleep(10)
    operation = client.operations.get(operation)

video = operation.response.generated_videos[0]
client.files.download(file=video.video)
video.video.save("renders/s1/shot_p1.mp4")
```
> 如需传入首帧/参考图（Ingredients-to-Video / First & Last Frame），按 `google-genai` SDK 的 `image` / `reference_images` 参数传入本地加载的 `types.Image.from_file(location=r"D:\...\storyboard_p1.png")`（`execution.upload_steps[]` 标明本机绝对路径）。

---

## 5. 成本估算与注意事项

- **Flow 轨计费**：`cost_estimate: { "unit": "credits", "amount": 20, "currency": "CREDITS", "approx_display": "Flow Credits（按 Fast/Quality 档位扣减）" }`；
- **Veo API 轨计费**：`cost_estimate: { "unit": "seconds", "amount": <duration>, "currency": "USD", "approx_display": "Veo 3.1 API 按秒计费（<duration>s）" }`；
- **注意事项**：
  1. 原脚本若含 5s 或 10s 镜头：5s 建议对齐 `6s`（后期裁 1s），10s 建议拆为 `6s + 4s Extend` 或 2 个独立镜头；
  2. Ingredients 最多 3 张，超过时优先保留「核心角色/产品原照 + 当前场 mood + 风格锚」；
  3. Flow 部分高阶 Ingredients / Ultra 档能力受订阅套餐影响，项目开工前提示核对账号权限。
