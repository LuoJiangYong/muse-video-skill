# Muse Video Skill — Design Constitution

> **Muse** = 缪斯，灵感女神。这个 Skill 是天马行空创意的催化剂，不是约束创意的牢笼。

## Five Principles (The Law)

### 1. 高内聚 HIGH COHESION — One file, one job.

- A role's domain knowledge lives in exactly one file under `references/roles/<name>.md`. Never duplicated.
- A scene template is self-contained in `references/scenes/<type>.md`. It imports roles by reference, not by copy-paste.
- A pipeline definition lives in `references/pipelines/<name>.md` and describes WHEN to activate which roles — not HOW each role works.
- Role files know nothing about pipelines. Scene files know nothing about other scenes.
- Scripts under `scripts/` do ONE thing: format_script.py formats scripts, not storyboards.

**Violation signal:** You're pasting the same camera movement table into two role files. → Extract to a shared reference or pick one canonical home.

### 2. 低耦合 LOW COUPLING — Change one without touching others.

- Adding a new scene type (`references/scenes/<new-scene-type>.md`) requires ZERO changes to any role file or pipeline file.
- Changing the Director's review criteria does not affect how the Writer generates scripts.
- The Project State JSON schema is the ONLY interface between roles. Roles read from project state, write to project state. They never call each other directly.
- SKILL.md routes to scenes and pipelines. It does NOT contain scene-specific logic.

**Violation signal:** You add a new role and must edit 3 scene files to make it work. → The role activation should be pipeline-driven, not hardcoded per scene.

### 3. 可扩展 EXTENSIBLE — New capability = new file + one-line registration.

- **New scene type:** Create `references/scenes/<type>.md` + add one entry to the route table in SKILL.md.
- **New role:** Create `references/roles/<name>.md` + add one entry to role activation list in SKILL.md.
- **New pipeline variant:** Create `references/pipelines/<variant>.md`. No other files change.
- **New output format:** Create `assets/templates/<format>.md`. No code changes needed.
- The `assets/examples/` directory grows organically — each completed project adds one example folder.

**Violation signal:** You add a scene type and need to modify `prompt_assembler.py`. → The assembler should be schema-driven, reading from Project State, not scene-type-aware.

### 4. 易维护 MAINTAINABLE — Traceability over cleverness.

- Every creative output in the final package MUST be traceable to the role that produced it.
- Project State JSON is the single source of truth. All roles read from and write to it.
- Each role's output section in Project State includes a `_meta` field: `{ "role": "writer", "revision": 2, "director_approved": true }`.
- Agent prompts are stored as markdown in references, not embedded in code. Non-technical users can read and edit them.
- All file paths are relative to the skill root. No absolute paths, no environment assumptions.

**Violation signal:** You can't tell whether a line of dialogue came from the Writer or was added by the Director. → Missing `_meta` traceability.

### 5. 高效简洁 LEAN — Fewer than 3 consumers? No abstraction.

- If only ONE pipeline phase uses a helper function → inline it in that phase's script.
- If only TWO scene types share a pattern → duplicate it. Extraction is premature until the third consumer.
- Markdown-first. No YAML config files, no JSON schemas, no Python classes — until a real problem demands them.
- `references/` files are loaded by the Agent ON DEMAND. The Agent never loads all role files at once — only the ones needed for the current pipeline phase.
- SKILL.md stays under 3,000 characters (~1,200 tokens). If it grows past that, you're putting reference material in the wrong place.

**Violation signal:** A shared utility module with one caller. → Delete the module, inline the code.

---

## Directory Layout

