#!/usr/bin/env python3
"""
Muse Video Skill — export_html.py
Input:  Project State JSON (stdin or --input file)
Output: Literary script HTML, storyboard gallery HTML, and/or compilation preview HTML (Phase 7.5)

Role: One job — render Project State → polished HTML export files.
      Uses templates from assets/templates/export/.
Schema-driven: reads from Project State JSON, no scene-type logic.
"""

import argparse
import html as html_lib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

VERSION = "0.8.0"

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from export_handoff import (  # noqa: E402
    INTENT_LABELS,
    PROMPT_MODE_LABELS,
    build_agent_handoff_groups,
    build_flow_chat_prompt,
    build_studio_drawer_assets,
    build_studio_runbook_markdown,
    derive_shot_assets,
    get_registry,
    infer_base_root,
    infer_output_root,
    infer_prompt_mode,
    infer_shot_intent,
    resolve_output_dir,
    shot_output_filename,
)

try:
    import yaml  # type: ignore
except ImportError:
    yaml = None


def _parse_yaml_frontmatter(filepath: Path) -> Optional[dict]:
    if yaml is None:
        return None
    try:
        content = filepath.read_text(encoding="utf-8")
    except Exception:
        return None
    if not content.startswith("---"):
        return None
    nl = content.find("\n")
    if nl == -1:
        return None
    rest = content[nl + 1 :]
    m = re.search(r"(?m)^---\s*$", rest)
    if not m:
        return None
    try:
        parsed = yaml.safe_load(rest[: m.start()])
        return parsed if isinstance(parsed, dict) else None
    except Exception:
        return None


def _load_console_providers(skill_root: Path, include_sponsors: bool = True) -> list[dict]:
    """Load verified, console-visible execution providers from references/providers/*.md."""
    providers_dir = skill_root / "references" / "providers"
    loaded: list[dict] = []
    sponsor_count = 0

    if providers_dir.exists():
        for fp in sorted(providers_dir.glob("*.md")):
            if fp.name.startswith("_") or fp.name == "INDEX.md":
                continue
            fm = _parse_yaml_frontmatter(fp)
            if not fm or not fm.get("id"):
                continue
            if fm.get("verification_status") != "verified":
                continue
            if not fm.get("console_visible"):
                continue
            is_sponsored = bool(fm.get("sponsored"))
            if is_sponsored and not include_sponsors:
                continue
            if is_sponsored:
                if sponsor_count >= 3:
                    continue
                sponsor_count += 1
            auth = fm.get("auth") if isinstance(fm.get("auth"), dict) else {}
            loaded.append({
                "id": str(fm["id"]),
                "name": str(fm.get("name") or fm["id"]),
                "category": str(fm.get("category") or "custom"),
                "sponsored": is_sponsored,
                "qa_date": str(fm.get("qa_date") or ""),
                "protocols": list(fm.get("protocols") or []),
                "auth": {
                    "env_api_key": str(auth.get("env_api_key") or "MUSE_API_KEY"),
                    "env_base_url": str(auth.get("env_base_url") or "MUSE_BASE_URL"),
                    "default_base_url": str(auth.get("default_base_url") or ""),
                    "mcp_endpoint": str(auth.get("mcp_endpoint") or ""),
                },
                "asset_upload_mode": str(fm.get("asset_upload_mode") or "public_url"),
                "supported_models": fm.get("supported_models") if isinstance(fm.get("supported_models"), dict) else {},
                "docs_url": str(fm.get("docs_url") or ""),
                "pricing_url": str(fm.get("pricing_url") or ""),
                "community_perk": str(fm.get("community_perk") or ""),
                "summary": str(fm.get("summary") or ""),
            })

    # Fallback guarantee: always include official + custom-openai even if pyyaml unavailable
    ids = {p["id"] for p in loaded}
    if "official" not in ids:
        loaded.append({
            "id": "official",
            "name": "官方直连（Official Direct）",
            "category": "official",
            "sponsored": False,
            "qa_date": "",
            "protocols": ["rest_async"],
            "auth": {"env_api_key": "ARK_API_KEY", "env_base_url": "", "default_base_url": "", "mcp_endpoint": ""},
            "asset_upload_mode": "multipart",
            "supported_models": {},
            "docs_url": "references/compilers/INDEX.md",
            "pricing_url": "",
            "community_perk": "默认一等通道 · 零中间跳",
            "summary": "各模型厂商官方原生 API / CLI / Web 工作台直连",
        })
    if "custom-openai" not in ids:
        loaded.append({
            "id": "custom-openai",
            "name": "自定义兼容 Endpoint（Custom Gateway）",
            "category": "custom",
            "sponsored": False,
            "qa_date": "",
            "protocols": ["openai_compat", "rest_async"],
            "auth": {
                "env_api_key": "MUSE_API_KEY",
                "env_base_url": "MUSE_BASE_URL",
                "default_base_url": "https://your-gateway.example.com/v1",
                "mcp_endpoint": "",
            },
            "asset_upload_mode": "public_url",
            "supported_models": {},
            "docs_url": "docs/ADAPTER_SPEC.md",
            "pricing_url": "",
            "community_perk": "开源内置 · 适配任意自建网关",
            "summary": "面向任意自建中转或兼容 OpenAI / 异步视频协议的自定义网关",
        })

    order_map = {"official": 0, "aggregator": 1, "compute_relay": 2, "custom": 3}
    loaded.sort(key=lambda p: (order_map.get(p["category"], 9), p["id"]))
    return loaded


def safe_str(val, default: str = "—") -> str:
    if val is None:
        return default
    s = str(val).strip()
    return s if s else default


def safe_list(val) -> list:
    if isinstance(val, list):
        return val
    return []


def resolve_path(data: dict, dotted_path: str, default=None):
    keys = dotted_path.split(".")
    current = data
    for k in keys:
        if isinstance(current, dict):
            current = current.get(k)
        else:
            return default
        if current is None:
            return default
    return current


def _rel_from_base(target_path: Path, base_root: Path) -> str:
    """Compute forward-slash relative path from base_root when possible."""
    try:
        return str(target_path.resolve().relative_to(base_root.resolve())).replace("\\", "/")
    except ValueError:
        try:
            return os.path.relpath(target_path.resolve(), base_root.resolve()).replace("\\", "/")
        except ValueError:
            return str(target_path.name)


def _thumb_src(abs_path: str, local_path: str, output_path: str) -> str:
    """Compute a browser-friendly thumbnail src relative to output HTML dir when possible."""
    if abs_path and Path(abs_path).exists():
        try:
            rel = os.path.relpath(abs_path, Path(output_path).resolve().parent)
            return rel.replace("\\", "/")
        except ValueError:
            return "file:///" + abs_path.replace("\\", "/")
    return str(local_path or "").replace("\\", "/")


def _discover_siblings(
    output_path: str,
    explicit_storyboard: Optional[str] = None,
    explicit_compilation: Optional[str] = None,
    explicit_literary: Optional[str] = None,
) -> dict:
    """Auto-discover sibling HTML files in the same output directory for bidirectional linkage."""
    out_p = Path(output_path).resolve()
    out_dir = out_p.parent

    def _to_href(path_str: Optional[str]) -> Optional[str]:
        if not path_str:
            return None
        try:
            p = Path(path_str)
            if p.is_absolute() or p.exists():
                return os.path.relpath(p.resolve(), out_dir).replace("\\", "/")
        except ValueError:
            pass
        return str(path_str).replace("\\", "/")

    sb_href = _to_href(explicit_storyboard)
    comp_href = _to_href(explicit_compilation)
    lit_href = _to_href(explicit_literary)

    if out_dir.exists():
        if not sb_href:
            if (out_dir / "storyboard.html").exists():
                sb_href = "storyboard.html"
            else:
                cands = sorted(out_dir.glob("*-storyboard.html"))
                if cands:
                    sb_href = cands[0].name
        if not comp_href:
            cands = sorted(out_dir.glob("compilation-console*.html"))
            if cands:
                comp_href = cands[0].name
            elif (out_dir / "compilation-preview.html").exists():
                comp_href = "compilation-preview.html"
        if not lit_href:
            if (out_dir / "script-literary.html").exists():
                lit_href = "script-literary.html"
            else:
                cands = sorted(out_dir.glob("*-literary.html"))
                if cands:
                    lit_href = cands[0].name

    return {
        "storyboard": sb_href,
        "compilation": comp_href,
        "literary": lit_href,
    }


