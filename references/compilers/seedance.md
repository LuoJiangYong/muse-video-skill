---
id: "seedance"
name: "Seedance 2.0 / 2.5（火山方舟）"
provider: "volcengine"
models:
  - "doubao-seedance-2-0-260128"
  - "doubao-seedance-2.5"
  - "doubao-seedance-1-5-pro-251215"
adapter_status: "measured"
default_channel: "api_bundle"
supported_channels:
  - "api_bundle"
  - "agent_handoff"
  - "studio_runbook"
prompt_style: "六段式 / 多幕叙事"
capabilities:
  min_duration: 4
  max_duration: 30
  durations: []
  resolutions: ["480p", "720p", "1080p", "4k"]
  aspect_ratios: ["16:9", "9:16", "1:1", "4:3", "3:4", "21:9", "adaptive"]
  max_image_refs: 30
  max_video_refs: 10
  max_audio_refs: 10
  supports_first_frame: true
  supports_last_frame: true
  supports_native_audio: true
  supports_multi_shot: true
  supports_camera_control: false
  supports_ref_weight: true
  supports_video_ref: true
  billing_unit: "tokens"
  currency: "CNY"
best_for: "强角色/产品一致性、原生音画同步、4K 精出与长镜多幕叙事"
---

# 模型适配：Seedance 2.0 / 2.5（火山方舟 Ark）

> **模型 ID**：`doubao-seedance-2-0-260128`（✅ 2026-06-23 实测通过 10s 4K 三幕）｜`doubao-seedance-2.5`（📄 文档核实·未实测）
> **文档**：https://www.volcengine.com/docs/82379/2291680 ｜ 平台接入细节见 `references/volcano-engine-integration.md`
> **默认载体**：`api_bundle`（`arkcli` / Ark Python SDK）；也可配合 `agent_handoff`（WorkBuddy）或即梦 Web `studio_runbook`。

---

## 1. 版本能力分档（2.0 vs 2.5）

| 能力 | Seedance 2.0 (`doubao-seedance-2-0-260128`) | Seedance 2.5 (`doubao-seedance-2.5`) |
|---|---|---|
| **实测状态** | ✅ 实测通过 | 📄 文档核实·未实测 |
| **时长** | 4–12s（实测 4–10s，硬下限 4s） | **4–30s**（支持单镜长叙事或 N:1 多镜合一） |
| **分辨率** | `480p` / `720p` / `1080p` / `4k`（实测 `4k` 有效，拒绝 `2160p`/`3840x2160`/`1440p`） | `480p` / `720p` / `1080p` / `4k`（4K 支持 10-bit 色深） |
| **草稿模式** | 1.5 Pro 支持 `--draft` | **4K `draft_mode: true`**（先跑 480p 快速审分镜再升 4K 终渲） |
| **比例** | `16:9` / `9:16` / `1:1` / `4:3` / `3:4`（⚠️ 拒绝 `2.39:1`，需 16:9 后期裁切） | 新增 `21:9` 与 `adaptive` 自适应 |
| **多模态引用上限** | 每镜最多 **5 张** `image_ref`（5 槽分配算法）+ `first_frame` / `last_frame` / `video_ref` / `audio_ref` | 总参考资产最高 **50 个**（图 ≤30 / 视频 ≤10 / 音频 ≤10），突破 5 槽上限 |
| **Prompt 上限** | 推荐六段式精炼英文 | 支持最高 20,000 字符，支持多幕/多镜时间段叙事 |
| **原生音画同步** | ✅ `--generate-audio` | ✅ `generate_audio: true`（对白 / 音效 / 配乐同步） |

> **版本约束提醒**：当 `target_model == "doubao-seedance-2-0-260128"` 时，仍按 **5 槽上限** 和 **4–12s** 执行严格校验；切至 `doubao-seedance-2.5` 后放开至 30s 与扩展槽位。

---

## 2. Prompt 编译模板

### 2.1 全量视觉模式（六段式，无锁定首帧或强风格演绎）
Seedance 推荐结构：**Subject → Action → Scene → Camera → Lighting → Style**

