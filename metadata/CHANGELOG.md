# Changelog — 版本变更日志

> 记录每次修改的动机、内容、影响范围、迁移指南。
> 每次 git commit 涉及实质改动时同步更新此文件。
> 格式：`## [version] — YYYY-MM-DD`

---

## [0.42.0] — 2026-12-29

### 动态分镜预演 Animatic、Phase 8 拍片复盘与局部修复闭环、剪辑软件工程交接与品牌长期档案（Milestone 4）

**背景**：在打通全套前期策划、剧组评审、导演 DNA 与案例库 2.0 之后，补齐商业广告全生命周期的最后四块闭环拼图：① 在花 1 分钱视频算力前 0 元验收全片节奏（Animatic 预演）；② 下游出片后科学分流「裁切 vs 局部编辑 vs 重生成」，杜绝盲目烧算力（Phase 8 复盘修复闭环）；③ 成片一键直通专业剪辑软件与 HyperFrames 合成（FCPXML / 剪映 / HyperFrames）；④ 同品牌多期战役跨项目复用色板、DNA 与红线禁区（`brand-kits/`）。

**改动**：
- **零元离线 Animatic 动态分镜预演播放器（`export_html.py` v0.8.0 + `script-storyboard.html`）**：
  - 在导出的分镜 HTML 顶部新增 **「▶ 动态预演 Animatic」** 影院弹窗，按每镜时长（优先取 `editorial.cut_plan.target_edit_s` → `model_compilation.shots[].duration` → `script.scenes[].duration`）自动轮播分镜图，叠加同步中/英/双语字幕、声景/运镜 HUD、可点击分段进度条、倍速（0.75x–1.5x）、循环播放与可选浏览器本地 SpeechSynthesis 朗读试听，零外部 CDN 依赖、0 元提前验收节奏。
- **Phase 8 拍片复盘与局部修复闭环**：
  - 新增 [`references/media/repair-decision-matrix.md`](../references/media/repair-decision-matrix.md)：沉淀 14 类标准缺陷代码与 5 级确定性修片路由（`KEEP` / `TRIM_ONLY` 0 算力裁切 / `VIDEO_EDIT` / `REGEN_VIDEO` / `REGEN_FRAME`）。
  - 新增纯标准库工具 [`scripts/take_review.py`](../scripts/take_review.py)（v0.1.0）：`--init` 一键从 `project-state.json` 生成 `renders/take-log.csv`，`--diagnose` 输出带胶囊/法医引用的精确修片行动单（支持 `--json`），严守 Skill 本体永不自动扣费宪法红线。
  - 更新 `references/pipelines/default.md` 将 Phase 8 由预留正式升级为拍片复盘与 NLE 交接闭环。
- **剪辑软件与合成工程交接（`export_handoff.py` v0.3.0）**：
  - 新增 `--format fcpxml`（**FCPXML v1.10**，兼容 Final Cut Pro / DaVinci Resolve / Premiere Pro，含帧级精确时间轴、本地素材 URI、运镜/音效标记与字幕标记）、`--format jianying`（**剪映/CapCut 微秒级时间轴骨架 JSON** `draft_muse_timeline.json`）、`--format hyperframes`（**HyperFrames 合成清单** `hyperframes-manifest.json` 含 `data_start`/`data_duration` 与解耦字幕轨）以及 `--format nle` 一键三发，并支持挂载 `--take-log` 自动应用 Phase 8 `TRIM_ONLY` 裁切区间。
- **品牌长期视觉与语气档案（`references/brand-kits/`）**：
  - 新增 `_TEMPLATE.md`、自动索引 `INDEX.md` 及 2 套可直接复用的商业品牌样板（`peach-oolong-tea.md` 新中式茶饮、`minimalist-tech-saas.md` 极简精密科技/SaaS）。
  - 扩展 `assets/schemas/project-state.json` & `metadata/fields.yaml`（向后兼容新增 `project.brand_kit_ref` 与 `post_production`）；升级 `build_index.py`（v0.7.0，自动维护全仓 9 份 INDEX 并校验品牌档案引用 DNA 合法性）、`kb_search.py`（v0.4.0，新增 `--domain brand-kits`）、`lint_creative.py`（v0.3.0，新增 Suite 6 `BRAND-001` 禁词与 `BRAND-002` 禁用视觉元素 P0 拦截）与 `inventory.py`（v0.6.0）。
  - 新增 [`scripts/tests/test_v042_suite.py`](../scripts/tests/test_v042_suite.py) 覆盖全部 Milestone 4 能力并纳入 CI 质量门。

**迁移**：100% 向后兼容所有存量 `project-state.json` 与既有工作流；存量项目重新运行 `export_html.py --format storyboard` 即可获得 Animatic 预演能力，运行 `export_handoff.py --format nle` 即可导出三套剪辑工程文件。

---

## [0.41.0] — 2026-12-29

### 案例库 2.0、导演风格 DNA 活体档案库、失败案例法医库与静态交互选片台（Milestone 3）

**背景**：在完成知识检索引擎（v0.39.0）与八角色剧组/四席评审/工艺原子库（v0.40.0）后，针对商业广告与品牌美学短片创作中「直接提导演名易风格漂移」「老案例缺少证据分级与 AI 可拍性评估」「真实 AI 翻车教训缺少 Before/After 对照」「选参考缺少可视化交互台」四大痛点，全面落地案例库 2.0 与导演 DNA 演进体系。

**改动**：
- **导演风格 DNA 活体档案库（`references/directors/`）**：
  - 新增 `_TEMPLATE.md`、自动索引 `INDEX.md` 与首批 **16 份高辨识度导演/商业流派 DNA 档案**（商业厂牌/导演 5 份：`apple-marcom` / `wieden-kennedy` / `luxury-maison` / `spike-jonze` / `jonathan-glazer`；电影大师 6 份：`wes-anderson` / `denis-villeneuve` / `wong-kar-wai` / `david-fincher` / `christopher-nolan` / `ridley-scott`；东方与国风美学 3 份：`zhang-yimou` / `hou-hsiao-hsien` / `oriental-neo-craft`；超现实动态美学 2 份：`makoto-shinkai` / `satoshi-kon`）。
  - 每份 DNA 按六大角色结构化切分，提供**去导演名物理光学转译词（`safe_prompt_core`）**、禁拍运镜清单、AI 降级替代与混血搭配方案；打通 `muse-deconstruct` 拉片反哺与实拍修补演进闭环，新增任意导演只需复制 `_TEMPLATE.md` 后运行 `build_index.py --write` 即可自动入索引、入 FTS5 检索并上线选片台。
  - Schema (`assets/schemas/project-state.json`) 与 `metadata/fields.yaml` 向后兼容新增 `director_notes.style_dna[]`（支持主/副 DNA 按 `weight` 与 `borrow_roles` 跨角色混血调制）。
- **案例库 2.0（38 → 44 案例，全量诚实分级与双向关联）**：
  - 审计并补齐全部 38 个存量案例的 `evidence_tier`（`T1_frame_verified` / `T2_video_analyzed` / `T3_secondary_research`）、`ai_replicability`（1–5★）与 `director_dna_ref`，并补足 `city-culture` / `narrative-short` / `saas-launch` 跨场景关联。
  - 新增 6 个高价值商业/美学标杆案例：`PEACH-OOLONG`（T1 自有实测）、`GD-SLIPPER`（T1 自有实测）、`PRADA-CASTELLO`（韦斯·安德森奢侈品短片）、`APPLE-THREE-MINUTES`（陈可辛情感微电影）、`LINEAR-LAUNCH`（精密暗黑 SaaS 发布片范式）与 `WESTLAKE-CELADON`（新中式青瓷与城市文旅美学范式）。
- **失败案例法医库（`references/cases/anti-cases/`）**：
  - 新增 `_TEMPLATE.md`、自动索引 `INDEX.md` 与首批 6 份真实 AI 翻车法医档案（`ANTI-001` 轨道拓扑死胡同、`ANTI-002` 脏参考图多主体污染、`ANTI-003` 写实片 2D 漂移、`ANTI-004` 光流锁死与修片决策矩阵、`ANTI-005` 越轴与拧瓶盖穿帮、`ANTI-006` 大模型翻案腔与窒息语速），逐例给出 Before 错词/错帧解剖 → 根因诊断 → After 实测修正 → 胶囊与 Linter 守门规则。
- **检索引擎、Linter、索引器与静态交互选片台**：
  - 升级 `scripts/build_index.py`（v0.6.0）：维护全仓 8 份 `INDEX.md`，强制校验案例与导演 DNA 间的双向引用完整性。
  - 升级 `scripts/kb_search.py`（v0.3.0）：新增 `--domain directors`、`--domain anti-cases` 与 `--director <ID> --role <role>` 按角色切片提取（单次省 70%+ 上下文），并接入 `--domain all`。
  - 升级 `scripts/lint_creative.py`（v0.2.0）：新增 Suite 5 导演 DNA 合规检查（`DNA-001` 拦截提示词直写导演名防漂移、`DNA-002` 拦截镜头运镜违背绑定 DNA 禁拍红线）。
  - 新增 `scripts/build_gallery.py` → 编译零外部 CDN、100% 离线的静态交互式 **「Muse 灵感选片台」** [`docs/gallery/index.html`](../docs/gallery/index.html)，支持多维检索、选片篮混血权重调节与一键复制中文开拍指令 / Reference Brief JSON；并接入 CI 质量门与 `scripts/tests/test_v041_suite.py`。

**迁移**：100% 向后兼容所有存量 `project-state.json` 与既有工具链；现有项目可直接通过 `director_notes.style_dna` 启用导演 DNA 混血与 Linter 守门。

---

## [0.40.0] — 2026-12-29

### 剧组专业化升级、四席评审多智能体协同、电影技法原子库、零 LLM 反 AI 味检查与混合模式独立子技能（Milestone 2）

**背景**：在完成知识库检索底座（v0.39.0）后，围绕商业广告与品牌美学短片主轴，补齐传统虚拟剧组长期缺失的四项高阶电影工业能力：（1）连续性场记与剪辑节奏两项专职岗位；（2）多角色交叉评审仲裁机制与零 LLM 确定性反 AI 味静态检查；（3）可按 AI 可拍性检索的电影技法原子配方库；（4）兼顾「全流程主控」与「单模块直入」的混合模式独立子技能体系，并新增三大高频商业/美学场景模板。

**改动**：
- **八角色专业剧组与四席多智能体评审会**：
  - 新增 [`references/roles/continuity-supervisor.md`](../references/roles/continuity-supervisor.md)（180° 轴线锁定、前后镜 `state_in/out` 交接表、参考图污染隔离、Phase 6 物理拓扑死胡同预审）与 [`references/roles/editor.md`](../references/roles/editor.md)（商业节奏曲线、BPM→单镜时长对照、剪辑动机矩阵、AI 首尾 Head/Action/Tail 冗余剪辑缓冲）。
  - 新增 [`references/pipelines/review-council.md`](../references/pipelines/review-council.md)：四席商业/美学评审会协议（`brand_director_critic` / `dp_blocking_critic` / `continuity_physics_auditor` / `anti_slop_craft_critic`），支持并行 subagent（Mode A）、单会话分步（Mode B）与 Fast-Track 精简（Mode C）三档运行，固化 P0/P1/P2 否决与冲突仲裁规则。
  - 升级 `director.md`（Phase 1 制片可行性预估、表演与机内调度指南、人/Agent 双层审批状态 `agent_selected` vs `human_approved`/`locked`、评审会总控）、`dp.md`（接入轴线/运镜诊断指南与 `kb_search --domain craft`）、`vfx.md`（明确与 `editor.md` 的光学转场/节奏剪辑边界）与 `pipelines/default.md`（贯通 8 角色与模块化直入）。
- **三大商业/美学新场景模板**：
  - 新增 [`references/scenes/city-culture.md`](../references/scenes/city-culture.md)（城市文旅/非遗/地标美学）、[`references/scenes/narrative-short.md`](../references/scenes/narrative-short.md)（叙事短片/微电影/品牌情感故事）与 [`references/scenes/saas-launch.md`](../references/scenes/saas-launch.md)（SaaS/AI 产品发布会与功能大片），在 `SKILL.md` 注册全部 8 类场景路由。
- **电影技法原子库与检索引擎升级（`kb_search.py` v0.2.0）**：
  - 新增 [`references/craft/`](../references/craft/INDEX.md)：3 份专业指南（`framing-and-axis.md` / `camera-motion-diagnostics.md` / `performance-blocking.md`）+ 4 个机器可读原子数据集（`shot-recipes.csv` 60 条分镜配方含 `ai_feasibility` 1–5 与降级方案、`lighting-recipes.csv` 25 条布光配方、`look-recipes.csv` 30 条调色光学配方、`hook-beat-blueprints.yaml` 12 条商业钩子与 4 条节奏骨架，总计 131 条配方）。
  - 升级 [`scripts/kb_search.py`](../scripts/kb_search.py)（v0.2.0）：将 131 条技法配方建入 `craft_fts` 倒排索引，新增 `--domain craft`（支持 `--sub shot|lighting|look|hooks` 与 `--ai-min <1-5>` 过滤）并接入 `--domain all` 全局检索。
- **商业反 AI 味规范与零 LLM 确定性检查器**：
  - 新增 [`references/meta/anti-slop-rubric.md`](../references/meta/anti-slop-rubric.md) 与纯标准库检查脚本 [`scripts/lint_creative.py`](../scripts/lint_creative.py)（v0.1.0）：零 API 消耗检测中文 AI 反转套话、空洞质感词、写实片 2D 风格漂移、360° 环绕人脸等高风险运镜、连续 3 镜同景别/同运镜单调性、轨道物理拓扑与未清零 P0 评审项（`COPY/VIS/DYN/GOV` 共 14 条规则，支持 `--strict` 与 `--json`）。
- **混合模式独立子技能生态（`skills/`）**：
  - 新增 5 个零正文复制、每个 ≤3,000 字符的薄封装独立子技能：[`skills/muse-deconstruct/SKILL.md`](../skills/muse-deconstruct/SKILL.md)、[`skills/muse-storyboard-dp/SKILL.md`](../skills/muse-storyboard-dp/SKILL.md)、[`skills/muse-continuity/SKILL.md`](../skills/muse-continuity/SKILL.md)、[`skills/muse-review-council/SKILL.md`](../skills/muse-review-council/SKILL.md) 与 [`skills/muse-compiler/SKILL.md`](../skills/muse-compiler/SKILL.md)，均共享本仓唯一真源 `references/` 与 `scripts/`。
- **向后兼容 Schema、元数据、索引与单测升级**：
  - 扩展 `assets/schemas/project-state.json` 与 `metadata/fields.yaml`（纯增补 3 个 `scene_type` 枚举 + `production_feasibility` / `approval_status` / `space_contract` / `prop_assets` / `editorial` / `continuity_ledger` / `review_council` 可选字段）。
  - 升级 `scripts/build_index.py`（v0.5.0：自动校验并生成 `skills/INDEX.md` 与 `references/craft/INDEX.md`，扩展 `skills/` 与 `.csv` 死链检查）与 `scripts/inventory.py`（v0.4.0：识别 `craft` 与 `sub-skill`）。
  - 新增 [`scripts/tests/test_v040_suite.py`](../scripts/tests/test_v040_suite.py) 覆盖技法检索、Linter 规则、子技能预算与 v0.40.0 Schema 合约。

**迁移**：100% 向后兼容存量 `project-state.json` 与全部导出/编译脚本；现有项目可直接运行 `scripts/lint_creative.py` 与 `scripts/kb_search.py --domain craft`。

---

## [0.39.0] — 2026-12-29

### 知识库检索底座、受控技法本体、实战避坑胶囊与技术债清零（Milestone 1）

**背景**：全面审计发现 `references/cases/INDEX.md` 已膨胀至 50.4KB（1,025 行），893 条技法映射中 94.7% 为单案例孤儿标签且 `build_index.py` 产生 180 条近似重复告警；同时缺少本地结构化检索引擎与按角色切片能力，且多份媒体指南残留 2024 代际旧表述（SD1.5 / Runway Gen-3 / Pika / 仅 Seedance 2.0）与 4 处本机绝对路径；《桃韵奇境》等真实项目中高价值的踩坑法则（首帧拓扑死胡同、参考图污染、Flow 光流锁死等）也尚未沉淀为可检索经验库。

**改动**：
- **受控技法本体与 38 案例索引治理**：
  - 新增 [`metadata/taxonomy.yaml`](../metadata/taxonomy.yaml)：六大角色共 92 条规范技法（含中英双语定义 + 840+ 历史别名全量映射，0 冲突、0 遗漏）。
  - 规范化 38 个案例文件的 YAML frontmatter `techniques:` 字段（完整保留全部正文与具体表现描述），并为 `LJZ-COFFEE` / `PUDONG-CAT` 标注 `evidence_tier: T1_frame_verified`。
  - 升级 [`scripts/build_index.py`](../scripts/build_index.py)（v0.4.0）：接入受控词表校验、新增 `references/capsules/` 校验与自动生成 `references/capsules/INDEX.md`、扩展 `SKILL.md` 死链扫描并移除 `.md.bak` 冗余产出；`cases/INDEX.md` 从 **1,025 行（50.4KB）精简至 288 行（26.5KB）**，孤儿技法率从 **94.7% 降至 0%**，索引校验告警从 **180 条归零（0 errors, 0 warnings, 0 dead links）**。
- **零依赖本地知识库检索引擎**：
  - 新增 [`scripts/kb_search.py`](../scripts/kb_search.py)（v0.1.0）：基于 Python 标准库 SQLite FTS5 + CJK 双字切分 BM25 排序，支持 `cases` / `capsules` / `taxonomy` / `all` 四域组合过滤查询（`--scene` / `--role` / `--phase` / `--model` / `--json`），以及 `--case <ID> --role <role> [--with-frames]` **按角色切片提取**（单次读取节省 80–95% 上下文）。
  - 升级 [`scripts/inventory.py`](../scripts/inventory.py)（v0.3.0）识别 `capsule` 分类；新增 [`scripts/tests/test_kb_search.py`](../scripts/tests/test_kb_search.py)（11 项零外网单测，覆盖中文检索、角色切片、胶囊过滤、旧别名反查、零告警门禁与 `SKILL.md ≤3000` 字符预算），并接入 CI 门禁。
- **实战避坑经验胶囊库**：
  - 新增 [`references/capsules/`](../references/capsules/INDEX.md)（`_TEMPLATE.md` + 自动索引 `INDEX.md` + 首批 8 条实测验证胶囊 `CAP-001`–`CAP-008`：轨道拓扑死胡同预审、滑道高位起滑与末端直连、参考图污染隔离、Omni 1.2 Flash 光流锁死与编辑/重生成/裁切决策、Flow 首帧互斥、写实防 2D 漂移与 Seedream 5.5 `--watermark=false`、精细手部起手势预摆、Phase 1 拆镜预算反推）。
- **技术债与代际漂移清理**：
  - 清理 `BJIFF-SWIFT`、`LJZ-COFFEE`、`PUDONG-CAT`、`VOLCENGINE-FL` 及 `case-study-workflow.md` 中的本机绝对路径，删除残留 `INDEX.md.bak`。
  - 现代化升级 `character-consistency.md`（2026 三层一致路线）、`tool-matrix.md`（移除 Runway Gen-3 / Pika / AnimateDiff 过期项）、`image-gen-guide.md`（移除 SD1.5、加入首帧可拍性检查）、`image-gen-routing.md`（补全 Seedream 5.5 `--watermark=false`）、`sound-designer.md`（建立按题材分化的 5 档混音层次表，修正 BR2049 一刀切问题）、`pipelines/default.md`（修正“仅 Seedance 2.0”并接入 `kb_search.py`）与 `art-director.md`。

**迁移**：100% 向后兼容所有存量 `project-state.json` 与既有导出/编译脚本；`kb_search.py` 兼容全部 840+ 旧技法别名检索。

---

## [0.38.0] — 2026-12-23

### 下游执行通道正交解耦、生态赞助治理与交付控制台多路由升级（P0 + P1）

**背景**：随着第三方多模态统一 API / Remote MCP 聚合平台与 AI 视频算力中转平台接入合作启动，原有 `references/compilers/*.md` 将「模型方言」与「厂商执行网关」耦合在一起，且缺乏标准化的合作方 PR 接入契约、上线前实测打分基准以及交付控制台内的多执行通道切换能力。

