# Web 工作台操作卡 — 光影之间

> **目标工作台/模型**：`google-flow-omni1.2-flash` ｜ **比例**：`16:9` ｜ **总镜数**：7
> **引用素材统计**：共 9 张唯一素材（2 张全局 Ingredients + 7 张分镜首/尾帧 · 累计 11 镜次引用）
> **视频输出根目录**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\renders`
> **Web 沙盒实测动线（S01 10/10 验证）**：① 将主角三视图建入左侧「角色」，全选 `frames/` 其余图片批量拖入「库」；② 对话框附「分镜图 + 角色卡/产品图（总计 ≤3 项）」直接粘贴下方 **Flow 对话指令** 发送（Omni 1.2 Flash 720p 约 3 点/秒，首次可点「在项目中一律批准」）；③ 成片后右上角直接下载 **`1080p 已高清重塑`**。

---

## Step 0 · 批量入库与全局参考清单（2 张全局 Ingredients）

1. **`prod_watch_hero_ref`**（product_anchor · 用于 S02, S05, S06） ⚠️ 磁盘未找到
   - 本地路径：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\prod_watch_hero.png`
2. **`ref_wrist_wear`**（scene_mood · 用于 S06） ⚠️ 磁盘未找到
   - 本地路径：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\ref_wrist_wear.png`

> 另有 **7 张分镜首/尾帧**，在下方逐镜卡片中按镜上传。

---

## Step 1..N · 逐镜操作卡

### [ ] S01 · 6s · 模式：`Frames to Video` · 素材：共 1 张（首帧 1 + 参考 0）

- **Start Frame 路径**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p1.png`
- **参数**：比例 `16:9` ｜ 时长 `6s` ｜ 生成 `720p` → 下载 **`1080p 已高清重塑`** ｜ 音频：按镜头需要保留原生环境音（或静音），外部配乐/旁白由后期独立对轨
- **完整输出路径**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\renders\s1\shot_p1.mp4`（目录：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\renders\s1`）

**一键复制 Flow 对话指令（直接粘贴发送，零反问）**：
```
请以附图作为首帧图（首帧图生视频模式，Omni 1.2 Flash），生成 6 秒 16:9 720p 视频（1 个）：

Slow hypnotic macro studio commercial shot (6s, 16:9). Starting from the exact first frame of the matte black titanium luxury smartwatch in pitch-black darkness, a single narrow 3200K warm golden rim beam glides smoothly from upper-right across the chamfered titanium bezel as the watch rotates a subtle 10 degrees on a silent motorized pedestal. Sparse golden dust motes drift gently through the dark air. Ultra-steady motion-control micro-dolly push-in, pure quiet studio ambience, no background music, no text.
```

### [ ] S02 · 4s · 模式：`Reference to Video (Omni 1.2 Flash)` · 素材：共 2 张（首帧 1 + 参考 1）

- **Start Frame 路径**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p2.png`
- **同传角色/产品参考（与分镜图合计 ≤3 项，本镜附 1 项）**：
  1. `prod_watch_hero_ref` → `D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\prod_watch_hero.png`
- **参数**：比例 `16:9` ｜ 时长 `4s` ｜ 生成 `720p` → 下载 **`1080p 已高清重塑`** ｜ 音频：按镜头需要保留原生环境音（或静音），外部配乐/旁白由后期独立对轨
- **完整输出路径**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\renders\s2\shot_p2.mp4`（目录：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\renders\s2`）

**一键复制 Flow 对话指令（直接粘贴发送，零反问）**：
```
请使用参考图生视频模式（Omni 1.2 Flash），严格保持第一张分镜图的构图、机位与光影，并结合附带的角色/产品参考图保持外观一致，生成 4 秒 16:9 720p 视频（1 个）：

Precision 100mm macro commercial shot (4s, 16:9). Exact composition from the first frame showing the unidirectional brushed black titanium watch crown against pure black. A crisp directional upper-right light beam sweeps smoothly across the fine CNC radial grooves, catching razor-sharp metallic highlights. Camera remains locked with minimal micro-parallax. Crisp subtle metallic studio foley, no background music, no text.
```

### [ ] S03 · 4s · 模式：`Frames to Video` · 素材：共 1 张（首帧 1 + 参考 0）

- **Start Frame 路径**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p3.png`
- **参数**：比例 `16:9` ｜ 时长 `4s` ｜ 生成 `720p` → 下载 **`1080p 已高清重塑`** ｜ 音频：按镜头需要保留原生环境音（或静音），外部配乐/旁白由后期独立对轨
- **完整输出路径**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\renders\s2\shot_p3.mp4`（目录：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\renders\s2`）

**一键复制 Flow 对话指令（直接粘贴发送，零反问）**：
```
请以附图作为首帧图（首帧图生视频模式，Omni 1.2 Flash），生成 4 秒 16:9 720p 视频（1 个）：

Tactile 100mm macro study (4s, 16:9). Starting from the exact first frame of the dark brown Italian calfskin leather watch strap on pure black, soft diffused upper-right studio light glides slowly along the supple grain pores and saddle stitching, emphasizing warm luxury craftsmanship. Ultra-smooth slow micro-dolly glide. Faint tactile leather whisper, no background music, no text.
```

### [ ] S04 · 4s · 模式：`Frames to Video` · 素材：共 1 张（首帧 1 + 参考 0）