```xml
<Subject>核心主体描述（含 Narrative Anchor 情绪锚点）</Subject>
<Action>主体的动作与细节</Action>
<Scene>场景与环境</Scene>
<Camera>镜头运动与景别</Camera>
<Lighting>光影条件（visual_cause 优先）</Lighting>
<Style>艺术风格</Style>
```

| 段 | 源字段 | 编译规则 |
|---|---|---|
| Subject | `script.scenes[].action` 主体 + `visual_dev.characters[].traits` | 提取角色外观特征；有参考原照时只写服装/状态差异，不重述面部；情绪锚点词必保留至本段末尾 |
| Action | `script.scenes[].action` 动作部分 | 保留动作动词与时间副词，保持叙事张力 |
| Scene | `script.scenes[].location` + `visual_dev.scene_composition` | 空间前中远景 + 关键道具 + 时间 |
| Camera | `script.scenes[].camera` + `cinematography` | 经 `references/model-compiler.md` 通用镜头翻译表转英文（固定镜头加 `--camera-fixed`） |
| Lighting | `script.scenes[].camera.lighting` + `visual_dev.palette[].visual_cause` | `visual_cause` 优先（光向/色温/强度） |
| Style | `visual_dev.style_direction` + `visual_dev.mood` | 1–2 句视觉风格概括 |

### 2.2 运动优先模式（`prompt_mode: "motion_first"`，首帧锁定 I2V）
当 `shot_intent == "first_frame_lock"` 且 `first_frame_ref` 存在时，不重复描述首帧已有外观，压缩为三段结构化运动指令：
```xml
<Camera>Exact lens movement, constant speed, starting from the first-frame composition.</Camera>
<Rhythm>Pacing, hold duration, emotional cadence; no unwanted acceleration.</Rhythm>
<Subject>Preserve the first-frame subject and environment unchanged; specify only the intended physical motion.</Subject>
```

### 2.3 Seedance 2.5 多镜合一模式（`shot_intent: "multi_shot"`）
多个短 panel 打包为一个 10–30s 请求时（`panel_ids: [1, 2, 3]`），使用分幕时间戳写法：
```text
[0-4s] Shot 1: ...
[4-9s] Shot 2: Cut to ...
[9-15s] Shot 3: ...
```
默认建议：商业精修项目优先 **1:1 逐镜编译**（方便单镜重试）；节奏紧、预算敏感的连贯动作戏可选 **N:1 多镜打包**。

---

## 3. 多模态引用映射与槽位分配

### 标签映射
| 标签 | 用途 | Muse Video 来源 |
|---|---|---|
| `first_frame_ref` | 起始画面构图锚 | `file_registry["first_frame_p<panel_id>"]` |
| `last_frame_ref` | 结束画面锚 | 下一镜首帧或 `last_frame_p<panel_id>` |
| `image_ref_1..N` | 角色 / 产品 / 场景 / 风格参考 | 顶层 `file_registry`（优先 `asset.is_canonical: true`） |
| `video_ref` | 上一镜视频产出 → 跨镜风格继承 | `shot_chain` 上一镜输出 |
| `audio_ref` | 音频驱动口型 / 节奏 | Phase 5 参考音频 |

### Seedance 2.0 5 槽分配算法（2.5 可沿用优先级顺序并放宽槽数）

| 策略 | 触发条件 | P0 | P1 | P2 | P3 | P4 |
|---|---|---|---|---|---|---|
| `character_driven` | `director_notes.has_characters = true` | 角色锚点（≤2，weight 0.8–1.0） | `first_frame_ref` | 场景 mood（0.5–0.7） | 风格参考（0.4–0.5） | 道具/服装（canonical prop，0.5） |
| `product_driven` | `project.scene_type = product-demo` | 产品参考（0.9） | `first_frame_ref` | 场景 mood（0.6） | 品牌风格（0.4） | 材质特写（0.5） |
| `graphic_driven` | `project.scene_type = logo-animation` | `first_frame_ref` | 风格参考（0.4） | 材质参考（0.5） | 空 | 空 |