**改动**：
- **生态治理与标准契约（P0）**：
  - 新增 [`CONTRIBUTING.md`](../CONTRIBUTING.md)、[`docs/ADAPTER_SPEC.md`](../docs/ADAPTER_SPEC.md)、[`docs/PROVIDER_QA_BENCHMARK.md`](../docs/PROVIDER_QA_BENCHMARK.md)（5 项基于 38 案例库的实测用例 + 100 分量化打分表 + 4 条一票否决红线）与 [`.github/PULL_REQUEST_TEMPLATE/provider-adapter.md`](../.github/PULL_REQUEST_TEMPLATE/provider-adapter.md)；预留本地赞助商 Logo 目录 `docs/images/sponsors/`。
  - 更新双语 `README.md` / `README.en.md` 与 `references/downstream-integration.md`：在编译矩阵下新增中立的「下游执行通道选型对比表」（官方直连一等默认）；在「项目实测」之后、「工作流」之前落位「生态与赞助合作伙伴」治理区（明确限 2–3 席、先实测后上架、保留随时下架权，实测完成前不提前露出未验收合作方）。
  - 精简 `SKILL.md` 至 ≤3,000 字符宪法预算内。
- **执行通道声明层与自动索引（P1）**：
  - 新增 `references/providers/`（`_TEMPLATE.md`、`official.md`、`custom-openai.md`）；扩展 `scripts/build_index.py`（v0.3.0）与 `scripts/inventory.py`（v0.2.0）自动校验并生成 `references/providers/INDEX.md`，强制门禁未通过 QA 的通道不可设 `sponsored: true` / `console_visible: true` 且活跃赞助席位 ≤3。
- **可选外置执行器骨架与安全合约测试（P1）**：
  - 新增 `adapters/`（`base.py`、`runner.py`、`providers/custom_openai.py`、`tests/test_adapter_contract.py`、`README.md`）：严格与 Skill 本体解耦，默认 `--dry-run`（0 网络请求/0 费用），显式 `--execute` 才提交，自动落盘幂等 `renders/render-manifest.json` 防止 `--resume` 重复扣费，支持域名白名单、密钥脱敏、标准化错误重试分类与 `ffprobe` 产物核验。
  - 升级 `.github/workflows/quality-gate.yml`：将 `adapters/` 语法检查与纯 Mock 合约/静态安全测试纳入 CI 门禁。
- **Schema 与交互式交付控制台配套（P1）**：
  - `assets/schemas/project-state.json` & `metadata/fields.yaml`：向后兼容新增 `model_compilation.execution_provider` 可选字段。
  - `scripts/export_html.py`（v0.7.0）+ `assets/templates/export/script-compilation.html` + `scripts/export_handoff.py`（v0.2.0）：在 Tab 1 新增零外部依赖「⚡ 执行通道切换栏」（默认 `官方直连`，从 `references/providers/` 自动注入已实测通道与 `自定义兼容 Endpoint`，支持 `--no-sponsor-routes` 隐藏赞助路由），并新增 **Remote MCP 一键配置（`mcpServers` JSON，仅用环境变量占位符）与 Agent MCP 批跑指令** 一键复制。

**迁移**：100% 向后兼容存量 `project-state.json` 与官方直连工作流。

---

## [0.37.3] — 2026-12-09

### Google Flow S01 1080p 实拍出片反哺：零反问对话指令一键复制 + 3 点/秒精准计费

**背景**：S01 在 Google Flow（`Omni 1.2 Flash`）通过「分镜图 + Flow 角色卡 `乌龙茶主角`」走参考图生视频一次过出片（`1920×1080, 24fps, 9.96 Mbps, AAC 48kHz` 立体声，4s 实扣 12 点数且内置 `1080p 已高清重塑`），但裸贴纯英文 Prompt 会触发 Flow 助手反复询问模式与参数。

**改动**：
- `scripts/export_handoff.py` & `scripts/export_html.py`（v0.6.1）& `assets/templates/export/script-compilation.html`：新增 `build_flow_chat_prompt()`，在交付控制台 Tab 3 与 Markdown 操作卡中默认提供 **「📋 复制 Flow 对话指令」**（自动拼接模式、Omni 1.2 Flash、首图构图锁定、时长、比例、720p、生成数量 1 个 + 英文 Prompt，贴入 Flow 对话框直接回车不触发反问），并保留 **「📋 仅复制纯英文 Prompt」** 按钮；同步修正 Flow 3 项总附图上限校验（分镜图 + 最多 2 项角色/产品参考）。
- `references/compilers/google-flow-veo.md` & `references/channels/studio-runbook.md`：写入 S01 实拍成片验证结论（`3 Credits/s` 精确计费、Reference-to-Video 近 1:1 构图保真 + 角色卡绑定、下载内置 `1080p 已高清重塑`、首笔确认可点「在项目中一律批准」）。
- `README.md` / `README.en.md` / `docs/preview/peach-oolong-wonderland/`：同步版本与在线预览控制台。

---

## [0.37.2] — 2026-12-09

### Google Flow Web 实测规则回写（`google-flow-veo` 升至 `measured`）

**背景**：在《一口坠入桃韵奇境》真实项目浏览器联调 Google Flow 时，实测确认了 3 条与纸面假设不同的硬约束（纯 Web 沙盒无法直读本地磁盘路径、默认模型已升级为 `Omni 1.2 Flash` 仅原生支持 720p/360p 需界面 1080p 升频、「首帧图生视频」与「参考图生视频」互斥）。

**改动**：
- `references/compilers/google-flow-veo.md` & `references/compilers/INDEX.md`：`adapter_status` 升至 `measured`（标注 Flow Web 轨已实测 / Veo API 轨为文档核实）；补充 `google-flow-omni1.2-flash` / `gemini-omni-1.2-flash` 模型标识与 `360p` 分辨率项；固化「Step 0 批量拖库 → 优先纯单张首帧图生视频（720p 出片 + 1080p 升频）→ 漂移镜头切参考图生视频兜底」三步实测工作流。
- `references/channels/studio-runbook.md`、`assets/templates/export/script-compilation.html`、`scripts/export_html.py`、`scripts/export_handoff.py`：在 Web 操作卡 Step 0 提示批量全选 `frames/` 拖入 Flow 画布/库，并在同时存在 Start Frame 与 Ingredients 的卡片上自动展示 Flow 互斥通道与升频提示。
- `README.md` & `README.en.md` & `docs/preview/peach-oolong-wonderland/`：同步更新能力矩阵状态与在线交互预览包。

---

## [0.37.1] — 2026-12-09

### 实测反哺升级：生图模型适配器（Seedream 5.5 + Google Nano Banana）& 交付控制台 × 分镜板双向实时联动

**背景**：在 Google Flow（Veo 3.1）真实项目实测中，验证了最新主力生图模型（火山引擎 Seedream 5.5 与 Google Nano Banana），同时发现了 Phase 7.5 交互式交付控制台与分镜板的 4 项实战 UX 痛点（缺少素材引用计数、缺少完整本地输出路径与复制、缺少控制台与分镜板双向联动且分镜板 `{{else}}` 存在重复占位框 Bug、缺少包含全部参考图/分镜图/输出路径/Prompt 的全套一键复制）。

**改动**：
- **生图模型适配更新（实测驱动）**：
  - `references/image-gen-routing.md`、`references/media/image-gen-guide.md`、`references/volcano-engine-integration.md`：更新火山引擎默认主力生图模型为 **Seedream 5.5**（`doubao-seedream-5-5-261028`，实测支持 `--size 2560x1440`、无损 PNG `ark-gen.png` 输出与多参考图路径直传，保留 5.0-lite/4.5 降级）；新增 **Google Nano Banana**（Antigravity 内置 `image-generator` / Gemini API `gemini-nano-banana-2.1`）实测档，支持高保真中文包装排版与无水印资产输出，并沉淀「Nano Banana 锚点资产 + Seedream 5.5 批量多参考首帧」混合实测工作流。
- **交付控制台 × 3×3 分镜板双向联动与一键复制升级（`export_html.py v0.6.0`）**：
  - `scripts/export_html.py`：修复 `_fill_item()` 与顶层模板引擎 `{{#if}}...{{else}}...{{/if}}` 切分 Bug（消除分镜板已有图片时仍重复渲染 `🎬 待生成` / `⏳ 待审核` 占位块的问题）；新增同目录兄弟 HTML 自动发现与双向锚点链接（`storyboard.html#panel-N` ↔ `compilation-console-*.html#shot-S0N` / `#studio-S0N`）；新增素材引用计数徽标、完整本地输出路径/目录计算，以及全片级（`master-bundle-md` / `all-paths-txt`）与单镜级（`shot-pack-*` / `studio-pack-*`）一键复制载荷生成。
  - `scripts/export_handoff.py`：新增 `infer_output_root()` / `resolve_output_dir()`，修复 `model_compilation.output_root` 已含 `renders` 时二次嵌套拼接 `renders/renders` 的隐患；`build_studio_runbook_markdown()` 同步补充全局素材引用统计、视频输出根目录与逐镜完整输出路径。
  - `assets/templates/export/script-compilation.html` & `assets/templates/export/script-storyboard.html`：新增顶部互跳导航、全局素材统计徽标、输出根目录一键复制、全片完整执行包与全部路径清单一键复制按钮、单镜全套复制按钮、Google Flow 卡片 Start Frame / Ingredients 缩略图与独立路径复制按钮、分镜预览条，以及基于 `localStorage`（`muse_video_done::<title>`）的出片状态跨页实时同步。

**验证**：`python -m compileall -q scripts`、`python scripts/build_index.py --check --deps --quiet`、`python scripts/validate_compilation.py` 全部通过；重新导出 9 镜项目 HTML 核验 0 未替换占位符、0 重复占位框、0 嵌套路径异常。

---

## [0.37.0] — 2026-12-08

### 下游编译器升级：三层正交架构（多模型方言 × 三大交付载体 + 交互式一键复制控制台）

**背景**：原 Phase 7.5 编译器与 Schema、HTML 模板深度绑定 Seedance 2.0（单值 enum、硬编码 `arkcli_command` / 5 槽 / 6 段式 / CNY），既难以扩展至 Seedance 2.5、Sand.ai MAGI-2、可灵 Kling、阿里通义万相 Wan、MiniMax 海螺、Google Flow/Veo 3.1 等多元视频生态，也无法自动化输出 Google Flow 网页工作台操作卡与 WorkBuddy 等通用执行 Agent 的一键复制分场任务书。

**改动**：
- **Schema & 字段元数据解耦（100% 向后兼容）**：
  - `assets/schemas/project-state.json` & `metadata/fields.yaml`：`model_compilation.target_model` 改为自由字符串；新增 `provider`、`delivery_channel`（`api_bundle` / `studio_runbook` / `agent_handoff`）、`adapter_status`、`project_root`、`batch_groups`、`compilations` 多目标存储；`shots[]` 放宽 `duration` / `resolution` 约束并新增 `panel_ids`、`shot_intent`、`prompt_mode`（`motion_first` / `full_visual`）、`sub_model`、`negative_prompt`、`camera_control`、`ordered_assets`、`execution`、`cost_estimate`；`file_registry` 新增 `remote_refs` 多平台远程凭证映射。旧字段 `arkcli_command` / `estimated_tokens` / `estimated_cost_cny` 全保留双轨读取兼容。
- **编译器按需拆分（薄中枢 + 7 适配器 + 3 载体）**：
  - `references/model-compiler.md` 重构为薄中枢（通用语义 IR + 选模/选载体路由 + 确定性校验入口）；
  - `references/compilers/`（新增 9 文件）：`_TEMPLATE.md`、`INDEX.md`（自动生成）、`seedance.md`（2.0 & 2.5）、`sand-magi2.md`（原生 `/v2/generations` + `/v1/assets` + Ark 兼容端点）、`kling.md`（2.5/3.0/Omni/4.0 + `camera_control` JSON）、`alibaba-wan.md`（Wan 2.6/2.7+ I2V/R2V 自动子路由 + `characterN` 标签 + Multi-Shot）、`minimax-hailuo.md`（15 官方方括号运镜表 + 1080P=6s 硬校验 + S2V 分流）、`google-flow-veo.md`（Flow Web 操作卡 + Veo 3.1 SDK 双轨）、`generic-agent.md`（固化 WorkBuddy 实测运动优先 + 优先级通道规则）；
  - `references/channels/`（新增 3 文件）：`api-bundle.md`、`studio-runbook.md`、`agent-handoff.md`。
- **确定性工具链 & 交互式交付控制台**：
  - `scripts/validate_compilation.py`（新增）：读取适配器 YAML Frontmatter 能力边界，执行本地磁盘路径存在性、时长/分辨率/比例/槽位硬约束、原生音频冲突、JSON 语法与字幕挂载干跑校验；
  - `scripts/export_handoff.py`（新增）：确定性生成带完整本机绝对路径的 WorkBuddy 分场/全片 Markdown 任务包、Google Flow Web 操作卡与 API 工程清单；
  - `scripts/export_html.py`（v0.5.0）+ `assets/templates/export/script-compilation.html`：升级为单文件零依赖交互式交付控制台（三视图 Tab 切换、全局本机根路径实时重写、Prompt/路径/API/整场任务书一键复制按钮、XML 标签正确转义、`localStorage` 进度勾选）；
  - `scripts/build_index.py`（v0.2.0）+ `scripts/inventory.py`：自动校验并生成 `references/compilers/INDEX.md`，新增 `compiler` / `channel` 分类。
- **管线与文档同步**：更新 `references/pipelines/default.md`、`references/downstream-integration.md`、`references/media/tool-matrix.md`、`CONSTITUTION.md`、`SKILL.md`。

**验证**：CI 三查（`compileall` / `build_index.py --check --deps` / JSON Schema meta-schema + 全部示例校验）+ `SKILL.md` ≤3000 字符检查 + `guangdong-slipper` 真实项目端到端校验与三载体导出 + 多目标（MAGI-2 / MiniMax / Wan / Kling / Google Flow）合成校验用例全通。

**迁移**：既有 Seedance 2.0 项目零破坏，可直接运行新 `validate_compilation.py`、`export_html.py --compilation` 与 `export_handoff.py`。

---

## [0.36.7] — 2026-09-30

### README 版式调整：实测成片前置

**背景**：用户要求将「实测成片」（成片结果）调整到「项目实测」（制作过程截图）之前——成片优先、先看结果。

**改动**：
- `README.md` / `README.en.md`：「实测成片 / Rendered Shots」节移至「项目实测 / Project Showcase」节之前；版本行更新

**影响范围**：2 文件（双 README 节序调整，不含版本矩阵）。

**验证**：节点顺序复核（成片 → 实测 → 工作流）· build_index 0/0 · EOL 0 MIXED · 线上 raw 复核随推送。

**迁移**：无。

---
## [0.36.6] — 2026-09-30

### 实测成片上架：3 段渲染镜头（GIF 内联循环 + MP4 在线播放）

**背景**：用户挑选 3 段实测渲染镜头（项目共渲染 13 镜）→ README 新增「实测成片」展示（用户批准：GIF 内联 + 点击看原片方案）。

**改动**：
- `docs/preview/guangdong-slipper/renders/`（新增）：3 段 MP4 原片直拷不改码（s1/shot_p3 · s2/shot_p5 · s3/shot_p10，共 ≈12MB）；Pages 在线播放（S2/S3 含立体声）
- `docs/images/renders-0{1,2,3}-*.gif`（新增 3 张）：600px / 10fps / 128 色 GIF 预览（合计 ≈9.7MB，自动循环）
- `README.md` / `README.en.md`：新增「实测成片 / Rendered Shots」节（GIF 内联 + 点击 → MP4）；版本行更新
- `.gitignore`：`!docs/**/*.mp4` 例外（`*.mp4` 全局忽略为既有设计）

**影响范围**：12 文件（新增 6 = MP4 ×3 + GIF ×3；修改 6 = 双 README / .gitignore / SKILL / CONSTITUTION / CHANGELOG，不含本条目）。

**验证**：GIF 目检（抽帧无色带 / 马赛克；抖动克制）· MP4 直拷字节一致 · 线上播放与链接复核（6 链接）· build_index 0/0 · EOL 0 MIXED。

**迁移**：无。

---
## [0.36.5] — 2026-09-30

### 拉片表上架：Phase 1 拆解页在线预览 + README 06 升级可点击

**背景**：Phase 1 拉片分析同样产出了完整 HTML（`shotlist_v1.html`）——按 01–04 同款「图 = 页面截屏 + 点击打开完整页」待遇上架（用户拍板：方案 A）。

**改动**：
- `docs/preview/guangdong-slipper/reference/`（新增预览包）：`shotlist_v1.html` + 80 帧（按页面引用精确打包，2.97MB）；自包含、无外部依赖
- `docs/images/gallery-06-reference-deconstruction.jpg`：画廊 06 图更换为拉片表截图（1239×1495；标题 + 拆解说明 + 完整第 1 节）
- `README.md` / `README.en.md`：06 行改为「图 → 链接拉片表完整页」（与 01–04 同款）；引言改「点击 01–04、06」；版本行更新

**影响范围**：87 文件（新增 81 = reference 预览包；修改 6 = 双 README / 06 图替换 / SKILL / CONSTITUTION / CHANGELOG，不含本条目）。

**验证**：拉片表预览包本地渲染 80/80 全载零损坏 · 隐私扫描 clean（html 无本机路径）· build_index 0 errors / 0 dead links · EOL 0 MIXED · Pages 链接随推送复核（shotlist + gallery-06）。

**迁移**：无。

---
## [0.36.4] — 2026-09-30

### 项目实测画廊：README 实拍截图（单列）+ GitHub Pages 在线预览

**背景**：一次完整实测（guangdong-slipper《把广东省拖拍成奢侈品大片》90s 棚拍广告全链路）后画廊解冻——用户拍板（①6 图 ②单列布局 ③B 方案最完整在线预览）；README 从纯文字升级为实拍画廊 + 可点开的完整成品页。

**改动**：
- `docs/images/`（新增 6 张实拍截图 · 1185px 宽）：分镜总览 / 分镜中段 / 编译预览（S01 展开态）/ 文学剧本（标题页+场景1）/ 成片封面（竖+横合成）/ 参考视频拆解（拉片帧阵列）
- `docs/preview/guangdong-slipper/`（新增自包含在线预览包）：分镜页 + 编译预览（原生 details 手风琴）+ 文学剧本 + 24 张压缩帧（1200px / q5）+ 参考海报；HTML 副本引用改写（.png→.jpg）
- `README.md` / `README.en.md`：新增「项目实测」单列画廊节（6 图 + 图注 + 01–04 点击在线预览）+ 目录树登记 docs/ 行 + 版本行更新
- `.nojekyll`（新增）：Pages 静态直出（跳过 Jekyll 对 md 的渲染处理）
- `.gitignore`：docs/ 图片白名单例外（`!docs/**/*.png` / `!docs/**/*.jpg`，沿既有 assets/examples / cases/assets 例外惯例）
- `CONSTITUTION.md`：目录树登记 docs/ + 版本尾注 v0.36.4

**影响范围**：41 文件（新增 35 = docs 34 + .nojekyll；修改 6 = 双 README / CONSTITUTION / SKILL / CHANGELOG / .gitignore，不含本条目）。

**验证**：预览包本地渲染实测（分镜 19/19 · 编译预览 51/51 图全载零损坏 · accordion 19 组正常）· 隐私扫描（三个 HTML 无本机路径）· build_index 0 errors / 0 dead links · EOL 0 MIXED · Pages 随推送启用并复核链接。

**迁移**：无。

---
## [0.36.3] — 2026-09-29

### 仓库质量门：GitHub Actions CI（语法 / 索引 / 契约）

**背景**：公开仓库质量门补全（用户 2026-09-29 批准，包 3）—— 此前检查依赖本地会话手动执行；CI 上线后每次 push / PR 自动验证。

**改动**：
- `.github/workflows/quality-gate.yml`（新增）：Python 3.11 —— ① 全脚本语法检查（compileall）② build_index --check --deps（死链门禁）③ 示例项目 × schema 契约校验（Draft 2020-12 含 meta-schema 自检；依赖 pyyaml + jsonschema）
- `README.md` / `README.en.md`：目录树登记 CI 行
- `CONSTITUTION.md`：目录树登记 .github/workflows/ + 版本尾注

**影响范围**：4 文件（3 改 + 1 新增，不含本条目与版本矩阵）。

**验证**：本地 dry-run 三步骤全过（compileall ✓ / build_index 0 errors 0 dead links ✓ / 契约 2 示例 0 errors + meta-schema OK ✓）· YAML 解析 ✓ · CI 首跑经 gh run 复核 ✓

