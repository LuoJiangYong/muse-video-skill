# WorkBuddy 任务包 · Act 1 · 世界建立与记忆发现（S01–S03）

> 用法：WorkBuddy 切至「生成视频」模式 → **一键复制下方整段直接粘贴**即可。
> 目标模型/策略：`doubao-seedance-2-0-260128` ｜ 输出目录：`D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\renders\act1`

---

请生成以下 3 条镜头视频（**一条一条单独生成，不要拼接成一条**）：

**通用要求（全部镜头适用）**：
- 比例 2.39:1 ｜ 分辨率 1080p ｜ 输出 MP4（H.264）｜ 无水印、画面上不要任何文字（字幕由后期烧录）
- 按镜头需要保留原生环境音（或静音），外部配乐/旁白由后期独立对轨
- 不要剪辑、不要调色、不要加转场或音轨：保留原始输出
- 每条镜头已标注优先级：「首帧保真」→ 优先走首帧锁定通道；「主体/产品还原」→ 优先走多参考通道
- 参考图按优先级顺序传入：第 1 张影响最强（若支持权重则按括号建议值；不支持权重则以先后顺序表达优先级）
- 输出文件请严格命名为 `shot_p1.mp4`、`shot_p2.mp4`、`shot_p3.mp4` 并放入目录：
  `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\renders\act1`
  （若无法自定义文件名，请集中放入该目录，并在回复中告知实际文件名对应关系）
- 统一 16:9 1080p 出片，后期统一加 2.39:1 遮幅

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

**完成后请回复**：全部 3 条视频的实际文件名、保存路径与生成状态（成功/失败）。