def _format_asset_count_badge(assets: list, target_model: str = "") -> str:
    """Format human-readable per-shot asset reference count badge."""
    total = len(assets)
    if total == 0:
        return "0 张素材（纯文生）"
    ff = sum(1 for a in assets if a.get("role") == "first_frame")
    lf = sum(1 for a in assets if a.get("role") == "last_frame")
    ing = total - ff - lf

    parts = []
    if ff:
        parts.append(f"首帧 {ff}")
    if lf:
        parts.append(f"尾帧 {lf}")
    if ing:
        parts.append(f"参考 {ing}")
    detail = " + ".join(parts)

    is_flow = ("flow" in target_model.lower()) or ("veo" in target_model.lower()) or ("omni" in target_model.lower())
    if is_flow and total > 3:
        return f"引用 {total} 张（{detail} · ⚠️ 超出 Flow 3 项上限）"
    if is_flow:
        return f"引用 {total} 张（{detail} / 总上限 3）"
    return f"引用 {total} 张（{detail}）"


def _shot_output_paths(
    shot: dict,
    idx: int,
    output_root: Path,
    base_root: Path,
    input_path: Optional[Path] = None,
) -> tuple[str, str, str, str, str]:
    """Return (filename, out_dir_abs, out_dir_rel, out_file_abs, out_file_rel)."""
    fn = shot_output_filename(shot, idx)
    exec_obj = shot.get("execution") if isinstance(shot.get("execution"), dict) else {}
    raw_out_dir = exec_obj.get("output_dir")
    if raw_out_dir:
        out_dir_p = resolve_output_dir(raw_out_dir, base_root, input_path)
    else:
        sc_id = shot.get("scene_id") or 1
        out_dir_p = (output_root / f"s{sc_id}").resolve()

    out_file_p = out_dir_p / fn
    return (
        fn,
        str(out_dir_p),
        _rel_from_base(out_dir_p, base_root),
        str(out_file_p),
        _rel_from_base(out_file_p, base_root),
    )


def _split_if_else(body: str) -> tuple[str, str]:
    """Split an innermost {{#if}}...{{else}}...{{/if}} body into (then_part, else_part)."""
    if "{{else}}" in body:
        then_part, else_part = body.split("{{else}}", 1)
        return then_part, else_part
    return body, ""


def fill_html_template(template: str, project_state: dict, simple_extra: dict = None, shots: list = None) -> str:
    """Fill {{placeholder}}, {{#if}}...{{else}}...{{/if}}, and {{#each}} blocks in HTML templates.
    simple_extra: extra top-level replacements (e.g. compilation summary chips).
    shots: pre-computed shot view list for {{#each model_compilation.shots}}."""
    project = project_state.get("project", {})
    script = project_state.get("script", {})
    director_notes = project_state.get("director_notes", {})
    sound = project_state.get("sound", {})
    storyboard = project_state.get("storyboard", [])
    if not isinstance(storyboard, list):
        storyboard = []

    simple = {
        "project.title": safe_str(project.get("title")),
        "project.scene_type": safe_str(project.get("scene_type")),
        "project.duration_est": safe_str(project.get("duration_est")),
        "project.aspect_ratio": safe_str(project.get("aspect_ratio"), "16:9"),
        "project.genre": safe_str(project.get("genre")),
        "project.platform": safe_str(project.get("platform")),
        "project.language": safe_str(project.get("language"), "zh-CN"),
        "director_notes.vision": safe_str(director_notes.get("vision")),
        "script.logline": safe_str(script.get("logline")),
        "script.structure": safe_str(script.get("structure")),
        "script._meta.writer_revision": safe_str(resolve_path(script, "_meta.writer_revision", "1")),
        "script._meta.dp_revision": safe_str(resolve_path(script, "_meta.dp_revision", "1")),
        "script._meta.director_approved": safe_str(resolve_path(script, "_meta.director_approved", "false")),
        "sound.music_style": safe_str(sound.get("music_style")),
        "sound.music_refs": ("；".join(str(x) for x in safe_list(sound.get("music_refs"))) or "—"),
        "sound.sfx_notes": ("；".join(str(x) for x in safe_list(sound.get("sfx_notes"))) or "—"),
        "sound.narration_tone": safe_str(sound.get("narration_tone")),
        "sound.narration_language": safe_str(sound.get("narration_language")),
        "sound.silence_usage": safe_str(sound.get("silence_usage")),
        "audio_gen.route": safe_str((project_state.get("audio_gen") or {}).get("route")),
        "sound._present": "true" if (sound or project_state.get("audio_gen")) else "",
        "_version": VERSION,
        "_generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "_panels_count": str(len(storyboard)),
        "_grid_layout": "2×3" if len(storyboard) <= 6 else "3×3",
        "_is_3x3": "true" if len(storyboard) > 6 else "",
    }

    if simple_extra:
        simple.update(simple_extra)

    def _repl_simple(m):
        inner = m.group(1).strip()
        if inner.startswith("#") or inner.startswith("/") or inner == "else":
            return m.group(0)
        return simple.get(inner, m.group(0))

    result = re.sub(r"\{\{(.+?)\}\}", _repl_simple, template)

    def _expand_each(text: str, key: str, data: list) -> str:
        pattern = re.compile(
            r"\{\{#each\s+" + re.escape(key) + r"\s*\}\}(.*?)\{\{/each\}\}",
            re.DOTALL,
        )
        m = pattern.search(text)
        if not m:
            return text
        block_tmpl = m.group(1)
        parts = []
        for item in data:
            block = _fill_item(block_tmpl, item)
            parts.append(block)
        return text[: m.start()] + "".join(parts) + text[m.end() :]

    def _fill_item(block: str, item: dict) -> str:
        def _repl(m):
            inner = m.group(1).strip()
            if inner.startswith("#") or inner.startswith("/") or inner == "else":
                return m.group(0)
            parts = inner.split(".")
            v = item
            for p in parts:
                if isinstance(v, dict):
                    v = v.get(p)
                else:
                    v = None
                    break
            if v is None:
                return ""
            if isinstance(v, list):
                return ", ".join(str(x) for x in v)
            return safe_str(v, "—")

        block = re.sub(r"\{\{(.+?)\}\}", _repl, block)

        def _repl_if(m):
            field = m.group(1).strip()
            then_part, else_part = _split_if_else(m.group(2))
            node = item
            for p in field.split("."):
                if isinstance(node, dict):
                    node = node.get(p)
                else:
                    node = None
                    break
            return then_part if node else else_part

        # Innermost-first loop — supports nested {{#if}} and optional {{else}}.
        _if_pat = re.compile(r"\{\{#if\s+([^\s{}]+)\}\}((?:(?!\{\{#if)[\s\S])*?)\{\{/if\}\}")
        while True:
            block, n = _if_pat.subn(_repl_if, block)
            if n == 0:
                return block

    # Expand arrays
    result = _expand_each(result, "script.scenes", safe_list(script.get("scenes")))
    result = _expand_each(result, "storyboard", storyboard)
    if shots is not None:
        result = _expand_each(result, "model_compilation.shots", shots)

    # Top-level {{#if KEY}}...{{else}}...{{/if}} resolved via simple values (innermost-first)
    _top_if_pat = re.compile(r"\{\{#if\s+([^\s{}]+)\}\}((?:(?!\{\{#if)[\s\S])*?)\{\{/if\}\}")
    while True:
        changed = [False]

        def _top_if(m):
            field = m.group(1).strip()
            if field not in simple:
                return m.group(0)
            changed[0] = True
            then_part, else_part = _split_if_else(m.group(2))
            return then_part if simple.get(field) else else_part

        result = _top_if_pat.sub(_top_if, result)
        if not changed[0]:
            break

    # Cleanup any unresolved blocks
    result = re.sub(r"\{\{#each\s+\S+?\}\}.*?\{\{/each\}\}", "", result, flags=re.DOTALL)
    result = re.sub(r"\{\{#if\s+\S+?\}\}.*?\{\{/if\}\}", "", result, flags=re.DOTALL)

    return result