```
muse-video/
│
├── CONSTITUTION.md              ← THIS FILE. Design law. Read first.
├── SKILL.md                     ← Thin center: routing, decisions, phase triggers. ≤3000 chars.
├── README.md                    ← GitHub project page. Feature overview + quick start.
├── README.en.md                 ← English README (same structure as README.md).
├── LICENSE                      ← MIT License.
│
├── references/                  ← THICK RADIATION. Domain knowledge, loaded on demand.
│   ├── roles/                   ← Each role's expertise, prompt templates, quality standards (8 roles).
│   │   ├── director.md          # Vision, feasibility pre-check, performance blocking, Review Council
│   │   ├── writer.md            # Narrative structures, dialogue craft, emotional pacing
│   │   ├── dp.md                # Camera language, lighting setups, composition grids
│   │   ├── art-director.md      # Color theory, style library, space contracts, prop assets
│   │   ├── vfx.md               # Materials, particles, optical transitions, compositing
│   │   ├── sound-designer.md    # Music direction, SFX mapping, 5-tier genre mixing, narration tone
│   │   ├── continuity-supervisor.md  # 180° axis lock, state_in/out, ref contamination & topology audit
│   │   └── editor.md            # Pacing curves, BPM cut cadence, cut motivation, AI Head/Tail buffers
│   │
│   ├── scenes/                  ← Scene-type-specific templates and constraints (7 templates + custom).
│   │   ├── _TEMPLATE.md         # Scene file template — copy and fill for each new scene type
│   │   ├── studio-ad.md         # Studio advertising: lighting, camera, props, talent
│   │   ├── logo-animation.md    # Logo motion: material types, dynamic rhythm, brand rules
│   │   ├── product-demo.md      # Product showcase: feature→shot mapping, B-roll, CTA
│   │   ├── sci-fi.md            # Sci-fi world-building: tech rules, VFX language, alienation
│   │   ├── city-culture.md      # City branding / intangible heritage / landmark aesthetic films
│   │   ├── narrative-short.md   # Micro-films & emotional brand shorts (three-act / subtext)
│   │   └── saas-launch.md       # SaaS / AI product launch teasers & keynote openers
│   │
│   ├── craft/                   ← Cinema craft atomic library (131 structured items + 3 craft guides).
│   │   ├── INDEX.md             # Auto-generated craft library summary (build_index.py — never edit manually)
│   │   ├── framing-and-axis.md  # Shot-scale grammar, 180°/30° rules, screen direction, eyeline match
│   │   ├── camera-motion-diagnostics.md  # Movement mechanics, AI feasibility matrix, fallback ladders
│   │   ├── performance-blocking.md       # In-frame staging, micro-acting cues, gaze & hand control
│   │   ├── shot-recipes.csv     # 60 atomic shot/blocking recipes (SHOT-01..60, AI feasibility 1–5)
│   │   ├── lighting-recipes.csv # 25 lighting setup recipes (LIT-01..25)
│   │   ├── look-recipes.csv     # 30 color grade & optical look recipes (LOOK-01..30)
│   │   └── hook-beat-blueprints.yaml     # 12 commercial opening hooks + 4 pacing beat blueprints
│   │
│   ├── directors/               ← Director Style DNA profiles (16 seed profiles + living evolution).
│   │   ├── INDEX.md             # Auto-generated Director DNA matrix (build_index.py — never edit manually)
│   │   ├── _TEMPLATE.md         # DNA card template — copy & fill for new directors or brand house styles
│   │   └── *.md                 # Role-sliceable DNA cards (wes-anderson, denis-villeneuve, oriental-neo-craft, ...)
│   │
│   ├── brand-kits/              ← Cross-campaign long-term brand visual & voice archives (v0.42.0).
│   │   ├── INDEX.md             # Auto-generated Brand Kits registry (build_index.py — never edit manually)
│   │   ├── _TEMPLATE.md         # Brand Kit template — palette, default DNA blend, voice & forbidden rules
│   │   └── *.md                 # Reusable brand kits (peach-oolong-tea, minimalist-tech-saas, ...)
│   │
│   ├── cases/                   ← Case Library 2.0: 44 films + commercials (T1/T2/T3 graded) + forensic anti-cases.
│   │   ├── INDEX.md             # Multi-dimensional cross-reference (受控规范技法×场景×证据×AI可拍×导演DNA)
│   │   ├── _TEMPLATE.md         # Case file template — copy and fill for each new case
│   │   ├── BR2049.md            # Blade Runner 2049 — cyberpunk visual language
│   │   ├── ...                  # One file per case, infinite expansion
│   │   ├── anti-cases/          # Forensic AI failure postmortems (ANTI-001..006 + auto-generated INDEX.md)
│   │   └── assets/              # Case frame captures (select cases, e.g. LJZ-COFFEE, PUDONG-CAT)
│   │
│   ├── capsules/                ← Battle-tested pitfall & experience capsules (auditable, phase/model-triggered).
│   │   ├── INDEX.md             # Auto-generated capsule matrix (build_index.py — never edit manually)
│   │   ├── _TEMPLATE.md         # Capsule template — copy and fill after real production postmortems
│   │   └── CAP-*.md             # One file per verified production lesson (topology, contamination, Flow/Seedream)
│   │
│   ├── pipelines/               ← WHEN to activate roles, in what order, with what loop rules.
│   │   ├── default.md           # Standard pipeline (8 phases + 1 reserved; full creative process)
│   │   ├── fast-track.md        # Accelerated pipeline for simple/single-scene requests
│   │   └── review-council.md    # 4-seat Multi-Agent Review Council protocol (P0/P1/P2 arbitration)
│   │
│   ├── compilers/               ← Model dialect adapters (YAML frontmatter + prompt/constraint rules, loaded on demand).
│   │   ├── INDEX.md             # Auto-generated capability matrix (build_index.py — never edit manually)
│   │   ├── _TEMPLATE.md         # Adapter template — copy and fill for each new video model
│   │   ├── seedance.md          # Volcengine Seedance 2.0 & 2.5
│   │   ├── sand-magi2.md        # Sand.ai MAGI-2 (native /v2/generations + Ark-compatible endpoint)
│   │   ├── kling.md             # Kling 2.5 / 3.0 / Omni / 4.0 (camera_control + multi-element)
│   │   ├── alibaba-wan.md       # Alibaba DashScope Wan 2.6 / 2.7+ (I2V/R2V sub-routing + Multi-Shot)
│   │   ├── minimax-hailuo.md    # MiniMax Hailuo 2.3 / H3 / S2V-01 (15 bracket camera commands)
│   │   ├── google-flow-veo.md   # Dual-track: Google Flow Web runbook + Veo 3.1 SDK/API
│   │   └── generic-agent.md     # Model-agnostic motion-first/structured dialect for WorkBuddy etc.
│   │
│   ├── channels/                ← Orthogonal delivery channel specs (how compiled outputs are handed off).
│   │   ├── api-bundle.md        # CLI / REST JSON / Python SDK + upload steps
│   │   ├── studio-runbook.md    # Web Studio copy-paste cards (Google Flow / Web UIs)
│   │   └── agent-handoff.md     # Copy-paste scene task packs with local abs paths (WorkBuddy etc.)
│   │
│   ├── providers/               ← Execution provider declarations (orthogonal to model dialects; official direct is default).
│   │   ├── INDEX.md             # Auto-generated provider matrix (build_index.py — never edit manually)
│   │   ├── _TEMPLATE.md         # Provider declaration template for PR submissions
│   │   ├── official.md          # Default first-class official direct routes
│   │   └── custom-openai.md     # Built-in OSS custom OpenAI/async-REST gateway
│   │
│   ├── media/                   ← Cross-cutting media generation knowledge.
│   │   ├── case-study-workflow.md  # Case study creation — video analysis & candidate discovery
│   │   ├── image-gen-guide.md   # Prompt engineering for AI image generation
│   │   ├── character-consistency.md  # Strategies for character consistency (the hard problem)
│   │   ├── repair-decision-matrix.md # Phase 8 take review & repair triage (KEEP / TRIM / EDIT / REGEN)
│   │   └── tool-matrix.md       # When to use ComfyUI vs Kling vs Runway vs HyperFrames
│   │
│   ├── meta/                    ← Process quality gates — self-verification before delivery.
│   │   ├── verification-checklist.md  # Director's pre-delivery verification checklist
│   │   └── anti-slop-rubric.md        # Commercial anti-slop rubric (copy, visual, dynamics, governance)
│   │
│   ├── audio-gen-routing.md     # Audio-gen model routing — selection + adapters (music / voice)
│   ├── cover-design-guide.md    # Video cover design spec (WeChat Channels / RED covers)
│   ├── downstream-integration.md  # Post-package downstream tools (HyperFrames / ComfyUI / Kling / Ark)
│   ├── free-image-sources.md    # Free image sourcing — search fallback chain (Wikimedia → key sources → user fallback)
│   ├── image-gen-routing.md     # Image-gen model routing — selection + adapters (reference-image injection)
│   ├── model-compiler.md        # Phase 7.5 thin compiler hub — IR + routing to compilers/ & channels/
│   ├── reference-image-over-text.md  # Reference image over text — citation discipline (authoritative source)
│   └── volcano-engine-integration.md  # Volcano Ark API guide (arkcli, Seedream / Seedance)
│
├── skills/                      ← HYBRID MODE SUB-SKILLS (thin wrappers ≤3000 chars, zero prose duplication).
│   ├── INDEX.md                 # Auto-generated sub-skill directory (build_index.py — never edit manually)
│   ├── muse-deconstruct/SKILL.md    # Standalone video deconstruction & frame-grounded shotlist engine
│   ├── muse-storyboard-dp/SKILL.md  # Standalone DP shotlist, lighting & camera-motion planner
│   ├── muse-continuity/SKILL.md     # Standalone continuity ledger, axis & AI topology auditor
│   ├── muse-review-council/SKILL.md # Standalone 4-seat Multi-Agent Review Council & anti-slop gate
│   └── muse-compiler/SKILL.md       # Standalone Phase 7.5 multi-model compiler & delivery console
│
├── scripts/                     ← DETERMINISTIC LOGIC. Agent calls, does not rewrite.
│   ├── build_index.py           # Auto-generate all 9 INDEX.md files (cases/directors/brand-kits/anti-cases/craft/capsules/compilers/providers/skills)
│   ├── build_gallery.py         # Compile offline interactive Muse Inspiration Gallery → docs/gallery/index.html
│   ├── kb_search.py             # Zero-dependency SQLite FTS5/BM25 search (cases/directors/brand-kits/anti-cases/capsules/taxonomy/craft) + slicing
│   ├── lint_creative.py         # Zero-LLM anti-slop, physics-risk, Director DNA & Brand Kit linter (COPY/VIS/DYN/GOV/DNA/BRAND rules)
│   ├── take_review.py           # Phase 8 take-log.csv initializer & deterministic repair triage diagnoser
│   ├── inventory.py             # Dynamic file registry — replaces static registry.yaml
│   ├── validate_state.py        # Input: Project State + phase → Output: PASS/BLOCKED gate verdict
│   ├── validate_compilation.py  # Input: Project State → Output: PASS/FAIL deterministic Phase 7.5 dry-run check
│   ├── format_script.py         # Input: scene array → Output: formatted shooting script
│   ├── storyboard_grid.py       # Input: storyboard array → Output: grid layout (2×3, 3×3)
│   ├── prompt_assembler.py      # Input: full Project State → Output: Creative Pack JSON
│   ├── moodboard_compare.py     # Input: 2+ visual directions → Output: comparison matrix
│   ├── export_html.py           # Input: Project State JSON → Output: literary / storyboard / compilation console HTML
│   ├── export_handoff.py        # Input: Project State JSON → Output: WorkBuddy handoff / Flow runbook / API bundle MD
│   └── export_xlsx.py           # Input: Project State JSON → Output: tech breakdown Excel
│
├── adapters/                    ← OPTIONAL EXTERNAL RUNNER (opt-in CLI only; Skill NEVER auto-calls or bills).
│   ├── base.py                  # BaseVideoAdapter contract, error taxonomy, host allowlist
│   ├── runner.py                # Defaults to --dry-run; idempotent renders/render-manifest.json on --execute/--resume
│   ├── providers/               # Pluggable execution adapters (custom_openai.py reference + partner PRs)
│   └── tests/                   # Zero-network mock contract & static security audit tests (CI gated)
│
├── assets/                      ← TEMPLATES, SCHEMAS, EXAMPLES, FONTS.
│   ├── templates/               ← Output templates. Agent fills in the blanks.
│   │   ├── script.md            # Shooting script template
│   │   ├── storyboard.md        # Storyboard panel template
│   │   ├── creative-pack.md     # Final deliverable template
│   │   └── export/              ← Export format templates (JSON → human-readable)
│   │       ├── script-literary.html     # Literary script HTML (Courier, industry-standard)
│   │       ├── script-storyboard.html   # Storyboard gallery HTML (card grid)
│   │       ├── script-tech.xlsx         # Technical breakdown Excel (camera, lighting, VFX)
│   │       └── script-compilation.html  # Compilation preview HTML (Phase 7.5 — model call instructions)
│   │
│   ├── schemas/                 ← Data contracts.
│   │   └── project-state.json   # Project State JSON Schema (THE interface between roles)
│   │
│   └── examples/                ← Real-world complete examples. Grows with usage.
│       ├── studio-ad-full/      # Complete studio ad project (all phases)
│       └── sci-fi-short/        # Complete sci-fi short project (all phases)
│
├── metadata/                    ← METADATA. Tool-driven, minimal static footprint.
│   ├── taxonomy.yaml            # Controlled canonical technique ontology (92 canonical × 840+ aliases)
│   ├── fields.yaml              # Field metadata: JSON field → affected roles + phases
│   ├── phase_gates.yaml         # Declarative phase-gate rules (validate_state.py rule source)
│   └── CHANGELOG.md             # Version history with migration guides
│
├── .github/workflows/           ← CI quality gate — syntax / index / contracts
├── docs/                        ← README gallery + Pages preview packages + interactive Inspiration Gallery (`docs/gallery/`)
├── .gitignore
```