**迁移**：无（纯基础设施新增）。

---
## [0.36.2] — 2026-09-29

### 仓库门面收口：README 中英双语重写 + MIT LICENSE + 仓库描述更新

**背景**：公开仓库门面刷新（用户 2026-09-29 批准——画廊另批、About 采用调整版文案）。README 冻结于 v0.8.1（54 文件 / 16 案例 / 7 阶段旧口径 + registry.yaml 幽灵）；仓库无 LICENSE（GitHub 判定 NULL）与英文版；仓库描述为旧格式（非家庭惯例「中文｜English」）。

**改动**：
- `README.md`：全量重写（13 节骨架）——38 案例 / 6 角色 / 8+1 阶段 / 4 导出格式口径更新；通用 Agent Skills 定位（适配任何 AI Agent，Hermes 仅示例）；新增产出 / 门禁 / 开发自检 / 致谢 / 许可证节
- `README.en.md`（新增）：同结构英文版 + 语言互链
- `LICENSE`（新增）：MIT © 2026 Jiang Yong Luo
- `CONSTITUTION.md`：目录树登记 README.en.md / LICENSE 两行 + 版本尾注
- GitHub About：description 更新（调整版中文｜English 文案）

**影响范围**：5 文件（README 重写 + README.en 新增 + LICENSE 新增 + CONSTITUTION + 版本矩阵）。

**验证**：互链双向核 ✓ · 相对链接死链核 ✓ · git grep MIT 核（无第三处）✓ · EOL 保持 ✓ · build_index --check --deps 0/0 ✓ · gh description 读回 ✓

**迁移**：无（纯文档层；脚本 / schema / 管线零改动）。

---
## [0.36.1] — 2026-09-29

### 债务清偿 D2：validate_state 字幕绑定软检查（B-3 缓解第三腿补齐）

**背景**：F 轮债务扫描新发现——评估报告 §2.3 B-3（挂载孤儿）三条缓解中「validate_state 软检查」未实现（F2 批次未动 validate_state.py）。裁定 D2:a——补齐：镜像 check_first_frame_registry 模式，Phase 7 非阻塞软检查。

**改动**：
- `scripts/validate_state.py`：新增 `check_subtitle_bindings`（Phase 7 软检查——① panel_id 悬挂（无对应 storyboard panel）→ 警告；② 无 panel_id 未绑定条目计数 → 警告；均非阻塞）+ 接入 `validate()` 第 8 项

**影响范围**：1 文件 +48/−0 行（不含本条目与版本矩阵）。

**验证**：单测 6 例（空 / 无字幕 / 悬挂 / 未绑定 / 正常 / 混合）全 PASS + 内容断言 ✓ · 双项目 phase 2–7 回归与基线一致（wes-cat P7 保持 1 条既有警告、guangzhou 0，字幕检查零新警告）✓ · 注入副本（绑定存在）零新警告 ✓ · py_compile ✓ · build_index --check --deps 0/0 ✓ · EOL 保持（LF）✓

**迁移**：无破坏性变更（纯新增软检查；无字幕项目行为不变）。

---

## [0.36.0] — 2026-09-29

### 债务清偿 D1：示例数据 × schema 枚举对齐 — storyboard[].layout additive 扩展（扫描驱动）

**背景**：F 轮债务扫描（b01acf6..3ed32cc 区间 + 全仓）新发现——`assets/examples/` 两个示例项目各 4 处 `storyboard[].layout` 使用 `extreme-wide` / `extreme-close-up` / `medium-close-up`，超出最小枚举（wide / close-up / medium / detail / establishing）；此前校验口径（双项目）未覆盖示例。裁定 D1:a——按实测值 additive 扩展枚举（示例教学产物不动）。

**改动**：
- `assets/schemas/project-state.json`：`storyboard[].layout` enum additive +3 值（extreme-wide / extreme-close-up / medium-close-up）+ description 注记（生成门禁仅依赖 wide / establishing）

**影响范围**：1 文件 +1/−1 行（不含本条目与版本矩阵）。

**验证**：meta-schema (Draft 2020-12) ✓ · jsonschema 四口径——wes-cat 0/0 · guangzhou 0/0（保持）· sci-fi-short 4→0 · studio-ad-full 4→0（仅修复项、零新增）✓ · build_index --check --deps 0/0 ✓ · EOL 保持（LF）✓

**迁移**：无 —— 枚举放宽（additive），既有数据零影响。

---

## [0.35.1] — 2026-09-29

### F3.1：音频适配参数回填 — 官方文档核实（需求 C 续）

**背景**：v0.35.0 交付时两处适配章节为「📄 拟制」；用户提供官方文档链接（MiniMax 音乐生成 / 火山 DoubaoVoice 音频生成 HTTP）→ 按文档回填参数。未实测（专项试跑后升级 ✅）。

**改动**：
- **audio-gen-routing.md**：
  - §适配：MiniMax Music 3.0——端点 `POST https://api.minimax.cn/v1/music_generation`、`music-3.0` 模型族（Token Plan / 付费，RPM 120）、`prompt`（≤2000）/ `lyrics`（结构标签；非纯音乐必填 ≤3500）/ `is_instrumental` / `lyrics_optimizer` / `audio_setting`（44100 · 256000 · mp3）/ `output_format`（hex / url 24h）参数表 + 官方调用示例；**收录可用性公告**（2026-08-20 起付费接口不对新用户开放、免费接口停止——替代：MiniMax Audio 产品 / 开源模型 `MiniMax-Music3`（HF / ModelScope））
  - §适配：配音（TTS）——火山 DoubaoVoice 音频生成：端点 `POST https://openspeech.bytedance.com/api/v3/tts/create`、`X-Api-Key` 鉴权、`seed-audio-1.0`（16 语种 + 时间轴控制）、`text_prompt` 三模式（纯文本 / 参考音频 `@音频N`≤3 / 参考图片≤1）、`audio_config`（format / sample_rate / speech_rate / loudness_rate / pitch_rate / `enable_subtitle` 词级时间戳）、单次 ≤120s、水印与内容制作信息字段 + 与 `sound.narration` 映射建议（专项细化）
  - §音频路线选择：新增「音乐可用性提示」段
- **downstream-integration.md**：MiniMax / 火山方舟两行更新（含可用性警示与开源替代）

**影响范围**：2 文件 +版本矩阵。

**验证**：官方文档双源抓取成功（r.jina.ai 渲染通道，MiniMax 8.1KB / 火山 7.8KB）✓ · EOL 保持 ✓ · build_index 0/0 ✓

**迁移**：无（文档内容更新，无 schema / 管线变更）。

---

## [0.35.0] — 2026-09-29

### 批次 F3：视频配乐与配音 — 可选路线 + 解耦（需求 C）

**背景**：三项新需求裁定 C 组——路线询问 Phase 5 末尾（C1）；音轨文件 registry + 清单 audio_gen（C2）；新建 audio-gen-routing.md（C3）；执行边界＝仅编译指令 + 编译后询问引导；音乐首批适配 MiniMax Music 3.0；配音规划火山方舟·暂不测试（C4）；sound.narration 对象化（C5）；询问规则镜像 + 商用授权行（C6）；sound 命名漂移随批修正（D1）。

**改动**：
- **新增 `references/audio-gen-routing.md`**：§音频路线选择（R1 native / R2 external / R3 none / R4 mixed）+ §未适配模型处理 + §音轨登记规则 + §适配：MiniMax Music 3.0（📄 拟制·待专项）+ §适配：配音（火山方舟规划）+ 商用授权提示
- schema：顶层 `audio_gen`（route / music{target_model, brief, segments} / voice{target_tool, params, lines} / sfx{sources} / _meta）；`sound.narration` 对象（8 参数）；`file_registry.asset.asset_type` 枚举 + `audio`
- fields.yaml：audio_gen ×4 + sound.narration + sound 3 条补注册（music_refs / narration_language / silence_usage）+ file_registry.asset 描述更新
- default.md：Phase 5 产出行命名修正 + 步骤 3b（音频路线询问）；Phase 7.5 输入/产出 + 步骤 4h + 步骤 7b（音频模型引导）
- sound-designer.md：产出位置命名修正 + sfx_notes + 旁白模板对象化注记 + 音频生成 brief 能力
- tool-matrix.md / CONSTITUTION（目录树 + 数据流框线）：命名漂移修正 + audio-gen-routing 入树
- reference-image-over-text.md：资产协议表 + 音频资产行
- model-compiler.md：输入表 + §音频编译（分支 + 对轨纪律）
- validate_state.py：资产检查支持 `audio` 类型/前缀
- script-storyboard.html + export_html.py：声音设计区（music / refs / narration / silence / sfx / 路线；无声音项目自动隐藏）

**影响范围**：13 文件（12 改 + 1 新增）+317/−15（不含本条目与版本矩阵）。

**验证**：meta-schema ✓ · 双项目 0/0 ✓ · fields 79 路径解析（余 1 设计性）✓ · EOL 0 MIXED ✓ · py_compile ×2 ✓ · 资产检查 audio 单元 1/1 ✓ · **渲染冒烟**（有/无声音双态：声音区正确显隐、0 占位符泄漏）✓ · build_index 0/0 ✓

**迁移**：无破坏性变更（全 additive）；声音文档命名对齐实现（旧文档名 sfx_map / silence_strategy / reference_tracks 废止——测试项目旧数据不迁移，随 deprecated 双轨）。

---

## [0.34.0] — 2026-09-29

### 批次 F2：视频字幕文案 — 解耦层 + 故事板联动（需求 B）

**背景**：三项新需求裁定 B 组——顶层 `subtitles[]` 解耦（B1）；下游交付＝编译 spec + 展示（B2，SRT 后续可选）；panel 为主挂载 + scene 兼容（B3）；属性最小集 serif/sans · bottom/top/center · zh/en/bilingual（B4）；文案来源 dialogue 派生默认 + design/narration 可选 + 审核纳入（B5）。

**改动**：
- schema：新增顶层 `subtitles[]`（optional）——subtitle_id / panel_id（主挂载）/ scene_id / text_zh / text_en / language_mode / font_family / position / source / timing_note / speaker；`model_compilation.subtitles[]`（字幕合成 spec：名义时间轴 + 样式 + style_note）
- fields.yaml：注册 `subtitles` + `model_compilation.subtitles`（version_added 0.34.0）
- default.md：Phase 4 产出行 + 步骤 1b（Writer 派生/手写字幕）+ 审核字幕检查；Phase 6 输入/产出行 + 步骤 2b（panel 绑定）；Phase 7 确认门禁文案含字幕；Phase 7.5 输入/产出 + 步骤 4g + 步骤 8 核对
- script-storyboard.html + export_html.py：卡片新增 `_subtitles` 字幕行（`build_subtitle_line`：文本 / 语言·字体族·位置；未绑定条目跳过）
- script-compilation.html：shot 卡片新增「字幕（烧录 spec）」块
- model-compiler.md：新增 §字幕合成 spec（纪律：**字幕不进 video prompt**；挂载孤儿警告；SRT 后续可选）
- verification-checklist.md：字幕三项检查（悬挂 / dialogue 一致性 / 双语匹配）

**影响范围**：8 文件 +161/−11（不含本条目与版本矩阵）。

**验证**：meta-schema ✓ · 双项目 0/0 ✓ · fields 71 路径解析（余 1 设计性）✓ · EOL 0 MIXED ✓ · py_compile ✓ · **渲染冒烟**（注入测试字幕：故事板卡片 + 编译预览块渲染正确、未绑定条目跳过）✓ · build_index 0/0 ✓

**迁移**：无破坏性变更（全 additive；无字幕项目行为不变）。

---

## [0.33.0] — 2026-09-29

### 批次 F1：参考图/生图产物资产化（需求 A）

**背景**：三项新需求评估 18 项决策点全部获裁定（2026-09-29）；F1 = 需求 A「参考图与分镜生图资产化管理」——asset_type 分开枚举（character / product / key_shot / prop（预留））+ 资产生成门禁 + char_ / prod_ / shot_ / prop_ 命名。

**改动**：
- schema：`file_registry` 条目新增 `asset` 三键（全 optional additive）——`asset_type`（character 关键人物形象 / product 产品主体 / key_shot 关键分镜（含场景和道具）/ prop 关键道具（预留）；分开枚举、可扩展）、`asset_id`（char_ / prod_ / shot_ / prop_ 前缀）、`is_canonical`（代表图标记，每资产至多 1；角色优先级：用户原照 > 生成图）
- fields.yaml：注册 `file_registry.asset`（version_added 0.33.0）
- default.md：Phase 3.5 新增步骤 0.5「资产生成门禁」（候选清单 → 用户决策「是否生成 + 范围」）；步骤 3 补三视图资产化形式；新增 3b 产品资产图；步骤 3.5 补 `asset` 登记与 canonical 规则；Phase 6 步骤 5b 补 key_shot `asset` 键（`shot_p<panel_id>`）
- image-gen-routing.md：注入规则补产品/道具资产行；登记回写补 asset 三键
- model-compiler.md：5 槽 P4 补 canonical 道具解析；多模态引用映射补资产协议行
- reference-image-over-text.md：新增 §资产引用协议（四类资产表 + canonical 优先级 + 双轨回退解析）
- validate_state.py：新增 Phase 7 软检查 `check_asset_registry`（枚举合法性 / 前缀一致性 / canonical 唯一性；非阻塞）

**双轨兼容**：无 `asset` 键的条目按既有命名约定解析（行为与 v0.32.x 一致）；旧命名（cat_ref 等）零破坏。

**影响范围**：7 文件 +121/−9（不含本条目与版本矩阵）。

**验证**：meta-schema (Draft 2020-12) ✓ · 双项目 wes-cat 0/0、guangzhou 0/0 ✓ · fields 69 路径解析（仅设计性 `_meta_per_section`）✓ · EOL 各文件约定保持 0 MIXED ✓ · py_compile ✓ · validate_state Phase 7 冒烟 + 资产检查正例 4/4 ✓ · build_index --check --deps 0/0 ✓

**迁移**：无破坏性变更（全 additive）。

---

## [0.32.1] — 2026-09-29

### 债务清偿批次 E：Schema script 段缺口群 + 文档一致性（扫描驱动）

**背景**：v0.32.0 基线债务扫描（账本 §11.14）——8 项独立复核 + handoff 六项开放项逐项核查 + v0.31.0..v0.32.0 提交审计（12 项复核全过）后，两批获准实施（E1/E2）；README 刷新、视频侧本地通道实测、build_index G5 升级未获批准（维持现状）。

**E1 — Schema 补缺（T1 类残余缺口群）**：
- `assets/schemas/project-state.json`：
  - `script.character_bible[]` 补完整定义（character_id / name / identity{archetype, personality, background, motivation, flaw, role_arc} / voice{speech_style, pace, catchphrase, vocal_quality}）——writer.md §角色身份定义模板 + 双项目实测结构
  - `script.synopsis`、`script.scenes[].summary / emotional_curve / narrative_function` 补定义（按实测）
  - `vfx.transitions[].to_scene` → `["integer", "null"]`（收官转场无目标场景；guangzhou 旧数据 1→0 闭环）
- `metadata/fields.yaml`：新注册 4 条（synopsis / summary / emotional_curve / narrative_function；version_added=0.2.0 实证值）+ vfx.transitions 注记

**E2 — 文档一致性（7 文件 17 处）**：
- 阶段数口径统一「8 阶段 + 1 预留」6 处（default.md 标题 / CONSTITUTION 目录注释 / fast-track 2 处 / 两个 examples README）
- `narrative_structure` → `structure`（与 schema/fields.yaml/实测数据三方一致）4 处：CONSTITUTION 数据流框线 / default.md 2 处 / writer.md
- 措辞对齐 2 处：`slug/setting/summary` → `scene_title/location/summary`（default.md + CONSTITUTION 框线，框线等长保持）
- `volcano-engine-integration.md` 与 D0 实测对齐 7 处：@ 示例 → `first:URL` 形式 / flag 表 @ 标注 bug / Workaround 段补 2026-09-29 实测更新（图侧 `ref:file://D:/` 钉定、视频侧未实测）/ 裸模型名 3 处补全版本号

**未处置（未批准/维持）**：README 刷新（v0.8.1 冻结 N1）；视频侧本地通道实测；build_index G5 升级；SKILL.md 字符豁免维持（≈3,754 字符）；180 条技法相似警告维持。

**影响范围**：9 个文件（E1 2 文件 +75/−2；E2 7 文件 +19/−17；不含本条目）。

**验证（全部实测）**：meta-schema (Draft 2020-12) ✓ · 双项目 jsonschema 校验 wes-cat 0/0、guangzhou 1→0 ✓ · fields.yaml 68 路径解析（余 1 设计性 `_meta_per_section`）✓ · EOL 各文件按既有约定保持（0 MIXED）✓ · build_index --check --deps 0/0 ✓ · 残留扫描归零（README/CHANGELOG 保留项除外）✓

**迁移**：无破坏性变更（全 additive；to_scene null 为类型放宽）。

---

## [0.32.0] — 2026-09-29

### 批次 D：生图模型路由（解耦）+ 参考图直连生图 + 生图产物入编译链

**背景**：批次 C 后仍有两条断链——①参考图无法注入生图模型（分镜生图）；②生图产物（moodboard / 分镜图）无法进入编译链喂视频模型。用户裁定：**解耦**（不锁 Seedream；镜像视频侧 §模型选择 路由；先让用户选生图模型；skill 无参数的查模型文档）。

**新增**：
- `references/image-gen-routing.md`：生图模型路由与适配中枢——选择流程（镜像 model-compiler §模型选择）+ 适配章节（「适配：Seedream」✅ 2026-09-29 实测钉定；「适配：ComfyUI」📄 归纳）+ 参考图注入规则 + 未适配模型处理（读官方文档）+ 扩展指南
- Project State 顶层 `image_gen`（optional）：生图模型选择落点（`target_model` 自由字符串、不设 enum）
- `storyboard[].refs_used`（optional）：panel 生成输入的溯源
- `model_compilation.shots[].panel_id`（optional）：first_frame_ref 解析键

**修改**：
- `references/pipelines/default.md`：Phase 3.5 新增步骤 0（生图模型选择）+ 生成注入参考图 + 步骤 3.5 产物登记；Phase 3 步骤 4 改造；Phase 6 步骤 5 注入 + 新增 5b 登记（原子动作）；Phase 7 选项 C 覆盖规则；Phase 7.5 步骤 4f 解析指针；跨阶段依赖补行
- `references/model-compiler.md`：§多模态引用映射（first_frame_ref 解析规则 + first_frame / reference_image 分工澄清）+ 输入表 / 标签表 / 5 槽表更新 + 干跑清单 +2
- `scripts/validate_state.py`：Phase 7 软检查——已生成未登记的 panel → WARNING（非阻塞）
- `scripts/export_html.py`（v0.4.1）+ `assets/templates/export/script-compilation.html`：编译预览多模态引用映射扩展（首帧 / 尾帧行 + 未注册标记）
- `SKILL.md` / `CONSTITUTION.md` / `metadata/fields.yaml` / `references/media/image-gen-guide.md` / `references/downstream-integration.md`：路由入树 + 字段注册 + 交叉链接 + 版本矩阵

**D0 实测钉定（2026-09-29，Windows / arkcli v1.0.1）**：
- **通道**：`--input 'ref:file://D:/<正斜杠路径>'`（两斜杠 + 盘符）✅ 实测通过（单 / 双参考）；`@路径` 全系 ✗（invalid port，v1.0.1 未修复）；三斜杠 `file:///` ✗；`data:` ✗
- **参数**：Seedream 4.5 `--modality image` / `--size 2048x2048`（下限 ≈3.69M px）/ 多参考 ✓ / 输出固定名 `ark-gen.jpeg`（须改名）/「AI生成」水印不可去（`--watermark=false` 无效）
- **陷阱**：dry-run `validated: true` 不检验真实可跑性（以真实运行为准）；`arkcli docs *` 需 ARK_DOCS_MCP_URL（未配置）
- **成本**：2 张测试图（批准预算内）

**影响范围**：12 个文件（+325/−32，不含本条目）。

**迁移**：无破坏性变更（新字段全 optional；旧项目零迁移；first_frame 缺失仅软警告）。

---
## [0.31.0] — 2026-09-28

### 批次 C：参考图引用链 + 免版权图源 + 编译确认 + 模型选择前置

