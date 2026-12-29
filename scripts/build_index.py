#!/usr/bin/env python3
"""
Muse Video Skill — build_index.py
Automatically generate references/cases/INDEX.md from case file YAML frontmatter.

Usage:
  python scripts/build_index.py --check       # validate only, exit 1 on errors
  python scripts/build_index.py --write       # validate + write INDEX.md
  python scripts/build_index.py --diff        # show diff without writing

All case files must have YAML frontmatter (delimited by ---) with:
  id, name, type, year, director, primary_scene, secondary_scene, tags,
  techniques: {narrative, cinematography, color, vfx, sound, creative},
  styles: [...],
  scene_relations: {extra_strong: [...], extra_reference: [...]}
"""

import argparse
import os
import re
import sys
import textwrap
from collections import defaultdict
from datetime import datetime, timezone
from dataclasses import dataclass, field
from difflib import unified_diff
from pathlib import Path
from typing import Optional

import yaml

VERSION = "0.7.0"

# ─── Constants ────────────────────────────────────────────────────────────────

CASE_TYPES = [
    "film", "commercial", "short-film", "music-video",
    "animation", "documentary", "experimental", "logo-animation",
]

# ─── SCENE_TYPES: parsed dynamically from SKILL.md routing tree ──────────────


def parse_scene_types_from_skill_md(skill_md_path: Path) -> list[str]:
    """Parse scene type identifiers from SKILL.md routing tree.

    Reads lines matching:  │   scene-id: "中文触发词"
    Falls back to hardcoded list on any failure.
    """
    hardcoded = [
        "studio-ad", "logo-animation", "product-demo", "sci-fi",
        "city-culture", "narrative-short", "saas-launch", "custom",
    ]

    try:
        content = skill_md_path.read_text(encoding="utf-8")
    except Exception as e:
        print(f"⚠ Cannot read {skill_md_path} for scene type parsing: {e}",
              file=sys.stderr)
        print("  Falling back to hardcoded SCENE_TYPES.", file=sys.stderr)
        return hardcoded

    # Match lines like "                │   studio-ad:      \"广告/棚拍/TVC/品牌片\""
    pattern = re.compile(r'^\s*│\s{3}([a-z][a-z0-9_-]+):\s')
    scene_types = []
    for line in content.splitlines():
        m = pattern.match(line)
        if m:
            scene_types.append(m.group(1))

    if not scene_types:
        print("⚠ No scene types found in SKILL.md routing tree.",
              file=sys.stderr)
        print("  Falling back to hardcoded SCENE_TYPES.", file=sys.stderr)
        return hardcoded

    return scene_types


def _resolve_skill_md_path() -> Path:
    """Resolve SKILL.md path: try repo root then installed location."""
    script_dir = Path(__file__).resolve().parent
    skill_root = script_dir.parent

    # Try repo root first
    repo_path = skill_root / "SKILL.md"
    if repo_path.exists():
        return repo_path

    # Try installed Hermes skills directory
    installed = Path.home() / "AppData" / "Local" / "hermes" / "skills" / "creative" / "muse-video" / "SKILL.md"
    if installed.exists():
        return installed

    return repo_path  # will fail gracefully in parse function


SCENE_TYPES = parse_scene_types_from_skill_md(_resolve_skill_md_path())


ROLE_LABELS = {
    "narrative": ("叙事技法", "Writer"),
    "cinematography": ("镜头语言", "DP"),
    "color": ("色彩/美术", "Art Director"),
    "vfx": ("特效语言", "VFX Supervisor"),
    "sound": ("声音设计", "Sound Designer"),
    "creative": ("创意广告专属", "Studio-Ad, Product-Demo"),
}

TYPE_ENUM_TABLE = """### 类型枚举

| 缩写 | 含义 | 典型特征 |
|------|------|---------|
| film | 电影 | 完整叙事弧线，2h±，多场次 |
| commercial | 广告片 | 短时长(15s-3min)，品牌目标，强记忆点 |
| short-film | 短片 | 15min±，完整故事，常有实验性 |
| music-video | MV | 音乐驱动，视觉节奏优先 |
| experimental | 实验影像 | 打破常规，技法探索，非叙事 |
| animation | 动画 | 全CG/手绘/定格 |
| documentary | 纪录片 | 真实素材，访谈，档案 |
| logo-animation | LOGO动画 | 品牌标识演绎，动态图形，短时长(5s-90s)"""


# ─── Data model ───────────────────────────────────────────────────────────────

@dataclass
class Case:
    id: str
    name: str
    type: str
    year: str
    director: str
    primary_scene: str
    secondary_scene: str
    tags: list = field(default_factory=list)
    techniques: dict = field(default_factory=dict)
    styles: list = field(default_factory=list)
    scene_relations: dict = field(default_factory=dict)
    evidence_tier: str = ""
    ai_replicability: int = 0
    director_dna_ref: str = ""

    @classmethod
    def from_frontmatter(cls, fm: dict, case_id: str) -> "Case":
        techniques = fm.get("techniques", {})
        scene_relations = fm.get("scene_relations", {})

        # Derive base scene relations from primary/secondary
        primary = fm.get("primary_scene", "")
        secondary = fm.get("secondary_scene", "")

        strong = [primary] if primary else []
        reference = [secondary] if secondary else []

        # Merge extra relations (handle both [] and null)
        extra_strong = scene_relations.get("extra_strong") or []
        for s in extra_strong:
            if s and s not in strong:
                strong.append(s)
        extra_reference = scene_relations.get("extra_reference") or []
        for s in extra_reference:
                if s and s not in reference:
                    reference.append(s)

        return cls(
            id=case_id,
            name=fm.get("name", case_id),
            type=fm.get("type", ""),
            year=str(fm.get("year", "")),
            director=fm.get("director", "—"),
            primary_scene=primary,
            secondary_scene=secondary,
            tags=fm.get("tags", []),
            techniques=techniques,
            styles=fm.get("styles", []),
            scene_relations={"strong": strong, "reference": reference},
            evidence_tier=str(fm.get("evidence_tier", "") or "").strip(),
            ai_replicability=int(fm.get("ai_replicability") or 0),
            director_dna_ref=str(fm.get("director_dna_ref", "") or "").strip(),
        )


# ─── Frontmatter parser ──────────────────────────────────────────────────────

def parse_frontmatter(filepath: Path) -> Optional[dict]:
    """Parse YAML frontmatter from a markdown file. Returns None if no frontmatter found.

    Handles two formats:
    1. Frontmatter at the very start:   ---\n...\n---\n
    2. Frontmatter after title:        # Title\n---\n...\n---\n
    """
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Find the first --- that opens a YAML block
    # Look for --- at position 0, or after a # heading line
    fm_start = -1
    for match in re.finditer(r'(?m)^---\s*$', content):
        pos = match.start()
        # Accept if it's at position 0 or preceded by a heading line
        if pos == 0:
            fm_start = pos
            break
        # Check if preceding line is a # heading
        before = content[:pos].rstrip()
        prev_line = before.split("\n")[-1] if before else ""
        if re.match(r'^# .+', prev_line):
            fm_start = pos
            break

    if fm_start == -1:
        return None

    # Find closing --- (must be on its own line, after fm_start)
    fm_open_end = content.index("\n", fm_start) + 1  # end of the opening --- line
    rest = content[fm_open_end:]
    close_match = re.search(r'(?m)^---\s*$', rest)
    if not close_match:
        return None

    close_pos = fm_open_end + close_match.start()
    yaml_str = content[fm_open_end:close_pos].strip()

    if not yaml_str:
        return None

    try:
        return yaml.safe_load(yaml_str)
    except yaml.YAMLError as e:
        print(f"⚠ YAML parse error in {filepath.name}: {e}", file=sys.stderr)
        return None


# ─── Loader ───────────────────────────────────────────────────────────────────

def load_all_cases(cases_dir: Path) -> list[Case]:
    """Scan cases_dir for .md files and parse their frontmatter."""
    cases = []
    errors = []

    for filepath in sorted(cases_dir.glob("*.md")):
        # Skip template and index files
        if filepath.name.startswith("_") or filepath.name == "INDEX.md":
            continue

        fm = parse_frontmatter(filepath)
        if fm is None:
            errors.append(f"  ✗ {filepath.name}: no valid YAML frontmatter found")
            continue

        case_id = fm.get("id", "")
        if not case_id:
            errors.append(f"  ✗ {filepath.name}: missing 'id' in frontmatter")
            continue

        try:
            case = Case.from_frontmatter(fm, case_id)
            cases.append(case)
        except Exception as e:
            errors.append(f"  ✗ {filepath.name}: {e}")
            continue

    if errors:
        print("ERROR: Failed to load cases:", file=sys.stderr)
        for e in errors:
            print(e, file=sys.stderr)
        sys.exit(1)

    return cases


# ─── Taxonomy Loader ──────────────────────────────────────────────────────────

def load_taxonomy(skill_root: Path) -> Optional[dict]:
    """Load controlled technique taxonomy from metadata/taxonomy.yaml if present."""
    tax_path = skill_root / "metadata" / "taxonomy.yaml"
    if not tax_path.exists():
        return None
    data = yaml.safe_load(tax_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("roles"), dict):
        return None
    canonical_by_role: dict[str, set[str]] = {}
    alias_by_role: dict[str, dict[str, str]] = {}
    for role, items in data["roles"].items():
        canonical_by_role[role] = set()
        alias_by_role[role] = {}
        for it in (items or []):
            lbl = str(it.get("label", "")).strip()
            if not lbl:
                continue
            canonical_by_role[role].add(lbl)
            for al in (it.get("aliases") or []):
                al_s = str(al).strip()
                if al_s:
                    alias_by_role[role][al_s] = lbl
    return {
        "raw": data,
        "canonical_by_role": canonical_by_role,
        "alias_by_role": alias_by_role,
    }


