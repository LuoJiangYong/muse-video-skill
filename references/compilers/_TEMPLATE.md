---
id: "<compiler-id>"
name: "<模型族显示名>"
provider: "<provider-slug>"
models:
  - "<model-id-1>"
  - "<model-id-2>"
adapter_status: "doc-inferred" # measured | doc-inferred
default_channel: "api_bundle"  # api_bundle | studio_runbook | agent_handoff
supported_channels:
  - "api_bundle"
  - "studio_runbook"
  - "agent_handoff"
prompt_style: "<方言标签，如：六段式 / 导演式 / 方括号运镜>"
capabilities:
  min_duration: 4
  max_duration: 10
  durations: []                # 若仅接受离散时长（如 [4, 6, 8]），填此项；连续整数范围留空
  resolutions: ["720p", "1080p"]
  aspect_ratios: ["16:9", "9:16", "1:1"]
  max_image_refs: 3
  max_video_refs: 0
  max_audio_refs: 0
  supports_first_frame: true
  supports_last_frame: false
  supports_native_audio: false
  supports_multi_shot: false
  supports_camera_control: false
  supports_ref_weight: false
  supports_video_ref: false
  billing_unit: "seconds"      # tokens | seconds | credits | runs
  currency: "USD"              # CNY | USD | CREDITS
best_for: "<一句话适用场景>"
---

# 模型适配：<模型名>

> **模型 ID**：`<model-id-1>`｜**默认载体**：`api_bundle`｜**实测状态**：📄 文档核实·未实测（首镜试跑通过后升 ✅ 实测）
> **官方文档**：`<official-docs-url>`

---

## 1. 能力边界与硬约束

| 维度 | 约束 | 备注 |
|---|---|---|
| 时长 | `min_duration`–`max_duration`s | 离散档位或连续秒数 |
| 分辨率 | `resolutions` | 区分大小写与分辨率×时长绑定规则 |
| 画面比例 | `aspect_ratios` | 不支持比例时的降级方案（如 16:9 + 后期裁切） |
| 参考资产上限 | 图 ≤N / 视频 ≤N / 音频 ≤N | 超出走 `slot_allocation.overflow` |
| 原生音频 | 支持 / 不支持 | 不支持且 `audio_gen.route == "native"` 时必须触发 DEGRADED 警告 |

---

## 2. Prompt 编译方言

### 2.1 全量视觉模式（`prompt_mode: "full_visual"`）
- 无锁定首帧时使用。说明从 Project State IR 到本模型 Prompt 的段落结构、顺序与字数上限。
- 保留 Narrative Anchor 情绪锚点词；字幕**绝不进**视频 Prompt。

### 2.2 运动优先模式（`prompt_mode: "motion_first"`）
- 当 `shot_intent == "first_frame_lock"` 且 `first_frame_ref` 已锁定时使用。
- 聚焦运镜轨迹、速度/节奏、主体物理变化与画面锁定声明，避免重复描述首帧已有外观。

---

## 3. 镜头运动映射规则

- 说明本模型使用自然语言运镜、方括号指令、还是结构化 `camera_control` JSON。
- 若直接复用 `references/model-compiler.md` 通用镜头翻译表，注明差异覆盖项即可。

---

## 4. 多模态引用与子模型路由

| Muse Video 槽位 | 本模型字段/槽位 | 说明 |
|---|---|---|
| `first_frame_ref` | `<field>` | 首帧构图锚 |
| `last_frame_ref` | `<field>` | 尾帧（如有） |
| `image_refs[]` | `<field>` | 按优先级排序；说明是否支持权重或需在 Prompt 中位置回指 |
| `video_ref` / `audio_ref` | `<field>` | 如支持 |

---

## 5. 执行载体模板（`execution`）

### 5.1 API / CLI 载体（`api_bundle`）
- 鉴权方式、端点、资产上传前置步骤（带本地路径规则）与生成请求模板。

### 5.2 非 API 载体（`studio_runbook` / `agent_handoff`，如适用）
- 说明在网页工作台或通用 Agent 中如何映射本模型的特有概念与参数。

---

## 6. 成本估算公式与已知陷阱

- 给出 `cost_estimate` 计算规则（`unit` / `currency` / `approx_display`）。
- 列出已知 API / 平台陷阱与 Windows 路径注意事项。
