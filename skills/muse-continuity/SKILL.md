---
name: muse-continuity
description: "剧组场记与首帧动力学/拓扑预审专员 — 当用户已有分镜表、参考图或刚生成首帧图，需要检查跨镜连戏、180° 轴线、参考图污染隔离及轨道/滑道/手部交互可拍性时触发。可独立调用。"
version: 0.40.0
parent_skill: muse-video
license: MIT
platforms: [linux, macos, windows]
---

# Muse Continuity — 场记与首帧动力学预审子技能

> **定位**：AI 视频制片的“防返工保险丝”。在烧算力生成视频之前，用显性连续性台账与 4 项物理拓扑硬检拦截 **「静态图好看但视频必崩」** 和 **「跨镜跳戏/参考图污染」** 事故。

## 输入与触发
- `project-state.json`、分镜清单、或已生成的 `frames/` 首帧图与参考资产目录。

## 标准执行序列
1. **召回实战避坑胶囊**：
   - 运行 `python scripts/kb_search.py --domain capsules --phase 6` 加载已验证的 `CAP-001`（轨道死胡同）、`CAP-002`（滑道断层）、`CAP-003`（参考图污染）、`CAP-007`（双手起手势）硬规则。
2. **加载岗位规范**：
   - 读取 `references/roles/continuity-supervisor.md` 与 `references/craft/framing-and-axis.md`。
3. **执行四维逐镜审计并写入 `continuity_ledger[]`**：
   - **轴线与地标锁**：核验 `axis_side`、`screen_direction`、`eyeline_direction` 与 `landmark_anchors`（如远景建筑/摩天轮方位恒定）；
   - **状态继承检查**：核对每镜 `state_in → state_out`（服装、干湿、瓶盖开关、液位、包装贴标方向），杜绝穿帮；
   - **参考图污染隔离**：核查 `refs_used`，剔除含冲突元素的全局概览图，连续段落改用相邻已定稿干净首帧做空间锚点；
   - **首帧动力学拓扑预审**：逐张实看已生成首帧（若存在），对轨道自交/断头、滑道悬空/起步过低、手部未预摆起手势、背景蜡像站桩直接判 **`P0 BLOCKED`** 并给出精确改图指令。
4. **确定性脚本复核**：
   - 运行 `python scripts/lint_creative.py --input <state.json>` 确认所有拓扑与连续性告警均已响应闭环。