def export_literary(project_state: dict, output_path: str) -> None:
    """Render script-literary.html."""
    script_dir = Path(__file__).resolve().parent.parent
    tpl_path = script_dir / "assets" / "templates" / "export" / "script-literary.html"
    if tpl_path.exists():
        template = tpl_path.read_text(encoding="utf-8")
    else:
        raise FileNotFoundError(f"Template not found: {tpl_path}")

    html = fill_html_template(template, project_state)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅ Literary script HTML → {output_path}", file=sys.stderr)


def build_subtitle_line(project_state: dict, panel_id) -> str:
    """Render subtitles bound to a panel → compact display line (batch F2, v0.34.0)."""
    subs = project_state.get("subtitles")
    if not isinstance(subs, list) or not subs:
        return ""
    lines = []
    for s in subs:
        if not isinstance(s, dict):
            continue
        pid = s.get("panel_id")
        if pid is None or pid != panel_id:
            continue
        mode = s.get("language_mode") or ("bilingual" if s.get("text_en") else "zh")
        texts = []
        if mode in ("zh", "bilingual") and s.get("text_zh"):
            texts.append(str(s.get("text_zh")))
        if mode in ("en", "bilingual") and s.get("text_en"):
            texts.append(str(s.get("text_en")))
        if not texts:
            continue
        meta = " · ".join(
            str(x) for x in (mode, s.get("font_family"), s.get("position")) if x
        )
        prefix = (str(s.get("speaker")) + "：") if s.get("speaker") else ""
        lines.append(prefix + " / ".join(texts) + "（" + meta + "）")
    if not lines:
        return ""
    return "💬 字幕：" + " ｜ ".join(lines)


def _resolve_panel_thumb(panel: dict, output_path: str, script_dir: Path, base_root: Optional[Path] = None) -> str:
    gurl = panel.get("generated_url")
    if not gurl:
        return ""
    gurl_s = str(gurl)
    if gurl_s.startswith(("http://", "https://", "data:")):
        return gurl_s
    cand = Path(gurl_s)
    if not cand.is_absolute():
        search_bases = [Path(output_path).resolve().parent]
        if base_root:
            search_bases.append(base_root)
        search_bases.extend([script_dir, Path.cwd()])
        for base in search_bases:
            if (base / cand).exists():
                cand = (base / cand).resolve()
                break
    if cand.exists():
        return _thumb_src(str(cand), gurl_s, output_path)
    return gurl_s.replace("\\", "/")


def export_storyboard(
    project_state: dict,
    output_path: str,
    input_path: Optional[str] = None,
    project_root: Optional[str] = None,
    compilation_href: Optional[str] = None,
    literary_href: Optional[str] = None,
) -> None:
    """Render script-storyboard.html with bidirectional links to the Phase 7.5 delivery console."""
    script_dir = Path(__file__).resolve().parent.parent
    tpl_path = script_dir / "assets" / "templates" / "export" / "script-storyboard.html"
    if tpl_path.exists():
        template = tpl_path.read_text(encoding="utf-8")
    else:
        raise FileNotFoundError(f"Template not found: {tpl_path}")

    siblings = _discover_siblings(
        output_path,
        explicit_compilation=compilation_href,
        explicit_literary=literary_href,
    )
    comp_href = siblings["compilation"]
    lit_href = siblings["literary"]

    nav_parts = []
    if comp_href:
        nav_parts.append(
            f'<a class="nav-link primary" href="{html_lib.escape(comp_href)}">🚀 打开交付控制台</a>'
        )
    if lit_href:
        nav_parts.append(
            f'<a class="nav-link" href="{html_lib.escape(lit_href)}">📖 文学剧本</a>'
        )

    in_p = Path(input_path) if input_path else None
    pr_p = Path(project_root) if project_root else None
    base_root = infer_base_root(project_state, in_p, script_dir, pr_p)
    in_dir = in_p.resolve().parent if in_p else None
    output_root = infer_output_root(project_state, in_p, base_root)

    mc = project_state.get("model_compilation") or {}
    shots = mc.get("shots") if isinstance(mc.get("shots"), list) else []
    registry = get_registry(project_state)
    target_model = str(mc.get("target_model") or (mc.get("_meta") or {}).get("target_model") or "")

    # Map panel_id -> (idx, shot)
    shot_by_panel = {}
    for idx, s in enumerate(shots, 1):
        if isinstance(s, dict) and s.get("panel_id") is not None:
            shot_by_panel[s["panel_id"]] = (idx, s)

    total_refs_chip = ""
    if shots:
        drawer = build_studio_drawer_assets(project_state, base_root, in_p, script_dir)
        ing_cnt = sum(1 for a in drawer if a["role"] not in ("first_frame", "last_frame"))
        frame_cnt = len(drawer) - ing_cnt
        total_refs_chip = f"📎 关联素材 {len(drawer)} 张（{ing_cnt} 全局参考 + {frame_cnt} 分镜首帧）"
    elif registry:
        total_refs_chip = f"📎 注册素材 {len(registry)} 张"

    state = dict(project_state)
    panels = project_state.get("storyboard")
    # Prepare lookup tables for Animatic player (v0.42.0)
    scenes_by_id = {}
    for sc in safe_list((project_state.get("script") or {}).get("scenes")):
        if isinstance(sc, dict) and sc.get("scene_id") is not None:
            scenes_by_id[sc["scene_id"]] = sc
    subs_by_panel = {}
    for sub in safe_list(project_state.get("subtitles")):
        if isinstance(sub, dict) and sub.get("panel_id") is not None:
            subs_by_panel.setdefault(sub["panel_id"], []).append(sub)
    cut_plan_by_panel = {}
    for cp in safe_list((project_state.get("editorial") or {}).get("cut_plan")):
        if isinstance(cp, dict) and cp.get("from_panel") is not None:
            cut_plan_by_panel[cp["from_panel"]] = cp
    sound_obj = project_state.get("sound") or {}
    sound_default = " · ".join(
        x for x in [
            safe_str(sound_obj.get("music_style"), ""),
            safe_str(sound_obj.get("silence_usage"), ""),
        ] if x and x != "—"
    ) or "—"

    def _sec_float(val, default=4.0) -> float:
        if isinstance(val, (int, float)):
            return float(val)
        if isinstance(val, str):
            m = re.search(r"(\d+(?:\.\d+)?)", val)
            if m:
                return float(m.group(1))
        return default

    animatic_items = []
    if isinstance(panels, list):
        new_panels = []
        for idx_p, p in enumerate(panels, 1):
            if isinstance(p, dict):
                p2 = dict(p)
                pid = p2.get("panel_id")
                raw_desc = str(p.get("description") or "")
                raw_cam = str(p.get("camera_notes") or "")
                resolved_img = _resolve_panel_thumb(p2, output_path, script_dir, base_root)
                p2["_subtitles"] = html_lib.escape(build_subtitle_line(project_state, pid))
                p2["generated_url"] = resolved_img
                if p2.get("description") is not None:
                    p2["description"] = html_lib.escape(str(p2["description"]))
                if p2.get("prompt") is not None:
                    p2["prompt"] = html_lib.escape(str(p2["prompt"]))
                if p2.get("camera_notes") is not None:
                    p2["camera_notes"] = html_lib.escape(str(p2["camera_notes"]))
                if p2.get("vfx_notes") is not None:
                    p2["vfx_notes"] = html_lib.escape(str(p2["vfx_notes"]))

                linked = shot_by_panel.get(pid)
                sid_raw = ""
                shot_dur = None
                if linked:
                    s_idx, shot = linked
                    sid = str(shot.get("shot_id") or f"S{s_idx:02d}")
                    sid_raw = sid
                    assets = derive_shot_assets(shot, registry, base_root, in_dir, script_dir)
                    badge = _format_asset_count_badge(assets, target_model)
                    fn, _od_abs, _od_rel, _of_abs, of_rel = _shot_output_paths(shot, s_idx, output_root, base_root, in_p)
                    dur = shot.get("duration") or "?"
                    shot_dur = _sec_float(shot.get("duration"), 4.0)
                    p2["_linked_shot_id"] = html_lib.escape(sid)
                    p2["_compile_summary"] = (
                        f'<span>🎯 <b>{html_lib.escape(sid)}</b> · {html_lib.escape(str(dur))}s · '
                        f'📎 {html_lib.escape(badge)}</span>'
                        f'<span>💾 输出：<code>{html_lib.escape(of_rel)}</code></span>'
                    )
                    p2["_console_jump_href"] = f"{html_lib.escape(comp_href)}#shot-{html_lib.escape(sid)}" if comp_href else ""
                else:
                    p2["_linked_shot_id"] = ""
                    p2["_compile_summary"] = ""
                    p2["_console_jump_href"] = ""

                # Assemble Animatic shot frame entry
                sc_obj = scenes_by_id.get(p.get("scene_id")) or {}
                cp_obj = cut_plan_by_panel.get(pid) or {}
                dur_final = (
                    _sec_float(cp_obj.get("target_edit_s"), 0.0)
                    or (shot_dur or 0.0)
                    or _sec_float(p.get("duration"), 0.0)
                    or _sec_float(sc_obj.get("duration"), 4.0)
                )
                sub_list = subs_by_panel.get(pid) or []
                sub_zh = " ｜ ".join(str(x.get("text_zh")) for x in sub_list if x.get("text_zh"))
                sub_en = " ｜ ".join(str(x.get("text_en")) for x in sub_list if x.get("text_en"))
                sub_pos = str(sub_list[0].get("position") or "bottom") if sub_list else "bottom"
                dlg_raw = sc_obj.get("dialogue")
                dlg_txt = " ".join(str(x) for x in dlg_raw) if isinstance(dlg_raw, list) else str(dlg_raw or "")
                animatic_items.append({
                    "panel_id": pid if pid is not None else idx_p,
                    "shot_id": sid_raw or f"P{pid if pid is not None else idx_p}",
                    "scene_id": p.get("scene_id", ""),
                    "layout": str(p.get("layout") or ""),
                    "duration_s": round(max(1.0, dur_final), 2),
                    "image_url": resolved_img,
                    "description": raw_desc,
                    "camera_notes": raw_cam,
                    "subtitle_zh": sub_zh,
                    "subtitle_en": sub_en,
                    "subtitle_pos": sub_pos,
                    "dialogue": dlg_txt,
                    "sound_cue": str(cp_obj.get("audio_lead") or sound_default),
                })
                new_panels.append(p2)
            else:
                new_panels.append(p)
        state["storyboard"] = new_panels

    animatic_json = json.dumps(animatic_items, ensure_ascii=False).replace("</", "<\\/")
    simple_extra = {
        "_nav_links_html": "".join(nav_parts),
        "_total_refs_chip": html_lib.escape(total_refs_chip) if total_refs_chip else "",
        "_animatic_json": animatic_json,
    }
    html = fill_html_template(template, state, simple_extra=simple_extra)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅ Storyboard HTML → {output_path}", file=sys.stderr)


