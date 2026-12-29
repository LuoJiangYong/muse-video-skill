---
name: muse-review-council
description: "多智能体剧组评审团 — 当用户需要用商业广告与电影级标准对剧本、美术、分镜或 Project State 进行多视角独立挑刺、反 AI 味审计与冲突裁决时触发。支持并行多 Subagent 隔离审稿与单会话分席降级。"
version: 0.40.0
parent_skill: muse-video
license: MIT
platforms: [linux, macos, windows]
---

# Muse Review Council — 多智能体交叉评审协同子技能

> **定位**：打破单一会话“自己写、自己夸、自己过”的盲区，用 **确定性反 AI 味初筛 + 四席独立评审团交叉审计 + Director 冲突裁决** 为商业广告与品牌美学短片把关。

## 输入与触发
- 任意阶段的 `project-state.json`、文学剧本、分镜表或 Prompt 方案。

## 标准执行序列
1. **第一步：零成本确定性初筛（必跑）**：
   - 若输入为 `project-state.json`，先运行 `python scripts/lint_creative.py --input <state.json> --json`，获取毫秒级 P0/P1/P2 确定性审计基线（反 AI 味黑话、语速超载、2D 漂移词、高危运镜、节奏单调、拓扑提醒）。
2. **第二步：加载协同协议并自适应选档**（读取 `references/pipelines/review-council.md`）：
   - **宿主支持 Subagents / Swarm（如 Antigravity / Claude Code / Codex）**：并行派发 **4 个相互隔离的只读评审 Subagent**（彼此看不到发言，杜绝从众）：
     1. `brand_director_critic`（创意立意 / 3 秒钩子 / 品牌记忆点）
     2. `dp_blocking_critic`（摄影轴线 / 起-中-终画框 / AI 运镜可行性 / 表演活人感）
     3. `continuity_physics_auditor`（跨镜连戏 / 参考图污染 / 首帧物理拓扑）
     4. `anti_slop_craft_critic`（商业高级感 / 文案视觉去 AI 味 / 混音配比）
   - **单会话宿主**：严格分 4 个独立小节逐席审计，每席必须引用具体镜号/字段证据。
3. **第三步：Director 冲突裁决与结构化归并**：
   - 按 `物理可拍与硬约束 > 品牌信息清晰 > 纯美学炫技` 裁决跨席分歧；
   - 汇总写入 `review_council[]`（清晰标注 P0 阻断 / P1 建议 / P2 打磨与目标字段路径）；
   - **铁律**：评审团只输出可执行的修改指令，不越权直接替作者改稿；所有 P0 未清零前不得判 `APPROVE`，最终拍板权归人类（`approved_by: "human"`）。