超出上限的参考图统一写入 `slot_allocation.overflow`，供用户按需手动替换。

### 角色一致性核心纪律（2026-06-23 实测验证）
- **禁止**用 Seedream 以用户照片重绘角色图来替代原照充当 `image_ref`。
- **正确**：用户原照直接作为 `image_ref`（`role: reference_image`, `weight: 0.9`）；若换装，在 Prompt 明确写 `The character does NOT wear the clothes from the reference image — instead, ...`。
- 场景 mood 图走无人物空镜（`weight: 0.6`）；Phase 6 分镜图走 `first_frame` 通道，不与角色原照冲突。

---

## 4. 执行命令模板（`api_bundle`）

### 4.1 Seedance 2.0 — `arkcli`（Windows 安全路径）
> ⚠️ `--input @本地文件` 在 Windows（v0.1.17–v1.0.1）存在 `invalid port` 路径解析 bug，**禁止使用**。始终走 **Files API `file_id` + `--extra-body`** 或公网 URL。

```bash
# Step 1: 经火山 Files API 上传本地参考图获取 file_id（file_registry 保留 local_path 备份，数小时内有效）
# Step 2: 生成命令（写入 execution.command_or_payload，同时镜像到 legacy arkcli_command）
arkcli +gen \
  --model doubao-seedance-2-0-260128 \
  --duration {shot.duration} --resolution {shot.resolution} --ratio {project.aspect_ratio} \
  --generate-audio \
  --extra-body '{
    "input":[
      {"type":"input_image","image_url":"file-{character_file_id}","role":"reference_image","reference_image_weight":0.9},
      {"type":"input_image","image_url":"file-{scene_mood_file_id}","role":"reference_image","reference_image_weight":0.6}
    ]
  }' \
  --force --wait "{compiled_prompt}"
```
- `--force` 必须携带（`--extra-body` 字段可能不在 arkcli 本地 schema 校验中）。
- 若 `audio_gen.route` 为 `external` 或 `none`，去掉 `--generate-audio`。

### 4.2 Seedance 2.5 — Ark Python SDK（含 `draft_mode` 与长镜参数）
```python
import os
from volcenginesdkarkruntime import Ark

client = Ark(
    base_url="https://ark.cn-beijing.volces.com/api/v3",
    api_key=os.environ["ARK_API_KEY"],
)

task = client.videos.create(
    model="doubao-seedance-2.5",
    prompt="{compiled_prompt}",
    duration={shot.duration},          # 4..30
    resolution="{shot.resolution}",    # 480p | 720p | 1080p | 4k
    aspect_ratio="{project.aspect_ratio}",
    generate_audio={true_or_false},
    draft_mode={true_for_preview},     # 4K 工作流建议先 true 480p 预演再 false 终渲
    reference_images=["{file_id_or_url_1}", "{file_id_or_url_2}"],
)
print("Submitted task_id:", task.id)
```

---

## 5. 跨镜一致性（`video_ref` 链）与成本参考

### `video_ref` 链
相邻镜头在 `shot_chain` 中记录 `S01 → S02 (video_ref=S01)`，要求链上相邻镜头**分辨率一致**（2.0 与 2.5 均支持；1.5 Pro 不支持）。

### 成本估算（Seedance 2.0 实测基准，45 元/M tokens）

| resolution | 最短时长 | tokens/4s | 5s 参考成本 (CNY) | 相对成本 | 建议用途 |
|---|---|---|---|---|---|
| `4k` | 4s | ~785,700 | ~49 元 | 4× | 最终出片（2.5 配合 `draft_mode` 省费） |
| `1080p` | 4s | ~196,425 | ~12.26 元 | 1× | 分镜迭代 / 主力输出 |
| `720p` | 4s | ~98,000 | ~4.97 元 | 0.5× | 快速原型 |
| `480p` | 4s | ~49,000 | ~2.31 元 | 0.25× | 极速草稿 |

### 4K 分辨率实测表
- ✅ `4k`（输出 3840×2160 HEVC）
- ❌ `2160p` / `3840x2160` / `1440p`（API 直接拒绝）