**背景**：猫游广州实测反馈（2026-06-30）与四轮审计（§七-§十一）的三大优化——参考图全链路显式引用、免版权实景图源、Phase 7.5 编译确认 + 模型选择前置。批次 A/B 债务清偿后在干净基线上实施（决策 1-11 全数落地）。

**新增**：
- `assets/schemas/project-state.json`：顶层 `file_registry`（optional）——全管线参考图注册表（file_id / local_path / role / weight / source / credit / origin_url）；`model_compilation.file_registry` 保留为旧路径（双轨读取兼容）
- `assets/templates/export/script-compilation.html`：编译预览确认页模板（独立 HTML，方案 A）
- `references/free-image-sources.md`：免版权图源指南——搜索降级链（Wikimedia Commons 免 key → Unsplash/Pexels/Pixabay 会话级 key → 兜底提示用户补充）+ 来源标注 + 下载本地化纪律
- `references/reference-image-over-text.md`：参考图引用链权威源（registry 迁入 + 新增「全管线执行纪律」节：逐 Phase 规则 + 编译器检测规则）

**修改**：
- `references/pipelines/default.md`：Phase 7.5 步骤 7-8 改造（导出编译预览 HTML → 用户二次确认）；Phase 7 子步骤 6.5（模型选择前置）；Phase 6 步骤 4.5（实景参考图获取，可选）；Phase 1 步骤 4c（参考照片登记）；`--mode` 旗标修正（→ `--storyboard` / `--literary`）；双 "3." 编号修正
- `references/model-compiler.md`：§模型选择（编译前置）章节 + file_registry 双轨解析 + 输入表补行
- `references/roles/{art-director,director,dp}.md`：参考图引用纪律（步骤 0 / Vision「参考照片」字段 / DP 不重述参考图内容）
- `scripts/export_html.py`：`--compilation` 编译预览导出（v0.4.0）+ 模板引擎条件块修复（each 内嵌套 `{{#if}}` 与顶层 if/else——storyboard / literary 导出同受益：标记泄漏与失效条件块消除）
- `scripts/validate_state.py`：Phase 3 WARNING——file_registry 含角色参考图（weight≥0.8）但 characters 未引用（非 BLOCKING，决策 4/B）
- `SKILL.md`：管线描述四点更新（file_registry / 实景图源 / 模型选择 / 编译预览导出）。注：按用户 2026-09-28 指示不再强制 ≤3,000 字符（效果优先），本版净 +174（G4 处置更新）
- `metadata/fields.yaml`：顶层 file_registry 注册 + 旧行双轨标注
- `CONSTITUTION.md`：目录布局补录 3 项（script-compilation / free-image-sources / reference-image-over-text）

**影响范围**：14 个文件（+685/−38，不含本条目）。全部为 additive / 缺陷修复类变更。

**迁移**：无破坏性变更。file_registry 双轨读取兼容（旧项目 `model_compilation.file_registry` 零迁移；P0#9 迁移脚本不纳入）；旧命名 deprecated 双轨声明维持。

---
## [0.30.4] — 2026-09-28

### Schema 还债收尾 + 治理残余清理 — 补记批次 A · 小修 N2-N5 · N6 对齐 · 布局补录

**背景**：四轮审计确认 schema 与代码/模板/门禁三层失配、目录布局与磁盘现状漂移、旧命名残留于 7 个角色/管线文档。批次 A（`9cdc96c`）已补 5 处定义但未入本日志；本版完成全部剩余还债并统一补记。

**补记（批次 A，9cdc96c）**：
- `assets/schemas/project-state.json`：补 5 处定义——`director_notes.has_characters`（三态 bool/null）、`visual_dev.style_direction`、`palette[].visual_cause` + `visual_dev.visual_cause`（双写兼容）、`scene_composition`（完整子树）、`world_building`（宽容定义）
- `CONSTITUTION.md`：数据流图命名对齐 + 旧命名 deprecated 声明
- `metadata/fields.yaml`：注册 3 条（has_characters / style_direction / palette[].visual_cause）

**修改（本版）**：
- `assets/schemas/project-state.json`：`characters[]` 补 rich 结构（character_id / visual_profile / wardrobe / props / silhouette / generation_notes；visual_profile 支持单角色 object 与群体 array 双形态）；`palette[]` 补场景级结构（scene_id / scene_title / color_temp / mood / 嵌套 palette / rationale / reference）——swatch 与场景级双风格并存
- 旧命名全仓统一（31 处 / 25 行 / 7 文件）：`color_palette→palette`、`mood_references→style_refs`、`character_design→characters`（4 处 `wardrobe.color_palette` 子字段保留）
- `scripts/prompt_assembler.py`：`core_props` 死读修复——读数、输出键名、fallback 模板全统一为 `key_props`（两实测项目冒烟验证通过）
- `CONSTITUTION.md`：目录布局补录 10 项（scripts/validate_state.py、metadata/phase_gates.yaml、README.md、references/meta/、cover-design-guide、downstream-integration、model-compiler、volcano-engine-integration、media/case-study-workflow、cases/assets）；car-commercial 悬空引用占位符化
- `references/downstream-integration.md`：补 volcano-engine-integration 入链（补上缺失入链）
- `metadata/fields.yaml`：palette/characters 描述更新（双风格标注）+ 删除未维护统计块

**影响范围**：13 个文件（+118/−48，不含本条目）。schema 为 additive 双形态定义，其余为文档/注释级改动。

**迁移**：无破坏性变更。旧命名保留双轨读取兼容（deprecated）；`key_props` 输出契约经全仓扫描确认无消费者破坏。

---

## [0.30.3] — 2026-06-30

### 封面生成下游集成 — 补齐交叉引用与触发时机声明

**背景**：封面生成（cover-design-guide）缺少触发时机、数据来源与费用属性的显式声明，下游集成文档未标注零费用。

**修改**：
- `references/cover-design-guide.md`：文件头更新——调用时机（Phase 7 确认门禁通过后步骤 7，用户显式选择生成）、数据来源（`project.*` / `visual_dev.*` / `storyboard[]`，Phase 7 确认时就绪）、不依赖 `model_compilation`（Phase 7.5）
- `references/downstream-integration.md`：封面设计节增加触发时机说明 + 零费用标注
- `references/pipelines/default.md`：Phase 7 步骤 7 封面选项增加「建议发布前生成」上下文提示
- `SKILL.md`：版本 0.30.2→0.30.3

**影响范围**：4 个文件（+10/−4），纯文档声明补充，无行为变化。

**迁移**：无破坏性变更。

---

## [0.30.2] — 2026-06-30

### Phase 7 导出顺序修复 — 导出移到确认门禁之后

**背景**：导出步骤（分镜技术表 Excel / 文学剧本 HTML）原先位于 Phase 7 确认门禁之前（步骤 4），且未显式询问导出格式。

**修改**：
- `references/pipelines/default.md`：导出步骤从确认门禁前移到确认通过后（步骤 4→步骤 7）；显式询问用户选择导出格式（分镜技术表 Excel / 文学剧本 HTML / 视频封面）；HTML storyboard 已在门禁中生成，不重复导出；步骤编号全链更新（门禁 4→5→6→7 导出→8 Phase 7.5）
- `SKILL.md`：版本 0.30.1→0.30.2
- `CONSTITUTION.md`：版本号同步

**影响范围**：3 个文件（+30/−12），导出时机与询问流程变更（随管线执行生效）。

**迁移**：无破坏性变更。

---

## [0.30.1] — 2026-06-29

### Phase 6/7 确认门禁 + Phase 8 预留

**背景**：Phase 6 image_gen 调用为被动「可选」，用户可能错过；Phase 7 缺少确认关卡直接编译；编译后缺乏下游工具引导。

**宪法审计**：三项全票通过（5/5 原则）。Phase 8 未建设仅预留。

**修改**：
- `references/pipelines/default.md`：
  - Phase 6 步骤 5：从「可选调用 image_gen」→ 显式交互询问用户，含跳过后的回退提示
  - Phase 7 步骤 5-7：新增 HTML storyboard 确认门禁——唯一最终确认关卡。四选项（确认/就地修改/定向重生成/完整回退）+ 30s 默认通过
  - 新增 Phase 8 预留（下游工具引导，仅引导不执行，4 条建设约束）
  - 阶段总览图 / 角色矩阵 / Loop 规则 / 跨阶段依赖同步更新
- `SKILL.md`：管线描述「8 阶段 + 1 预留」，版本 0.30.0→0.30.1
- `CONSTITUTION.md`：版本号同步

**信任链**：用户确认的 HTML storyboard 中的参考图 → model_compilation 中的 file_id → Seedance 使用的图。

**影响范围**：0 个角色文件、0 个脚本文件。Phase 8 未建设。

**迁移**：无破坏性变更。

---

## [0.30.0] — 2026-06-29

### Phase 7.5 模型编译层 — 新增 Model Compiler

**背景**：Seedance 2.0 4K 实测验证——Creative Package（给人读的）和模型调用指令（给模型消费的）之间存在格式鸿沟。六段式 prompt 编译、5 槽分配、Files API file_id 管理、arkcli --extra-body 构造等操作每次都要手动完成，缺乏系统化机制。

**宪法审计**：五原则全票通过（见 `references/model-compiler.md` §边界声明）。编译器为只读消费者，不修改上游数据，不执行网络请求。

**新增**：
- `references/model-compiler.md`（新建，~500 行）：编译器角色文件。含通用编译流程、六段式 prompt 模板、双层术语翻译表、三套 5 槽分配策略（character/product/graphic）、稀疏输入处理、Narrative Anchor 保留规则、质量标记（GOOD/DEGRADED/INSUFFICIENT）、干跑验证清单、Seedance 2.0 适配章节、扩展指南
- `assets/schemas/project-state.json`：新增 `model_compilation` 字段（含 `file_registry` / `shots[]` / `shot_chain`）+ `$defs.trace_entry`
- `references/pipelines/default.md`：新增完整 Phase 7.5 阶段定义（触发条件、操作序列、审核规则）；角色激活矩阵新增 Model Compiler 列；跨阶段依赖新增一行

**修改**：
- `SKILL.md`：管线描述 7→8 阶段，版本号 0.29.0→0.30.0
- `CONSTITUTION.md`：数据流图新增 Phase 7.5 框，版本号同步
- `metadata/fields.yaml`：注册 `model_compilation` 及其 4 个子字段
- `references/volcano-engine-integration.md`：Muse Video 工作流图新增 Phase 7.5 编译层

**删除**：
- `references/seedance-model-compiler.md`：内容已完全吸收到 `model-compiler.md`

**决策记录**（5/5 全票通过）：
1. Fast-Track 不纳入 Phase 7.5（编译层仅 default pipeline）
2. prompt_trace 存主 JSON（MVP 阶段可追溯性优先）
3. Phase 7 确认后自动进入编译
4. INSUFFICIENT 质量级别暂停等用户确认
5. seedance-model-compiler.md 直接删除

**影响范围**：0 个现有角色文件受影响。Fast-Track 管线不受影响。已有项目向后兼容（`model_compilation` 字段 optional）。

**迁移**：无破坏性变更。现有项目跳过 Phase 7.5 即可。

---

## [0.29.0] — 2026-06-29

### AD 角色文件 — CHAI 反主观化规则 (commit 048812d)

**背景**：OpenMontage 架构分析发现其 Anti-Subjective Rule（CMU/Harvard CHAI 研究）——情绪形容词不约束像素，应替换为视觉原因参数。

**修改**：
- `references/roles/art-director.md`：
  - 色调方案模板新增 `visual_cause` 字段，将情绪标签翻译为具体视觉参数（光的方向/色温/强度/大气效果），供 DP 和下游模型编译器直接消费
  - 色调生成算法增加 Step 3b：情绪标签→视觉原因翻译→写入 visual_cause
  - Agent Prompt「你不得」列表新增：禁止只用情绪形容词而不给视觉原因参数

**设计边界**：AD 保留「情绪→颜色」的抽象层级，visual_cause 为附加字段不替代 mood。完整词汇表（visual-vocabulary.md）留给 Phase 7.5 编译器开发时统一建立。

### Phase 3.5 风格定样 — 条件性子阶段 (commit 45e7546)

**背景**：OpenMontage Sample-First 协议——phase 3 产出文字，用户 phase 6 才看到画面。如果风格跑偏，phase 4-5 白做。

**修改**：
- `references/pipelines/default.md`：Phase 3 和 Phase 4 之间新增 Phase 3.5 条件性子阶段——2-3 张场景 moodboard + 每角色 1-2 张概念图，用户看图确认后锁定风格
- `SKILL.md`：管线描述拆为「Phase 3 文字 + Phase 3.5 定样」

### CONSTITUTION 数据流图修正 — 实际管线同步 (commit 99ec965)

**背景**：CON 数据流图自 v0.28.0 未更新，与实际 default.md 不一致（Phase 2-3 标注为并行但实际串行；Phase 4-5 合并但实际分开；缺少 Phase 3.5 和 Phase 5）。

**修改**：
- `CONSTITUTION.md`：数据流图全量重写为 8 阶段独立展开；规则 4「并行阶段」→「串行阶段+Phase 4 内链」；新增规则 5 Phase 3.5 条件性
- `SKILL.md`：版本号 0.28.0 → 0.29.0

### SKILL.md 瘦身 — 回归 ≤3,000 字符路由器 (commits f0e029d + d5e4172)

**背景**：SKILL.md body 4,010 chars，超出宪法限额 34%。案例引用/下游对接/INDEX自动化/禁止事项/产出验证段是参考资料寄居在路由文件中。

**修改**：
- `SKILL.md`：4,010 → 2,664 chars（-34%）——5 个段缩为 1 行指针；禁止事项搬入 CON
- `references/downstream-integration.md`（新建）：合成/视频/图片/音频/封面 5 类下游工具 + 选择指南
- `references/meta/verification-checklist.md`（新建）：CRITICAL/SUGGESTION/NITPICK 三级交付验证清单
- `CONSTITUTION.md`：Forbidden Patterns 7→12 条（含从 SKILL.md 迁入的 5 条 + 新增 2 轮上限）
- `references/pipelines/default.md`：Phase 7 操作序列显式引用 verification-checklist.md（对抗式审查修复）

### 审核严重度分类 — Director REVISE 三级标注 (commit 5923576)

**背景**：OpenMontage Reviewer Protocol — 当前 Director REVISE 不分轻重，逗号问题和色调全错消耗同等的 loop 配额。

**修改**：
- `references/roles/director.md`：
  - 新增 §审核严重度级别：CRITICAL（阻塞性）/ SUGGESTION（质量性）/ NITPICK（打磨性）
  - CRITICAL 2 轮后未修复 → REJECT；SUGGESTION 2 轮后未修复 → APPROVE with conditions
  - NITPICK 不消耗 loop 配额——仅有 NITPICK 时直接 APPROVE
  - REVISE 话术模板 + Agent Prompt 同步更新（finding 前加 `[严重度]` 标签）
- `references/pipelines/default.md`：Loop 规则速查表新增「NITPICK 不消耗 loop」

## [0.28.0] — 2026-06-18

### 维护修复 — CONSTITUTION.md 版本号对齐 + 死链接修复 (2026-06-19)

**背景**：build_index.py --check --deps 发现 1 个死链接；CONSTITUTION.md 版本号停留在 v0.27.1，与 SKILL.md/CHANGELOG 的 v0.28.0 不一致。

**修改**：
- `CONSTITUTION.md`：版本号 v0.27.1 → v0.28.0，补全 v0.28.0 变更摘要
- `references/batch-index-update.md`：从 skill registry 迁入解除死链接 → 独有内容（模糊匹配陷阱）吸收到 `case-study-workflow.md` → 文件删除
- `references/media/case-study-workflow.md`：瘦身 433→233 行（-46%），砍掉 INDEX.md 手动编辑历史内容（行号污染/批量 patch/管道一致性/AppData 同步等 200 行），重写文件头部明确运行时定位；保留视频获取分析 + 案例候选工具
- 验证：`build_index.py --check --deps` → 0 errors, 0 dead links ✓

### 参考视频拆解管线（Phase 1 步骤 2.5）— 完整闭环

**背景**：用户提供参考视频（本地文件 / 可下载 URL）要求复刻时，缺乏从视频到技法摘要的结构化拆解流程。

**修改**：
- `SKILL.md` 路由树：新增「用户提供参考视频」分支，位置在案例匹配分支之前
- `default.md` Phase 1：插入步骤 2.5（a→e），含视频获取/预处理/逐镜头拆解/拉片表校准/聚合确认
- 聚合维度 6 个（条件性）：narrative / cinematography / color+scene / character / sound / vfx
- 附加稀疏镜头索引（`shot_index[]`）：3-5 个关键参考帧时间码，角色按需 `ffmpeg -ss` 抽帧（**已删除**，见下方「全角色消费映射复核」）
- 错误处理：下载失败告警+问替代方案，不降级不猜测

### 案例拉片层（Pull-Sheet Appendix）— 高质量案例深层录入

**背景**：用户认定的高质量案例需要逐镜头技术参数 + 分镜图，供精确复刻时角色按需消费。

**修改**：
- `_TEMPLATE.md`：新增 §拉片附录 骨架（场景分组总览表 + 6 角色分段 + 分镜精选帧模板）
- `SKILL.md` 案例引用段：加拉片附录入口
- 新建 `references/cases/assets/` 目录（分镜图存储）
- 总览表按场景分组（方案 B），列名与拆解管线 2.5b 字段一致

### LJZ-COFFEE 首个拉片附录 — 完整实施

**背景**：首个高质量案例拉片附录实施。video_analyze 两遍交叉对比 + ffmpeg 逐镜头抽帧（14 张）+ vision_analyze 逐张内容-描述匹配。vision_analyze 发现 6 处 video_analyze 识别错误（地标/运镜/建筑），已在拉片表中标注修正。

**修改**：
- `references/cases/LJZ-COFFEE.md`：新增 §拉片附录（镜头序列总览 + 6 角色分段 + 分镜精选帧 + 消费映射速查），约 180 行，含 14 镜头的完整技术参数
- `references/cases/assets/LJZ-COFFEE/frame_*.jpg`：14 张逐镜头关键帧
- 校准流程固化：先拉片表→用户确认→再批量抽帧→vision_analyze 逐张验证（避免了此前 video_analyze 时间码偏差导致的内容-描述错位问题）
- `_TEMPLATE.md` §拉片附录：基于 LJZ-COFFEE 实战经验大幅更新——总览表表格+分镜图内嵌，6角色分段细化（叙事节奏表格/镜头语言5子项/色调场景7列表/角色设计表格/音效置信度列/特效密度曲线），新增消费映射速查
- 总览表格式迭代：列表→表格+分镜图内嵌（2次修正），移除表格下方备注块（纠正信息用★标注入单元格）

**vision_analyze 纠正项**（6 处）：
- 镜头 1 运镜：固定→缓推（透视汇聚线+浅景深确认）
- 镜头 5 背景：上海大剧院→飞碟形建筑（梅赛德斯-奔驰文化中心风格）
- 镜头 8 地标：陆家嘴环形天桥→独立粉锤（Tamper）形透明装置
- 镜头 10 背景：上海博物馆→白色现代主义立方建筑+外滩建筑群
- 镜头 9 装置：摩卡壶→咖啡机手柄（Portafilter），手柄=透明小人通道
- 镜头 6 运镜：固定→跟拍（背景 motion blur 确认）

### 全角色消费映射复核 + 拆解管线模板化

**背景**：LJZ-COFFEE 拉片附录实施后，发现 `_TEMPLATE.md` 的消费映射速查表存在系统性窄化——AD 只列了「色谱采样」、Writer/DP/Sound 漏了 §角色设计序列。同时 `pull-sheet-layer-design.md` 作为早期设计文档，内容已全部被 `pull-sheet-implementation.md` + `_TEMPLATE.md` 覆盖，且其消费映射表是漂移源头之一。

