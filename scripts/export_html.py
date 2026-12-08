#!/usr/bin/env python3
"""
Muse Video Skill — export_html.py
Input:  Project State JSON (stdin or --input file)
Output: Literary script HTML, storyboard gallery HTML, and/or compilation preview HTML (Phase 7.5)

Role: One job — render Project State → polished HTML export files.
      Uses templates from assets/templates/export/.
Schema-driven: reads from Project State JSON, no scene-type logic.
"""

import json
import sys
import os
import html as html_lib
import argparse
import re
from datetime import datetime, timezone
from pathlib import Path

VERSION = "0.5.0"

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from export_handoff import (  # noqa: E402
    INTENT_LABELS,
    PROMPT_MODE_LABELS,
    build_agent_handoff_groups,
    build_studio_drawer_assets,
    derive_shot_assets,
    get_registry,
    infer_base_root,
    infer_prompt_mode,
    infer_shot_intent,
    shot_output_filename,
)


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


def fill_html_template(template: str, project_state: dict, simple_extra: dict = None, shots: list = None) -> str:
    """Fill {{placeholder}} and {{#each}} blocks in HTML templates.
    simple_extra: extra top-level replacements (e.g. compilation summary chips).
    shots: pre-computed shot view list for {{#each model_compilation.shots}}."""
    project = project_state.get("project", {})
    script = project_state.get("script", {})
    director_notes = project_state.get("director_notes", {})
    sound = project_state.get("sound", {})
    storyboard = project_state.get("storyboard", [])
    if not isinstance(storyboard, list):
        storyboard = []

    # Simple replacements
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
        if inner.startswith("#"):
            return m.group(0)
        return simple.get(inner, m.group(0))

    result = re.sub(r"\{\{(.+?)\}\}", _repl_simple, template)

    # Expand each blocks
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
            block = block_tmpl
            block = _fill_item(block, item)
            parts.append(block)
        return text[: m.start()] + "".join(parts) + text[m.end() :]

    def _fill_item(block: str, item: dict) -> str:
        def _repl(m):
            inner = m.group(1).strip()
            if inner.startswith("#") or inner.startswith("/"):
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
            body = m.group(2)
            node = item
            for p in field.split("."):
                if isinstance(node, dict):
                    node = node.get(p)
                else:
                    node = None
                    break
            return body if node else ""

        # Innermost-first loop — nested {{#if}} blocks inside each-items resolve correctly.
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

    # Top-level {{#if KEY}}…{{else}}…{{/if}} resolved via simple values (unknown keys left to cleanup)
    def _top_if(m):
        field = m.group(1).strip()
        if field not in simple:
            return m.group(0)
        return m.group(2) if simple.get(field) else (m.group(3) or "")
    result = re.sub(
        r"\{\{#if\s+([^\s{}]+)\}\}((?:(?!\{\{#if)[\s\S])*?)\{\{else\}\}((?:(?!\{\{#if)[\s\S])*?)\{\{/if\}\}",
        _top_if, result)

    # Cleanup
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
    """Render subtitles bound to a panel → compact display line (batch F2, v0.34.0).

    Reads top-level subtitles[]; entries without panel_id (unbound) are skipped.
    """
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


def export_storyboard(project_state: dict, output_path: str) -> None:
    """Render script-storyboard.html."""
    script_dir = Path(__file__).resolve().parent.parent
    tpl_path = script_dir / "assets" / "templates" / "export" / "script-storyboard.html"
    if tpl_path.exists():
        template = tpl_path.read_text(encoding="utf-8")
    else:
        raise FileNotFoundError(f"Template not found: {tpl_path}")

    state = dict(project_state)
    panels = project_state.get("storyboard")
    if isinstance(panels, list):
        new_panels = []
        for p in panels:
            if isinstance(p, dict):
                p2 = dict(p)
                p2["_subtitles"] = build_subtitle_line(project_state, p.get("panel_id"))
                new_panels.append(p2)
            else:
                new_panels.append(p)
        state["storyboard"] = new_panels

    html = fill_html_template(template, state)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅ Storyboard HTML → {output_path}", file=sys.stderr)


def _thumb_src(abs_path: str, local_path: str, output_path: str) -> str:
    """Compute a browser-friendly thumbnail src relative to output HTML dir when possible."""
    if abs_path and Path(abs_path).exists():
        try:
            rel = os.path.relpath(abs_path, Path(output_path).resolve().parent)
            return rel.replace("\\", "/")
        except ValueError:
            return "file:///" + abs_path.replace("\\", "/")
    return str(local_path or "").replace("\\", "/")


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
            f'<div class="shot-meta">用于：{used}</div>'
            f'<code class="ref-path" data-rel-path="{rel_esc}" data-copy-value="{abs_esc}">{abs_esc}</code>'
            f'<div><button class="btn" type="button" onclick="copyPathBtn(this)">📋 复制路径</button></div>'
            f'</div></div>'
        )
    return '<div class="drawer-grid">' + "".join(items) + "</div>"


