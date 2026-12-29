# 生图指南 — Image Generation Guide

> **定位**：各场景提示词写法中枢 + 主流 AI 生图工具特性速查。专注「怎么写出可稳定驱动下游视频的高质量首帧与资产图」。
> **适用工具**：Google Nano Banana / 火山引擎 Seedream 5.5 / ComfyUI (Flux / SDXL) / ChatGPT Image / Midjourney / 即梦 (Jimeng)。
> **路由与命令**：选哪个模型 / 传哪几张参考图 / 实测命令行参数 → 见 `references/image-gen-routing.md`。
> **宪法约束**：凡顶层 `file_registry` 已有的角色/产品/实景参考图，严格遵守 `references/reference-image-over-text.md`（不重述参考图已有细节）。

---

## 2026 主流生图工具速查

| 工具 | 最佳用途 | Prompt 特点 | 推荐分辨率 | 关键注意 |
|------|---------|------------|-----------|---------|
| **Google Nano Banana**（`gemini-nano-banana-2.1`） | 商业实拍人像三视图、产品标准瓶与**精准中文包装贴标**、多轮参考编辑 | 自然语言，写实摄影极强，**无水印** | 1K–4K | 写实项目严禁混入 `concept art / Miyazaki` 等词防漂移 2D（见 `CAP-006`）；内置免费通道有配额冷却 |
| **Seedream 5.5**（`doubao-seedream-5-5-261028`） | 电影级实拍 VFX、流体焦散、**多参考图批量首帧连出** | 中英文自然语言，支持多 `ref:file://` 注入 | 2K–4K（16:9 实测 `2560x1440` PNG） | 加 `--watermark=false` 关闭右下角「AI生成」印记；批量生成须独立目录并立即改名 |
| **ComfyUI (Flux)** | 本地免费电影级静帧、LoRA 定制角色、ControlNet 精准构图 | 自然语言，光照与材质物理感强，无需堆砌负面词 | `1024×576` / `1344×768` | 需本地 GPU；角色跨镜需配合 LoRA 或 IP-Adapter/FaceID |
| **ChatGPT Image / GPT Image** | 对话式多轮改图、精准英文/版式文字渲染 | 自然语言对话迭代 | `1024×1024` / `1536×1024` | 商业摄影锐度与大片感略偏保守，适合排版与快速改图 |
| **Midjourney** | 前期风格探索、极端艺术化 Moodboard | 短语风格词 + `--ar` / `--sref` / `--cref` | 1K–2K | 商业产品包装文字与精确构图可控性较弱 |
| **即梦 (Jimeng)** | 中文语义与国风美学、社交媒体视觉 | 中文自然语言 | 1K–2K | 深度集成字节视频生态 |
| **ComfyUI (SDXL)** | 特定风格化 LoRA 生态 | 标签式 Prompt + 权重语法 + Negative Prompt | `1024×1024` + Hires Fix | 仅在依赖历史 SDXL LoRA 时选用；新项目优先 Flux 或云端多模态 |

---

## 核心 Prompt 模板

### 1. 电影级分镜首帧模板（面向下游视频驱动）

```text
[panel 编号]：[场景 slug]
[主体与起手势（已有参考图则仅写引用标识，不重述五官/服装）]，位于 [具体空间位置与物理路径]，
[环境与前中远景层次]，[物理光源与方向/色温 visual_cause]，[色调锚点]，
[景别 + 机位高度 + 构图法 + 焦段]，[画幅比例]，ARRI Alexa 实拍电影质感（或目标风格）
```

> **首帧可拍性自检（来自实战经验胶囊）**：
> - 轨道/载具镜头：确认单轨连续无自交断头，载具前方留足行驶行程（`CAP-001`）；
> - 滑行/入水镜头：主体位于上 1/3 高位起滑段，滑道末端与目标水面/落点透视直连（`CAP-002`）；
> - 复杂手部动作（拧盖/开盒/操作）：首帧直接摆好起手势，不要让手处于完全静止远端再靠视频模型补全（`CAP-007`）。

### 2. 角色三视图锚点模板（Phase 3.5 资产化）

```text
Commercial studio character turnaround sheet of [角色核心身份与年龄气质], three full-body views side by side (front view, 90-degree side profile view, back view), neutral studio backdrop (#ECEAE4), even softbox lighting, consistent face/hair/wardrobe across all three views, crisp fabric textures, photorealistic editorial photography, NO text, NO labels, NO watermark, [aspect_ratio]
```

### 3. 产品标准图与包装模板（Phase 3.5 资产化）

```text
Commercial studio hero product photograph of [产品形态与材质], exact label text reading "【精准文案】" printed cleanly on front label, [材质物理细节如凝露/拉丝金属/玻璃折射], 45-degree front hero angle, large softbox key light + clean rim highlight, neutral studio backdrop, razor-sharp typography, zero distortion, NO watermark, [aspect_ratio]
```

---

## 本地 ComfyUI 参数速查（仅本地工作流需要）

| 模型 | Steps | CFG | 分辨率 | Sampler / 备注 |
|------|-------|-----|--------|---------------|
| **Flux** | 20–28 | 3.5–5.0 | `1024×576` / `1344×768` | Euler / Simple 或 Beta；对 Negative Prompt 不敏感 |
| **SDXL** | 25–40 | 5.0–8.0 | `1024×1024`（非 1:1 需 Hires Fix 1.5–2×） | DPM++ 2M Karras；需配精简 Negative Prompt |

### 精简负面约束（仅在模型支持或出现特定伪影时追加）

- **通用去伪影**：`watermark, logo overlay, deformed hands, extra fingers, distorted text, blurry product, plastic skin`
- **写实项目防 2D 漂移**：`anime, 2D illustration, cel shading, hand-drawn outlines, cartoon, concept art painting`

---

## 提示词质量检查

- [ ] **物理光因具体**：写清光源方向、色温与质地（来自 Art Director `visual_cause`），拒绝“good lighting”
- [ ] **遵守参考图不重述**：参考图已锁定的五官/服装/建筑不再用大段文字重复描述
- [ ] **拒绝咒语堆砌**：画质/机身词 ≤ 3 个，杜绝 `8K, masterpiece, ultra detailed, trending on artstation` 垃圾词堆叠
- [ ] **动线与拓扑可拍**：首帧主体位置、起手势、路径连续性满足下游 4–8 秒视频运动空间
- [ ] **中文文字精准**：需渲染文字的包装/标牌优先路由 Nano Banana 并明确用引号锁定逐字文案