**修改**：
- `_TEMPLATE.md` §消费映射速查：全角色复核——Writer 加 §角色设计序列 / DP 加 §角色设计序列 / AD 展开为色调+空间+道具+材质+光源+角色 / Sound 加 §角色设计序列 / VFX 加类型+时机+密度曲线
- `default.md` §2.5b：拉片表列名内联替换为显式引用 `_TEMPLATE.md` §拉片附录 镜头序列总览（与案例库同构）；增加 `ffmpeg` 逐镜头抽帧（与案例库完全对齐，角色无需再按需 `ffmpeg -ss`）
- `default.md` §2.5d/e：删除稀疏镜头索引（`shot_index[]`）。拉片表已入 Project State，角色直接从拉片表时间码按需抽帧，无需额外维护 3-5 帧预精选索引
- `LJZ-COFFEE.md` §消费映射速查：对齐修正后模板（全角色补 §角色设计序列，AD 展开为 6 项，帧用途具体到技法要点）
- `pull-sheet-layer-design.md`：**删除**。设计文档，不在运行时路径上，内容已被后续文件完全覆盖
- `pull-sheet-implementation.md`：**删除**。校准工作流+格式合规已覆盖于 `_TEMPLATE.md`，`_TEMPLATE.md` 和 `LJZ-COFFEE.md` 中的引用同步移除
- `skill_manage` 同步删除 AppData skill registry 中的副本

### 架构迁移

- `references/media/case-study-workflow.md`：从 AppData 副本迁入工作区（宪法 §Directory Layout 已预留 `media/` 为跨角色媒体知识）
- `default.md` 步骤 2.5a 引用路径更新为 `references/media/case-study-workflow.md`

### PUDONG-CAT 拉片附录 — 第二个完整拉片案例

**背景**：用户指定 PUDONG-CAT（橘猫篇·303行技法层完整）补充逐镜头拉片分析。视频 80.9s, H.264 1080p 22MB。video_analyze ×2 + ffmpeg 28帧抽帧 + vision_analyze 逐张验证。vision_analyze 发现 9/28 处 video_analyze 识别错误（32%误识率），包括3处地标完全误认（迪士尼城堡/上海天文馆/Art Deco塔楼被误识为透明走廊/梅赛德斯中心/中华艺术宫）。

**修改**：
- `references/cases/PUDONG-CAT.md`：新增 §拉片附录（13组场景/28镜头/28分镜帧），约 340 行，含完整技术参数+9处vision纠正标注
- `references/cases/assets/PUDONG-CAT/frame_*.jpg`：28 张逐镜头关键帧
- 拉片表按 `_TEMPLATE.md` §拉片附录 标准格式

**vision_analyze 纠正项**（9 处）：
- 镜头 3 地面文字：有"PUDONG SHANGHAI"→无文字，仅东方明珠投影
- 镜头 5 空间：电梯内→电梯厅（门外有呼梯按钮）
- 镜头 8 建筑：透明走廊→上海迪士尼奇幻童话城堡
- 镜头 9 建筑：梅赛德斯奔驰文化中心→上海天文馆（三体结构）
- 镜头 10 建筑+姿态：中华艺术宫+猫站立→Art Deco塔楼+猫挂降落伞漂浮
- 镜头 16 格式：四分屏四国美食→单帧全俯视红烧肉+米饭
- 镜头 19 动作+元素：猫吹蒲公英+右侧有飞鸟→猫爪按压蒲公英，无飞鸟
- 镜头 23 色调定性：全片暖色最高潮→冷色调主导（夜空深蓝#050A15占70%+面积）
- 镜头 25 内容：双圆孔租房面试→猫眼虹膜超近特写（木纹视觉错觉）

### 绑定

- 拆解管线和拉片层分镜图：拆解管线逐镜头抽帧（与案例库同构，default.md §2.5b），案例库预抽+内嵌

---

## [0.27.1] — 2026-06-18

### Director 门控角色专项审核覆盖

**背景**：v0.27.0 全链路审计发现 Director 在 4 个门控点（Phase 2/3/4/5）缺乏角色专项审核指令。通用 APPROVE 条件不覆盖 identity 具体性/voice 可翻译性，存在系统性盲区。

**修改**：
- `director.md` Agent Prompt「你必须」：新增角色专项质量检查清单（4 个 Phase 各 1 条）
- `director.md` Agent Prompt「你不得」：新增「character_bible identity 泛化时不得 approve Phase 2」
- `default.md` Phase 2/3/4/5 审核节点：各追加 1 行角色专项检查提示

### 其他

- 新增 `audit-handoff-v0.27.0.md`：全链路审计 handoff 文件

---

## [0.27.0] — 2026-06-18

### 方案 A — 角色身份层（character_bible）跨角色闭环

**背景**：`visual_dev.character_design[]` 只有视觉维度（visual_profile + wardrobe）。角色身份（性格/背景/动机/说话方式）不存在于任何结构化数据源。Writer P4、DP P4、Sound P5 各自从 visual_profile 逆推身份，产生不一致风险。根源在 Phase 2 Writer 产出场景时提到了角色但没有定义角色是谁——AD 在信息真空里做视觉设计。

**方案**：Phase 2 Writer 新增产出 `script.character_bible[]`（identity + voice），AD P3 将其翻译为视觉，Writer P4 + Sound P5 以 character_bible 为权威源而非逆推 visual_profile。

**修改文件**：

| # | 文件 | 改动类型 | 核心变化 |
|---|------|---------|---------|
| **1** | `metadata/fields.yaml` | 新增 | `script.character_bible` 字段，affected_roles=[writer, art-director, sound-designer]，phases=[2,3,4,5] |
| **2** | `writer.md` §宪法约束 | 修正 | 区分 P2/P4 角色：P2 读 vision→产出 character_bible，P4 读 character_bible+character_design |
| **3** | `writer.md` §角色身份定义 | 新增 | identity 模板（archetype/personality/background/motivation/flaw/role_arc）+ voice 模板 + 字段消费关系表 |
| **4** | `writer.md` Agent Prompt | 修正 | P2 加 character_bible 产出指令；P4 消费从 character_design[] 改为 character_bible[].voice + character_design[] |
| **5** | `art-director.md` §宪法约束 | 修正 | 追齐 Phase 3 实际输入：加 script.logline + script.scenes[] + character_bible[] |
| **6** | `art-director.md` §角色视觉翻译 | 新增 | identity→visual_profile 映射表 + identity→wardrobe 映射规则 + 应用规则 |
| **7** | `art-director.md` Agent Prompt | 修正 | 角色消费从「盲填 checklist」改为「读 character_bible → §映射表翻译 → 填 checklist」 |
| **8** | `sound-designer.md` §宪法约束 | 修正 | 加读 script.character_bible[] |
| **9** | `sound-designer.md` §角色声音签名 | 扩充 | 新增 character_bible.voice→声音签名映射（权威源）；visual_profile 降为辅助维度（仅步音 Foley） |
| **10** | `sound-designer.md` Agent Prompt | 修正 | 消费从 character_design[] 改为 character_bible[].voice + character_design[] |
| **11** | `default.md` Phase 2/3 | 同步 | Phase 2 产出表加 character_bible[]；Phase 3 输入表加 character_bible[]；Phase 2 操作序列加 2b 步骤 |
| **12** | `scripts/prompt_assembler.py` | 新增 | expand_each 支持 script.character_bible |
| **13** | `writer.md` §角色驱动对白 | 修正 | 技法段触发行从 `visual_dev.character_design[]` 改为 `character_bible[].voice + character_design[]`——与 Agent Prompt L266 对齐 |

### 拆解管线聚合维度扩展 — 5→6 维度（条件性）

**背景**：v0.27.0 完成角色消费全链路闭合后，拆解管线步骤 2.5d 的聚合维度暴露出两个缺口：① 缺角色维度（character）—— Writer P2 产 character_bible、Art Director P3 做 character_design、DP P4 和 Sound P5 也消费角色数据；② color 维度命名太窄——Art Director 现在管色调+场景搭建。

**修改文件**：

| # | 文件 | 改动 | 核心变化 |
|---|------|------|---------|
| **14** | `default.md` Phase 1 步骤 2.5b+d | 修正 | 2.5b 拉片表字段 `7→9`（调色→色调+场景、+角色、+特效）；2.5d 聚合维度 `5→6`：`narrative / cinematography / color+scene / character（如有角色） / sound / vfx`。拉片表字段与聚合维度形成 1:1 映射 |
| **15** | `video-deconstruction-pipeline.md` | 同步 | 拉片表字段 + 聚合维度对齐 default.md；`color+scene_composition`→`color+scene` 统一命名 |
| **16** | `pull-sheet-layer-design.md` 实施要点 #6 | 更新 | 标记已完成，记录新维度列表和角色条件性提取逻辑 |

---

## [0.26.3] — 2026-06-18

### P0 修正 + P1 — 角色消费全链路闭合（技法下沉架构版）

**背景**：v0.26.2 的 P0 在 Writer/DP Agent Prompt 中嵌入了角色消费的 HOW 细节（如「高瘦→低角度」「哑光→柔光」），违反了 `skill-maintenance.md` 陷阱 4b 的设计规则——Agent Prompt 应只声明 WHAT（读什么、参考哪节），HOW 细节应下沉到技法库子节。同时 P1（Sound Designer 角色消费 + has_characters 管线结构化）尚未执行。

**方案**：从 `fields.yaml` 元数据修正出发，按 `skill-maintenance.md §四` 标准顺序执行全链路修正。

**修改文件**：

| # | 文件 | 改动类型 | 核心变化 |
|---|------|---------|---------|
| **1** | `metadata/fields.yaml` | 修正 | `visual_dev.characters` → `affected_roles` 加 dp+sound-designer，`affected_phases` 加 5；sound-designer 统计 7→8 |
| **2** | `writer.md` §宪法约束 | 修正 | 读列表显式加 `visual_dev.character_design[]`（如有角色） |
| **3** | `writer.md` §对白技巧 | 新增 | §角色驱动对白（年龄/性格/背景→对白映射表 + 应用规则） |
| **4** | `writer.md` Agent prompt | 瘦身 | 角色消费 4 行 HOW 细节 → 1 行引用 `§角色驱动对白` |
| **5** | `dp.md` §宪法约束 | 修正 | `visual_dev.*` 显式列出 `character_design[]` |
| **6** | `dp.md` §灯光方案 | 新增 | §角色材质与灯光（哑光/亮面/透明/深色→灯光策略） |
| **7** | `dp.md` §构图 | 新增 | §角色体型与构图角度（体型→构图 + 标志物→特写时机） |
| **8** | `dp.md` Agent prompt | 瘦身 | 角色消费 5 行 HOW 细节 → 1 行引用两技法段 |
| **9** | `sound-designer.md` §宪法约束 | 修正 | `visual_dev.*` 显式列出 `character_design[]` |
| **10** | `sound-designer.md` §音效体系 | 新增 | §角色声音签名设计（性格/年龄/体型/口头禅→声音映射表） |
| **11** | `sound-designer.md` Agent prompt | 重写 | +场景地点 ambience + 角色消费 1 行引用 + 声音同质化禁止 |
| **12** | `default.md` Phase 1 | 新增 | 产出表加 `director_notes.has_characters`（bool/null）；操作序列加提取步骤 4b |
| — | `director.md` | 未修改 | vision 模板已有「角色需求」字段，Agent prompt 保持 5 条干净 |

**架构决策**：
- 角色消费 HOW 细节从 Agent Prompt 移除，下沉到各 role doc 技法库子节（§角色驱动对白 / §角色材质与灯光 / §角色体型与构图角度 / §角色声音签名设计）
- `has_characters` 由管线（default.md Phase 1）提取，不污染 Director Agent Prompt
- 修正从 `fields.yaml` 元数据开始（声明消费者），而非从 Agent Prompt 打补丁

**上游**：v0.26.2（P0：Writer/DP Agent Prompt 场景地点+角色消费初始版）
**下游**：Writer Phase 4（对白）、DP Phase 4（镜头/灯光）、Sound Designer Phase 5（声音签名）
**迁移**：无破坏性变更。技法段为新增内容，Agent Prompt 瘦身不改变行为语义。

---

## [0.26.2] — 2026-06-18

### P0 — Writer/DP Agent Prompt 场景地点+角色消费；Director Vision 模板新增核心场景/地点

**背景**：当前 Director Vision 模板无「在哪拍」字段。下游 Writer/DP 各自猜测场景，导致对白缺乏空间语境、灯光缺乏真实光源动机。角色同理——Director 说「有角色」→ Art Director 产出角色设计 → 但 Writer/DP 的 Agent Prompt 里没有消费角色设计的指令。

**方案**：三文件联动，构建完整的「场景地点 → 角色 → 下游消费」逻辑链。

| # | 文件 | 改动类型 | 核心变化 |
|---|------|---------|---------|
| **P0-1** | `writer.md` §Agent 注入 Prompt | 替换 | 「你必须」7→9 条（+场景地点消费、+角色对白风格匹配含年龄/性格/背景三维）；「你不得」4→5 条（+角色语气一致性反约束） |
| **P0-2** | `dp.md` §Agent 注入 Prompt | 替换 | 「你必须」7→9 条（+场景地点→光源动机、+角色 visual_profile/wardrobe 四维消费）；「你不得」4→5 条（+忽略角色体型特征禁止项） |
| **P0-3** | `director.md` §Vision 模板 | 插入 | 新增「核心场景/地点」段落（场景数量预估 + 场景 N 地点/氛围 + 场景约束），插入在「核心信息」与「风格参考」之间 |

**设计原则**：
```
Director P1: "在哪拍" → 核心场景/地点
  ├─→ Writer: 场景地点 → 对白语境（咖啡厅=近距离私密，太空站=空旷紧迫）
  ├─→ DP:     场景地点 → 可用光源类型（室内/户外/太空）
  └─→ Art Director: 地点锚点 → 空间布局真实依据

Director P1: "有角色" → Art Director 产出 visual_dev
  ├─→ Writer: 年龄/性格/背景 → 对白风格匹配
  └─→ DP:    visual_profile/wardrobe → 构图角度/特写时机/灯光色温
```

**上游**：无（三个角色均可独立读取 director_notes.vision）
**下游**：Writer Phase 2/4（对白生成）、DP Phase 4（镜头/灯光方案）
**迁移**：无破坏性变更。新增字段不改变现有 Agent 行为，仅增强约束精度。

### CHANGELOG 补录 — v0.26.1 场景文档视觉策略参数

- 补录 commit `e090718`（4 scene docs + _TEMPLATE 补全 Art Director 视觉策略参数）到 v0.26.1 条目，原 CHANGELOG 仅记录了 art-director.md / default.md / fields.yaml 而遗漏场景文档变更。

---

## [0.26.1] — 2026-06-18

### Art Director 职责扩展 — 通用场景搭建（scene_composition）

**背景**：Phase 3 Art Director 产出色调/风格/情绪/人物/world_building，但 world_building 限定 sci-fi 场景。场景搭建（空间布局/核心道具/视觉重心）没有通用归属，散落在 Writer/DP 之间。

**方案**：新增 `visual_dev.scene_composition[]` 作为 Phase 3 通用产出——Art Director 为每个场景定义前/中/远景布局、核心道具、视觉重心和深度策略。不限场景类型，sci-fi 项目的 world_building 在其上叠加。

**变更概要**：

| 类别 | 变更 |
|------|------|
| **art-director.md** | 职责表 + 新增 §场景搭建模板（JSON 模板 + 决策树 + 视觉重心优先级 + AD/DP 分工）；§世界观标注为叠加层；常见错误 + Agent prompt 更新 |
| **default.md** | Phase 3 产出字段 + 操作序列步骤 3b；Phase 6 分镜消费点提及 scene_composition |
| **fields.yaml** | 注册 `visual_dev.scene_composition` + `visual_dev.world_building`（补此前缺失条目） |

**上游**：无（Phase 3 新增产出）
**下游**：DP（构图焦点）、Phase 6 分镜（panel.art_direction）、Phase 7 组装（prompt_assembler 后续追加）
**迁移**：无破坏性变更。现有 Project State JSON 无 scene_composition 字段，工具按空数组处理。

### 场景文档视觉策略参数补全

**背景**：Art Director Phase 3 新增 `scene_composition` 产出需要各场景类型提供配套的视觉策略参数（空间布局/深度策略/核心道具/色彩策略/材质方向/视觉重心优先级/空间情绪），供 Writer/DP/Sound Designer 按场景类型加载消费。

| 文件 | 变更 |
|------|------|
| `scenes/sci-fi.md` | 新增 §视觉策略 子节（空间布局/深度策略/核心道具/色彩策略/材质方向/视觉重心优先级/空间情绪） |
| `scenes/studio-ad.md` | 新增 §视觉策略 子节（同上 7 维） |
| `scenes/product-demo.md` | 新增 §视觉策略 子节（同上 7 维） |
| `scenes/logo-animation.md` | 新增 §视觉策略 子节（同上 7 维） |
| `scenes/_TEMPLATE.md` | 新增视觉策略模板 + Agent 使用说明补 AD Phase 3 加载指令 |

**上游**：Phase 3 Art Director scene_composition 产出
**下游**：Writer/DP/Sound Designer 按场景类型加载角色参数时同步消费视觉策略
**迁移**：无破坏性变更。现有 Project State JSON 无视觉策略字段，工具按空处理。

### P1 收尾 — scene_composition 下游消费补全（7 点）

| # | 消费点 | 变更 |
|---|--------|------|
| 1 | `default.md` Phase 3 step 1 | `色调规则 + 风格库` → `色调规则 + 风格库 + 场景搭建模板` |
| 2 | `fast-track.md` 阶段A 产出 | `（色调+风格）` → `（色调+风格+场景搭建）` |
| 3 | `phase_gates.yaml` Phase 4 warn_if_empty | 新增 `- visual_dev.scene_composition` |
| 4 | `prompt_assembler.py` fill_template() | 新增 `expand_each` for `visual_dev.scene_composition` + `visual_dev.world_building` |
| 4b | `prompt_assembler.py` _fallback_template() | 新增 §Visual Development（Scene Composition + World Building）渲染段 |
| 5 | `dp.md` §角色定位 | 输入说明：Art Director 产出 → 含 scene_composition（视觉重心 → 构图决策） |
| 5b | `dp.md` §构图决策树 | 前置消费引用：先读取 scene_composition 视觉重心/空间布局，构图在其上叠加 |
| 6 | `scenes/sci-fi.md` §世界观规则模板 | 标注 scene_composition 是基础层，sci-fi 科技规则在其上叠加 |
| 7 | `prompt_assembler.py` build_hyperframes_config() | scenes_cfg 新增 `spatial_layout/core_props/visual_focus/depth_strategy` 字段，通过 scene_composition lookup 填入 |

---

## [0.26.0] — 2026-06-18

### 架构一致性优化 — 场景参数下沉 + SCENE_TYPES 动态化 + 元数据工具化

**背景**：CONSTITUTION 被反转——Role doc 持有场景特定参数表（dp.md L90-97 / writer.md L145-152 / sound-designer.md L78-85），而非 Scene doc 自包含。加场景需碰 8 文件，核心问题是必须项远超 2 个。

**方案**：场景参数下沉到 scene doc、SCENE_TYPES 从硬编码改为 SKILL.md 路由树动态解析、手动 YAML 元数据替换为工具驱动。

**变更概要**：

| 类别 | 变更 |
|------|------|
| **场景参数下沉** | 4 个 scene doc 新增「角色参数」节（灯光策略 + 情绪曲线 + 音效密度）；3 个 role doc 删除场景参数表，替换为 scene doc 引用 |
| **SCENE_TYPES 动态化** | `build_index.py` 从 SKILL.md 路由树解析场景类型（新增 `parse_scene_types_from_skill_md()`）；`_TEMPLATE.md` 场景值改为引用 SKILL.md |
| **元数据工具化** | 新建 `scripts/inventory.py`（动态文件清单，替代 registry.yaml）；`build_index.py --check --deps`（死链接检测，替代 dependencies.yaml）；删除 `metadata/registry.yaml` + `dependencies.yaml`；`fields.yaml` enum_values 标注自动生成 |
| **CONSTITUTION 修订** | 元数据治理章从手动 3-YAML → 工具驱动；Directory Layout 更新；版本号 bump |

**新增文件**：
- `scripts/inventory.py` — 动态文件清单（160 行，支持 --json / --deps / --list-roles）

**删除文件**：
- `metadata/registry.yaml` — 713 行手动文件注册表
- `metadata/dependencies.yaml` — 149 行手动依赖图

**修改文件**（共 12 个）：
- `references/scenes/{studio-ad,product-demo,logo-animation,sci-fi}.md` — +120 行场景参数
- `references/roles/{dp,writer,sound-designer}.md` — -24 行场景表，+9 行引用指令
- `scripts/build_index.py` — +117 行（动态 SCENE_TYPES + --deps + --list-scenes）
- `references/cases/_TEMPLATE.md` — 场景值引用 SKILL.md
- `metadata/fields.yaml` — enum_values 自动生成，affected_roles/phases 修正
- `CONSTITUTION.md` — 63 行修订
- `SKILL.md` — 版本号 v0.25.1 → v0.26.0

