# 品牌长期视觉与语气档案索引 — Brand Kits Index

> 本文件由 `scripts/build_index.py --write` 从 `references/brand-kits/*.md` 自动生成，切勿手工编辑。
> **跨期复用与 Linter 守门（v0.42.0）**：在 `project.brand_kit_ref` 填入品牌 ID，八角色剧组将自动继承色板、默认导演 DNA 混合配方与声音语气规范，`scripts/lint_creative.py` 将自动执行 `BRAND-001`（禁词）与 `BRAND-002`（禁用视觉元素）P0 拦截。新增品牌档案请复制 `_TEMPLATE.md` 后运行 `build_index.py --write`。

---

## 已注册品牌资产档案清单

| ID | 品牌名称 | 品类 | 默认场景 | 锁定色板 | 默认 DNA 组合 | 档案文件 |
|------|------|------|------|------|------|------|
| `minimalist-tech-saas` | 极简精密科技 / SaaS 品牌样板 | SaaS / AI 工具 / 旗舰科技硬件 | saas-launch | #090A0D / #1C1F26 / #5E6AD2 | `apple-marcom`(55%) + `david-fincher`(45%) | `references/brand-kits/minimalist-tech-saas.md` |
| `peach-oolong-tea` | 桃韵乌龙（新中式茶饮样板） | 新中式茶饮 / 消费饮品 | studio-ad | #F4EBD9 / #D48A3B / #F4B6B0 | `oriental-neo-craft`(55%) + `spike-jonze`(45%) | `references/brand-kits/peach-oolong-tea.md` |

---

*自动生成于 2026-12-29 | build_index.py v0.7.0 | 品牌档案总数：2*