def build_refs_html(assets: list, output_path: str) -> str:
    """Render priority-ordered shot assets with thumbnail + copyable absolute local path."""
    if not assets:
        return '<div class="ref-empty">（本镜未引用参考图）</div>'
    rows = []
    for a in assets:
        label = html_lib.escape(str(a.get("model_slot") or "ref"))
        name = html_lib.escape(str(a.get("registry_key") or "—"))
        abs_path = str(a.get("abs_path") or a.get("local_path") or "—")
        rel_path = str(a.get("rel_path") or "")
        abs_esc = html_lib.escape(abs_path)
        rel_esc = html_lib.escape(rel_path)

        missing_reg = ' <span class="ref-miss">⚠️ 未在注册表</span>' if not a.get("in_registry") else ""
        missing_disk = ' <span class="ref-miss">⚠️ 磁盘未找到</span>' if (abs_path != "—" and not a.get("exists")) else ""
        file_id = str(a.get("file_id") or "")
        pending = ' <span class="ref-pend">⚠️ 待上传（PENDING）</span>' if file_id.upper() == "PENDING" else ""

        meta_parts = []
        if a.get("weight_hint") is not None:
            meta_parts.append(f"建议权重={a['weight_hint']}")
        if a.get("source") and a.get("source") != "—":
            meta_parts.append(str(a["source"]))
        if file_id and file_id.upper() != "PENDING":
            meta_parts.append(f"file_id={file_id}")
        remote_refs = a.get("remote_refs") or {}
        for rk, rv in remote_refs.items():
            if rv:
                meta_parts.append(f"{rk}={rv}")
        meta_html = (
            '<span class="ref-meta">' + html_lib.escape(" · ".join(meta_parts)) + "</span>"
            if meta_parts else ""
        )

        thumb = ""
        if abs_path != "—":
            src = html_lib.escape(_thumb_src(abs_path, a.get("local_path", ""), output_path))
            thumb = (
                f'<img class="ref-thumb" src="{src}" alt="{name}" '
                'onerror="this.style.display=\'none\'">'
            )

        copy_btn = (
            '<button class="btn" type="button" onclick="copyPathBtn(this)">📋 复制路径</button>'
            if abs_path != "—" else ""
        )

        rows.append(
            f'<div class="ref-row">{thumb}'
            f'<span class="ref-idx">{label}</span>'
            f'<b>{name}</b>'
            f'<code class="ref-path" data-rel-path="{rel_esc}" data-copy-value="{abs_esc}">{abs_esc}</code>'
            f'{copy_btn}{meta_html}{missing_reg}{missing_disk}{pending}</div>'
        )
    return "".join(rows)


def _build_sb_preview_html(
    panel: Optional[dict],
    sb_jump_href: str,
    output_path: str,
    script_dir: Path,
    base_root: Path,
) -> str:
    """Build inline storyboard preview strip linking a compiled shot back to its storyboard panel."""
    if not panel:
        return ""
    pid = html_lib.escape(str(panel.get("panel_id") or "?"))
    desc = html_lib.escape(str(panel.get("description") or ""))
    cam = html_lib.escape(str(panel.get("camera_notes") or ""))
    img_src = _resolve_panel_thumb(panel, output_path, script_dir, base_root)
    img_html = (
        f'<img class="sb-preview-img" src="{html_lib.escape(img_src)}" alt="分镜 #{pid}" '
        'onerror="this.style.display=\'none\'">'
        if img_src else ""
    )
    jump_html = (
        f' <a class="btn" style="margin-left:0.4rem" href="{html_lib.escape(sb_jump_href)}">查看分镜原卡 #{pid} →</a>'
        if sb_jump_href else ""
    )
    cam_html = f'<div class="shot-meta">📷 {cam}</div>' if cam else ""
    return (
        f'<div class="sb-preview-strip">{img_html}'
        f'<div class="sb-preview-text">'
        f'<div class="sb-preview-desc">🖼 分镜 #{pid}：{desc}</div>'
        f'{cam_html}'
        f'</div>{jump_html}</div>'
    )


def _build_shot_full_pack_text(
    shot: dict,
    idx: int,
    panel: Optional[dict],
    assets: list,
    asset_badge: str,
    out_file_abs: str,
    out_dir_abs: str,
    aspect_ratio: str,
) -> str:
    """Build a complete one-click copyable pack for a single shot (paths + output + prompt)."""
    sid = str(shot.get("shot_id") or f"S{idx:02d}")
    pid = shot.get("panel_id")
    mode = str(shot.get("sub_model") or "Frames to Video")
    dur = shot.get("duration") or "?"
    res = shot.get("resolution") or "1080p"

    lines = [
        f"=== {sid}（分镜 #{pid if pid is not None else idx} · {mode} · {aspect_ratio} · {dur}s · {res}）===",
        f"素材引用：{asset_badge}",
    ]
    if panel and panel.get("description"):
        lines.append(f"分镜画面：{panel['description']}")

    ff = [a for a in assets if a["role"] == "first_frame"]
    lf = [a for a in assets if a["role"] == "last_frame"]
    ing = [a for a in assets if a["role"] not in ("first_frame", "last_frame")]

    if ff:
        lines.append(f"Start Frame（首帧路径）：{ff[0]['abs_path']}")
    if lf:
        lines.append(f"End Frame（尾帧路径）：{lf[0]['abs_path']}")
    if ing:
        lines.append(f"Ingredients（参考图，共 {len(ing)} 张）：")
        for k, a in enumerate(ing, 1):
            lines.append(f"  {k}. [{a['registry_key']} / {a['role']}] {a['abs_path']}")

    lines.append(f"输出文件路径：{out_file_abs}")
    lines.append(f"输出所在目录：{out_dir_abs}")
    lines.append("")
    lines.append("Flow 对话指令（直接粘贴发送，零反问）：")
    lines.append(build_flow_chat_prompt(shot, assets, aspect_ratio))
    if shot.get("negative_prompt"):
        lines.append("")
        lines.append(f"Negative Prompt：{shot['negative_prompt']}")
    return "\n".join(lines)


