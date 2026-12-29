# Phase 8 拍片复盘与局部修复决策矩阵（Repair Decision Matrix）

> **运行时依赖**：Phase 8 下游出片复盘时加载，配合 `scripts/take_review.py`（确定性生成 `renders/take-log.csv` 并诊断修片路由）使用。
> **铁律**：Muse Video 永不自动调用付费 API 重跑，只产出精准根因诊断、最小算力损耗修片方案与 v2 局部修正指令。

---

## 一、三大修片路由决策树（省钱与保画质核心法则）

面对一条已生成的 AI 视频样片（Take），严禁无脑盲目「点重新生成 5 遍」或盲目「反复 Video Edit」，先按缺陷类型归类至唯一最优路由：

| 路由代码 | 策略名称 | 额外算力成本 | 适用缺陷（`defect_code`） | 执行动作与硬红线 |
|---|---|---|---|---|
| **`KEEP`** | 直接定稿入剪辑 | 0 | `none` | 锁定为最终采用镜头，进入 NLE 时间轴（`--format fcpxml/jianying/hyperframes`） |
| **`TRIM_ONLY`** | ✂️ 剪辑裁切保留 | **0（最优先）** | `tail_glitch` / `head_stiff` / `pacing_too_long` | 前 0.5s 起势僵硬或尾段 1s 畸变、但中段 2.5–3.5s 表演/光影极佳 → **严禁重生成**，在 `take-log.csv` 填入 `usable_in_s` / `usable_out_s`，导出 FCPXML/剪映时自动裁切（见 `ANTI-004`） |
| **`VIDEO_EDIT`** | 🎨 原片局部微调 | 低 | `color_temp_shift` / `minor_artifact` / `light_polish` | 运动轨迹完美，仅需微调局部色温、去掉边缘小杂物或轻微补光 → 可在 Flow/Kling 做原片局部编辑（**绝不用 Video Edit 强改运动轨迹，避免光流锁死 `CAP-004`**） |
| **`REGEN_VIDEO`** | 🔄 保留首帧重跑视频 | 中 | `hand_morph` / `ref_contamination` / `camera_drift` / `label_garble` | 首帧本身合格，仅视频动态漂移 → 核对参考图洁净度（`CAP-003`）、切换纯首帧 vs 参考图通道（`CAP-005`）或收紧运动动词幅度后重跑 |
| **`REGEN_FRAME`** | 🛠 重画首帧再出片 | 高（治本） | `track_deadend` / `style_2d_drift` / `axis_jump` / `wrong_pose_start` | 首帧几何拓扑有死胡同（`CAP-001/002`）、混入 2D 词（`CAP-006`）、越轴（`ANTI-005`）或精细动作缺起手势（`CAP-007`）→ **必须先修正首帧再跑视频**，重跑裸视频 10 遍也救不回 |

---

## 二、标准缺陷代码表（`defect_code`）

| `defect_code` | 中文含义 | 默认路由 | 关联胶囊 / 法医档案 |
|---|---|---|---|
| `none` | 完美可用 | `KEEP` | — |
| `tail_glitch` | 仅尾段（最后 0.8–1.5s）轻微畸变或物体闪烁 | `TRIM_ONLY` | `CAP-004` / `ANTI-004` |
| `head_stiff` | 仅前 0.5s 起步停顿僵硬，中后段流畅 | `TRIM_ONLY` | `ANTI-004` |
| `pacing_too_long` | 全段画面合格但偏长，仅需按节奏裁短 | `TRIM_ONLY` | `references/roles/editor.md` |
| `color_temp_shift` | 动作完美，仅局部色温/色调与邻镜轻微偏差 | `VIDEO_EDIT` | `CAP-004` |
| `minor_artifact` | 动作完美，边缘出现小杂点/局部水印瑕疵 | `VIDEO_EDIT` | `CAP-006` |
| `hand_morph` | 手指穿模/多指/瓶盖交互变形 | `REGEN_VIDEO` | `CAP-007` / `ANTI-005` |
| `ref_contamination` | 跨镜多主体污染（凭空多出无关角色/换衣） | `REGEN_VIDEO` | `CAP-003` / `ANTI-002` |
| `camera_drift` | 运镜方向跑偏或画面旋转过度导致主体扭曲 | `REGEN_VIDEO` | `references/craft/camera-motion-diagnostics.md` |
| `label_garble` | 瓶身/包装中文文字或 Logo 糊化变形 | `REGEN_VIDEO` | `CAP-005` / `CAP-006` |
| `track_deadend` | 轨道/滑道首帧存在岔路或死胡同致撞墙穿模 | `REGEN_FRAME` | `CAP-001` / `CAP-002` / `ANTI-001` |
| `style_2d_drift` | 写实商业片突然漂移成 2D 动画/描边插画 | `REGEN_FRAME` | `CAP-006` / `ANTI-003` |
| `axis_jump` | 180° 越轴或主光方向与邻镜左右反转 | `REGEN_FRAME` | `ANTI-005` / `references/roles/continuity-supervisor.md` |
| `wrong_pose_start` | 精细手部交互首帧未预摆起手势/未敞口 | `REGEN_FRAME` | `CAP-007` |

---

## 三、`renders/take-log.csv` 标准字段规范

运行 `python scripts/take_review.py --init --input <project-state.json> --output <dir>/renders/take-log.csv` 自动初始化：

```csv
shot_id,panel_id,take_no,status,defect_code,usable_in_s,usable_out_s,notes
S01,1,1,approved,none,0.0,4.0,首镜一次过
S02,2,1,trim,tail_glitch,0.2,3.4,尾段最后0.6s猫尾略抖，中段完美直接裁切
S05,5,1,reject,track_deadend,0.0,0.0,首帧前方桃枝封死滑道，需重画首帧
```

再运行 `python scripts/take_review.py --diagnose --input <project-state.json> --take-log <take-log.csv>` 一键输出每镜精确修片行动单，并将新踩出的通用规律反哺沉淀为 `references/capsules/<CAP-id>.md` 或 `references/cases/anti-cases/<ANTI-id>.md`！