---

## Data Flow (The Central Nervous System)

```
USER: "帮我做一支赛博朋克手机广告"
          │
          ▼
┌─────────────────────────────────────────────────────┐
│ SKILL.md — Router                                   │
│ 1. Detect: scene type → route to pipeline           │
│ 2. Load: scenes/<type>.md + pipelines/default.md    │
│ 3. Init: Project State JSON (empty skeleton)        │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│ PHASE 1: 需求沟通 (Director)                          │
│ Director interviews user → fills:                    │
│   project.* (aspect_ratio, duration_est, genre,      │
│             tone, platform, audience)                │
│   director_notes.vision, constraints                 │
│   [Optional] 参考视频拆解 → reference_analysis        │
│                                                       │
│ Director 确认 → Phase 2                               │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│ PHASE 2: 内容梳理 (Writer → Director)                 │
│ Writer reads director_notes.vision → produces:       │
│   script.logline, synopsis, structure                │
│   script.scenes[] (scene_title/location/summary)     │
│   script.character_bible[] (如有角色)                 │
│                                                       │
│ Director review → Phase 3                             │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│ PHASE 3: 视觉开发 (Art Director → Director)           │
│ AD reads vision + scenes → produces:                 │
│   visual_dev.palette[] (含 hex + visual_cause)       │
│   visual_dev.style_direction, style_refs[]           │
│   visual_dev.scene_composition[] (空间/道具/视觉重心)  │
│   visual_dev.characters[] (如有角色)                  │
│                                                       │
│ Director review → Phase 3.5 (如可用) 或 Phase 4       │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│ PHASE 3.5: 风格定样 (条件性 — image_gen 可用时)       │
│ 2-3 场景 moodboard + 角色概念图 (如有)                │
│   → 用户看图确认色调/风格方向                          │
│   → Approved → Phase 4                               │
│   → Revise → 回 Phase 3 调整                          │
│   → image_gen 不可用 → 跳过，显式记录                  │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│ PHASE 4: 脚本 (Writer → DP → Director)                │
│ Writer 基于 Phase 2 结构补充对白/动作/时长             │
│   → DP 叠加镜头语言 (shot type/movement/lens/light)   │
│   → 产出: script.scenes[].dialogue/action             │
│           cinematography.shot_list/camera_notes       │
│                                                       │
│ Director review → Phase 5                             │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│ PHASE 5: 声音与剪辑 (Sound Designer + Editor)         │
│ SD reads script + tone + visual_dev → produces:      │
│   sound.music_style, sfx_notes[], narration_tone     │
│   sound.silence_usage, music_refs[]                  │
│ Editor defines pacing_curve, cut_motivations[],      │
│   trim_buffers (AI Head/Action/Tail) → editorial.*   │
│                                                       │
│ Director review → Phase 6                             │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│ PHASE 6: 分镜与质检 (Storyboard + VFX + Continuity)   │
│ 集成全部前置产出 → 生成分镜 panel[]                    │
│   VFX 补充材质/粒子/光学转场；Continuity 产出          │
│   continuity_ledger[]（180°轴线/状态交接/物理拓扑预审） │
│ 自动化去 AI 味静态检查: scripts/lint_creative.py      │
│ 四席评审会: references/pipelines/review-council.md    │
│   (P0 问题必须返修归零后方可进入 Phase 7)              │
│                                                       │
│ Director review → Phase 7                             │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│ PHASE 7: 组装+调优 (Director)                         │
│ prompt_assembler.py → Creative Pack JSON              │
│ Director: tuning_notes (color/pacing/effects)         │
│ export_html.py / export_xlsx.py → 导出文件            │
│                                                       │
│ ┌──────────────────────────────────────────────────────┐
│ PHASE 7.5: 模型编译 (Model Compiler)                  │
│ 读取所有角色产出 → 编译为目标模型调用指令               │
│ 产出: model_compilation（含 compiled_prompt +         │
│       multimodal_refs + arkcli_cmd + 质量标记）        │
│                                                       │
│ 不修改上游数据，不执行网络请求                          │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
OUTPUT: Creative Package → 下游工具对接                │
│   (HyperFrames / ComfyUI / Kling / 火山引擎 / etc.)   │
└──────────────────────────────────────────────────────┘
```