def _build_master_bundle_md(
    project_state: dict,
    shots_view: list,
    drawer_assets: list,
    output_root_abs: str,
    asset_stats_label: str,
    target_model: str,
    aspect_ratio: str,
    total_duration: str,
) -> str:
    """Build a single master Markdown bundle containing ALL ref images, ALL storyboard frames, ALL output paths, and ALL prompts."""
    project = project_state.get("project") or {}
    title = project.get("title") or "Untitled"
    ingredients = [a for a in drawer_assets if a["role"] not in ("first_frame", "last_frame")]
    frames = [a for a in drawer_assets if a["role"] in ("first_frame", "last_frame")]

    lines = [
        f"# {title} — 全片完整执行包（Muse Video Skill Phase 7.5）",
        "",
        f"- **目标模型/工作台**：`{target_model}`",
        f"- **画幅 / 总时长**：`{aspect_ratio}` ｜ `{total_duration}`",
        f"- **素材统计**：{asset_stats_label}",
        f"- **视频输出根目录**：`{output_root_abs}`",
        "",
        "---",
        "",
        f"## 一、全局参考图 Ingredients（{len(ingredients)} 张）",
        "",
    ]
    if ingredients:
        for i, a in enumerate(ingredients, 1):
            used = ", ".join(a.get("used_in_shots") or [])
            lines.append(f"{i}. **`{a['registry_key']}`**（{a['role']} · 用于 {used}）")
            lines.append(f"   - 路径：`{a['abs_path']}`")
    else:
        lines.append("（无全局 Ingredients 参考图）")

    lines.extend(["", f"## 二、全部分镜首/尾帧图片（{len(frames)} 张）", ""])
    if frames:
        for i, a in enumerate(frames, 1):
            used = ", ".join(a.get("used_in_shots") or [])
            lines.append(f"{i}. **`{a['registry_key']}`**（{a['role']} · 对应 {used}）→ `{a['abs_path']}`")
    else:
        lines.append("（无分镜首/尾帧图片）")

    lines.extend(["", f"## 三、逐镜完整执行卡（共 {len(shots_view)} 镜）", ""])
    for s in shots_view:
        lines.append(s["_shot_full_pack_raw"])
        lines.append("")
        lines.append("---")
        lines.append("")

    sc = (project_state.get("model_compilation") or {}).get("shot_chain") or {}
    chain = sc.get("chain") or []
    lines.append("## 四、后期拼接 / 时间轴衔接")
    lines.append("")
    if chain:
        for item in chain:
            lines.append(f"- {item}")
    else:
        lines.append("- 按 S01 → SN 顺序将全部输出 MP4 导入 SceneBuilder / 剪映 / HyperFrames 拼接，再叠加配乐与字幕。")

    return "\n".join(lines)


def _build_all_paths_txt(drawer_assets: list, shots_view: list, output_root_abs: str) -> str:
    """Build a clean, deduplicated plain-text manifest of ALL input image paths + ALL output video paths."""
    ingredients = [a for a in drawer_assets if a["role"] not in ("first_frame", "last_frame")]
    frames = [a for a in drawer_assets if a["role"] in ("first_frame", "last_frame")]

    lines = [
        f"# 全局参考图 Ingredients（{len(ingredients)} 张）",
    ]
    for a in ingredients:
        lines.append(f"{a['abs_path']}")

    lines.extend(["", f"# 分镜首/尾帧 Storyboard Frames（{len(frames)} 张）"])
    for a in frames:
        lines.append(f"{a['abs_path']}")

    lines.extend(["", f"# 视频输出根目录", f"{output_root_abs}", "", f"# 逐镜输出文件路径（{len(shots_view)} 镜）"])
    for s in shots_view:
        lines.append(f"{s['_output_file_abs_raw']}")

    return "\n".join(lines)


def _build_agent_groups_html(groups: list) -> str:
    if not groups:
        return '<div class="card"><div class="card-body">（暂无镜头）</div></div>'
    cards = []
    for idx, g in enumerate(groups, 1):
        gid = html_lib.escape(str(g["group_id"]))
        title = html_lib.escape(str(g["title"]))
        out_dir = html_lib.escape(str(g["output_dir"]))
        md_esc = html_lib.escape(str(g["markdown"]))
        pre_id = f"agent-group-{idx}"
        cards.append(
            f'<div class="card">'
            f'<div class="card-head">'
            f'<span class="shot-id">{gid.upper()}</span>'
            f'<b>{title}</b>'
            f'<span class="shot-meta">{g["shot_count"]} 镜 · 输出目录：<code>{out_dir}</code></span>'
            f'<button class="btn primary" style="margin-left:auto" type="button" '
            f'onclick="copyById(\'{pre_id}\', this)">📋 一键复制本场完整任务书</button>'
            f'</div>'
            f'<div class="card-body">'
            f'<pre id="{pre_id}" class="copy-target path-aware">{md_esc}</pre>'
            f'</div></div>'
        )
    return "\n".join(cards)


def _build_studio_drawer_html(drawer_assets: list, output_path: str) -> str:
    ingredients = [a for a in drawer_assets if a["role"] not in ("first_frame", "last_frame")]
    if not ingredients:
        return '<div class="ref-empty">（本片无全局 Ingredients 参考图，可直接按下方逐镜操作卡上传首/尾帧）</div>'
    items = []
    for a in ingredients:
        name = html_lib.escape(str(a["registry_key"]))
        role = html_lib.escape(str(a["role"]))
        used = html_lib.escape(", ".join(a.get("used_in_shots") or []))
        abs_p = str(a.get("abs_path") or a.get("local_path") or "—")
        rel_p = str(a.get("rel_path") or "")
        abs_esc = html_lib.escape(abs_p)
        rel_esc = html_lib.escape(rel_p)
        src = html_lib.escape(_thumb_src(abs_p, a.get("local_path", ""), output_path))
        miss = ' <span class="ref-miss">⚠️ 未找到</span>' if not a.get("exists") else ""
        items.append(
            f'<div class="drawer-item">'
            f'<img class="ref-thumb" src="{src}" alt="{name}" onerror="this.style.display=\'none\'">'
            f'<div class="drawer-info">'
            f'<div><b>{name}</b> <span class="badge">{role}</span>{miss}</div>'
            f'<div class="shot-meta">用于：{used}（共 {len(a.get("used_in_shots") or [])} 镜）</div>'
            f'<code class="ref-path" data-rel-path="{rel_esc}" data-copy-value="{abs_esc}">{abs_esc}</code>'
            f'<div><button class="btn" type="button" onclick="copyPathBtn(this)">📋 复制路径</button></div>'
            f'</div></div>'
        )
    return '<div class="drawer-grid">' + "".join(items) + "</div>"


