# 失败经验与避坑案例索引 — Failure Postmortems & Pitfall Guides

> 本文件由 `scripts/build_index.py --write` 从 `references/cases/anti-cases/ANTI-*.md` 自动生成，切勿手工编辑。
> **定位**：记录真实 AI 视频制作中的典型翻车现场（Before 错词/错帧对照 → 根因诊断 → After 实测修正 → 关联避坑胶囊与 Linter 守门规则），已接入 `scripts/kb_search.py --domain anti-cases`。

---

## 一、已归档失败经验案例清单

| ID | 失败模式 | 级别 | 分类 | 触发阶段 | 关联胶囊 | Linter 规则 | 避坑档案 |
|------|------|------|------|------|------|------|------|
| `ANTI-001` | 首帧轨道/滑道拓扑死胡同与空间穿模 | 🔴 critical | physics_topology | P6, P7.5 | CAP-001, CAP-002 | `DYN-002` | `references/cases/anti-cases/ANTI-001-track-deadend.md` |
| `ANTI-002` | 脏参考图池引发跨镜多主体污染与服装串戏 | 🔴 critical | ref_contamination | P3.5, P6, P7.5 | CAP-003, CAP-005 | — | `references/cases/anti-cases/ANTI-002-ref-contamination.md` |
| `ANTI-003` | 写实商业片误植 2D/宫崎骏词引发实拍与二次元闪烁漂移 | 🔴 critical | style_drift | P3, P6, P7.5 | CAP-006 | `VIS-002` | `references/cases/anti-cases/ANTI-003-2d-anime-drift.md` |
| `ANTI-004` | 视频二次编辑误触发光流锁死（编辑 vs 重生成 vs 裁切误判） | 🟠 high | video_workflow | P7.5, P8 | CAP-004 | — | `references/cases/anti-cases/ANTI-004-optical-flow-lock.md` |
| `ANTI-005` | 跨镜越轴跳戏与双手拧瓶盖精细穿帮 | 🟠 high | continuity_blocking | P4, P6 | CAP-007 | `DYN-003` | `references/cases/anti-cases/ANTI-005-axis-jump-and-hand-morph.md` |
| `ANTI-006` | 大模型翻案腔旁白、窒息语速与零静默音轨堆砌 | 🟠 high | copy_slop | P2, P4, P5, P6 | CAP-008 | `COPY-001` | `references/cases/anti-cases/ANTI-006-ai-slop-voiceover.md` |

---

*自动生成于 2026-12-29 | build_index.py v0.7.0 | 失败经验案例总数：6*
