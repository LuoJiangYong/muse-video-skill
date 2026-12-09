---
id: "google-flow-veo"
name: "Google Flow (Omni 1.2 Flash / Veo 3.1)（双轨：工作台操作卡 + API）"
provider: "google-flow"
models:
  - "google-flow-omni1.2-flash"
  - "google-flow-veo3.1"
  - "gemini-omni-1.2-flash"
  - "veo-3.1-generate-001"
  - "veo-3.1-fast-generate-001"
adapter_status: "measured"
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
  resolutions: ["360p", "720p", "1080p", "4k"]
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
best_for: "电影级光影质感、浏览器端批量入库 + 首帧锁定/参考图兜底 + SceneBuilder 导演精修，或 Gemini/Vertex Veo 3.1 API 批跑"
---

# 模型适配：Google Flow (Omni 1.2 Flash / Veo 3.1)（双轨适配）

> **双轨定位**：
> - **轨 A（默认）：`studio_runbook` — Google Flow Web 创作台操作卡**（纯云端 Web 应用，无本地文件直读能力；输出 Step 0 批量入库清单 + 逐镜首帧锁定/参考图兜底一键复制卡 + SceneBuilder 衔接卡，全部自带本机绝对路径）。
> - **轨 B：`api_bundle` — Veo 3.1 / Omni API（Gemini API / Vertex AI `google-genai` SDK）**，面向自动化批跑。
> **实测状态**：✅ Flow Web 轨已实测（2026-12-09 真实项目《桃韵奇境》浏览器实测校准：Omni 1.2 Flash 分辨率/升频规则、首帧与参考图互斥规则、Web 沙盒批量拖库动线）；轨 B API 仍为 📄 文档核实。

---

## 1. 能力边界与硬约束（含 2026-12-09 Flow 实测校准）

| 维度 | 约束 | 实测结论与备注 |
|---|---|---|
| **单次时长** | 离散档位 **`4s` / `6s` / `8s`** | 超过 8s 的镜头须拆镜或在 SceneBuilder / API 中走 **Extend** 延长 |
| **分辨率与升频（实测）** | **Omni 1.2 Flash 原生 `720p` / `360p`**；Veo 3.1 档支持 `720p` / `1080p` / `4k` | Flow 默认模型 `Omni 1.2 Flash` **不支持直出 1080p**；推荐先 720p 批量抽卡选片，满意镜头在 Flow 界面一键 **1080p 升频** |
| **画面比例** | **`16:9`**（横屏电影） / **`9:16`**（竖屏短视频） | 不支持 1:1 / 4:3 / 21:9（需按 16:9 或 9:16 生成后裁切） |
| **首帧 vs 参考图互斥（实测关键！）** | **首帧图生视频仅支持单张首帧（不可同时叠加额外参考图）**；多图参考必须切「参考图生视频」（上限 ≤3 张） | **最佳实践**：Phase 6 用多参考生图（如 Seedream 5.5）把角色/产品提前烘焙进分镜首帧 → Flow 优先走 **纯单张首帧图生视频** 锁构图与人脸；仅当中后段出现漂移时，单镜切「参考图生视频（首帧 + 核心锚点双图）」兜底重抽 |
| **本地文件交互（实测）** | **纯云端 Web 应用，无原生桌面 App** | Flow 对话助手受浏览器安全沙盒限制**无法读取 `D:\...` 本地路径**；Step 0 须一次性全选 `frames/` 全部素材拖入中间画布或左侧「库」，之后在对话中直接 `@文件名` / 选库引用 |
| **原生音画同步** | ✅ 原生支持对白、环境音效与配乐 | 外部配乐项目可在 Prompt 中注明 `ambient sound only, no background music` 或后期静音轨替换 |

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

遵循 `references/channels/studio-runbook.md` 三段实测动线：
1. **Step 0 · 批量拖库入场（10 秒上传全片资产）**：
   - 因浏览器沙盒无法让 Flow 对话助手读取 `D:\...` 路径，**直接打开 `frames/` 目录全选全部图片（全局参考图 + 全部分镜首帧），一次性拖拽到 Flow 画布「开始创建或拖放媒体」或左侧「库」**；
   - `export_html.py` / `export_handoff.py` 同步列出全局参考资产抽屉与单图绝对路径复制按钮，供补传或核对。
2. **Step 1..N · 逐镜卡片（首帧优先 + 参考图兜底）**：
   - **默认主通道（有烘焙好的分镜首帧）→ 纯单张首帧图生视频（`Frames to Video`）**：仅附加 `storyboard_pN.png`，先用 **720p** 出片锁定构图与人脸，满意后再点 **1080p 升频**；
   - **兜底通道（无锁定首帧，或首帧模式中后段人物/产品漂移）→ 参考图生视频（`Ingredients / Reference to Video`）**：从库中同时附加首帧 + ≤2 张核心锚点（总数 ≤3 张，按角色/产品 > 场景 mood 排序）；
   - 卡片提供分镜预览、完整输出路径复制、单镜全套复制与纯文本一键复制 Prompt。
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
