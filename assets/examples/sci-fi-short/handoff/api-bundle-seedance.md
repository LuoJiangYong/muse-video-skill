# API / CLI 编译工程包 — 最后的记忆贩

> **目标模型**：`doubao-seedance-2-0-260128` ｜ **方言适配器**：`seedance` ｜ **执行通道**：`official` ｜ **状态**：`measured`
> **边界说明**：本文件仅含待执行的命令与 JSON 载荷文本，请审阅成本与路径后再手动执行。

---

## S01（12s · 1080p · 预估成本：~¥17.4 (12s · 1080p)）

- **Endpoint**：`https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks`
- **关联本机素材**：
  - `first_frame` (`first_frame_p1`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p1.png`
  - `reference_image_1` (`mood_ochre_city`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_ochre_city.png`

**Step 1 · 资产上传前置命令**：
```bash
先将 frames/storyboard_p1.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.first_frame_p1.file_id
先将 frames/mood_ochre_city.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.mood_ochre_city.file_id
```

**执行命令 / API 载荷**：
```bash
arkcli video generate --model doubao-seedance-2-0-260128 --prompt "Shot 1 (12s, 2.39:1 crop in 16:9). Locked first frame of monumental brutalist dystopian megastructures under thick 3000K ochre dust haze. Camera performs an ultra-slow majestic dol..." --extra-body '{"ratio": "16:9", "duration": 12, "resolution": "1080p", "generate_audio": true, "watermark": false}'
```

---

## S02（12s · 1080p · 预估成本：~¥17.4 (12s · 1080p)）

- **Endpoint**：`https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks`
- **关联本机素材**：
  - `first_frame` (`first_frame_p2`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p2.png`
  - `reference_image_1` (`char_kael_3view`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\char_kael_3view.png`
  - `reference_image_2` (`mood_workshop_blue`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_workshop_blue.png`

**Step 1 · 资产上传前置命令**：
```bash
先将 frames/storyboard_p2.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.first_frame_p2.file_id
先将 frames/char_kael_3view.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.char_kael_3view.file_id
先将 frames/mood_workshop_blue.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.mood_workshop_blue.file_id
```

**执行命令 / API 载荷**：
```bash
arkcli video generate --model doubao-seedance-2-0-260128 --prompt "Shot 2 (12s). Locked first frame inside the bare-concrete workshop lit solely by a 6500K cold steel-blue neural terminal. Camera holds static for 4 seconds then glides in an imperc..." --extra-body '{"ratio": "16:9", "duration": 12, "resolution": "1080p", "generate_audio": true, "watermark": false}'
```

---

## S03（10s · 1080p · 预估成本：~¥14.5 (10s · 1080p)）

- **Endpoint**：`https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks`
- **关联本机素材**：
  - `first_frame` (`first_frame_p3`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p3.png`
  - `reference_image_1` (`mood_green_memory`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_green_memory.png`

**Step 1 · 资产上传前置命令**：
```bash
先将 frames/storyboard_p3.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.first_frame_p3.file_id
先将 frames/mood_green_memory.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.mood_green_memory.file_id
```

**执行命令 / API 载荷**：
```bash
arkcli video generate --model doubao-seedance-2-0-260128 --prompt "Shot 3 (10s). Subjective POV memory playback transitioning from faded grey analog haze through a brief 0.3s horizontal scanline tear into a vivid sunlit real green oak tree swaying..." --extra-body '{"ratio": "16:9", "duration": 10, "resolution": "1080p", "generate_audio": true, "watermark": false}'
```

---

## S04（10s · 1080p · 预估成本：~¥14.5 (10s · 1080p)）

- **Endpoint**：`https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks`
- **关联本机素材**：
  - `first_frame` (`first_frame_p4`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p4.png`
  - `reference_image_1` (`mood_ochre_city`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_ochre_city.png`
  - `reference_image_2` (`mood_workshop_blue`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_workshop_blue.png`

**Step 1 · 资产上传前置命令**：
```bash
先将 frames/storyboard_p4.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.first_frame_p4.file_id
先将 frames/mood_ochre_city.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.mood_ochre_city.file_id
先将 frames/mood_workshop_blue.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.mood_workshop_blue.file_id
```

**执行命令 / API 载荷**：
```bash
arkcli video generate --model doubao-seedance-2-0-260128 --prompt "Shot 4 (10s). Locked first frame looking out through the narrow concrete workshop window at dusk. Camera pushes slowly toward the window then tilts slightly upward. Outside, a colo..." --extra-body '{"ratio": "16:9", "duration": 10, "resolution": "1080p", "generate_audio": true, "watermark": false}'
```

---

## S05（12s · 1080p · 预估成本：~¥17.4 (12s · 1080p)）

- **Endpoint**：`https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks`
- **关联本机素材**：
  - `first_frame` (`first_frame_p5`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p5.png`
  - `reference_image_1` (`char_kael_3view`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\char_kael_3view.png`
  - `reference_image_2` (`mood_workshop_blue`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_workshop_blue.png`

**Step 1 · 资产上传前置命令**：
```bash
先将 frames/storyboard_p5.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.first_frame_p5.file_id
先将 frames/char_kael_3view.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.char_kael_3view.file_id
先将 frames/mood_workshop_blue.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.mood_workshop_blue.file_id
```

**执行命令 / API 载荷**：
```bash
arkcli video generate --model doubao-seedance-2-0-260128 --prompt "Shot 5 (12s). Locked extreme close-up of the gaunt 40-year-old man's weathered bloodshot eyes lit from below by 6500K cold steel-blue terminal light, f/1.4 shallow depth of field a..." --extra-body '{"ratio": "16:9", "duration": 12, "resolution": "1080p", "generate_audio": true, "watermark": false}'
```

---

## S06（10s · 1080p · 预估成本：~¥14.5 (10s · 1080p)）

- **Endpoint**：`https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks`
- **关联本机素材**：
  - `first_frame` (`first_frame_p6`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p6.png`
  - `reference_image_1` (`prop_holo_projector_ref`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\prop_holo_projector.png`
  - `reference_image_2` (`mood_workshop_blue`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_workshop_blue.png`

**Step 1 · 资产上传前置命令**：
```bash
先将 frames/storyboard_p6.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.first_frame_p6.file_id
先将 frames/prop_holo_projector.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.prop_holo_projector_ref.file_id
先将 frames/mood_workshop_blue.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.mood_workshop_blue.file_id
```

**执行命令 / API 载荷**：
```bash
arkcli video generate --model doubao-seedance-2-0-260128 --prompt "Shot 6 (10s). Locked 100mm macro shot of scarred weathered hands holding the rusted vintage cylindrical projector pulled from a concrete wall crack. Camera performs a slow micro-do..." --extra-body '{"ratio": "16:9", "duration": 10, "resolution": "1080p", "generate_audio": true, "watermark": false}'
```

---

## S07（10s · 1080p · 预估成本：~¥14.5 (10s · 1080p)）

- **Endpoint**：`https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks`
- **关联本机素材**：
  - `first_frame` (`first_frame_p7`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p7.png`
  - `reference_image_1` (`mood_ochre_city`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_ochre_city.png`
  - `reference_image_2` (`mood_workshop_blue`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_workshop_blue.png`

**Step 1 · 资产上传前置命令**：
```bash
先将 frames/storyboard_p7.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.first_frame_p7.file_id
先将 frames/mood_ochre_city.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.mood_ochre_city.file_id
先将 frames/mood_workshop_blue.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.mood_workshop_blue.file_id
```

**执行命令 / API 载荷**：
```bash
arkcli video generate --model doubao-seedance-2-0-260128 --prompt "Shot 7 (10s). Locked wide interior-to-exterior shot looking past the cold steel-blue workbench out the narrow concrete window at night. Camera executes a steady slow pull-back reve..." --extra-body '{"ratio": "16:9", "duration": 10, "resolution": "1080p", "generate_audio": true, "watermark": false}'
```

---

## S08（12s · 1080p · 预估成本：~¥17.4 (12s · 1080p)）

- **Endpoint**：`https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks`
- **关联本机素材**：
  - `first_frame` (`first_frame_p8`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\storyboard_p8.png`
  - `reference_image_1` (`char_kael_3view`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\char_kael_3view.png`
  - `reference_image_2` (`mood_workshop_blue`) → `D:\hermes workspace\muse video skill\assets\examples\sci-fi-short\frames\mood_workshop_blue.png`

**Step 1 · 资产上传前置命令**：
```bash
先将 frames/storyboard_p8.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.first_frame_p8.file_id
先将 frames/char_kael_3view.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.char_kael_3view.file_id
先将 frames/mood_workshop_blue.png 上传至 Volcengine Files API 获取 file_id 并回填 file_registry.mood_workshop_blue.file_id
```

**执行命令 / API 载荷**：
```bash
arkcli video generate --model doubao-seedance-2-0-260128 --prompt "Shot 8 (12s). Locked static poetic medium shot from inside the empty concrete workshop framing the open apartment doorway on the left. The solitary man in dark charcoal jacket step..." --extra-body '{"ratio": "16:9", "duration": 12, "resolution": "1080p", "generate_audio": true, "watermark": false}'
```