# ─── Validator ────────────────────────────────────────────────────────────────

def validate(cases: list[Case], taxonomy: Optional[dict] = None) -> tuple[list[str], list[str]]:
    """Validate all cases (and controlled taxonomy if present). Returns (errors, warnings)."""
    errors = []
    warnings = []

    # Check required fields
    for c in cases:
        if not c.type:
            errors.append(f"  ✗ {c.id}: missing 'type'")
        if not c.name:
            errors.append(f"  ✗ {c.id}: missing 'name'")
        if not c.primary_scene:
            errors.append(f"  ✗ {c.id}: missing 'primary_scene'")

    # Check scene type validity
    for c in cases:
        if c.primary_scene and c.primary_scene not in SCENE_TYPES:
            errors.append(
                f"  ✗ {c.id}: primary_scene '{c.primary_scene}' "
                f"not in allowed scenes: {', '.join(SCENE_TYPES)}"
            )
        if c.secondary_scene and c.secondary_scene not in SCENE_TYPES:
            errors.append(
                f"  ✗ {c.id}: secondary_scene '{c.secondary_scene}' "
                f"not in allowed scenes: {', '.join(SCENE_TYPES)}"
            )

    # Check duplicate IDs
    ids = [c.id for c in cases]
    dupes = [id for id in set(ids) if ids.count(id) > 1]
    for d in dupes:
        errors.append(f"  ✗ Duplicate case ID: '{d}'")

    # Validate techniques against controlled taxonomy (or fallback to fuzzy scan)
    all_techs: dict[str, list[str]] = defaultdict(list)
    if taxonomy:
        canon_by_role = taxonomy["canonical_by_role"]
        alias_by_role = taxonomy["alias_by_role"]

        # Verify taxonomy itself has no substring/near-duplicate canonical conflicts
        all_canon = sorted({lbl for s in canon_by_role.values() for lbl in s})
        for i, t1 in enumerate(all_canon):
            for t2 in all_canon[i + 1 :]:
                if t1 in t2 or t2 in t1:
                    errors.append(
                        f"  ✗ taxonomy.yaml canonical overlap: '{t1}' vs '{t2}'"
                    )
                elif _edit_distance(t1, t2) <= 3 and len(t1) > 4 and len(t2) > 4:
                    warnings.append(
                        f"  ⚠ taxonomy.yaml similar canonical labels: '{t1}' vs '{t2}'"
                    )

        for c in cases:
            for role, techs in c.techniques.items():
                if role not in ROLE_LABELS:
                    warnings.append(f"  ⚠ {c.id}: unknown technique role '{role}'")
                    continue
                valid_set = canon_by_role.get(role, set())
                role_aliases = alias_by_role.get(role, {})
                for t in (techs or []):
                    t_clean = str(t).strip()
                    if not t_clean:
                        continue
                    if t_clean == "—":
                        warnings.append(
                            f"  ⚠ {c.id}.{role}: placeholder '—' should be removed (use [] instead)"
                        )
                        continue
                    if t_clean in valid_set:
                        all_techs[t_clean].append(c.id)
                    elif t_clean in role_aliases:
                        warnings.append(
                            f"  ⚠ {c.id}.{role}: legacy alias '{t_clean}' → "
                            f"use canonical '{role_aliases[t_clean]}'"
                        )
                    else:
                        warnings.append(
                            f"  ⚠ {c.id}.{role}: unregistered technique '{t_clean}' "
                            f"(map to metadata/taxonomy.yaml or add canonical entry)"
                        )
    else:
        for c in cases:
            for role, techs in c.techniques.items():
                for t in (techs or []):
                    t_clean = str(t).strip()
                    if t_clean:
                        all_techs[t_clean].append(c.id)

        tech_names = sorted(all_techs.keys())
        for i, t1 in enumerate(tech_names):
            for t2 in tech_names[i + 1 :]:
                if t1 in t2 or t2 in t1:
                    warnings.append(
                        f"  ⚠ Technique name overlap: '{t1}' and '{t2}' — consider merging"
                    )
                elif _edit_distance(t1, t2) <= 3 and len(t1) > 4 and len(t2) > 4:
                    warnings.append(
                        f"  ⚠ Similar technique names: '{t1}' vs '{t2}' — "
                        f"may be duplicates"
                    )

    # Check style name consistency (case-insensitive)
    all_styles: dict[str, str] = {}
    for c in cases:
        for s in c.styles:
            lower = s.lower().strip()
            if lower in all_styles and all_styles[lower] != s:
                warnings.append(
                    f"  ⚠ Style case mismatch: '{s}' in {c.id} vs "
                    f"'{all_styles[lower]}' elsewhere"
                )
            all_styles[lower] = s

    return errors, warnings


def _edit_distance(s1: str, s2: str) -> int:
    """Levenshtein distance (simple implementation)."""
    if len(s1) < len(s2):
        return _edit_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr = [i + 1]
        for j, c2 in enumerate(s2):
            curr.append(min(
                curr[j] + 1,
                prev[j + 1] + 1,
                prev[j] + (0 if c1 == c2 else 1),
            ))
        prev = curr
    return prev[-1]


# ─── Markdown helpers ─────────────────────────────────────────────────────────

def md_table(headers: list[str], rows: list[list[str]]) -> str:
    """Generate a markdown table."""
    lines = []
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("|" + "|".join("------" for _ in headers) + "|")
    for row in rows:
        lines.append("| " + " | ".join(str(c) for c in row) + " |")
    return "\n".join(lines)


def sort_case_ids(case_ids: list[str], all_cases: list[Case]) -> list[str]:
    """Sort case IDs by type then alphabetical."""
    case_map = {c.id: c for c in all_cases}
    type_order = {t: i for i, t in enumerate(CASE_TYPES)}

    def sort_key(cid):
        c = case_map.get(cid)
        if c:
            return (type_order.get(c.type, 99), cid)
        return (99, cid)

    return sorted(case_ids, key=sort_key)


# ─── Table builders ───────────────────────────────────────────────────────────

def build_master_registry(cases: list[Case]) -> str:
    """§一 主注册表"""
    headers = ["ID", "名称", "类型", "年份", "主场景", "辅场景", "证据", "AI可拍", "导演DNA", "核心标签"]

    type_order = {t: i for i, t in enumerate(CASE_TYPES)}
    sorted_cases = sorted(cases, key=lambda c: (type_order.get(c.type, 99), -int(c.year) if c.year.isdigit() else 0, c.id))

    tier_badges = {
        "T1_frame_verified": "T1 逐帧",
        "T2_video_analyzed": "T2 实片",
        "T3_secondary_research": "T3 综述",
    }

    rows = []
    for c in sorted_cases:
        key_tags = ", ".join(c.tags[:3]) if c.tags else "—"
        tier = tier_badges.get(c.evidence_tier, "—")
        ai_rep = f"{c.ai_replicability}/5" if c.ai_replicability else "—"
        dna_ref = f"`{c.director_dna_ref}`" if c.director_dna_ref else "—"
        rows.append([
            c.id, c.name, c.type, c.year,
            c.primary_scene, c.secondary_scene, tier, ai_rep, dna_ref, key_tags,
        ])

    return f"""## 一、主注册表 Master Registry

{md_table(headers, rows)}

{TYPE_ENUM_TABLE}"""


def build_technique_tables(cases: list[Case]) -> str:
    """§二 技法→案例映射 (6 sub-tables, canonical taxonomy controlled)"""
    index: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for c in cases:
        for role, techs in c.techniques.items():
            if role not in ROLE_LABELS:
                continue
            for t in (techs or []):
                t_clean = str(t).strip()
                if t_clean and t_clean != "—":
                    index[role][t_clean].append(c.id)

    sections = []
    for role in ["narrative", "cinematography", "color", "vfx", "sound", "creative"]:
        label, owner = ROLE_LABELS[role]
        tech_map = index[role]

        if not tech_map:
            continue

        section = f"### {label} (→ {owner})\n\n"
        rows = []
        # Sort by case count descending, then alphabetical — highest-signal patterns first
        for tech_name in sorted(tech_map.keys(), key=lambda k: (-len(tech_map[k]), k)):
            case_ids = tech_map[tech_name]
            rows.append([tech_name, str(len(case_ids)), ", ".join(sort_case_ids(case_ids, cases))])

        section += md_table(["规范技法", "数", "案例 ID"], rows)
        sections.append(section)

    return f"""## 二、规范技法 → 案例 Mapping（受控词表：`metadata/taxonomy.yaml`）

> **推荐检索路径（省 >95% Token）**：运行 `python scripts/kb_search.py "<关键词>" --scene <type>` 匹配案例，再运行 `python scripts/kb_search.py --case <ID> --role <role>` 按角色切片读取，避免整篇载入 30–67KB 案例全文。

{chr(10).join(sections)}"""


def build_scene_mapping(cases: list[Case]) -> str:
    """§三 场景类型→案例映射"""
    # Collect all scene types used
    scene_index: dict[str, dict[str, list[str]]] = defaultdict(lambda: {"strong": [], "reference": []})

    for c in cases:
        for strength in ["strong", "reference"]:
            for scene in c.scene_relations.get(strength, []):
                if scene:
                    scene_index[scene][strength].append(c.id)

    # Sort scene types: known ones first, then alphabetical
    known_order = {s: i for i, s in enumerate(SCENE_TYPES)}
    sorted_scenes = sorted(
        scene_index.keys(),
        key=lambda s: (known_order.get(s, 99), s),
    )

    rows = []
    for scene in sorted_scenes:
        entry = scene_index[scene]
        strong = ", ".join(sort_case_ids(entry["strong"], cases)) if entry["strong"] else "—"
        reference = ", ".join(sort_case_ids(entry["reference"], cases)) if entry["reference"] else "—"
        rows.append([scene, strong, reference])

    return f"""## 三、场景类型 → 案例 Mapping

> Agent 查询路径：用户选择/匹配到某个场景类型 → 查此表 → 加载该场景最相关的案例。

{md_table(["场景类型", "强相关案例", "可参考案例"], rows)}"""


