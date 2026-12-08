---
id: "generic-agent"
name: "通用执行 Agent（WorkBuddy / OpenClaw 等）"
provider: "generic-agent"
models:
  - "workbuddy-generic"
  - "generic-video-agent"
adapter_status: "measured"
default_channel: "agent_handoff"
supported_channels:
  - "agent_handoff"
  - "studio_runbook"
prompt_style: "运动优先 / 通用结构化"
capabilities:
  min_duration: 3
  max_duration: 30
  durations: []
  resolutions: ["720p", "1080p", "2K", "4k"]
  aspect_ratios: ["16:9", "9:16", "1:1", "4:3", "3:4", "21:9"]
  max_image_refs: 5
  max_video_refs: 2
  max_audio_refs: 1
  supports_first_frame: true
  supports_last_frame: true
  supports_native_audio: true
  supports_multi_shot: false
  supports_camera_control: false
  supports_ref_weight: false
  supports_video_ref: false
  billing_unit: "runs"
  currency: "CNY"
best_for: "交给 WorkBuddy 等本地通用 Agent 按场批量执行，自动适配首帧/多参考双通道"
---

# 模型适配：通用执行 Agent（WorkBuddy / OpenClaw 等）

> **模型 ID**：`workbuddy-generic` / `generic-video-agent`｜**默认载体**：`agent_handoff`（`references/channels/agent-handoff.md`）
> **实测状态**：✅ 2026-09-30 实测通过（`guangdong-slipper` 全片 S1–S6 多轮实跑与通道优化迭代）

---

## 1. 适用场景与核心设计原则

当用户希望把编译结果**一键复制粘贴给 WorkBuddy / OpenClaw / Claude Code 等具备本机文件访问权限的通用执行 Agent** 时，采用本适配器。

源自 `guangdong-slipper` 真实跑片的 4 条核心经验：
1. **单镜独立生成，严禁擅自拼接**：任务书头部强制声明「一条一条单独生成，不要拼接、不要剪辑、不要调色」。
2. **显式标注每镜通道优先级（`shot_intent`）**：
   - `first_frame_lock`（**首帧保真**）：告诉执行 Agent 优先走首帧锁定 I2V 通道，确保开头构图 100% 锁定；
   - `subject_fidelity`（**产品/角色还原**）：告诉执行 Agent 优先走多参考图通道，保持产品或人物外观一致。
3. **权重退化为顺序**：大多数通用 Agent 界面不暴露数字权重参数 → 用 `ordered_assets[]` 按优先级 1 → 2 → 3 排列，声明「第 1 张影响最强；若底层支持权重则参考括号建议值，不支持则按顺序传入」。
4. **首帧已锁定时强制切「运动优先」Prompt**：避免重复写外观导致底层模型重绘走样。

---

## 2. 双模式 Prompt 模板

### 2.1 运动优先模式（`prompt_mode: "motion_first"`，首帧锁定默认）
当 `first_frame_ref` 存在且 `shot_intent == "first_frame_lock"` 时使用：
```xml
<Camera>Exact camera movement, constant speed, starting exactly from the first-frame composition.</Camera>
<Rhythm>Continuous pacing and hold timing; no unwanted acceleration or abrupt cuts.</Rhythm>
<Subject>Change nothing in the scene: keep the exact subject, props, and framing from the first frame; describe only the subtle intended physical motion.</Subject>
```

### 2.2 全量视觉模式（`prompt_mode: "full_visual"`，主体还原/无锁定首帧）
采用清晰 XML 六段式标签（`<Subject>` / `<Action>` / `<Scene>` / `<Camera>` / `<Lighting>` / `<Style>`），确保不同底层模型（Seedance / 可灵 / 海螺 / 万相）均能稳定解析。

---

## 3. 分场打包与路径规则

1. **按场分包（`batch_groups[]`）**：默认按 `scene_id` 分组（每包 3–5 镜最佳；若某场超 6 镜自动拆为 `s<id>-a` / `s<id>-b`），避免单次贴太多镜头导致执行 Agent 漏镜或超时。
2. **完整本机绝对路径**：所有首帧图、参考图、输出目录均由 `export_handoff.py` / `export_html.py` 解析为真实存在的 Windows 本机绝对路径（例如 `D:\...\frames\storyboard_p4.png`、`D:\...\renders\s2\`）。
3. **严格命名契约**：每镜明确指定 `shot_p<panel_id>.mp4`（或 `shot_<shot_id>.mp4`），并要求执行 Agent 完成后返回「实际文件名 + 生成状态（成功/失败）」。
4. **分辨率上限提示**：如 WorkBuddy 上游通道支持 2K / 1080p，按项目需求在通用要求标明分辨率；后期合成阶段统一转码对齐。

---

## 4. 音频与字幕护栏

- `audio_gen.route == "external"` 或 `"none"`：任务书明确写入「不要生成音频（可静音输出），音频由后期独立制作」。
- `audio_gen.route == "native"`：任务书明确写入「开启原生音画同步，严格按提示词声景要求生成」。
- 字幕永远不进视频画面：强制写入「无水印、画面上不要任何文字」。