**影响**：
- 加场景从 8 处 → 2 处（scene doc + SKILL.md 路由树加一行）
- SCENE_TYPES 从 4 副本硬编码 → SKILL.md 路由树为唯一权威源
- 元数据从手动维护 → 工具自动扫描

**迁移指南**：
- 无需迁移。所有 38 案例 frontmatter 未变，INDEX.md 生成结果一致。
- 新增场景类型时：创建 `references/scenes/<type>.md` + 在 SKILL.md 路由树加一行 → `build_index.py --check` 自动识别。

## [0.25.0] — 2026-06-16

### 重大变更 — INDEX.md 自动化（build_index.py）

**背景**：INDEX.md 的 6 张交叉引用表（710+ 项手动映射）长期由 Agent 手动维护，每新增案例需修改 6-7 张表，经常出现遗漏、重复和技术名不一致。3 个 INDEX 修复 commit 证明了手动维护的不可持续性。

**方案**：所有案例文件增加 YAML frontmatter，INDEX.md 由 `scripts/build_index.py` 自动生成。

**新增文件**：
- `scripts/build_index.py` — 核心索引生成脚本（629 行）
  - 从案例 YAML frontmatter 读取元信息 + 技法标签 + 风格 + 场景关联
  - 自动生成全部 6 张交叉引用表
  - 内置校验器：检测命名不一致（编辑距离）、重复 ID、缺失必填字段
  - 三种模式：`--check`（CI）、`--write`（生成）、`--diff`（预览）
- `scripts/migrate_to_frontmatter.py` — 一次性迁移脚本（260 行）
  - 解析 38 个旧案例的「元信息」表和「技法标签」段
  - 自动生成 YAML frontmatter 并插入案例文件

**修改文件**：
- `references/cases/*.md` — 全部 38 个案例增加 YAML frontmatter
  - 技法自动从旧格式迁移（解析成功率 100%）
  - 清理 8 处 substring containment 命名不一致（如 "微观史诗"→"微观史诗叙事"）
- `references/cases/INDEX.md` — 从手动变成自动生成产物（869→996 行）
  - 新 INDEX.md 标注 "本文件由脚本自动生成，禁止手动编辑"
  - SOP 更新为 `python scripts/build_index.py --write`
- `SKILL.md` — v0.24.0→0.25.0，新增「INDEX.md 自动化」章节
- `metadata/registry.yaml` — Total files 72→75, Phase 3: 12→13

**案例 YAML frontmatter 格式**：
```yaml
---
id: BR2049
name: 银翼杀手2049
type: film
year: 2017
director: Denis Villeneuve
primary_scene: sci-fi
secondary_scene: studio-ad
tags: [巨物美学, 单一光源, 色彩叙事]
techniques:
  narrative: [沉默对白, 巨物美学叙事]
  cinematography: [单一光源, 环形构图]
  color: [色彩叙事, 雾霾黄+霓虹蓝]
  vfx: [粒子氛围, 全息投影]
  sound: [合成器低音+留白]
  creative: []
styles: [cyberpunk, epic, gritty, dreamy]
scene_relations:
  extra_strong: []
  extra_reference: [studio-ad]
---
```

**迁移指南**：
- 已有案例：已自动迁移完毕，无需手动操作。
- 新增案例：按 `_TEMPLATE.md` 创建后，运行 `python scripts/build_index.py --check && python scripts/build_index.py --write`。
- 修改案例技法：编辑 frontmatter → 运行 build_index.py → commit 案例文件 + INDEX.md。
- **禁止手动编辑 INDEX.md** — 所有数据来源于案例 frontmatter。

**校验能力**：
- ✅ 0 errors, 180 warnings（warnings 检测到 710+ 项技法中存在的命名漂移）
- 8 处高置信度 substring containment 重复已修复
- 剩余 180 条 warnings 大部分为跨角色技法共享通用词的误报（如 "无对白叙事" vs "无对白纯视觉叙事" 是不同技法）

### 影响范围
- 受影响文件：SKILL.md, INDEX.md, registry.yaml, CHANGELOG.md, 全部 38 个案例文件
- 新增文件：scripts/build_index.py, scripts/migrate_to_frontmatter.py
- 下游影响：无。INDEX.md 格式向后兼容，Agent 查询方式不变。
- 工作流变化：新增案例时不再手动更新 6 张 INDEX 表 → 只需填写 YAML frontmatter + 运行脚本。

### 后续修复 — v0.25.0 发布后（2026-06-17）

- **build_index.py**：`=` → `→`（INDEX.md header 文案统一连接符风格）
- **_TEMPLATE.md**（5 个 fix commit）：
  - YAML frontmatter 格式修正：注释移出 frontmatter、缩进/行内注释清理、Block Style 规范化
  - setext heading 渲染误判：行19 `---` → `***` + `extra_reference: []` 与 `---` 间加空行
  - `extra_strong`/`extra_reference` 恢复 `[]` 占位（与 `styles`/`creative` 一致）
- **build_index.py**：防御 `null` `scene_relations`（None → `[]`）

## [0.25.1] — 2026-06-17

### 场景类型硬校验

- **build_index.py**：`validate()` 新增场景类型校验 —— `primary_scene` 非空且必须在 `SCENE_TYPES` 中，`secondary_scene` 非空同理
- **WKW-ML.md**：`primary_scene` 从 `custom（艺术电影 / art-film）` → `custom`，"艺术电影"追加到 tags
- **PIXAR-LOGO.md**：`secondary_scene` 从 `animation` → `studio-ad`（animation 是否加入 SCENE_TYPES 待后续决策）
- **_TEMPLATE.md**：`primary_scene` / `secondary_scene` 说明行追加场景约束提示

---

## [0.24.0] — 2026-06-16

### 新增 — Phase 14-17: 4 案例（奢侈品×快消CGI×LOGO动画扩展）

**CHANEL-NO5-FILM — Chanel No.5 "The Film"**
- 类型：commercial — 案例库首个奢侈品案例
- 203行 / 14+ 技法 × 5 角色维度 × 2 创意策略
- 核心：明星叙事/逃离=产品隐喻, 音乐剧三幕, 反向灰姑娘, 金色时刻逆光, Debussy Clair de Lune, $33M媒介策略
- 填补：奢侈品品类 0→1

**COCA-COLA-HAPPINESS-FACTORY — Coca-Cola "Happiness Factory"**
- 类型：commercial — 案例库首个纯CGI快消案例
- 170行 / 13+ 技法 × 5 角色维度 × 2 创意策略
- 核心：微观史诗, 产品=神圣之物, 全CGI世界构建, 五世界专属色谱, 无对白纯视觉, 流体+玻璃渲染
- 填补：快消CGI品类扩展

**APPLE-EVENT-LOGO — Apple Event 开场LOGO合集**
- 类型：logo-animation — LOGO=事件品牌 案例
- 169行 / 12+ 技法 × 5 角色维度 × 1 创意策略
- 核心：LOGO=事件品牌, 单场次定制, 17种风格系统, 粒子/液态金属/手绘, 5秒=情感弧线
- 填补：LOGO动画第二极（与NIO-10TH-LOGO对比）

**PIXAR-LOGO — Pixar 开场LOGO (Luxo Jr.)**
- 类型：logo-animation — LOGO=角色IP 案例
- 145行 / 10+ 技法 × 5 角色维度 × 1 创意策略
- 核心：LOGO=角色IP, 物理喜剧, 30年品牌IP, 三层声音签名, 每部电影定制
- 填补：LOGO动画第三极（角色化）

### 类型覆盖
- commercial 23→25
- logo-animation 1→3
- 案例总数 32→38
- 新增品类：奢侈品(1), 快消CGI(1), LOGO动画扩展(2)
- LOGO动画三种哲学光谱完成：NIO(叙事载体) ↔ Apple(事件品牌) ↔ Pixar(角色IP)

---

## [0.23.0] — 2026-06-16

### 新增 — NIO-10TH-LOGO 案例（蔚来十周年 × 3D动态图形 × LOGO=叙事载体）

**案例新增：NIO-10TH-LOGO — 以10为灵感，蔚来十周年标识焕新**
- 类型：logo-animation（LOGO 动画）— 案例库首个纯 LOGO 动画案例
- 11+ 技法 × 5 角色维度 × 2 创意策略
- 核心技法：LOGO=叙事载体, 九大里程碑快切叙事, 3D材质连续变换, PBR真实物理渲染, O形传送门转场, LOGO居中固定构图, 里程碑专属色谱九段递进, 粒子光线网络, SFX材质同步
- 特征：1:21, 2024年, 蔚来官方B站(7.6万播放), 11个品牌价值观开场+9个里程碑中段+最终LOGO揭示, IO=10(隐藏创意), 全3D CGI无实拍
- 独特价值：首个纯LOGO动画案例, IO=10的LOGO考古学创意, 材质变换的叙事创新

### 类型覆盖
- logo-animation 标签 2→3 案例（新增纯 LOGO 动画）
- 案例总数 31→32

---

## [0.22.0] — 2026-06-16

### 新增 — ACHROMA 案例（Grim Yacht Film × AI全流程生成 × 色彩隐喻叙事 × 科幻短片）

**案例新增：ACHROMA — ACHROMA / 失色**
- 类型：short-film（AI 科幻短片）— 案例库首个 AI 全流程+完整叙事的短片案例
- 11+ 技法 × 5 角色维度
- 核心技法：色彩隐喻叙事, 六段压缩叙事弧线, AI不连贯美学, AI生成虚拟运镜, 对称建筑构图, 低角度巨物压迫运镜, 彩色→灰阶渐变叙事, 扩散模型全流程生成, 风格迁移色彩抽离, Dune风格宏伟配乐, 静默=绝望设计
- 特征：2:03, 2024年, Grim Yacht Film, 扩散模型+风格迁移全流程生成, 女声空灵咏叹, 六段叙事弧线(序幕→入侵→荒芜→发现→抵抗→回归), 零对白纯视觉叙事
- 独特价值：首个 AI 全流程+完整叙事的科幻短片, 与 MACHINE-HALLUCINATION 形成「叙事AI vs 纯实验AI」对照, 色彩=希望隐喻的教科书级应用

### 类型覆盖
- short-film 1→2（AI 科幻短片扩展）
- 案例总数 30→31

---

## [0.21.0] — 2026-06-16

### 新增 — MACHINE-HALLUCINATION 案例（Refik Anadol × AI数据雕塑 × 潜空间漫游 × 实验影像）

**案例新增：MACHINE-HALLUCINATION — Machine Hallucination / 机器幻觉**
- 类型：experimental（实验影像）— 案例库首个实验影像类型！
- 15+ 技法 × 5 角色维度
- 核心技法：数据叙事, 非叙事纯视觉流, 机器幻觉作为叙事结构, 三章递进结构, 去人类中心叙事, 虚拟空间漫游运镜, 数据密度透视, 潜空间连续飞行, 第一人称沉浸视角, 数据驱动色谱递进, GAN潜空间连续生成, 粒子数据场, AI数据雕塑渲染, 多面投影映射, 环境电子三章递进配乐, 声音驱动视觉同步, 空间音频生成式配乐
- 特征：5:36, 2019年ARTECHOUSE New York首展, Refik Anadol Studio, 声音设计Kerim Karaoglu, 4面墙+地板360°投影, GAN在100M+纽约城市图像上训练
- 独特价值：打破29案例全部叙事驱动/商业广告/纪录片格局, 首个AI数据雕塑案例, 首个无对白无产品纯视觉案例, 首个360°沉浸式投影案例, 与KOYAANISQATSI形成「机器幻觉 vs 人类观察」对照

### 类型覆盖
- experimental 0→1（填补案例库最大类型缺口）
- 案例总数 29→30

---

## [0.20.0] — 2026-06-16

### 新增 — APPLE-EDUCATION 案例（Apple教育品牌片 × 教室叙事 × CGI隐喻 × 品牌使命）

**案例新增：APPLE-EDUCATION — Apple Education: Ready for every learning opportunity**
- 类型：commercial（品牌使命型广告）
- 20+ 技法 × 5 角色维度 × 4 创意策略维度
- 核心技法：教室微故事叙事, CGI隐喻叙事(Amazona鹦鹉群), 品牌使命叙事, 产品退位叙事, 师生共创叙事, 自然光课堂摄影, 学生视线高度运镜, CGI鹦鹉群集成, 原创indie-pop配乐
- 特征：1:47, 4553万播放, Ms. Charlene教师, 15-20名学生, CGI鹦鹉隐喻创造力, 零产品规格
- 独特价值：首个品牌使命型案例（不同于3C产品介绍片和快闪广告）、首个CGI动物隐喻案例、首个教育场景案例、首个「产品退位=品牌上位」策略案例

### 新增 — APPLE-EVENT-HIGHLIGHTS 案例（Apple九月发布会集锦 × 产品速览 × 密度叙事）

**案例新增：APPLE-EVENT-HIGHLIGHTS — Catch up quick | Apple September event highlights**
- 类型：commercial（发布会集锦型广告）
- 20+ 技法 × 5 角色维度 × 4 创意策略维度
- 核心技法：产品速览叙事, 密度递增结构, 产品对比排列, 女声非正式旁白, 无故事纯信息叙事, CGI内部透视, 多产品并列构图, 功能可视化动画, 女声快节奏旁白, 信息压缩策略
- 特征：2:35, 255万播放, 7款产品(2分35秒), Tim Cook开场, 女声快节奏旁白(~190wpm), 46:1压缩比
- 独特价值：首个发布会集锦案例、首个多产品速览格式案例、首个「无故事纯信息」叙事案例、与APPLE-EDUCATION形成「使命vs信息」「慢vs快」「情感vs功能」极端对照

### 类型覆盖
- commercial 20→23（新增教育品牌片×1 + 发布会集锦×1）
- 案例总数：27→29

## [0.19.0] — 2026-06-16

### 新增 — APPLE-FLASH 案例（Apple快闪产品美学 × AirPods Pro 3 + MacBook Neo all-new 双片对比）

**案例新增：APPLE-FLASH — Apple快闪产品美学（双视频对比分析）**
- 类型：commercial（超短片产品广告，合计1分23秒）
- 20+ 技法 × 5 角色维度 × 5 创意策略维度
- 核心技法：特征罗列叙事, 音乐驱动叙事, 无旁白纯视听叙事, 顶拍手部编舞, 身体即产品载体, 霓虹电子色谱, glitch数码故障转场, 抽象几何动画合成, 电子鼓打贝斯驱动, indie-pop配乐, 拟音同步打击
- 特征：AirPods Pro 3 (48s, 281万播放) + MacBook Neo all-new (35s, 488万播放)，均无传统旁白，音乐驱动剪辑，文字叠加传递产品信息
- 来源：YouTube 官方视频通过 video_analyze 两轮分析（H.264 编码，成功绕过 av1 陷阱）
- 独特价值：首个合并双视频对比分析案例，提取 Apple 超短片「快闪公式」（音乐驱动+无旁白+文字覆盖+身体交互），展示同一套公式在可穿戴产品 vs 笔记本电脑上的差异化应用
- 类型覆盖新增：commercial×21（总计 27 案例，类型枚举未变）

### 关键教训

- **video_analyze 可用于 H.264 编码视频**（此前认为 DeepSeek 不支持 video_analyze，实际是 av1 编码导致 400/413 错误）
- **Android client 可绕过 YouTube bot 检测**（`--extractor-args "youtube:player_client=android"`）
- **超短片（<1分钟）合并处理效率高**：两支配对短片拆解为一个案例，技法提取聚焦「共性公式」而非逐片重复

## [0.18.0] — 2026-06-15

### 新增 — IPAD-AIR-M4 案例（iPad Air M4 × 场景融入叙事 × 紫色视觉锚点 × M4）

**案例新增：IPAD-AIR-M4 — Introducing iPad Air with M4**
- 类型：commercial（3C产品介绍片）
- 20 技法 × 5 角色维度 × 4 创意策略维度
- 核心技法：场景融入叙事, 碎片化生活蒙太奇, 产品即场景配件, 低角度日常仰视, 屏幕自发光照明, 遮挡式场景转场, 独立民谣配乐, 环境音自然融入
- 特征：1:10, 紫色iPad Air, M4芯片, Magic Keyboard, 6+场景切换, 生活即创作叙事
- 来源：YouTube 官方视频通过 vision_analyze 多帧分析（DeepSeek 不支持 video_analyze, 使用 1fps 帧提取+vision 分析替代）
- 独特价值：首个「场景融入」叙事案例（产品藏入场景而非抽离展示）、首个遮挡式转场案例、首个紫色视觉签名策略案例、与 IPHONE-AIR 形成「神圣悬浮vs生活融入」对照体系

### 新增 — IPHONE-AIR 案例（iPhone Air × 极致轻薄叙事 × 悬浮美学 × A19 Pro）

**案例新增：IPHONE-AIR — Introducing iPhone Air**
- 类型：commercial（3C产品介绍片）
- 21 技法 × 5 角色维度 × 4 创意策略维度
- 核心技法：极致轻薄叙事, 悬浮失重隐喻, 工业解剖叙事, 芯片聚光揭示, 侧剖面零度视角, 爆炸分解CGI, 芯片聚光灯渲染, 无旁白纯视觉叙事
- 特征：2:30, 800万播放, A19 Pro芯片, 无旁白, Clark "Lambent Rag" 配乐
- 来源：YouTube 官方视频通过 vision_analyze 多帧分析
- 独特价值：首个「薄即信仰」单一属性极致放大案例、首个无旁白纯视觉叙事案例、首个芯片聚光揭示（心脏揭示仪式）案例、与 IPHONE17PRO 形成「设计vs制造」对照体系

---

## [0.16.0] — 2026-06-15

### 新增 — MACBOOK-NEO 案例（MacBook Neo 产品介绍 × 解构重组叙事 × 手部交互 × $599）

**案例新增：MACBOOK-NEO — Hello, MacBook Neo**
- 类型：commercial（3C产品介绍片）
- 25+ 技法 × 5 角色维度 × 4 创意策略维度
- 核心技法：解构重组叙事, 价格锚点叙事, 手部交互运镜, 定格装配镜头, 零件飞入装配CGI, 图标实体化动画, 虚实手部交互合成, 四色年轻化色谱, 温暖男声旁白
- 特征：3:50, 4款配色（Citrus/Blush/Indigo/Silver）, A18 Pro芯片, 16小时续航, $599起售价, 手部占比约40%画面
- 来源：YouTube 官方视频通过 video_analyze 两轮深度分析
- 独特价值：首个入门级产品案例、首个价格锚点策略案例、首个手部交互驱动案例、首个四色年轻化策略案例

**元数据更新**
- metadata/registry.yaml：+9 行, Total files: 65→66, Phase 8: 8→9
- references/cases/INDEX.md：+1 主注册表行, +4 叙事技法, +5 镜头技法, +3 色彩技法, +5 特效技法, +4 声音技法, +4 创意广告技法, 5 风格扩充, 6 角色维度扩充
- SKILL.md：version 0.15.0→0.16.0

**统计**：案例 25→26 (film×4, commercial×18, short-film×1, music-video×1, animation×1, documentary×1)

## [0.15.0] — 2026-06-15

### 新增 — IPHONE17PRO 案例（iPhone 17 Pro 产品介绍 × 制造过程叙事 × 3C工业美学）

**案例新增：IPHONE17PRO — Introducing iPhone 17 Pro**
- 类型：commercial（3C产品介绍片）
- 25+ 技法 × 5 角色维度 × 4 创意策略维度
- 核心技法：制造过程叙事, 工业设计自述, 铝合金CNC微距, 内部透视运镜, 子弹时间阵列, Unibody一体成型CGI, 均热板气液循环可视化, Genlock多机位同步, 工业拟音驱动节奏, 女VP自述旁白
- 特征：3:57, 5 段落结构（制造工艺→核心性能→耐用测试→影像实战→成品展示）, Molly Anderson VP出镜解说, 3款钛金属配色
- 来源：YouTube 官方视频通过 video_analyze 两轮深度分析
- 独特价值：首个3C产品制造过程案例、首个Unibody一体成型工艺案例、首个VP真人代言案例、首个Genlock技术案例

**元数据更新**
- metadata/registry.yaml：+9 行, Total files: 64→65, Phase 8: 7→8
- references/cases/INDEX.md：+1 主注册表行, +5 叙事技法, +6 镜头技法, +3 色彩技法, +5 特效技法, +4 声音技法, +4 创意广告技法, +1 风格标签(cinematic), 4 风格扩充, 6 角色维度扩充
- SKILL.md：version 0.14.0→0.15.0, 案例 24→25