### Key rules of the data flow:

1. **Project State JSON is the ONLY shared state.** Roles never communicate directly. They read state, produce output, write state.
2. **Director is the gatekeeper.** No role output becomes "approved" without Director sign-off.
3. **Max 2 revision loops per phase.** After two rounds of "revise", Director must either approve with notes or restart the phase.
4. **Phases are serial; Phase 4 has an internal chain.** Phases execute one at a time, each building on prior outputs. Within Phase 4 only, Writer → DP is a sequential chain: Writer produces dialogue first, then DP layers cinematography on top. No other phase has internal role chains.
5. **Phase 3.5 is conditional.** Active only when image_gen is available. Skipped otherwise with explicit record. Fast-Track pipeline skips it entirely.
6. **Storyboard is the integration point.** All prior outputs (script, cinematography, visual_dev, vfx) converge into Phase 6 storyboard panels.

---

## Forbidden Patterns (What NOT to Do)

1. **SKILL.md exceeding 3,000 characters.** Cut it. Move content to references/.
2. **Role files referencing other role files.** Roles are independent. Only Director orchestrates.
3. **Hardcoding scene-specific logic in scripts.** Scripts read from Project State JSON, which is schema-driven, not scene-type-aware.
4. **Loading all reference files at start.** Agent must load references ON DEMAND as pipeline phases activate.
5. **Skipping Director review.** Every creative phase ends with Director sign-off. No exceptions, even for fast-track.
6. **Generating actual video/audio.** This Skill produces a Creative PACKAGE (prompts + references + script). Actual generation is delegated to ComfyUI/HyperFrames/Kling/etc.
7. **Inventing project requirements.** If user hasn't specified aspect ratio, genre, or platform — ASK. Director phase is mandatory.
8. **Exceeding 3 revision rounds.** Max 2 rounds of REVISE per phase. After 2 rounds, Director must APPROVE (with conditions) or REJECT.
9. **Putting detailed techniques in SKILL.md.** Techniques belong in references/cases/ or references/roles/, never in SKILL.md.
10. **Citing case techniques without loading the case file.** Always load the case via references/cases/<id>.md before referencing its techniques.
11. **Promising 100% zero-drift character consistency.** Be honest about the selected consistency route's real boundaries (see `references/media/character-consistency.md`). Never promise 100%.
12. **Manually editing INDEX.md.** INDEX.md is auto-generated by scripts/build_index.py from case YAML frontmatter. Manual edits will be overwritten.

