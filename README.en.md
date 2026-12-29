[简体中文](README.md) ｜ **English**

# Muse Video — Virtual Film-Crew Engine for Video Creation

Everything a video needs before it shoots: script, storyboard, art direction, and prompts — compiled into model-ready call instructions and an interactive one-click-copy delivery console for downstream video models. **44 graded benchmark cases × 16 Director Style DNA profiles (with multi-style mixing) × 131 cinema craft recipes × 14 failure postmortems & pitfall guides × an 8-role crew × a 4-seat Review Council**, usable either as an end-to-end master skill or via 5 standalone sub-skills.

> Virtual film-crew engine for video creation — idea → script, storyboard, multi-director Style DNA mixing, continuity & 4-seat review council → zero-cost Animatic preview, multi-model interactive console & NLE handoffs. 44 graded cases × 16 Director DNAs × 131 craft recipes × 14 pitfall guides × 8-role crew.
>
> Status: under development ｜ Universal Agent Skill (works with Antigravity, Claude Code, Hermes, and any skills-capable AI agent)

🎨 **[Open Interactive Muse Inspiration Gallery (Mix Director DNAs / Cases / Craft Recipes → Export Brief) →](https://luojiangyong.com/muse-video-skill/docs/gallery/index.html)** &nbsp;｜&nbsp; 🎬 **[MP4 Cinema Showcase →](https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html)**

---

## What It Solves

| Pain point | How Muse Video handles it |
|------------|---------------------------|
| Great idea, but no professional storyboard skills | Hollywood-format script + 6/9-grid storyboard + **zero-cost offline Animatic preview** + tech breakdown + **FCPXML / Jianying / HyperFrames NLE exports** in one pass |
| You know the style you want but can't describe it | **44 graded cases + 16 Director Style DNAs (multi-style mixing) + 131 atomic craft recipes** — pick visually in the Inspiration Gallery and auto-translate to name-drop-free physical optics |
| AI scripts sound clichéd and renders keep glitching | **Zero-LLM deterministic linter (`lint_creative.py`, 18 rules) + 4-seat Review Council + 14 real failure postmortems & pitfall guides** catch AI slop, 2D drift, track dead-ends, and axis jumps before spending a credit |
| A beautiful treatment a model still can't run | Phase 7.5 Multi-Model Compiler (IR × 7 model adapters × 3 delivery channels) + **Phase 8 Repair Matrix (`take_review.py`)** routes takes across zero-cost trim, local edit, or targeted regen |
| Reference images clash and brand style drifts across campaigns | Reference-image chain + asset registry + **cross-campaign `brand-kits/`** (locked palettes, default DNA mix & forbidden taboos enforced by `BRAND-001/002`), paired with Nano Banana + Seedream 5.5 hybrid image gen |
| Large knowledge bases blow up Agent context | Built-in zero-dependency **SQLite FTS5/BM25 local search (`kb_search.py`)** with **role-scoped slicing** for cases & Director DNAs, saving **70%–95% context tokens** per call |

---

## How to Use

Talk directly to any Agent Skills-capable AI (or pick DNAs / Cases / Brand Kits in the Apple-aesthetic **[Inspiration Gallery](https://luojiangyong.com/muse-video-skill/docs/gallery/index.html)** and paste the one-click brief):

```
Plan a 45s modern tea-brand commercial mixing 70% Wes Anderson framing & color × 30% Apple pacing, bound to the peach-oolong-tea brand kit, with 4-seat review, Animatic preview, and a Google Flow runbook
```

```
Develop a sci-fi short storyboard inspired by Blade Runner 2049 monumentality, filtering cinema shot & lighting recipes with AI feasibility ≥ 4/5
```

```
[Modular direct entry] Run muse-review-council on my existing storyboard project-state.json for anti-slop & continuity audit, then export FCPXML and Jianying timeline skeletons
```

The agent queries local FTS5 knowledge → injects role-sliced DNA/techniques → runs the full pipeline or standalone sub-skill → exports the Animatic storyboard, interactive delivery console, and NLE handoff packs.

---

## What You Get

| Component | Content |
|-----------|---------|
| Script | Scenes / dialogue / action / camera language (literary-script HTML export, industry Courier format) |
| Storyboard | 6/9-grid panels with an embedded **▶ Zero-Cost Offline Animatic Player** (per-shot duration playback + synced subtitles + sound/camera HUD + optional local TTS preview), bidirectionally synced with the delivery console |
| Art direction | Color palette (hex + causal notes) + style refs + scene composition + character/product anchor assets |
| Prompts | Per-panel image prompts (Seedream 5.5 / Nano Banana ready) and full-film video prompt material |
| Subtitles | Text (zh / en / bilingual) × font family × position — decoupled from visual prompts, compiled to burn-in specs |
| Audio route | Route selection + generation briefs for music / voice / SFX (decoupled — no generation performed) |
| Delivery console & NLE handoffs | Phase 7.5 interactive HTML console (API / WorkBuddy / Google Flow) + Phase 8 take review (`take_review.py`) + NLE engineering exports (**FCPXML v1.10**, **Jianying/CapCut timeline JSON**, **HyperFrames manifest**) |

Full v0.42.0 examples in [`assets/examples/`](assets/examples/) — a sci-fi short and a studio ad, complete with **Animatic storyboards, 3-tab delivery consoles, Excel sheets, Phase 8 take logs, and FCPXML / Jianying / HyperFrames NLE handoffs**. For real-project walkthroughs and live interactive previews, see "Rendered Shots" and "Project Showcase" below.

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

Muse Video stays **non-exclusive and vendor-neutral** — the delivery console defaults to **Official Direct**, while supporting one-click switching to QA-verified aggregators/relays or custom endpoints:

| Route | Positioning & Key Strengths | Integration & Typical Options |
|---|---|---|
| **Official Direct** *(Default)* | Production polish & enterprise compliance; zero middle hop, full native flags | Native Key / CLI / Web: Volcengine Ark, DashScope, Kling, Sand.ai, Google Flow, MiniMax |
| **Unified API / Remote MCP** | Single-key multi-model prototyping & Agent calls; instant cross-model A/B | Single key or `mcpServers`: [QA-verified](docs/PROVIDER_QA_BENCHMARK.md) aggregators ([see Ecosystem](#ecosystem--sponsors)) |
| **AI Video Compute Relay** | Cost-sensitive storyboard drafts & batch tests; unified async REST pricing | OpenAI / async video protocol: [QA-verified](docs/PROVIDER_QA_BENCHMARK.md) relays ([see Ecosystem](#ecosystem--sponsors)) |
| **Custom Gateway** *(Built-in)* | Self-hosted proxies, private gateways, or any compatible endpoint (`--dry-run` default) | `MUSE_BASE_URL` + `MUSE_API_KEY`: built-in [`custom_openai.py`](adapters/providers/custom_openai.py) |
| **Web / Desktop Agent / Local** | Visual timeline editing, desktop Agent batching, or zero cloud API spend | Runbook / task pack / local: Google Flow, WorkBuddy, ComfyUI + HyperFrames |

---

## Rendered Shots

> 🎬 **[Open Live MP4 Cinema & Interactive Deliverables Hub (4 × 1080p clips with stereo audio) →](https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html)**
> Silent GIF previews below — click any card to play the full MP4 with audio in the GitHub Pages cinema, or use the direct MP4 links.

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#peach-s1-p2">
        <img src="docs/images/renders-04-peach-s1-p2.gif" alt="Peach Oolong S1 Shot 2 low-angle tracking" width="100%">
      </a>
      <br>
      <b>🆕 Peach Oolong · S1 Shot 2 — Low-Angle Peach Chase</b> (Google Flow 1080p Stereo)<br>
      <sub>Nano Banana 3-view anchor + Seedream 5.5 frame → Flow upscale · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#peach-s1-p2">▶ Cinema</a> · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/renders/s1/shot_p2.mp4">MP4</a> · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/compilation-console-flow.html#shot-S02">Console #S02</a></sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#slipper-s1-p3">
        <img src="docs/images/renders-01-s1-p3.gif" alt="Guangdong Slipper S1 Shot 3 studio macro" width="100%">
      </a>
      <br>
      <b>Guangdong Slippers · S1 Shot 3 — Studio Macro</b> (Seedance 2.0)<br>
      <sub>Glass-like translucency under amber studio light · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#slipper-s1-p3">▶ Cinema</a> · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/renders/s1/shot_p3.mp4">MP4</a></sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#slipper-s2-p5">
        <img src="docs/images/renders-02-s2-p5.gif" alt="Guangdong Slipper S2 Shot 5 design reveal" width="100%">
      </a>
      <br>
      <b>Guangdong Slippers · S2 Shot 5 — Design Reveal</b> (Seedance 2.0 · Stereo)<br>
      <sub>Red / white / green concept sketches on a technical drawing · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#slipper-s2-p5">▶ Cinema</a> · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/renders/s2/shot_p5.mp4">MP4</a></sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#slipper-s3-p10">
        <img src="docs/images/renders-03-s3-p10.gif" alt="Guangdong Slipper S3 Shot 10 seaside macro" width="100%">
      </a>
      <br>
      <b>Guangdong Slippers · S3 Shot 10 — Seaside Macro</b> (Seedance 2.0 · Stereo)<br>
      <sub>Golden-hour backlight on sand texture · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#slipper-s3-p10">▶ Cinema</a> · <a href="https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/renders/s3/shot_p10.mp4">MP4</a></sub>
    </td>
  </tr>
</table>

---

## Project Showcase

### Case 1 · Multi-Model Delivery Console: *Peach Oolong Wonderland* (46s · 9 shots)

> **Hybrid Image Gen**: Nano Banana anchors & Chinese bottle label + Seedream 5.5 start frames → **Compiled**: Google Flow runbook + WorkBuddy handoff + synced 3×3 storyboard.
> 🔗 **Live Interactive**: [▶ Rendered S1·P2](https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#peach-s1-p2) ｜ [🚀 Delivery Console](https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/compilation-console-flow.html) ｜ [🖼 3×3 Storyboard](https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/storyboard.html) ｜ [📖 Literary Script](https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/script-literary.html)

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/storyboard.html">
        <img src="docs/images/peach-01-storyboard.jpg" alt="Peach Oolong 3x3 Storyboard" width="100%">
      </a>
      <br>
      <b>01 · 3×3 Storyboard (Synced with Console)</b><br>
      <sub>12-asset summary &amp; live render progress; every panel jumps straight to its console shot</sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/compilation-console-flow.html">
        <img src="docs/images/peach-02-console-flow-drawer.jpg" alt="Delivery Console Overview & Step 0 Drawer" width="100%">
      </a>
      <br>
      <b>02 · Delivery Console + Step 0 Asset Drawer</b><br>
      <sub>Live local-root path rewriter, 3-tier one-click copy bundles &amp; global anchor usage</sub>
    </td>
  </tr>
</table>

<details>
<summary>Expand remaining 3 console views (Flow Per-Shot Cards / API·CLI Details / WorkBuddy Handoff)</summary>

<table>
  <tr>
    <td width="33%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/compilation-console-flow.html">
        <img src="docs/images/peach-03-console-flow-cards.jpg" alt="Google Flow Per-Shot Cards" width="100%">
      </a>
      <br>
      <b>03 · Flow Per-Shot Cards (Tab 3)</b><br>
      <sub>Inline frame strip, Start Frame / Ingredients thumbs &amp; one-click copy prompts</sub>
    </td>
    <td width="33%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/compilation-console-flow.html">
        <img src="docs/images/peach-04-console-shots-api.jpg" alt="Per-Shot Details & API/CLI View" width="100%">
      </a>
      <br>
      <b>04 · Per-Shot &amp; API/CLI (Tab 1)</b><br>
      <sub>Collapsible shots, execution route switcher, slot badges &amp; synced completion checks</sub>
    </td>
    <td width="33%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/peach-oolong-wonderland/exports/compilation-console-flow.html">
        <img src="docs/images/peach-05-console-agent-handoff.jpg" alt="WorkBuddy Handoff Packs" width="100%">
      </a>
      <br>
      <b>05 · WorkBuddy Packs (Tab 2)</b><br>
      <sub>Scene-grouped Markdown task packs with local paths &amp; output naming contracts</sub>
    </td>
  </tr>
</table>

</details>

### Case 2 · Full 8+1 Pipeline & Seedance 2.0 Render: *Guangdong Slippers* (90s · 19 shots)

> End-to-end from 80-frame reference deconstruction (Phase 1) to Seedance 2.0 compilation and rendered MP4s.
> 🔗 **Live Interactive**: [▶ Rendered Clips (3)](https://luojiangyong.com/muse-video-skill/docs/preview/showcase.html#slipper-s1-p3) ｜ [🖼 19-Shot Storyboard](https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/storyboard.html) ｜ [🎞 80-Frame Shotlist](https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/reference/shotlist_v1.html) ｜ [⚡ Seedance Compile](https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/compilation-preview.html) ｜ [📖 Script](https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/script-literary.html)

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/storyboard.html">
        <img src="docs/images/gallery-01-storyboard-overview.jpg" alt="Storyboard overview" width="100%">
      </a>
      <br>
      <b>01 · 19-Shot 3×3 Storyboard</b><br>
      <sub>Frame / description / subtitles / camera / VFX / approval status per panel</sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/reference/shotlist_v1.html">
        <img src="docs/images/gallery-06-reference-deconstruction.jpg" alt="Reference deconstruction" width="100%">
      </a>
      <br>
      <b>02 · 80-Frame Reference Breakdown (Phase 1)</b><br>
      <sub>Shot-by-shot camera / lighting / pacing / sound / technique extraction</sub>
    </td>
  </tr>
</table>

<details>
<summary>Expand remaining 4 screenshots from this case (Mid-section / Seedance Preview / Script / Covers)</summary>

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/storyboard.html">
        <img src="docs/images/gallery-02-storyboard-panels.jpg" alt="Storyboard mid-section" width="100%">
      </a>
      <br>
      <b>03 · Storyboard Mid-Section</b> — <sub>Macro / character / street panels</sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/compilation-preview.html">
        <img src="docs/images/gallery-03-compilation-preview.jpg" alt="Seedance 2.0 Compilation Preview" width="100%">
      </a>
      <br>
      <b>04 · Seedance 2.0 Compile Preview</b> — <sub>6-part prompt / multimodal refs / arkcli &amp; cost</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://luojiangyong.com/muse-video-skill/docs/preview/guangdong-slipper/exports/script-literary.html">
        <img src="docs/images/gallery-04-script-literary.jpg" alt="Literary script" width="100%">
      </a>
      <br>
      <b>05 · Literary Script</b> — <sub>Industry Courier format: title page + scenes &amp; VO</sub>
    </td>
    <td width="50%" valign="top">
      <img src="docs/images/gallery-05-covers.jpg" alt="Covers" width="100%">
      <br>
      <b>06 · Dual Covers</b> — <sub>Vertical / horizontal covers generated by Seedream</sub>
    </td>
  </tr>
</table>

</details>

---

## Ecosystem & Sponsors

> **Neutrality & Verification Policy**: Muse Video is permanently **non-exclusive and vendor-neutral** — Official Direct routes (Volcengine Ark / Alibaba DashScope / Kling / Sand.ai / Google Flow, etc.) remain first-class defaults. Sponsorship slots are strictly capped at **2–3 partners**. Every third-party aggregator or compute relay **must pass the 5-case [Muse QA Benchmark](docs/PROVIDER_QA_BENCHMARK.md) (score ≥ 80/100 and 0 hard-veto violations)** before being listed in README or enabled in the delivery console, and may be delisted anytime on SLA or billing regression.

### QA-Verified Partner Routes (Sponsored)

<table>
<tr><th>Provider</th><th>Positioning &amp; Model Coverage</th><th>QA Benchmark</th><th>Community Perk &amp; Setup</th></tr>
<tr>
<td align="center"><a href="https://hiapi.ai/invite/muse-video?utm_source=github&utm_medium=sponsor&utm_campaign=muse-video&utm_content=readme_en"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/sponsors/hiapi-logo-dark.svg">
    <img src="docs/images/sponsors/hiapi-logo-light.svg" width="110" alt="HiAPI logo">
  </picture></a><br><sub>Sponsored</sub></td>
<td>Multimodal API: one key for Seedance 2.6/2.5, Kling 4.5, Veo 3.1, Wan 3.0, MiniMax H3, HappyWan, PixVerse V7 and Seedream 5.5</td>
<td>✅ <b>89 / 100</b> (<code>2026-12-25</code>)<br><sub>0 redlines · True 1080p watermark-free · 5/5 auto-refund</sub></td>
<td>200 free credits, plus 5% extra on first top-up (up to &#36;5) · <a href="references/providers/hiapi.md"><code>--provider hiapi</code></a></td>
</tr>
</table>

<a href="https://hiapi.ai/invite/muse-video?utm_source=github&utm_medium=sponsor&utm_campaign=muse-video&utm_content=readme_en"><img src="docs/images/sponsors/hiapi-banner-en.png" width="100%" alt="HiAPI"></a>

<details>
<summary>Expand full HiAPI overview, reference pricing &amp; Muse Video exclusive perk</summary>

<table>
<tr>
<td align="center" valign="middle" width="22%">
  <a href="https://hiapi.ai/invite/muse-video?utm_source=github&utm_medium=sponsor&utm_campaign=muse-video&utm_content=readme_en"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/sponsors/hiapi-logo-dark.svg">
    <img src="docs/images/sponsors/hiapi-logo-light.svg" width="150" alt="HiAPI logo">
  </picture></a><br>
  <a href="https://hiapi.ai/invite/muse-video?utm_source=github&utm_medium=sponsor&utm_campaign=muse-video&utm_content=readme_en"><b>HiAPI</b></a>
</td>
<td>
  <p><b>HiAPI | Storyboard locked? One key for frames, video and sound</b></p>
  <p>Your virtual crew has finished the storyboard. Now generate it without signing up and topping up with every vendor. HiAPI puts 150+ models behind one key, so you can run the same shot on several models and keep the best take:</p>
  <ul>
    <li><b>📝 Script &amp; storyboard</b>: Claude, GPT, Gemini, DeepSeek and other text models</li>
    <li><b>🎨 Frames &amp; characters</b>: Seedream 5.5 (from &#36;0.0156/image), Nano Banana 3 (from &#36;0.0286/image), GPT Image 2.6 (from &#36;0.017/image)</li>
    <li><b>⚡ Low-cost test shots</b>: Wan 3.0 (from &#36;0.025/s), HappyWan (from &#36;0.031/s), PixVerse V7 (from &#36;0.0355/s), MiniMax H3 Lite (from &#36;0.0358/s)</li>
    <li><b>🎬 Final shots</b>: Seedance 2.6 Flash (from &#36;0.0577/s), Kling 4.5 Preview (from &#36;0.0631/s), Veo 3.1 Lite (from &#36;0.06/s), Seedance 2.6 (from &#36;0.361/s, up to 4K)</li>
    <li><b>🎵 Music, SFX &amp; voice</b>: MiniMax Music 3 (&#36;0.0026/s), ElevenLabs sound effects (&#36;0.0029/s) and a range of voice models</li>
  </ul>
  <p><b>Pay as you go with no monthly fee. If a task fails, the reserved charge is refunded automatically.</b> The Muse Video adapter supports <a href="references/providers/hiapi.md"><code>--provider hiapi</code></a> for Seedream 5.5 frames and 45 video model IDs. It runs a free dry run by default; add <code>--execute</code> when you are ready.</p>
  <p>🎁 <b>Muse Video perk</b>: sign up through this link and get an <b>extra 5% on your first top-up</b> (up to &#36;5), on top of the <b>200 free credits</b> every new user receives and any current top-up offer.</p>
  <p><a href="https://hiapi.ai/invite/muse-video?utm_source=github&utm_medium=sponsor&utm_campaign=muse-video&utm_content=readme_en"><b>Try HiAPI →</b></a></p>
</td>
</tr>
</table>

</details>

- **Built-in Multi-Route Console & Runner**: The delivery console already supports live switching across *Official Direct*, *QA-verified routes*, and *Custom Compatible Endpoints + Remote MCP*, backed by the optional CLI runner [`adapters/runner.py`](adapters/README.md) (`--dry-run` by default, idempotent `--resume` manifest).
- **For Platform Partners**: See [`docs/ADAPTER_SPEC.md`](docs/ADAPTER_SPEC.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md) to submit a low-intrusion provider adapter PR.

---

## Pipeline

```
Idea from the user (or Inspiration Gallery one-click brief / direct modular entry via skills/*)
    │
    ├─ Routing tree → scene type (7 templates + custom), Brand Kit binding & multi-director Style DNA mixing
    ├─ Local FTS5 search (kb_search.py) → role-sliced 44 cases + 16 DNAs + 131 craft recipes + 14 pitfall guides (saves 70–95% context)
    ├─ Phase 1–7 pre-production & QA (8 roles → 18-rule zero-LLM linter → 4-seat Review Council → offline Animatic preview gate)
    ├─ Phase 7.5 multi-model compilation (7 dialects × 3 channels × multi-route interactive delivery console)
    └─ Phase 8 post-render loop (take_review.py repair matrix → FCPXML v1.10 / Jianying / HyperFrames NLE handoffs)
```

- **Eight-role virtual crew**: Director (with Line Producer feasibility pre-check) / Writer / DP / Art Director / VFX / Sound Designer / **Continuity Supervisor** / **Editor** — each role documented independently, loaded on demand
- **4-Seat Multi-Agent Review Council ([`review-council.md`](references/pipelines/review-council.md))**: Brand Director, DP Blocking, Continuity & Physics, and Anti-Slop Craft critics running in parallel or staged review alongside the 18-rule zero-LLM linter (`scripts/lint_creative.py`); all P0 blockers must clear before Phase 7
- **Hybrid Standalone Sub-Skills ([`skills/INDEX.md`](skills/INDEX.md))**: Alongside the end-to-end `SKILL.md` conductor, 5 thin standalone sub-skills (`muse-deconstruct`, `muse-storyboard-dp`, `muse-continuity`, `muse-review-council`, `muse-compiler`) share the same single source of truth with zero prose duplication
- **Two pipelines**: Default (Phase 1–8 end-to-end lifecycle: pre-production → Animatic preview → multi-model console → take review & NLE handoff) / Fast-Track (merged phases for simple requests)
- **Seven scene templates**: Studio Ad / Product Demo / Logo Animation / Sci-Fi / **City & Cultural Heritage** / **Narrative Short** / **SaaS & AI Launch** — extensible

**Not doing**: video rendering/compositing or automatic paid generation — this Skill delivers treatments, Animatic previews, call instructions, repair triage, and NLE handoff packs; actual generation and final editing belong to downstream tools (Seedance / MAGI-2 / Kling / Alibaba Wan / MiniMax / Google Flow·Veo / WorkBuddy / Final Cut Pro / DaVinci Resolve / CapCut / HyperFrames / ComfyUI, etc.).

---

## Gates / Confirmation Points

| Trigger | Your call | Default |
|---------|-----------|---------|
| Phase 3.5 style proof & asset gate | Approve palette/style direction and key character/product anchor generation scope | Candidate list first; skipped if no image_gen |
| Phase 6 QA, topology & Review Council | Whether to generate storyboard frames; run `lint_creative.py` + topology pre-flight + 4-seat review | All P0 blockers must clear before Phase 7 |
| Phase 7 HTML storyboard + Animatic | **The single final lock gate** — click "▶ Animatic" for zero-cost pacing & subtitle review, then lock | Review, then confirm |
| Phase 7.5 compilation console | Pick model, delivery channel & route → `validate_compilation.py` dry-run → interactive console confirmation | Interactive HTML console + handoff packs |
| Phase 8 take review & NLE handoff | Log takes in `renders/take-log.csv` → `take_review.py --diagnose` → export NLE timelines | Actionable repair plan + FCPXML / Jianying / HyperFrames |

---

## Case Library 2.0, Director Style DNA & Pitfall Guides

<a href="https://luojiangyong.com/muse-video-skill/docs/gallery/index.html">
  <img src="docs/images/gallery-inspiration-hub.jpg" alt="Muse Video Apple-Aesthetic Interactive Inspiration Gallery" width="100%">
</a>

<sub>🎨 <b>Click image to open the live Interactive Inspiration Gallery</b> (Apple minimal aesthetic with optional Space Black mode — mix Brand Kit + multi-director Style DNAs + benchmark cases + cinema craft recipes, and copy a ready-to-run launch brief or Reference Brief JSON in one click)</sub>

- **44 Graded Benchmark Cases (`T1_frame_verified` / `T2_video_analyzed` / `T3_secondary_research`)** covering all 7 scene templates with AI replicability scores (1–5★) and six controlled role-oriented technique indexes:

| Type | Count | Examples |
|------|-------|----------|
| Commercial | 31 | *Peach Oolong* (T1) / *Guangdong Slippers* (T1) / Prada *Castello Cavalcanti* / *Three Minutes* / Linear Launch / Apple 1984 / Guinness Surfer |
| Film | 4 | Blade Runner 2049 / In the Mood for Love / The Wandering Earth / Pacific Rim |
| Logo animation | 3 | NIO 10th Anniversary / Apple Event collection / Pixar Luxo Jr. |
| Short film | 2 | ACHROMA / Cosmos Laundromat |
| Others | 4 | Piper (animation) / Koyaanisqatsi (documentary) / Machine Hallucination (experimental) / The One Moment (music video) |

- **16 Living Director Style DNA Profiles ([`references/directors/INDEX.md`](references/directors/INDEX.md))**: Commercial houses (`apple-marcom`, `wieden-kennedy`, `luxury-maison`, `spike-jonze`, `jonathan-glazer`), signature auteurs (`wes-anderson`, `denis-villeneuve`, `wong-kar-wai`, `david-fincher`, `christopher-nolan`, `ridley-scott`), oriental aesthetics (`zhang-yimou`, `hou-hsiao-hsien`, `oriental-neo-craft`), and surreal motion (`makoto-shinkai`, `satoshi-kon`) — featuring role-scoped slicing, name-drop-free optical prompt translation, cross-role Style DNA mixing (`director_notes.style_dna`), and continuous evolution via `muse-deconstruct`.
- **14 Failure Postmortems & Pitfall Guides ([`references/cases/anti-cases/INDEX.md`](references/cases/anti-cases/INDEX.md) · [`references/capsules/INDEX.md`](references/capsules/INDEX.md))**: 6 real AI production Before/After failure breakdowns + 8 battle-tested pitfall capsules wired directly into the zero-LLM linter.
- **Cross-Campaign Brand Kits ([`references/brand-kits/INDEX.md`](references/brand-kits/INDEX.md))**: Persistent brand archives locking 60-30-10 palettes, default Director DNA mixes, logo/packaging guards, and forbidden copy/visual taboos (seeded with `peach-oolong-tea` and `minimalist-tech-saas`), enforced automatically by `BRAND-001/002`.

> 🎨 **[Open Interactive Inspiration Gallery (Apple-aesthetic offline selector — mix Brand Kit + Director DNAs + Cases + Craft → one-click launch brief) →](https://luojiangyong.com/muse-video-skill/docs/gallery/index.html)**
>
> Cases → [`references/cases/INDEX.md`](references/cases/INDEX.md) ｜ Director DNA → [`references/directors/INDEX.md`](references/directors/INDEX.md) ｜ Brand Kits → [`references/brand-kits/INDEX.md`](references/brand-kits/INDEX.md) ｜ Cinema Craft (131) → [`references/craft/INDEX.md`](references/craft/INDEX.md) ｜ Failure Postmortems → [`references/cases/anti-cases/INDEX.md`](references/cases/anti-cases/INDEX.md) ｜ Pitfall Capsules → [`references/capsules/INDEX.md`](references/capsules/INDEX.md)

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
├── docs/                       ← Showcase gallery + Pages previews + Interactive Inspiration Gallery (`docs/gallery/`) + ADAPTER_SPEC
├── references/                 ← Domain knowledge (loaded on demand)
│   ├── directors/              ← 16 living Director Style DNA profiles + auto-index (role-sliceable & blendable)
│   ├── brand-kits/             ← Cross-campaign Brand Kits + auto-index (locked palette, default DNA, forbidden guardrails)
│   ├── cases/                  ← 44 graded benchmark cases (T1/T2/T3 + AI replicability + DNA refs) + anti-cases/ pitfall guides
│   ├── craft/                  ← Cinema craft atomic library (60 shot + 25 lighting + 30 look + 12 hooks + 4 beats + 3 guides)
│   ├── capsules/               ← 8 verified production pitfall capsules + auto-index (topology, ref-isolation, Flow/Seedream)
│   ├── compilers/              ← 7 video model dialect adapters + auto-index (Seedance/MAGI-2/Kling/Wan/MiniMax/Flow·Veo/Agent)
│   ├── channels/               ← 3 orthogonal delivery channel specs (api_bundle / studio_runbook / agent_handoff)
│   ├── providers/              ← Execution provider declarations (official / custom-openai / verified partners + auto-index)
│   ├── roles/                  ← 8 role documents (incl. Continuity Supervisor & Editor)
│   ├── scenes/                 ← 7 scene templates (incl. city-culture / narrative-short / saas-launch) + template
│   ├── pipelines/              ← 3 pipeline protocols (default / fast-track / 4-seat review-council)
│   └── media/ · meta/ · *.md   ← Image-gen routing / Phase 8 repair matrix / anti-slop rubric / checklists / compiler hub
├── skills/                     ← Hybrid Mode 5 standalone sub-skills (deconstruct / storyboard-dp / continuity / council / compiler)
├── scripts/                    ← 15 deterministic scripts (FTS5 / linter / Animatic / FCPXML·Jianying·HF / take_review / gallery)
├── adapters/                   ← Optional external CLI runner (--dry-run default, idempotent resume + contract tests; never auto-called by Skill)
├── assets/
│   ├── schemas/                ← Project State JSON Schema (the only interface between roles)
│   ├── templates/              ← Script / storyboard / export templates (4 export formats)
│   └── examples/               ← 2 complete example projects (with exports)
└── metadata/                   ← taxonomy.yaml (92 canonical techniques) / fields.yaml / phase_gates.yaml / CHANGELOG
```

---

## Install

This Skill uses the universal Agent Skills format (`SKILL.md`) — any skills-capable AI agent can load it.

**Option 1 · Clone (always latest; symlink/Junction to keep repo as single source of truth):**

```bash
git clone https://github.com/LuoJiangYong/muse-video-skill.git
# 1) End-to-end master skill (recommended): link repo root into your agent's skills directory:
#   Antigravity  → ~/.gemini/config/skills/muse-video/
#   Claude Code  → ~/.claude/skills/muse-video/
#   Hermes Agent → ~/.hermes/skills/creative/muse-video/
#
# 2) Hybrid standalone sub-skills (optional): link any skills/muse-<name>/ individually for direct modular entry (see skills/INDEX.md)
```

**Option 2 · Hermes Skills Hub:**

```bash
hermes skills install muse-video-skill
```

---

## Development Checks

```bash
python scripts/build_index.py --check --deps   # all 9 INDEX files (44 cases / 16 DNAs / brand-kits / 6 anti-cases / 131 craft / 5 sub-skills) & dead-link check
python scripts/build_gallery.py --check        # offline interactive Inspiration Gallery (docs/gallery/index.html) check
python scripts/kb_search.py --domain directors "symmetry pastel"               # search Director Style DNA profiles
python scripts/kb_search.py --director wes-anderson --role dp                  # role-scoped Director DNA slice (saves 70%+ context)
python scripts/kb_search.py --domain brand-kits "tea"                          # search cross-campaign Brand Kits
python scripts/kb_search.py --domain craft --sub shot "backlight" --ai-min 4   # search AI-feasible cinema shot recipes
python scripts/lint_creative.py --input <project-state.json>                   # zero-LLM anti-slop, physics, DNA & Brand Kit linter
python scripts/take_review.py --init --input <project-state.json>              # Phase 8 initialize renders/take-log.csv
python scripts/export_handoff.py --input <project-state.json> --out-dir exports/ --format nle  # export FCPXML / Jianying / HyperFrames
python scripts/inventory.py --json             # file-level inventory (grouped by role)
python scripts/validate_state.py --input <project-state.json> --phase 7        # phase-gate validation
python scripts/validate_compilation.py --input <project-state.json>            # Phase 7.5 dry-run validation
python -m unittest discover -s scripts/tests -v                                # full unit tests (v0.39–v0.42)
python -m unittest discover -s adapters/tests -v                               # adapter contract & security tests (mocked)
python -m compileall -q scripts adapters                                       # all scripts & adapters compile
```

---

## Credits & Sources

Cases cite their works and creators; technique breakdowns are for study and research. Trademarks, footage and music remain the property of their respective owners.

---

## License

[MIT](LICENSE) © 2026 Jiang Yong Luo

---

## Version

[v0.42.0](metadata/CHANGELOG.md) — Zero-Cost Animatic Preview, Phase 8 Take-Review & Repair Loop, NLE Engineering Handoffs (FCPXML v1.10 / Jianying / HyperFrames) & Long-Term Brand Kits (`export_html.py` v0.8.0 Animatic player + `take_review.py` & `repair-decision-matrix.md` + `export_handoff.py` v0.3.0 `--format nle` + `references/brand-kits/` & `BRAND-001/002` P0 guardrails); 44 graded cases × 16 Director DNAs × 131 craft recipes × 8-role Review Council × 5 hybrid sub-skills.
