#!/usr/bin/env python3
"""
Muse Video Skill — kb_search.py
Zero-dependency local knowledge-base search & role-scoped slice extractor.

Powered by Python stdlib SQLite FTS5 (BM25) with CJK bigram + English tokenization.
Replaces full-file scanning of 50KB+ INDEX.md and 30-67KB case files, cutting
Agent context consumption by >90%.

Usage:
  # 1. Search cases by natural language + filters
  python scripts/kb_search.py "东方奇境 流体 治愈" --scene studio-ad --top 5
  python scripts/kb_search.py "单一光源 巨物" --role dp --top 5

  # 2. Extract ONLY one role's section from a case (90%+ token savings)
  python scripts/kb_search.py --case PUDONG-CAT --role art-director --with-frames

  # 3. Query verified experience capsules by phase / model / keywords
  python scripts/kb_search.py --domain capsules --phase 6 --model google-flow-veo
  python scripts/kb_search.py --domain capsules "轨道 死胡同 滑行"

  # 4. Query controlled technique taxonomy (canonical + English + legacy aliases)
  python scripts/kb_search.py --domain taxonomy "对称"
  python scripts/kb_search.py --domain taxonomy --role dp

  # 5. Unified search across cases + capsules + taxonomy (supports --json)
  python scripts/kb_search.py --domain all "参考图 污染" --json
"""

import argparse
import csv
import json
import re
import sqlite3
import sys
from pathlib import Path
from typing import Optional

import yaml

VERSION = "0.4.0"

# ─── Role alias normalization & H2 heading mapping ───────────────────────────

ROLE_ALIASES = {
    "writer": "narrative",
    "narrative": "narrative",
    "叙事": "narrative",
    "编剧": "narrative",
    "dp": "cinematography",
    "cinematography": "cinematography",
    "camera": "cinematography",
    "摄影": "cinematography",
    "镜头": "cinematography",
    "art-director": "color",
    "art": "color",
    "ad": "color",
    "color": "color",
    "美术": "color",
    "色彩": "color",
    "vfx": "vfx",
    "特效": "vfx",
    "sound-designer": "sound",
    "sound": "sound",
    "audio": "sound",
    "声音": "sound",
    "creative": "creative",
    "创意": "creative",
    "广告": "creative",
    "director": "director",
    "summary": "director",
    "导演": "director",
    "editor": "editor",
    "剪辑": "editor",
    "continuity": "compiler",
    "continuity-supervisor": "compiler",
    "场记": "compiler",
    "compiler": "compiler",
    "编译": "compiler",
    "all": "all",
}

DIRECTOR_ROLE_SECTION_PATTERNS = {
    "director": [r"核心哲学与反误用", r"AI 复刻安全"],
    "narrative": [r"叙事与表演调度"],
    "cinematography": [r"摄影与运镜签名"],
    "color": [r"美术、色彩与材质基因"],
    "editor": [r"剪辑节奏与声音签名"],
    "sound": [r"剪辑节奏与声音签名"],
    "vfx": [r"美术、色彩与材质基因", r"AI 复刻安全"],
    "compiler": [r"AI 复刻安全"],
}

ROLE_SECTION_PATTERNS = {
    "narrative": [r"叙事技法"],
    "cinematography": [r"镜头语言"],
    "color": [r"色彩/美术", r"色彩与美术", r"美术"],
    "vfx": [r"特效语言", r"特效"],
    "sound": [r"声音设计", r"声音"],
    "creative": [r"创意策略", r"创意广告"],
}

SHOTLIST_SUBSECTION_PATTERNS = {
    "narrative": [r"叙事节奏", r"角色设计序列"],
    "cinematography": [r"镜头语言序列", r"角色设计序列"],
    "color": [r"色调\+场景搭建序列", r"角色设计序列"],
    "vfx": [r"特效序列"],
    "sound": [r"音效序列", r"角色设计序列"],
}

ROLE_DISPLAY = {
    "narrative": "叙事技法 (Writer)",
    "cinematography": "镜头语言 (DP)",
    "color": "色彩/美术 (Art Director)",
    "vfx": "特效语言 (VFX)",
    "sound": "声音设计 (Sound Designer)",
    "creative": "创意策略 (Creative)",
    "director": "导演总览 (Director)",
}

# ─── CJK Bigram + ASCII Tokenizer for SQLite FTS5 ────────────────────────────

_CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]+")
_ASCII_RE = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.\-]*")
_STOP_WORDS = {
    "的", "了", "和", "与", "在", "是", "有", "用", "对", "把", "被", "将", "为",
    "中", "上", "下", "及", "或", "等", "一个", "一种", "如何", "怎么",
    "the", "and", "for", "with", "from", "that", "this", "are", "into",
}


def tokenize_text(text: str) -> str:
    """Emit space-separated ASCII words + CJK bigrams & unigrams for FTS5."""
    if not text:
        return ""
    tokens: list[str] = []
    for m in _ASCII_RE.finditer(text):
        w = m.group(0).lower().strip("._-")
        if not w:
            continue
        tokens.append(w)
        # Also split hyphen/dot/underscore compound ids like google-flow-veo
        if "-" in w or "_" in w or "." in w:
            for part in re.split(r"[-_.]", w):
                if part and part != w:
                    tokens.append(part)
    for m in _CJK_RE.finditer(text):
        run = m.group(0)
        if len(run) == 1:
            tokens.append(run)
        else:
            for i in range(len(run) - 1):
                tokens.append(run[i : i + 2])
            for ch in run:
                tokens.append(ch)
    return " ".join(tokens)


def build_fts_query(raw_query: str) -> str:
    """Convert natural language query into a safe FTS5 OR expression favoring bigrams."""
    if not raw_query or not raw_query.strip():
        return ""
    terms: list[str] = []
    seen: set[str] = set()

    def _add(tok: str):
        tok = tok.strip()
        if not tok or tok in _STOP_WORDS or tok in seen:
            return
        seen.add(tok)
        escaped = tok.replace('"', '""')
        terms.append(f'"{escaped}"')

    for m in _ASCII_RE.finditer(raw_query):
        w = m.group(0).lower().strip("._-")
        if not w:
            continue
        _add(w)
        for part in re.split(r"[-_.]", w):
            if part and len(part) >= 2:
                _add(part)

    for m in _CJK_RE.finditer(raw_query):
        run = m.group(0)
        if len(run) == 1:
            _add(run)
        elif len(run) == 2:
            _add(run)
        else:
            for i in range(len(run) - 1):
                _add(run[i : i + 2])

    return " OR ".join(terms)


# ─── Markdown & Frontmatter Parsers ──────────────────────────────────────────

def parse_frontmatter_and_body(filepath: Path) -> tuple[Optional[dict], str]:
    """Extract YAML frontmatter dict and markdown body from a file."""
    content = filepath.read_text(encoding="utf-8").replace("\r\n", "\n")
    fm_start = -1
    for m in re.finditer(r"(?m)^---\s*$", content):
        pos = m.start()
        if pos == 0:
            fm_start = pos
            break
        before = content[:pos].rstrip()
        prev_line = before.split("\n")[-1] if before else ""
        if re.match(r"^# .+", prev_line):
            fm_start = pos
            break
    if fm_start == -1:
        return None, content

    fm_open_end = content.index("\n", fm_start) + 1
    rest = content[fm_open_end:]
    close_m = re.search(r"(?m)^---\s*$", rest)
    if not close_m:
        return None, content

    yaml_str = rest[: close_m.start()].strip()
    body = rest[close_m.end() :].lstrip("\n")
    try:
        fm = yaml.safe_load(yaml_str)
    except yaml.YAMLError:
        fm = None
    return (fm if isinstance(fm, dict) else None), body


def split_h2_sections(body: str) -> list[tuple[str, str]]:
    """Split markdown body into [(heading, section_text), ...] at H2 (## ) boundaries."""
    sections: list[tuple[str, str]] = []
    matches = list(re.finditer(r"(?m)^##\s+(.+)$", body))
    if not matches:
        return [("", body)]
    for i, m in enumerate(matches):
        heading = m.group(1).strip()
        start = m.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        sections.append((heading, body[start:end].strip()))
    return sections