---

## 元数据治理 METADATA GOVERNANCE

> 工具驱动的动态元数据：`scripts/inventory.py` 替代静态 `registry.yaml`，`scripts/build_index.py --check --deps` 替代 `dependencies.yaml`。`metadata/fields.yaml` 保留骨架（enum_values 标注为自动生成）。`metadata/CHANGELOG.md` 保留。

### 三层结构

| 层级 | 工具/文件 | 回答的问题 |
|------|----------|-----------|
| **文件级** | `scripts/inventory.py --json` | 「有哪些文件？按角色如何分类？」 |
| **字段级** | `metadata/fields.yaml` | 「改了 Schema 的 X 字段，哪些角色和阶段会受影响？」 |
| **依赖级** | `scripts/build_index.py --check --deps` | 「改了文件 X，哪些文件引用了它？有无死链接？」 |

### 更新纪律

```
每次 git commit 涉及实质性改动时：

1. 文件增删改 → inventory.py --json 自动反映（无需手动更新）
2. Schema 字段增删改 → 更新 metadata/fields.yaml
   - 新字段：加一行（path + type + default + affected_roles + affected_phases）
   - 删字段：移除对应行 + 标注 breaking_change: true
   - 改字段：更新对应行 + 如果类型变化，标注 breaking_change: true
3. 依赖关系验证 → build_index.py --check --deps
   - 自动检测 references/ 内的死链接（引用不存在的文件）
   - 跳过模板占位符（含 < > 的引用）
4. 版本发布 → 更新 metadata/CHANGELOG.md
   - 记录：新增/修改/删除 + 影响分析 + 迁移指南
5. 脚本 VERSION（scripts/*.py 内常量）→ 与 skill 版本解耦，仅在脚本接口变更时 bump
```

