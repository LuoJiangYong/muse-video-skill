# 实战避坑经验胶囊索引 — Experience Capsules Index

> 本文件由 `scripts/build_index.py --write` 从 `references/capsules/*.md` 的 YAML Frontmatter 自动生成。
> **定位**：沉淀真实项目踩坑与 QA 复盘，供 Agent 在 Phase 1 / 3.5 / 6 / 7.5 按需检索注入，避免重复踩雷。
> **快速检索**：`python scripts/kb_search.py --domain capsules --phase 6 --model google-flow-veo`

---

## 已验证经验胶囊清单

| ID | 级别 | 触发阶段 | 适用模型 | 核心经验法则 | 实证项目 | 胶囊文件 |
|------|------|------|------|------|------|------|
| `CAP-001` | 🔴 CRITICAL | P6, P7.5 | all | 静态图好看 ≠ 视频可驱动：轨道/路径类首帧必须单轨连续无死胡同 | peach-oolong-wonderland | `references/capsules/CAP-001-static-topology-escher-track.md` |
| `CAP-002` | 🔴 CRITICAL | P6 | all | 滑行/坠落/入水类首帧：主体须在高位起滑段且末端与落点透视直连 | peach-oolong-wonderland | `references/capsules/CAP-002-slide-launch-runway-continuity.md` |
| `CAP-003` | 🔴 CRITICAL | P3.5, P6, P7.5 | all | 参考图污染隔离：单轨/局部连续镜头严禁混入含冲突元素的全局概览图 | peach-oolong-wonderland | `references/capsules/CAP-003-reference-contamination-isolation.md` |
| `CAP-004` | 🟠 HIGH | P7.5 | google-flow-veo | Google Flow (Omni 1.2 Flash) 光流锁死定律：编辑 vs 重生成 vs 裁切决策 | peach-oolong-wonderland | `references/capsules/CAP-004-flow-omni-edit-vs-regen-boundary.md` |
| `CAP-005` | 🟠 HIGH | P1, P6, P7.5 | google-flow-veo | Google Flow 首帧图生视频与参考图/角色卡互斥及 720p→1080p 重塑流 | peach-oolong-wonderland | `references/capsules/CAP-005-flow-first-frame-vs-ingredients-mutex.md` |
| `CAP-006` | 🟠 HIGH | P3.5, P6 | all | 写实生图防 2D 漂移纪律 × Nano Banana 锚定 + Seedream 5.5 无水印混编 | peach-oolong-wonderland | `references/capsules/CAP-006-nanobanana-2d-drift-and-seedream-hybrid.md` |
| `CAP-007` | 🟠 HIGH | P4, P6, P7.5 | all | 精细双手交互（拧盖/开盒/操作）须在首帧预摆起手势，勿靠视频模型补全 | peach-oolong-wonderland | `references/capsules/CAP-007-complex-hand-interaction-start-pose.md` |
| `CAP-008` | 🟠 HIGH | P1, P2, P4 | all | 模型能力前置反推拆镜数：Phase 1 按单镜时长与槽位上限浓缩核心名场面 | peach-oolong-wonderland | `references/capsules/CAP-008-shot-budget-backpropagation.md` |

---

*自动生成于 2026-12-29 | build_index.py v0.7.0 | 经验胶囊总数：8*