def _build_studio_cards_html(shots_view: list, aspect_ratio: str, output_path: str, target_model: str = "") -> str:
    is_flow_target = any(k in target_model.lower() for k in ("flow", "veo", "omni"))
    cards = []
    for s in shots_view:
        sid = html_lib.escape(str(s.get("shot_id") or "?"))
        pid = html_lib.escape(str(s.get("panel_id") or ""))
        dur = html_lib.escape(str(s.get("duration") or "?"))
        badge = s.get("_asset_count_badge") or ""
        assets = s.get("_assets_raw") or []
        ff = [a for a in assets if a["role"] == "first_frame"]
        lf = [a for a in assets if a["role"] == "last_frame"]
        ing = [a for a in assets if a["role"] not in ("first_frame", "last_frame")]
        mode = html_lib.escape(str(s.get("sub_model") or ("Reference to Video (Omni 1.2 Flash)" if (is_flow_target and ff and ing) else ("Frames to Video" if ff else "Ingredients to Video"))))
        prompt_esc = s.get("_compiled_prompt_esc") or ""
        flow_prompt_esc = html_lib.escape(build_flow_chat_prompt(s, assets, aspect_ratio)) if is_flow_target else prompt_esc
        prompt_heading = (
            "一键复制 Flow 对话指令（含模式/时长/比例/720p · 零反问直发）"
            if is_flow_target
            else "一键复制 Web 工作台 Prompt"
        )
        prompt_primary_btn = "📋 复制 Flow 对话指令" if is_flow_target else "📋 复制 Prompt"
        raw_prompt_btn = (
            f'<button class="btn" type="button" onclick="copyById(\'studio-raw-prompt-{sid}\', this)">📋 仅复制纯英文 Prompt</button>'
            if is_flow_target else ""
        )
        sb_preview = s.get("_sb_preview_html") or ""
        sb_jump = s.get("_sb_jump_href") or ""
        out_file_abs = s.get("_output_file_abs") or ""
        out_file_rel = s.get("_output_file_rel") or ""
        out_dir_abs = s.get("_output_dir_abs") or ""
        out_dir_rel = s.get("_output_dir_rel") or ""
        pack_esc = s.get("_shot_full_pack_esc") or ""

        def _asset_line(slot_title: str, a: dict, extra_badge: str = "") -> str:
            abs_p = str(a.get("abs_path") or a.get("local_path") or "—")
            rel_p = str(a.get("rel_path") or "")
            key_esc = html_lib.escape(str(a.get("registry_key") or ""))
            src = html_lib.escape(_thumb_src(abs_p, a.get("local_path", ""), output_path))
            thumb = (
                f'<img class="ref-thumb" src="{src}" alt="{key_esc}" '
                'onerror="this.style.display=\'none\'">'
                if abs_p != "—" else ""
            )
            miss = ' <span class="ref-miss">⚠️ 磁盘未找到</span>' if (abs_p != "—" and not a.get("exists")) else ""
            return (
                f'<div class="studio-path-line ref-row">{thumb}'
                f'<span class="ref-idx">{html_lib.escape(slot_title)}</span>'
                f'<b>{key_esc}</b>{extra_badge}'
                f'<code class="ref-path" data-rel-path="{html_lib.escape(rel_p)}" '
                f'data-copy-value="{html_lib.escape(abs_p)}">{html_lib.escape(abs_p)}</code>'
                f'<button class="btn" type="button" onclick="copyPathBtn(this)">📋 复制路径</button>{miss}</div>'
            )

        path_lines = []
        if ff:
            path_lines.append(_asset_line("分镜图 (图1)" if ing else "Start Frame", ff[0]))
        if lf:
            path_lines.append(_asset_line("End Frame", lf[0]))
        if is_flow_target and ff and ing:
            path_lines.append(
                '<div class="ref-row"><span class="ref-idx">💡 实测打法</span>'
                '<span class="ref-meta">S01 10/10 验证：在 Flow 对话框附上「分镜图 + 下方角色卡/产品图（总计 ≤3 项）」后，直接点下方 <b>「📋 复制 Flow 对话指令」</b> 粘贴发送即可（Omni 1.2 Flash 720p 约 3 点/秒；出片后右上角直接下载 <b>1080p 已高清重塑</b>）。</span></div>'
            )
        ing_cap = 2 if ff else 3
        for k, a in enumerate(ing[:ing_cap], 1):
            role_b = f' <span class="badge">{html_lib.escape(str(a.get("role") or "ref"))}</span>'
            path_lines.append(_asset_line(f"参考图 {k + (1 if ff else 0)}", a, role_b))
        if len(ing) > ing_cap:
            ov = html_lib.escape(", ".join(a["registry_key"] for a in ing[ing_cap:]))
            path_lines.append(
                f'<div class="ref-row"><span class="ref-idx">⚠️ 溢出</span>'
                f'<span class="ref-pend">超出 Flow 总 3 项上限（已烘焙进分镜图可省略）：{ov}</span></div>'
            )

        sb_btn = f'<a class="btn" href="{sb_jump}">🖼 分镜 #{pid}</a>' if sb_jump else ""

        cards.append(
            f'<div class="card" id="studio-{sid}" data-shot-id="{sid}">'
            f'<div class="card-head">'
            f'<input class="shot-check" type="checkbox" data-check-shot="{sid}" '
            f'onclick="toggleShotDone(\'{sid}\', this.checked)" title="标记该镜已生成（同步到分镜板）" />'
            f'<span class="shot-id">{sid}</span>'
            f'<span class="badge intent">{mode}</span>'
            f'<span class="badge count">📎 {badge}</span>'
            f'<span class="shot-meta">{html_lib.escape(aspect_ratio)} · {dur}s</span>'
            f'<span class="head-actions">'
            f'<button class="btn primary" type="button" onclick="copyById(\'studio-pack-{sid}\', this)">📋 一键复制本镜全套</button>'
            f'{sb_btn}'
            f'</span>'
            f'</div>'
            f'<div class="card-body">'
            f'<pre id="studio-pack-{sid}" class="path-aware" style="display:none">{pack_esc}</pre>'
            f'{sb_preview}'
            f'<div class="output-path-box">'
            f'<b>💾 输出路径：</b>'
            f'<code class="ref-path" id="studio-out-file-{sid}" data-rel-path="{out_file_rel}" data-copy-value="{out_file_abs}">{out_file_abs}</code>'
            f'<button class="btn" type="button" onclick="copyCodeById(\'studio-out-file-{sid}\', this)">📋 复制输出路径</button>'
            f'<code id="studio-out-dir-{sid}" data-rel-path="{out_dir_rel}" data-copy-value="{out_dir_abs}" style="display:none">{out_dir_abs}</code>'
            f'<button class="btn" type="button" onclick="copyCodeById(\'studio-out-dir-{sid}\', this)">📁 复制输出目录</button>'
            f'</div>'
            f'{"".join(path_lines)}'
            f'<div class="block">'
            f'<div class="block-head"><h3>{prompt_heading}</h3>'
            f'<div style="display:flex;gap:0.4rem;flex-wrap:wrap">'
            f'<button class="btn primary" type="button" onclick="copyFromSibling(this)">{prompt_primary_btn}</button>'
            f'{raw_prompt_btn}'
            f'</div></div>'
            f'<pre class="copy-target">{flow_prompt_esc}</pre>'
            f'<pre id="studio-raw-prompt-{sid}" style="display:none">{prompt_esc}</pre>'
            f'</div></div></div>'
        )
    return "\n".join(cards)


def _build_shot_chain_html(mc: dict) -> str:
    sc = mc.get("shot_chain") or {}
    chain = sc.get("chain") or []
    if not chain:
        return '<div class="shot-meta">各镜独立生成后，按编号顺序导入 SceneBuilder / HyperFrames / 剪映拼接，再叠加字幕与音轨。</div>'
    strat = html_lib.escape(str(sc.get("strategy") or "continuity"))
    lis = "".join(f"<li>{html_lib.escape(str(c))}</li>" for c in chain)
    return f'<div class="shot-meta" style="margin-bottom:0.4rem">衔接策略：<code>{strat}</code></div><ul style="margin-left:1.3rem">{lis}</ul>'


