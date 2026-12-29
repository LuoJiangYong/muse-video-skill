# WorkBuddy 任务包 · Act 3 · 真相与开放收束（S07–S08）

> 用法：WorkBuddy 切至「生成视频」模式 → **一键复制下方整段直接粘贴**即可。
> 目标模型/策略：`doubao-seedance-2-0-260128` ｜ 输出目录：`D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\renders\act3`

---

请生成以下 2 条镜头视频（**一条一条单独生成，不要拼接成一条**）：

**通用要求（全部镜头适用）**：
- 比例 2.39:1 ｜ 分辨率 1080p ｜ 输出 MP4（H.264）｜ 无水印、画面上不要任何文字（字幕由后期烧录）
- 按镜头需要保留原生环境音（或静音），外部配乐/旁白由后期独立对轨
- 不要剪辑、不要调色、不要加转场或音轨：保留原始输出
- 每条镜头已标注优先级：「首帧保真」→ 优先走首帧锁定通道；「主体/产品还原」→ 优先走多参考通道
- 参考图按优先级顺序传入：第 1 张影响最强（若支持权重则按括号建议值；不支持权重则以先后顺序表达优先级）
- 输出文件请严格命名为 `shot_p7.mp4`、`shot_p8.mp4` 并放入目录：
  `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\renders\act3`
  （若无法自定义文件名，请集中放入该目录，并在回复中告知实际文件名对应关系）
- 保留末镜 2s 静态余量供 NLE 淡黑静默

---

## S07 → `shot_p7.mp4`（时长 10 秒）｜优先级：**首帧保真** ｜ 通道：`doubao-seedance-2-0-260128`

- **首帧图**：`D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p7.png` ⚠️（磁盘未找到）
- **参考图（按优先级顺序传入）**：
  1. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p7.png`（first_frame / `first_frame_p7`，建议权重 1.0） ⚠️（磁盘未找到）
  2. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_ochre_city.png`（reference_image_1 / `mood_ochre_city`，建议权重 0.6） ⚠️（磁盘未找到）
  3. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_workshop_blue.png`（reference_image_2 / `mood_workshop_blue`，建议权重 0.65） ⚠️（磁盘未找到）

**视频提示词（运动优先）**：
```
Shot 7 (10s). Locked wide interior-to-exterior shot looking past the cold steel-blue workbench out the narrow concrete window at night. Camera executes a steady slow pull-back revealing both the flickering console foreground and the colossal burning waste-processing complex on the distant horizon, where monumental 2400K warm amber fire glow illuminates one-third of the dark sky with slowly rising volumetric smoke plumes. Rising 40-to-80Hz terminal tone merging into distant low fire rumble.
```
- **负向提示词**：`2D anime, cel shading, neon pink cyberpunk cliché, readable gibberish text, watermark, shaky camera`

---

## S08 → `shot_p8.mp4`（时长 12 秒）｜优先级：**主体/产品还原** ｜ 通道：`doubao-seedance-2-0-260128`

- **首帧图**：`D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p8.png` ⚠️（磁盘未找到）
- **参考图（按优先级顺序传入）**：
  1. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p8.png`（first_frame / `first_frame_p8`，建议权重 1.0） ⚠️（磁盘未找到）
  2. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\char_kael_3view.png`（reference_image_1 / `char_kael_3view`，建议权重 0.9） ⚠️（磁盘未找到）
  3. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_workshop_blue.png`（reference_image_2 / `mood_workshop_blue`，建议权重 0.65） ⚠️（磁盘未找到）

**视频提示词（运动优先）**：
```
Shot 8 (12s). Locked static poetic medium shot from inside the empty concrete workshop framing the open apartment doorway on the left. The solitary man in dark charcoal jacket steps across the threshold and walks slowly away into thick glowing ochre dust fog until his silhouette gradually dissolves into haze; in sharp right-foreground focus on the workbench, a cracked memory chip remains bathed in flickering cold-blue light with drifting grey ash particles. Distant muffled exterior wind fading back to solitary terminal hum.
```
- **负向提示词**：`2D anime, cel shading, neon pink cyberpunk cliché, readable gibberish text, watermark, shaky camera`

---

**完成后请回复**：全部 2 条视频的实际文件名、保存路径与生成状态（成功/失败）。