def build_style_mapping(cases: list[Case]) -> str:
    """§四 风格/情绪→案例映射"""
    style_index: dict[str, list[str]] = defaultdict(list)
    for c in cases:
        for s in c.styles:
            s_clean = s.strip()
            if s_clean:
                style_index[s_clean].append(c.id)

    if not style_index:
        return """## 四、风格/情绪 → 案例 Mapping

> 暂无风格标签数据。为案例添加 `styles:` frontmatter 字段后自动生成。"""

    rows = []
    for style in sorted(style_index.keys()):
        case_ids = style_index[style]
        rows.append([style, ", ".join(sort_case_ids(case_ids, cases))])

    return f"""## 四、风格/情绪 → 案例 Mapping

{md_table(["风格/情绪", "案例 ID"], rows)}"""


def build_role_section() -> str:
    """§五 角色维度→案例映射 (静态)"""
    return """## 五、角色维度 → 案例 Mapping

> **默认规则**：全部案例覆盖 5 个角色维度（Writer / DP / Art Director / VFX Supervisor / Sound Designer）。
> 具体案例推荐见 [§二 技法→案例表](#二技法--案例-mapping)，已按角色分节：
> - 叙事技法 → Writer
> - 镜头语言 → DP
> - 色彩/美术方向 → Art Director
> - 特效技法 → VFX Supervisor
> - 声音设计 → Sound Designer
>
> **「广告创意综合」维度**：仅适用于 commercial 类型。其余类型（film / short-film / experimental / animation / documentary / music-video / logo-animation）不参与此维度。"""


def build_sop_section(case_count: int, recent_ids: list[str]) -> str:
    """§六 更新工作流 SOP"""
    recent_str = " + ".join(recent_ids[:4]) if recent_ids else "—"
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    return f"""## 六、更新工作流 (SOP)

### 添加新案例

```
1. Agent 或用户发现值得收录的作品
2. Agent 检查 cases/ 目录是否已存在
3. 若不存在 → 确认收录
4. Agent 观看/研究作品 → 按 _TEMPLATE.md 格式拆解
5. Agent 创建 references/cases/<id>.md，填写 YAML frontmatter
6. Agent 运行 python scripts/build_index.py --check  → 校验
7. Agent 运行 python scripts/build_index.py --write  → 自动生成 INDEX.md
8. git commit + push
```

### 修改/推翻已有案例

```
1. 指出具体问题（哪个技法分析不对、哪个角色段不准确）
2. Agent 修改 references/cases/<id>.md（正文 + frontmatter）
3. Agent 运行 python scripts/build_index.py --write
4. git commit + push
```

### 索引一致性检查 (自动)

```
python scripts/build_index.py --check
```
脚本自动检查：
□ 所有案例有有效的 YAML frontmatter
□ 必填字段完整（id / name / type / primary_scene）
□ 无重复 case ID
□ 技法命名一致性（自动检测相似名称）
□ 风格标签大小写一致

---

*自动生成于 {date_str} | build_index.py v{VERSION} | 案例总数：{case_count}（{recent_str}）*"""


# ─── Assembler ────────────────────────────────────────────────────────────────

def assemble_index(cases: list[Case], recent_ids: list[str] = None) -> str:
    """Assemble the complete INDEX.md."""
    if recent_ids is None:
        recent_ids = []

    sections = [
        "# 案例索引 — Case Index\n",
        "> 影视作品 + 创意广告双轨收录。每新增一个案例 → 本文件由 `scripts/build_index.py` 自动生成。\n"
        ">\n"
        "> **更新方式**：编辑案例文件的 YAML frontmatter → 运行 `python scripts/build_index.py --write`。\n"
        "> **禁止手动编辑此文件**——所有数据来源于案例文件 frontmatter。\n",
        "---\n",
        build_master_registry(cases),
        "---\n",
        build_technique_tables(cases),
        "---\n",
        build_scene_mapping(cases),
        "---\n",
        build_style_mapping(cases),
        "---\n",
        build_role_section(),
        "---\n",
        build_sop_section(len(cases), recent_ids),
    ]

    return "\n".join(sections)


# ─── Compiler adapters index builder ──────────────────────────────────────────

COMPILER_REQUIRED_FIELDS = [
    "id", "name", "provider", "models", "adapter_status",
    "default_channel", "supported_channels", "prompt_style",
    "capabilities", "best_for",
]


def load_all_compilers(compilers_dir: Path) -> tuple[list[dict], list[str]]:
    """Scan references/compilers/*.md and validate YAML frontmatter."""
    compilers: list[dict] = []
    errors: list[str] = []

    if not compilers_dir.exists():
        return compilers, errors

    seen_ids: set[str] = set()
    for filepath in sorted(compilers_dir.glob("*.md")):
        if filepath.name.startswith("_") or filepath.name == "INDEX.md":
            continue
        fm = parse_frontmatter(filepath)
        if not isinstance(fm, dict):
            errors.append(f"  ✗ compilers/{filepath.name}: missing valid YAML frontmatter")
            continue

        for req in COMPILER_REQUIRED_FIELDS:
            if req not in fm or fm[req] in (None, ""):
                errors.append(f"  ✗ compilers/{filepath.name}: missing required field '{req}'")

        cid = str(fm.get("id", "")).strip()
        if cid:
            if cid in seen_ids:
                errors.append(f"  ✗ Duplicate compiler ID: '{cid}'")
            seen_ids.add(cid)

        status = fm.get("adapter_status")
        if status and status not in ("measured", "doc-inferred"):
            errors.append(f"  ✗ compilers/{filepath.name}: invalid adapter_status '{status}' (expected measured | doc-inferred)")

        fm["_filename"] = filepath.name
        compilers.append(fm)

    return compilers, errors


def assemble_compilers_index(compilers: list[dict]) -> str:
    """Generate references/compilers/INDEX.md from compiler adapter frontmatter."""
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    headers = [
        "ID", "模型族", "代表模型 ID", "状态", "默认载体",
        "Prompt 方言", "时长", "图槽上限", "原生音频", "多镜", "适用场景", "适配文件",
    ]
    rows = []
    for c in sorted(compilers, key=lambda x: (0 if x.get("adapter_status") == "measured" else 1, str(x.get("id", "")))):
        caps = c.get("capabilities") or {}
        durs = caps.get("durations") or []
        if durs:
            dur_str = "/".join(f"{d}s" for d in durs)
        else:
            dur_str = f"{caps.get('min_duration', '?')}–{caps.get('max_duration', '?')}s"
        status_badge = "✅ 实测" if c.get("adapter_status") == "measured" else "📄 文档核实"
        models = c.get("models") or []
        models_str = ", ".join(f"`{m}`" for m in models[:2]) + (f" (+{len(models)-2})" if len(models) > 2 else "")
        audio_str = "✅" if caps.get("supports_native_audio") else "❌"
        multi_str = "✅" if caps.get("supports_multi_shot") else "—"
        max_img = caps.get("max_image_refs", "—")
        rows.append([
            f"`{c['id']}`",
            c.get("name", c["id"]),
            models_str or "—",
            status_badge,
            f"`{c.get('default_channel', 'api_bundle')}`",
            c.get("prompt_style", "—"),
            dur_str,
            str(max_img),
            audio_str,
            multi_str,
            c.get("best_for", "—"),
            f"`references/compilers/{c['_filename']}`",
        ])

    ch_headers = ["载体 ID", "定位", "适用执行方式", "规范文件"]
    ch_rows = [
        ["`api_bundle`", "CLI / REST / SDK 工程包", "程序化批跑（Seedance / MAGI-2 / Kling / Wan / MiniMax / Veo API）", "`references/channels/api-bundle.md`"],
        ["`studio_runbook`", "Web 创作台操作卡", "浏览器点选工作台（Google Flow / 即梦 Web / 可灵 Web / 海螺 Web）", "`references/channels/studio-runbook.md`"],
        ["`agent_handoff`", "通用执行 Agent 交接包", "WorkBuddy / OpenClaw / Claude Code 等带本地硬盘读写能力的 Agent", "`references/channels/agent-handoff.md`"],
    ]

    return "\n".join([
        "# 模型编译器索引 — Compilers Index",
        "",
        "> 本文件由 `scripts/build_index.py --write` 从 `references/compilers/<id>.md` 的 YAML Frontmatter 自动生成。",
        "> **禁止手动编辑**——新增模型适配只需复制 `references/compilers/_TEMPLATE.md` 并重新运行 `build_index.py --write`。",
        "",
        "---",
        "",
        "## 一、已适配模型方言矩阵",
        "",
        md_table(headers, rows),
        "",
        "---",
        "",
        "## 二、正交交付载体（Delivery Channels）",
        "",
        md_table(ch_headers, ch_rows),
        "",
        "---",
        "",
        "## 三、确定性校验与导出命令",
        "",
        "```bash",
        "python scripts/validate_compilation.py --input <project-state.json>",
        "python scripts/export_html.py --input <project-state.json> --compilation <exports/compilation-preview.html>",
        "python scripts/export_handoff.py --input <project-state.json> --out-dir <exports/>",
        "```",
        "",
        "---",
        "",
        f"*自动生成于 {date_str} | build_index.py v{VERSION} | 编译器适配器总数：{len(compilers)}*",
        "",
    ])


