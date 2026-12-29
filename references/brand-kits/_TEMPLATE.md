---
id: "<brand-slug>"              # 必填：小写短横线 ID，与文件名一致（如 peach-oolong-tea）
brand_name: "<品牌中文/英文名>"   # 必填：品牌显示名称
industry: "<品类>"               # 必填：茶饮 / 3C硬件 / SaaS / 美妆香氛 / 汽车 / 城市文旅 等
default_scene: studio-ad        # 默认适配场景类型
default_style_dna:              # 默认绑定的导演风格 DNA 与混血权重（引用 references/directors/）
  - id: oriental-neo-craft
    weight: 0.7
    borrow_roles: [dp, art-director]
  - id: apple-marcom
    weight: 0.3
    borrow_roles: [writer, editor]
palette:                        # 品牌锁定色板（60-30-10 Hex）
  primary: "#F4EBD9"
  secondary: "#D48A3B"
  accent: "#F4B6B0"
voice_profile:
  tone: "克制、清雅、具象感官词优先"
  max_chars_per_sec: 3.5
  forbidden_terms:              # 文案/旁白/字幕绝对禁用词（供 lint_creative.py BRAND-001 自动拦截）
    - "史诗级"
    - "颠覆想象"
    - "全网最低"
forbidden_visuals:              # 画面/提示词绝对禁用元素（供 lint_creative.py BRAND-002 自动拦截）
  - "neon cyberpunk"
  - "cartoon 2d"
logo_guard: "Logo/包装中文字必须走独立高清锚点资产或后期矢量叠层，禁止视频模型直接重绘"
historical_campaigns: []        # 关联已沉淀案例 ID（如 [PEACH-OOLONG]）
last_updated: "2026-12-29"
---

# <品牌名> — 长期品牌视觉与语气档案（Brand Kit）

> **定位**：跨项目复用的品牌长期记忆。新建同一品牌新一期广告时，在 `project.brand_kit_ref` 填入本 ID，八角色剧组将自动继承色板、导演 DNA 混血权重、语气规范与红线禁区，并由 `scripts/lint_creative.py` 执行 `BRAND-001 / BRAND-002` 零 LLM 守门。

## 一、品牌核心定位与目标受众

- **品牌内核**：……
- **核心受众审美**：……

## 二、锁定视觉系统（Art Director & DP）

- **品牌色板（60-30-10）**：主色 `#XXXXXX` / 辅色 `#XXXXXX` / 锚点色 `#XXXXXX`。
- **光影与材质铁律**：……
- **Logo 与包装保护区**：……

## 三、品牌声音与文案语气档案（Writer & Sound Designer）

- **口吻准则**：……
- **语速与留白上限**：……
- **品牌听觉签名（Sonic Branding）**：……

## 四、默认导演风格 DNA 混血配方

- 主 DNA / 副 DNA 权重与角色分工说明。

## 五、绝对红线与历次战役复盘

- **禁用文案词**：见 frontmatter `voice_profile.forbidden_terms`。
- **禁用视觉元素**：见 frontmatter `forbidden_visuals`。
- **历期战役沉淀**：关联 `historical_campaigns` 与经验胶囊。
