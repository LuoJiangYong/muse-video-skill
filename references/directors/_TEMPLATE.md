---
id: "<director-slug>"           # 必填：小写短横线 ID，与文件名一致（如 wes-anderson）
name: "<中文名或流派名>"          # 必填：展示名称（如 韦斯·安德森）
en_name: "<English Name>"       # 必填：英文名称（如 Wes Anderson）
tier: auteur                    # 必填：auteur | commercial_director | studio_style | oriental_aesthetic | surreal_motion | custom_brand
aliases:                        # 检索别名（作品名、风格俗称、中文简称）
  - "<别名1>"
  - "<别名2>"
signature_cases: []             # 关联本仓 references/cases/ 中的案例 ID（如 [PUDONG-CAT, PRADA-CASTELLO]）
ai_replicability: 4             # 1–5：AI 视频/生图模型当前复刻稳定度（5=极易稳定出片，1=极易崩坏）
best_scenes:                    # 最适配的场景类型
  - studio-ad
avoid_scenes: []                # 不建议套用的场景类型
craft_refs: []                  # 关联 references/craft/ 配方 ID（如 [SHOT-01, LIT-05, LOOK-02]）
forbidden_camera_moves: []      # 违背本 DNA 的运镜关键词（供 lint_creative.py DNA-002 自动检查，英文小写短语）
safe_prompt_core: "<去导演名的物理光学与置景转译词，可直接安全拼入生图/视频 Prompt>"
evidence_status: seed_curated   # seed_curated | deconstruct_verified | production_calibrated
last_updated: "2026-12-29"
---

# <中文名>（<English Name>）— 导演风格 DNA 档案

> **定位**：一句话概括该导演/流派最核心的商业美学与影像辨识度。

## 一、核心哲学与反误用（Director）

- **美学内核**：……
- **商业适用边界**：……
- **常见 AI 误用纠偏**：不要沦为表面符号堆砌（具体说明易错点与正确用法）。

## 二、叙事与表演调度（Writer & Blocking）

- **叙事结构与文案气质**：……
- **机内调度与表演约束**：……

## 三、摄影与运镜签名（DP）

- **画幅与焦段偏好**：……
- **构图几何与轴线原则**：……
- **允许的运镜**：……
- **禁止的运镜**：……（与 frontmatter `forbidden_camera_moves` 保持一致）

## 四、美术、色彩与材质基因（Art Director）

- **60-30-10 色板范式**：主色 `#XXXXXX` / 辅色 `#XXXXXX` / 点缀 `#XXXXXX`。
- **物理光因（`visual_cause`）**：……
- **真实触感材质（防塑料/2D 漂移）**：……

## 五、剪辑节奏与声音签名（Editor & Sound Designer）

- **剪辑节拍与转场策略**：……
- **配乐、Foley 与静默规则**：……

## 六、AI 复刻安全 Prompt 包与演进记录（Compiler & Continuity）

- **去导演名安全转译词**（严禁直接写导演姓名）：
  - `...`
- **高危技法与 AI 降级替代**：
  - 技法 X → AI 风险 → 推荐降级拍法（可关联 `CAP-xxx`）。
- **混血搭配建议（Style DNA Blending）**：
  - 主/副推荐组合及借用维度（如 `70% 本 DNA [DP+Art] + 30% apple-marcom [Writer+Editor]`）。
- **演进日志**：
  - `2026-12-29`：`seed_curated` 初始建档（后续可通过 `muse-deconstruct` 拉片或实拍复盘持续增量校准）。