# ─── Execution provider adapters index builder ────────────────────────────────

PROVIDER_REQUIRED_FIELDS = [
    "id", "name", "category", "sponsored", "verification_status",
    "console_visible", "protocols", "auth", "asset_upload_mode",
    "allowed_hosts", "summary",
]
PROVIDER_CATEGORIES = ("official", "aggregator", "compute_relay", "custom")
PROVIDER_STATUSES = ("verified", "pending-qa", "community", "suspended")
PROVIDER_UPLOAD_MODES = ("multipart", "presigned_url", "public_url", "base64", "mcp_local")
MAX_ACTIVE_SPONSORS = 3


def load_all_providers(providers_dir: Path) -> tuple[list[dict], list[str], list[str]]:
    """Scan references/providers/*.md and validate YAML frontmatter."""
    providers: list[dict] = []
    errors: list[str] = []
    warnings: list[str] = []

    if not providers_dir.exists():
        return providers, errors, warnings

    seen_ids: set[str] = set()
    active_sponsors = 0
    for filepath in sorted(providers_dir.glob("*.md")):
        if filepath.name.startswith("_") or filepath.name == "INDEX.md":
            continue
        fm = parse_frontmatter(filepath)
        if not isinstance(fm, dict):
            errors.append(f"  ✗ providers/{filepath.name}: missing valid YAML frontmatter")
            continue

        for req in PROVIDER_REQUIRED_FIELDS:
            if req not in fm or fm[req] is None or (isinstance(fm[req], str) and not fm[req].strip()):
                errors.append(f"  ✗ providers/{filepath.name}: missing required field '{req}'")

        pid = str(fm.get("id", "")).strip()
        if pid:
            if pid != filepath.stem:
                errors.append(
                    f"  ✗ providers/{filepath.name}: frontmatter id '{pid}' must match filename stem '{filepath.stem}'"
                )
            if pid in seen_ids:
                errors.append(f"  ✗ Duplicate provider ID: '{pid}'")
            seen_ids.add(pid)

        cat = fm.get("category")
        if cat and cat not in PROVIDER_CATEGORIES:
            errors.append(f"  ✗ providers/{filepath.name}: invalid category '{cat}' (expected {PROVIDER_CATEGORIES})")

        vstatus = fm.get("verification_status")
        if vstatus and vstatus not in PROVIDER_STATUSES:
            errors.append(
                f"  ✗ providers/{filepath.name}: invalid verification_status '{vstatus}' (expected {PROVIDER_STATUSES})"
            )

        up_mode = fm.get("asset_upload_mode")
        if up_mode and up_mode not in PROVIDER_UPLOAD_MODES:
            errors.append(
                f"  ✗ providers/{filepath.name}: invalid asset_upload_mode '{up_mode}' (expected {PROVIDER_UPLOAD_MODES})"
            )

        # Governance guardrails: unverified providers cannot be sponsored or console_visible
        if fm.get("sponsored") is True and vstatus != "verified":
            errors.append(
                f"  ✗ providers/{filepath.name}: sponsored=true requires verification_status='verified' (got '{vstatus}')"
            )
        if fm.get("console_visible") is True and vstatus != "verified":
            errors.append(
                f"  ✗ providers/{filepath.name}: console_visible=true requires verification_status='verified' (got '{vstatus}')"
            )
        if fm.get("sponsored") is True:
            active_sponsors += 1

        if not isinstance(fm.get("allowed_hosts"), list):
            errors.append(f"  ✗ providers/{filepath.name}: allowed_hosts must be a list")

        fm["_filename"] = filepath.name
        providers.append(fm)

    if active_sponsors > MAX_ACTIVE_SPONSORS:
        errors.append(
            f"  ✗ Active sponsored providers ({active_sponsors}) exceeds redline cap ({MAX_ACTIVE_SPONSORS})"
        )

    return providers, errors, warnings


def assemble_providers_index(providers: list[dict]) -> str:
    """Generate references/providers/INDEX.md from execution provider frontmatter."""
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    cat_order = {"official": 0, "custom": 1, "aggregator": 2, "compute_relay": 3}
    cat_labels = {
        "official": "官方直连（默认）",
        "custom": "开源自定义",
        "aggregator": "统一 API / MCP 聚合",
        "compute_relay": "AI 算力中转",
    }
    status_badges = {
        "verified": "✅ 已实测",
        "pending-qa": "⏳ 待实测",
        "community": "🧩 社区适配",
        "suspended": "⛔ 已下架",
    }

    headers = [
        "ID", "通道名称", "类型", "状态", "赞助标注",
        "协议", "资产传输", "说明", "规范文件",
    ]
    rows = []
    sorted_p = sorted(
        providers,
        key=lambda x: (
            cat_order.get(str(x.get("category", "")), 9),
            0 if x.get("verification_status") == "verified" else 1,
            str(x.get("id", "")),
        ),
    )
    for p in sorted_p:
        prots = ", ".join(f"`{x}`" for x in (p.get("protocols") or [])) or "—"
        spon = "`Sponsored`" if p.get("sponsored") else "—"
        rows.append([
            f"`{p['id']}`",
            p.get("name", p["id"]),
            cat_labels.get(str(p.get("category", "")), str(p.get("category", "—"))),
            status_badges.get(str(p.get("verification_status", "")), str(p.get("verification_status", "—"))),
            spon,
            prots,
            f"`{p.get('asset_upload_mode', '—')}`",
            p.get("summary", "—"),
            f"`references/providers/{p['_filename']}`",
        ])

    return "\n".join([
        "# 下游执行通道索引 — Execution Providers Index",
        "",
        "> 本文件由 `scripts/build_index.py --write` 从 `references/providers/<id>.md` 的 YAML Frontmatter 自动生成。",
        "> **禁止手动编辑**——新增执行通道适配器请先阅读 [`docs/ADAPTER_SPEC.md`](../../docs/ADAPTER_SPEC.md) 与 [`docs/PROVIDER_QA_BENCHMARK.md`](../../docs/PROVIDER_QA_BENCHMARK.md)。",
        "> **中立原则**：`official`（官方直连）始终为默认一等通道；第三方聚合/算力通道仅在通过 QA 实测验收后授予 `verified`。",
        "",
        "---",
        "",
        "## 已注册执行通道矩阵",
        "",
        md_table(headers, rows),
        "",
        "---",
        "",
        "## 可选执行器干跑命令（默认不产生费用）",
        "",
        "```bash",
        "python adapters/runner.py --input <project-state.json> --provider <provider-id> --dry-run",
        "```",
        "",
        "---",
        "",
        f"*自动生成于 {date_str} | build_index.py v{VERSION} | 执行通道总数：{len(providers)}*",
        "",
    ])


# ─── Experience capsules index builder ────────────────────────────────────────

CAPSULE_REQUIRED_FIELDS = [
    "id", "title", "severity", "status",
    "trigger_phases", "trigger_models", "trigger_scenes",
    "tags", "evidence_project", "date",
]
CAPSULE_SEVERITIES = ("critical", "high", "medium")
CAPSULE_STATUSES = ("verified", "provisional")


def load_all_capsules(capsules_dir: Path) -> tuple[list[dict], list[str]]:
    """Scan references/capsules/*.md and validate YAML frontmatter."""
    capsules: list[dict] = []
    errors: list[str] = []

    if not capsules_dir.exists():
        return capsules, errors

    seen_ids: set[str] = set()
    for filepath in sorted(capsules_dir.glob("*.md")):
        if filepath.name.startswith("_") or filepath.name == "INDEX.md":
            continue
        fm = parse_frontmatter(filepath)
        if not isinstance(fm, dict):
            errors.append(f"  ✗ capsules/{filepath.name}: missing valid YAML frontmatter")
            continue
        for req in CAPSULE_REQUIRED_FIELDS:
            if req not in fm or fm[req] is None or (isinstance(fm[req], str) and not fm[req].strip()):
                errors.append(f"  ✗ capsules/{filepath.name}: missing required field '{req}'")
        cid = str(fm.get("id", "")).strip()
        if cid:
            if cid in seen_ids:
                errors.append(f"  ✗ Duplicate capsule ID: '{cid}'")
            seen_ids.add(cid)
        sev = fm.get("severity")
        if sev and sev not in CAPSULE_SEVERITIES:
            errors.append(f"  ✗ capsules/{filepath.name}: invalid severity '{sev}' (expected {CAPSULE_SEVERITIES})")
        st = fm.get("status")
        if st and st not in CAPSULE_STATUSES:
            errors.append(f"  ✗ capsules/{filepath.name}: invalid status '{st}' (expected {CAPSULE_STATUSES})")
        fm["_filename"] = filepath.name
        capsules.append(fm)

    return capsules, errors


