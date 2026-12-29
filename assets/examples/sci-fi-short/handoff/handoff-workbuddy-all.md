# WorkBuddy 任务包 · 最后的记忆贩

> 用法：WorkBuddy 切至「生成视频」模式 → **一键复制下方整段直接粘贴**即可。
> 目标模型/策略：`doubao-seedance-2-0-260128` ｜ 输出目录：`D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\renders`

---

请生成以下 8 条镜头视频（**一条一条单独生成，不要拼接成一条**）：

**通用要求（全部镜头适用）**：
- 比例 2.39:1 ｜ 分辨率 1080p ｜ 输出 MP4（H.264）｜ 无水印、画面上不要任何文字（字幕由后期烧录）
- 按镜头需要保留原生环境音（或静音），外部配乐/旁白由后期独立对轨
- 不要剪辑、不要调色、不要加转场或音轨：保留原始输出
- 每条镜头已标注优先级：「首帧保真」→ 优先走首帧锁定通道；「主体/产品还原」→ 优先走多参考通道
- 参考图按优先级顺序传入：第 1 张影响最强（若支持权重则按括号建议值；不支持权重则以先后顺序表达优先级）
- 输出文件请严格命名为 `shot_p1.mp4`、`shot_p2.mp4`、`shot_p3.mp4`、`shot_p4.mp4`、`shot_p5.mp4`、`shot_p6.mp4`、`shot_p7.mp4`、`shot_p8.mp4` 并放入目录：
  `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\renders`
  （若无法自定义文件名，请集中放入该目录，并在回复中告知实际文件名对应关系）

---

## S01 → `shot_p1.mp4`（时长 12 秒）｜优先级：**首帧保真** ｜ 通道：`doubao-seedance-2-0-260128`

- **首帧图**：`D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p1.png` ⚠️（磁盘未找到）
- **参考图（按优先级顺序传入）**：
  1. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p1.png`（first_frame / `first_frame_p1`，建议权重 1.0） ⚠️（磁盘未找到）
  2. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_ochre_city.png`（reference_image_1 / `mood_ochre_city`，建议权重 0.6） ⚠️（磁盘未找到）

**视频提示词（运动优先）**：
```
Shot 1 (12s, 2.39:1 crop in 16:9). Locked first frame of monumental brutalist dystopian megastructures under thick 3000K ochre dust haze. Camera performs an ultra-slow majestic dolly-in combined with a subtle downward tilt over 12 seconds, moving from the decaying skyline and flickering scanline hologram billboard down toward a solitary cold steel-blue window on a lower concrete facade. Tiny battered flying vehicles drift lazily between towers while grey ash motes float through volumetric haze. Low industrial sub-bass wind and distant engine hum, no background music.
```
- **负向提示词**：`2D anime, cel shading, neon pink cyberpunk cliché, readable gibberish text, watermark, shaky camera`

---

## S02 → `shot_p2.mp4`（时长 12 秒）｜优先级：**主体/产品还原** ｜ 通道：`doubao-seedance-2-0-260128`

- **首帧图**：`D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p2.png` ⚠️（磁盘未找到）
- **参考图（按优先级顺序传入）**：
  1. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p2.png`（first_frame / `first_frame_p2`，建议权重 1.0） ⚠️（磁盘未找到）
  2. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\char_kael_3view.png`（reference_image_1 / `char_kael_3view`，建议权重 0.9） ⚠️（磁盘未找到）
  3. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_workshop_blue.png`（reference_image_2 / `mood_workshop_blue`，建议权重 0.65） ⚠️（磁盘未找到）

**视频提示词（运动优先）**：
```
Shot 2 (12s). Locked first frame inside the bare-concrete workshop lit solely by a 6500K cold steel-blue neural terminal. Camera holds static for 4 seconds then glides in an imperceptibly slow dolly push toward the workbench. Seen strictly from behind, the gaunt man in dark grey utility jacket carefully cleans a translucent memory chip with a precision probe and inserts it into the terminal slot; a tiny crisp blue-white contact spark flashes and soft blue data ripples dance across the cracked concrete wall. Quiet 40Hz terminal hum and crisp metallic click.
```
- **负向提示词**：`2D anime, cel shading, neon pink cyberpunk cliché, readable gibberish text, watermark, shaky camera`

---

## S03 → `shot_p3.mp4`（时长 10 秒）｜优先级：**自由生成** ｜ 通道：`doubao-seedance-2-0-260128`

- **首帧图**：`D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p3.png` ⚠️（磁盘未找到）
- **参考图（按优先级顺序传入）**：
  1. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p3.png`（first_frame / `first_frame_p3`，建议权重 1.0） ⚠️（磁盘未找到）
  2. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_green_memory.png`（reference_image_1 / `mood_green_memory`，建议权重 0.55） ⚠️（磁盘未找到）

**视频提示词（全量视觉）**：
```
Shot 3 (10s). Subjective POV memory playback transitioning from faded grey analog haze through a brief 0.3s horizontal scanline tear into a vivid sunlit real green oak tree swaying beneath a clear natural cobalt-blue sky in direct 5500K warm sunlight. Gentle organic handheld breathing feel, subtle vintage film chromatic aberration near edges. Pure dry recording of wind rustling through real tree leaves before ending in an abrupt static burst.
```
- **负向提示词**：`2D anime, cel shading, neon pink cyberpunk cliché, readable gibberish text, watermark, shaky camera`

---

## S04 → `shot_p4.mp4`（时长 10 秒）｜优先级：**首帧保真** ｜ 通道：`doubao-seedance-2-0-260128`

- **首帧图**：`D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p4.png` ⚠️（磁盘未找到）
- **参考图（按优先级顺序传入）**：
  1. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p4.png`（first_frame / `first_frame_p4`，建议权重 1.0） ⚠️（磁盘未找到）
  2. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_ochre_city.png`（reference_image_1 / `mood_ochre_city`，建议权重 0.6） ⚠️（磁盘未找到）
  3. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_workshop_blue.png`（reference_image_2 / `mood_workshop_blue`，建议权重 0.65） ⚠️（磁盘未找到）