def _build_studio_cards_html(shots_view: list, aspect_ratio: str) -> str:
    cards = []
    for s in shots_view:
        sid = html_lib.escape(str(s.get("shot_id") or "?"))
        dur = html_lib.escape(str(s.get("duration") or "?"))
        fn = html_lib.escape(str(s.get("_output_filename") or "shot.mp4"))
        assets = s.get("_assets_raw") or []
        ff = [a for a in assets if a["role"] == "first_frame"]
        lf = [a for a in assets if a["role"] == "last_frame"]
        ing = [a for a in assets if a["role"] not in ("first_frame", "last_frame")]
        mode = html_lib.escape(str(s.get("sub_model") or ("Frames to Video" if ff else "Ingredients to Video")))
        prompt_esc = s.get("_compiled_prompt_esc") or ""

        path_lines = []
        if ff:
            a = ff[0]
            path_lines.append(
                f'<div class="studio-path-line ref-row"><span class="ref-idx">Start Frame</span>'
                f'<code class="ref-path" data-rel-path="{html_lib.escape(a["rel_path"])}" '
                f'data-copy-value="{html_lib.escape(a["abs_path"])}">{html_lib.escape(a["abs_path"])}</code>'
                f'<button class="btn" type="button" onclick="copyPathBtn(this)">📋 复制路径</button></div>'
            )
        if lf:
            a = lf[0]
            path_lines.append(
                f'<div class="studio-path-line ref-row"><span class="ref-idx">End Frame</span>'
                f'<code class="ref-path" data-rel-path="{html_lib.escape(a["rel_path"])}" '
                f'data-copy-value="{html_lib.escape(a["abs_path"])}">{html_lib.escape(a["abs_path"])}</code>'
                f'<button class="btn" type="button" onclick="copyPathBtn(this)">📋 复制路径</button></div>'
            )
        if ing:
            top3 = ", ".join(f'<code>{html_lib.escape(a["registry_key"])}</code>' for a in ing[:3])
            ov = ""
            if len(ing) > 3:
                ov = ' <span class="ref-pend">（溢出未选：' + html_lib.escape(", ".join(a["registry_key"] for a in ing[3:])) + "）</span>"
            path_lines.append(f'<div class="ref-row"><span class="ref-idx">Ingredients</span><span>{top3}{ov}</span></div>')

        cards.append(
            f'<div class="card">'
            f'<div class="card-head">'
            f'<input class="shot-check" type="checkbox" data-check-shot="{sid}" '
            f'onclick="toggleShotDone(\'{sid}\', this.checked)" title="标记该镜已生成" />'
            f'<span class="shot-id">{sid}</span>'
            f'<span class="badge intent">{mode}</span>'
            f'<span class="shot-meta">{html_lib.escape(aspect_ratio)} · {dur}s · 建议保存为 <code>{fn}</code></span>'
            f'</div>'
            f'<div class="card-body">'
            f'{"".join(path_lines)}'
            f'<div class="block">'
            f'<div class="block-head"><h3>一键复制 Prompt</h3>'
            f'<button class="btn primary" type="button" onclick="copyFromSibling(this)">📋 复制 Prompt</button></div>'
            f'<pre class="copy-target">{prompt_esc}</pre>'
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
    input_path: str = None,
    project_root: str = None,
    agent_name: str = "WorkBuddy",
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

    target_model = mc.get("target_model") or meta.get("target_model") or "—"
    delivery_channel = mc.get("delivery_channel") or meta.get("delivery_channel") or "api_bundle"
    channel_labels = {
        "api_bundle": "API / CLI 工程包",
        "studio_runbook": "Web 工作台操作卡",
        "agent_handoff": f"通用 Agent 任务书 ({agent_name})",
    }
    adapter_status = mc.get("adapter_status") or meta.get("adapter_status") or (
        "measured" if "seedance-2-0" in str(target_model).lower() else "doc-inferred"
    )
    adapter_status_label = "✅ 实测" if adapter_status == "measured" else "📄 文档核实·未实测"
    prompt_style_label = mc.get("prompt_style_label") or "编译 Prompt"

    exec_format_labels = {
        "cli": "CLI 执行命令（仅文本，确认后由下游执行）",
        "http_json": "API REST JSON 请求体（仅文本，确认后提交）",
        "python_sdk": "Python SDK 调用代码（仅文本，确认后运行）",
        "studio_guide": "Web 工作台操作指引",
        "agent_prompt": f"{agent_name} 执行指令块",
    }

    shots_view = []
    for idx, s in enumerate(shots, 1):
        s2 = dict(s)
        assets = derive_shot_assets(s, registry, base_root, in_dir, script_dir)
        intent = infer_shot_intent(s, assets)
        pmode = infer_prompt_mode(s, intent)
        out_fn = shot_output_filename(s, idx)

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
        s2["_refs_html"] = build_refs_html(assets, output_path)
        s2["_compiled_prompt_esc"] = html_lib.escape(str(s.get("compiled_prompt") or ""))
        s2["_prompt_style_label"] = html_lib.escape(prompt_style_label)
        s2["_intent_label"] = html_lib.escape(INTENT_LABELS.get(intent, intent))
        s2["_prompt_mode_label"] = html_lib.escape(PROMPT_MODE_LABELS.get(pmode, pmode))
        s2["_output_filename"] = html_lib.escape(out_fn)
        s2["_exec_label"] = html_lib.escape(exec_format_labels.get(exec_fmt, "执行指令（仅文本）"))
        s2["_exec_payload_esc"] = html_lib.escape(exec_payload)
        s2["_upload_steps_esc"] = html_lib.escape(upload_text) if upload_text else ""
        s2["_camera_control_esc"] = cam_ctrl_esc
        s2["_cost_display"] = html_lib.escape(cost_disp)

        q = ((s.get("_quality") or {}).get("overall")) or ""
        s2["_quality_open"] = "open" if (q and q != "GOOD") else ""
        warnings = (s.get("_quality") or {}).get("warnings") or []
        s2["_quality_warnings_html"] = "".join("<li>" + html_lib.escape(str(w)) + "</li>" for w in warnings)
        s2["_subtitles"] = build_subtitle_line(project_state, s.get("panel_id"))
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
    aspect_ratio = str((project_state.get("project") or {}).get("aspect_ratio") or "16:9")

    simple_extra = {
        "compilation.target_model": html_lib.escape(safe_str(target_model)),
        "compilation.channel_label": html_lib.escape(channel_labels.get(delivery_channel, delivery_channel)),
        "compilation.adapter_status": html_lib.escape(adapter_status),
        "compilation.adapter_status_label": html_lib.escape(adapter_status_label),
        "compilation.total_duration": html_lib.escape(safe_str(total_duration)),
        "compilation.est_cost": html_lib.escape(safe_str(est_cost)),
        "compilation.worst_quality": html_lib.escape(safe_str(worst_quality)),
        "compilation.shot_count": str(len(shots)),
        "compilation.base_root": html_lib.escape(str(base_root)),
        "compilation.tab_api_active": "active" if delivery_channel == "api_bundle" else "",
        "compilation.tab_agent_active": "active" if delivery_channel == "agent_handoff" else "",
        "compilation.tab_studio_active": "active" if delivery_channel == "studio_runbook" else "",
        "compilation.agent_full_md_esc": html_lib.escape(agent_full_md),
        "compilation.agent_groups_html": _build_agent_groups_html(agent_groups),
        "compilation.studio_drawer_html": _build_studio_drawer_html(drawer_assets, output_path),
        "compilation.studio_cards_html": _build_studio_cards_html(shots_view, aspect_ratio),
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
                        help="Optional local root directory for absolute asset path resolution in --compilation")
    parser.add_argument("--agent-name", type=str, default="WorkBuddy",
                        help="Target general agent label for the agent handoff tab in --compilation")
    args = parser.parse_args()

    if not args.literary and not args.storyboard and not args.compilation and not args.all:
        parser.error("At least one of --literary, --storyboard, --compilation, or --all is required")

    # Load Project State
    if args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            project_state = json.load(f)
    else:
        project_state = json.load(sys.stdin)

    # Export literary
    if args.literary:
        export_literary(project_state, args.literary)

    # Export storyboard
    if args.storyboard:
        export_storyboard(project_state, args.storyboard)

    # Export compilation preview
    if args.compilation:
        export_compilation(
            project_state,
            args.compilation,
            input_path=args.input,
            project_root=args.project_root,
            agent_name=args.agent_name,
        )

    # Export both
    if args.all:
        base = args.all.rstrip("/")
        export_literary(project_state, f"{base}-literary.html")
        export_storyboard(project_state, f"{base}-storyboard.html")


if __name__ == "__main__":
    main()
