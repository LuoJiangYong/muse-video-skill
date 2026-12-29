# 导演风格 DNA 档案库索引 — Director Style DNA Index

> 本文件由 `scripts/build_index.py --write` 从 `references/directors/*.md` YAML frontmatter 自动生成，切勿手工编辑。
> **活体扩容 & 混合创作法则（v0.41.0）**：支持 `kb_search.py --domain directors` 检索与 `--director <id> --role <role>` 按角色切片；商业项目可在 `director_notes.style_dna` 中按角色权重混合多位导演 DNA，并由 `lint_creative.py` 自动守门（严禁在 Prompt 中直写导演名防 2D/风格漂移）。新增导演/自建品牌风格请复制 `_TEMPLATE.md` 后运行 `build_index.py --write`。

---

## 一、导演与视觉流派 DNA 矩阵

| ID | 导演 / 流派 | 分类 | AI 可拍 | 校准状态 | 最适场景 | 关联案例 | 档案路径 |
|------|------|------|------|------|------|------|------|
| `christopher-nolan` | 克里斯托弗·诺兰 (Christopher Nolan) | 电影大师 | ★★★★(4/5) | 📘 权威预设 | sci-fi, studio-ad, narrative-short, saas-launch | WANDERING-E, VOLCENGINE-FL | `references/directors/christopher-nolan.md` |
| `david-fincher` | 大卫·芬奇 (David Fincher) | 电影大师 | ★★★★★(5/5) | 📘 权威预设 | saas-launch, product-demo, narrative-short, studio-ad | LINEAR-LAUNCH | `references/directors/david-fincher.md` |
| `denis-villeneuve` | 丹尼斯·维伦纽瓦 (Denis Villeneuve) | 电影大师 | ★★★★★(5/5) | 📘 权威预设 | sci-fi, studio-ad, city-culture, saas-launch | BR2049 | `references/directors/denis-villeneuve.md` |
| `ridley-scott` | 雷德利·斯科特 (Ridley Scott) | 电影大师 | ★★★★★(5/5) | 📘 权威预设 | studio-ad, sci-fi, product-demo, narrative-short | APPLE-1984, BR2049 | `references/directors/ridley-scott.md` |
| `wes-anderson` | 韦斯·安德森 (Wes Anderson) | 电影大师 | ★★★★(4/5) | 🎞 拉片校验 | studio-ad, city-culture, narrative-short, product-demo | PUDONG-CAT, PRADA-CASTELLO | `references/directors/wes-anderson.md` |
| `wong-kar-wai` | 王家卫 / 杜可风 (Wong Kar-wai / Christopher Doyle) | 电影大师 | ★★★(3/5) | 📘 权威预设 | narrative-short, studio-ad, city-culture | WKW-ML | `references/directors/wong-kar-wai.md` |
| `jonathan-glazer` | 乔纳森·格雷泽 (Jonathan Glazer) | 商业导演 | ★★★★(4/5) | 📘 权威预设 | studio-ad, city-culture, sci-fi, narrative-short | GUINNESS-SURFER | `references/directors/jonathan-glazer.md` |
| `spike-jonze` | 斯派克·琼斯 (Spike Jonze) | 商业导演 | ★★★(3/5) | 📘 权威预设 | studio-ad, narrative-short, product-demo | APPLE-WH, IKEA-LAMP | `references/directors/spike-jonze.md` |
| `apple-marcom` | Apple Marcom 极简商业流派 (Apple Marcom Studio) | 商业厂牌流派 | ★★★★★(5/5) | 📘 权威预设 | product-demo, studio-ad, saas-launch, logo-animation | APPLE-DB, APPLE-FLASH, APPLE-EVENT-LOGO, IPHONE17PRO, MACBOOK-NEO | `references/directors/apple-marcom.md` |
| `luxury-maison` | 高奢香氛与时装屋美学流派 (Haute Luxury Maison Aesthetic) | 商业厂牌流派 | ★★★★★(5/5) | ✅ 实拍校准 | studio-ad, product-demo, narrative-short, logo-animation | CHANEL-NO5-FILM, GD-SLIPPER, PEACH-OOLONG, PRADA-CASTELLO | `references/directors/luxury-maison.md` |
| `wieden-kennedy` | W+K 人文宣言商业流派 (Wieden+Kennedy Manifesto Style) | 商业厂牌流派 | ★★★★(4/5) | 📘 权威预设 | studio-ad, narrative-short, city-culture | NIKE-YCS, HONDA-COG, OLDSPICE-MAN, COCA-COLA-HAPPINESS-FACTORY | `references/directors/wieden-kennedy.md` |
| `hou-hsiao-hsien` | 侯孝贤 / 是枝裕和（诗意自然流） (Hou Hsiao-hsien / Hirokazu Kore-eda (Poetic Naturalism)) | 东方/国风美学 | ★★★★★(5/5) | 📘 权威预设 | narrative-short, city-culture, studio-ad | LJZ-COFFEE, APPLE-THREE-MINUTES | `references/directors/hou-hsiao-hsien.md` |
| `oriental-neo-craft` | 新中式器物与非遗美学流派 (Oriental Neo-Craft Aesthetic) | 东方/国风美学 | ★★★★★(5/5) | ✅ 实拍校准 | city-culture, studio-ad, product-demo, narrative-short | WESTLAKE-CELADON, PEACH-OOLONG, LJZ-COFFEE | `references/directors/oriental-neo-craft.md` |
| `zhang-yimou` | 张艺谋（东方色彩仪式感） (Zhang Yimou (Oriental Color Ritual)) | 东方/国风美学 | ★★★★(4/5) | 📘 权威预设 | city-culture, studio-ad, narrative-short, logo-animation | WESTLAKE-CELADON, BJIFF-SWIFT | `references/directors/zhang-yimou.md` |
| `makoto-shinkai` | 新海诚（极致光学与云海通透美学） (Makoto Shinkai (Luminous Sky & Micro-Light Aesthetic)) | 超现实/动态美学 | ★★★★(4/5) | 📘 权威预设 | studio-ad, narrative-short, city-culture | PEACH-OOLONG | `references/directors/makoto-shinkai.md` |
| `satoshi-kon` | 今敏（无缝匹配转场与时空折叠） (Satoshi Kon (Seamless Match-Cut & Spatial Folding)) | 超现实/动态美学 | ★★★★(4/5) | 📘 权威预设 | studio-ad, product-demo, logo-animation, narrative-short, saas-launch | OKGO-TOM, NIKE-YCS, APPLE-WH | `references/directors/satoshi-kon.md` |

---

## 二、常用检索与切片命令

```bash
python scripts/kb_search.py --domain directors "对称 粉彩"                  # 检索导演 DNA
python scripts/kb_search.py --director wes-anderson --role dp              # 仅提取 DP 摄影与运镜签名（省 75%+ 上下文）
python scripts/kb_search.py --director oriental-neo-craft --role art-director
```

---

*自动生成于 2026-12-29 | build_index.py v0.7.0 | 导演风格 DNA 总数：16*
