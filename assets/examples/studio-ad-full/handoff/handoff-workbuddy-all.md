# WorkBuddy 任务包 · 光影之间

> 用法：WorkBuddy 切至「生成视频」模式 → **一键复制下方整段直接粘贴**即可。
> 目标模型/策略：`google-flow-omni1.2-flash` ｜ 输出目录：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\renders`

---

请生成以下 7 条镜头视频（**一条一条单独生成，不要拼接成一条**）：

**通用要求（全部镜头适用）**：
- 比例 16:9 ｜ 分辨率 720p ｜ 输出 MP4（H.264）｜ 无水印、画面上不要任何文字（字幕由后期烧录）
- 按镜头需要保留原生环境音（或静音），外部配乐/旁白由后期独立对轨
- 不要剪辑、不要调色、不要加转场或音轨：保留原始输出
- 每条镜头已标注优先级：「首帧保真」→ 优先走首帧锁定通道；「主体/产品还原」→ 优先走多参考通道
- 参考图按优先级顺序传入：第 1 张影响最强（若支持权重则按括号建议值；不支持权重则以先后顺序表达优先级）
- 输出文件请严格命名为 `shot_p1.mp4`、`shot_p2.mp4`、`shot_p3.mp4`、`shot_p4.mp4`、`shot_p5.mp4`、`shot_p6.mp4`、`shot_p7.mp4` 并放入目录：
  `D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\renders`
  （若无法自定义文件名，请集中放入该目录，并在回复中告知实际文件名对应关系）

---

## S01 → `shot_p1.mp4`（时长 6 秒）｜优先级：**首帧保真** ｜ 通道：`Frames to Video`

- **首帧图**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p1.png` ⚠️（磁盘未找到）
- **参考图（按优先级顺序传入）**：
  1. `D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p1.png`（Start Frame / `first_frame_p1`，建议权重 1.0） ⚠️（磁盘未找到）

**视频提示词（运动优先）**：
```
Slow hypnotic macro studio commercial shot (6s, 16:9). Starting from the exact first frame of the matte black titanium luxury smartwatch in pitch-black darkness, a single narrow 3200K warm golden rim beam glides smoothly from upper-right across the chamfered titanium bezel as the watch rotates a subtle 10 degrees on a silent motorized pedestal. Sparse golden dust motes drift gently through the dark air. Ultra-steady motion-control micro-dolly push-in, pure quiet studio ambience, no background music, no text.
```
- **负向提示词**：`fake logo, garbled text, 2D cartoon, extra fingers, shaky handheld camera, harsh multi-color neon`

---

## S02 → `shot_p2.mp4`（时长 4 秒）｜优先级：**主体/产品还原** ｜ 通道：`Reference to Video (Omni 1.2 Flash)`

- **首帧图**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p2.png` ⚠️（磁盘未找到）
- **参考图（按优先级顺序传入）**：
  1. `D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p2.png`（分镜图 (图1) / `first_frame_p2`，建议权重 1.0） ⚠️（磁盘未找到）
  2. `D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\prod_watch_hero.png`（Ingredient #1 / `prod_watch_hero_ref`，建议权重 0.95） ⚠️（磁盘未找到）

**视频提示词（运动优先）**：
```
Precision 100mm macro commercial shot (4s, 16:9). Exact composition from the first frame showing the unidirectional brushed black titanium watch crown against pure black. A crisp directional upper-right light beam sweeps smoothly across the fine CNC radial grooves, catching razor-sharp metallic highlights. Camera remains locked with minimal micro-parallax. Crisp subtle metallic studio foley, no background music, no text.
```
- **负向提示词**：`fake logo, garbled text, 2D cartoon, extra fingers, shaky handheld camera, harsh multi-color neon`

---

## S03 → `shot_p3.mp4`（时长 4 秒）｜优先级：**首帧保真** ｜ 通道：`Frames to Video`

- **首帧图**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p3.png` ⚠️（磁盘未找到）
- **参考图（按优先级顺序传入）**：
  1. `D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p3.png`（Start Frame / `first_frame_p3`，建议权重 1.0） ⚠️（磁盘未找到）

**视频提示词（运动优先）**：
```
Tactile 100mm macro study (4s, 16:9). Starting from the exact first frame of the dark brown Italian calfskin leather watch strap on pure black, soft diffused upper-right studio light glides slowly along the supple grain pores and saddle stitching, emphasizing warm luxury craftsmanship. Ultra-smooth slow micro-dolly glide. Faint tactile leather whisper, no background music, no text.
```
- **负向提示词**：`fake logo, garbled text, 2D cartoon, extra fingers, shaky handheld camera, harsh multi-color neon`

---

## S04 → `shot_p4.mp4`（时长 4 秒）｜优先级：**首帧保真** ｜ 通道：`Frames to Video`

