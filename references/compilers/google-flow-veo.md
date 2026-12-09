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
> **实测状态**：✅ Flow Web 轨已全链路实测出片（2026-12-09《桃韵奇境》S01 1080p 实拍出片验证：Omni 1.2 Flash 12 点/4s 精确计费、首帧与角色卡互斥、参考图生视频 1:1 构图保真 + 角色绑定、对话助手零反问指令头、1080p 已高清重塑直出）；轨 B API 仍为 📄 文档核实。

---

## 1. 能力边界与硬约束（含 2026-12-09 Flow 实拍成片校准）

| 维度 | 约束 | 实测结论与备注 |
|---|---|---|
| **单次时长** | 离散档位 **`4s` / `6s` / `8s`** | 超过 8s 的镜头须拆镜或在 SceneBuilder / API 中走 **Extend** 延长 |
| **分辨率与升频（实测）** | **Omni 1.2 Flash 原生 `720p` / `360p`**，下载菜单直接内置 **`1080p 已高清重塑`**（实测 `1920×1080, 24fps, ~10 Mbps`）及 `4K 升级` | 对话指令统一请求 `720p`，成片后在右上角下载菜单直接选 `1080p 已高清重塑` 下载，且高清重塑能顺手洗掉原图角落的微弱 AI 印记 |
| **实测精确计费** | **Omni 1.2 Flash `3 Credits / 秒`**（实测 4s 720p = **12 Credits**，6s ≈ 18 Credits） | 1080p 高清重塑下载不额外二次扣点；4K 升级需对应套餐 |
| **画面比例** | **`16:9`**（横屏电影） / **`9:16`**（竖屏短视频） | 不支持 1:1 / 4:3 / 21:9（需按 16:9 或 9:16 生成后裁切） |
| **首帧 vs 参考图/角色卡互斥（实测关键！）** | **首帧图生视频不支持同时绑定角色卡或额外参考图**；但 **参考图生视频（Omni 1.2 Flash）支持分镜图 + 角色卡 + 产品图同传（总附图数 ≤ 3 张，含分镜图本身）** | **实测黄金打法（S01 10/10 一次过）**：将核心主角建入左侧「角色」资产，全片分镜图与产品图批量拖入「库」→ 对话框同时附 `分镜图 + 角色卡 (+ 产品图)`（总计 ≤3 项），走 **参考图生视频模式** 并在 Prompt 前加零反问控制头，实测可实现近 1:1 构图锁定 + 角色/产品一致性双赢！仅需第 0 帧像素绝对无缝衔接时才用纯单张首帧模式 |
| **本地文件交互（实测）** | **纯云端 Web 应用，无原生桌面 App** | Flow 对话助手受浏览器安全沙盒限制**无法读取 `D:\...` 本地路径**；Step 0 须一次性全选 `frames/` 全部素材拖入中间画布或左侧「库」，角色三视图建入左侧「角色」 |
| **原生音画同步** | ✅ 实测输出 AAC 48kHz 立体声 | 外部配乐项目在 Prompt 末尾注明 `no background music` 即可获得干净克制的自然环境音（实测 S01 均值 -34.3 dB，含精准猫叫与风声，无杂乱配乐） |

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
1. **Step 0 · 批量拖库 + 角色建档（10 秒入场）**：
   - 将主角三视图建入左侧 **「角色」** 资产（获得跨镜角色一致性绑定）；
   - 打开 `frames/` 目录全选剩余分镜图与产品/氛围图，一次性拖拽到 Flow 画布或左侧 **「库」**；
   - `export_html.py` / `export_handoff.py` 同步列出全局参考资产抽屉与单图绝对路径复制按钮。
2. **Step 1..N · 逐镜卡片（零反问一键直发 Flow 对话助手）**：
   - **默认主通道（有分镜图 + 角色/产品参考）→ 参考图生视频（`Reference to Video · Omni 1.2 Flash`）**：附 `分镜图 + 角色卡 (+ 产品图)`，**总附图数 ≤ 3 项**；
   - **纯首帧通道（仅单张分镜图，无额外参考）→ 首帧图生视频（`Frames to Video`）**；
   - **零反问控制头**：控制台 Tab 3 默认提供 **「📋 复制 Flow 对话指令（含模式/时长/比例/Prompt）」**（自动在英文 Prompt 前拼接模式、模型、构图锁定、时长、16:9、720p、生成数量 1 个，贴入 Flow 对话框后直接回车不触发反问；同时保留「仅复制纯英文 Prompt」按钮）；首次扣点弹窗可点 **`✓ 在项目中一律批准`** 提速；
   - 出片后点击右上角下载 → 直接选 **`1080p 已高清重塑`** 保存至建议输出路径。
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

- **Flow 轨实测计费（Omni 1.2 Flash）**：`cost_estimate: { "unit": "credits", "amount": <duration * 3>, "currency": "CREDITS", "approx_display": "~<duration*3> Flow Credits (Omni 1.2 Flash 720p + 1080p 重塑)" }`（实测 4s = 12 Credits，6s ≈ 18 Credits）；
- **Veo API 轨计费**：`cost_estimate: { "unit": "seconds", "amount": <duration>, "currency": "USD", "approx_display": "Veo 3.1 API 按秒计费（<duration>s）" }`；
- **注意事项**：
  1. 原脚本若含 5s 或 10s 镜头：5s 建议对齐 `6s`（后期裁 1s），10s 建议拆为 `6s + 4s Extend` 或 2 个独立镜头；
  2. Reference-to-Video 总附图数（含分镜图本身）严格控制在 **≤ 3 项**；优先保留「当前镜分镜图 + 角色卡 + 产品图」（氛围图已烘焙进分镜图时可省略）；
  3. 下载时统一选 **`1080p 已高清重塑`**（4K 升级需高阶订阅）。