- **Start Frame 路径**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p4.png`
- **参数**：比例 `16:9` ｜ 时长 `4s` ｜ 生成 `720p` → 下载 **`1080p 已高清重塑`** ｜ 音频：按镜头需要保留原生环境音（或静音），外部配乐/旁白由后期独立对轨
- **完整输出路径**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\renders\s3\shot_p4.mp4`（目录：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\renders\s3`）

**一键复制 Flow 对话指令（直接粘贴发送，零反问）**：
```
请以附图作为首帧图（首帧图生视频模式，Omni 1.2 Flash），生成 4 秒 16:9 720p 视频（1 个）：

Minimalist tech studio close-up (4s, 16:9). Locked on the exact first frame of the black titanium smartwatch face in pure black void. Over 2.5 seconds in silky slow motion, a delicate cool-blue 6500K optical breathing glow awakens smoothly along the inner sapphire crystal bevel while keeping the central dark glass clean for post UI compositing. Imperceptibly slow dolly pull-back. Subtle resonant low chime, no background music, no readable text.
```

### [ ] S05 · 4s · 模式：`Reference to Video (Omni 1.2 Flash)` · 素材：共 2 张（首帧 1 + 参考 1）

- **Start Frame 路径**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p5.png`
- **同传角色/产品参考（与分镜图合计 ≤3 项，本镜附 1 项）**：
  1. `prod_watch_hero_ref` → `D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\prod_watch_hero.png`
- **参数**：比例 `16:9` ｜ 时长 `4s` ｜ 生成 `720p` → 下载 **`1080p 已高清重塑`** ｜ 音频：按镜头需要保留原生环境音（或静音），外部配乐/旁白由后期独立对轨
- **完整输出路径**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\renders\s3\shot_p5.mp4`（目录：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\renders\s3`）

**一键复制 Flow 对话指令（直接粘贴发送，零反问）**：
```
请使用参考图生视频模式（Omni 1.2 Flash），严格保持第一张分镜图的构图、机位与光影，并结合附带的角色/产品参考图保持外观一致，生成 4 秒 16:9 720p 视频（1 个）：

Minimalist interaction studio shot (4s, 16:9). Starting from the exact first frame, a poised human index finger enters smoothly from lower-right and lightly taps the sapphire watch crystal once; a delicate cool blue-white optical reflection ripples briefly across the glass bevel before settling. Rock-steady 50mm studio camera, overhead softbox lighting on pure black background. Crisp gentle glass tap foley, no background music, no text.
```

### [ ] S06 · 4s · 模式：`Reference to Video (Omni 1.2 Flash)` · 素材：共 3 张（首帧 1 + 参考 2）

- **Start Frame 路径**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p6.png`
- **同传角色/产品参考（与分镜图合计 ≤3 项，本镜附 2 项）**：
  1. `prod_watch_hero_ref` → `D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\prod_watch_hero.png`
  2. `ref_wrist_wear` → `D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\ref_wrist_wear.png`
- **参数**：比例 `16:9` ｜ 时长 `4s` ｜ 生成 `720p` → 下载 **`1080p 已高清重塑`** ｜ 音频：按镜头需要保留原生环境音（或静音），外部配乐/旁白由后期独立对轨
- **完整输出路径**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\renders\s4\shot_p6.mp4`（目录：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\renders\s4`）

**一键复制 Flow 对话指令（直接粘贴发送，零反问）**：
```
请使用参考图生视频模式（Omni 1.2 Flash），严格保持第一张分镜图的构图、机位与光影，并结合附带的角色/产品参考图保持外观一致，生成 4 秒 16:9 720p 视频（1 个）：

Haute commercial wrist shot (4s, 16:9). Starting from the exact first frame, a composed wrist clad in a tailored dark charcoal wool suit cuff rises slowly and gracefully from lower frame, turning gently by 15 degrees so overhead 4800K softbox light and a warm golden rim accent caress the black titanium bezel and sapphire glass, then holds steady in final 1 second. Smooth slow 85mm dolly push-in, subtle fabric brush foley, no background music, no text.
```

### [ ] S07 · 4s · 模式：`Frames to Video` · 素材：共 1 张（首帧 1 + 参考 0）

- **Start Frame 路径**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p7.png`
- **参数**：比例 `16:9` ｜ 时长 `4s` ｜ 生成 `720p` → 下载 **`1080p 已高清重塑`** ｜ 音频：按镜头需要保留原生环境音（或静音），外部配乐/旁白由后期独立对轨
- **完整输出路径**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\renders\s5\shot_p7.mp4`（目录：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\renders\s5`）

**一键复制 Flow 对话指令（直接粘贴发送，零反问）**：
```
请以附图作为首帧图（首帧图生视频模式，Omni 1.2 Flash），生成 4 秒 16:9 720p 视频（1 个）：

Symmetrical luxury hero product shot (4s, 16:9). Starting from the exact centered first frame on an invisible pedestal against a sleek charcoal-to-black studio backdrop, the black titanium smartwatch smoothly rotates the final 15 degrees into exact front-facing symmetry as delicate golden micro-dust drifts in a slow orbital trail around the bezel, then locks motionless for the final 1.5 seconds leaving the upper 15 percent pure black space completely clean for post vector logo lockup. Static 50mm studio camera, soft shimmering dust foley, no background music, no generated text or logo.
```

---

## Step 末尾 · 时间轴拼装 / SceneBuilder 衔接

- **衔接策略**：`independent_cuts`
- S01 (6s→裁5s) → 光传递硬切 S02 (4s)
- S02 → 0.3s 眨眼黑帧 S03 (4s)
- S03 → 正面位置匹配 S04 (4s)
- S04 → 顺切交互 S05 (4s)
- S05 → 0.5s 暗场柔化 S06 (4s)
- S06 → 金色微尘延续 S07 (4s) + HyperFrames 矢量 Logo & 字幕叠层