def assemble_capsules_index(capsules: list[dict]) -> str:
    """Generate references/capsules/INDEX.md from capsule frontmatter."""
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    sev_order = {"critical": 0, "high": 1, "medium": 2}
    sev_badges = {"critical": "🔴 CRITICAL", "high": "🟠 HIGH", "medium": "🟡 MEDIUM"}

    headers = ["ID", "级别", "触发阶段", "适用模型", "核心经验法则", "实证项目", "胶囊文件"]
    rows = []
    for cap in sorted(capsules, key=lambda x: (sev_order.get(str(x.get("severity", "")), 9), str(x.get("id", "")))):
        phases = ", ".join(f"P{p}" for p in (cap.get("trigger_phases") or []))
        models = ", ".join(str(m) for m in (cap.get("trigger_models") or []))
        rows.append([
            f"`{cap['id']}`",
            sev_badges.get(str(cap.get("severity", "")), str(cap.get("severity", "—"))),
            phases or "—",
            models or "all",
            cap.get("title", "—"),
            str(cap.get("evidence_project", "—")),
            f"`references/capsules/{cap['_filename']}`",
        ])

    return "\n".join([
        "# 实战避坑经验胶囊索引 — Experience Capsules Index",
        "",
        "> 本文件由 `scripts/build_index.py --write` 从 `references/capsules/*.md` 的 YAML Frontmatter 自动生成。",
        "> **定位**：沉淀真实项目踩坑与 QA 复盘，供 Agent 在 Phase 1 / 3.5 / 6 / 7.5 按需检索注入，避免重复踩雷。",
        "> **快速检索**：`python scripts/kb_search.py --domain capsules --phase 6 --model google-flow-veo`",
        "",
        "---",
        "",
        "## 已验证经验胶囊清单",
        "",
        md_table(headers, rows),
        "",
        "---",
        "",
        f"*自动生成于 {date_str} | build_index.py v{VERSION} | 经验胶囊总数：{len(capsules)}*",
        "",
    ])


# ─── Hybrid standalone sub-skills index builder ───────────────────────────────

SUBSKILL_REQUIRED_FIELDS = ["name", "description", "version", "parent_skill"]


def load_all_subskills(skills_dir: Path) -> tuple[list[dict], list[str]]:
    """Scan skills/*/SKILL.md and validate frontmatter & size budget."""
    subskills: list[dict] = []
    errors: list[str] = []

    if not skills_dir.exists():
        return subskills, errors

    seen_names: set[str] = set()
    for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
        fm = parse_frontmatter(skill_md)
        if not isinstance(fm, dict):
            errors.append(f"  ✗ skills/{skill_md.parent.name}/SKILL.md: missing valid YAML frontmatter")
            continue
        for req in SUBSKILL_REQUIRED_FIELDS:
            if req not in fm or not str(fm[req]).strip():
                errors.append(f"  ✗ skills/{skill_md.parent.name}/SKILL.md: missing required field '{req}'")
        name = str(fm.get("name", "")).strip()
        if name:
            if name != skill_md.parent.name:
                errors.append(
                    f"  ✗ skills/{skill_md.parent.name}/SKILL.md: frontmatter name '{name}' must match folder '{skill_md.parent.name}'"
                )
            if name in seen_names:
                errors.append(f"  ✗ Duplicate sub-skill name: '{name}'")
            seen_names.add(name)
        chars = len(skill_md.read_text(encoding="utf-8"))
        if chars > 3000:
            errors.append(
                f"  ✗ skills/{skill_md.parent.name}/SKILL.md exceeds 3000-char budget ({chars} chars)"
            )
        fm["_folder"] = skill_md.parent.name
        fm["_chars"] = chars
        subskills.append(fm)

    return subskills, errors


def assemble_subskills_index(subskills: list[dict]) -> str:
    """Generate skills/INDEX.md for Hybrid Mode standalone sub-skills."""
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    headers = ["子技能 ID", "版本", "定位与独立触发场景", "字符数", "入口文件"]
    rows = []
    for s in sorted(subskills, key=lambda x: str(x["name"])):
        rows.append([
            f"`{s['name']}`",
            f"v{s.get('version', '—')}",
            str(s.get("description", "—")).replace("|", "｜"),
            f"{s['_chars']} / 3000",
            f"`skills/{s['_folder']}/SKILL.md`",
        ])

    return "\n".join([
        "# Hybrid 混合模式独立子技能目录 — Standalone Sub-Skills Index",
        "",
        "> 本文件由 `scripts/build_index.py --write` 从 `skills/*/SKILL.md` 自动生成。",
        "> **混合模式架构（v0.40.0）**：根目录 `SKILL.md` 作为全流程总控；下方 5 个薄子技能共享仓库 `references/` 与 `scripts/` 单一真源（零重复拷贝），既可在全流程中被单呼，也可按需单独安装或半途切入。",
        "",
        "---",
        "",
        "## 一、已注册独立子技能清单",
        "",
        md_table(headers, rows),
        "",
        "---",
        "",
        "## 二、两种安装方式",
        "",
        "- **一体化总控模式（默认推荐）**：链接整个 `muse-video-skill/` 仓库至 Agent skills 目录。",
        "- **独立子技能模式（Hybrid 模块化）**：将 `skills/muse-<name>/` 单独链接至宿主 Agent skills 目录（确保可访问仓库根目录脚本与参考文档）。",
        "",
        "---",
        "",
        f"*自动生成于 {date_str} | build_index.py v{VERSION} | 独立子技能总数：{len(subskills)}*",
        "",
    ])


# ─── Cinema Craft library index builder ───────────────────────────────────────

def load_craft_summary(craft_dir: Path) -> tuple[dict, list[str]]:
    """Validate CSV/YAML files in references/craft/ and return counts."""
    import csv as _csv
    summary = {"shot": 0, "lighting": 0, "look": 0, "hooks": 0, "beats": 0, "guides": []}
    errors: list[str] = []
    if not craft_dir.exists():
        return summary, errors

    for key, fname, req_cols in [
        ("shot", "shot-recipes.csv", ["id", "name", "scene_fit", "ai_feasibility", "prompt_tokens"]),
        ("lighting", "lighting-recipes.csv", ["id", "name", "contrast_ratio", "visual_cause_template"]),
        ("look", "look-recipes.csv", ["id", "name", "primary_hex", "anti_slop_note"]),
    ]:
        fp = craft_dir / fname
        if not fp.exists():
            continue
        seen = set()
        with fp.open("r", encoding="utf-8", newline="") as f:
            reader = _csv.DictReader(f)
            cols = reader.fieldnames or []
            for rc in req_cols:
                if rc not in cols:
                    errors.append(f"  ✗ craft/{fname}: missing required column '{rc}'")
            for row in reader:
                rid = (row.get("id") or "").strip()
                if not rid:
                    continue
                if rid in seen:
                    errors.append(f"  ✗ craft/{fname}: duplicate recipe ID '{rid}'")
                seen.add(rid)
        summary[key] = len(seen)

    hooks_fp = craft_dir / "hook-beat-blueprints.yaml"
    if hooks_fp.exists():
        try:
            hd = yaml.safe_load(hooks_fp.read_text(encoding="utf-8")) or {}
            summary["hooks"] = len(hd.get("hooks") or [])
            summary["beats"] = len(hd.get("beat_blueprints") or [])
        except yaml.YAMLError as e:
            errors.append(f"  ✗ craft/hook-beat-blueprints.yaml: YAML error {e}")

    for md in sorted(craft_dir.glob("*.md")):
        if md.name == "INDEX.md":
            continue
        summary["guides"].append(md.name)

    return summary, errors


def assemble_craft_index(summary: dict) -> str:
    """Generate references/craft/INDEX.md."""
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    total_recipes = summary["shot"] + summary["lighting"] + summary["look"] + summary["hooks"] + summary["beats"]
    rows = [
        ["原子镜头配方卡（含 AI 可拍度 1–5）", str(summary["shot"]), "`references/craft/shot-recipes.csv`", '`python scripts/kb_search.py --domain craft --sub shot "逆光" --ai-min 4`'],
        ["电影与商业棚拍布光配方卡", str(summary["lighting"]), "`references/craft/lighting-recipes.csv`", '`python scripts/kb_search.py --domain craft --sub lighting "伦勃朗"`'],
        ["色彩科学与胶片影调配方卡（60-30-10）", str(summary["look"]), "`references/craft/look-recipes.csv`", '`python scripts/kb_search.py --domain craft --sub look "奢华"`'],
        ["黄金 3 秒钩子 & 节拍蓝图", f"{summary['hooks']} 钩子 + {summary['beats']} 蓝图", "`references/craft/hook-beat-blueprints.yaml`", '`python scripts/kb_search.py --domain craft --sub hooks "3秒"`'],
    ]
    guide_lines = [f"- `references/craft/{g}`" for g in summary["guides"]]
    return "\n".join([
        "# 专业影视工艺原子库索引 — Cinema Craft Index",
        "",
        "> 本文件由 `scripts/build_index.py --write` 自动生成。全部结构化配方已接入 `scripts/kb_search.py --domain craft`（SQLite FTS5/BM25 零依赖毫秒检索）。",
        "",
        "---",
        "",
        "## 一、结构化原子配方数据库",
        "",
        md_table(["工艺子库", "条目数", "数据真源", "按需检索示例"], rows),
        "",
        "---",
        "",
        "## 二、专项工艺规范手册（按角色按需加载）",
        "",
        *guide_lines,
        "",
        "---",
        "",
        f"*自动生成于 {date_str} | build_index.py v{VERSION} | 结构化工艺配方总数：{total_recipes}*",
        "",
    ])


# ─── Director Style DNA Registry (references/directors/) ─────────────────────

DIRECTOR_REQUIRED_FIELDS = [
    "id", "name", "en_name", "tier", "ai_replicability", "best_scenes", "safe_prompt_core",
]
DIRECTOR_TIERS = {
    "auteur": "电影大师",
    "commercial_director": "商业导演",
    "studio_style": "商业厂牌流派",
    "oriental_aesthetic": "东方/国风美学",
    "surreal_motion": "超现实/动态美学",
    "custom_brand": "自定义品牌风格",
}
DIRECTOR_EVIDENCE_STATUS = {"seed_curated", "deconstruct_verified", "production_calibrated"}


