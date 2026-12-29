#!/usr/bin/env python3
"""
Muse Video Skill — build_gallery.py
Deterministically compiles a zero-dependency, offline-safe Apple-aesthetic HTML
"Muse Inspiration Gallery (灵感选片台)" at docs/gallery/index.html from:
  - references/directors/*.md      (Director Style DNA profiles)
  - references/cases/*.md          (Case Library 2.0)
  - references/craft/*             (131 Atomic Cinema Craft Recipes)
  - references/brand-kits/*.md     (Cross-campaign Brand Kits)
  - references/cases/anti-cases/*  (Failure Experience Cases)
  - references/capsules/*          (Verified Pitfall Capsules)

Features:
  - Apple HIG luminous minimal aesthetic (frosted glass nav, macOS segmented control,
    crisp elevated cards, optional Space Black dark appearance toggle)
  - Instant Spotlight search + scene / tier / evidence / AI-replicability filters
  - Interactive Inspiration Basket (选片篮) with live Style DNA Blending weights & Brand Kit
  - One-click copy of both Human Launch Prompt and structured Muse Reference Brief JSON

Usage:
  python scripts/build_gallery.py
  python scripts/build_gallery.py --output docs/gallery/index.html
  python scripts/build_gallery.py --check
"""

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import build_index  # noqa: E402

VERSION = "0.3.0"


