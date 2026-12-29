#!/usr/bin/env python3
"""
Muse Video Skill — build_gallery.py
Deterministically compiles a zero-dependency, offline-safe interactive HTML
"Muse Inspiration Gallery (灵感选片台)" at docs/gallery/index.html from:
  - references/directors/*.md      (Director Style DNA profiles)
  - references/cases/*.md          (Case Library 2.0)
  - references/craft/*             (131 Atomic Cinema Craft Recipes)
  - references/cases/anti-cases/*  (Forensic Anti-Cases)
  - references/capsules/*          (Verified Experience Capsules)

Features:
  - Instant search + scene / tier / evidence / AI-replicability filters
  - Interactive Inspiration Basket (选片篮) with live Style DNA Blending weights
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

VERSION = "0.1.0"


def _collect_gallery_data(skill_root: Path) -> dict:
    """Gather all structured knowledge domains into a single JSON payload."""
    cases_raw = build_index.load_all_cases(skill_root / "references" / "cases")
    valid_case_ids = {c.id for c in cases_raw}
    directors_raw, dir_errs = build_index.load_all_directors(
        skill_root / "references" / "directors", valid_case_ids=valid_case_ids
    )
    if dir_errs:
        raise ValueError(f"Director DNA errors: {dir_errs}")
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
        for rk, tlist in (c.techniques or {}).items():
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
                "category": "3s Hook",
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
                "category": f"Beat Blueprint ({b.get('duration_s','')}s)",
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
        "version": "0.41.0",
        "counts": {
            "directors": len(directors),
            "cases": len(cases),
            "craft": len(craft),
            "anti_cases": len(anti_cases),
            "capsules": len(capsules),
        },
        "directors": directors,
        "cases": cases,
        "craft": craft,
        "anti_cases": anti_cases,
        "capsules": capsules,
    }


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Muse Video — 灵感选片台 Inspiration Gallery (v0.41.0)</title>
<style>
  :root {
    --bg: #0b0d11;
    --panel: #131720;
    --card: #181d29;
    --card-hover: #1f2636;
    --border: #262f42;
    --accent: #e5a93c;
    --accent-soft: rgba(229, 169, 60, 0.14);
    --cyan: #4cc9f0;
    --green: #3ddc97;
    --red: #ff5d73;
    --text: #edf1f7;
    --muted: #93a1b8;
    --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
    background: radial-gradient(circle at top right, #182032 0%, var(--bg) 52%);
    color: var(--text);
    line-height: 1.55;
    padding-bottom: 100px;
  }
  a { color: var(--cyan); text-decoration: none; }
  a:hover { text-decoration: underline; }
  header {
    border-bottom: 1px solid var(--border);
    background: rgba(11, 13, 17, 0.9);
    backdrop-filter: blur(10px);
    position: sticky;
    top: 0;
    z-index: 30;
  }
  .wrap { max-width: 1360px; margin: 0 auto; padding: 0 20px; }
  .topbar {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
    gap: 12px; padding: 14px 0;
  }
  .brand { display: flex; align-items: center; gap: 12px; }
  .brand-logo {
    width: 36px; height: 36px; border-radius: 10px;
    background: linear-gradient(135deg, #e5a93c, #c85a32);
    display: grid; place-items: center; font-weight: 800; color: #0b0d11; font-size: 18px;
  }
  .brand h1 { margin: 0; font-size: 18px; letter-spacing: 0.2px; }
  .brand small { display: block; color: var(--muted); font-size: 12px; }
  .nav-links { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
  .nav-pill {
    padding: 6px 12px; border-radius: 8px; border: 1px solid var(--border);
    background: var(--panel); color: var(--text); font-size: 13px; cursor: pointer;
  }
  .nav-pill.primary { background: var(--accent); color: #0b0d11; border-color: var(--accent); font-weight: 700; }
  .tabs { display: flex; gap: 8px; flex-wrap: wrap; padding: 0 0 12px; }
  .tab {
    padding: 8px 14px; border-radius: 999px; border: 1px solid var(--border);
    background: transparent; color: var(--muted); font-size: 13px; cursor: pointer;
    transition: all 0.15s ease;
  }
  .tab:hover { color: var(--text); border-color: #3c4a66; }
  .tab.active { background: var(--accent-soft); border-color: var(--accent); color: var(--accent); font-weight: 600; }
  .toolbar {
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
    padding: 16px 0 12px;
  }
  .search-input {
    flex: 1 1 280px; padding: 10px 14px; border-radius: 10px;
    border: 1px solid var(--border); background: var(--panel); color: var(--text);
    font-size: 14px; outline: none;
  }
  .search-input:focus { border-color: var(--accent); }
  select.filter-select {
    padding: 9px 12px; border-radius: 10px; border: 1px solid var(--border);
    background: var(--panel); color: var(--text); font-size: 13px;
  }
  .stats-line { font-size: 12px; color: var(--muted); margin-bottom: 12px; }
  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(330px, 1fr));
    gap: 14px;
  }
  .card {
    background: var(--card); border: 1px solid var(--border); border-radius: 14px;
    padding: 15px 16px; display: flex; flex-direction: column; gap: 10px;
    transition: border-color 0.15s ease, transform 0.15s ease;
  }
  .card:hover { border-color: #3e4e6e; background: var(--card-hover); }
  .card.selected { border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent) inset; }
  .card-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; }
  .card-title { font-size: 15px; font-weight: 700; margin: 0; }
  .card-sub { font-size: 12px; color: var(--muted); margin-top: 2px; }
  .badges { display: flex; flex-wrap: wrap; gap: 6px; }
  .badge {
    font-size: 11px; padding: 2px 8px; border-radius: 6px;
    border: 1px solid var(--border); background: rgba(255,255,255,0.03); color: var(--muted);
  }
  .badge.gold { border-color: rgba(229,169,60,0.45); color: var(--accent); background: var(--accent-soft); }
  .badge.green { border-color: rgba(61,220,151,0.45); color: var(--green); background: rgba(61,220,151,0.1); }
  .badge.cyan { border-color: rgba(76,201,240,0.45); color: var(--cyan); background: rgba(76,201,240,0.1); }
  .badge.red { border-color: rgba(255,93,115,0.45); color: var(--red); background: rgba(255,93,115,0.1); }
  .mono-box {
    font-family: var(--mono); font-size: 11.5px; color: #c7d4ea;
    background: #0d1017; border: 1px solid #202838; border-radius: 8px;
    padding: 8px 10px; word-break: break-word;
  }
  .swatches { display: flex; gap: 8px; align-items: center; }
  .swatch {
    display: inline-flex; align-items: center; gap: 5px; font-size: 11px;
    font-family: var(--mono); color: var(--muted);
  }
  .swatch-dot {
    width: 14px; height: 14px; border-radius: 4px; border: 1px solid rgba(255,255,255,0.25);
    display: inline-block;
  }
  .card-actions {
    margin-top: auto; display: flex; justify-content: space-between; align-items: center; gap: 8px;
    padding-top: 8px; border-top: 1px solid rgba(255,255,255,0.06);
  }
  .btn {
    padding: 6px 11px; border-radius: 8px; border: 1px solid var(--border);
    background: var(--panel); color: var(--text); font-size: 12px; cursor: pointer;
  }
  .btn:hover { border-color: var(--accent); color: var(--accent); }
  .btn.added { background: var(--accent); color: #0b0d11; border-color: var(--accent); font-weight: 700; }
  /* Drawer */
  .drawer-backdrop {
    position: fixed; inset: 0; background: rgba(0,0,0,0.58); z-index: 45; display: none;
  }
  .drawer-backdrop.open { display: block; }
  .drawer {
    position: fixed; top: 0; right: -520px; width: min(500px, 95vw); height: 100vh;
    background: #10141d; border-left: 1px solid var(--border); z-index: 50;
    transition: right 0.2s ease; display: flex; flex-direction: column;
  }
  .drawer.open { right: 0; }
  .drawer-head {
    padding: 16px 18px; border-bottom: 1px solid var(--border);
    display: flex; justify-content: space-between; align-items: center;
  }
  .drawer-body { padding: 16px 18px; overflow-y: auto; flex: 1; display: flex; flex-direction: column; gap: 14px; }
  .drawer-section h3 { margin: 0 0 8px; font-size: 13px; color: var(--accent); }
  .basket-item {
    background: var(--card); border: 1px solid var(--border); border-radius: 10px;
    padding: 10px 12px; margin-bottom: 8px; font-size: 12.5px;
  }
  .basket-row { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
  .role-checks { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }
  .role-checks label { font-size: 11px; color: var(--muted); display: inline-flex; align-items: center; gap: 3px; cursor: pointer; }
  textarea.brief-out {
    width: 100%; min-height: 150px; background: #090b10; color: #d8e2f3;
    border: 1px solid var(--border); border-radius: 10px; padding: 10px;
    font-family: var(--mono); font-size: 11.5px; resize: vertical;
  }
  .toast {
    position: fixed; bottom: 24px; left: 50%; transform: translateX(-50%);
    background: var(--accent); color: #0b0d11; font-weight: 700;
    padding: 9px 18px; border-radius: 999px; font-size: 13px;
    opacity: 0; pointer-events: none; transition: opacity 0.2s ease; z-index: 80;
  }
  .toast.show { opacity: 1; }
</style>
</head>
<body>
<header>
  <div class="wrap">
    <div class="topbar">
      <div class="brand">
        <div class="brand-logo">M</div>
        <div>
          <h1>Muse Video · 灵感选片台 <span style="font-size:12px;color:var(--accent)">v0.41.0</span></h1>
          <small id="hero-summary">加载中…</small>
        </div>
      </div>
      <div class="nav-links">
        <a class="nav-pill" href="../preview/showcase.html">🎬 实拍放映室</a>
        <button class="nav-pill primary" id="open-basket-btn">🧺 选片篮 (<span id="basket-count">0</span>)</button>
      </div>
    </div>
    <div class="tabs" id="main-tabs">
      <button class="tab active" data-tab="directors">🧬 导演风格 DNA (<span id="cnt-directors">0</span>)</button>
      <button class="tab" data-tab="cases">🎬 标杆案例库 (<span id="cnt-cases">0</span>)</button>
      <button class="tab" data-tab="craft">📐 电影技法原子库 (<span id="cnt-craft">0</span>)</button>
      <button class="tab" data-tab="forensics">🔬 失败法医与避坑胶囊 (<span id="cnt-forensics">0</span>)</button>
    </div>
  </div>
</header>

<main class="wrap">
  <div class="toolbar">
    <input class="search-input" id="q-input" type="search" placeholder="输入关键词搜索：韦斯安德森、逆光、青瓷、对称、轨道、SaaS…">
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
      <option value="5">★★★★★ (5/5 极稳)</option>
      <option value="4">★★★★+ (≥4/5)</option>
      <option value="3">★★★+ (≥3/5)</option>
    </select>
  </div>
  <div class="stats-line" id="stats-line"></div>
  <div class="grid" id="cards-grid"></div>
</main>

<div class="drawer-backdrop" id="drawer-backdrop"></div>
<aside class="drawer" id="basket-drawer">
  <div class="drawer-head">
    <strong>🧺 Muse 选片篮 · Style DNA Blending</strong>
    <div style="display:flex;gap:8px;">
      <button class="btn" id="clear-basket-btn">清空</button>
      <button class="btn" id="close-basket-btn">✕ 关闭</button>
    </div>
  </div>
  <div class="drawer-body">
    <div class="drawer-section">
      <h3>1. 导演风格 DNA（支持主/副混血权重）</h3>
      <div id="basket-directors"></div>
    </div>
    <div class="drawer-section">
      <h3>2. 标杆案例参考（建议 1–3 个）</h3>
      <div id="basket-cases"></div>
    </div>
    <div class="drawer-section">
      <h3>3. 原子影视工艺配方</h3>
      <div id="basket-craft"></div>
    </div>
    <div class="drawer-section">
      <h3>4. 一键复制给 Agent 开拍（Phase 1 输入）</h3>
      <div style="display:flex;gap:8px;margin-bottom:8px;flex-wrap:wrap;">
        <button class="nav-pill primary" id="copy-prompt-btn">📋 复制中文开拍指令</button>
        <button class="nav-pill" id="copy-json-btn">📋 复制 Reference Brief JSON</button>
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
    directors: [], // {id, name, weight, borrow_roles}
    cases: [],     // {id, name}
    craft: []      // {id, name, sub}
  };

  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s || "").replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
  const toast = (msg) => {
    const t = $("toast"); t.textContent = msg; t.classList.add("show");
    clearTimeout(t._tm); t._tm = setTimeout(() => t.classList.remove("show"), 1800);
  };
  const copyText = (text, label) => {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(() => toast("✅ 已复制：" + label));
    } else {
      const ta = document.createElement("textarea"); ta.value = text;
      document.body.appendChild(ta); ta.select(); document.execCommand("copy");
      document.body.removeChild(ta); toast("✅ 已复制：" + label);
    }
  };

  $("cnt-directors").textContent = DATA.counts.directors;
  $("cnt-cases").textContent = DATA.counts.cases;
  $("cnt-craft").textContent = DATA.counts.craft;
  $("cnt-forensics").textContent = DATA.counts.anti_cases + DATA.counts.capsules;
  $("hero-summary").textContent =
    `${DATA.counts.directors} 导演风格 DNA × ${DATA.counts.cases} 标杆案例 × ${DATA.counts.craft} 原子工艺配方 × ${DATA.counts.anti_cases + DATA.counts.capsules} 法医避坑胶囊（离线单页 · ${DATA.generated_at}）`;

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
        ["shot", "shot · 镜头配方 (60)"],
        ["lighting", "lighting · 布光配方 (25)"],
        ["look", "look · 影调色板 (30)"],
        ["hooks", "hooks · 3秒钩子与节奏蓝图 (16)"]
      ],
      forensics: [
        ["", "全部避坑档案"],
        ["anti", "🔬 失败案例法医库 (6)"],
        ["capsule", "💊 实战避坑胶囊 (8)"]
      ]
    }[activeTab] || [["", "全部"]];
    opts.forEach(([v, l]) => {
      const o = document.createElement("option"); o.value = v; o.textContent = l; sf.appendChild(o);
    });
  }

  function isSelected(kind, id) { return basket[kind].some(x => x.id === id); }

  function toggleBasket(kind, item) {
    const idx = basket[kind].findIndex(x => x.id === item.id);
    if (idx >= 0) {
      basket[kind].splice(idx, 1);
      toast("已移出选片篮：" + item.id);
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
      toast("已加入选片篮：" + item.id);
    }
    updateBasketUI();
    render();
  }

  function buildBriefJSON() {
    const totalW = basket.directors.reduce((a, b) => a + b.weight, 0) || 100;
    return {
      muse_reference_brief: "v0.41.0",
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
        ...basket.directors.map(d => `python scripts/kb_search.py --director ${d.id} --role dp`),
        ...basket.cases.map(c => `python scripts/kb_search.py --case ${c.id} --role art-director`)
      ]
    };
  }

  function buildHumanPrompt() {
    const lines = ["请使用 Muse Video Skill 为我策划一支商业美学短片，注入以下选片参考："];
    if (basket.directors.length) {
      const totalW = basket.directors.reduce((a, b) => a + b.weight, 0) || 100;
      const dnaStr = basket.directors.map(d => {
        const pct = Math.round((d.weight / totalW) * 100);
        return `${pct}% ${d.name} (${d.id}, 借用维度: ${d.borrow_roles.join("/") || "all"})`;
      }).join(" + ");
      lines.push(`- 导演风格 DNA 混血：${dnaStr}`);
    }
    if (basket.cases.length) {
      lines.push(`- 标杆参考案例：${basket.cases.map(c => `${c.id} (${c.name})`).join("、")}`);
    }
    if (basket.craft.length) {
      lines.push(`- 指定影视工艺配方：${basket.craft.map(c => `${c.id} ${c.name}`).join("、")}`);
    }
    lines.push("- 要求：严格走去导演名物理光学转译，完成 Phase 6 零 LLM lint_creative.py 与四席评审会后交付控制台。");
    return lines.join("\n");
  }

  function updateBasketUI() {
    const total = basket.directors.length + basket.cases.length + basket.craft.length;
    $("basket-count").textContent = total;
    const dBox = $("basket-directors");
    dBox.innerHTML = basket.directors.length ? "" : '<div class="card-sub">尚未选择导演风格 DNA</div>';
    basket.directors.forEach((d, i) => {
      const div = document.createElement("div");
      div.className = "basket-item";
      const allRoles = ["dp", "art-director", "writer", "editor", "sound-designer", "all"];
      div.innerHTML = `
        <div class="basket-row">
          <strong>${esc(d.name)} <span style="color:var(--muted)">(${esc(d.id)})</span></strong>
          <button class="btn" data-rm-dir="${i}">移除</button>
        </div>
        <div style="margin-top:6px;display:flex;align-items:center;gap:8px;">
          <span style="font-size:11px;color:var(--muted)">混血权重:</span>
          <input type="range" min="10" max="100" step="5" value="${d.weight}" data-w-dir="${i}" style="flex:1">
          <span style="font-family:var(--mono);font-size:12px;color:var(--accent)">${d.weight}%</span>
        </div>
        <div class="role-checks">
          ${allRoles.map(r => `<label><input type="checkbox" data-role-dir="${i}" value="${r}" ${d.borrow_roles.includes(r) ? "checked" : ""}>${r}</label>`).join("")}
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
        <button class="btn" data-rm-case="${i}">移除</button>
      </div>`).join("") : '<div class="card-sub">尚未选择案例</div>';
    cBox.querySelectorAll("[data-rm-case]").forEach(b => b.onclick = () => {
      basket.cases.splice(Number(b.dataset.rmCase), 1); updateBasketUI(); render();
    });

    const kBox = $("basket-craft");
    kBox.innerHTML = basket.craft.length ? basket.craft.map((c, i) => `
      <div class="basket-item basket-row">
        <span><strong>${esc(c.id)}</strong> · ${esc(c.name)}</span>
        <button class="btn" data-rm-craft="${i}">移除</button>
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
      items.forEach(d => {
        const sel = isSelected("directors", d.id);
        const card = document.createElement("article");
        card.className = "card" + (sel ? " selected" : "");
        const evBadge = d.evidence_status === "production_calibrated" ? "green" : (d.evidence_status === "deconstruct_verified" ? "cyan" : "");
        card.innerHTML = `
          <div class="card-head">
            <div>
              <h3 class="card-title">${esc(d.name)}</h3>
              <div class="card-sub">${esc(d.en_name)} · <code>${esc(d.id)}</code></div>
            </div>
            <span class="badge gold">${"★".repeat(d.ai_replicability)} ${d.ai_replicability}/5</span>
          </div>
          <div class="badges">
            <span class="badge">${esc(d.tier_label)}</span>
            <span class="badge ${evBadge}">${esc(d.evidence_status)}</span>
            ${d.best_scenes.map(s => `<span class="badge">${esc(s)}</span>`).join("")}
          </div>
          <div class="card-sub">关联案例：${d.signature_cases.length ? d.signature_cases.map(x => `<code>${esc(x)}</code>`).join(" ") : "—"}</div>
          <div class="card-sub">禁拍运镜：${d.forbidden_camera_moves.length ? esc(d.forbidden_camera_moves.join(" / ")) : "—"}</div>
          <div class="mono-box">${esc(d.safe_prompt_core)}</div>
          <div class="card-actions">
            <button class="btn copy-core">📋 复制安全转译词</button>
            <button class="btn ${sel ? "added" : ""} pick-btn">${sel ? "✓ 已入选片篮" : "+ 加入选片篮"}</button>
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
      const tierMap = { T1_frame_verified: ["T1 逐帧实证", "green"], T2_video_analyzed: ["T2 实片分析", "cyan"], T3_secondary_research: ["T3 资料综述", ""] };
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
            <span class="badge gold">${"★".repeat(c.ai_replicability)} ${c.ai_replicability}/5</span>
          </div>
          <div class="badges">
            <span class="badge ${tCls}">${esc(tLbl)}</span>
            <span class="badge">${esc(c.primary_scene)}</span>
            ${c.director_dna_ref ? `<span class="badge gold">🧬 ${esc(c.director_dna_ref)}</span>` : ""}
          </div>
          <div class="card-sub">规范技法：${esc(c.techniques.join(" · ") || "—")}</div>
          <div class="badges">${c.tags.map(t => `<span class="badge">${esc(t)}</span>`).join("")}</div>
          <div class="card-actions">
            <button class="btn copy-cmd">📋 切片命令</button>
            <button class="btn ${sel ? "added" : ""} pick-btn">${sel ? "✓ 已入选片篮" : "+ 加入选片篮"}</button>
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
            ${k.ai_feasibility ? `<span class="badge gold">${"★".repeat(k.ai_feasibility)} ${k.ai_feasibility}/5</span>` : ""}
          </div>
          ${swHtml}
          <div class="card-sub">${esc(k.detail)}</div>
          ${k.prompt_tokens ? `<div class="mono-box">${esc(k.prompt_tokens)}</div>` : ""}
          <div class="card-actions">
            <button class="btn copy-tok">${k.prompt_tokens ? "📋 复制 Prompt" : "📋 复制配方 ID"}</button>
            <button class="btn ${sel ? "added" : ""} pick-btn">${sel ? "✓ 已入选片篮" : "+ 加入选片篮"}</button>
          </div>`;
        card.querySelector(".copy-tok").onclick = () => copyText(k.prompt_tokens || `${k.id} ${k.name}`, k.id);
        card.querySelector(".pick-btn").onclick = () => toggleBasket("craft", k);
        grid.appendChild(card);
      });
    } else {
      const merged = [
        ...DATA.anti_cases.map(a => ({ ...a, _kind: "anti" })),
        ...DATA.capsules.map(c => ({ ...c, _kind: "capsule" }))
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
        const sevCls = x.severity === "critical" ? "red" : "gold";
        card.innerHTML = `
          <div class="card-head">
            <div>
              <h3 class="card-title">${x._kind === "anti" ? "🔬" : "💊"} ${esc(x.id)} · ${esc(x.title)}</h3>
              <div class="card-sub">来源项目：${esc(x.evidence_project)}</div>
            </div>
            <span class="badge ${sevCls}">${esc(x.severity)}</span>
          </div>
          <div class="badges">
            ${x.trigger_phases.map(p => `<span class="badge cyan">P${esc(p)}</span>`).join("")}
            ${x.linter_rule && x.linter_rule !== "—" ? `<span class="badge red">Linter: ${esc(x.linter_rule)}</span>` : ""}
            ${(x.related_capsules || []).map(c => `<span class="badge">${esc(c)}</span>`).join("")}
          </div>
          <div class="mono-box">${esc(x.path)}</div>
          <div class="card-actions">
            <button class="btn copy-q">📋 复制检索命令</button>
          </div>`;
        card.querySelector(".copy-q").onclick = () => {
          const dom = x._kind === "anti" ? "anti-cases" : "capsules";
          copyText(`python scripts/kb_search.py --domain ${dom} "${x.id}"`, x.id + " 检索命令");
        };
        grid.appendChild(card);
      });
    }
    $("stats-line").textContent = `当前视图共展示 ${shown} 项结果（零外部 CDN · 本地全量索引）`;
  }

  document.querySelectorAll("#main-tabs .tab").forEach(btn => {
    btn.onclick = () => {
      document.querySelectorAll("#main-tabs .tab").forEach(b => b.classList.remove("active"));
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
    basket.directors = []; basket.cases = []; basket.craft = [];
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
    # Escape </script> inside embedded JSON safely
    json_str = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = HTML_TEMPLATE.replace("__GALLERY_DATA_JSON__", json_str)
    return html, data


def main():
    parser = argparse.ArgumentParser(
        description="Muse Video Skill — Compile static offline interactive Inspiration Gallery HTML"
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
            f"{c['craft']} craft, {c['anti_cases']} anti-cases, {c['capsules']} capsules)",
            file=sys.stderr,
        )
        return

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(
        f"✅ Muse Inspiration Gallery generated → {out}\n"
        f"   {c['directors']} directors · {c['cases']} cases · {c['craft']} craft · "
        f"{c['anti_cases']} anti-cases · {c['capsules']} capsules ({out.stat().st_size:,} bytes)",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
