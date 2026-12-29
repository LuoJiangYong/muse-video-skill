# 多智能体评审协同协议 — Multi-Agent Review Council

> **定位**：用「独立视角交叉审稿 + 确定性规则初筛 + Director 冲突裁决 + 人类最终拍板」取代单一会话的“AI 自己写、自己夸、自己过”，建立商业广告与品牌美学短片的工业级品质权威。
> **触发时机**：默认管线的 **Phase 4 定稿前**（脚本+摄影轴线审稿）、**Phase 6 首帧出图后**（拓扑+连戏+反 AI 味总审）与 **Phase 7 锁定前**；也可通过子技能 `skills/muse-review-council/SKILL.md` 随时对存量项目单独调用。
> **宪法约束**：评审团只产出结构化审计意见（写入 `review_council[]`），**绝不直接替创作角色改稿**；每轮最多 2 轮修订；所有高杠杆门禁最终由人类确认（`approved_by: "human"`）。

---

## 一、四席独立评审团编制（Review Council）

每次正式评审先跑零成本确定性审计 `python scripts/lint_creative.py --input <project-state.json>`，再按以下 4 个**正交且不重叠**的专业席位独立打分：

| 评审席位 | 独立视角与核心审稿问题 | 依赖权威参考 | 一票阻塞权（P0） |
|---|---|---|---|
| **1. 创意与品牌策略席**<br>(`brand_director_critic`) | 创意够不够锋利？前 3 秒钩子立住没有？品牌信息是“演出来的”还是“念说明书”？情绪弧线是否平淡？ | `references/roles/director.md`<br>`references/craft/hook-beat-blueprints.yaml` | 偏离 Vision、违背品牌硬约束、全片无记忆点 |
| **2. 摄影与表演调度席**<br>(`dp_blocking_critic`) | 景别/运镜有没有呼吸？180° 轴线与视线匹配对不对？单镜「起-中-终」三态是否清楚？运镜是否踩中 AI 必崩红区？人物是否像蜡像站桩？ | `references/craft/framing-and-axis.md`<br>`references/craft/camera-motion-diagnostics.md`<br>`references/craft/performance-blocking.md` | 严重越轴/看反、选用了 AI 必崩高危运镜且无降级方案 |
| **3. 场记与物理拓扑席**<br>(`continuity_physics_auditor`) | 跨镜服装/道具/地标方位连不连戏？参考图有无混入污染源？轨道/滑道/手部交互首帧能否被视频模型物理驱动？ | `references/roles/continuity-supervisor.md`<br>`references/capsules/INDEX.md` | 轨道死胡同、滑道透视断层、未开盖穿帮、严重参考图污染 |
| **4. 商业美学与反 AI 味席**<br>(`anti_slop_craft_critic`) | 画面配色有无物理光因与高级感？文案/旁白有没有翻案腔与大模型广告黑话？提示词有没有堆垃圾咒语或泄露 2D 漂移词？声画节奏与混音配比是否贴合题材？ | `references/meta/anti-slop-rubric.md`<br>`scripts/lint_creative.py` | 确定性 linter 检出 P0 阻断项、明显 AI 廉价塑料感/广告腔 |

---

## 二、三种自适应执行模式（按宿主能力自动选档）

### 模式 A：真多智能体并行评审（⭐ 推荐 — 支持 Subagents / Swarm 宿主）
当宿主具备 `invoke_subagent` / 多 Agent 并行能力（如 Antigravity / Claude Code / Codex）：
1. **确定性先行**：主控先运行 `python scripts/lint_creative.py --input <state.json> --json`，将确定性报告与待审 `project-state.json` 路径作为共同上下文。
2. **并行派发 4 个只读审稿 Subagent**：每个 Subagent **只加载其对应席位的参考文档 + 本项目切片**，相互隔离、看不到彼此发言，彻底杜绝群体盲从（Sycophancy）。
3. **Director 冲突裁决与归并**：主控回收 4 份结构化 JSON 评审卡，按 §三 裁决规则去重、定级、解决跨席位冲突（例如：摄影席想要极端长镜头 vs 场记席指出 AI 单镜超时长上限 → 按制片可行性裁决折中方案）。

### 模式 B：单会话分席独立评审（无 Subagent 宿主标准降级）
当运行在单线程对话环境中：
1. 同样先跑 `scripts/lint_creative.py`。
2. Agent 必须**分 4 个独立小节**逐席输出审计结论，严禁合并成一段笼统的“整体不错，有几点小建议”。
3. 每席至少给出 **1 条具体可验证的检查依据**（引用具体 `scene_id` / `panel_id` / 字段路径），不得空泛放行。

### 模式 C：轻量快审（Fast-Track 专用）
仅运行 `scripts/lint_creative.py` + Director 单席快速复核，跳过并行派发。

---

## 三、分级标准与冲突裁决规则

| 级别 | 含义 | 处理动作 |
|---|---|---|
| **`P0`（CRITICAL · 阻断）** | 硬伤：越轴、拓扑死胡同、严重参考图污染、违背硬约束、AI 必崩运镜无降级、穿帮逻辑 | **必须修复后复审**，绝不允许带 P0 放行；超过 2 轮仍存 P0 → REJECT 回退该阶段 |
| **`P1`（SUGGESTION · 建议）** | 品质提升：去广告腔、增强 3 秒钩子、优化景别节奏、加强表演微动作、换更高级布光配方 | 本轮尽量修复；第 2 轮后若剩 P1，可由 Director 标注 `approve_with_conditions` 带入下游 |
| **`P2`（NITPICK · 打磨）** | 措辞润色、微小次要细节 | 不消耗修改轮次，直接附带交付 |

### 跨席位冲突裁决优先级（Director Tie-Breaker）
1. **物理可拍性与用户硬约束 > 纯美学炫技**（画面再美但视频模型必崩 → 必须听场记与运镜诊断席降级）；
2. **品牌核心信息清晰度 > 个人风格过度表达**（商业广告绝不能让风格淹没品牌与产品）；
3. **参考图事实 > 文字重新描述**（严格遵守 `references/reference-image-over-text.md`）。

---

## 四、结构化输出模板（写入 `review_council[]`）

```json
{
  "review_id": "rc_p6_r1",
  "phase": "6",
  "round": 1,
  "mode": "multi_agent_parallel",
  "lint_summary": { "p0": 0, "p1": 2, "p2": 1 },
  "verdict": "REVISE",
  "findings": [
    {
      "reviewer": "continuity_physics_auditor",
      "severity": "P0",
      "target": "storyboard[6]",
      "issue": "S07 首帧金色轨道在巨瓶后方自交形成死胡同，且 refs_used 混入了含多轨的 mood_wonderland_overview",
      "recommendation": "移除 mood_wonderland_overview，改引 storyboard_p6 重生成单条开放下行金轨（CAP-001 / CAP-003）",
      "resolved": false
    },
    {
      "reviewer": "anti_slop_craft_critic",
      "severity": "P1",
      "target": "script.scenes[0].dialogue",
      "issue": "旁白出现大模型翻案腔「不是一杯茶，而是一场奇境之旅」",
      "recommendation": "删去翻案句式，改用具体感官动作或纯声景留白",
      "resolved": false
    }
  ],
  "director_resolution": "优先修复 S07 首帧拓扑 P0 与 S01 旁白 P1 后进入 Phase 7 人类终审",
  "approved_by": "agent_director"
}
```