### 命名约定（旧命名 deprecated）

`color_palette` / `mood_references` / `character_design` 为 v0.26 前旧命名，已 deprecated：保留双轨读取兼容（既有项目数据零破坏），新产出统一用 schema 命名 `palette` / `style_refs` / `characters`。

### 快速查询模板

**「有哪些文件？」**
```bash
python scripts/inventory.py              # 按角色分类的摘要
python scripts/inventory.py --json       # 全量 JSON
python scripts/inventory.py --deps <file>  # 上下游引用
```

**「有无死链接？」**
```bash
python scripts/build_index.py --check --deps
```

**「改了 Schema 的 Y 字段，会影响什么？」**
```bash
# 查 fields.yaml 的 affected_roles → 列出受影响角色
# 查 fields.yaml 的 affected_phases → 列出受影响阶段
```

### 自检清单

- [ ] `inventory.py --json` 输出完整无报错
- [ ] `build_index.py --check --deps` 0 errors + 0 dead links
- [ ] `fields.yaml` 中的字段列表与实际 Schema 同步
- [ ] `CHANGELOG.md` 中最近一条 entry 的版本号与 git tag 一致
- [ ] `SKILL.md` / `CONSTITUTION.md` / `CHANGELOG.md` 三个文件的版本号一致（升版本时最容易漏 SKILL.md）

---

## 版本管理

- This constitution supersedes all prior design documents for this skill.
- Amendments require: (a) documented reason, (b) impact analysis on existing files, (c) commit with `docs: constitution amendment — <reason>`.
- Principle numbers 1-5 are immutable. Sub-sections can evolve.

---