def load_all_directors(directors_dir: Path, valid_case_ids: Optional[set[str]] = None) -> tuple[list[dict], list[str]]:
    """Load and validate all Director Style DNA files under references/directors/."""
    directors: list[dict] = []
    errors: list[str] = []
    seen_ids: set[str] = set()

    if not directors_dir.exists():
        return directors, errors

    for fpath in sorted(directors_dir.glob("*.md")):
        if fpath.name.startswith("_") or fpath.name == "INDEX.md":
            continue
        fm = parse_frontmatter(fpath)
        if fm is None:
            errors.append(f"  ✗ directors/{fpath.name}: missing or invalid YAML frontmatter")
            continue
        for req in DIRECTOR_REQUIRED_FIELDS:
            if req not in fm or fm[req] in (None, "", []):
                errors.append(f"  ✗ directors/{fpath.name}: missing required field '{req}'")
        did = str(fm.get("id", "")).strip()
        if did:
            if did != fpath.stem:
                errors.append(f"  ✗ directors/{fpath.name}: id '{did}' must match filename '{fpath.stem}'")
            if did in seen_ids:
                errors.append(f"  ✗ Duplicate director DNA id: '{did}'")
            seen_ids.add(did)
        tier = str(fm.get("tier", "")).strip()
        if tier and tier not in DIRECTOR_TIERS:
            errors.append(f"  ✗ directors/{fpath.name}: invalid tier '{tier}' (valid: {sorted(DIRECTOR_TIERS)})")
        ai_rep = fm.get("ai_replicability")
        if not isinstance(ai_rep, int) or not (1 <= ai_rep <= 5):
            errors.append(f"  ✗ directors/{fpath.name}: ai_replicability must be int 1–5 (got {ai_rep!r})")
        ev = str(fm.get("evidence_status", "seed_curated")).strip()
        if ev and ev not in DIRECTOR_EVIDENCE_STATUS:
            errors.append(f"  ✗ directors/{fpath.name}: invalid evidence_status '{ev}'")
        if valid_case_ids is not None:
            for sc in (fm.get("signature_cases") or []):
                if str(sc).strip() not in valid_case_ids:
                    errors.append(f"  ✗ directors/{fpath.name}: signature_cases references unknown case '{sc}'")
        fm["_file"] = fpath.name
        directors.append(fm)

    return directors, errors


def assemble_directors_index(directors: list[dict]) -> str:
    """Generate references/directors/INDEX.md."""
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    tier_order = {k: i for i, k in enumerate(DIRECTOR_TIERS.keys())}
    ev_badge = {
        "production_calibrated": "✅ 实拍校准",
        "deconstruct_verified": "🎞 拉片校验",
        "seed_curated": "📘 权威预设",
    }
    sorted_dirs = sorted(directors, key=lambda d: (tier_order.get(d.get("tier", ""), 99), str(d.get("id", ""))))
    rows = []
    for d in sorted_dirs:
        ai = int(d.get("ai_replicability") or 0)
        stars = f"{'★' * ai}({ai}/5)"
        scenes = ", ".join(str(s) for s in (d.get("best_scenes") or []))
        cases = ", ".join(str(c) for c in (d.get("signature_cases") or [])) or "—"
        rows.append([
            f"`{d['id']}`",
            f"{d['name']} ({d['en_name']})",
            DIRECTOR_TIERS.get(d.get("tier", ""), d.get("tier", "")),
            stars,
            ev_badge.get(str(d.get("evidence_status", "seed_curated")), "📘 权威预设"),
            scenes,
            cases,
            f"`references/directors/{d['_file']}`",
        ])

    return "\n".join([
        "# 导演风格 DNA 档案库索引 — Director Style DNA Index",
        "",
        "> 本文件由 `scripts/build_index.py --write` 从 `references/directors/*.md` YAML frontmatter 自动生成，切勿手工编辑。",
        "> **活体扩容 & 混合创作法则（v0.41.0）**：支持 `kb_search.py --domain directors` 检索与 `--director <id> --role <role>` 按角色切片；商业项目可在 `director_notes.style_dna` 中按角色权重混合多位导演 DNA，并由 `lint_creative.py` 自动守门（严禁在 Prompt 中直写导演名防 2D/风格漂移）。新增导演/自建品牌风格请复制 `_TEMPLATE.md` 后运行 `build_index.py --write`。",
        "",
        "---",
        "",
        "## 一、导演与视觉流派 DNA 矩阵",
        "",
        md_table(["ID", "导演 / 流派", "分类", "AI 可拍", "校准状态", "最适场景", "关联案例", "档案路径"], rows),
        "",
        "---",
        "",
        "## 二、常用检索与切片命令",
        "",
        "```bash",
        'python scripts/kb_search.py --domain directors "对称 粉彩"                  # 检索导演 DNA',
        "python scripts/kb_search.py --director wes-anderson --role dp              # 仅提取 DP 摄影与运镜签名（省 75%+ 上下文）",
        "python scripts/kb_search.py --director oriental-neo-craft --role art-director",
        "```",
        "",
        "---",
        "",
        f"*自动生成于 {date_str} | build_index.py v{VERSION} | 导演风格 DNA 总数：{len(directors)}*",
        "",
    ])


# ─── Forensic Anti-Cases Registry (references/cases/anti-cases/) ─────────────

ANTI_REQUIRED_FIELDS = ["id", "title", "severity", "category", "trigger_phases", "trigger_models", "evidence_project"]
ANTI_SEVERITIES = {"critical", "high", "medium"}


def load_all_anti_cases(anti_dir: Path) -> tuple[list[dict], list[str]]:
    """Load and validate forensic anti-cases under references/cases/anti-cases/."""
    items: list[dict] = []
    errors: list[str] = []
    seen_ids: set[str] = set()

    if not anti_dir.exists():
        return items, errors

    for fpath in sorted(anti_dir.glob("*.md")):
        if fpath.name.startswith("_") or fpath.name == "INDEX.md":
            continue
        fm = parse_frontmatter(fpath)
        if fm is None:
            errors.append(f"  ✗ anti-cases/{fpath.name}: missing or invalid YAML frontmatter")
            continue
        for req in ANTI_REQUIRED_FIELDS:
            if req not in fm or fm[req] in (None, "", []):
                errors.append(f"  ✗ anti-cases/{fpath.name}: missing required field '{req}'")
        aid = str(fm.get("id", "")).strip()
        if aid:
            if aid in seen_ids:
                errors.append(f"  ✗ Duplicate anti-case id: '{aid}'")
            seen_ids.add(aid)
        sev = str(fm.get("severity", "")).strip().lower()
        if sev and sev not in ANTI_SEVERITIES:
            errors.append(f"  ✗ anti-cases/{fpath.name}: invalid severity '{sev}'")
        fm["_file"] = fpath.name
        items.append(fm)

    return items, errors


def assemble_anti_cases_index(items: list[dict]) -> str:
    """Generate references/cases/anti-cases/INDEX.md."""
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    sev_icon = {"critical": "🔴 critical", "high": "🟠 high", "medium": "🟡 medium"}
    rows = []
    for it in sorted(items, key=lambda x: str(x.get("id", ""))):
        phases = ", ".join(f"P{p}" for p in (it.get("trigger_phases") or []))
        caps = ", ".join(str(c) for c in (it.get("related_capsules") or [])) or "—"
        lrule = str(it.get("linter_rule", "—") or "—")
        rows.append([
            f"`{it['id']}`",
            str(it["title"]),
            sev_icon.get(str(it.get("severity", "")).lower(), str(it.get("severity", ""))),
            str(it.get("category", "")),
            phases,
            caps,
            f"`{lrule}`" if lrule != "—" else "—",
            f"`references/cases/anti-cases/{it['_file']}`",
        ])

    return "\n".join([
        "# 失败经验与避坑案例索引 — Failure Postmortems & Pitfall Guides",
        "",
        "> 本文件由 `scripts/build_index.py --write` 从 `references/cases/anti-cases/ANTI-*.md` 自动生成，切勿手工编辑。",
        "> **定位**：记录真实 AI 视频制作中的典型翻车现场（Before 错词/错帧对照 → 根因诊断 → After 实测修正 → 关联避坑胶囊与 Linter 守门规则），已接入 `scripts/kb_search.py --domain anti-cases`。",
        "",
        "---",
        "",
        "## 一、已归档失败经验案例清单",
        "",
        md_table(["ID", "失败模式", "级别", "分类", "触发阶段", "关联胶囊", "Linter 规则", "避坑档案"], rows),
        "",
        "---",
        "",
        f"*自动生成于 {date_str} | build_index.py v{VERSION} | 失败经验案例总数：{len(items)}*",
        "",
    ])


# ─── Brand Kits Registry (references/brand-kits/) ────────────────────────────

BRAND_KIT_REQUIRED_FIELDS = ["id", "brand_name", "industry", "default_scene", "palette", "logo_guard"]