def _collect_gallery_data(skill_root: Path) -> dict:
    """Gather all structured knowledge domains into a single JSON payload."""
    cases_raw = build_index.load_all_cases(skill_root / "references" / "cases")
    valid_case_ids = {c.id for c in cases_raw}
    directors_raw, dir_errs = build_index.load_all_directors(
        skill_root / "references" / "directors", valid_case_ids=valid_case_ids
    )
    if dir_errs:
        raise ValueError(f"Director DNA errors: {dir_errs}")
    valid_dir_ids = {str(d["id"]) for d in directors_raw}
    brand_kits_raw, bk_errs = build_index.load_all_brand_kits(
        skill_root / "references" / "brand-kits", valid_dir_ids=valid_dir_ids
    )
    if bk_errs:
        raise ValueError(f"Brand Kit errors: {bk_errs}")
    anti_raw, anti_errs = build_index.load_all_anti_cases(
        skill_root / "references" / "cases" / "anti-cases"
    )
    if anti_errs:
        raise ValueError(f"Anti-case errors: {anti_errs}")
    capsules_raw, cap_errs = build_index.load_all_capsules(
        skill_root / "references" / "capsules"
    )
    if cap_errs:
        raise ValueError(f"Capsule errors: {cap_errs}")

    # Cases
    cases = []
    for c in cases_raw:
        flat_techs = []
        for _rk, tlist in (c.techniques or {}).items():
            for t in (tlist or []):
                ts = str(t).strip()
                if ts and ts != "—":
                    flat_techs.append(ts)
        cases.append({
            "id": c.id,
            "name": c.name,
            "type": c.type,
            "year": c.year,
            "director": c.director,
            "primary_scene": c.primary_scene,
            "secondary_scene": c.secondary_scene,
            "scenes": sorted(set((c.scene_relations.get("strong") or []) + (c.scene_relations.get("reference") or []))),
            "evidence_tier": c.evidence_tier or "T3_secondary_research",
            "ai_replicability": c.ai_replicability or 4,
            "director_dna_ref": c.director_dna_ref or "",
            "tags": c.tags[:6],
            "styles": c.styles[:6],
            "techniques": flat_techs[:8],
            "path": f"references/cases/{c.id}.md",
        })

    # Directors
    directors = []
    for d in directors_raw:
        directors.append({
            "id": str(d["id"]),
            "name": str(d["name"]),
            "en_name": str(d["en_name"]),
            "tier": str(d["tier"]),
            "tier_label": build_index.DIRECTOR_TIERS.get(str(d["tier"]), str(d["tier"])),
            "aliases": [str(a) for a in (d.get("aliases") or [])],
            "signature_cases": [str(x) for x in (d.get("signature_cases") or [])],
            "ai_replicability": int(d.get("ai_replicability") or 4),
            "best_scenes": [str(s) for s in (d.get("best_scenes") or [])],
            "avoid_scenes": [str(s) for s in (d.get("avoid_scenes") or [])],
            "craft_refs": [str(x) for x in (d.get("craft_refs") or [])],
            "forbidden_camera_moves": [str(x) for x in (d.get("forbidden_camera_moves") or [])],
            "safe_prompt_core": str(d.get("safe_prompt_core", "")),
            "evidence_status": str(d.get("evidence_status", "seed_curated")),
            "path": f"references/directors/{d['_file']}",
        })

    # Brand Kits
    brand_kits = []
    for b in brand_kits_raw:
        pal = b.get("palette") or {}
        swatches = [str(pal[k]) for k in ("primary", "secondary", "accent") if pal.get(k) and str(pal[k]).startswith("#")]
        vp = b.get("voice_profile") or {}
        brand_kits.append({
            "id": str(b["id"]),
            "brand_name": str(b["brand_name"]),
            "industry": str(b["industry"]),
            "default_scene": str(b["default_scene"]),
            "default_style_dna": b.get("default_style_dna") or [],
            "swatches": swatches,
            "voice_tone": str(vp.get("tone", "")),
            "forbidden_terms": [str(x) for x in (vp.get("forbidden_terms") or [])],
            "forbidden_visuals": [str(x) for x in (b.get("forbidden_visuals") or [])],
            "logo_guard": str(b.get("logo_guard", "")),
            "historical_campaigns": [str(x) for x in (b.get("historical_campaigns") or [])],
            "path": f"references/brand-kits/{b['_file']}",
        })

    # Craft recipes
    craft = []
    craft_dir = skill_root / "references" / "craft"
    for fname, sub in [
        ("shot-recipes.csv", "shot"),
        ("lighting-recipes.csv", "lighting"),
        ("look-recipes.csv", "look"),
    ]:
        fp = craft_dir / fname
        if not fp.exists():
            continue
        with fp.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                rid = (row.get("id") or "").strip()
                if not rid:
                    continue
                ai_f = row.get("ai_feasibility")
                ai_int = int(ai_f) if (ai_f and str(ai_f).isdigit()) else None
                scenes = [s.strip() for s in (row.get("scene_fit") or "").split("|") if s.strip()]
                craft.append({
                    "id": rid,
                    "sub": sub,
                    "name": (row.get("name") or rid).strip(),
                    "category": (row.get("category") or row.get("style_family") or sub).strip(),
                    "mood": (row.get("mood") or "").strip(),
                    "scenes": scenes,
                    "ai_feasibility": ai_int,
                    "prompt_tokens": (row.get("prompt_tokens") or "").strip(),
                    "detail": (
                        f"{row.get('shot_type','')} · {row.get('lens_mm','')} · {row.get('movement','')} — {row.get('start_mid_end','')}"
                        if sub == "shot"
                        else (
                            f"{row.get('key_light','')} | 反差 {row.get('contrast_ratio','')} | {row.get('color_temp','')} — {row.get('visual_cause_template','')}"
                            if sub == "lighting"
                            else f"{row.get('value_key','')} | {row.get('ratio_60_30_10','')} — {row.get('anti_slop_note','')}"
                        )
                    ),
                    "swatches": [
                        x for x in [
                            (row.get("primary_hex") or "").strip(),
                            (row.get("secondary_hex") or "").strip(),
                            (row.get("accent_hex") or "").strip(),
                        ] if x.startswith("#")
                    ] if sub == "look" else [],
                })

    hooks_fp = craft_dir / "hook-beat-blueprints.yaml"
    if hooks_fp.exists():
        hd = yaml.safe_load(hooks_fp.read_text(encoding="utf-8")) or {}
        for h in (hd.get("hooks") or []):
            craft.append({
                "id": str(h.get("id", "")),
                "sub": "hooks",
                "name": str(h.get("name", "")),
                "category": "3秒黄金钩子",
                "mood": str(h.get("en", "")),
                "scenes": [str(s) for s in (h.get("best_for") or [])],
                "ai_feasibility": 5,
                "prompt_tokens": "",
                "detail": f"机制：{h.get('mechanism','')} ｜ 反 AI 味：{h.get('anti_slop_note','')}",
                "swatches": [],
            })
        for b in (hd.get("beat_blueprints") or []):
            beats_s = " → ".join(f"{x.get('range')} {x.get('role')}" for x in (b.get("beats") or []))
            craft.append({
                "id": str(b.get("id", "")),
                "sub": "hooks",
                "name": str(b.get("name", "")),
                "category": f"节拍蓝图 ({b.get('duration_s','')}s)",
                "mood": str(b.get("target_shots", "")),
                "scenes": ["studio-ad", "product-demo", "city-culture", "narrative-short", "saas-launch"],
                "ai_feasibility": 5,
                "prompt_tokens": "",
                "detail": beats_s,
                "swatches": [],
            })

    # Anti-cases & Capsules
    anti_cases = [
        {
            "id": str(a["id"]),
            "title": str(a["title"]),
            "severity": str(a["severity"]),
            "category": str(a["category"]),
            "trigger_phases": [str(p) for p in (a.get("trigger_phases") or [])],
            "trigger_models": [str(m) for m in (a.get("trigger_models") or [])],
            "related_capsules": [str(c) for c in (a.get("related_capsules") or [])],
            "linter_rule": str(a.get("linter_rule", "—") or "—"),
            "evidence_project": str(a.get("evidence_project", "—")),
            "path": f"references/cases/anti-cases/{a['_file']}",
        }
        for a in anti_raw
    ]
    capsules = [
        {
            "id": str(c["id"]),
            "title": str(c["title"]),
            "severity": str(c["severity"]),
            "trigger_phases": [str(p) for p in (c.get("trigger_phases") or [])],
            "trigger_models": [str(m) for m in (c.get("trigger_models") or [])],
            "evidence_project": str(c.get("evidence_project", "—")),
            "path": f"references/capsules/{c['_filename']}",
        }
        for c in capsules_raw
    ]

    return {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "version": "0.42.0",
        "counts": {
            "directors": len(directors),
            "cases": len(cases),
            "craft": len(craft),
            "brand_kits": len(brand_kits),
            "anti_cases": len(anti_cases),
            "capsules": len(capsules),
        },
        "directors": directors,
        "cases": cases,
        "craft": craft,
        "brand_kits": brand_kits,
        "anti_cases": anti_cases,
        "capsules": capsules,
    }


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Muse Video — 灵感选片台 (v0.42.0)</title>
<style>
  /* ── Apple HIG Luminous Minimal Aesthetic (Light Default + Optional Space Black) ── */
  :root {
    --bg: #f5f5f7;
    --nav-bg: rgba(255, 255, 255, 0.78);
    --surface: #ffffff;
    --surface-recessed: #f5f5f7;
    --seg-bg: rgba(118, 118, 128, 0.12);
    --seg-active: #ffffff;
    --border: rgba(0, 0, 0, 0.08);
    --border-strong: rgba(0, 0, 0, 0.14);
    --text: #1d1d1f;
    --text-secondary: #6e6e73;
    --text-tertiary: #86868b;
    --accent: #0071e3;
    --accent-hover: #0077ed;
    --accent-soft: rgba(0, 113, 227, 0.09);
    --green-fg: #1b7a34;
    --green-bg: rgba(40, 167, 69, 0.11);
    --amber-fg: #a15200;
    --amber-bg: rgba(245, 158, 11, 0.13);
    --red-fg: #c9182b;
    --red-bg: rgba(220, 38, 38, 0.1);
    --indigo-fg: #4338ca;
    --indigo-bg: rgba(79, 70, 229, 0.1);
    --shadow-card: 0 2px 10px rgba(0, 0, 0, 0.035), 0 1px 2px rgba(0, 0, 0, 0.025);
    --shadow-hover: 0 14px 34px rgba(0, 0, 0, 0.08), 0 2px 6px rgba(0, 0, 0, 0.04);
    --shadow-seg: 0 2px 8px rgba(0, 0, 0, 0.08), 0 1px 1px rgba(0, 0, 0, 0.04);
    --drawer-bg: rgba(255, 255, 255, 0.92);
    --mono: "SF Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    --sans: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "PingFang SC", "Helvetica Neue", "Microsoft YaHei", sans-serif;
  }

  [data-theme="dark"] {
    --bg: #000000;
    --nav-bg: rgba(22, 22, 23, 0.78);
    --surface: #161617;
    --surface-recessed: #1d1d1f;
    --seg-bg: rgba(255, 255, 255, 0.1);
    --seg-active: #2c2c2e;
    --border: rgba(255, 255, 255, 0.1);
    --border-strong: rgba(255, 255, 255, 0.18);
    --text: #f5f5f7;
    --text-secondary: #a1a1a6;
    --text-tertiary: #86868b;
    --accent: #2997ff;
    --accent-hover: #47a6ff;
    --accent-soft: rgba(41, 151, 255, 0.15);
    --green-fg: #30d158;
    --green-bg: rgba(48, 209, 88, 0.14);
    --amber-fg: #ff9f0a;
    --amber-bg: rgba(255, 159, 10, 0.15);
    --red-fg: #ff453a;
    --red-bg: rgba(255, 69, 58, 0.15);
    --indigo-fg: #a5b4fc;
    --indigo-bg: rgba(99, 102, 241, 0.18);
    --shadow-card: 0 2px 12px rgba(0, 0, 0, 0.35);
    --shadow-hover: 0 16px 38px rgba(0, 0, 0, 0.55);
    --shadow-seg: 0 2px 8px rgba(0, 0, 0, 0.45);
    --drawer-bg: rgba(22, 22, 24, 0.92);
  }

  * { box-sizing: border-box; }
  html { -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale; }
  body {
    margin: 0;
    font-family: var(--sans);
    background: var(--bg);
    color: var(--text);
    line-height: 1.5;
    padding-bottom: 96px;
    transition: background 0.25s ease, color 0.25s ease;
  }
  a { color: var(--accent); text-decoration: none; }
  a:hover { text-decoration: underline; }

  /* ── Frosted Translucent Sticky Global Bar ── */
  .global-nav {
    position: sticky;
    top: 0;
    z-index: 30;
    background: var(--nav-bg);
    backdrop-filter: saturate(180%) blur(20px);
    -webkit-backdrop-filter: saturate(180%) blur(20px);
    border-bottom: 1px solid var(--border);
  }
  .wrap { max-width: 1280px; margin: 0 auto; padding: 0 24px; }
  .nav-inner {
    height: 54px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }
  .brand { display: flex; align-items: center; gap: 10px; }
  .brand-mark {
    width: 28px; height: 28px; border-radius: 8px;
    background: linear-gradient(145deg, #1d1d1f 0%, #434347 100%);
    color: #ffffff;
    display: grid; place-items: center;
    font-weight: 700; font-size: 14px; letter-spacing: -0.02em;
  }
  [data-theme="dark"] .brand-mark {
    background: linear-gradient(145deg, #f5f5f7 0%, #c7c7cc 100%);
    color: #1d1d1f;
  }
  .brand-name { font-size: 15px; font-weight: 600; letter-spacing: -0.015em; }
  .ver-tag {
    font-size: 11px; font-weight: 500; color: var(--text-secondary);
    padding: 2px 7px; border-radius: 980px; background: var(--seg-bg);
  }
  .nav-actions { display: flex; align-items: center; gap: 8px; }
  .pill-btn {
    display: inline-flex; align-items: center; gap: 6px;
    padding: 6px 14px; border-radius: 980px;
    border: 1px solid var(--border);
    background: var(--surface); color: var(--text);
    font-size: 12.5px; font-weight: 500; cursor: pointer;
    transition: all 0.16s ease;
    text-decoration: none;
  }
  .pill-btn:hover { border-color: var(--border-strong); text-decoration: none; }
  .pill-btn.primary {
    background: var(--accent); color: #ffffff; border-color: transparent; font-weight: 600;
  }
  .pill-btn.primary:hover { background: var(--accent-hover); }

  /* ── Editorial Hero & macOS Segmented Control ── */
  .hero { padding: 34px 0 22px; }
  .hero h1 {
    margin: 0;
    font-size: clamp(28px, 3.6vw, 40px);
    font-weight: 700;
    letter-spacing: -0.03em;
    line-height: 1.12;
  }
  .hero-sub {
    margin: 10px 0 0;
    font-size: 15px;
    color: var(--text-secondary);
    font-variant-numeric: tabular-nums;
  }
  .segmented-wrap {
    margin-top: 22px;
    display: inline-flex;
    flex-wrap: wrap;
    gap: 4px;
    padding: 4px;
    border-radius: 980px;
    background: var(--seg-bg);
  }
  .seg-tab {
    border: none;
    background: transparent;
    color: var(--text-secondary);
    font-family: var(--sans);
    font-size: 13.5px;
    font-weight: 500;
    padding: 7px 16px;
    border-radius: 980px;
    cursor: pointer;
    transition: all 0.18s cubic-bezier(0.2, 0.8, 0.2, 1);
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }
  .seg-tab:hover { color: var(--text); }
  .seg-tab.active {
    background: var(--seg-active);
    color: var(--text);
    font-weight: 600;
    box-shadow: var(--shadow-seg);
  }
  .seg-count {
    font-size: 11.5px;
    font-weight: 500;
    color: var(--text-tertiary);
    font-variant-numeric: tabular-nums;
  }
  .seg-tab.active .seg-count { color: var(--accent); }

  /* ── Spotlight Search & Clean Filter Row ── */
  .toolbar {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    align-items: center;
    padding: 6px 0 14px;
  }
  .search-box {
    position: relative;
    flex: 1 1 300px;
  }
  .search-box svg {
    position: absolute;
    left: 14px;
    top: 50%;
    transform: translateY(-50%);
    width: 15px;
    height: 15px;
    color: var(--text-tertiary);
    pointer-events: none;
  }
  .search-input {
    width: 100%;
    padding: 10px 14px 10px 38px;
    border-radius: 12px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    font-family: var(--sans);
    font-size: 14px;
    outline: none;
    transition: border-color 0.16s ease, box-shadow 0.16s ease;
  }
  .search-input::placeholder { color: var(--text-tertiary); }
  .search-input:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 3.5px var(--accent-soft);
  }
  select.filter-select {
    padding: 10px 14px;
    border-radius: 12px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    font-family: var(--sans);
    font-size: 13px;
    outline: none;
    cursor: pointer;
    transition: border-color 0.16s ease;
  }
  select.filter-select:focus { border-color: var(--accent); }
  .stats-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 12.5px;
    color: var(--text-tertiary);
    margin-bottom: 16px;
  }

  /* ── Crisp Elevated Apple Cards ── */
  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
    gap: 18px;
  }
  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    box-shadow: var(--shadow-card);
    transition: transform 0.22s cubic-bezier(0.2, 0.8, 0.2, 1), box-shadow 0.22s ease, border-color 0.2s ease;
  }
  .card:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-hover);
    border-color: var(--border-strong);
  }
  .card.selected {
    border-color: var(--accent);
    box-shadow: 0 0 0 1.5px var(--accent), var(--shadow-card);
  }
  .card-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; }
  .card-head > .badge { white-space: nowrap; flex-shrink: 0; }
  .card-title {
    margin: 0;
    font-size: 16px;
    font-weight: 600;
    letter-spacing: -0.015em;
    line-height: 1.3;
  }
  .card-sub {
    font-size: 12.5px;
    color: var(--text-secondary);
    line-height: 1.5;
  }
  .card-sub code {
    font-family: var(--mono);
    font-size: 11.5px;
    padding: 1px 5px;
    border-radius: 5px;
    background: var(--surface-recessed);
    color: var(--text);
  }
  .badges { display: flex; flex-wrap: wrap; gap: 6px; }
  .badge {
    font-size: 11px;
    font-weight: 500;
    padding: 3px 9px;
    border-radius: 980px;
    background: var(--surface-recessed);
    color: var(--text-secondary);
    letter-spacing: 0.01em;
  }
  .badge.blue { background: var(--accent-soft); color: var(--accent); }
  .badge.green { background: var(--green-bg); color: var(--green-fg); }
  .badge.amber { background: var(--amber-bg); color: var(--amber-fg); }
  .badge.red { background: var(--red-bg); color: var(--red-fg); }
  .badge.indigo { background: var(--indigo-bg); color: var(--indigo-fg); }
  .mono-well {
    font-family: var(--mono);
    font-size: 11.5px;
    line-height: 1.5;
    color: var(--text-secondary);
    background: var(--surface-recessed);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 10px 12px;
    word-break: break-word;
  }
  .swatches { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
  .swatch {
    display: inline-flex; align-items: center; gap: 6px;
    font-size: 11.5px; font-family: var(--mono); color: var(--text-secondary);
  }
  .swatch-dot {
    width: 16px; height: 16px; border-radius: 50%;
    border: 1px solid rgba(0,0,0,0.12);
    box-shadow: inset 0 1px 2px rgba(255,255,255,0.25);
  }
  .card-actions {
    margin-top: auto;
    padding-top: 12px;
    border-top: 1px solid var(--border);
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
  }
  .card-btn {
    padding: 6px 13px;
    border-radius: 980px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    font-family: var(--sans);
    font-size: 12px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.15s ease;
  }
  .card-btn:hover { border-color: var(--accent); color: var(--accent); }
  .card-btn.added {
    background: var(--accent);
    color: #ffffff;
    border-color: transparent;
    font-weight: 600;
  }
  .card-btn.added:hover { background: var(--accent-hover); color: #ffffff; }

  /* ── Frosted Slide-over Inspiration Basket Drawer ── */
  .drawer-backdrop {
    position: fixed; inset: 0;
    background: rgba(0, 0, 0, 0.28);
    backdrop-filter: blur(4px);
    z-index: 45;
    display: none;
  }
  .drawer-backdrop.open { display: block; }
  .drawer {
    position: fixed; top: 0; right: -540px; width: min(500px, 95vw); height: 100vh;
    background: var(--drawer-bg);
    backdrop-filter: saturate(180%) blur(24px);
    -webkit-backdrop-filter: saturate(180%) blur(24px);
    border-left: 1px solid var(--border);
    box-shadow: -16px 0 48px rgba(0, 0, 0, 0.12);
    z-index: 50;
    transition: right 0.24s cubic-bezier(0.2, 0.8, 0.2, 1);
    display: flex; flex-direction: column;
  }
  .drawer.open { right: 0; }
  .drawer-head {
    padding: 18px 20px;
    border-bottom: 1px solid var(--border);
    display: flex; justify-content: space-between; align-items: center;
  }
  .drawer-head strong { font-size: 16px; letter-spacing: -0.015em; }
  .drawer-body {
    padding: 18px 20px; overflow-y: auto; flex: 1;
    display: flex; flex-direction: column; gap: 18px;
  }
  .drawer-section h3 {
    margin: 0 0 8px;
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--text-secondary);
  }
  .basket-item {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 11px 14px;
    margin-bottom: 8px;
    font-size: 13px;
  }
  .basket-row { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
  .role-checks { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
  .role-chip {
    font-size: 11px; color: var(--text-secondary);
    display: inline-flex; align-items: center; gap: 4px;
    padding: 3px 8px; border-radius: 980px; background: var(--surface-recessed);
    cursor: pointer;
  }
  input[type="range"] { accent-color: var(--accent); cursor: pointer; }
  textarea.brief-out {
    width: 100%; min-height: 160px;
    background: var(--surface-recessed);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 12px;
    font-family: var(--mono);
    font-size: 11.5px;
    resize: vertical;
    outline: none;
  }
  .toast {
    position: fixed; bottom: 26px; left: 50%; transform: translateX(-50%) translateY(8px);
    background: #1d1d1f; color: #ffffff;
    font-size: 13px; font-weight: 500;
    padding: 10px 18px; border-radius: 980px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.22);
    opacity: 0; pointer-events: none;
    transition: opacity 0.2s ease, transform 0.2s ease;
    z-index: 80;
  }
  [data-theme="dark"] .toast { background: #f5f5f7; color: #1d1d1f; }
  .toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }

  @media (max-width: 720px) {
    .wrap { padding: 0 16px; }
    .grid { grid-template-columns: 1fr; }
    .segmented-wrap { border-radius: 16px; width: 100%; }
  }
</style>
</head>
<body>
<nav class="global-nav">
  <div class="wrap nav-inner">
    <div class="brand">
      <div class="brand-mark">M</div>
      <span class="brand-name">Muse Video</span>
      <span class="ver-tag">v0.42.0</span>
    </div>
    <div class="nav-actions">
      <a class="pill-btn" href="../preview/showcase.html">实拍放映室</a>
      <button type="button" class="pill-btn" id="theme-toggle-btn">深空黑</button>
      <button type="button" class="pill-btn primary" id="open-basket-btn">选片篮 · <span id="basket-count">0</span></button>
    </div>
  </div>
</nav>

<main class="wrap">
  <section class="hero">
    <h1>灵感选片台</h1>
    <p class="hero-sub" id="hero-summary">加载中…</p>
    <div class="segmented-wrap" id="main-tabs" role="tablist">
      <button type="button" class="seg-tab active" data-tab="directors">导演风格 DNA <span class="seg-count" id="cnt-directors">0</span></button>
      <button type="button" class="seg-tab" data-tab="cases">标杆案例库 <span class="seg-count" id="cnt-cases">0</span></button>
      <button type="button" class="seg-tab" data-tab="craft">电影技法原子库 <span class="seg-count" id="cnt-craft">0</span></button>
      <button type="button" class="seg-tab" data-tab="brand_kits">品牌档案库 <span class="seg-count" id="cnt-brand">0</span></button>
      <button type="button" class="seg-tab" data-tab="pitfalls">失败经验与避坑指南 <span class="seg-count" id="cnt-pitfalls">0</span></button>
    </div>
  </section>

  <div class="toolbar">
    <div class="search-box">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
      <input class="search-input" id="q-input" type="search" placeholder="搜索导演、案例、光影配方或避坑关键词：韦斯安德森、逆光、青瓷、对称、轨道、SaaS…">
    </div>
    <select class="filter-select" id="scene-filter">
      <option value="">全部场景类型</option>
      <option value="studio-ad">studio-ad · 棚拍/品牌广告</option>
      <option value="product-demo">product-demo · 产品演示</option>
      <option value="city-culture">city-culture · 城市文旅/非遗</option>
      <option value="narrative-short">narrative-short · 叙事短片</option>
      <option value="saas-launch">saas-launch · SaaS/AI发布</option>
      <option value="sci-fi">sci-fi · 科幻世界观</option>
      <option value="logo-animation">logo-animation · LOGO演绎</option>
    </select>
    <select class="filter-select" id="sub-filter"></select>
    <select class="filter-select" id="ai-filter">
      <option value="0">AI 可拍度：全部</option>
      <option value="5">★★★★★ · 5/5 极稳</option>
      <option value="4">★★★★+ · ≥4/5</option>
      <option value="3">★★★+ · ≥3/5</option>
    </select>
  </div>
  <div class="stats-row">
    <span id="stats-line"></span>
    <span>零外部 CDN · 本地全量索引</span>
  </div>
  <div class="grid" id="cards-grid"></div>
</main>

<div class="drawer-backdrop" id="drawer-backdrop"></div>
<aside class="drawer" id="basket-drawer" aria-label="Muse 选片篮">
  <div class="drawer-head">
    <strong>选片篮 · Style DNA Blending</strong>
    <div style="display:flex;gap:8px;">
      <button type="button" class="card-btn" id="clear-basket-btn">清空</button>
      <button type="button" class="card-btn" id="close-basket-btn">完成</button>
    </div>
  </div>
  <div class="drawer-body">
    <div class="drawer-section">
      <h3>品牌档案（可选 · 继承色板与禁用红线）</h3>
      <div id="basket-brand"></div>
    </div>
    <div class="drawer-section">
      <h3>导演风格 DNA（支持多风格权重混合创作）</h3>
      <div id="basket-directors"></div>
    </div>
    <div class="drawer-section">
      <h3>标杆参考案例（建议 1–3 个）</h3>
      <div id="basket-cases"></div>
    </div>
    <div class="drawer-section">
      <h3>电影技法原子配方</h3>
      <div id="basket-craft"></div>
    </div>
    <div class="drawer-section">
      <h3>一键导出给 Agent 开拍（Phase 1）</h3>
      <div style="display:flex;gap:8px;margin-bottom:10px;flex-wrap:wrap;">
        <button type="button" class="pill-btn primary" id="copy-prompt-btn">复制中文开拍指令</button>
        <button type="button" class="pill-btn" id="copy-json-btn">复制 Reference Brief JSON</button>
      </div>
      <textarea class="brief-out" id="brief-preview" readonly></textarea>
    </div>
  </div>
</aside>

<div class="toast" id="toast"></div>

<script id="muse-gallery-data" type="application/json">__GALLERY_DATA_JSON__</script>
<script>
(function() {
  const DATA = JSON.parse(document.getElementById("muse-gallery-data").textContent);
  let activeTab = "directors";
  const basket = {
    brand_kit: null, // {id, brand_name}
    directors: [],   // {id, name, weight, borrow_roles}
    cases: [],       // {id, name}
    craft: []        // {id, name, sub}
  };

  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s || "").replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
  const toast = (msg) => {
    const t = $("toast"); t.textContent = msg; t.classList.add("show");
    clearTimeout(t._tm); t._tm = setTimeout(() => t.classList.remove("show"), 1800);
  };
  const copyText = (text, label) => {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(() => toast("已复制 · " + label));
    } else {
      const ta = document.createElement("textarea"); ta.value = text;
      document.body.appendChild(ta); ta.select(); document.execCommand("copy");
      document.body.removeChild(ta); toast("已复制 · " + label);
    }
  };

  // Theme toggle (defaults to luminous Apple Light)
  const themeBtn = $("theme-toggle-btn");
  function applyTheme(theme) {
    if (theme === "dark") {
      document.documentElement.setAttribute("data-theme", "dark");
      themeBtn.textContent = "浅色外观";
    } else {
      document.documentElement.removeAttribute("data-theme");
      themeBtn.textContent = "深空黑";
    }
    try { localStorage.setItem("muse_gallery_theme", theme); } catch {}
  }
  try {
    const saved = localStorage.getItem("muse_gallery_theme");
    if (saved === "dark") applyTheme("dark");
  } catch {}
  themeBtn.onclick = () => {
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    applyTheme(isDark ? "light" : "dark");
  };

  const pitfallsTotal = DATA.counts.anti_cases + DATA.counts.capsules;
  $("cnt-directors").textContent = DATA.counts.directors;
  $("cnt-cases").textContent = DATA.counts.cases;
  $("cnt-craft").textContent = DATA.counts.craft;
  $("cnt-brand").textContent = DATA.counts.brand_kits || 0;
  $("cnt-pitfalls").textContent = pitfallsTotal;
  $("hero-summary").textContent =
    `${DATA.counts.directors} 导演风格 DNA · ${DATA.counts.cases} 标杆案例 · ${DATA.counts.craft} 原子工艺配方 · ${DATA.counts.brand_kits || 0} 品牌档案 · ${pitfallsTotal} 失败经验与避坑指南（更新于 ${DATA.generated_at}）`;

  function populateSubFilter() {
    const sf = $("sub-filter");
    sf.innerHTML = "";
    const opts = {
      directors: [
        ["", "全部导演/流派分类"],
        ["studio_style", "商业厂牌流派"],
        ["commercial_director", "商业广告导演"],
        ["auteur", "电影大师"],
        ["oriental_aesthetic", "东方/国风美学"],
        ["surreal_motion", "超现实/动态美学"]
      ],
      cases: [
        ["", "全部证据等级"],
        ["T1_frame_verified", "T1 逐帧实证"],
        ["T2_video_analyzed", "T2 实片分析"],
        ["T3_secondary_research", "T3 资料综述"]
      ],
      craft: [
        ["", "全部工艺子库 (131)"],
        ["shot", "镜头配方 (60)"],
        ["lighting", "布光配方 (25)"],
        ["look", "影调色板 (30)"],
        ["hooks", "3秒钩子与节奏蓝图 (16)"]
      ],
      brand_kits: [
        ["", "全部品牌档案"]
      ],
      pitfalls: [
        ["", "全部经验与避坑指南"],
        ["anti", "失败经验案例 (" + DATA.counts.anti_cases + ")"],
        ["capsule", "实战避坑胶囊 (" + DATA.counts.capsules + ")"]
      ]
    }[activeTab] || [["", "全部"]];
    opts.forEach(([v, l]) => {
      const o = document.createElement("option"); o.value = v; o.textContent = l; sf.appendChild(o);
    });
    $("ai-filter").style.display = (activeTab === "brand_kits" || activeTab === "pitfalls") ? "none" : "";
  }

  function isSelected(kind, id) {
    if (kind === "brand_kit") return basket.brand_kit && basket.brand_kit.id === id;
    return basket[kind].some(x => x.id === id);
  }

  function toggleBasket(kind, item) {
    if (kind === "brand_kit") {
      if (basket.brand_kit && basket.brand_kit.id === item.id) {
        basket.brand_kit = null;
        toast("已取消品牌档案 · " + item.id);
      } else {
        basket.brand_kit = { id: item.id, brand_name: item.brand_name };
        toast("已绑定品牌档案 · " + item.id);
      }
      updateBasketUI();
      render();
      return;
    }
    const idx = basket[kind].findIndex(x => x.id === item.id);
    if (idx >= 0) {
      basket[kind].splice(idx, 1);
      toast("已移出选片篮 · " + item.id);
    } else {
      if (kind === "directors") {
        const w = basket.directors.length === 0 ? 70 : 30;
        const roles = basket.directors.length === 0 ? ["dp", "art-director"] : ["writer", "editor"];
        basket.directors.push({ id: item.id, name: item.name, weight: w, borrow_roles: roles });
      } else if (kind === "cases") {
        basket.cases.push({ id: item.id, name: item.name });
      } else {
        basket.craft.push({ id: item.id, name: item.name, sub: item.sub });
      }
      toast("已加入选片篮 · " + item.id);
    }
    updateBasketUI();
    render();
  }

  function buildBriefJSON() {
    const totalW = basket.directors.reduce((a, b) => a + b.weight, 0) || 100;
    const out = {
      muse_reference_brief: "v0.42.0",
      project: basket.brand_kit ? { brand_kit_ref: basket.brand_kit.id } : {},
      director_notes: {
        style_dna: basket.directors.map(d => ({
          id: d.id,
          weight: Number((d.weight / totalW).toFixed(2)),
          borrow_roles: d.borrow_roles.length ? d.borrow_roles : ["all"]
        }))
      },
      reference_cases: basket.cases.map(c => c.id),
      craft_recipes: basket.craft.map(c => c.id),
      recommended_commands: [
        ...(basket.brand_kit ? [`python scripts/kb_search.py --domain brand-kits "${basket.brand_kit.id}"`] : []),
        ...basket.directors.map(d => `python scripts/kb_search.py --director ${d.id} --role dp`),
        ...basket.cases.map(c => `python scripts/kb_search.py --case ${c.id} --role art-director`)
      ]
    };
    return out;
  }

  function buildHumanPrompt() {
    const lines = ["请使用 Muse Video Skill 为我策划一支商业美学短片，注入以下选片参考："];
    if (basket.brand_kit) {
      lines.push(`- 绑定品牌档案：${basket.brand_kit.brand_name}（brand_kit_ref: ${basket.brand_kit.id}）`);
    }
    if (basket.directors.length) {
      const totalW = basket.directors.reduce((a, b) => a + b.weight, 0) || 100;
      const dnaStr = basket.directors.map(d => {
        const pct = Math.round((d.weight / totalW) * 100);
        return `${pct}% ${d.name} (${d.id}, 借用维度: ${d.borrow_roles.join("/") || "all"})`;
      }).join(" + ");
      lines.push(`- 导演风格 DNA 混合创作：${dnaStr}`);
    }
    if (basket.cases.length) {
      lines.push(`- 标杆参考案例：${basket.cases.map(c => `${c.id} (${c.name})`).join("、")}`);
    }
    if (basket.craft.length) {
      lines.push(`- 指定影视工艺配方：${basket.craft.map(c => `${c.id} ${c.name}`).join("、")}`);
    }
    lines.push("- 要求：严格走去导演名物理光学转译，完成 Phase 6 lint_creative.py 与四席评审会，导出 Animatic 分镜与交付控制台。");
    return lines.join("\n");
  }

  function updateBasketUI() {
    const total = (basket.brand_kit ? 1 : 0) + basket.directors.length + basket.cases.length + basket.craft.length;
    $("basket-count").textContent = total;

    const bBox = $("basket-brand");
    if (basket.brand_kit) {
      bBox.innerHTML = `<div class="basket-item basket-row"><span><strong>${esc(basket.brand_kit.brand_name)}</strong> · <code>${esc(basket.brand_kit.id)}</code></span><button type="button" class="card-btn" id="rm-brand-btn">移除</button></div>`;
      $("rm-brand-btn").onclick = () => { basket.brand_kit = null; updateBasketUI(); render(); };
    } else {
      bBox.innerHTML = '<div class="card-sub">尚未绑定品牌档案</div>';
    }

    const dBox = $("basket-directors");
    dBox.innerHTML = basket.directors.length ? "" : '<div class="card-sub">尚未选择导演风格 DNA</div>';
    basket.directors.forEach((d, i) => {
      const div = document.createElement("div");
      div.className = "basket-item";
      const allRoles = ["dp", "art-director", "writer", "editor", "sound-designer", "all"];
      div.innerHTML = `
        <div class="basket-row">
          <strong>${esc(d.name)} <span style="color:var(--text-tertiary);font-weight:400;">(${esc(d.id)})</span></strong>
          <button type="button" class="card-btn" data-rm-dir="${i}">移除</button>
        </div>
        <div style="margin-top:8px;display:flex;align-items:center;gap:10px;">
          <span style="font-size:11.5px;color:var(--text-secondary)">混合权重</span>
          <input type="range" min="10" max="100" step="5" value="${d.weight}" data-w-dir="${i}" style="flex:1">
          <span style="font-family:var(--mono);font-size:12px;color:var(--accent);font-weight:600;">${d.weight}%</span>
        </div>
        <div class="role-checks">
          ${allRoles.map(r => `<label class="role-chip"><input type="checkbox" data-role-dir="${i}" value="${r}" ${d.borrow_roles.includes(r) ? "checked" : ""}>${r}</label>`).join("")}
        </div>`;
      dBox.appendChild(div);
    });
    dBox.querySelectorAll("[data-rm-dir]").forEach(btn => btn.onclick = () => {
      basket.directors.splice(Number(btn.dataset.rmDir), 1); updateBasketUI(); render();
    });
    dBox.querySelectorAll("[data-w-dir]").forEach(inp => inp.oninput = () => {
      basket.directors[Number(inp.dataset.wDir)].weight = Number(inp.value); updateBasketUI();
    });
    dBox.querySelectorAll("[data-role-dir]").forEach(chk => chk.onchange = () => {
      const d = basket.directors[Number(chk.dataset.roleDir)];
      const r = chk.value;
      if (chk.checked && !d.borrow_roles.includes(r)) d.borrow_roles.push(r);
      if (!chk.checked) d.borrow_roles = d.borrow_roles.filter(x => x !== r);
      $("brief-preview").value = JSON.stringify(buildBriefJSON(), null, 2);
    });

    const cBox = $("basket-cases");
    cBox.innerHTML = basket.cases.length ? basket.cases.map((c, i) => `
      <div class="basket-item basket-row">
        <span><strong>${esc(c.id)}</strong> · ${esc(c.name)}</span>
        <button type="button" class="card-btn" data-rm-case="${i}">移除</button>
      </div>`).join("") : '<div class="card-sub">尚未选择案例</div>';
    cBox.querySelectorAll("[data-rm-case]").forEach(b => b.onclick = () => {
      basket.cases.splice(Number(b.dataset.rmCase), 1); updateBasketUI(); render();
    });

    const kBox = $("basket-craft");
    kBox.innerHTML = basket.craft.length ? basket.craft.map((c, i) => `
      <div class="basket-item basket-row">
        <span><strong>${esc(c.id)}</strong> · ${esc(c.name)}</span>
        <button type="button" class="card-btn" data-rm-craft="${i}">移除</button>
      </div>`).join("") : '<div class="card-sub">尚未选择工艺配方</div>';
    kBox.querySelectorAll("[data-rm-craft]").forEach(b => b.onclick = () => {
      basket.craft.splice(Number(b.dataset.rmCraft), 1); updateBasketUI(); render();
    });

    $("brief-preview").value = JSON.stringify(buildBriefJSON(), null, 2);
  }

  function render() {
    const q = $("q-input").value.trim().toLowerCase();
    const sc = $("scene-filter").value;
    const sub = $("sub-filter").value;
    const aiMin = Number($("ai-filter").value || 0);
    const grid = $("cards-grid");
    grid.innerHTML = "";
    let shown = 0;

    if (activeTab === "directors") {
      const items = DATA.directors.filter(d => {
        if (sub && d.tier !== sub) return false;
        if (sc && !d.best_scenes.includes(sc)) return false;
        if (aiMin && d.ai_replicability < aiMin) return false;
        if (q) {
          const hay = [d.id, d.name, d.en_name, d.tier_label, ...d.aliases, ...d.signature_cases, d.safe_prompt_core].join(" ").toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });
      shown = items.length;
      const evLabel = { production_calibrated: "实拍校准", deconstruct_verified: "拉片校验", seed_curated: "权威预设" };
      items.forEach(d => {
        const sel = isSelected("directors", d.id);
        const card = document.createElement("article");
        card.className = "card" + (sel ? " selected" : "");
        const evCls = d.evidence_status === "production_calibrated" ? "green" : (d.evidence_status === "deconstruct_verified" ? "blue" : "");
        card.innerHTML = `
          <div class="card-head">
            <div>
              <h3 class="card-title">${esc(d.name)}</h3>
              <div class="card-sub">${esc(d.en_name)} · <code>${esc(d.id)}</code></div>
            </div>
            <span class="badge amber">${"★".repeat(d.ai_replicability)} ${d.ai_replicability}/5</span>
          </div>
          <div class="badges">
            <span class="badge">${esc(d.tier_label)}</span>
            <span class="badge ${evCls}">${esc(evLabel[d.evidence_status] || d.evidence_status)}</span>
            ${d.best_scenes.map(s => `<span class="badge">${esc(s)}</span>`).join("")}
          </div>
          <div class="card-sub">关联案例：${d.signature_cases.length ? d.signature_cases.map(x => `<code>${esc(x)}</code>`).join(" ") : "—"}</div>
          <div class="card-sub">禁拍运镜：${d.forbidden_camera_moves.length ? esc(d.forbidden_camera_moves.join(" / ")) : "—"}</div>
          <div class="mono-well">${esc(d.safe_prompt_core)}</div>
          <div class="card-actions">
            <button type="button" class="card-btn copy-core">复制物理转译词</button>
            <button type="button" class="card-btn ${sel ? "added" : ""} pick-btn">${sel ? "✓ 已入选片篮" : "+ 加入选片篮"}</button>
          </div>`;
        card.querySelector(".copy-core").onclick = () => copyText(d.safe_prompt_core, d.id + " 安全转译词");
        card.querySelector(".pick-btn").onclick = () => toggleBasket("directors", d);
        grid.appendChild(card);
      });
    } else if (activeTab === "cases") {
      const items = DATA.cases.filter(c => {
        if (sub && c.evidence_tier !== sub) return false;
        if (sc && !c.scenes.includes(sc) && c.primary_scene !== sc && c.secondary_scene !== sc) return false;
        if (aiMin && c.ai_replicability < aiMin) return false;
        if (q) {
          const hay = [c.id, c.name, c.director, c.type, c.director_dna_ref, ...c.tags, ...c.styles, ...c.techniques].join(" ").toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });
      shown = items.length;
      const tierMap = { T1_frame_verified: ["T1 逐帧实证", "green"], T2_video_analyzed: ["T2 实片分析", "blue"], T3_secondary_research: ["T3 资料综述", ""] };
      items.forEach(c => {
        const sel = isSelected("cases", c.id);
        const [tLbl, tCls] = tierMap[c.evidence_tier] || [c.evidence_tier, ""];
        const card = document.createElement("article");
        card.className = "card" + (sel ? " selected" : "");
        card.innerHTML = `
          <div class="card-head">
            <div>
              <h3 class="card-title">${esc(c.id)} · ${esc(c.name)}</h3>
              <div class="card-sub">${esc(c.year)} · ${esc(c.director)}</div>
            </div>
            <span class="badge amber">${"★".repeat(c.ai_replicability)} ${c.ai_replicability}/5</span>
          </div>
          <div class="badges">
            <span class="badge ${tCls}">${esc(tLbl)}</span>
            <span class="badge">${esc(c.primary_scene)}</span>
            ${c.director_dna_ref ? `<span class="badge indigo">DNA · ${esc(c.director_dna_ref)}</span>` : ""}
          </div>
          <div class="card-sub">规范技法：${esc(c.techniques.join(" · ") || "—")}</div>
          <div class="badges">${c.tags.map(t => `<span class="badge">${esc(t)}</span>`).join("")}</div>
          <div class="card-actions">
            <button type="button" class="card-btn copy-cmd">复制切片命令</button>
            <button type="button" class="card-btn ${sel ? "added" : ""} pick-btn">${sel ? "✓ 已入选片篮" : "+ 加入选片篮"}</button>
          </div>`;
        card.querySelector(".copy-cmd").onclick = () => copyText(`python scripts/kb_search.py --case ${c.id} --role dp`, c.id + " 切片命令");
        card.querySelector(".pick-btn").onclick = () => toggleBasket("cases", c);
        grid.appendChild(card);
      });
    } else if (activeTab === "craft") {
      const items = DATA.craft.filter(k => {
        if (sub && k.sub !== sub) return false;
        if (sc && k.scenes.length && !k.scenes.includes(sc)) return false;
        if (aiMin && (!k.ai_feasibility || k.ai_feasibility < aiMin)) return false;
        if (q) {
          const hay = [k.id, k.name, k.sub, k.category, k.mood, k.detail, k.prompt_tokens].join(" ").toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });
      shown = items.length;
      items.forEach(k => {
        const sel = isSelected("craft", k.id);
        const card = document.createElement("article");
        card.className = "card" + (sel ? " selected" : "");
        const swHtml = k.swatches.length ? `<div class="swatches">${k.swatches.map(h => `<span class="swatch"><span class="swatch-dot" style="background:${esc(h)}"></span>${esc(h)}</span>`).join("")}</div>` : "";
        card.innerHTML = `
          <div class="card-head">
            <div>
              <h3 class="card-title">${esc(k.id)} · ${esc(k.name)}</h3>
              <div class="card-sub">${esc(k.category)} · ${esc(k.mood)}</div>
            </div>
            ${k.ai_feasibility ? `<span class="badge amber">${"★".repeat(k.ai_feasibility)} ${k.ai_feasibility}/5</span>` : ""}
          </div>
          ${swHtml}
          <div class="card-sub">${esc(k.detail)}</div>
          ${k.prompt_tokens ? `<div class="mono-well">${esc(k.prompt_tokens)}</div>` : ""}
          <div class="card-actions">
            <button type="button" class="card-btn copy-tok">${k.prompt_tokens ? "复制 Prompt" : "复制配方 ID"}</button>
            <button type="button" class="card-btn ${sel ? "added" : ""} pick-btn">${sel ? "✓ 已入选片篮" : "+ 加入选片篮"}</button>
          </div>`;
        card.querySelector(".copy-tok").onclick = () => copyText(k.prompt_tokens || `${k.id} ${k.name}`, k.id);
        card.querySelector(".pick-btn").onclick = () => toggleBasket("craft", k);
        grid.appendChild(card);
      });
    } else if (activeTab === "brand_kits") {
      const items = (DATA.brand_kits || []).filter(b => {
        if (sc && b.default_scene !== sc) return false;
        if (q) {
          const hay = JSON.stringify(b).toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });
      shown = items.length;
      items.forEach(b => {
        const sel = isSelected("brand_kit", b.id);
        const card = document.createElement("article");
        card.className = "card" + (sel ? " selected" : "");
        const swHtml = b.swatches.length ? `<div class="swatches">${b.swatches.map(h => `<span class="swatch"><span class="swatch-dot" style="background:${esc(h)}"></span>${esc(h)}</span>`).join("")}</div>` : "";
        const dnaTags = (b.default_style_dna || []).map(d => `<span class="badge indigo">${esc(d.id)} ${Math.round((d.weight || 1)*100)}%</span>`).join("");
        card.innerHTML = `
          <div class="card-head">
            <div>
              <h3 class="card-title">${esc(b.brand_name)}</h3>
              <div class="card-sub">${esc(b.industry)} · <code>${esc(b.id)}</code></div>
            </div>
            <span class="badge blue">${esc(b.default_scene)}</span>
          </div>
          ${swHtml}
          <div class="badges">${dnaTags}</div>
          <div class="card-sub">语气规范：${esc(b.voice_tone || "—")}</div>
          <div class="card-sub">禁用红线：${esc((b.forbidden_terms || []).slice(0, 4).join(" / ") || "—")}</div>
          <div class="mono-well">${esc(b.logo_guard)}</div>
          <div class="card-actions">
            <button type="button" class="card-btn copy-bk">复制档案路径</button>
            <button type="button" class="card-btn ${sel ? "added" : ""} pick-btn">${sel ? "✓ 已绑定品牌" : "+ 绑定至选片篮"}</button>
          </div>`;
        card.querySelector(".copy-bk").onclick = () => copyText(b.path, b.id);
        card.querySelector(".pick-btn").onclick = () => toggleBasket("brand_kit", b);
        grid.appendChild(card);
      });
    } else {
      const merged = [
        ...DATA.anti_cases.map(a => ({ ...a, _kind: "anti", _kind_label: "失败经验" })),
        ...DATA.capsules.map(c => ({ ...c, _kind: "capsule", _kind_label: "避坑指南" }))
      ].filter(x => {
        if (sub && x._kind !== sub) return false;
        if (q) {
          const hay = JSON.stringify(x).toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });
      shown = merged.length;
      merged.forEach(x => {
        const card = document.createElement("article");
        card.className = "card";
        const sevCls = x.severity === "critical" ? "red" : "amber";
        const kindCls = x._kind === "anti" ? "indigo" : "green";
        card.innerHTML = `
          <div class="card-head">
            <div>
              <h3 class="card-title">${esc(x.id)} · ${esc(x.title)}</h3>
              <div class="card-sub">实证来源：${esc(x.evidence_project)}</div>
            </div>
            <span class="badge ${sevCls}">${esc(x.severity)}</span>
          </div>
          <div class="badges">
            <span class="badge ${kindCls}">${esc(x._kind_label)}</span>
            ${x.trigger_phases.map(p => `<span class="badge blue">Phase ${esc(p)}</span>`).join("")}
            ${x.linter_rule && x.linter_rule !== "—" ? `<span class="badge red">Linter · ${esc(x.linter_rule)}</span>` : ""}
            ${(x.related_capsules || []).map(c => `<span class="badge">${esc(c)}</span>`).join("")}
          </div>
          <div class="mono-well">${esc(x.path)}</div>
          <div class="card-actions">
            <button type="button" class="card-btn copy-q">复制检索命令</button>
          </div>`;
        card.querySelector(".copy-q").onclick = () => {
          const dom = x._kind === "anti" ? "anti-cases" : "capsules";
          copyText(`python scripts/kb_search.py --domain ${dom} "${x.id}"`, x.id + " 检索命令");
        };
        grid.appendChild(card);
      });
    }
    $("stats-line").textContent = `当前视图共展示 ${shown} 项`;
  }

  document.querySelectorAll("#main-tabs .seg-tab").forEach(btn => {
    btn.onclick = () => {
      document.querySelectorAll("#main-tabs .seg-tab").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      activeTab = btn.dataset.tab;
      populateSubFilter();
      render();
    };
  });
  ["q-input", "scene-filter", "sub-filter", "ai-filter"].forEach(id => {
    $(id).addEventListener("input", render);
    $(id).addEventListener("change", render);
  });

  const setDrawer = (open) => {
    $("basket-drawer").classList.toggle("open", open);
    $("drawer-backdrop").classList.toggle("open", open);
  };
  $("open-basket-btn").onclick = () => setDrawer(true);
  $("close-basket-btn").onclick = () => setDrawer(false);
  $("drawer-backdrop").onclick = () => setDrawer(false);
  $("clear-basket-btn").onclick = () => {
    basket.brand_kit = null; basket.directors = []; basket.cases = []; basket.craft = [];
    updateBasketUI(); render(); toast("已清空选片篮");
  };
  $("copy-prompt-btn").onclick = () => copyText(buildHumanPrompt(), "中文开拍指令");
  $("copy-json-btn").onclick = () => copyText(JSON.stringify(buildBriefJSON(), null, 2), "Reference Brief JSON");

  populateSubFilter();
  updateBasketUI();
  render();
})();
</script>
</body>
</html>
"""


def render_gallery_html(skill_root: Path) -> tuple[str, dict]:
    data = _collect_gallery_data(skill_root)
    json_str = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = HTML_TEMPLATE.replace("__GALLERY_DATA_JSON__", json_str)
    return html, data


def main():
    parser = argparse.ArgumentParser(
        description="Muse Video Skill — Compile static offline Apple-aesthetic Inspiration Gallery HTML"
    )
    parser.add_argument(
        "--output", "-o",
        default=str(SKILL_ROOT / "docs" / "gallery" / "index.html"),
        help="Output HTML path (default: docs/gallery/index.html)",
    )
    parser.add_argument(
        "--check", action="store_true",
        help="Validate data compilation and verify output file exists without overwriting",
    )
    args = parser.parse_args()

    html, data = render_gallery_html(SKILL_ROOT)
    out = Path(args.output)
    c = data["counts"]

    if args.check:
        if not out.exists():
            print(f"❌ Gallery HTML missing: {out} (run python scripts/build_gallery.py)", file=sys.stderr)
            sys.exit(1)
        print(
            f"✓ Gallery check OK ({c['directors']} directors, {c['cases']} cases, "
            f"{c['craft']} craft, {c['brand_kits']} brand-kits, {c['anti_cases']} anti-cases, {c['capsules']} capsules)",
            file=sys.stderr,
        )
        return

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(
        f"✅ Muse Inspiration Gallery generated → {out}\n"
        f"   {c['directors']} directors · {c['cases']} cases · {c['craft']} craft · "
        f"{c['brand_kits']} brand-kits · {c['anti_cases']} anti-cases · {c['capsules']} capsules ({out.stat().st_size:,} bytes)",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