*Last amended: 2026-12-29. Author: Director-Agent (Antigravity). v0.42.0（动态分镜预演 Animatic、Phase 8 拍片复盘与局部修复闭环、剪辑软件工程交接与品牌长期记忆档案）—— 升级分镜 HTML 导出器 `export_html.py`（v0.8.0）与 `script-storyboard.html`，内置零外部依赖离线 **Animatic 动态分镜预演播放器**（按镜时长自动轮播分镜图 + 同步中英双语字幕 + 声景/运镜 HUD + 倍速/循环/可选浏览器本地语音试听，花 0 元验收全片节奏）；正式落地 **Phase 8 拍片复盘与局部修复闭环**（新增 `references/media/repair-decision-matrix.md` 与确定性脚本 `scripts/take_review.py`，支持 `--init` 生成 `renders/take-log.csv` 及 `--diagnose` 按 14 类标准缺陷代码归类 `KEEP` / `TRIM_ONLY` 0 算力裁切 / `VIDEO_EDIT` / `REGEN_VIDEO` / `REGEN_FRAME`，严守不自动扣费红线）；升级 `scripts/export_handoff.py`（v0.3.0）新增三大 NLE/合成工程交接导出（`--format fcpxml` 导出 FCPXML v1.10 供 Final Cut Pro / DaVinci Resolve / Premiere 导入、`--format jianying` 导出微秒级剪映/CapCut 时间轴骨架、`--format hyperframes` 导出 HyperFrames 合成清单，并支持读取 `--take-log` 自动应用 `TRIM_ONLY` 裁切区间）；新增品牌长期资产库 `references/brand-kits/`（`_TEMPLATE.md` + 2 套实证品牌样板 `peach-oolong-tea` / `minimalist-tech-saas` + `build_index.py` v0.7.0 自动维护 9 份 INDEX + `kb_search.py` v0.4.0 `--domain brand-kits` + `lint_creative.py` v0.3.0 Suite 6 `BRAND-001/002` P0 禁用词/禁用视觉自动守门）；向后兼容增补 Schema `project.brand_kit_ref` 与 `post_production`，新增 `scripts/tests/test_v042_suite.py` 纳入 CI 门禁。继承 v0.41.0（案例库 2.0、导演风格 DNA 活体档案库、失败案例法医库与静态交互选片台）—— 新建导演风格 DNA 档案库 `references/directors/`（`_TEMPLATE.md` + 自动索引 `INDEX.md` + 首批 16 份商业/大师/东方/超现实导演与流派档案，含 `wes-anderson` / `denis-villeneuve` / `wong-kar-wai` / `apple-marcom` / `wieden-kennedy` / `luxury-maison` / `oriental-neo-craft` 等），支持「去导演名物理光学转译」、`director_notes.style_dna` 按角色权重混血调制、以及通过 `muse-deconstruct` 拉片与实拍复盘持续增量扩容；升级案例库至 2.0（44 个案例：全量 38 存量案例补齐诚实 `evidence_tier` [T1/T2/T3] + `ai_replicability` [1–5] + `director_dna_ref` 双向引用，并新增 6 个高价值商业/美学标杆 `PEACH-OOLONG` / `GD-SLIPPER` [T1 实证] / `PRADA-CASTELLO` / `APPLE-THREE-MINUTES` / `LINEAR-LAUNCH` / `WESTLAKE-CELADON`，全覆盖 7 大场景模板）；新建失败案例法医库 `references/cases/anti-cases/`（首批 6 例 `ANTI-001`–`ANTI-006` 真实翻车 Before/After 解剖 + 自动索引）；升级 `build_index.py`（v0.6.0，双向引用完整性校验与 8 份 INDEX 自动维护）、`kb_search.py`（v0.3.0，新增 `--domain directors|anti-cases` 与 `--director <id> --role <role>` 按角色切片省 70%+ 上下文）、`lint_creative.py`（v0.2.0，新增 `DNA-001` 禁写导演名与 `DNA-002` 违背绑定 DNA 禁拍运镜规则）与 `inventory.py`（v0.5.0）；上线零外部依赖静态交互选片台生成器 `scripts/build_gallery.py` → `docs/gallery/index.html`（支持实时筛选、选片篮混血权重调节与一键复制开拍指令/Reference Brief JSON），并纳入 CI 质量门与 `scripts/tests/test_v041_suite.py` 单测。继承 v0.40.0（剧组专业化升级、四席评审多智能体协同、电影技法原子库、零 LLM 反 AI 味检查与混合模式子技能生态）—— 扩充虚拟剧组至 8 角色（新增 `references/roles/continuity-supervisor.md` 场记/连续性总监与 `references/roles/editor.md` 剪辑节奏指导；强化 `director.md` 制片可行性预审、表演调度与人/Agent 双层审批、`dp.md` 轴线/运镜诊断链接、`vfx.md` 剪辑边界）；落地商业广告与品牌美学短片四席多智能体评审协议 `references/pipelines/review-council.md`（品牌导演/DP 调度/连贯性物理/反套路四席，支持并行 subagent、单会话分步与 Fast-Track 三档运行模式与 P0/P1/P2 否决仲裁）；新增 3 套商业/美学新场景模板（`city-culture.md` 城市文旅非遗 / `narrative-short.md` 叙事短片微电影 / `saas-launch.md` SaaS 与 AI 发布会）并在 `SKILL.md` 注册全部 8 类路由；新建电影技法原子库 `references/craft/`（3 份深度指南 `framing-and-axis.md`/`camera-motion-diagnostics.md`/`performance-blocking.md` + `shot-recipes.csv` 60 条分镜配方 + `lighting-recipes.csv` 25 条布光配方 + `look-recipes.csv` 30 条调色光学配方 + `hook-beat-blueprints.yaml` 12 条商业钩子与 4 条节奏骨架，共 131 条结构化配方全部接入 `scripts/kb_search.py` v0.2.0 `--domain craft` 与 `--ai-min` 过滤）；新增商业反 AI 味规范 `references/meta/anti-slop-rubric.md` 与纯标准库确定性检查器 `scripts/lint_creative.py`（COPY/VIS/DYN/GOV 14 条规则，支持 `--strict` 与 `--json`）；落地混合模式独立子技能生态 `skills/`（`muse-deconstruct`/`muse-storyboard-dp`/`muse-continuity`/`muse-review-council`/`muse-compiler` 共 5 个薄封装子技能，零正文复制、每个 ≤3,000 字符）；向后兼容扩展 `project-state.json`、`metadata/fields.yaml`、`build_index.py`（v0.5.0 自动维护 `skills/INDEX.md` 与 `references/craft/INDEX.md`）与 `inventory.py`（v0.4.0）。继承 v0.39.0（知识库检索底座、受控技法本体与实战避坑胶囊）—— 新建 `metadata/taxonomy.yaml` 受控技法词表（92 条六角色规范技法 × 全量历史别名映射）并完成 38 案例 frontmatter 规范化，`build_index.py`（v0.4.0）校验告警从 180 条归零、`cases/INDEX.md` 从 1,025 行精简至 288 行、孤儿技法率从 94.7% 降至 0%；新增零依赖本地检索引擎 `scripts/kb_search.py`（Python 标准库 SQLite FTS5 + CJK 双字切分 BM25，支持案例/胶囊/词表多维检索与按角色切片提取，单次读取省 80–95% 上下文）；新增实战避坑经验胶囊库 `references/capsules/`（首批 8 条经《桃韵奇境》等真实出片验证的拓扑/参考图隔离/Flow·Seedream 硬规则 + 自动索引 `capsules/INDEX.md`）；全面清理代际漂移文档（`character-consistency.md` / `tool-matrix.md` / `image-gen-guide.md` / `sound-designer.md` 混音配比 / `default.md` / `art-director.md`）与 4 案例本机路径残留；新增 `scripts/tests/test_kb_search.py`（11 项零外网单测，含 `SKILL.md ≤3000` 字符守卫）纳入 CI 门禁。继承 v0.38.0（下游执行通道正交解耦、生态治理与控制台多路由升级）—— 将「模型方言（`references/compilers/`）」与「执行网关/通道（`references/providers/` + 可选外置执行器 `adapters/`）」彻底解耦，坚守官方直连默认一等公民与 Skill 本体零自动联网扣费宪法红线；新增 `CONTRIBUTING.md`、`docs/ADAPTER_SPEC.md`、`docs/PROVIDER_QA_BENCHMARK.md` 与 `.github/PULL_REQUEST_TEMPLATE/provider-adapter.md`；`build_index.py`（v0.3.0）扩展校验与自动生成 `references/providers/INDEX.md`（强制未实测禁止标 `sponsored`/`console_visible` 及赞助席位 ≤3 上限）；`adapters/runner.py` 默认 `--dry-run`、支持幂等 `render-manifest.json` 断点续传与 `ffprobe` 核验；交付控制台（`export_html.py` v0.7.0 + `script-compilation.html`）新增零依赖执行通道切换栏（官方直连 / 已实测通道 / 自定义 Endpoint + Remote MCP 一键配置与 Agent 批跑指令）与 `--no-sponsor-routes` 开关；`SKILL.md` 精简回 ≤3,000 字符宪法预算内；CI 质量门新增适配器合约与静态安全扫描。继承 v0.37.0（多模型·多载体下游编译架构）—— Phase 7.5 升级为「通用语义 IR × 模型方言适配器（`references/compilers/`）× 交付载体发射器（`references/channels/`）」三层正交架构；Schema / fields.yaml 向后兼容解耦；首批落地 7 套适配器（Seedance 2.0/2.5 · Sand.ai MAGI-2 · 可灵 Kling · 阿里通义万相 Wan · MiniMax 海螺 · Google Flow/Veo 3.1 双轨 · WorkBuddy 通用执行 Agent）+ 3 大载体（API/CLI 工程包 · Web 工作台操作卡 · 通用 Agent 一键复制任务书）；新增确定性干跑校验 `validate_compilation.py` + 交接包发射器 `export_handoff.py`；`export_html.py` 升级为带一键复制、动态本机绝对路径与本地进度勾选的交互式交付控制台；`build_index.py` 扩展自动维护 `compilers/INDEX.md`。继承 v0.36.7（README 版式：实测成片前置）—— 实测成片节移至项目实测之前（双 README 节序互换）。继承 v0.36.6（实测成片上架）—— docs/preview/…/renders（MP4 原片 ×3）+ docs/images（成片 GIF ×3）+ README「实测成片」节 + .gitignore mp4 例外。继承 v0.36.5（拉片表上架）—— docs/preview/…/reference 预览包（shotlist_v1.html + 80 帧）+ README 06 升级为可点击完整页。继承 v0.36.4（项目实测画廊 + Pages 在线预览）—— docs/images 6 张实拍截图（单列画廊）+ docs/preview/guangdong-slipper 自包含预览包（分镜 / 编译预览 / 文学剧本 + 24 帧）+ .nojekyll + 目录树登记。继承 v0.36.3（仓库质量门·CI）—— .github/workflows/quality-gate.yml（语法 / 索引 / 契约三查）+ 目录树登记。继承 v0.36.2（仓库门面·README 双语）—— README 全量重写（38 案例 / 8+1 阶段 / 通用 Agent Skills 定位）+ README.en.md + MIT LICENSE + 仓库描述更新。继承 v0.36.1（债务清偿 D2·字幕软检查）—— validate_state 新增 check_subtitle_bindings（Phase 7 悬挂/未绑定，非阻塞——B-3 缓解第三腿补齐）。继承 v0.36.0（债务清偿 D1·示例枚举）—— storyboard[].layout enum additive 扩展（extreme-wide / extreme-close-up / medium-close-up，按示例实测值；生成门禁仅依赖 wide / establishing）。继承 v0.35.1（F3.1·音频适配回填）—— MiniMax Music 3.0（`music-3.0` 端点 / 参数 / 输出 + 2026-08-20 可用性公告与替代路径）与配音（火山 DoubaoVoice `seed-audio-1.0`）按官方文档回填 `audio-gen-routing.md`；下游工具表更新。继承 v0.35.0（批次 F3）audio-gen-routing + audio_gen + sound.narration + Phase 5/7.5 接入 + 声音命名修正 + v0.34.0（批次 F2）字幕解耦层 + v0.33.0（批次 F1）资产化 + v0.32.1（批次 E）债务清偿 + v0.32.0（批次 D）生图路由与适配 + 参考图注入 + 生图产物入编译链 + v0.31.0 参考图引用链 + 编译确认 + 模型选择前置 + v0.30.4 Schema 还债收尾 + v0.30.3 封面集成 + v0.30.2 导出顺序 + v0.30.1 确认门禁 + Phase 8 预留。*
