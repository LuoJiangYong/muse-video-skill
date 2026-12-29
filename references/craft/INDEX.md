# 专业影视工艺原子库索引 — Cinema Craft Index

> 本文件由 `scripts/build_index.py --write` 自动生成。全部结构化配方已接入 `scripts/kb_search.py --domain craft`（SQLite FTS5/BM25 零依赖毫秒检索）。

---

## 一、结构化原子配方数据库

| 工艺子库 | 条目数 | 数据真源 | 按需检索示例 |
|------|------|------|------|
| 原子镜头配方卡（含 AI 可拍度 1–5） | 60 | `references/craft/shot-recipes.csv` | `python scripts/kb_search.py --domain craft --sub shot "逆光" --ai-min 4` |
| 电影与商业棚拍布光配方卡 | 25 | `references/craft/lighting-recipes.csv` | `python scripts/kb_search.py --domain craft --sub lighting "伦勃朗"` |
| 色彩科学与胶片影调配方卡（60-30-10） | 30 | `references/craft/look-recipes.csv` | `python scripts/kb_search.py --domain craft --sub look "奢华"` |
| 黄金 3 秒钩子 & 节拍蓝图 | 12 钩子 + 4 蓝图 | `references/craft/hook-beat-blueprints.yaml` | `python scripts/kb_search.py --domain craft --sub hooks "3秒"` |

---

## 二、专项工艺规范手册（按角色按需加载）

- `references/craft/camera-motion-diagnostics.md`
- `references/craft/framing-and-axis.md`
- `references/craft/performance-blocking.md`

---

*自动生成于 2026-12-29 | build_index.py v0.7.0 | 结构化工艺配方总数：131*