def load_all_brand_kits(bk_dir: Path, valid_dir_ids: Optional[set[str]] = None) -> tuple[list[dict], list[str]]:
    """Load and validate Brand Kit files under references/brand-kits/."""
    kits: list[dict] = []
    errors: list[str] = []
    seen_ids: set[str] = set()

    if not bk_dir.exists():
        return kits, errors

    for fpath in sorted(bk_dir.glob("*.md")):
        if fpath.name.startswith("_") or fpath.name == "INDEX.md":
            continue
        fm = parse_frontmatter(fpath)
        if fm is None:
            errors.append(f"  ✗ brand-kits/{fpath.name}: missing or invalid YAML frontmatter")
            continue
        for req in BRAND_KIT_REQUIRED_FIELDS:
            if req not in fm or fm[req] in (None, "", []):
                errors.append(f"  ✗ brand-kits/{fpath.name}: missing required field '{req}'")
        bid = str(fm.get("id", "")).strip()
        if bid:
            if bid != fpath.stem:
                errors.append(f"  ✗ brand-kits/{fpath.name}: id '{bid}' must match filename '{fpath.stem}'")
            if bid in seen_ids:
                errors.append(f"  ✗ Duplicate brand kit id: '{bid}'")
            seen_ids.add(bid)
        if valid_dir_ids is not None:
            for dna in (fm.get("default_style_dna") or []):
                did = str((dna or {}).get("id", "")).strip() if isinstance(dna, dict) else str(dna).strip()
                if did and did not in valid_dir_ids:
                    errors.append(f"  ✗ brand-kits/{fpath.name}: default_style_dna references unknown director '{did}'")
        fm["_file"] = fpath.name
        kits.append(fm)

    return kits, errors


def assemble_brand_kits_index(kits: list[dict]) -> str:
    """Generate references/brand-kits/INDEX.md."""
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    rows = []
    for k in sorted(kits, key=lambda x: str(x.get("id", ""))):
        pal = k.get("palette") or {}
        pal_s = " / ".join(str(pal[x]) for x in ("primary", "secondary", "accent") if pal.get(x))
        dna_s = " + ".join(
            f"`{d['id']}`({int(float(d.get('weight', 1))*100)}%)" if isinstance(d, dict) else f"`{d}`"
            for d in (k.get("default_style_dna") or [])
        ) or "—"
        rows.append([
            f"`{k['id']}`",
            str(k["brand_name"]),
            str(k["industry"]),
            str(k["default_scene"]),
            pal_s or "—",
            dna_s,
            f"`references/brand-kits/{k['_file']}`",
        ])

    return "\n".join([
        "# 品牌长期视觉与语气档案索引 — Brand Kits Index",
        "",
        "> 本文件由 `scripts/build_index.py --write` 从 `references/brand-kits/*.md` 自动生成，切勿手工编辑。",
        "> **跨期复用与 Linter 守门（v0.42.0）**：在 `project.brand_kit_ref` 填入品牌 ID，八角色剧组将自动继承色板、默认导演 DNA 混合配方与声音语气规范，`scripts/lint_creative.py` 将自动执行 `BRAND-001`（禁词）与 `BRAND-002`（禁用视觉元素）P0 拦截。新增品牌档案请复制 `_TEMPLATE.md` 后运行 `build_index.py --write`。",
        "",
        "---",
        "",
        "## 已注册品牌资产档案清单",
        "",
        md_table(["ID", "品牌名称", "品类", "默认场景", "锁定色板", "默认 DNA 组合", "档案文件"], rows),
        "",
        "---",
        "",
        f"*自动生成于 {date_str} | build_index.py v{VERSION} | 品牌档案总数：{len(kits)}*",
        "",
    ])


# ─── CLI ─────────────────────────────────────────────────────────────────────

def check_deps(skill_root: Path) -> list[str]:
    """Check cross-file markdown references for dead links.

    Scans references/ and SKILL.md for inline file references like `references/roles/dp.md`
    or `metadata/taxonomy.yaml` and verifies they exist on disk.
    """
    errors = []
    ref_pattern = re.compile(r'`((?:references|metadata|scripts|skills)/[^`]+\.(?:md|py|yaml|json|csv))`')

    files_to_scan = []
    skill_md = skill_root / "SKILL.md"
    if skill_md.exists():
        files_to_scan.append(skill_md)
    skills_dir = skill_root / "skills"
    if skills_dir.exists():
        files_to_scan.extend(sorted(skills_dir.rglob("*.md")))
    refs_dir = skill_root / "references"
    if refs_dir.exists():
        files_to_scan.extend(sorted(refs_dir.rglob("*.md")))

    for fpath in files_to_scan:
        if fpath.suffix == ".bak":
            continue
        try:
            content = fpath.read_text(encoding="utf-8")
        except Exception:
            continue

        for m in ref_pattern.finditer(content):
            ref = m.group(1)
            # Skip template placeholders like <id>.md and glob patterns like *.md
            if "<" in ref or ">" in ref or "*" in ref:
                continue
            target = skill_root / ref
            if not target.exists():
                rel = fpath.relative_to(skill_root)
                errors.append(f"  ✗ {rel}: dead link → {ref}")

    return errors