def export_compilation(
    project_state: dict,
    output_path: str,
    input_path: Optional[str] = None,
    project_root: Optional[str] = None,
    agent_name: str = "WorkBuddy",
    storyboard_href: Optional[str] = None,
    literary_href: Optional[str] = None,
    provider_id: Optional[str] = None,
    include_sponsors: bool = True,
) -> None:
    """Render script-compilation.html — Phase 7.5 interactive multi-model delivery console."""
    script_dir = Path(__file__).resolve().parent.parent
    tpl_path = script_dir / "assets" / "templates" / "export" / "script-compilation.html"
    if tpl_path.exists():
        template = tpl_path.read_text(encoding="utf-8")
    else:
        raise FileNotFoundError(f"Template not found: {tpl_path}")

    mc = project_state.get("model_compilation") or {}
    meta = mc.get("_meta") or {}
    shots = mc.get("shots") or []
    if not isinstance(shots, list):
        shots = []
    registry = get_registry(project_state)

    in_p = Path(input_path) if input_path else None
    pr_p = Path(project_root) if project_root else None
    base_root = infer_base_root(project_state, in_p, script_dir, pr_p)
    in_dir = in_p.resolve().parent if in_p else None
    output_root_p = infer_output_root(project_state, in_p, base_root)

    siblings = _discover_siblings(
        output_path,
        explicit_storyboard=storyboard_href,
        explicit_literary=literary_href,
    )
    sb_href = siblings["storyboard"]
    lit_href = siblings["literary"]

    nav_parts = []
    if sb_href:
        nav_parts.append(f'<a class="nav-link" href="{html_lib.escape(sb_href)}">🖼 打开分镜板</a>')
    if lit_href:
        nav_parts.append(f'<a class="nav-link" href="{html_lib.escape(lit_href)}">📖 文学剧本</a>')

    panel_by_id = {}
    for p in safe_list(project_state.get("storyboard")):
        if isinstance(p, dict) and p.get("panel_id") is not None:
            panel_by_id[p["panel_id"]] = p

    durations = []
    for s in shots:
        try:
            durations.append(float(s.get("duration") or 0))
        except (TypeError, ValueError):
            pass
    total_dur_val = int(sum(durations)) if sum(durations).is_integer() else round(sum(durations), 1)
    total_duration = f"{total_dur_val}s / {len(shots)} 镜" if shots else "—"

    costs = []
    for s in shots:
        ce = s.get("cost_estimate") or {}
        c = ce.get("approx_display") or s.get("estimated_cost_cny")
        if c and str(c) not in costs:
            costs.append(str(c))
    est_cost = " + ".join(costs[:4]) + (" …" if len(costs) > 4 else "") if costs else "—"

    order = {"GOOD": 0, "DEGRADED": 1, "INSUFFICIENT": 2}
    worst = None
    for s in shots:
        q = ((s.get("_quality") or {}).get("overall")) or ""
        if q in order and (worst is None or order[q] > order[worst]):
            worst = q
    worst_quality = worst or ("GOOD" if shots else "—")

    target_model = str(mc.get("target_model") or meta.get("target_model") or "—")
    delivery_channel = mc.get("delivery_channel") or meta.get("delivery_channel") or "api_bundle"
    channel_labels = {
        "api_bundle": "API / CLI 工程包",
        "studio_runbook": "Web 工作台操作卡",
        "agent_handoff": f"通用 Agent 任务书 ({agent_name})",
    }
    adapter_status = mc.get("adapter_status") or meta.get("adapter_status") or (
        "measured" if "seedance-2-0" in target_model.lower() else "doc-inferred"
    )
    adapter_status_label = "✅ 实测" if adapter_status == "measured" else "📄 文档核实·未实测"
    prompt_style_label = mc.get("prompt_style_label") or "编译 Prompt"
    aspect_ratio = str((project_state.get("project") or {}).get("aspect_ratio") or "16:9")

    exec_format_labels = {
        "cli": "CLI 执行命令（仅文本，确认后由下游执行）",
        "http_json": "API REST JSON 请求体（仅文本，确认后提交）",
        "python_sdk": "Python SDK 调用代码（仅文本，确认后运行）",
        "studio_guide": "Web 工作台操作指引",
        "agent_prompt": f"{agent_name} 执行指令块",
    }

    output_root_abs = str(output_root_p)
    output_root_rel = _rel_from_base(output_root_p, base_root)

    shots_view = []
    total_ref_invocations = 0
    for idx, s in enumerate(shots, 1):
        s2 = dict(s)
        assets = derive_shot_assets(s, registry, base_root, in_dir, script_dir)
        total_ref_invocations += len(assets)
        intent = infer_shot_intent(s, assets)
        pmode = infer_prompt_mode(s, intent)
        out_fn, out_dir_abs, out_dir_rel, out_file_abs, out_file_rel = _shot_output_paths(
            s, idx, output_root_p, base_root, in_p
        )
        badge_raw = _format_asset_count_badge(assets, target_model)

        pid = s.get("panel_id")
        panel = panel_by_id.get(pid) if pid is not None else None
        sb_jump_href = f"{sb_href}#panel-{pid}" if (sb_href and pid is not None) else ""
        sb_preview_html = _build_sb_preview_html(panel, sb_jump_href, output_path, script_dir, base_root)

        shot_pack_raw = _build_shot_full_pack_text(
            s, idx, panel, assets, badge_raw, out_file_abs, out_dir_abs, aspect_ratio
        )

        exec_obj = s.get("execution") if isinstance(s.get("execution"), dict) else {}
        exec_fmt = exec_obj.get("format") or ("cli" if s.get("arkcli_command") else "cli")
        exec_payload = (exec_obj.get("command_or_payload") or s.get("arkcli_command") or "").strip()
        if not exec_payload:
            exec_payload = "# （当前镜头未生成命令行载荷；可切至上方「通用 Agent 任务书」或「Web 工作台操作卡」一键复制）"

        upload_steps = exec_obj.get("upload_steps") or []
        upload_text = "\n".join(str(u) for u in upload_steps) if isinstance(upload_steps, list) else str(upload_steps)

        ce = s.get("cost_estimate") or {}
        if ce.get("approx_display"):
            cost_disp = str(ce["approx_display"])
        elif s.get("estimated_cost_cny"):
            tok = f"（{s['estimated_tokens']} tokens）" if s.get("estimated_tokens") else ""
            cost_disp = f"{s['estimated_cost_cny']}{tok}"
        else:
            cost_disp = "—"

        cam_ctrl = s.get("camera_control")
        cam_ctrl_esc = html_lib.escape(json.dumps(cam_ctrl, ensure_ascii=False, indent=2)) if cam_ctrl else ""

        s2["_assets_raw"] = assets
        s2["_asset_count_badge"] = html_lib.escape(badge_raw)
        s2["_refs_html"] = build_refs_html(assets, output_path)
        s2["_compiled_prompt_esc"] = html_lib.escape(str(s.get("compiled_prompt") or ""))
        s2["_prompt_style_label"] = html_lib.escape(prompt_style_label)
        s2["_intent_label"] = html_lib.escape(INTENT_LABELS.get(intent, intent))
        s2["_prompt_mode_label"] = html_lib.escape(PROMPT_MODE_LABELS.get(pmode, pmode))
        s2["_output_filename"] = html_lib.escape(out_fn)
        s2["_output_dir_abs"] = html_lib.escape(out_dir_abs)
        s2["_output_dir_rel"] = html_lib.escape(out_dir_rel)
        s2["_output_file_abs"] = html_lib.escape(out_file_abs)
        s2["_output_file_abs_raw"] = out_file_abs
        s2["_output_file_rel"] = html_lib.escape(out_file_rel)
        s2["_sb_jump_href"] = html_lib.escape(sb_jump_href)
        s2["_sb_preview_html"] = sb_preview_html
        s2["_shot_full_pack_raw"] = shot_pack_raw
        s2["_shot_full_pack_esc"] = html_lib.escape(shot_pack_raw)
        s2["_exec_label"] = html_lib.escape(exec_format_labels.get(exec_fmt, "执行指令（仅文本）"))
        s2["_exec_payload_esc"] = html_lib.escape(exec_payload)
        s2["_upload_steps_esc"] = html_lib.escape(upload_text) if upload_text else ""
        s2["_camera_control_esc"] = cam_ctrl_esc
        s2["_cost_display"] = html_lib.escape(cost_disp)

        q = ((s.get("_quality") or {}).get("overall")) or ""
        s2["_quality_open"] = "open" if (q and q != "GOOD") else ""
        warnings = (s.get("_quality") or {}).get("warnings") or []
        s2["_quality_warnings_html"] = "".join("<li>" + html_lib.escape(str(w)) + "</li>" for w in warnings)
        s2["_subtitles"] = html_lib.escape(build_subtitle_line(project_state, pid))
        shots_view.append(s2)

    # Build Tab 2 (Agent Handoff) & Tab 3 (Web Studio Runbook)
    agent_groups = build_agent_handoff_groups(
        project_state, base_root, input_path=in_p, skill_root=script_dir,
        agent_name=agent_name, group_by="scene",
    )
    agent_full = build_agent_handoff_groups(
        project_state, base_root, input_path=in_p, skill_root=script_dir,
        agent_name=agent_name, group_by="all",
    )
    agent_full_md = agent_full[0]["markdown"] if agent_full else ""

    drawer_assets = build_studio_drawer_assets(project_state, base_root, input_path=in_p, skill_root=script_dir)
    ing_count = sum(1 for a in drawer_assets if a["role"] not in ("first_frame", "last_frame"))
    frame_count = len(drawer_assets) - ing_count
    asset_stats_label = (
        f"共引用 {len(drawer_assets)} 张素材（{ing_count} 全局参考 + {frame_count} 分镜首帧 · {total_ref_invocations} 镜次）"
    )

    studio_full_md = build_studio_runbook_markdown(
        project_state, base_root, input_path=in_p, skill_root=script_dir
    )
    master_bundle_md = _build_master_bundle_md(
        project_state, shots_view, drawer_assets, output_root_abs,
        asset_stats_label, target_model, aspect_ratio, total_duration,
    )
    all_paths_txt = _build_all_paths_txt(drawer_assets, shots_view, output_root_abs)

    # Execution provider routes (default: official; neutral & data-driven from references/providers/*.md)
    console_providers = _load_console_providers(script_dir, include_sponsors=include_sponsors)
    exec_prov_obj = mc.get("execution_provider") if isinstance(mc.get("execution_provider"), dict) else {}
    requested_provider = (provider_id or exec_prov_obj.get("id") or "official").strip() or "official"
    available_pids = {p["id"] for p in console_providers}
    active_provider = requested_provider if requested_provider in available_pids else "official"

    state_input_rel = _rel_from_base(in_p, base_root) if in_p else "project-state.json"
    shots_route_meta = []
    for s in shots_view:
        raw_a = s.get("_assets_raw") or []
        shots_route_meta.append({
            "shot_id": str(s.get("shot_id") or ""),
            "scene_id": s.get("scene_id") or 1,
            "panel_id": s.get("panel_id"),
            "duration": s.get("duration") or 5,
            "resolution": str(s.get("resolution") or "1080p"),
            "sub_model": str(s.get("sub_model") or ""),
            "output_file_rel": str(s.get("_output_file_rel") or ""),
            "compiled_prompt": str(s.get("compiled_prompt") or "").strip(),
            "negative_prompt": str(s.get("negative_prompt") or "").strip(),
            "assets": [
                {
                    "role": str(a.get("role") or "reference_image"),
                    "registry_key": str(a.get("registry_key") or ""),
                    "rel_path": str(a.get("rel_path") or ""),
                    "remote_url": str(
                        (a.get("remote_refs") or {}).get("public_url")
                        or (a.get("remote_refs") or {}).get("oss_url")
                        or ""
                    ),
                }
                for a in raw_a
            ],
        })

    routes_payload = {
        "default_provider": active_provider,
        "state_input_rel": state_input_rel,
        "target_model": target_model,
        "aspect_ratio": aspect_ratio,
        "generate_audio": ((project_state.get("audio_gen") or {}).get("route") == "native"),
        "project_title": str((project_state.get("project") or {}).get("title") or "Untitled"),
        "output_root_rel": output_root_rel,
        "custom_defaults": {
            "base_url": str(exec_prov_obj.get("base_url") or ""),
            "model_override": str(exec_prov_obj.get("model_override") or ""),
        },
        "providers": console_providers,
        "shots": shots_route_meta,
    }
    routes_json_safe = json.dumps(routes_payload, ensure_ascii=False).replace("</", "<\\/")

    simple_extra = {
        "compilation.nav_links_html": "".join(nav_parts),
        "compilation.target_model": html_lib.escape(safe_str(target_model)),
        "compilation.channel_label": html_lib.escape(channel_labels.get(delivery_channel, delivery_channel)),
        "compilation.adapter_status": html_lib.escape(adapter_status),
        "compilation.adapter_status_label": html_lib.escape(adapter_status_label),
        "compilation.asset_stats_label": html_lib.escape(asset_stats_label),
        "compilation.unique_asset_count": str(len(drawer_assets)),
        "compilation.ingredient_count": str(ing_count),
        "compilation.total_duration": html_lib.escape(safe_str(total_duration)),
        "compilation.est_cost": html_lib.escape(safe_str(est_cost)),
        "compilation.worst_quality": html_lib.escape(safe_str(worst_quality)),
        "compilation.shot_count": str(len(shots)),
        "compilation.base_root": html_lib.escape(str(base_root)),
        "compilation.output_root_abs": html_lib.escape(output_root_abs),
        "compilation.output_root_rel": html_lib.escape(output_root_rel),
        "compilation.master_bundle_md_esc": html_lib.escape(master_bundle_md),
        "compilation.all_paths_txt_esc": html_lib.escape(all_paths_txt),
        "compilation.provider_routes_json": routes_json_safe,
        "compilation.tab_api_active": "active" if delivery_channel == "api_bundle" else "",
        "compilation.tab_agent_active": "active" if delivery_channel == "agent_handoff" else "",
        "compilation.tab_studio_active": "active" if delivery_channel == "studio_runbook" else "",
        "compilation.agent_full_md_esc": html_lib.escape(agent_full_md),
        "compilation.agent_groups_html": _build_agent_groups_html(agent_groups),
        "compilation.studio_full_md_esc": html_lib.escape(studio_full_md),
        "compilation.studio_drawer_html": _build_studio_drawer_html(drawer_assets, output_path),
        "compilation.studio_cards_html": _build_studio_cards_html(shots_view, aspect_ratio, output_path, target_model=target_model),
        "compilation.shot_chain_html": _build_shot_chain_html(mc),
    }

    html = fill_html_template(template, project_state, simple_extra=simple_extra, shots=shots_view)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅ Compilation console HTML → {output_path}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(
        description="Muse Video Skill — Export Project State → polished HTML files"
    )
    parser.add_argument("--input", "-i", type=str, default=None,
                        help="Path to Project State JSON (default: stdin)")
    parser.add_argument("--literary", "-l", type=str, default=None,
                        help="Output path for literary script HTML")
    parser.add_argument("--storyboard", "-s", type=str, default=None,
                        help="Output path for storyboard gallery HTML")
    parser.add_argument("--compilation", "-c", type=str, default=None,
                        help="Output path for compilation preview HTML (Phase 7.5)")
    parser.add_argument("--all", "-a", type=str, default=None,
                        help="Base output path for both exports (appends -literary.html / -storyboard.html)")
    parser.add_argument("--project-root", type=str, default=None,
                        help="Optional local root directory for absolute asset path resolution")
    parser.add_argument("--agent-name", type=str, default="WorkBuddy",
                        help="Target general agent label for the agent handoff tab in --compilation")
    parser.add_argument("--storyboard-href", type=str, default=None,
                        help="Optional explicit href to storyboard HTML for bidirectional linkage")
    parser.add_argument("--compilation-href", type=str, default=None,
                        help="Optional explicit href to compilation console HTML for bidirectional linkage")
    parser.add_argument("--provider", type=str, default=None,
                        help="Default active execution provider route in compilation console (default: official)")
    parser.add_argument("--no-sponsor-routes", action="store_true",
                        help="Hide sponsored third-party routes in the compilation console (keeps Official Direct + Custom Endpoint only)")
    args = parser.parse_args()

    if not args.literary and not args.storyboard and not args.compilation and not args.all:
        parser.error("At least one of --literary, --storyboard, --compilation, or --all is required")

    if args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            project_state = json.load(f)
    else:
        project_state = json.load(sys.stdin)

    if args.literary:
        export_literary(project_state, args.literary)

    if args.storyboard:
        export_storyboard(
            project_state,
            args.storyboard,
            input_path=args.input,
            project_root=args.project_root,
            compilation_href=args.compilation_href or args.compilation,
            literary_href=args.literary,
        )

    if args.compilation:
        export_compilation(
            project_state,
            args.compilation,
            input_path=args.input,
            project_root=args.project_root,
            agent_name=args.agent_name,
            storyboard_href=args.storyboard_href or args.storyboard,
            literary_href=args.literary,
            provider_id=args.provider,
            include_sponsors=not args.no_sponsor_routes,
        )

    if args.all:
        base = args.all.rstrip("/")
        lit_out = f"{base}-literary.html"
        sb_out = f"{base}-storyboard.html"
        export_literary(project_state, lit_out)
        export_storyboard(
            project_state,
            sb_out,
            input_path=args.input,
            project_root=args.project_root,
            compilation_href=args.compilation_href or args.compilation,
            literary_href=lit_out,
        )


if __name__ == "__main__":
    main()