**统计**：案例 24→25 (film×4, commercial×17, short-film×1, music-video×1, animation×1, documentary×1)，新增 cinematic 风格标签 ✅

## [0.14.0] — 2026-06-15

### 新增 — PUDONG-CAT 案例（橘猫POV × Wes Anderson美学 × AI生成 × 城市文明）

**案例新增：PUDONG-CAT — 文明浦东·橘猫篇**
- 类型：commercial（城市文明宣传片）
- 20+ 技法 × 5 角色维度 × 4 创意策略维度
- 核心技法：文明行为叙事, AI生成叙事, 韦斯安德森叙事美学, 绝对对称构图体系, 平面化运镜, 多分屏蒙太奇, 韦斯安德森马卡龙色谱, 多AI管线素材融合, 去政务化文明叙事
- 特征：1:20, 16 个场景, 全 AI 生成（Kling/Luma/Runway）, 橘猫为文明代言人, 7 次分屏蒙太奇
- 来源：本地视频文件通过 video_analyze 两轮深度分析
- 独特价值：首个 AI 生成宣传片案例、首个 Wes Anderson 美学案例、首个去政务化政府传播案例

**元数据更新**
- metadata/registry.yaml：+7 行, Total files: 63→64, Phase 8: 6→7
- references/cases/INDEX.md：+1 主注册表行, +3 叙事技法(含动物代言人/猫视角POV/地标符号化合并), +5 镜头技法, +3 色彩技法, +4 特效技法, +4 声音技法, +4 创意广告技法, +1 风格标签(whimsical), 4 风格扩充
- SKILL.md：version 0.13.0→0.14.0

**统计**：案例 23→24 (film×4, commercial×16, short-film×1, music-video×1, animation×1, documentary×1)，新增 whimsical 风格标签 ✅

## [0.13.0] — 2026-06-15

### 新增 — BJIFF-SWIFT 案例（雨燕POV × 北京地标 × 电影嵌套 × 北影节）

**案例新增：BJIFF-SWIFT — 第十六届北京国际电影节雨燕宣传片**
- 类型：commercial（电影节宣传片）
- 20+ 技法 × 5 角色维度 × 4 创意策略维度
- 核心技法：电影嵌套叙事, 影史致敬叙事, 电影即城市, 鸟瞰雨燕POV, 胶片物理化, 建筑→电影设备变形, 片场同期声, 影院呼吸感静默, slogan延迟揭示
- 特征：1:31, 11 个场景, CG雨燕+实景融合, 红高粱/卧虎藏龙致敬, 三段式色调递进, 场记板转场
- 来源：本地视频文件通过 video_analyze 两轮深度分析
- 独特价值：首个电影节宣传片案例、首个电影嵌套叙事案例、首个CG动物+实景融合案例

**元数据更新**
- metadata/registry.yaml：+7 行, Total files: 62→63, Phase 8: 5→6
- references/cases/INDEX.md：+1 主注册表行, +3 叙事技法(含动物代言人/地标符号化合并), +5 镜头技法, +4 色彩技法, +4 特效技法, +4 声音技法, +4 创意广告技法, +1 风格标签(cinematic), 5 风格扩充
- SKILL.md：version 0.12.0→0.13.0

**统计**：案例 22→23 (film×4, commercial×15, short-film×1, music-video×1, animation×1, documentary×1)，新增 cinematic 风格标签 ✅

## [0.12.0] — 2026-06-15

### 新增 — VOLCENGINE-FL 案例（POV过山车 × 武汉地标 × 赛博国潮 × AI发布会）

**案例新增：VOLCENGINE-FL — 火山引擎 Force Link AI 创新巡展·武汉站宣传片**
- 类型：commercial（AI发布会宣传片）
- 20+ 技法 × 5 角色维度 × 4 创意策略维度
- 核心技法：POV过山车叙事, 时空穿越叙事, 文化符号巨型化叙事, AI能力隐喻叙事, 全程POV主观镜头, 赛博国潮色谱, 全CG POV过山车管线, 国乐+EDM融合
- 特征：1:04, 13 个武汉地标场景, 全程无打断POV, 暖→冷→暖 5段色温切换, 编钟→电子递进音轨
- 来源：本地视频文件通过 video_analyze 两轮深度分析（需 ffmpeg 压缩后分析）
- 独特价值：首个全CG POV过山车案例、首个赛博国潮风格案例、首个AI发布会邀请式叙事案例

**元数据更新**
- metadata/registry.yaml：+7 行（1 案例 entry），Total files: 61→62, Phase 8: 4→5
- references/cases/INDEX.md：+1 主注册表行, +4 叙事技法(含地标符号化合并), +5 镜头技法, +4 色彩技法, +4 特效技法, +4 声音技法, +4 创意广告技法, +1 风格标签(futuristic), 6 风格扩充
- SKILL.md：version 0.11.0→0.12.0

**统计**：案例 21→22 (film×4, commercial×14, short-film×1, music-video×1, animation×1, documentary×1)，新增 futuristic 风格标签 ✅

## [0.11.0] — 2026-06-15

### 新增 — LJZ-COFFEE 案例（微缩模型 × 咖啡节 × 城市品牌叙事）

**案例新增：LJZ-COFFEE — 陆家嘴咖啡文化节十周年宣传片**
- 类型：commercial（节庆活动宣传片）
- 20+ 技法 × 5 角色维度 × 4 创意策略维度
- 核心技法：微缩城市叙事, 地标符号化, 品牌庆典叙事, 逐镜元素递增, 微缩俯拍移轴, 液体合成+微缩融合, 咖啡色谱体系, 暖色调情感霸权, 器具拟音驱动节奏
- 特征：0:37, 14 个微缩场景, 1:100-1:200 比例模型, 90% 暖色调, 无旁白纯视觉+音乐+拟音驱动
- 来源：本地视频文件通过 video_analyze 两轮深度分析创建
- 独特价值：首次收录微缩模型艺术技法、城市地标改造叙事、咖啡品类色谱体系

**元数据更新**
- metadata/registry.yaml：+7 行（1 案例 entry），Total files: 60→61, Phase 8: 3→4
- references/cases/INDEX.md：+1 主注册表行, +4 叙事技法, +5 镜头技法, +4 色彩技法, +4 特效技法, +4 声音技法, +4 创意广告技法, +1 风格标签(playful), 5 风格扩充(dreamy/colorful/heartwarming/surreal), 角色维度表全部更新
- SKILL.md：version 0.10.1→0.11.0

**统计**：案例 20→21 (film×4, commercial×13, short-film×1, music-video×1, animation×1, documentary×1)，新增 playful 风格标签 ✅

## [0.10.1] — 2026-06-15

### 新增 — LOUVRE-MAP 案例（展览宣传片 × 猫视角叙事）

**案例新增：LOUVRE-MAP — 卢浮宫×浦东美术馆「图案的奇迹」展览宣传片**
- 类型：commercial（文化展览宣传片）
- 16+ 技法 × 5 角色维度 × 2 创意策略维度
- 核心技法：动物代言人叙事, 双城蒙太奇, 反射转场(水面/玻璃), 瓷盘圆形iris转场, CG猫+实景融合, 蓝金双色色彩霸权
- 特征：1:18, 白猫串联巴黎→上海双城, 无猫叫的克制声音设计, CG+实拍+插画三层融合
- 来源：X/Twitter @Khazix0918 用户分享，视频下载后通过 video_analyze 深度分析

**元数据更新**
- metadata/registry.yaml：+9 行（1 案例 entry），Total files: 59→60
- references/cases/INDEX.md：+1 主注册表行, +5 叙事技法, +4 镜头技法, +2 色彩技法, +3 特效技法, +3 声音技法, +2 创意广告技法, +1 风格标签(elegant)
- SKILL.md：version 0.10.0→0.10.1

**统计**：案例 19→20, 新增 elegant 风格标签, 首次使用视频下载+AI分析方式创建案例 ✅

## [0.10.0] — 2026-06-15

### 新增 — Phase 8: 3 案例 × 3 新类型（music-video / animation / documentary）

**案例新增：OKGO-TOM — OK Go "The One Moment" (music-video)**
- 开 music-video 类型首例
- 17+ 技法 × 5 角色维度 × 6 创意策略维度
- 核心技法：极压时间叙事, 超高速摄影6000fps, 精密计时链318事件, 音乐可视化叙事, 零CGI全实拍
- 特征：4.2s 实时→4min 慢放, 单镜头一次性工程, 破坏即创作

**案例新增：PIPER — Pixar "Piper" (animation)**
- 开 animation 类型首例
- 17+ 技法 × 5 角色维度
- 核心技法：无对白成长叙事, 照片级渲染, 微观史诗, 羽毛SSS次表面散射, Foley替对白
- 特征：6min 无对白, 奥斯卡最佳动画短片 2017, 暖色+photorealistic 风格

**案例新增：KOYAANISQATSI — "Koyaanisqatsi" (documentary)**
- 开 documentary 类型首例
- 15+ 技法 × 5 角色维度
- 核心技法：蒙太奇即论点, 延时摄影叙事, Philip Glass极简主义配乐, 无主角史诗叙事, 工业vs自然对立
- 特征：86min 无对白无旁白, 纯影像+音乐, 1982年胶片纯实拍

**元数据更新**
- metadata/registry.yaml：+24 行（3 案例 entries），Total files: 56→59
- references/cases/INDEX.md：+3 主注册表行, +13 叙事技法, +11 镜头技法, +8 色彩技法, +9 特效技法, +9 声音技法, +2 创意广告技法, +5 风格标签, 角色维度表全部更新
- SKILL.md：version 0.9.0→0.10.0

**统计**：案例 16→19 (film×4, commercial×11, short-film×1, music-video×1, animation×1, documentary×1)，类型 5/8→8/8 全覆盖 ✅

---

## [0.9.0] — 2026-06-15

### 新增 — Phase 9: 阶段门禁验证系统

**metadata/phase_gates.yaml — 门禁规则声明**
- 6 个阶段的进入条件（phase_2 ~ phase_7）
- 每个阶段定义：requires_approved_sections（前置 section 的 _meta.director_approved 链）、required_fields（硬门禁）、warn_if_empty（软提醒）
- 声明式 YAML，validate_state.py 的规则源

**scripts/validate_state.py — 门禁验证脚本**
- CLI 工具：`python scripts/validate_state.py --input <project-state.json> --phase <2-7> [--quiet]`
- 检查内容：section 审批链完整性、必填字段非空、建议字段提醒、storyboard panel 审批完整性（phase_7）
- 输出格式：Agent 可操作的结构化输出（BLOCKERS / WARNINGS / INFO 分层）
- 退出码：0=PASS（可进入阶段），1=BLOCKED（需修复前置阶段）

**references/pipelines/default.md — 管线文档更新**
- Phase 2-7 的「操作序列」各加第 0 步：门禁检查
- 阻塞时指明返回到哪个前置阶段修复
- Phase 7 的门禁替代了原来手动的 `_meta.director_approved` checklist（第 1 步保留作为双重确认）

**元数据更新**
- metadata/registry.yaml：+2 行（phase_gates.yaml + validate_state.py），Total files: 54→56
- metadata/dependencies.yaml：+2 对依赖关系（phase_gates→validate_state / schema→validate_state），default.md 的 downstream 新增 phase_gates.yaml

### 影响范围
- 新增文件：metadata/phase_gates.yaml、scripts/validate_state.py（2 个）
- 修改文件：metadata/registry.yaml、metadata/dependencies.yaml、references/pipelines/default.md、metadata/CHANGELOG.md（4 个）
- 下游影响：无。validate_state.py 是纯读数工具，不修改任何现有文件。

### 迁移指南
- 无需迁移。两个示例 project-state.json 均已通过全部阶段的验证（exit_code=0）。
- 管线执行中新增强制的门禁步骤，Agent 需在进入 Phase 2-7 前先运行验证脚本。

---

## [0.8.1] — 2026-06-12

### 文档增强 — README + 生图指南 + 工具矩阵

**README.md — 新增场景覆盖简介**
- 在「工作流」与「案例库」之间新增「覆盖场景」表
- 覆盖 5 种场景：棚拍广告 / 产品演示 / LOGO 演绎 / 科幻设定 / 艺术短片(自定义)
- 每种场景标注定位 + 一句话 + 场景文档引用

**image-gen-guide.md — 新增主流模型基准**
- 工具速查表新增：ChatGPT Image (GPT-4o)、NanoBanana (Google)、即梦 (Jimeng)
- 适用工具头部更新，覆盖现有 7 种工具

**tool-matrix.md — 工具能力总览扩展**
- 新增 4 个国产/新兴工具：LibTV (liblib.tv)、TAPNOW、即梦 (Jimeng)、happyhorse (阿里快马)
- 覆盖工具头部从 6 个扩展至 10 个

### 影响范围
- README.md (+14 行)
- references/media/image-gen-guide.md (+3 行，header 更新)
- references/media/tool-matrix.md (+4 行，header 更新)

## [0.8.0] — 2026-06-12

### 新增 — Phase 7: 国际标杆广告案例扩充（优先级 2，4 个案例）

**Honda — `references/cases/HONDA-COG.md` (330+ 行)**
- Antoine Bardou-Jacquet 执导，84 个 Accord 零件零 CGI 实拍的工程史诗
- 16+ 技法 × 5 角色维度：连锁反应叙事 / 产品零件即角色 / 多米诺悬念结构 / 606次概率管理 / 微距追踪 / 机械打击乐 / 无配乐无旁白 / 声音饥饿策略 / 零件即品牌 / 信息自我发现
- 5 场景色调对照表（纯白极简空间） + 606次实拍概率管理技术 + 信息自我发现品牌策略
- 填补盲区：🎯 鲁布·戈德堡机械型广告（全库首个）

**Guinness — `references/cases/GUINNESS-SURFER.md` (370+ 行)**
- Jonathan Glazer 执导，纯隐喻广告的绝对巅峰——被票选为「史上最佳广告」
- 17+ 技法 × 5 角色维度：品牌隐喻叙事 / 等待即叙事 / 完全无产品 / Moby Dick 式文学旁白 / 黑白史诗摄影 / 浪头即角色 / 巨浪微人对比 / 黑暗电子驱动(Leftfield) / 旁白节奏化 / 三重普遍性策略 / 突破品类惯例
- 5 场景色调对照表（纯黑白银盐美学） + 浪中白马VFX + 声音三级弧线
- 填补盲区：🎯 纯隐喻无产品广告（全库首个） / 🎯 黑白广告美学（全库首个）

**Apple — `references/cases/APPLE-1984.md` (400+ 行)**
- Ridley Scott 执导，超级碗一次性播出的品牌宣言革命——定义了 Apple 未来 40 年的品牌定位
- 17+ 技法 × 5 角色维度：反乌托邦叙事 / 品牌宣言结构 / 敌我冲突模型 / 英雄之旅压缩 / 工业科幻美学 / 队列vs个体构图 / Big Brother超尺度 / 铝热剂爆炸实拍 / 工业drone压迫 / 旁白神谕模式 / 一次性播出策略 / 品牌神话构建
- 5 场景色调对照表（蓝灰反乌托邦+白色红色自由符号） + 1984年纯实拍VFX + 敌我冲突reframe策略
- 填补盲区：🎯 品牌宣言型广告（全库首个） / 🎯 超级碗一次性播出策略（全库首个）

**IKEA — `references/cases/IKEA-LAMP.md` (380+ 行)**
- Spike Jonze 执导，反广告的广告——前半段让观众为一盏台灯心碎，后半段嘲笑这种情感
- 16+ 技法 × 5 角色维度：物的人类化 / 情感反转陷阱 / 反广告叙事 / 诗意→讽刺调性切换 / POV台灯视角 / 雨夜情绪摄影 / 无特效即特效 / 极情绪钢琴硬切断 / 理性dry旁白 / 反广告的广告 / 消费主义自嘲 / 第四面墙温和爆破
- 5 场景色调对照表（冷蓝雨夜vs暖黄室内） + 音乐硬切断「情感→理性」过渡 + 消费主义自嘲策略
- 填补盲区：🎯 反广告/元广告（全库首个） / 🎯 物的人类化叙事（全库首个） / 🎯 Spike Jonze 导演双案例（与 APPLE-WH 形成风格对比）

### 变更 — INDEX.md + registry 全表同步

- 主注册表：+4 行（16 案例总计）
- 叙事技法表：+17 条目 → 共 55 条目
- 镜头语言表：+15 条目 → 共 54 条目
- 色彩/美术表：+10 条目 → 共 37 条目
- 特效语言表：+9 条目 → 共 38 条目
- 声音设计表：+12 条目 → 共 40 条目
- 创意广告表：+13 条目 → 共 33 条目
- 场景→案例表：sci-fi/studio-ad/product-demo 增强（+4 案例）
- 风格/情绪表：+poetic 标签 + melancholic/surreal 案例增强 → 共 17 标签
- 角色维度表：6 角色全部更新，每个角色必看案例增至 11-12 个

### 4 案例盲区覆盖总览

| 盲区 | 案例 | 独特性 |
|------|------|--------|
| 鲁布·戈德堡机械广告 | HONDA-COG | 零CGI 606次实拍 + 84零件连锁 |
| 纯隐喻无产品广告 | GUINNESS-SURFER | 史上最佳广告 + 黑白冲浪史诗 |
| 品牌宣言型广告 | APPLE-1984 | 超级碗一次性播出 + 定义Apple40年 |
| 反广告/元广告 | IKEA-LAMP | 情感反转陷阱 + 第四面墙温和爆破 |

### 案例总数里程碑：8 → 12 → 16

Phase 6: 8 案例 → Phase 7-P1: 12 案例 → Phase 7-P2: 16 案例（翻倍完成）

---

## [0.7.0] — 2026-06-12

### 新增 — Phase 7: 国际标杆广告案例扩充（4 个案例文件，优先级 1）

**Old Spice — `references/cases/OLDSPICE-MAN.md` (230+ 行)**
- Tom Kuntz 执导，33 秒单镜头喜剧广告的病毒革命
- 14+ 技法 × 5 角色维度：无缝口头转场 / 打破第四面墙 / 荒诞逻辑链 / 喜剧节奏公式(1笑点/3s) / 连续单镜头错觉 / 身体即产品载体 / 男中音旁白节奏 / 荒诞夸大策略 / 病毒一句话公式
- 5 场景色调对照表(纯白浴室→金色海滩) + 帧匹配转场缝合技术 + 幽默推销3步模型
- 填补盲区：🎯 喜剧/幽默广告（全库首个）

**John Lewis — `references/cases/JOHNLEWIS-PENGUIN.md` (250+ 行)**
- Dougal Wilson 执导，2 分钟圣诞情感叙事的标杆
- 15+ 技法 × 5 角色维度：情感蓄力结构(90%积累→5%释放) / 儿童视角 / 反转结局3步释放 / 非人类情感代言 / CGI企鹅动画+实拍融合 / 翻唱编排策略 / 无对白音乐叙事 / 静默品牌登场
- 5 场景色调对照表(深木色暖家→金色晨光释放) + 灯光匹配HDRI技术 + 品牌隐形策略
- 填补盲区：🎯 长叙事情感广告（全库首个）

**Sony Bravia — `references/cases/SONY-BALLS.md` (230+ 行)**
- Nicolai Fuglsig 执导，25 万颗弹力球零 CGI 实拍的视觉革命
- 14+ 技法 × 5 角色维度：无叙事纯视觉 / 产品隐喻4步递进 / Show-Don't-Tell极致 / 超高速摄影1000fps / 广角全景23机位 / 色彩光谱编排 / 零CGI实拍调度 / 音乐反差策略(Heartbeats) / 纯隐喻型广告
- 6 场景色调对照表(灰色街景→光谱色带) + 歌曲去电子化改编公式
- 填补盲区：🎯 视觉奇观型广告（全库首个）

**Volvo Trucks — `references/cases/VOLVO-SPLIT.md` (240+ 行)**
- Andreas Nilsson 执导，Van Damme 在两台倒行卡车间劈叉
- 15+ 技法 × 5 角色维度：极简信息设计(3信息点) / 产品演示即叙事 / 一镜到底航拍 / 对称史诗构图 / 黎明金色时刻 / Enya音乐反差 / 极限信任证明 / 病毒一句话公式
- 4 场景色调对照表(三色极简：金色/灰色/银色) + 信息层频谱分离音频 + 产品演示即表演模型
- 填补盲区：产品演示型广告的「表演化」升级