def split_h3_sections(text: str) -> list[tuple[str, str]]:
    """Split a section into [(h3_heading, subtext), ...] at H3 (### ) boundaries."""
    subs: list[tuple[str, str]] = []
    matches = list(re.finditer(r"(?m)^###\s+(.+)$", text))
    for i, m in enumerate(matches):
        heading = m.group(1).strip()
        start = m.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        subs.append((heading, text[start:end].strip()))
    return subs


def _match_any(heading: str, patterns: list[str]) -> bool:
    return any(re.search(p, heading) for p in patterns)


# ─── Knowledge Base Loader & FTS5 Indexer ────────────────────────────────────

class MuseKnowledgeBase:
    """In-memory SQLite FTS5 knowledge base over cases, capsules, and taxonomy."""

    def __init__(self, skill_root: Path):
        self.skill_root = skill_root
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        self.cases: dict[str, dict] = {}
        self.capsules: dict[str, dict] = {}
        self.taxonomy_items: list[dict] = []
        self.craft_items: dict[str, dict] = {}
        self.directors: dict[str, dict] = {}
        self.anti_cases: dict[str, dict] = {}
        self.brand_kits: dict[str, dict] = {}
        self._init_schema()
        self._load_all()

    def _init_schema(self):
        cur = self.conn.cursor()
        cur.executescript(
            """
            CREATE VIRTUAL TABLE cases_fts USING fts5(
                case_id UNINDEXED,
                title_tok,
                tags_tok,
                techniques_tok,
                body_tok,
                tokenize='unicode61'
            );

            CREATE VIRTUAL TABLE sections_fts USING fts5(
                case_id UNINDEXED,
                role_key UNINDEXED,
                heading_tok,
                content_tok,
                tokenize='unicode61'
            );

            CREATE VIRTUAL TABLE capsules_fts USING fts5(
                cap_id UNINDEXED,
                title_tok,
                tags_tok,
                body_tok,
                tokenize='unicode61'
            );

            CREATE VIRTUAL TABLE taxonomy_fts USING fts5(
                tech_id UNINDEXED,
                role_key UNINDEXED,
                label_tok,
                alias_tok,
                desc_tok,
                tokenize='unicode61'
            );

            CREATE VIRTUAL TABLE craft_fts USING fts5(
                craft_id UNINDEXED,
                sub_domain UNINDEXED,
                title_tok,
                meta_tok,
                body_tok,
                tokenize='unicode61'
            );

            CREATE VIRTUAL TABLE directors_fts USING fts5(
                dir_id UNINDEXED,
                tier UNINDEXED,
                title_tok,
                alias_tok,
                body_tok,
                tokenize='unicode61'
            );

            CREATE VIRTUAL TABLE anti_cases_fts USING fts5(
                anti_id UNINDEXED,
                category UNINDEXED,
                title_tok,
                meta_tok,
                body_tok,
                tokenize='unicode61'
            );

            CREATE VIRTUAL TABLE brand_kits_fts USING fts5(
                bk_id UNINDEXED,
                title_tok,
                meta_tok,
                body_tok,
                tokenize='unicode61'
            );
            """
        )

    def _load_all(self):
        self._load_cases()
        self._load_capsules()
        self._load_taxonomy()
        self._load_craft()
        self._load_directors()
        self._load_anti_cases()
        self._load_brand_kits()

    def _load_cases(self):
        cases_dir = self.skill_root / "references" / "cases"
        if not cases_dir.exists():
            return
        cur = self.conn.cursor()
        for fp in sorted(cases_dir.glob("*.md")):
            if fp.name.startswith("_") or fp.name == "INDEX.md":
                continue
            fm, body = parse_frontmatter_and_body(fp)
            if not fm or not fm.get("id"):
                continue
            cid = str(fm["id"]).strip()
            sections = split_h2_sections(body)
            tech_dict = fm.get("techniques") or {}
            flat_techs: list[str] = []
            for r_techs in tech_dict.values():
                for t in (r_techs or []):
                    t_s = str(t).strip()
                    if t_s and t_s != "—":
                        flat_techs.append(t_s)

            has_shotlist = any("拉片附录" in h for h, _ in sections)
            frames_dir = cases_dir / "assets" / cid
            frame_files = sorted(frames_dir.glob("*.jpg")) if frames_dir.exists() else []

            record = {
                "id": cid,
                "name": str(fm.get("name", cid)),
                "type": str(fm.get("type", "")),
                "year": str(fm.get("year", "")),
                "director": str(fm.get("director", "—")),
                "primary_scene": str(fm.get("primary_scene", "")),
                "secondary_scene": str(fm.get("secondary_scene", "")),
                "evidence_tier": str(fm.get("evidence_tier", "") or ""),
                "ai_replicability": int(fm.get("ai_replicability") or 0),
                "director_dna_ref": str(fm.get("director_dna_ref", "") or ""),
                "tags": [str(x) for x in (fm.get("tags") or [])],
                "styles": [str(x) for x in (fm.get("styles") or [])],
                "techniques": tech_dict,
                "path": str(fp.relative_to(self.skill_root)).replace("\\", "/"),
                "size": fp.stat().st_size,
                "has_shotlist": has_shotlist,
                "frame_count": len(frame_files),
                "sections": sections,
                "body": body,
            }
            self.cases[cid] = record

            title_str = f"{cid} {record['name']} {record['director']} {record['primary_scene']} {record['secondary_scene']}"
            tags_str = " ".join(record["tags"] + record["styles"])
            tech_str = " ".join(flat_techs)

            # Avoid indexing massive raw shotlist frame tables as main body noise if present, keep prose
            prose_sections = [txt for h, txt in sections if "拉片附录" not in h]
            prose_body = "\n".join(prose_sections) if prose_sections else body

            cur.execute(
                "INSERT INTO cases_fts(case_id, title_tok, tags_tok, techniques_tok, body_tok) VALUES (?,?,?,?,?)",
                (
                    cid,
                    tokenize_text(title_str),
                    tokenize_text(tags_str),
                    tokenize_text(tech_str),
                    tokenize_text(prose_body),
                ),
            )

            # Index individual role sections for targeted role-boosted retrieval
            for heading, sec_text in sections:
                matched_role = "other"
                for rk, pats in ROLE_SECTION_PATTERNS.items():
                    if _match_any(heading, pats):
                        matched_role = rk
                        break
                cur.execute(
                    "INSERT INTO sections_fts(case_id, role_key, heading_tok, content_tok) VALUES (?,?,?,?)",
                    (cid, matched_role, tokenize_text(heading), tokenize_text(sec_text)),
                )

    def _load_capsules(self):
        cap_dir = self.skill_root / "references" / "capsules"
        if not cap_dir.exists():
            return
        cur = self.conn.cursor()
        for fp in sorted(cap_dir.glob("*.md")):
            if fp.name.startswith("_") or fp.name == "INDEX.md":
                continue
            fm, body = parse_frontmatter_and_body(fp)
            if not fm or not fm.get("id"):
                continue
            cid = str(fm["id"]).strip()
            sections = split_h2_sections(body)
            fix_rule = ""
            symptom = ""
            for h, txt in sections:
                if "可执行硬规则" in h or "Fix Rule" in h:
                    fix_rule = txt
                elif "典型症状" in h or "Symptom" in h:
                    symptom = txt

            record = {
                "id": cid,
                "title": str(fm.get("title", cid)),
                "severity": str(fm.get("severity", "medium")),
                "status": str(fm.get("status", "verified")),
                "trigger_phases": [str(p) for p in (fm.get("trigger_phases") or [])],
                "trigger_models": [str(m).lower() for m in (fm.get("trigger_models") or [])],
                "trigger_scenes": [str(s).lower() for s in (fm.get("trigger_scenes") or [])],
                "tags": [str(t) for t in (fm.get("tags") or [])],
                "evidence_project": str(fm.get("evidence_project", "—")),
                "date": str(fm.get("date", "")),
                "path": str(fp.relative_to(self.skill_root)).replace("\\", "/"),
                "symptom": symptom,
                "fix_rule": fix_rule,
                "body": body,
            }
            self.capsules[cid] = record

            cur.execute(
                "INSERT INTO capsules_fts(cap_id, title_tok, tags_tok, body_tok) VALUES (?,?,?,?)",
                (
                    cid,
                    tokenize_text(f"{cid} {record['title']}"),
                    tokenize_text(" ".join(record["tags"] + record["trigger_models"] + record["trigger_scenes"])),
                    tokenize_text(body),
                ),
            )

    def _load_taxonomy(self):
        tax_path = self.skill_root / "metadata" / "taxonomy.yaml"
        if not tax_path.exists():
            return
        data = yaml.safe_load(tax_path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("roles"), dict):
            return

        # Build reverse map from canonical label -> case_ids
        case_map: dict[tuple[str, str], list[str]] = {}
        for cid, c in self.cases.items():
            for rk, techs in (c.get("techniques") or {}).items():
                for t in (techs or []):
                    case_map.setdefault((rk, str(t).strip()), []).append(cid)

        cur = self.conn.cursor()
        for role_key, items in data["roles"].items():
            for it in (items or []):
                tid = str(it.get("id", ""))
                lbl = str(it.get("label", ""))
                en = str(it.get("en", ""))
                desc = str(it.get("desc", ""))
                aliases = [str(a) for a in (it.get("aliases") or [])]
                linked = sorted(case_map.get((role_key, lbl), []))
                rec = {
                    "id": tid,
                    "role": role_key,
                    "label": lbl,
                    "en": en,
                    "desc": desc,
                    "aliases": aliases,
                    "cases": linked,
                }
                self.taxonomy_items.append(rec)
                cur.execute(
                    "INSERT INTO taxonomy_fts(tech_id, role_key, label_tok, alias_tok, desc_tok) VALUES (?,?,?,?,?)",
                    (
                        tid,
                        role_key,
                        tokenize_text(f"{lbl} {en}"),
                        tokenize_text(" ".join(aliases)),
                        tokenize_text(desc),
                    ),
                )

    def _load_craft(self):
        """Load structured CSV/YAML atomic craft recipes from references/craft/."""
        craft_dir = self.skill_root / "references" / "craft"
        if not craft_dir.exists():
            return
        cur = self.conn.cursor()

        csv_specs = [
            ("shot", craft_dir / "shot-recipes.csv"),
            ("lighting", craft_dir / "lighting-recipes.csv"),
            ("look", craft_dir / "look-recipes.csv"),
        ]
        for sub, fp in csv_specs:
            if not fp.exists():
                continue
            with fp.open("r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    cid = (row.get("id") or "").strip()
                    if not cid:
                        continue
                    ai_feas = None
                    if row.get("ai_feasibility"):
                        try:
                            ai_feas = int(str(row["ai_feasibility"]).strip())
                        except ValueError:
                            ai_feas = None
                    scenes = [s.strip().lower() for s in (row.get("scene_fit") or "").split("|") if s.strip()]
                    rec = {
                        "id": cid,
                        "sub": sub,
                        "name": (row.get("name") or cid).strip(),
                        "scene_fit": scenes,
                        "mood": (row.get("mood") or "").strip(),
                        "ai_feasibility": ai_feas,
                        "fields": {k: (v or "").strip() for k, v in row.items() if k not in ("id", "name")},
                        "source": str(fp.relative_to(self.skill_root)).replace("\\", "/"),
                    }
                    self.craft_items[cid] = rec
                    title_s = f"{cid} {rec['name']} {row.get('category', '')} {row.get('style_family', '')}"
                    meta_s = f"{row.get('scene_fit', '')} {row.get('mood', '')} {row.get('shot_type', '')} {row.get('movement', '')} {row.get('ref_cases', '')}"
                    body_s = " ".join(v for v in rec["fields"].values())
                    cur.execute(
                        "INSERT INTO craft_fts(craft_id, sub_domain, title_tok, meta_tok, body_tok) VALUES (?,?,?,?,?)",
                        (cid, sub, tokenize_text(title_s), tokenize_text(meta_s), tokenize_text(body_s)),
                    )

        hooks_fp = craft_dir / "hook-beat-blueprints.yaml"
        if hooks_fp.exists():
            data = yaml.safe_load(hooks_fp.read_text(encoding="utf-8")) or {}
            for h in (data.get("hooks") or []):
                cid = str(h.get("id", "")).strip()
                if not cid:
                    continue
                scenes = [str(s).lower() for s in (h.get("best_for") or [])]
                rec = {
                    "id": cid,
                    "sub": "hooks",
                    "name": str(h.get("name", cid)),
                    "scene_fit": scenes,
                    "mood": str(h.get("en", "")),
                    "ai_feasibility": None,
                    "fields": {
                        "en": str(h.get("en", "")),
                        "duration_s": str(h.get("duration_s", "")),
                        "mechanism": str(h.get("mechanism", "")),
                        "anti_slop_note": str(h.get("anti_slop_note", "")),
                        "example_cases": "|".join(str(x) for x in (h.get("example_cases") or [])),
                    },
                    "source": str(hooks_fp.relative_to(self.skill_root)).replace("\\", "/"),
                }
                self.craft_items[cid] = rec
                cur.execute(
                    "INSERT INTO craft_fts(craft_id, sub_domain, title_tok, meta_tok, body_tok) VALUES (?,?,?,?,?)",
                    (
                        cid,
                        "hooks",
                        tokenize_text(f"{cid} {rec['name']} {rec['mood']}"),
                        tokenize_text(" ".join(scenes + (h.get("example_cases") or []))),
                        tokenize_text(f"{rec['fields']['mechanism']} {rec['fields']['anti_slop_note']}"),
                    ),
                )
            for b in (data.get("beat_blueprints") or []):
                cid = str(b.get("id", "")).strip()
                if not cid:
                    continue
                beats_txt = " ; ".join(f"{x.get('range')} {x.get('role')}({x.get('value_shift')})" for x in (b.get("beats") or []))
                rec = {
                    "id": cid,
                    "sub": "hooks",
                    "name": str(b.get("name", cid)),
                    "scene_fit": ["studio-ad", "product-demo", "city-culture", "narrative-short", "saas-launch"],
                    "mood": f"{b.get('duration_s', '')}s",
                    "ai_feasibility": None,
                    "fields": {
                        "duration_s": str(b.get("duration_s", "")),
                        "target_shots": str(b.get("target_shots", "")),
                        "beats": beats_txt,
                    },
                    "source": str(hooks_fp.relative_to(self.skill_root)).replace("\\", "/"),
                }
                self.craft_items[cid] = rec
                cur.execute(
                    "INSERT INTO craft_fts(craft_id, sub_domain, title_tok, meta_tok, body_tok) VALUES (?,?,?,?,?)",
                    (cid, "hooks", tokenize_text(f"{cid} {rec['name']}"), tokenize_text(str(b.get("target_shots", ""))), tokenize_text(beats_txt)),
                )

    def _load_directors(self):
        dir_root = self.skill_root / "references" / "directors"
        if not dir_root.exists():
            return
        cur = self.conn.cursor()
        for fp in sorted(dir_root.glob("*.md")):
            if fp.name.startswith("_") or fp.name == "INDEX.md":
                continue
            fm, body = parse_frontmatter_and_body(fp)
            if not fm or not fm.get("id"):
                continue
            did = str(fm["id"]).strip()
            sections = split_h2_sections(body)
            rec = {
                "id": did,
                "name": str(fm.get("name", did)),
                "en_name": str(fm.get("en_name", "")),
                "tier": str(fm.get("tier", "auteur")),
                "aliases": [str(a) for a in (fm.get("aliases") or [])],
                "signature_cases": [str(c) for c in (fm.get("signature_cases") or [])],
                "ai_replicability": int(fm.get("ai_replicability") or 4),
                "best_scenes": [str(s).lower() for s in (fm.get("best_scenes") or [])],
                "avoid_scenes": [str(s).lower() for s in (fm.get("avoid_scenes") or [])],
                "craft_refs": [str(x) for x in (fm.get("craft_refs") or [])],
                "forbidden_camera_moves": [str(m) for m in (fm.get("forbidden_camera_moves") or [])],
                "safe_prompt_core": str(fm.get("safe_prompt_core", "")),
                "evidence_status": str(fm.get("evidence_status", "seed_curated")),
                "path": str(fp.relative_to(self.skill_root)).replace("\\", "/"),
                "size": fp.stat().st_size,
                "sections": sections,
                "body": body,
            }
            self.directors[did] = rec
            title_s = f"{did} {rec['name']} {rec['en_name']} {rec['tier']}"
            alias_s = " ".join(rec["aliases"] + rec["signature_cases"] + rec["best_scenes"])
            cur.execute(
                "INSERT INTO directors_fts(dir_id, tier, title_tok, alias_tok, body_tok) VALUES (?,?,?,?,?)",
                (did, rec["tier"], tokenize_text(title_s), tokenize_text(alias_s), tokenize_text(body)),
            )

    def _load_anti_cases(self):
        anti_root = self.skill_root / "references" / "cases" / "anti-cases"
        if not anti_root.exists():
            return
        cur = self.conn.cursor()
        for fp in sorted(anti_root.glob("*.md")):
            if fp.name.startswith("_") or fp.name == "INDEX.md":
                continue
            fm, body = parse_frontmatter_and_body(fp)
            if not fm or not fm.get("id"):
                continue
            aid = str(fm["id"]).strip()
            sections = split_h2_sections(body)
            fix_block = ""
            for h, txt in sections:
                if "修正后对照" in h or "After" in h:
                    fix_block = txt
                    break
            rec = {
                "id": aid,
                "title": str(fm.get("title", aid)),
                "severity": str(fm.get("severity", "high")),
                "category": str(fm.get("category", "")),
                "trigger_phases": [str(p) for p in (fm.get("trigger_phases") or [])],
                "trigger_models": [str(m).lower() for m in (fm.get("trigger_models") or [])],
                "related_capsules": [str(c) for c in (fm.get("related_capsules") or [])],
                "linter_rule": str(fm.get("linter_rule", "—") or "—"),
                "evidence_project": str(fm.get("evidence_project", "—")),
                "path": str(fp.relative_to(self.skill_root)).replace("\\", "/"),
                "fix_block": fix_block,
                "body": body,
            }
            self.anti_cases[aid] = rec
            meta_s = " ".join(rec["trigger_models"] + rec["related_capsules"] + [rec["linter_rule"], rec["category"], rec["evidence_project"]])
            cur.execute(
                "INSERT INTO anti_cases_fts(anti_id, category, title_tok, meta_tok, body_tok) VALUES (?,?,?,?,?)",
                (aid, rec["category"], tokenize_text(f"{aid} {rec['title']}"), tokenize_text(meta_s), tokenize_text(body)),
            )

    def _load_brand_kits(self):
        bk_root = self.skill_root / "references" / "brand-kits"
        if not bk_root.exists():
            return
        cur = self.conn.cursor()
        for fp in sorted(bk_root.glob("*.md")):
            if fp.name.startswith("_") or fp.name == "INDEX.md":
                continue
            fm, body = parse_frontmatter_and_body(fp)
            if not fm or not fm.get("id"):
                continue
            bid = str(fm["id"]).strip()
            rec = {
                "id": bid,
                "brand_name": str(fm.get("brand_name", bid)),
                "industry": str(fm.get("industry", "")),
                "default_scene": str(fm.get("default_scene", "")),
                "default_style_dna": fm.get("default_style_dna") or [],
                "palette": fm.get("palette") or {},
                "voice_profile": fm.get("voice_profile") or {},
                "forbidden_visuals": fm.get("forbidden_visuals") or [],
                "logo_guard": str(fm.get("logo_guard", "")),
                "historical_campaigns": [str(x) for x in (fm.get("historical_campaigns") or [])],
                "path": str(fp.relative_to(self.skill_root)).replace("\\", "/"),
                "body": body,
            }
            self.brand_kits[bid] = rec
            meta_s = f"{rec['industry']} {rec['default_scene']} {' '.join(rec['historical_campaigns'])}"
            cur.execute(
                "INSERT INTO brand_kits_fts(bk_id, title_tok, meta_tok, body_tok) VALUES (?,?,?,?)",
                (bid, tokenize_text(f"{bid} {rec['brand_name']}"), tokenize_text(meta_s), tokenize_text(body)),
            )

    # ─── Search Operations ───────────────────────────────────────────────────

    def search_cases(
        self,
        query: str = "",
        scene: Optional[str] = None,
        case_type: Optional[str] = None,
        style: Optional[str] = None,
        role: Optional[str] = None,
        tier: Optional[str] = None,
        top: int = 5,
    ) -> list[dict]:
        """Search cases using BM25 over title/tags/canonical techniques/body + structured filters."""
        norm_role = ROLE_ALIASES.get(role.lower(), role.lower()) if role else None
        fts_q = build_fts_query(query)

        scores: dict[str, float] = {}
        if fts_q:
            # BM25 returns negative scores (more negative = better match); invert to positive
            rows = self.conn.execute(
                """
                SELECT case_id, -bm25(cases_fts, 4.0, 3.5, 3.0, 1.0) AS score
                FROM cases_fts
                WHERE cases_fts MATCH ?
                ORDER BY score DESC
                """,
                (fts_q,),
            ).fetchall()
            for r in rows:
                scores[r["case_id"]] = float(r["score"])

            # Boost if matching specifically inside the requested role section
            if norm_role and norm_role in ROLE_SECTION_PATTERNS:
                sec_rows = self.conn.execute(
                    """
                    SELECT case_id, -bm25(sections_fts, 2.0, 1.5) AS score
                    FROM sections_fts
                    WHERE role_key = ? AND sections_fts MATCH ?
                    """,
                    (norm_role, fts_q),
                ).fetchall()
                for sr in sec_rows:
                    cid = sr["case_id"]
                    scores[cid] = scores.get(cid, 0.0) + float(sr["score"]) * 1.5
        else:
            for cid in self.cases:
                scores[cid] = 1.0

        results = []
        for cid, base_score in scores.items():
            c = self.cases.get(cid)
            if not c:
                continue
            if case_type and c["type"].lower() != case_type.lower():
                continue
            if style and style.lower() not in [s.lower() for s in c["styles"]]:
                continue
            if tier and not c["evidence_tier"].upper().startswith(tier.upper()):
                continue

            final_score = base_score
            if scene:
                sc = scene.lower()
                if c["primary_scene"].lower() == sc:
                    final_score *= 1.35
                elif c["secondary_scene"].lower() == sc:
                    final_score *= 1.1
                else:
                    continue

            # Small quality boost for T1 frame-verified cases
            if c["evidence_tier"] == "T1_frame_verified":
                final_score *= 1.15

            # Pick most relevant techniques to display
            if norm_role and norm_role in c["techniques"]:
                shown_techs = c["techniques"][norm_role]
            else:
                shown_techs = []
                for rk in ("narrative", "cinematography", "color", "vfx", "sound", "creative"):
                    shown_techs.extend(c["techniques"].get(rk) or [])
                shown_techs = shown_techs[:6]

            # Extract concise applicability tip if available
            applicability = ""
            for h, txt in c["sections"]:
                if "适用提示" in h:
                    lines = [ln.strip() for ln in txt.splitlines() if ln.strip().startswith("- **最佳匹配")]
                    if lines:
                        applicability = lines[0].lstrip("- ").strip()
                    break

            results.append(
                {
                    "id": cid,
                    "name": c["name"],
                    "type": c["type"],
                    "year": c["year"],
                    "primary_scene": c["primary_scene"],
                    "secondary_scene": c["secondary_scene"],
                    "evidence_tier": c["evidence_tier"] or "—",
                    "ai_replicability": c["ai_replicability"],
                    "director_dna_ref": c["director_dna_ref"],
                    "has_shotlist": c["has_shotlist"],
                    "frame_count": c["frame_count"],
                    "styles": c["styles"],
                    "techniques": shown_techs,
                    "applicability": applicability,
                    "path": c["path"],
                    "score": round(final_score, 3),
                    "slice_cmd": f"python scripts/kb_search.py --case {cid} --role {norm_role or 'director'}",
                }
            )

        results.sort(key=lambda x: (-x["score"], x["id"]))
        return results[:top]

    def search_brand_kits(self, query: str = "", scene: Optional[str] = None, top: int = 5) -> list[dict]:
        """Search reusable Brand Kits under references/brand-kits/."""
        fts_q = build_fts_query(query)
        scores: dict[str, float] = {}
        if fts_q:
            rows = self.conn.execute(
                """
                SELECT bk_id, -bm25(brand_kits_fts, 4.0, 3.0, 1.0) AS score
                FROM brand_kits_fts
                WHERE brand_kits_fts MATCH ?
                ORDER BY score DESC
                """,
                (fts_q,),
            ).fetchall()
            for r in rows:
                scores[r["bk_id"]] = float(r["score"])
        else:
            for bid in self.brand_kits:
                scores[bid] = 1.0

        results = []
        for bid, sc in scores.items():
            bk = self.brand_kits.get(bid)
            if not bk:
                continue
            if scene and bk["default_scene"].lower() != scene.lower():
                continue
            results.append({
                "id": bid,
                "brand_name": bk["brand_name"],
                "industry": bk["industry"],
                "default_scene": bk["default_scene"],
                "default_style_dna": bk["default_style_dna"],
                "palette": bk["palette"],
                "logo_guard": bk["logo_guard"],
                "historical_campaigns": bk["historical_campaigns"],
                "path": bk["path"],
                "score": round(sc, 3),
            })
        results.sort(key=lambda x: (-x["score"], x["id"]))
        return results[:top]

    def extract_case_slice(self, case_id: str, role: str = "director", with_frames: bool = False) -> Optional[dict]:
        """Extract ONLY the requested role's slice from a case file (saves >90% context)."""
        # Case-insensitive lookup
        c = self.cases.get(case_id)
        if not c:
            for k, v in self.cases.items():
                if k.lower() == case_id.lower():
                    c = v
                    break
        if not c:
            return None

        norm_role = ROLE_ALIASES.get(role.lower(), role.lower())
        parts: list[str] = []

        # Compact header
        header_lines = [
            f"# {c['id']} — {c['name']}",
            f"- **类型**：`{c['type']}` ｜ **年份**：{c['year']} ｜ **场景**：`{c['primary_scene']}` / `{c['secondary_scene']}` ｜ **证据等级**：`{c['evidence_tier'] or '未评级'}`",
            f"- **风格**：{', '.join(c['styles']) or '—'}",
            f"- **来源文件**：`{c['path']}`（原文 {c['size']:,} bytes）",
        ]
        if norm_role in c["techniques"] and c["techniques"][norm_role]:
            header_lines.append(f"- **本角色规范技法**：{', '.join(c['techniques'][norm_role])}")
        parts.append("\n".join(header_lines))

        if norm_role == "all":
            parts.append(c["body"])
        elif norm_role == "director":
            for h, txt in c["sections"]:
                if any(k in h for k in ("元信息", "技法标签", "适用提示", "创意策略")):
                    parts.append(txt)
        else:
            pats = ROLE_SECTION_PATTERNS.get(norm_role, [])
            for h, txt in c["sections"]:
                if _match_any(h, pats) or "适用提示" in h:
                    parts.append(txt)
                elif "拉片附录" in h:
                    sub_pats = SHOTLIST_SUBSECTION_PATTERNS.get(norm_role, [])
                    for sh, stxt in split_h3_sections(txt):
                        if _match_any(sh, sub_pats) or (with_frames and "分镜精选帧" in sh):
                            parts.append(stxt)

        slice_text = "\n\n---\n\n".join(parts)
        saved_pct = round(max(0.0, (1.0 - len(slice_text.encode("utf-8")) / max(1, c["size"])) * 100.0), 1)
        return {
            "id": c["id"],
            "role": norm_role,
            "role_display": ROLE_DISPLAY.get(norm_role, norm_role),
            "full_bytes": c["size"],
            "slice_bytes": len(slice_text.encode("utf-8")),
            "saved_percent": saved_pct,
            "has_shotlist": c["has_shotlist"],
            "frame_count": c["frame_count"],
            "content": slice_text,
        }

    def search_capsules(
        self,
        query: str = "",
        phase: Optional[str] = None,
        model: Optional[str] = None,
        scene: Optional[str] = None,
        severity: Optional[str] = None,
        top: int = 5,
    ) -> list[dict]:
        """Search & filter verified battle-tested pitfall capsules."""
        fts_q = build_fts_query(query)
        scores: dict[str, float] = {}
        if fts_q:
            rows = self.conn.execute(
                """
                SELECT cap_id, -bm25(capsules_fts, 4.0, 3.0, 1.0) AS score
                FROM capsules_fts
                WHERE capsules_fts MATCH ?
                ORDER BY score DESC
                """,
                (fts_q,),
            ).fetchall()
            for r in rows:
                scores[r["cap_id"]] = float(r["score"])
        else:
            for cid in self.capsules:
                scores[cid] = 1.0

        sev_boost = {"critical": 1.4, "high": 1.15, "medium": 1.0}
        results = []
        for cid, base_score in scores.items():
            cap = self.capsules.get(cid)
            if not cap:
                continue
            if phase:
                p_clean = str(phase).lstrip("pP")
                if p_clean not in cap["trigger_phases"]:
                    continue
            if model:
                m_low = model.lower()
                if "all" not in cap["trigger_models"] and not any(
                    m_low in tm or tm in m_low for tm in cap["trigger_models"]
                ):
                    continue
            if scene:
                s_low = scene.lower()
                if "all" not in cap["trigger_scenes"] and s_low not in cap["trigger_scenes"]:
                    continue
            if severity and cap["severity"].lower() != severity.lower():
                continue

            final_score = base_score * sev_boost.get(cap["severity"], 1.0)
            results.append(
                {
                    "id": cid,
                    "title": cap["title"],
                    "severity": cap["severity"],
                    "trigger_phases": cap["trigger_phases"],
                    "trigger_models": cap["trigger_models"],
                    "evidence_project": cap["evidence_project"],
                    "path": cap["path"],
                    "fix_rule": cap["fix_rule"],
                    "score": round(final_score, 3),
                }
            )

        results.sort(key=lambda x: (-x["score"], x["id"]))
        return results[:top]

    def search_brand_kits(self, query: str = "", scene: Optional[str] = None, top: int = 5) -> list[dict]:
        """Search reusable Brand Kits under references/brand-kits/."""
        fts_q = build_fts_query(query)
        scores: dict[str, float] = {}
        if fts_q:
            rows = self.conn.execute(
                """
                SELECT bk_id, -bm25(brand_kits_fts, 4.0, 3.0, 1.0) AS score
                FROM brand_kits_fts
                WHERE brand_kits_fts MATCH ?
                ORDER BY score DESC
                """,
                (fts_q,),
            ).fetchall()
            for r in rows:
                scores[r["bk_id"]] = float(r["score"])
        else:
            for bid in self.brand_kits:
                scores[bid] = 1.0

        results = []
        for bid, sc in scores.items():
            bk = self.brand_kits.get(bid)
            if not bk:
                continue
            if scene and bk["default_scene"].lower() != scene.lower():
                continue
            results.append({
                "id": bid,
                "brand_name": bk["brand_name"],
                "industry": bk["industry"],
                "default_scene": bk["default_scene"],
                "default_style_dna": bk["default_style_dna"],
                "palette": bk["palette"],
                "logo_guard": bk["logo_guard"],
                "historical_campaigns": bk["historical_campaigns"],
                "path": bk["path"],
                "score": round(sc, 3),
            })
        results.sort(key=lambda x: (-x["score"], x["id"]))
        return results[:top]

    def search_taxonomy(self, query: str = "", role: Optional[str] = None, top: int = 10) -> list[dict]:
        """Search controlled canonical techniques by Chinese label, English term, or legacy alias."""
        norm_role = ROLE_ALIASES.get(role.lower(), role.lower()) if role else None
        fts_q = build_fts_query(query)
        by_id = {it["id"]: it for it in self.taxonomy_items}
        results = []

        if fts_q:
            if norm_role and norm_role in ROLE_SECTION_PATTERNS:
                rows = self.conn.execute(
                    """
                    SELECT tech_id, -bm25(taxonomy_fts, 4.0, 3.0, 1.5) AS score
                    FROM taxonomy_fts
                    WHERE role_key = ? AND taxonomy_fts MATCH ?
                    ORDER BY score DESC
                    """,
                    (norm_role, fts_q),
                ).fetchall()
            else:
                rows = self.conn.execute(
                    """
                    SELECT tech_id, -bm25(taxonomy_fts, 4.0, 3.0, 1.5) AS score
                    FROM taxonomy_fts
                    WHERE taxonomy_fts MATCH ?
                    ORDER BY score DESC
                    """,
                    (fts_q,),
                ).fetchall()
            for r in rows:
                it = by_id.get(r["tech_id"])
                if it:
                    results.append({**it, "score": round(float(r["score"]), 3)})
        else:
            for it in self.taxonomy_items:
                if norm_role and norm_role in ROLE_SECTION_PATTERNS and it["role"] != norm_role:
                    continue
                results.append({**it, "score": float(len(it["cases"]))})
            results.sort(key=lambda x: (-len(x["cases"]), x["role"], x["label"]))

        return results[:top]

    def search_craft(
        self,
        query: str = "",
        sub: Optional[str] = None,
        scene: Optional[str] = None,
        ai_min: Optional[int] = None,
        top: int = 6,
    ) -> list[dict]:
        """Search atomic cinema craft recipes (shot / lighting / look / hooks)."""
        fts_q = build_fts_query(query)
        scores: dict[str, float] = {}
        if fts_q:
            if sub:
                rows = self.conn.execute(
                    """
                    SELECT craft_id, -bm25(craft_fts, 4.0, 3.0, 1.5) AS score
                    FROM craft_fts
                    WHERE sub_domain = ? AND craft_fts MATCH ?
                    ORDER BY score DESC
                    """,
                    (sub.lower(), fts_q),
                ).fetchall()
            else:
                rows = self.conn.execute(
                    """
                    SELECT craft_id, -bm25(craft_fts, 4.0, 3.0, 1.5) AS score
                    FROM craft_fts
                    WHERE craft_fts MATCH ?
                    ORDER BY score DESC
                    """,
                    (fts_q,),
                ).fetchall()
            for r in rows:
                scores[r["craft_id"]] = float(r["score"])
        else:
            for cid in self.craft_items:
                scores[cid] = 1.0

        results = []
        for cid, base_score in scores.items():
            it = self.craft_items.get(cid)
            if not it:
                continue
            if sub and it["sub"] != sub.lower():
                continue
            if scene and it["scene_fit"] and scene.lower() not in it["scene_fit"]:
                continue
            if ai_min is not None:
                if it["ai_feasibility"] is None or it["ai_feasibility"] < ai_min:
                    continue
            results.append({**it, "score": round(base_score, 3)})

        results.sort(key=lambda x: (-x["score"], -(x["ai_feasibility"] or 0), x["id"]))
        return results[:top]

    def search_directors(
        self,
        query: str = "",
        tier: Optional[str] = None,
        scene: Optional[str] = None,
        ai_min: Optional[int] = None,
        top: int = 5,
    ) -> list[dict]:
        """Search Director Style DNA profiles by keywords, tier, scene fit, or AI replicability."""
        fts_q = build_fts_query(query)
        scores: dict[str, float] = {}
        if fts_q:
            rows = self.conn.execute(
                """
                SELECT dir_id, -bm25(directors_fts, 4.5, 3.5, 1.2) AS score
                FROM directors_fts
                WHERE directors_fts MATCH ?
                ORDER BY score DESC
                """,
                (fts_q,),
            ).fetchall()
            for r in rows:
                scores[r["dir_id"]] = float(r["score"])
        else:
            for did in self.directors:
                scores[did] = 1.0

        results = []
        for did, base_score in scores.items():
            d = self.directors.get(did)
            if not d:
                continue
            if tier and d["tier"].lower() != tier.lower():
                continue
            if scene and d["best_scenes"] and scene.lower() not in d["best_scenes"]:
                continue
            if ai_min is not None and d["ai_replicability"] < ai_min:
                continue
            results.append(
                {
                    "id": did,
                    "name": d["name"],
                    "en_name": d["en_name"],
                    "tier": d["tier"],
                    "ai_replicability": d["ai_replicability"],
                    "evidence_status": d["evidence_status"],
                    "best_scenes": d["best_scenes"],
                    "signature_cases": d["signature_cases"],
                    "forbidden_camera_moves": d["forbidden_camera_moves"],
                    "safe_prompt_core": d["safe_prompt_core"],
                    "path": d["path"],
                    "score": round(base_score, 3),
                    "slice_cmd": f"python scripts/kb_search.py --director {did} --role dp",
                }
            )
        results.sort(key=lambda x: (-x["score"], -x["ai_replicability"], x["id"]))
        return results[:top]

    def extract_director_slice(self, director_id: str, role: str = "director") -> Optional[dict]:
        """Extract ONLY the requested role's DNA section from a Director Style DNA file."""
        d = self.directors.get(director_id)
        if not d:
            for k, v in self.directors.items():
                if k.lower() == director_id.lower():
                    d = v
                    break
        if not d:
            return None

        norm_role = ROLE_ALIASES.get(role.lower(), role.lower())
        parts: list[str] = [
            "\n".join([
                f"# 导演风格 DNA：{d['name']} ({d['en_name']}) [`{d['id']}`]",
                f"- **分类**：`{d['tier']}` ｜ **AI 可拍度**：{d['ai_replicability']}/5 ｜ **校准状态**：`{d['evidence_status']}`",
                f"- **最适场景**：{', '.join(d['best_scenes']) or '—'} ｜ **关联案例**：{', '.join(d['signature_cases']) or '—'}",
                f"- **去导演名安全转译词**：`{d['safe_prompt_core']}`",
                f"- **来源文件**：`{d['path']}`（原文 {d['size']:,} bytes）",
            ])
        ]

        if norm_role == "all":
            parts.append(d["body"])
        else:
            pats = DIRECTOR_ROLE_SECTION_PATTERNS.get(norm_role, DIRECTOR_ROLE_SECTION_PATTERNS["director"])
            for h, txt in d["sections"]:
                if _match_any(h, pats):
                    parts.append(txt)

        slice_text = "\n\n---\n\n".join(parts)
        saved_pct = round(max(0.0, (1.0 - len(slice_text.encode("utf-8")) / max(1, d["size"])) * 100.0), 1)
        return {
            "id": d["id"],
            "name": d["name"],
            "role": norm_role,
            "full_bytes": d["size"],
            "slice_bytes": len(slice_text.encode("utf-8")),
            "saved_percent": saved_pct,
            "safe_prompt_core": d["safe_prompt_core"],
            "forbidden_camera_moves": d["forbidden_camera_moves"],
            "content": slice_text,
        }

    def search_anti_cases(
        self,
        query: str = "",
        phase: Optional[str] = None,
        model: Optional[str] = None,
        severity: Optional[str] = None,
        top: int = 5,
    ) -> list[dict]:
        """Search forensic anti-cases (real AI production failure postmortems)."""
        fts_q = build_fts_query(query)
        scores: dict[str, float] = {}
        if fts_q:
            rows = self.conn.execute(
                """
                SELECT anti_id, -bm25(anti_cases_fts, 4.0, 3.0, 1.0) AS score
                FROM anti_cases_fts
                WHERE anti_cases_fts MATCH ?
                ORDER BY score DESC
                """,
                (fts_q,),
            ).fetchall()
            for r in rows:
                scores[r["anti_id"]] = float(r["score"])
        else:
            for aid in self.anti_cases:
                scores[aid] = 1.0

        results = []
        for aid, base_score in scores.items():
            ac = self.anti_cases.get(aid)
            if not ac:
                continue
            if phase and str(phase).lstrip("pP") not in ac["trigger_phases"]:
                continue
            if model:
                m_low = model.lower()
                if "all" not in ac["trigger_models"] and not any(
                    m_low in tm or tm in m_low for tm in ac["trigger_models"]
                ):
                    continue
            if severity and ac["severity"].lower() != severity.lower():
                continue
            results.append(
                {
                    "id": aid,
                    "title": ac["title"],
                    "severity": ac["severity"],
                    "category": ac["category"],
                    "trigger_phases": ac["trigger_phases"],
                    "trigger_models": ac["trigger_models"],
                    "related_capsules": ac["related_capsules"],
                    "linter_rule": ac["linter_rule"],
                    "evidence_project": ac["evidence_project"],
                    "path": ac["path"],
                    "fix_block": ac["fix_block"],
                    "score": round(base_score, 3),
                }
            )
        results.sort(key=lambda x: (-x["score"], x["id"]))
        return results[:top]

    def search_brand_kits(self, query: str = "", scene: Optional[str] = None, top: int = 5) -> list[dict]:
        """Search reusable Brand Kits under references/brand-kits/."""
        fts_q = build_fts_query(query)
        scores: dict[str, float] = {}
        if fts_q:
            rows = self.conn.execute(
                """
                SELECT bk_id, -bm25(brand_kits_fts, 4.0, 3.0, 1.0) AS score
                FROM brand_kits_fts
                WHERE brand_kits_fts MATCH ?
                ORDER BY score DESC
                """,
                (fts_q,),
            ).fetchall()
            for r in rows:
                scores[r["bk_id"]] = float(r["score"])
        else:
            for bid in self.brand_kits:
                scores[bid] = 1.0

        results = []
        for bid, sc in scores.items():
            bk = self.brand_kits.get(bid)
            if not bk:
                continue
            if scene and bk["default_scene"].lower() != scene.lower():
                continue
            results.append({
                "id": bid,
                "brand_name": bk["brand_name"],
                "industry": bk["industry"],
                "default_scene": bk["default_scene"],
                "default_style_dna": bk["default_style_dna"],
                "palette": bk["palette"],
                "logo_guard": bk["logo_guard"],
                "historical_campaigns": bk["historical_campaigns"],
                "path": bk["path"],
                "score": round(sc, 3),
            })
        results.sort(key=lambda x: (-x["score"], x["id"]))
        return results[:top]


# ─── CLI Output Formatters ───────────────────────────────────────────────────

def print_case_results(results: list[dict]):
    if not results:
        print("未命中匹配案例。尝试放宽 --scene / --style 过滤条件或精简关键词。")
        return
    print(f"🎯 命中 {len(results)} 个案例（按 BM25 相关性排序）：\n")
    for idx, r in enumerate(results, 1):
        shot_badge = f" ｜ 🎞 拉片+{r['frame_count']}帧" if r["has_shotlist"] else ""
        tier_badge = f" ｜ {r['evidence_tier']}" if r["evidence_tier"] != "—" else ""
        print(f"{idx}. **{r['id']}** — {r['name']} (`{r['type']}` · `{r['primary_scene']}`{tier_badge}{shot_badge}) [score={r['score']}]")
        if r["techniques"]:
            print(f"   技法：{', '.join(r['techniques'][:6])}")
        if r["applicability"]:
            print(f"   {r['applicability']}")
        print(f"   按角色切片读取：`{r['slice_cmd']}`\n")


def print_capsule_results(results: list[dict]):
    if not results:
        print("未命中匹配的实战避坑胶囊。")
        return
    sev_icon = {"critical": "🔴", "high": "🟠", "medium": "🟡"}
    print(f"💊 命中 {len(results)} 条实战避坑经验胶囊：\n")
    for r in results:
        icon = sev_icon.get(r["severity"], "•")
        phases = ", ".join(f"P{p}" for p in r["trigger_phases"])
        models = ", ".join(r["trigger_models"])
        print(f"{icon} **{r['id']}** — {r['title']} (`{phases}` ｜ 模型：`{models}` ｜ 来源：`{r['evidence_project']}`)")
        if r["fix_rule"]:
            # Print compact fix rules directly to save a second tool call
            body_lines = [ln for ln in r["fix_rule"].splitlines() if ln.strip() and not ln.startswith("##")]
            for ln in body_lines[:6]:
                print(f"   {ln}")
        print(f"   全文：`{r['path']}`\n")


def print_taxonomy_results(results: list[dict]):
    if not results:
        print("未命中规范技法词条。")
        return
    print(f"📚 命中 {len(results)} 条受控规范技法（来源：`metadata/taxonomy.yaml`）：\n")
    for r in results:
        cases_str = ", ".join(r["cases"]) if r["cases"] else "—"
        print(f"- **[{r['role']}] {r['label']}** ({r['en']}) — 关联 {len(r['cases'])} 案例: {cases_str}")
        print(f"  {r['desc']}")


def print_craft_results(results: list[dict]):
    if not results:
        print("未命中影视工艺配方卡。尝试放宽 --sub / --scene / --ai-min 条件。")
        return
    print(f"🎬 命中 {len(results)} 张影视工艺配方卡（来源：`references/craft/`）：\n")
    for r in results:
        f = r["fields"]
        ai_tag = f" ｜ AI可拍:{'★' * r['ai_feasibility']}({r['ai_feasibility']}/5)" if r["ai_feasibility"] else ""
        print(f"- **[{r['sub'].upper()}] {r['id']} · {r['name']}** (`{r['mood']}`{ai_tag}) [score={r['score']}]")
        if r["sub"] == "shot":
            print(f"  景别/焦段/运镜：{f.get('shot_type')} · {f.get('lens_mm')} · {f.get('movement')} ｜ 构图：{f.get('framing_rule')}")
            print(f"  起-中-终：{f.get('start_mid_end')}")
            print(f"  Prompt：`{f.get('prompt_tokens')}` ｜ 降级：{f.get('fallback_recipe')}")
        elif r["sub"] == "lighting":
            print(f"  主光：{f.get('key_light')} ｜ 反差比：{f.get('contrast_ratio')} ｜ 色温：{f.get('color_temp')}")
            print(f"  visual_cause：{f.get('visual_cause_template')}")
            print(f"  Prompt：`{f.get('prompt_tokens')}`")
        elif r["sub"] == "look":
            print(f"  色板：{f.get('primary_hex')} / {f.get('secondary_hex')} / {f.get('accent_hex')} ({f.get('ratio_60_30_10')}) ｜ {f.get('value_key')}")
            print(f"  反AI味：{f.get('anti_slop_note')} ｜ Prompt：`{f.get('prompt_tokens')}`")
        else:
            if f.get("mechanism"):
                print(f"  机制：{f.get('mechanism')} ｜ 反AI味：{f.get('anti_slop_note')}")
            if f.get("beats"):
                print(f"  节奏({f.get('target_shots')})：{f.get('beats')}")
        print()


def print_director_results(results: list[dict]):
    if not results:
        print("未命中导演风格 DNA 档案。尝试放宽 --tier / --scene / --ai-min 条件。")
        return
    print(f"🧬 命中 {len(results)} 份导演风格 DNA 档案（来源：`references/directors/`）：\n")
    for r in results:
        stars = "★" * r["ai_replicability"]
        cases_s = ", ".join(r["signature_cases"]) if r["signature_cases"] else "—"
        print(f"- **`{r['id']}` · {r['name']} ({r['en_name']})** (`{r['tier']}` ｜ AI可拍:{stars}({r['ai_replicability']}/5) ｜ {r['evidence_status']}) [score={r['score']}]")
        print(f"  最适场景：{', '.join(r['best_scenes'])} ｜ 关联案例：{cases_s}")
        print(f"  安全转译词：`{r['safe_prompt_core'][:140]}{'…' if len(r['safe_prompt_core']) > 140 else ''}`")
        print(f"  按角色切片读取：`{r['slice_cmd']}`\n")


def print_anti_case_results(results: list[dict]):
    if not results:
        print("未命中失败案例法医档案。")
        return
    sev_icon = {"critical": "🔴", "high": "🟠", "medium": "🟡"}
    print(f"🔬 命中 {len(results)} 条失败案例法医档案（来源：`references/cases/anti-cases/`）：\n")
    for r in results:
        icon = sev_icon.get(r["severity"], "•")
        phases = ", ".join(f"P{p}" for p in r["trigger_phases"])
        caps = ", ".join(r["related_capsules"]) if r["related_capsules"] else "—"
        print(f"{icon} **{r['id']}** — {r['title']} (`{phases}` ｜ Linter:`{r['linter_rule']}` ｜ 胶囊:`{caps}`)")
        print(f"   法医全文：`{r['path']}`\n")


def print_brand_kit_results(results: list[dict]):
    if not results:
        print("未命中品牌长期资产档案。")
        return
    print(f"🏷️ 命中 {len(results)} 份品牌档案（来源：`references/brand-kits/`）：\n")
    for r in results:
        pal = " / ".join(str(v) for v in (r.get("palette") or {}).values())
        print(f"- **`{r['id']}` · {r['brand_name']}** (`{r['industry']}` ｜ 默认场景:`{r['default_scene']}` ｜ 色板:{pal})")
        print(f"  档案路径：`{r['path']}`\n")


# ─── Entrypoint ──────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Muse Video Skill — Zero-dependency SQLite FTS5/BM25 knowledge search & role slice extractor"
    )
    parser.add_argument("query", nargs="?", default="", help="Natural language or keyword query (Chinese/English)")
    parser.add_argument(
        "--domain",
        choices=["cases", "capsules", "taxonomy", "craft", "directors", "anti-cases", "brand-kits", "all"],
        default="cases",
        help="Knowledge domain to search (default: cases)",
    )
    parser.add_argument("--sub", choices=["shot", "lighting", "look", "hooks"], default=None, help="Sub-domain filter when --domain craft")
    parser.add_argument("--ai-min", dest="ai_min", type=int, default=None, help="Minimum AI feasibility/replicability rating (1-5)")
    parser.add_argument("--case", dest="case_id", type=str, default=None, help="Extract a role-scoped slice from a specific case ID")
    parser.add_argument("--director", dest="director_id", type=str, default=None, help="Extract a role-scoped slice from a specific Director Style DNA ID")
    parser.add_argument("--role", type=str, default=None, help="Target role (writer/dp/art-director/vfx/sound/editor/compiler/creative/director/all)")
    parser.add_argument("--with-frames", action="store_true", help="Include shotlist key-frame table when extracting a case slice")
    parser.add_argument("--scene", type=str, default=None, help="Filter by scene type (studio-ad/product-demo/logo-animation/sci-fi/custom)")
    parser.add_argument("--type", dest="case_type", type=str, default=None, help="Filter cases by type (commercial/film/short-film/...)")
    parser.add_argument("--style", type=str, default=None, help="Filter cases by style tag")
    parser.add_argument("--tier", type=str, default=None, help="Filter cases by evidence tier (T1/T2/T3)")
    parser.add_argument("--phase", type=str, default=None, help="Filter capsules by pipeline phase (e.g. 1, 3.5, 6, 7.5)")
    parser.add_argument("--model", type=str, default=None, help="Filter capsules by target video model/compiler ID")
    parser.add_argument("--severity", type=str, default=None, help="Filter capsules by severity (critical/high/medium)")
    parser.add_argument("--top", type=int, default=5, help="Max results to return (default: 5)")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Output structured JSON")
    args = parser.parse_args()

    skill_root = Path(__file__).resolve().parent.parent
    kb = MuseKnowledgeBase(skill_root)

    # Mode: Role-scoped Case Slice Extraction
    if args.case_id:
        role = args.role or "director"
        sliced = kb.extract_case_slice(args.case_id, role=role, with_frames=args.with_frames)
        if not sliced:
            print(f"❌ 未找到案例 ID：{args.case_id}", file=sys.stderr)
            sys.exit(1)
        if args.as_json:
            print(json.dumps(sliced, ensure_ascii=False, indent=2))
        else:
            print(
                f"✂️ 角色切片 [{sliced['id']} · {sliced['role_display']}] "
                f"({sliced['slice_bytes']:,} / {sliced['full_bytes']:,} bytes，节省 {sliced['saved_percent']}% 上下文)\n"
            )
            print(sliced["content"])
        return

    # Mode: Role-scoped Director DNA Slice Extraction
    if args.director_id:
        role = args.role or "director"
        sliced = kb.extract_director_slice(args.director_id, role=role)
        if not sliced:
            print(f"❌ 未找到导演风格 DNA ID：{args.director_id}", file=sys.stderr)
            sys.exit(1)
        if args.as_json:
            print(json.dumps(sliced, ensure_ascii=False, indent=2))
        else:
            print(
                f"🧬 导演 DNA 切片 [{sliced['id']} · {sliced['role']}] "
                f"({sliced['slice_bytes']:,} / {sliced['full_bytes']:,} bytes，节省 {sliced['saved_percent']}% 上下文)\n"
            )
            print(sliced["content"])
        return

    # Mode: Domain search
    if args.domain == "cases":
        res = kb.search_cases(
            query=args.query,
            scene=args.scene,
            case_type=args.case_type,
            style=args.style,
            role=args.role,
            tier=args.tier,
            top=args.top,
        )
        if args.as_json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print_case_results(res)
    elif args.domain == "capsules":
        res = kb.search_capsules(
            query=args.query,
            phase=args.phase,
            model=args.model,
            scene=args.scene,
            severity=args.severity,
            top=args.top,
        )
        if args.as_json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print_capsule_results(res)
    elif args.domain == "taxonomy":
        res = kb.search_taxonomy(query=args.query, role=args.role, top=args.top)
        if args.as_json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print_taxonomy_results(res)
    elif args.domain == "craft":
        res = kb.search_craft(query=args.query, sub=args.sub, scene=args.scene, ai_min=args.ai_min, top=args.top)
        if args.as_json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print_craft_results(res)
    elif args.domain == "directors":
        res = kb.search_directors(query=args.query, tier=args.tier, scene=args.scene, ai_min=args.ai_min, top=args.top)
        if args.as_json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print_director_results(res)
    elif args.domain == "anti-cases":
        res = kb.search_anti_cases(query=args.query, phase=args.phase, model=args.model, severity=args.severity, top=args.top)
        if args.as_json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print_anti_case_results(res)
    elif args.domain == "brand-kits":
        res = kb.search_brand_kits(query=args.query, scene=args.scene, top=args.top)
        if args.as_json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print_brand_kit_results(res)
    else:  # all
        payload = {
            "cases": kb.search_cases(query=args.query, scene=args.scene, role=args.role, top=args.top),
            "directors": kb.search_directors(query=args.query, scene=args.scene, ai_min=args.ai_min, top=args.top),
            "craft": kb.search_craft(query=args.query, sub=args.sub, scene=args.scene, ai_min=args.ai_min, top=args.top),
            "brand_kits": kb.search_brand_kits(query=args.query, scene=args.scene, top=args.top),
            "anti_cases": kb.search_anti_cases(query=args.query, phase=args.phase, model=args.model, top=args.top),
            "capsules": kb.search_capsules(query=args.query, phase=args.phase, model=args.model, scene=args.scene, top=args.top),
            "taxonomy": kb.search_taxonomy(query=args.query, role=args.role, top=args.top),
        }
        if args.as_json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print_case_results(payload["cases"])
            print("-" * 60)
            print_director_results(payload["directors"])
            print("-" * 60)
            print_craft_results(payload["craft"])
            print("-" * 60)
            print_anti_case_results(payload["anti_cases"])
            print("-" * 60)
            print_capsule_results(payload["capsules"])
            print("-" * 60)
            print_taxonomy_results(payload["taxonomy"])


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        sys.exit(0)