**视频提示词（运动优先）**：
```
Shot 4 (10s). Locked first frame looking out through the narrow concrete workshop window at dusk. Camera pushes slowly toward the window then tilts slightly upward. Outside, a colossal brutalist monolith fills 70 percent of the frame as a gigantic mechanical maintenance arm creeps imperceptibly across the concrete wall, casting a slow moving shadow into the room while ochre twilight deepens toward dark slate blue and red aviation beacons blink softly. Deep 25Hz metallic structure groan.
```
- **负向提示词**：`2D anime, cel shading, neon pink cyberpunk cliché, readable gibberish text, watermark, shaky camera`

---

## S05 → `shot_p5.mp4`（时长 12 秒）｜优先级：**主体/产品还原** ｜ 通道：`doubao-seedance-2-0-260128`

- **首帧图**：`D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p5.png` ⚠️（磁盘未找到）
- **参考图（按优先级顺序传入）**：
  1. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p5.png`（first_frame / `first_frame_p5`，建议权重 1.0） ⚠️（磁盘未找到）
  2. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\char_kael_3view.png`（reference_image_1 / `char_kael_3view`，建议权重 0.9） ⚠️（磁盘未找到）
  3. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_workshop_blue.png`（reference_image_2 / `mood_workshop_blue`，建议权重 0.65） ⚠️（磁盘未找到）

**视频提示词（运动优先）**：
```
Shot 5 (12s). Locked extreme close-up of the gaunt 40-year-old man's weathered bloodshot eyes lit from below by 6500K cold steel-blue terminal light, f/1.4 shallow depth of field against blurred concrete. Camera remains rock-steady while his pupils subtly widen in quiet existential shock, catching a faint luminous emerald-green memory reflection across the cornea; fine dust motes drift slowly across the blue light cone. Tense low terminal hum cutting abruptly to silence.
```
- **负向提示词**：`2D anime, cel shading, neon pink cyberpunk cliché, readable gibberish text, watermark, shaky camera`

---

## S06 → `shot_p6.mp4`（时长 10 秒）｜优先级：**主体/产品还原** ｜ 通道：`doubao-seedance-2-0-260128`

- **首帧图**：`D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p6.png` ⚠️（磁盘未找到）
- **参考图（按优先级顺序传入）**：
  1. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p6.png`（first_frame / `first_frame_p6`，建议权重 1.0） ⚠️（磁盘未找到）
  2. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\prop_holo_projector.png`（reference_image_1 / `prop_holo_projector_ref`，建议权重 0.85） ⚠️（磁盘未找到）
  3. `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_workshop_blue.png`（reference_image_2 / `mood_workshop_blue`，建议权重 0.65） ⚠️（磁盘未找到）

**视频提示词（运动优先）**：
```
Shot 6 (10s). Locked 100mm macro shot of scarred weathered hands holding the rusted vintage cylindrical projector pulled from a concrete wall crack. Camera performs a slow micro-dolly forward as his thumb clicks the mechanical switch; unstable pale botanical-green volumetric hologram light with horizontal scanlines and subtle chromatic flicker ignites upward, casting uneven striped green glow across his scarred knuckles and cracked concrete. Crisp switch click and faint fluorescent hum.
```
- **负向提示词**：`2D anime, cel shading, neon pink cyberpunk cliché, readable gibberish text, watermark, shaky camera`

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

**完成后请回复**：全部 8 条视频的实际文件名、保存路径与生成状态（成功/失败）。