- **首帧图**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p4.png` ⚠️（磁盘未找到）
- **参考图（按优先级顺序传入）**：
  1. `D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p4.png`（Start Frame / `first_frame_p4`，建议权重 1.0） ⚠️（磁盘未找到）

**视频提示词（运动优先）**：
```
Minimalist tech studio close-up (4s, 16:9). Locked on the exact first frame of the black titanium smartwatch face in pure black void. Over 2.5 seconds in silky slow motion, a delicate cool-blue 6500K optical breathing glow awakens smoothly along the inner sapphire crystal bevel while keeping the central dark glass clean for post UI compositing. Imperceptibly slow dolly pull-back. Subtle resonant low chime, no background music, no readable text.
```
- **负向提示词**：`fake logo, garbled text, 2D cartoon, extra fingers, shaky handheld camera, harsh multi-color neon`

---

## S05 → `shot_p5.mp4`（时长 4 秒）｜优先级：**主体/产品还原** ｜ 通道：`Reference to Video (Omni 1.2 Flash)`

- **首帧图**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p5.png` ⚠️（磁盘未找到）
- **参考图（按优先级顺序传入）**：
  1. `D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p5.png`（分镜图 (图1) / `first_frame_p5`，建议权重 1.0） ⚠️（磁盘未找到）
  2. `D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\prod_watch_hero.png`（Ingredient #1 / `prod_watch_hero_ref`，建议权重 0.95） ⚠️（磁盘未找到）

**视频提示词（运动优先）**：
```
Minimalist interaction studio shot (4s, 16:9). Starting from the exact first frame, a poised human index finger enters smoothly from lower-right and lightly taps the sapphire watch crystal once; a delicate cool blue-white optical reflection ripples briefly across the glass bevel before settling. Rock-steady 50mm studio camera, overhead softbox lighting on pure black background. Crisp gentle glass tap foley, no background music, no text.
```
- **负向提示词**：`fake logo, garbled text, 2D cartoon, extra fingers, shaky handheld camera, harsh multi-color neon`

---

## S06 → `shot_p6.mp4`（时长 4 秒）｜优先级：**主体/产品还原** ｜ 通道：`Reference to Video (Omni 1.2 Flash)`

- **首帧图**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p6.png` ⚠️（磁盘未找到）
- **参考图（按优先级顺序传入）**：
  1. `D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p6.png`（分镜图 (图1) / `first_frame_p6`，建议权重 1.0） ⚠️（磁盘未找到）
  2. `D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\prod_watch_hero.png`（Ingredient #1 / `prod_watch_hero_ref`，建议权重 0.95） ⚠️（磁盘未找到）
  3. `D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\ref_wrist_wear.png`（Ingredient #2 / `ref_wrist_wear`，建议权重 0.75） ⚠️（磁盘未找到）

**视频提示词（运动优先）**：
```
Haute commercial wrist shot (4s, 16:9). Starting from the exact first frame, a composed wrist clad in a tailored dark charcoal wool suit cuff rises slowly and gracefully from lower frame, turning gently by 15 degrees so overhead 4800K softbox light and a warm golden rim accent caress the black titanium bezel and sapphire glass, then holds steady in final 1 second. Smooth slow 85mm dolly push-in, subtle fabric brush foley, no background music, no text.
```
- **负向提示词**：`fake logo, garbled text, 2D cartoon, extra fingers, shaky handheld camera, harsh multi-color neon`

---

## S07 → `shot_p7.mp4`（时长 4 秒）｜优先级：**首帧保真** ｜ 通道：`Frames to Video`

- **首帧图**：`D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p7.png` ⚠️（磁盘未找到）
- **参考图（按优先级顺序传入）**：
  1. `D:\hermes workspace\muse video skill\assets\examples\studio-ad-full\frames\storyboard_p7.png`（Start Frame / `first_frame_p7`，建议权重 1.0） ⚠️（磁盘未找到）

**视频提示词（运动优先）**：
```
Symmetrical luxury hero product shot (4s, 16:9). Starting from the exact centered first frame on an invisible pedestal against a sleek charcoal-to-black studio backdrop, the black titanium smartwatch smoothly rotates the final 15 degrees into exact front-facing symmetry as delicate golden micro-dust drifts in a slow orbital trail around the bezel, then locks motionless for the final 1.5 seconds leaving the upper 15 percent pure black space completely clean for post vector logo lockup. Static 50mm studio camera, soft shimmering dust foley, no background music, no generated text or logo.
```
- **负向提示词**：`fake logo, garbled text, 2D cartoon, extra fingers, shaky handheld camera, harsh multi-color neon`

---

**完成后请回复**：全部 7 条视频的实际文件名、保存路径与生成状态（成功/失败）。