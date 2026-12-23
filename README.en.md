[简体中文](README.md) ｜ **English**

# Muse Video — Virtual Film-Crew Engine for Video Creation

Everything a video needs before it shoots: script, storyboard, art direction, and prompts — compiled into model-ready call instructions and an interactive one-click-copy delivery console for downstream video models. A 38-case technique library × a six-role crew, as your virtual film crew.

> Virtual film-crew engine for video creation — idea → script, storyboard, art direction, prompts → multi-model interactive delivery console & copy-paste execution packs. 38-case technique library × six-role crew × end-to-end review gates.
> Status: under development ｜ Universal Agent Skill (works with Antigravity, Claude Code, Hermes, and any skills-capable AI agent)

---

## What It Solves

| Pain point | How Muse Video handles it |
|------------|---------------------------|
| Great idea, but no professional storyboard skills | Hollywood-format script + 6/9-grid storyboard + interactive delivery console + tech breakdown — four export formats in one pass |
| You know the style you want but can't describe it | A 38-case technique library — saying "like Apple 1984" beats describing "dystopian blue-grey tones" |
| Endless revision rounds, and it still sprawls | An 8+1 phase pipeline — Director reviews ≤2 rounds per phase, every output traceable via `_meta` |
| A beautiful treatment a model still can't run | Phase 7.5 Multi-Model & Multi-Channel Compiler: orthogonal IR × 7 model adapters × 3 delivery channels (API/CLI, Google Flow Studio runbook, WorkBuddy copy-paste task packs), bidirectionally synced with the 3×3 storyboard |
| Reference images everywhere, mismatched | Reference-image chain + asset registry (characters / products / key shots / props) — cited by asset ID end-to-end with Nano Banana + Seedream 5.5 hybrid image gen and one-click path copying |

---

## How to Use

In any agent that supports Agent Skills, just talk to it:

```
Plan a product ad for me, in the style of Apple "Don't Blink"
```

```
Help me develop a storyboard for a sci-fi short — that Blade Runner sense of monumentality
```

```
Create a 45s aesthetic tea-brand commercial using Nano Banana + Seedream 5.5 for reference assets & frames, and compile a Google Flow Studio runbook
```

The agent matches case techniques → injects role prompts → runs the pipeline → exports the Creative Package and interactive delivery console.

---

## What You Get

| Component | Content |
|-----------|---------|
| Script | Scenes / dialogue / action / camera language (literary-script HTML export, industry Courier format) |
| Storyboard | 6/9-grid panels: description / camera / lighting / art direction / VFX / image prompts / asset counts & output paths — bidirectionally linked with the delivery console for live render-progress sync |
| Art direction | Color palette (hex + causal notes) + style refs + scene composition + character/product anchor assets |
| Prompts | Per-panel image prompts (Seedream 5.5 / Nano Banana ready) and full-film video prompt material |
| Subtitles | Text (zh / en / bilingual) × font family × position — decoupled from visual prompts, compiled to burn-in specs |
| Audio route | Route selection + generation briefs for music / voice / SFX (decoupled — no generation performed) |
| Delivery console & handoffs | Phase 7.5 three-layer compilation: zero-dependency interactive HTML console (Per-Shot & API / WorkBuddy Handoff / Google Flow Studio Runbook) with live local-root rewriting, three-tier one-click copying, and deterministic `validate_compilation.py` dry-run checks |

Full examples in [`assets/examples/`](assets/examples/) — a sci-fi short and a studio ad, both complete with HTML / Excel exports. For real-project walkthroughs and live interactive previews, see "Rendered Shots" and "Project Showcase" below.

---

## Multi-Model & Multi-Channel Matrix (Phase 7.5)

- **Hybrid Image-Gen Routing**: **Google Nano Banana** (crisp typography & watermark-free character/product anchors) × **Volcengine Seedream 5.5** (`doubao-seedream-5-5-261028`, multi-reference 16:9 batch start frames)
- **Downstream Video Adapters (7 Dialects × 3 Orthogonal Delivery Channels)**:

| Adapter / Target Model | Primary Channel | Key Compilation Capabilities | Status |
|---|---|---|---|
| **Seedance 2.0 / 2.5** (Volcengine Ark) | `api_bundle` (arkcli) | 6-part structured prompts + multimodal ref slots + token/cost estimation | ✅ Measured (2.0) / 📄 Doc-verified (2.5) |
| **Google Flow (Omni 1.2 Flash / Veo 3.1)** | `studio_runbook` + API dual-track | Step 0 bulk drag-to-library + Start-Frame vs Reference mutex guidance + 720p→1080p upscale + copyable paths | ✅ Measured (Flow Web) / 📄 Doc-verified (API) |
| **Sand.ai MAGI-2** | `api_bundle` (REST / Ark-compat) | Two-step asset upload (`/v1/assets`) + 4/8/16s discrete durations & native audio control | 📄 Doc-verified (API live-probed) |
| **Kling** (2.5 / 3.0 / Omni / 4.0) | `api_bundle` (REST JSON) | Multi-image subject refs + structured `camera_control` JSON parameters | 📄 Doc-verified |
| **Alibaba Wan** (2.6 / 2.7+) | `api_bundle` (DashScope) | Auto I2V/R2V sub-routing + `characterN` tokens + Multi-Shot narrative blocks | 📄 Doc-verified |
| **MiniMax Hailuo** | `api_bundle` (REST JSON) | 15 official `[Bracket]` camera moves + 1080P=6s guard + S2V routing | 📄 Doc-verified |
| **General Agents** (WorkBuddy / OpenClaw) | `agent_handoff` (scene packs) | Motion-first prompts + priority channel hints + real local paths & file naming contracts | ✅ Measured |

> Full compiler index & delivery channel specs → [`references/compilers/INDEX.md`](references/compilers/INDEX.md) ｜ Execution provider registry → [`references/providers/INDEX.md`](references/providers/INDEX.md)

### Execution Route Comparison: Official Direct vs Aggregators / Compute Relays

Muse Video stays **non-exclusive and vendor-neutral** — the delivery console defaults to **Official Direct**, while supporting one-click switching to QA-verified aggregators/relays or any custom compatible endpoint:

| Execution Route | Best For | Integration | Key Strengths | Typical Options |
|---|---|---|---|---|
| **Official Direct (Default First-Class)** | Production polish, enterprise compliance, existing cloud accounts | Native vendor API keys / CLI / Web | Zero middle hop, full native flags, direct SLA | Volcengine Ark (Seedance/Seedream), Alibaba DashScope (Wan), Kling, Sand.ai, Google Flow/Veo, MiniMax |
| **Unified API Aggregator / Remote MCP** | Multi-model prototyping with one key, direct Agent calls | Single API key or one-line `mcpServers` config | No multi-platform signups, instant model A/B | QA-verified aggregator partners ([see Ecosystem & Sponsors](#ecosystem--sponsors)) |
| **AI Video Compute / Compat Relay** | Cost-sensitive drafts, batch storyboard tests | OpenAI / unified async video protocol | Flexible tiered pricing, custom `BASE_URL` | QA-verified compute relay partners ([see Ecosystem & Sponsors](#ecosystem--sponsors)) |
| **Custom Compatible Gateway (Built-in OSS)** | Self-hosted proxies, private gateways, any other endpoint | `MUSE_BASE_URL` + `MUSE_API_KEY` | Built-in [`adapters/providers/custom_openai.py`](adapters/providers/custom_openai.py), `--dry-run` default | Any OpenAI/async-REST compatible gateway |
| **Web Studio / Desktop Agent / Local** | Visual timeline tuning or zero cloud API spend | Runbook cards / task packs / local workflow | No-code or fully local & private | Google Flow, WorkBuddy / OpenClaw, ComfyUI + HyperFrames |

---

## Rendered Shots

> GIF previews of three rendered shots from *Guangdong Slippers, Shot Like a Luxury Blockbuster* (Seedance 2.0, silent loops); click to watch the MP4 originals in your browser (S2 / S3 with stereo audio).

[![S1 · Shot 3 — studio macro](docs/images/renders-01-s1-p3.gif)](https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/renders/s1/shot_p3.mp4)

**S1 · Shot 3 — Studio macro** — glass-like translucency under amber studio light

[![S2 · Shot 5 — design reveal](docs/images/renders-02-s2-p5.gif)](https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/renders/s2/shot_p5.mp4)

**S2 · Shot 5 — Design reveal** — red / white / green concept sketches on a technical drawing

[![S3 · Shot 10 — seaside macro](docs/images/renders-03-s3-p10.gif)](https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/renders/s3/shot_p10.mp4)

**S3 · Shot 10 — Seaside macro** — golden-hour backlight on sand texture

---

## Project Showcase

### Case 1 · Next-Gen Multi-Model Delivery Console (v0.37.1): *Peach Oolong Wonderland*

> A 46-second 16:9 brand aesthetic commercial (9 shots): **Nano Banana** for watermark-free character turnarounds and crisp Chinese bottle labels + **Seedream 5.5** multi-reference injection for all nine 2560×1440 start frames → compiled into a **Google Flow (Veo 3.1) Studio Runbook + WorkBuddy Agent Handoff + bidirectionally synced 3×3 storyboard**. Click any screenshot below to open the live interactive HTML pages in your browser and test tab switching, one-click copy bundles, and cross-page progress sync.

[![Peach Oolong 3x3 Storyboard](docs/images/peach-01-storyboard.jpg)](https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/storyboard.html)

**01 · 3×3 Storyboard (Synced with Delivery Console)** — Global 12-asset count & live render-progress badge; each panel shows its frame, description, referenced asset count, output path, and direct jump link to the corresponding console shot

[![Delivery Console Overview & Step 0 Ingredients Drawer](docs/images/peach-02-console-flow-drawer.jpg)](https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/compilation-console-flow.html)

**02 · Delivery Console Overview & Step 0 Ingredients Drawer** — Live local-root rewriter, output root directory copy, one-click full-film master execution bundle & 12-asset path manifest, plus the 3 global anchor Ingredients with usage counts

[![Google Flow Per-Shot Runbook Cards](docs/images/peach-03-console-flow-cards.jpg)](https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/compilation-console-flow.html)

**03 · Google Flow Per-Shot Cards (Tab 3)** — Inline storyboard preview strip, full output path with copy buttons, Start Frame and per-Ingredient thumbnails with copyable local paths, plus one-click per-shot full pack & Prompt copy

[![Per-Shot Details & API/CLI Tab](docs/images/peach-04-console-shots-api.jpg)](https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/compilation-console-flow.html)

**04 · Per-Shot Details & API / CLI View (Tab 1)** — Collapsible 9-shot overview with synced completion checkboxes, asset-slot limit badges, intent/mode badges, jump links to storyboard panels, and quality-gate ratings

[![General Agent Handoff Pack WorkBuddy](docs/images/peach-05-console-agent-handoff.jpg)](https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/compilation-console-flow.html)

**05 · General Agent Handoff Packs (Tab 2 · WorkBuddy)** — Scene-grouped Markdown task packs with real local paths, reference priority order, and output naming contracts ready to paste straight into an execution agent

---

### Case 2 · Full 8+1 Pipeline & Seedance 2.0 End-to-End Render: *Guangdong Slippers, Shot Like a Luxury Blockbuster*

> A 90-second 19-shot studio ad: from reference-video deconstruction (Phase 1) to Seedance 2.0 compilation and rendered MP4s (see "Rendered Shots" above), all produced by this Skill. Click screenshots to open the full pages in your browser.

[![Storyboard overview](docs/images/gallery-01-storyboard-overview.jpg)](https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/storyboard.html)

**01 · Storyboard overview** — 19 shots on a 3×3 grid; every panel carries frame / description / subtitles / camera / VFX / approval status

[![Reference deconstruction](docs/images/gallery-06-reference-deconstruction.jpg)](https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/reference/shotlist_v1.html)

**02 · Reference deconstruction (Phase 1)** — Breakdown sheet: 80 frames annotated shot by shot (camera / lighting / movement / pacing / sound / subtitles / technique); techniques distilled into role prompts

<details>
<summary>Expand remaining 4 screenshots from this case (Storyboard mid-section / Seedance compilation preview / Literary script / Covers)</summary>

[![Storyboard mid-section](docs/images/gallery-02-storyboard-panels.jpg)](https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/storyboard.html)

**03 · Storyboard mid-section** — Macro / character / street scenes; frames and description layers continue

[![Compilation preview](docs/images/gallery-03-compilation-preview.jpg)](https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/compilation-preview.html)

**04 · Seedance 2.0 compilation preview (Phase 7.5)** — Six-part prompt / multimodal reference mapping (first frame · last frame · image_ref) / arkcli commands / cost estimate (19 shots, expandable per shot)

[![Literary script](docs/images/gallery-04-script-literary.jpg)](https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/script-literary.html)

**05 · Literary script** — Industry-standard Courier format: title page (logline + director's note) + scenes and voice-over

![Covers](docs/images/gallery-05-covers.jpg)

**06 · Covers** — Vertical / horizontal covers generated by Seedream

</details>

---

## Ecosystem & Sponsors

> **Neutrality & Verification Policy**: Muse Video is permanently **non-exclusive and vendor-neutral** — Official Direct routes (Volcengine Ark / Alibaba DashScope / Kling / Sand.ai / Google Flow, etc.) remain first-class defaults. Sponsorship slots are strictly capped at **2–3 partners**. Every third-party aggregator or compute relay **must pass the 5-case [Muse QA Benchmark](docs/PROVIDER_QA_BENCHMARK.md) (score ≥ 80/100 and 0 hard-veto violations)** before being listed in README or enabled in the delivery console, and may be delisted anytime on SLA or billing regression.

- **Current Slot Status**: Initial ecosystem partner routes are undergoing standardized [QA Benchmark](docs/PROVIDER_QA_BENCHMARK.md) verification (`ffprobe` fidelity audit, multi-image ref passthrough, and failure-refund accounting). Verified status and community test-credit perks will be published here upon passing.
- **Built-in Multi-Route Console & Runner**: The delivery console already supports live switching across *Official Direct*, *QA-verified routes*, and *Custom Compatible Endpoints + Remote MCP*, backed by the optional CLI runner [`adapters/runner.py`](adapters/README.md) (`--dry-run` by default, idempotent `--resume` manifest).
- **For Platform Partners**: See [`docs/ADAPTER_SPEC.md`](docs/ADAPTER_SPEC.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md) to submit a low-intrusion provider adapter PR.

---

## Pipeline

```
Idea from the user
    │
    ├─ Routing tree → scene type (4 templates + custom) & complexity
    ├─ Load matching case techniques → inject role prompts
    ├─ 8+1 phase pipeline (role output → Director review → next phase)
    └─ Export Creative Package + interactive delivery console → downstream tools
```

- **Six-role virtual crew**: Director / Writer / DP / Art Director / VFX / Sound Designer — each role documented independently, loaded on demand
- **Two pipelines**: Default (8 phases + 1 reserved, full creative process) / Fast-Track (merged phases for simple requests)
- **Four scene templates**: Studio Ad / Product Demo / Logo Animation / Sci-Fi — extensible

**Not doing**: video rendering/compositing or automatic paid generation — this Skill delivers treatments, call instructions, and copy-paste handoff packs; actual generation belongs to downstream tools (Seedance / MAGI-2 / Kling / Alibaba Wan / MiniMax / Google Flow·Veo / WorkBuddy / HyperFrames / ComfyUI, etc.).

---

## Gates / Confirmation Points

| Trigger | Your call | Default |
|---------|-----------|---------|
| Phase 3.5 style proof | Approve palette / style direction from generated images | Skipped if image_gen is unavailable |
| Phase 3.5 asset gate | Whether & which key assets (characters / products) to generate | Candidate list first, then ask |
| Phase 6 storyboard | Whether to generate storyboard images via image_gen | Explicitly asked |
| Phase 7 HTML storyboard | **The single final gate** — confirm to lock (four options + default) | Review, then confirm |
| Phase 7.5 compilation console | Pick model & delivery channel → `validate_compilation.py` dry-run → interactive console confirmation (synced with storyboard, 3-tier one-click copy) | Interactive HTML console + handoff packs |

---

## Case Library

38 benchmark cases with six role-oriented technique indexes (narrative / camera / color & art / VFX / sound / advertising):

| Type | Count | Examples |
|------|-------|----------|
| Commercial | 25 | Apple 1984 / Guinness Surfer / Honda Cog / Sony Balls |
| Film | 4 | Blade Runner 2049 / In the Mood for Love / The Wandering Earth / Pacific Rim |
| Logo animation | 3 | NIO 10th Anniversary / Apple Event collection / Pixar Luxo Jr. |
| Short film | 2 | ACHROMA / Cosmos Laundromat |
| Others | 4 | Piper (animation) / Koyaanisqatsi (documentary) / Machine Hallucination (experimental) / The One Moment (music video) |

> Full registry + technique cross-reference → [`references/cases/INDEX.md`](references/cases/INDEX.md)

---

## Repository Structure

```
muse-video-skill/
├── SKILL.md                    ← Routing hub (entry point)
├── CONSTITUTION.md             ← Design constitution (5 principles + data flow + forbidden patterns)
├── CONTRIBUTING.md             ← Contribution & provider adapter PR guidelines
├── README.md / README.en.md    ← Project page (Chinese / English)
├── LICENSE                     ← MIT
├── .github/                    ← CI quality gate (syntax / index / contracts / adapter security tests) + PR template
├── docs/                       ← Showcase gallery + Pages previews + ADAPTER_SPEC + QA Benchmark
├── references/                 ← Domain knowledge (loaded on demand)
│   ├── cases/                  ← 38 benchmark cases + index + frame assets
│   ├── compilers/              ← 7 video model dialect adapters + auto-index (Seedance/MAGI-2/Kling/Wan/MiniMax/Flow·Veo/Agent)
│   ├── channels/               ← 3 orthogonal delivery channel specs (api_bundle / studio_runbook / agent_handoff)
│   ├── providers/              ← Execution provider declarations (official / custom-openai / verified partners + auto-index)
│   ├── roles/                  ← 6 role documents
│   ├── scenes/                 ← 4 scene templates + template for new scenes
│   ├── pipelines/              ← 2 pipelines (default / fast-track)
│   └── media/ · meta/ · *.md   ← Image-gen routing (Seedream 5.5 / Nano Banana) / checklists / compiler hub
├── scripts/                    ← 11 deterministic scripts (index / validate / dry-run / handoff / synced console export)
├── adapters/                   ← Optional external CLI runner (--dry-run default, idempotent resume + contract tests; never auto-called by Skill)
├── assets/
│   ├── schemas/                ← Project State JSON Schema (the only interface between roles)
│   ├── templates/              ← Script / storyboard / export templates (4 export formats)
│   └── examples/               ← 2 complete example projects (with exports)
└── metadata/                   ← fields.yaml / phase_gates.yaml / CHANGELOG
```

---

## Install

This Skill uses the universal Agent Skills format (`SKILL.md`) — any skills-capable AI agent can load it.

**Option 1 · Clone (always latest; symlink/Junction to keep repo as single source of truth):**

```bash
git clone https://github.com/LuoJiangYong/muse-video-skill.git
# Drop or link it into your agent's skills directory, e.g.:
#   Antigravity  → ~/.gemini/config/skills/muse-video/
#   Claude Code  → ~/.claude/skills/muse-video/
#   Hermes Agent → ~/.hermes/skills/creative/muse-video/
```

**Option 2 · Hermes Skills Hub:**

```bash
hermes skills install muse-video-skill
```

---

## Development Checks

```bash
python scripts/build_index.py --check --deps   # cases + compilers + providers index & dead-link check (expect 0 errors)
python scripts/inventory.py --json             # file-level inventory (grouped by role)
python scripts/validate_state.py --input <project-state.json> --phase 7   # phase-gate validation
python scripts/validate_compilation.py --input <project-state.json>       # Phase 7.5 dry-run validation
python -m unittest discover -s adapters/tests -v                          # adapter contract & security tests (mocked)
python -m compileall -q scripts adapters                                  # all scripts & adapters compile
```

---

## Credits & Sources

Cases cite their works and creators; technique breakdowns are for study and research. Trademarks, footage and music remain the property of their respective owners.

---

## License

[MIT](LICENSE) © 2026 Jiang Yong Luo

---

## Version

[v0.38.0](metadata/CHANGELOG.md) — Orthogonal Execution Provider Layer & Ecosystem Governance (`references/providers/` declarative registry + optional opt-in `adapters/` runner with `--dry-run` default and idempotent resume + Delivery Console live route switcher for Official Direct / QA-verified partners / Custom Endpoints + Remote MCP one-click config + `ADAPTER_SPEC`, `PROVIDER_QA_BENCHMARK`, and `CONTRIBUTING`); 38-case library × six-role crew × 8+1 phase pipeline.