### 变更 — INDEX.md + registry 全表同步

- 主注册表：+4 行（12 案例总计）
- 叙事技法表：+15 条目 → 共 38 条目
- 镜头语言表：+14 条目 → 共 39 条目
- 色彩/美术表：+13 条目 → 共 27 条目
- 特效语言表：+12 条目 → 共 29 条目
- 声音设计表：+13 条目 → 共 28 条目
- 创意广告表：+14 条目 → 共 20 条目
- 场景→案例表：studio-ad/product-demo 增强（+4 案例）
- 风格/情绪表：+humorous + absurd + heartwarming → 共 15 标签
- 角色维度表：6 角色全部更新，每个角色必看案例增至 7-9 个

### 盲区覆盖率

| 盲区类型 | Phase 6 | Phase 7 | 状态 |
|---------|---------|---------|------|
| 喜剧/幽默广告 | 0 | 1 (OLDSPICE-MAN) | ✅ 已覆盖 |
| 长叙事情感广告(60-120s) | 0 | 1 (JOHNLEWIS-PENGUIN) | ✅ 已覆盖 |
| 视觉奇观型广告(纯CG/特殊摄影) | 0 | 1 (SONY-BALLS) | ✅ 已覆盖 |
| 品牌宣言型 | 1 (部分) | 1 (NIKE-YCS) | ⚠️ 部分覆盖 |
| 病毒/社交传播型(≤30s) | 0 | 1 (OLDSPICE-MAN) | ✅ 已覆盖 |

### 统计

| 指标 | Phase 6 | Phase 7 | 增量 |
|------|---------|---------|------|
| 总案例数 | 8 | 12 | +4 |
| 广告案例 | 3 | 7 | +4 |
| 总文件数 | 46 | 50 | +4 |
| 覆盖角色维度 | 5/5 | 5/5 | — |
| 索引表数量 | 10 | 10 | — |

### 影响分析

- 受影响的文件：`SKILL.md`, `metadata/registry.yaml`, `metadata/CHANGELOG.md`, `references/cases/INDEX.md`
- 新增文件：4 个（OLDSPICE-MAN.md / JOHNLEWIS-PENGUIN.md / SONY-BALLS.md / VOLVO-SPLIT.md）
- 下游影响：SKILL.md 路由表无需修改（INDEX.md 交叉引用自动生效）

### 迁移指南

- 无需迁移。所有 Phase 0-6 文件保持不变，Phase 7 为纯增量。
- 4 个案例文件均按 `_TEMPLATE.md` 格式，≥200 行 / ≥12 技法 / 5 角色维度全覆盖。

---

## [0.6.0] — 2026-06-12

### 新增 — Phase 6: 硬核电影案例扩充（3 个案例文件）

**花样年华 — `references/cases/WKW-ML.md` (240+ 行)**
- 王家卫美学终极标本，15+ 技法 × 5 角色维度
- 核心技法：留白叙事 / 重复结构 / 框架构图(偷窥视角) / 慢快门步印 / 旗袍色彩叙事 / 音乐锚点
- 7 场景色调对照表 + 23 套旗袍→情绪映射系统 + 墙纸视觉密度分析
- 填补盲区：艺术电影类型首次纳入案例库

**流浪地球 — `references/cases/WANDERING-E.md` (250+ 行)**
- 中国硬核科幻工程美学标杆，16+ 技法 × 5 角色维度
- 核心技法：集体英雄主义 / 巨物尺度公式(人 1.8m→地球 12,742km) / 五域色调体系 / 行星发动机火焰 VFX / 低频嗡鸣次声波
- 6 场景色调对照表 + 地下城烟火气设计哲学 + Boids 运载车集群
- 填补盲区：中国科幻美学首次纳入案例库（区别于西方赛博朋克）

**环太平洋 — `references/cases/PACIFIC-RIM.md` (260+ 行)**
- Guillermo del Toro 巨型机甲标杆，16+ 技法 × 5 角色维度
- 核心技法：双人共驾 Drift 系统 / 重量感运动公式(2-3s 惯性缓冲) / 霓虹雨夜色调 / 机械物理模拟 / 关节专属声音设计
- 5 场景色调对照表 + 「熟悉+陌生」怪兽设计原则 + 雨水粒子系统三层架构
- 填补盲区：巨型机甲/物理重量感类型首次纳入案例库

### 变更 — INDEX.md 全表同步

- 主注册表：+3 行 (8 案例 总计)
- 叙事技法表：+12 条目 → 共 23 条目
- 镜头语言表：+12 条目 → 共 25 条目
- 色彩/美术表：+8 条目 → 共 14 条目
- 特效语言表：+10 条目 → 共 17 条目
- 声音设计表：+9 条目 → 共 15 条目
- 场景→案例表：+custom (art-film) + sci-fi/logo-animation 增强
- 风格/情绪表：+nostalgic + melancholic + cyberpunk-adjacent → 共 12 标签
- 角色维度表：5 角色全部更新，每个角色必看案例增至 4-5 个

### 统计

| 指标 | Phase 5 | Phase 6 | 增量 |
|------|---------|---------|------|
| 总案例数 | 5 | 8 | +3 |
| 电影案例 | 1 | 4 | +3 |
| 总文件数 | 43 | 46 | +3 |
| 覆盖角色维度 | 5/5 | 5/5 | — |
| 索引表数量 | 8 | 10 | +2 |

---

## [0.5.0] — 2026-06-12

### 新增 — Phase 5: 案例库扩充（4 个案例文件）

**Apple Welcome Home — `references/cases/APPLE-WH.md` (219 行)**
- Spike Jonze 为 Apple HomePod 执导的标杆级广告片
- 14 项技法 × 5 角色维度：无对白叙事 / 身体驱动转场 / 单镜头错觉缝合 / 空间扭曲跟拍 / 360° 环绕运动 / 物理空间拉伸 VFX / 镜像无限反射 / 色彩渗入转场 / 音乐驱动节奏 / 环境音景空间定位 / 产品隐形植入 / 艺术家背书 / 感官替代功能
- 6 场景色调对照表（灰→黄→蓝→粉→彩→灰）

**Nike You Can't Stop Us — `references/cases/NIKE-YCS.md` (217 行)**
- Oscar Hudson 执导，24 名运动员 × 36 种运动 × 53 组分屏匹配
- 14 项技法 × 5 角色维度：隐喻剪辑 / 无旁白累积 / 集体叙事 / 分屏匹配几何精度 / 档案素材统一化 / 动态节奏数学设计 / 分屏匹配隐藏艺术 / 动态节奏变速 / 声画对位 / 静默爆发 / 品牌精神替代产品展示 / 集体共鸣 / 蓄力结构
- 5 场景色调对照表 + 详细时间轴节奏参数

**Apple Don't Blink — `references/cases/APPLE-DB.md` (226 行)**
- Apple 2019 年终产品回顾，107 秒展示 80+ 功能点
- 13 项技法 × 5 角色维度：功能叙事 / 极简旁白子弹规则 / 密度递增 S 曲线 / 高速剪辑第一帧即最终帧 / 产品密度空间 / 微距功能视觉化 / UI 标注叠加 / 产品极速转场 / 节奏递增音频 / 产品声音符号化 / 产品密度=竞争力 / 节奏递增心理操控 / 证明-不解释
- 5 场景色调对照表 + 功能→画面映射公式

**Cosmos Laundromat — `references/cases/COSMOS-L.md` (225 行)**
- Blender Foundation 开源短片，暖色科幻的自然光革命
- 14 项技法 × 5 角色维度：环境叙事 / 非人类主角情感 / 无对白情感渐进 / 自然光模拟 CG 革命 / 巨物尺度对比 / 微距材质凝视 / 虚拟摄影机物理感 / 材质渲染物理真实性 / 光传输模拟 / 体积光效情绪 / 异世界音景 / 音乐情感引导 / 材质声音地图
- 7 场景色调对照表（从「绿色牢笼」到「蓝色自由」）

### 修改

- `SKILL.md`：版本号 0.4.0 → 0.5.0
- `metadata/registry.yaml`：4 个案例文件 status=complete，Phase 5 统计；总文件数 39→43
- `references/cases/INDEX.md`：最后更新日期标注 Phase 5 完成状态

### 影响分析

- 受影响的文件：`SKILL.md`, `metadata/registry.yaml`, `metadata/CHANGELOG.md`, `references/cases/INDEX.md`
- 新增文件：4 个（APPLE-WH.md / NIKE-YCS.md / APPLE-DB.md / COSMOS-L.md）
- 下游影响：SKILL.md 路由表无需修改（INDEX.md 交叉引用已在 Phase 1 完成）；场景文档中的案例引用表已预填这些案例 ID

### 迁移指南

- 无需迁移。所有 Phase 0-4 文件保持不变，Phase 5 为纯增量。
- 4 个案例文件均按 `_TEMPLATE.md` 格式，与 BR2049.md 同深度标准，可直接被 Agent 引用。

---

## [0.4.0] — 2026-06-12

### 新增 — Phase 4: 示例项目（2 个示例，16+ 文件）

**完整棚拍广告案例 —「光影之间」**
- `assets/examples/studio-ad-full/README.md`：创意 brief + 管线执行记录 + 产出清单 + 脚本再生指南
- `assets/examples/studio-ad-full/project-state.json`：完整 Project State JSON（5 场景 + 7 分镜，27KB，所有 `_meta.director_approved=true`）
- 脚本产出：`script.md` / `storyboard.md` / `creative-pack.json` + `.md` / `studio-ad-literary.html` + `-storyboard.html` / `tech-breakdown.xlsx`
- 创意特征：减法灯光哲学（BR2049 单一光源）+ 材质叙事（8微距剪辑）+ 沉默对白（仅4字旁白）+ 光传递转场 + 金色粒子首尾呼应

**完整科幻短片案例 —「最后的记忆贩」**
- `assets/examples/sci-fi-short/README.md`：创意 brief + 管线执行记录 + BR2049 技法映射表 + 产出清单
- `assets/examples/sci-fi-short/project-state.json`：完整 Project State JSON（8 场景 + 8 分镜 + 1 角色，53KB，所有 `_meta.director_approved=true`）
- 脚本产出：`script.md` / `storyboard.md` / `creative-pack.json` + `.md` / `sci-fi-literary.html` + `-storyboard.html` / `tech-breakdown.xlsx`
- 创意特征：BR2049 全景式致敬——12 项技法直接继承（沉默对白/信息释放节奏/巨物尺度对比/单一光源/环形构图/dolly克制/场景色调对照/粒子氛围/全息不完美/巨物缓动/工业环境音/爆发式巨响）
- 角色设计：Kael（记忆贩）— 面部仅在 2 个镜头中完全展示（叙事手段）

### 修改

- `SKILL.md`：版本号 0.3.0 → 0.4.0
- `metadata/registry.yaml`：2 个示例文件 status not_started→complete，BR2049 依赖补充；Phase 4 统计更新

### 影响分析

- 受影响的文件：`SKILL.md`, `metadata/registry.yaml`, `metadata/CHANGELOG.md`
- 新增文件：10 个（2 个 README + 2 个 project-state.json + 6 个补充产出文件）
- 下游影响：无（所有新文件均为新建，不修改已有 Phase 0-3 文件）

### 迁移指南

- 无需迁移。Phase 0-3 的所有文件保持不变。
- 两个示例项目均可独立运行：进入对应目录，按 README.md 中的「脚本再生」命令重新生成所有产出。

---

## [0.3.0] — 2026-06-12

### 新增 — Phase 3: 脚本+模板+导出（12 个文件）

**Markdown 模板（3 个）**
- `assets/templates/script.md`：剧本 Markdown 模板，含场景分解、技术备注、元信息节
- `assets/templates/storyboard.md`：分镜 Markdown 模板，支持 2×3/3×3 网格，含 AI 提示词+审核状态
- `assets/templates/creative-pack.md`：创作包 Markdown 模板，完整 10 节结构（项目概要→下游工具对接）

**核心脚本（3 个）**
- `scripts/format_script.py`：scene array → 好莱坞剧本格式。schema-driven，支持 {{#each}} 遍历和 {{#if}} 条件块，CLI 支持 --input/--output/--template
- `scripts/storyboard_grid.py`：storyboard array → 2×3/3×3 网格 Markdown。自动选择网格布局（≤6→2×3，≤9→3×3），支持 --grid 强制覆盖
- `scripts/prompt_assembler.py`：完整 Project State → Creative Pack JSON + Markdown。自动生成 ComfyUI/HyperFrames/Kling/Runway 下游工具配置

**导出脚本（3 个）**
- `scripts/export_html.py`：Project State → 文学剧本 HTML（Courier 标准格式）+ 分镜展示 HTML（卡片网格，支持 dark mode）
- `scripts/export_xlsx.py`：Project State → 分镜技术表 Excel（多 Sheet：分镜表/项目概要/色调方案/特效清单/声音方案），依赖 openpyxl
- `scripts/moodboard_compare.py`：2+ 视觉方向 → 对比矩阵（色调对比/风格参考/相似度分析/推荐方向）

**导出模板（3 个）**
- `assets/templates/export/script-literary.html`：文学剧本 HTML 模板，Courier Prime 字体，标准剧本页边距，支持打印优化
- `assets/templates/export/script-storyboard.html`：分镜展示 HTML 模板，响应式卡片网格，含图片占位、审核状态徽章
- `assets/templates/export/script-tech.xlsx`：Excel 模板定义（JSON 驱动），5 个 Sheet 的列/行定义、条件格式、全局样式

### 修改

- `SKILL.md`：版本号 0.2.0 → 0.3.0
- `metadata/registry.yaml`：12 个文件 status not_started→complete；Phase 3 统计更新

### 影响分析

- 受影响的文件：`SKILL.md`, `metadata/registry.yaml`, `metadata/CHANGELOG.md`
- 新增依赖：format_script.py/storyboard_grid.py → templates/script.md/storyboard.md；prompt_assembler.py → templates/creative-pack.md
- 下游影响：无（所有新文件均为新建，不修改已有文件）

### 迁移指南

- 无需迁移。Phase 0-2 的所有文件保持不变。
- export_xlsx.py 需要 `pip install openpyxl`（仅在使用 Excel 导出时需要）

---

## [0.2.0] — 2026-06-12

### 新增 — Phase 2: 角色+场景+管线+媒体（16 个文件）

**管线文档（2 个）**
- `references/pipelines/default.md`：标准 7 阶段管线。每阶段的角色激活表、输入/输出定义、Director 审核触发条件、loop 规则（≤2 轮）、角色激活矩阵
- `references/pipelines/fast-track.md`：快速 3 阶段管线。阶段合并策略（2+3+4→一稿过）、并行执行规则、自动降级条件

**角色文档（6 个）**
- `references/roles/director.md`：Vision 模板（7 个确认项）、审核标准（APPROVE/REVISE/REJECT 判定条件）、迭代策略（≤2 轮 loop）、拍板话术（4 种场景）
- `references/roles/writer.md`：叙事结构库（6 种：三段式/英雄之旅/蒙太奇/问题-解决/反转/情绪递进）、对白技巧、情绪节奏公式、logline 模板
- `references/roles/dp.md`：镜头语言词汇表（8 种 shot types + 11 种 movements + 6 种 lens choices）、灯光方案模板、构图网格（9 种）、运镜决策树
- `references/roles/art-director.md`：情绪→色调映射表（10 种情绪）、风格库（6 种：minimalist/cyberpunk/warm-cinematic/cold-dystopian/dreamy-surreal/gritty-realism）、人物造型 checklist、世界观构建模板
- `references/roles/vfx.md`：材质库（固体/流体/粒子/发光 4 大类 25+ 材质，含 PBR 参数）、转场类型表（12 种+决策树）、合成层级模板、CG vs 实拍判断流程图
- `references/roles/sound-designer.md`：配乐风格库（13 种，含 tempo+instrumentation）、音效分类体系（6 类）、旁白基调选择器、静默部署策略（BR2049 式声音层次）、参考曲目搜索关键词

**场景文档（4 个）**
- `references/scenes/studio-ad.md`：灯光方案（三点布光+减法灯光）、机位模板（5 机位）、道具清单、演员调度、提示词模板。引用 APPLE-WH/APPLE-DB/BR2049
- `references/scenes/product-demo.md`：功能→镜头映射、B-roll 配比公式（按片长）、CTA 时机决策、3 种叙事模板。引用 APPLE-DB/NIKE-YCS/COSMOS-L
- `references/scenes/sci-fi.md`：世界观规则模板、科技一致性检查清单（6 项）、异化美感参数（7 策略+3 强度）、提示词模板。引用 BR2049/COSMOS-L
- `references/scenes/logo-animation.md`：材质-品牌关联表（8 种）、三阶段节奏模型、动态参数速查、品牌色精确匹配规则。引用 NIKE-YCS/APPLE-WH/BR2049

**媒体参考（3 个）**
- `references/media/image-gen-guide.md`：ComfyUI/Flux/SDXL/SD1.5 的 prompt 模板（4 种场景）、参数速查、负面提示词策略、质量检查清单
- `references/media/character-consistency.md`：6 种策略矩阵（种子固定/IP-Adapter/FaceID/LoRA/参考图重投/ControlNet）、诚实能力边界标注、推荐组合策略、用户诚实标注模板
- `references/media/tool-matrix.md`：ComfyUI vs HyperFrames vs Kling vs Runway vs Pika vs Suno 的选择决策树、Creative Package→工具输入映射、成本-质量权衡

### 修改

- `metadata/registry.yaml`：16 个文件 status not_started→complete；修复 default.md↔director.md 的循环依赖（default.md 不再依赖 director.md）

### 影响分析

- 受影响的文件：`metadata/registry.yaml`, `metadata/CHANGELOG.md`
- 受影响的依赖：`SKILL.md` 的 dependents 列表（pipeline + role + scene + media 文件均已就绪）
- 下游影响：无（所有新文件均为新建，不修改已有文件）

### 迁移指南

- 无需迁移。Phase 0-1 的所有文件保持不变。

---

## [0.1.0] — 2026-06-12

### 新增

- **CONSTITUTION.md**：5 条设计宪法 + 完整目录布局 + 数据流图 + 禁止模式清单
- **SKILL.md**：路由中枢（≤3500 chars 正文），包含意图检测、场景路由、管线激活、阶段触发
- **assets/schemas/project-state.json**：项目状态 JSON Schema，所有 6 个角色的唯一共享接口。50 个字段，覆盖 project/director_notes/script/visual_dev/cinematography/sound/vfx/storyboard/creative_pack/tuning_notes
- **references/cases/INDEX.md**：6 表交叉索引（主注册表 + 技法→案例 + 场景→案例 + 风格→案例 + 角色→案例 + 更新 SOP）
- **references/cases/_TEMPLATE.md**：标准化案例拆解模板（按角色维度结构化）
- **references/cases/BR2049.md**：银翼杀手 2049 完整拆解（12 技法 × 5 角色维度 × 6 场景色调对照）
- **metadata/registry.yaml**：文件级注册表（39 个文件，含状态/依赖/归属/描述）
- **metadata/fields.yaml**：字段级元数据（50 个字段，含类型/默认值/影响角色/影响阶段）
- **metadata/dependencies.yaml**：上下游依赖图（22 对依赖关系，含影响等级）
- **metadata/CHANGELOG.md**：本文件
- **.gitignore**：排除产物/环境/IDE/OS 文件

### 设计决策

1. **美术定调 + 人物设定合并为「视觉开发」**（采纳评估阶段建议#2）
2. **新增「声音指导」角色**（采纳评估阶段建议#3）
3. **Creative Package JSON 标准化**（采纳评估阶段建议#4）
4. **案例库采用 6 表交叉索引 + Agent 自检清单**（解决高效索引和更新问题）
5. **导出格式：HTML（文学剧本 + 分镜展示）+ Excel（分镜技术表）**（采纳评估阶段建议）
6. **元数据维护体系：三层结构（registry + fields + dependencies）**（本次新增）

### 依赖

- 无外部运行时依赖
- 下游关联 Skill：HyperFrames, ComfyUI, image_gen

### 迁移

- 初始版本，无需迁移

---

## 模板：未来版本用的格式

```markdown
## [X.Y.Z] — YYYY-MM-DD

### 新增
- 

### 修改
- 

### 删除
- 

### 影响分析
- 受影响的文件：...
- 受影响的字段：...
- 需要迁移的内容：...

### 迁移指南
1. ...
2. ...
```