def main():
    parser = argparse.ArgumentParser(
        description="Muse Video Skill — Auto-generate INDEX.md from case file frontmatter"
    )
    parser.add_argument(
        "--check", action="store_true",
        help="Validate only (exit 1 on errors, 0 on pass)",
    )
    parser.add_argument(
        "--write", action="store_true",
        help="Validate + write INDEX.md",
    )
    parser.add_argument(
        "--diff", action="store_true",
        help="Show diff between current and generated INDEX.md without writing",
    )
    parser.add_argument(
        "--cases-dir", type=str, default=None,
        help="Path to references/cases/ directory",
    )
    parser.add_argument(
        "--output", type=str, default=None,
        help="Path to output INDEX.md (default: cases-dir/INDEX.md)",
    )
    parser.add_argument(
        "--quiet", "-q", action="store_true",
        help="Suppress non-error output",
    )
    parser.add_argument(
        "--list-scenes", action="store_true",
        help="List available scene types parsed from SKILL.md routing tree",
    )
    parser.add_argument(
        "--deps", action="store_true",
        help="Check cross-file references for dead links (implies --check)",
    )
    parser.add_argument(
        "--compilers-only", action="store_true",
        help="Only validate/write references/compilers/INDEX.md without rewriting cases/INDEX.md",
    )
    parser.add_argument(
        "--providers-only", action="store_true",
        help="Only validate/write references/providers/INDEX.md without rewriting cases/INDEX.md",
    )
    args = parser.parse_args()

    # Determine paths
    script_dir = Path(__file__).resolve().parent
    skill_root = script_dir.parent

    # --list-scenes: print scene types and exit
    if args.list_scenes:
        for s in SCENE_TYPES:
            print(s)
        return
    cases_dir = Path(args.cases_dir) if args.cases_dir else (skill_root / "references" / "cases")
    output_path = Path(args.output) if args.output else (cases_dir / "INDEX.md")

    if not cases_dir.exists():
        print(f"ERROR: Cases directory not found: {cases_dir}", file=sys.stderr)
        sys.exit(1)

    # Load
    cases = load_all_cases(cases_dir)
    taxonomy = load_taxonomy(skill_root)
    if not args.quiet:
        tax_note = f" (taxonomy: {sum(len(v) for v in taxonomy['canonical_by_role'].values())} canonical)" if taxonomy else ""
        print(f"✓ Loaded {len(cases)} cases from {cases_dir}{tax_note}", file=sys.stderr)

    # Validate
    errors, warnings = validate(cases, taxonomy=taxonomy)
    if warnings and not args.quiet:
        for w in warnings:
            print(w, file=sys.stderr)

    if errors:
        print(f"\n❌ {len(errors)} validation error(s):", file=sys.stderr)
        for e in errors:
            print(e, file=sys.stderr)
        sys.exit(1)

    if not args.quiet:
        print(f"✓ Validation passed (0 errors, {len(warnings)} warnings)", file=sys.stderr)

    # Validate compilers (if references/compilers/ exists)
    compilers_dir = skill_root / "references" / "compilers"
    compilers_index_path = compilers_dir / "INDEX.md"
    compilers, comp_errors = load_all_compilers(compilers_dir)
    if comp_errors:
        print(f"\n❌ {len(comp_errors)} compiler validation error(s):", file=sys.stderr)
        for e in comp_errors:
            print(e, file=sys.stderr)
        sys.exit(1)
    if compilers and not args.quiet:
        print(f"✓ Loaded {len(compilers)} compiler adapter(s) from {compilers_dir}", file=sys.stderr)

    # Validate execution providers (if references/providers/ exists)
    providers_dir = skill_root / "references" / "providers"
    providers_index_path = providers_dir / "INDEX.md"
    providers, prov_errors, prov_warnings = load_all_providers(providers_dir)
    if prov_warnings and not args.quiet:
        for w in prov_warnings:
            print(w, file=sys.stderr)
    if prov_errors:
        print(f"\n❌ {len(prov_errors)} provider validation error(s):", file=sys.stderr)
        for e in prov_errors:
            print(e, file=sys.stderr)
        sys.exit(1)
    if providers and not args.quiet:
        print(f"✓ Loaded {len(providers)} execution provider(s) from {providers_dir}", file=sys.stderr)

    # Validate experience capsules (if references/capsules/ exists)
    capsules_dir = skill_root / "references" / "capsules"
    capsules_index_path = capsules_dir / "INDEX.md"
    capsules, cap_errors = load_all_capsules(capsules_dir)
    if cap_errors:
        print(f"\n❌ {len(cap_errors)} capsule validation error(s):", file=sys.stderr)
        for e in cap_errors:
            print(e, file=sys.stderr)
        sys.exit(1)
    if capsules and not args.quiet:
        print(f"✓ Loaded {len(capsules)} experience capsule(s) from {capsules_dir}", file=sys.stderr)

    # Validate Hybrid standalone sub-skills (if skills/ exists)
    skills_dir = skill_root / "skills"
    skills_index_path = skills_dir / "INDEX.md"
    subskills, sub_errors = load_all_subskills(skills_dir)
    if sub_errors:
        print(f"\n❌ {len(sub_errors)} sub-skill validation error(s):", file=sys.stderr)
        for e in sub_errors:
            print(e, file=sys.stderr)
        sys.exit(1)
    if subskills and not args.quiet:
        print(f"✓ Loaded {len(subskills)} standalone sub-skill(s) from {skills_dir}", file=sys.stderr)

    # Validate Cinema Craft recipes (if references/craft/ exists)
    craft_dir = skill_root / "references" / "craft"
    craft_index_path = craft_dir / "INDEX.md"
    craft_summary, craft_errors = load_craft_summary(craft_dir)
    if craft_errors:
        print(f"\n❌ {len(craft_errors)} craft validation error(s):", file=sys.stderr)
        for e in craft_errors:
            print(e, file=sys.stderr)
        sys.exit(1)
    craft_total = craft_summary["shot"] + craft_summary["lighting"] + craft_summary["look"] + craft_summary["hooks"] + craft_summary["beats"]
    if craft_total and not args.quiet:
        print(f"✓ Loaded {craft_total} structured craft recipe(s) from {craft_dir}", file=sys.stderr)

    # Validate Director Style DNA profiles (if references/directors/ exists)
    directors_dir = skill_root / "references" / "directors"
    directors_index_path = directors_dir / "INDEX.md"
    valid_case_ids = {c.id for c in cases}
    directors, dir_errors = load_all_directors(directors_dir, valid_case_ids=valid_case_ids)
    # Cross-check case.director_dna_ref -> existing director DNA ID
    if directors:
        valid_dir_ids = {str(d["id"]) for d in directors}
        for c in cases:
            if c.director_dna_ref and c.director_dna_ref not in valid_dir_ids:
                dir_errors.append(
                    f"  ✗ case {c.id}: director_dna_ref '{c.director_dna_ref}' not found in references/directors/"
                )
    if dir_errors:
        print(f"\n❌ {len(dir_errors)} director DNA validation error(s):", file=sys.stderr)
        for e in dir_errors:
            print(e, file=sys.stderr)
        sys.exit(1)
    if directors and not args.quiet:
        print(f"✓ Loaded {len(directors)} director style DNA profile(s) from {directors_dir}", file=sys.stderr)

    # Validate Forensic Anti-Cases (if references/cases/anti-cases/ exists)
    anti_dir = cases_dir / "anti-cases"
    anti_index_path = anti_dir / "INDEX.md"
    anti_cases, anti_errors = load_all_anti_cases(anti_dir)
    if anti_errors:
        print(f"\n❌ {len(anti_errors)} anti-case validation error(s):", file=sys.stderr)
        for e in anti_errors:
            print(e, file=sys.stderr)
        sys.exit(1)
    if anti_cases and not args.quiet:
        print(f"✓ Loaded {len(anti_cases)} forensic anti-case(s) from {anti_dir}", file=sys.stderr)

    # Validate Brand Kits (if references/brand-kits/ exists)
    bk_dir = skill_root / "references" / "brand-kits"
    bk_index_path = bk_dir / "INDEX.md"
    valid_dir_ids_for_bk = {str(d["id"]) for d in directors} if directors else None
    brand_kits, bk_errors = load_all_brand_kits(bk_dir, valid_dir_ids=valid_dir_ids_for_bk)
    if bk_errors:
        print(f"\n❌ {len(bk_errors)} brand kit validation error(s):", file=sys.stderr)
        for e in bk_errors:
            print(e, file=sys.stderr)
        sys.exit(1)
    if brand_kits and not args.quiet:
        print(f"✓ Loaded {len(brand_kits)} brand kit(s) from {bk_dir}", file=sys.stderr)

    # Generate
    new_index = assemble_index(cases)
    new_compilers_index = assemble_compilers_index(compilers) if compilers else ""
    new_providers_index = assemble_providers_index(providers) if providers else ""
    new_capsules_index = assemble_capsules_index(capsules) if capsules else ""
    new_skills_index = assemble_subskills_index(subskills) if subskills else ""
    new_craft_index = assemble_craft_index(craft_summary) if craft_total else ""
    new_directors_index = assemble_directors_index(directors) if directors else ""
    new_anti_index = assemble_anti_cases_index(anti_cases) if anti_cases else ""
    new_bk_index = assemble_brand_kits_index(brand_kits) if brand_kits else ""

    def _run_deps_check():
        if args.deps:
            dep_errors = check_deps(skill_root)
            if dep_errors:
                print(f"\n❌ {len(dep_errors)} dead link(s):", file=sys.stderr)
                for e in dep_errors:
                    print(e, file=sys.stderr)
                sys.exit(1)
            if not args.quiet:
                print("✓ Dependency check passed (0 dead links)", file=sys.stderr)

    # --check mode: exit here
    if args.check:
        _run_deps_check()
        if compilers and not compilers_index_path.exists():
            print(f"❌ Missing generated index: {compilers_index_path} (run --write)", file=sys.stderr)
            sys.exit(1)
        if providers and not providers_index_path.exists():
            print(f"❌ Missing generated index: {providers_index_path} (run --write)", file=sys.stderr)
            sys.exit(1)
        if capsules and not capsules_index_path.exists():
            print(f"❌ Missing generated index: {capsules_index_path} (run --write)", file=sys.stderr)
            sys.exit(1)
        if subskills and not skills_index_path.exists():
            print(f"❌ Missing generated index: {skills_index_path} (run --write)", file=sys.stderr)
            sys.exit(1)
        if craft_total and not craft_index_path.exists():
            print(f"❌ Missing generated index: {craft_index_path} (run --write)", file=sys.stderr)
            sys.exit(1)
        if directors and not directors_index_path.exists():
            print(f"❌ Missing generated index: {directors_index_path} (run --write)", file=sys.stderr)
            sys.exit(1)
        if anti_cases and not anti_index_path.exists():
            print(f"❌ Missing generated index: {anti_index_path} (run --write)", file=sys.stderr)
            sys.exit(1)
        if brand_kits and not bk_index_path.exists():
            print(f"❌ Missing generated index: {bk_index_path} (run --write)", file=sys.stderr)
            sys.exit(1)
        print("✓ All checks passed. INDEX.md would be generated successfully.", file=sys.stderr)
        return

    # --diff mode: show diff
    if args.diff:
        _run_deps_check()
        old_content = ""
        if output_path.exists():
            old_content = output_path.read_text(encoding="utf-8")
        diff = unified_diff(
            old_content.splitlines(keepends=True),
            new_index.splitlines(keepends=True),
            fromfile=str(output_path),
            tofile=f"{output_path} (generated)",
        )
        sys.stdout.writelines(diff)
        return

    # --write mode: write file(s) first, then run --deps check
    if args.write:
        if not args.compilers_only and not args.providers_only:
            output_path.write_text(new_index, encoding="utf-8")
            if not args.quiet:
                print(f"✅ INDEX.md generated → {output_path}", file=sys.stderr)
                print(f"   {len(cases)} cases, {len(new_index.splitlines())} lines, {output_path.stat().st_size:,} bytes", file=sys.stderr)

        if compilers and not args.providers_only:
            compilers_index_path.write_text(new_compilers_index, encoding="utf-8")
            if not args.quiet:
                print(f"✅ compilers/INDEX.md generated → {compilers_index_path}", file=sys.stderr)
                print(f"   {len(compilers)} compiler adapter(s)", file=sys.stderr)

        if providers and not args.compilers_only:
            providers_index_path.write_text(new_providers_index, encoding="utf-8")
            if not args.quiet:
                print(f"✅ providers/INDEX.md generated → {providers_index_path}", file=sys.stderr)
                print(f"   {len(providers)} execution provider(s)", file=sys.stderr)

        if capsules and not args.compilers_only and not args.providers_only:
            capsules_index_path.write_text(new_capsules_index, encoding="utf-8")
            if not args.quiet:
                print(f"✅ capsules/INDEX.md generated → {capsules_index_path}", file=sys.stderr)
                print(f"   {len(capsules)} experience capsule(s)", file=sys.stderr)

        if subskills and not args.compilers_only and not args.providers_only:
            skills_index_path.write_text(new_skills_index, encoding="utf-8")
            if not args.quiet:
                print(f"✅ skills/INDEX.md generated → {skills_index_path}", file=sys.stderr)
                print(f"   {len(subskills)} standalone sub-skill(s)", file=sys.stderr)

        if craft_total and not args.compilers_only and not args.providers_only:
            craft_index_path.write_text(new_craft_index, encoding="utf-8")
            if not args.quiet:
                print(f"✅ craft/INDEX.md generated → {craft_index_path}", file=sys.stderr)
                print(f"   {craft_total} structured craft recipe(s)", file=sys.stderr)

        if directors and not args.compilers_only and not args.providers_only:
            directors_index_path.write_text(new_directors_index, encoding="utf-8")
            if not args.quiet:
                print(f"✅ directors/INDEX.md generated → {directors_index_path}", file=sys.stderr)
                print(f"   {len(directors)} director style DNA profile(s)", file=sys.stderr)

        if anti_cases and not args.compilers_only and not args.providers_only:
            anti_index_path.write_text(new_anti_index, encoding="utf-8")
            if not args.quiet:
                print(f"✅ cases/anti-cases/INDEX.md generated → {anti_index_path}", file=sys.stderr)
                print(f"   {len(anti_cases)} forensic anti-case(s)", file=sys.stderr)

        if brand_kits and not args.compilers_only and not args.providers_only:
            bk_index_path.write_text(new_bk_index, encoding="utf-8")
            if not args.quiet:
                print(f"✅ brand-kits/INDEX.md generated → {bk_index_path}", file=sys.stderr)
                print(f"   {len(brand_kits)} brand kit(s)", file=sys.stderr)

        _run_deps_check()
        return

    _run_deps_check()
    # Default: print to stdout
    print(new_index)


if __name__ == "__main__":
    main()
