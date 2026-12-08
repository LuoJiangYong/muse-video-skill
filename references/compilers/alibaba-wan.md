---
id: "alibaba-wan"
name: "阿里通义万相 Wan（2.6 / 2.7+ · DashScope）"
provider: "alibaba-dashscope"
models:
  - "wan2.7-i2v"
  - "wan2.7-r2v"
  - "wan2.6-i2v"
  - "wan2.6-r2v"
  - "wan2.6-t2v"
adapter_status: "doc-inferred"
default_channel: "api_bundle"
supported_channels:
  - "api_bundle"
  - "studio_runbook"
  - "agent_handoff"
prompt_style: "Wan I2V/R2V 子路由 + characterN 位置标签 / Multi-Shot"
capabilities:
  min_duration: 5
  max_duration: 15
  durations: []
  resolutions: ["720P", "1080P"]
  aspect_ratios: ["16:9", "9:16", "1:1", "4:3", "3:4"]
  max_image_refs: 5
  max_video_refs: 3
  max_audio_refs: 1
  supports_first_frame: true
  supports_last_frame: true
  supports_native_audio: true
  supports_multi_shot: true
  supports_camera_control: false
  supports_ref_weight: false
  supports_video_ref: true
  billing_unit: "seconds"
  currency: "CNY"
best_for: "中文语义理解、I2V 首尾帧与 R2V 角色参考灵活分流、原生多镜（Multi-Shot）与高性价比 API"
---

# 模型适配：阿里通义万相 Wan（2.6 / 2.7+ · DashScope）

> **模型族**：`wan2.7-i2v`（首帧/首尾帧/续写）｜`wan2.7-r2v`（多参考生视频）｜`wan2.6-*`
> **平台**：阿里云百炼 Model Studio / DashScope｜**默认载体**：`api_bundle`（异步 REST）
> **实测状态**：📄 文档核实·未实测（2026-12-08 按官方文档整理；首镜试跑后升 ✅ 实测）

---

## 1. 核心架构特色：逐镜自动子模型路由（`sub_model`）

通义万相 API 按任务形态拆分子模型，编译器须根据每镜的 `shot_intent` 与资产自动决定 `shots[].sub_model`：

| 镜头特征 / `shot_intent` | 自动路由 `sub_model` | 关键输入字段 |
|---|---|---|
| 有锁定首帧（或首+尾帧），重构图保真（`first_frame_lock`） | **`wan2.7-i2v`** | `first_image_url` + 可选 `last_image_url` + 可选 `audio_url` |
| 有 1–5 张角色/产品/视频参考，需自由演绎动作（`subject_fidelity`） | **`wan2.7-r2v`** | `reference_urls[]`（≤5 混合图/视频）+ **Prompt 必须写位置标签** |
| 纯文生无参考图（`free_generation`） | **`wan2.6-t2v`**（或万相最新 T2V） | `prompt` + 可选 `shot_type: "multi"` |

---

## 2. Prompt 编译方言

### 2.1 R2V 强制规则：位置引用标签（`character1` / `character2`）
当 `sub_model` 路由到 `wan2.7-r2v` / `wan2.6-r2v` 时，**所有传入 `reference_urls[]` 的参考主体必须在 Prompt 中按顺序显式点名**，否则模型会忽略对应参考图：
- `reference_urls[0]` → Prompt 中写 `character1`（并在 `ordered_assets[0].model_slot` 记为 `character1`）；
- `reference_urls[1]` → Prompt 中写 `character2`；
- 示例：
  `character1 sits at a warm wooden cafe table sipping espresso. Slow dolly in. Cut to character2 pushing open the glass door and smiling at character1.`

### 2.2 原生多镜模式（`shot_intent: "multi_shot"`）
当多个连续短 panel 打包为单次 10–15s 生成时，在参数设置 `"shot_type": "multi"`，Prompt 采用时间戳分镜结构：
```text
Overall visual tone: <style & lighting>.
Shot 1 [0-4s] Wide tracking shot: character1 walking down a rain-slicked neon alley.
Shot 2 [4-8s] Close-up shot: character1 pauses and looks up, neon reflections in eyes.
Shot 3 [8-12s] High-angle crane up revealing the cyberpunk skyline.
```

### 2.3 I2V 运动优先模式（`prompt_mode: "motion_first"`）
走 `wan2.7-i2v` 首帧锁定时，中/英文均可（中文项目直接输出精准中文或双语，避免文化意象翻译失真），专注描述镜头运动、物理动态与起止过渡。

---

## 3. 能力约束与地域端点

| 维度 | 约束 | 说明 |
|---|---|---|
| **地域端点** | 北京 `cn-beijing` / 新加坡 `ap-southeast-1` | ⚠️ API Key 与地域强绑定，混用必报鉴权失败 |
| **异步请求头** | **必须携带** `X-DashScope-Async: enable` | 省略则请求失败；提交返回 `task_id` 后轮询 `GET` 至 `SUCCEEDED` |
| **分辨率写法** | **大写 `P`**：`720P` / `1080P` | 注意与 Seedance 小写 `1080p` 区分 |
| **资产传输** | 公网可达 HTTP/HTTPS URL（推荐阿里云 OSS） | 本地文件须先上传 OSS，并登记 `file_registry[].remote_refs.oss_url` |
| **音频输入** | `audio_url` 支持自定义音轨与多语种口型同步 | 也可开启原生音画同步 |

---

## 4. 执行模板（`api_bundle`）

### 4.1 端点与请求头
- **北京区**：`POST https://dashscope.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`（或专属工作空间域 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`）
- **Headers**：`Authorization: Bearer <DASHSCOPE_API_KEY>`、`Content-Type: application/json`、`X-DashScope-Async: enable`

### 4.2 I2V 首尾帧载荷（`wan2.7-i2v`）
```json
{
  "model": "wan2.7-i2v",
  "input": {
    "prompt": "<compiled_prompt>",
    "first_image_url": "https://<oss-bucket>/frames/storyboard_p1.png",
    "last_image_url": "https://<oss-bucket>/frames/storyboard_p2.png"
  },
  "parameters": {
    "resolution": "1080P",
    "duration": 5,
    "watermark": false
  }
}
```

### 4.3 R2V 多参考载荷（`wan2.7-r2v`）
```json
{
  "model": "wan2.7-r2v",
  "input": {
    "prompt": "character1 holds the red flip-flop under warm 3200K studio softbox light, slow dolly in.",
    "reference_urls": [
      "https://<oss-bucket>/reference/char_01.jpg",
      "https://<oss-bucket>/reference/prod_slipper.jpg"
    ]
  },
  "parameters": {
    "resolution": "1080P",
    "aspect_ratio": "16:9",
    "duration": 10,
    "shot_type": "multi",
    "watermark": false
  }
}
```

---

## 5. 成本估算与陷阱

- **计费落点**：按秒 × 分辨率计费，写入 `cost_estimate: { "unit": "seconds", "amount": <duration>, "currency": "CNY", "approx_display": "DashScope 按秒计费（<sub_model> · <resolution> · <duration>s）" }`。
- **常见陷阱**：
  1. R2V 传了 `reference_urls` 但 Prompt 里漏写 `character1` → 参考图不生效；
  2. 忘记加 `X-DashScope-Async: enable` → 接口直接拒绝同步调用；
  3. 传了本地路径而非公网/OSS URL → 下载失败（在 `upload_steps[]` 提示 OSS 上传命令）。
