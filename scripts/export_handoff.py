#!/usr/bin/env python3
"""
Muse Video Skill — export_handoff.py
Deterministic multi-channel handoff exporter for Phase 7.5 model_compilation.

Generates copy-paste-ready Markdown deliverables with real local absolute paths:
  - agent_handoff  : Per-scene & full-film task packs for general agents (WorkBuddy, OpenClaw, etc.)
  - studio_runbook : Web studio step-by-step runbook (Google Flow Ingredients/Frames/SceneBuilder, etc.)
  - api_bundle     : Upload steps + API/CLI commands/payloads checklist

Usage:
  python scripts/export_handoff.py --input projects/guangdong-slipper/project-state.json --out-dir exports/
  python scripts/export_handoff.py --input state.json --out-dir exports/ --format agent --agent-name WorkBuddy
  python scripts/export_handoff.py --input state.json --out-dir exports/ --format all
"""

import argparse
import csv
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import OrderedDict
from pathlib import Path
from typing import Optional
from urllib.parse import quote

VERSION = "0.3.0"

INTENT_LABELS = {
    "first_frame_lock": "首帧保真",
    "subject_fidelity": "主体/产品还原",
    "multi_shot": "多镜叙事",
    "free_generation": "自由生成",
}

PROMPT_MODE_LABELS = {
    "motion_first": "运动优先",
    "full_visual": "全量视觉",
}


# ─── Path & asset helpers (shared with export_html.py) ────────────────────────

def infer_base_root(state: dict, input_path: Optional[Path], skill_root: Path, project_root: Optional[Path] = None) -> Path:
    """Determine the canonical root directory for resolving relative paths."""
    if project_root:
        return project_root.resolve()
    mc = state.get("model_compilation") or {}
    if mc.get("project_root"):
        p = Path(mc["project_root"])
        if p.exists():
            return p.resolve()

    # Check if file_registry local_paths are relative to skill_root (e.g. 'projects/xxx/frames/...')
    registry = state.get("file_registry") or mc.get("file_registry") or {}
    if isinstance(registry, dict):
        for entry in registry.values():
            if not isinstance(entry, dict):
                continue
            lp = entry.get("local_path")
            if not lp:
                continue
            p = Path(lp)
            if p.is_absolute():
                continue
            if input_path and (input_path.resolve().parent / p).exists():
                return input_path.resolve().parent
            if (skill_root / p).exists():
                return skill_root.resolve()

    if input_path:
        return input_path.resolve().parent
    return skill_root.resolve()


def resolve_local_path(
    raw_path: str,
    base_root: Path,
    input_dir: Optional[Path] = None,
    skill_root: Optional[Path] = None,
) -> tuple[str, str, bool]:
    """Resolve raw_path to (abs_windows_or_os_path, rel_path_from_base, exists_on_disk)."""
    if not raw_path:
        return "", "", False
    p = Path(raw_path)
    if p.is_absolute():
        abs_p = p
        try:
            rel = str(abs_p.relative_to(base_root))
        except ValueError:
            rel = raw_path
        return str(abs_p), rel.replace("\\", "/"), abs_p.exists()

    candidates = [base_root / p]
    if input_dir:
        candidates.append(input_dir / p)
    if skill_root:
        candidates.append(skill_root / p)

    for c in candidates:
        if c.exists():
            resolved = c.resolve()
            try:
                rel = str(resolved.relative_to(base_root)).replace("\\", "/")
            except ValueError:
                rel = raw_path.replace("\\", "/")
            return str(resolved), rel, True

    fallback = (base_root / p).resolve()
    return str(fallback), raw_path.replace("\\", "/"), False


def infer_project_dir(state: dict, input_path: Optional[Path], base_root: Path) -> Path:
    """Infer the specific project directory (parent of project-state.json when known)."""
    if input_path:
        return input_path.resolve().parent
    return base_root


def infer_output_root(state: dict, input_path: Optional[Path], base_root: Path) -> Path:
    """Infer the renders output root directory without double-appending 'renders'."""
    mc = state.get("model_compilation") or {}
    if mc.get("output_root"):
        out_p = Path(str(mc["output_root"]))
        if out_p.is_absolute():
            return out_p.resolve()
        if str(mc["output_root"]).replace("\\", "/").startswith("projects/") or not input_path:
            return (base_root / out_p).resolve()
        return (input_path.resolve().parent / out_p).resolve()
    return (infer_project_dir(state, input_path, base_root) / "renders").resolve()


def resolve_output_dir(raw_dir: str, base_root: Path, input_path: Optional[Path] = None) -> Path:
    """Resolve an output_dir field cleanly against base_root or project dir."""
    p = Path(str(raw_dir))
    if p.is_absolute():
        return p.resolve()
    norm = str(raw_dir).replace("\\", "/")
    if norm.startswith("projects/") or not input_path:
        return (base_root / p).resolve()
    return (input_path.resolve().parent / p).resolve()


def get_registry(state: dict) -> dict:
    reg = state.get("file_registry")
    if isinstance(reg, dict) and reg:
        return reg
    mc = state.get("model_compilation") or {}
    legacy = mc.get("file_registry")
    return legacy if isinstance(legacy, dict) else {}


def derive_shot_assets(
    shot: dict,
    registry: dict,
    base_root: Path,
    input_dir: Optional[Path] = None,
    skill_root: Optional[Path] = None,
) -> list[dict]:
    """Return priority-ordered asset descriptors with resolved local absolute paths."""
    raw_items: list[dict] = []

    if isinstance(shot.get("ordered_assets"), list) and shot["ordered_assets"]:
        for idx, oa in enumerate(shot["ordered_assets"], 1):
            if not isinstance(oa, dict):
                continue
            key = str(oa.get("registry_key") or "")
            entry = registry.get(key) or {}
            lp = oa.get("local_path") or entry.get("local_path") or ""
            abs_p = oa.get("abs_path")
            if abs_p:
                rel = lp.replace("\\", "/")
                exists = Path(abs_p).exists()
            else:
                abs_p, rel, exists = resolve_local_path(lp, base_root, input_dir, skill_root)
            raw_items.append({
                "priority": oa.get("priority", idx),
                "registry_key": key,
                "role": oa.get("role") or entry.get("role") or "reference_image",
                "model_slot": oa.get("model_slot") or f"ref_{idx}",
                "weight_hint": oa.get("weight_hint") if oa.get("weight_hint") is not None else entry.get("weight"),
                "local_path": lp,
                "rel_path": rel,
                "abs_path": abs_p,
                "exists": exists,
                "source": entry.get("source") or "—",
                "file_id": entry.get("file_id") or "",
                "remote_refs": entry.get("remote_refs") or {},
                "in_registry": bool(entry),
            })
        return raw_items

    # Derive from multimodal_refs (backward compatible with v0.30-v0.36)
    mr = shot.get("multimodal_refs") or {}
    entries_to_add: list[tuple[str, str, str]] = []
    if mr.get("first_frame_ref"):
        entries_to_add.append(("first_frame", "首帧", str(mr["first_frame_ref"])))
    if mr.get("last_frame_ref"):
        entries_to_add.append(("last_frame", "尾帧", str(mr["last_frame_ref"])))
    for i, key in enumerate(mr.get("image_refs") or [], 1):
        entries_to_add.append(("reference_image", f"参考图{i}", str(key)))
    if mr.get("video_ref"):
        entries_to_add.append(("video_ref", "视频参考", str(mr["video_ref"])))
    if mr.get("audio_ref"):
        entries_to_add.append(("audio_ref", "音频参考", str(mr["audio_ref"])))

    for prio, (role, slot_label, key) in enumerate(entries_to_add, 1):
        entry = registry.get(key) or {}
        lp = entry.get("local_path") or ""
        abs_p, rel, exists = resolve_local_path(lp, base_root, input_dir, skill_root)
        asset_meta = entry.get("asset") or {}
        semantic_role = role
        if role == "reference_image" and asset_meta.get("asset_type"):
            atype = asset_meta["asset_type"]
            if atype == "character":
                semantic_role = "character_anchor"
            elif atype == "product":
                semantic_role = "product_anchor"
        raw_items.append({
            "priority": prio,
            "registry_key": key,
            "role": semantic_role,
            "model_slot": slot_label,
            "weight_hint": entry.get("weight"),
            "local_path": lp,
            "rel_path": rel,
            "abs_path": abs_p,
            "exists": exists,
            "source": entry.get("source") or "—",
            "file_id": entry.get("file_id") or "",
            "remote_refs": entry.get("remote_refs") or {},
            "in_registry": bool(entry),
        })
    return raw_items


def infer_shot_intent(shot: dict, assets: list[dict]) -> str:
    if shot.get("shot_intent"):
        return str(shot["shot_intent"])
    if shot.get("panel_ids") and len(shot["panel_ids"]) > 1:
        return "multi_shot"
    has_ff = any(a["role"] == "first_frame" for a in assets)
    if has_ff:
        return "first_frame_lock"
    if assets:
        return "subject_fidelity"
    return "free_generation"


def infer_prompt_mode(shot: dict, intent: str) -> str:
    if shot.get("prompt_mode"):
        return str(shot["prompt_mode"])
    prompt = shot.get("compiled_prompt") or ""
    if "<Rhythm>" in prompt and "<Scene>" not in prompt:
        return "motion_first"
    return "full_visual"


def shot_output_filename(shot: dict, idx: int) -> str:
    exec_obj = shot.get("execution") or {}
    if exec_obj.get("output_filename"):
        return str(exec_obj["output_filename"])
    pid = shot.get("panel_id")
    if pid is not None:
        return f"shot_p{pid}.mp4"
    sid = str(shot.get("shot_id") or f"S{idx:02d}").lower()
    return f"shot_{sid}.mp4"


def _scene_title_map(state: dict) -> dict:
    mapping = {}
    for sc in ((state.get("script") or {}).get("scenes") or []):
        if isinstance(sc, dict) and sc.get("scene_id") is not None:
            mapping[sc["scene_id"]] = sc.get("scene_title") or f"场景 {sc['scene_id']}"
    return mapping


def _audio_rule_line(state: dict) -> str:
    route = ((state.get("audio_gen") or {}).get("route")) or ""
    if route == "native":
        return "开启原生音画同步，按提示词中的对白/音效要求生成同步音频"
    if route == "mixed":
        return "按镜头需要保留原生环境音（或静音），外部配乐/旁白由后期独立对轨"
    return "不要生成音频（静音输出），音频/配乐由后期独立制作"


# ─── 1. Agent Handoff Builder (WorkBuddy / OpenClaw / Generic Agent) ──────────

def build_agent_handoff_groups(
    state: dict,
    base_root: Path,
    input_path: Optional[Path] = None,
    skill_root: Optional[Path] = None,
    agent_name: str = "WorkBuddy",
    group_by: str = "scene",
    max_per_group: int = 6,
) -> list[dict]:
    """Build per-scene (or full-film) ready-to-paste Markdown handoff packs."""
    mc = state.get("model_compilation") or {}
    shots = mc.get("shots") or []
    registry = get_registry(state)
    input_dir = input_path.resolve().parent if input_path else None
    output_root = infer_output_root(state, input_path, base_root)
    scene_titles = _scene_title_map(state)

    project = state.get("project") or {}
    aspect_ratio = project.get("aspect_ratio") or "16:9"
    audio_line = _audio_rule_line(state)

    # Group shots
    grouped: OrderedDict[str, dict] = OrderedDict()

    if isinstance(mc.get("batch_groups"), list) and mc["batch_groups"] and group_by != "all":
        shot_by_id = {str(s.get("shot_id")): (i, s) for i, s in enumerate(shots, 1) if isinstance(s, dict)}
        for bg in mc["batch_groups"]:
            if not isinstance(bg, dict):
                continue
            gid = str(bg.get("group_id") or "batch")
            g_shots = [shot_by_id[sid] for sid in (bg.get("shot_ids") or []) if sid in shot_by_id]
            if g_shots:
                raw_od = bg.get("output_dir")
                od = str(resolve_output_dir(raw_od, base_root, input_path)) if raw_od else str((output_root / gid).resolve())
                grouped[gid] = {
                    "group_id": gid,
                    "title": bg.get("title") or gid.upper(),
                    "output_dir": od,
                    "shots": g_shots,
                    "global_rules": bg.get("global_rules") or [],
                }
    elif group_by == "all":
        grouped["all"] = {
            "group_id": "all",
            "title": project.get("title") or "全片任务包",
            "output_dir": str(output_root),
            "shots": [(i, s) for i, s in enumerate(shots, 1) if isinstance(s, dict)],
            "global_rules": [],
        }
    else:
        by_scene: OrderedDict[int, list] = OrderedDict()
        for idx, s in enumerate(shots, 1):
            if not isinstance(s, dict):
                continue
            sc_id = s.get("scene_id") if s.get("scene_id") is not None else 0
            by_scene.setdefault(sc_id, []).append((idx, s))

        for sc_id, sc_shots in by_scene.items():
            sc_title = scene_titles.get(sc_id, f"场景 {sc_id}" if sc_id else "默认分组")
            if len(sc_shots) <= max_per_group:
                gid = f"s{sc_id}" if sc_id else "batch"
                grouped[gid] = {
                    "group_id": gid,
                    "title": f"S{sc_id}（{sc_title}）" if sc_id else sc_title,
                    "output_dir": str((output_root / gid).resolve()),
                    "shots": sc_shots,
                    "global_rules": [],
                }
            else:
                for chunk_idx in range(0, len(sc_shots), max_per_group):
                    part = chr(ord("a") + chunk_idx // max_per_group)
                    gid = f"s{sc_id}-{part}"
                    grouped[gid] = {
                        "group_id": gid,
                        "title": f"S{sc_id}-{part.upper()}（{sc_title}）",
                        "output_dir": str((output_root / f"s{sc_id}").resolve()),
                        "shots": sc_shots[chunk_idx : chunk_idx + max_per_group],
                        "global_rules": [],
                    }

    results = []
    for gid, g in grouped.items():
        g_shots = g["shots"]
        res_set = sorted({str(s.get("resolution") or "1080p") for _, s in g_shots})
        res_str = " / ".join(res_set) if res_set else "1080p"
        out_dir = g["output_dir"]
        filenames = [shot_output_filename(s, idx) for idx, s in g_shots]
        filenames_str = "、".join(f"`{fn}`" for fn in filenames)

        lines = [
            f"# {agent_name} 任务包 · {g['title']}",
            "",
            f"> 用法：{agent_name} 切至「生成视频」模式 → **一键复制下方整段直接粘贴**即可。",
            f"> 目标模型/策略：`{mc.get('target_model') or '自动选通道'}` ｜ 输出目录：`{out_dir}`",
            "",
            "---",
            "",
            f"请生成以下 {len(g_shots)} 条镜头视频（**一条一条单独生成，不要拼接成一条**）：",
            "",
            "**通用要求（全部镜头适用）**：",
            f"- 比例 {aspect_ratio} ｜ 分辨率 {res_str} ｜ 输出 MP4（H.264）｜ 无水印、画面上不要任何文字（字幕由后期烧录）",
            f"- {audio_line}",
            "- 不要剪辑、不要调色、不要加转场或音轨：保留原始输出",
            "- 每条镜头已标注优先级：「首帧保真」→ 优先走首帧锁定通道；「主体/产品还原」→ 优先走多参考通道",
            "- 参考图按优先级顺序传入：第 1 张影响最强（若支持权重则按括号建议值；不支持权重则以先后顺序表达优先级）",
            f"- 输出文件请严格命名为 {filenames_str} 并放入目录：",
            f"  `{out_dir}`",
            "  （若无法自定义文件名，请集中放入该目录，并在回复中告知实际文件名对应关系）",
        ]
        for extra_rule in g.get("global_rules") or []:
            lines.append(f"- {extra_rule}")

        lines.append("")

        for idx, s in g_shots:
            assets = derive_shot_assets(s, registry, base_root, input_dir, skill_root)
            intent = infer_shot_intent(s, assets)
            pmode = infer_prompt_mode(s, intent)
            fn = shot_output_filename(s, idx)
            sid = s.get("shot_id") or f"S{idx:02d}"
            dur = s.get("duration") or 5
            sub_m = s.get("sub_model")
            sub_badge = f" ｜ 通道：`{sub_m}`" if sub_m else ""

            lines.append("---")
            lines.append("")
            lines.append(
                f"## {sid} → `{fn}`（时长 {dur} 秒）｜优先级：**{INTENT_LABELS.get(intent, intent)}**{sub_badge}"
            )
            lines.append("")

            ff_assets = [a for a in assets if a["role"] == "first_frame"]
            lf_assets = [a for a in assets if a["role"] == "last_frame"]
            other_assets = [a for a in assets if a["role"] not in ("first_frame", "last_frame")]

            if ff_assets:
                a = ff_assets[0]
                miss = " ⚠️（磁盘未找到）" if not a["exists"] else ""
                lines.append(f"- **首帧图**：`{a['abs_path']}`{miss}")
            if lf_assets:
                a = lf_assets[0]
                miss = " ⚠️（磁盘未找到）" if not a["exists"] else ""
                lines.append(f"- **尾帧图**：`{a['abs_path']}`{miss}")

            if assets:
                lines.append("- **参考图（按优先级顺序传入）**：")
                for rank, a in enumerate(assets, 1):
                    w = f"，建议权重 {a['weight_hint']}" if a.get("weight_hint") is not None else ""
                    miss = " ⚠️（磁盘未找到）" if not a["exists"] else ""
                    lines.append(f"  {rank}. `{a['abs_path']}`（{a['model_slot']} / `{a['registry_key']}`{w}）{miss}")
            else:
                lines.append("- **参考图**：无（纯文生视频）")

            lines.append("")
            lines.append(f"**视频提示词（{PROMPT_MODE_LABELS.get(pmode, pmode)}）**：")
            lines.append("```")
            lines.append((s.get("compiled_prompt") or "").strip())
            lines.append("```")
            if s.get("negative_prompt"):
                lines.append(f"- **负向提示词**：`{s['negative_prompt']}`")
            lines.append("")

        lines.append("---")
        lines.append("")
        lines.append(f"**完成后请回复**：全部 {len(g_shots)} 条视频的实际文件名、保存路径与生成状态（成功/失败）。")

        results.append({
            "group_id": gid,
            "title": g["title"],
            "shot_count": len(g_shots),
            "output_dir": out_dir,
            "markdown": "\n".join(lines),
        })

    return results


def build_flow_chat_prompt(
    shot: dict,
    assets: list[dict],
    aspect_ratio: str = "16:9",
) -> str:
    """Wrap compiled_prompt with a zero-question Google Flow AI Chat directive (live-measured v0.37.3)."""
    raw = (shot.get("compiled_prompt") or "").strip()
    if not raw:
        return ""
    if raw.startswith(("请使用", "请以附图", "请生成")):
        return raw

    dur = shot.get("duration") or 4
    ff = [a for a in assets if a.get("role") == "first_frame"]
    ing = [a for a in assets if a.get("role") not in ("first_frame", "last_frame")]

    if ff and ing:
        header = (
            f"请使用参考图生视频模式（Omni 1.2 Flash），严格保持第一张分镜图的构图、机位与光影，"
            f"并结合附带的角色/产品参考图保持外观一致，生成 {dur} 秒 {aspect_ratio} 720p 视频（1 个）："
        )
    elif ff:
        header = (
            f"请以附图作为首帧图（首帧图生视频模式，Omni 1.2 Flash），"
            f"生成 {dur} 秒 {aspect_ratio} 720p 视频（1 个）："
        )
    else:
        header = (
            f"请使用参考图生视频模式（Omni 1.2 Flash），结合附带参考图，"
            f"生成 {dur} 秒 {aspect_ratio} 720p 视频（1 个）："
        )
    return f"{header}\n\n{raw}"


# ─── 2. Web Studio Runbook Builder (Google Flow / Web UIs) ────────────────────

def build_studio_drawer_assets(
    state: dict,
    base_root: Path,
    input_path: Optional[Path] = None,
    skill_root: Optional[Path] = None,
) -> list[dict]:
    """Deduplicated asset drawer list for Step 0 upload in Web Studios (e.g., Google Flow)."""
    mc = state.get("model_compilation") or {}
    shots = mc.get("shots") or []
    registry = get_registry(state)
    input_dir = input_path.resolve().parent if input_path else None

    seen: OrderedDict[str, dict] = OrderedDict()
    for s in shots:
        if not isinstance(s, dict):
            continue
        for a in derive_shot_assets(s, registry, base_root, input_dir, skill_root):
            key = a["registry_key"]
            if key not in seen:
                a_copy = dict(a)
                a_copy["used_in_shots"] = [str(s.get("shot_id") or "?")]
                seen[key] = a_copy
            else:
                sid = str(s.get("shot_id") or "?")
                if sid not in seen[key]["used_in_shots"]:
                    seen[key]["used_in_shots"].append(sid)
    return list(seen.values())


def build_studio_runbook_markdown(
    state: dict,
    base_root: Path,
    input_path: Optional[Path] = None,
    skill_root: Optional[Path] = None,
) -> str:
    """Build a Web Studio step-by-step runbook (e.g., Google Flow Ingredients + Frames + SceneBuilder)."""
    mc = state.get("model_compilation") or {}
    shots = mc.get("shots") or []
    registry = get_registry(state)
    input_dir = input_path.resolve().parent if input_path else None
    output_root = infer_output_root(state, input_path, base_root)
    project = state.get("project") or {}
    target_model = mc.get("target_model") or "Google Flow (Veo 3.1)"
    aspect_ratio = project.get("aspect_ratio") or "16:9"

    drawer = build_studio_drawer_assets(state, base_root, input_path, skill_root)
    ingredients = [a for a in drawer if a["role"] not in ("first_frame", "last_frame")]
    frames = [a for a in drawer if a["role"] in ("first_frame", "last_frame")]
    out_root = str(output_root)
    total_refs_calls = sum(
        len(derive_shot_assets(s, registry, base_root, input_dir, skill_root))
        for s in shots if isinstance(s, dict)
    )

    lines = [
        f"# Web 工作台操作卡 — {project.get('title') or 'Untitled'}",
        "",
        f"> **目标工作台/模型**：`{target_model}` ｜ **比例**：`{aspect_ratio}` ｜ **总镜数**：{len(shots)}",
        f"> **引用素材统计**：共 {len(drawer)} 张唯一素材（{len(ingredients)} 张全局 Ingredients + {len(frames)} 张分镜首/尾帧 · 累计 {total_refs_calls} 镜次引用）",
        f"> **视频输出根目录**：`{out_root}`",
        "> **Web 沙盒实测动线（S01 10/10 验证）**：① 将主角三视图建入左侧「角色」，全选 `frames/` 其余图片批量拖入「库」；② 对话框附「分镜图 + 角色卡/产品图（总计 ≤3 项）」直接粘贴下方 **Flow 对话指令** 发送（Omni 1.2 Flash 720p 约 3 点/秒，首次可点「在项目中一律批准」）；③ 成片后右上角直接下载 **`1080p 已高清重塑`**。",
        "",
        "---",
        "",
        f"## Step 0 · 批量入库与全局参考清单（{len(ingredients)} 张全局 Ingredients）",
        "",
    ]

    if ingredients:
        for i, a in enumerate(ingredients, 1):
            miss = " ⚠️ 磁盘未找到" if not a["exists"] else ""
            lines.append(
                f"{i}. **`{a['registry_key']}`**（{a['role']} · 用于 {', '.join(a['used_in_shots'])}）{miss}"
            )
            lines.append(f"   - 本地路径：`{a['abs_path']}`")
    else:
        lines.append("（本片无全局 Ingredients 参考图，直接进入下方逐镜首帧上传）")

    if frames:
        lines.extend(["", f"> 另有 **{len(frames)} 张分镜首/尾帧**，在下方逐镜卡片中按镜上传。", ""])

    lines.extend(["---", "", "## Step 1..N · 逐镜操作卡", ""])

    for idx, s in enumerate(shots, 1):
        if not isinstance(s, dict):
            continue
        assets = derive_shot_assets(s, registry, base_root, input_dir, skill_root)
        intent = infer_shot_intent(s, assets)
        ff = [a for a in assets if a["role"] == "first_frame"]
        lf = [a for a in assets if a["role"] == "last_frame"]
        ing = [a for a in assets if a["role"] not in ("first_frame", "last_frame")]
        mode = s.get("sub_model") or ("Frames to Video" if ff else "Ingredients to Video")
        fn = shot_output_filename(s, idx)
        exec_obj = s.get("execution") if isinstance(s.get("execution"), dict) else {}
        if exec_obj.get("output_dir"):
            out_dir_p = resolve_output_dir(exec_obj["output_dir"], base_root, input_path)
        else:
            out_dir_p = (output_root / f"s{s.get('scene_id') or 1}").resolve()
        out_dir = str(out_dir_p)
        out_file = str(out_dir_p / fn)
        ref_summary = f"共 {len(assets)} 张（首帧 {len(ff)}" + (f" + 尾帧 {len(lf)}" if lf else "") + f" + 参考 {len(ing)}）"

        lines.append(f"### [ ] {s.get('shot_id', f'S{idx:02d}')} · {s.get('duration', 6)}s · 模式：`{mode}` · 素材：{ref_summary}")
        lines.append("")
        if ff:
            lines.append(f"- **Start Frame 路径**：`{ff[0]['abs_path']}`")
        if lf:
            lines.append(f"- **End Frame 路径**：`{lf[0]['abs_path']}`")
        if ing:
            ing_cap = 2 if ff else 3
            ing_top = ing[:ing_cap]
            if ff:
                lines.append(f"- **同传角色/产品参考（与分镜图合计 ≤3 项，本镜附 {len(ing_top)} 项）**：")
            else:
                lines.append(f"- **勾选 Ingredients（本镜 {len(ing)} 张，上限 3 张，按优先级）**：")
            for k, a in enumerate(ing_top, 1):
                lines.append(f"  {k}. `{a['registry_key']}` → `{a['abs_path']}`")
            if len(ing) > ing_cap:
                overflow_keys = ", ".join(a["registry_key"] for a in ing[ing_cap:])
                lines.append(f"  - ⚠️ 超出总 3 项上限（已省略）：{overflow_keys}")
        lines.append(f"- **参数**：比例 `{aspect_ratio}` ｜ 时长 `{s.get('duration', 6)}s` ｜ 生成 `720p` → 下载 **`1080p 已高清重塑`** ｜ 音频：{_audio_rule_line(state)}")
        lines.append(f"- **完整输出路径**：`{out_file}`（目录：`{out_dir}`）")
        lines.append("")
        lines.append("**一键复制 Flow 对话指令（直接粘贴发送，零反问）**：")
        lines.append("```")
        lines.append(build_flow_chat_prompt(s, assets, aspect_ratio))
        lines.append("```")
        lines.append("")

    # Continuity / SceneBuilder section
    sc = mc.get("shot_chain") or {}
    chain = sc.get("chain") or []
    lines.extend(["---", "", "## Step 末尾 · 时间轴拼装 / SceneBuilder 衔接", ""])
    if chain:
        lines.append(f"- **衔接策略**：`{sc.get('strategy', 'independent_cuts')}`")
        for item in chain:
            lines.append(f"- {item}")
    else:
        lines.append("- 各镜独立生成后按 `shot_p1.mp4 → shot_pN.mp4` 顺序拖入 SceneBuilder / HyperFrames / 剪映拼接，再叠字幕与音轨。")

    return "\n".join(lines)


# ─── 3. API Bundle Builder ────────────────────────────────────────────────────

def build_api_bundle_markdown(
    state: dict,
    base_root: Path,
    input_path: Optional[Path] = None,
    skill_root: Optional[Path] = None,
    provider: str = "official",
) -> str:
    """Build copyable API/CLI engineering checklist (text only, never auto-executed)."""
    mc = state.get("model_compilation") or {}
    shots = mc.get("shots") or []
    registry = get_registry(state)
    input_dir = input_path.resolve().parent if input_path else None
    project = state.get("project") or {}
    exec_prov = (mc.get("execution_provider") or {}).get("id") or provider or "official"
    in_arg = str(input_path) if input_path else "<project-state.json>"

    lines = [
        f"# API / CLI 编译工程包 — {project.get('title') or 'Untitled'}",
        "",
        f"> **目标模型**：`{mc.get('target_model') or '—'}` ｜ **方言适配器**：`{mc.get('provider') or '—'}` ｜ **执行通道**：`{exec_prov}` ｜ **状态**：`{mc.get('adapter_status') or '—'}`",
        "> **边界说明**：本文件仅含待执行的命令与 JSON 载荷文本，请审阅成本与路径后再手动执行。",
        "",
    ]
    if exec_prov != "official":
        lines.extend([
            "## 可选执行器快捷命令（默认 `--dry-run`，0 费用预检）",
            "",
            "```bash",
            f"python adapters/runner.py --input \"{in_arg}\" --provider {exec_prov} --dry-run",
            f"# 确认无误后单镜试跑：",
            f"python adapters/runner.py --input \"{in_arg}\" --provider {exec_prov} --shots S01 --execute",
            "```",
            "",
        ])

    for idx, s in enumerate(shots, 1):
        if not isinstance(s, dict):
            continue
        sid = s.get("shot_id") or f"S{idx:02d}"
        exec_obj = s.get("execution") or {}
        cmd = (exec_obj.get("command_or_payload") or s.get("arkcli_command") or "").strip()
        fmt = exec_obj.get("format") or ("cli" if s.get("arkcli_command") else "text")
        lang = "json" if fmt == "http_json" else ("python" if fmt == "python_sdk" else "bash")
        cost_obj = s.get("cost_estimate") or {}
        cost_str = cost_obj.get("approx_display") or s.get("estimated_cost_cny") or "—"
        assets = derive_shot_assets(s, registry, base_root, input_dir, skill_root)

        lines.extend([
            "---",
            "",
            f"## {sid}（{s.get('duration', '?')}s · {s.get('resolution', '?')} · 预估成本：{cost_str}）",
            "",
        ])
        if exec_obj.get("endpoint"):
            lines.append(f"- **Endpoint**：`{exec_obj['endpoint']}`")
        if assets:
            lines.append("- **关联本机素材**：")
            for a in assets:
                lines.append(f"  - `{a['model_slot']}` (`{a['registry_key']}`) → `{a['abs_path']}`")
        if exec_obj.get("upload_steps"):
            lines.append("")
            lines.append("**Step 1 · 资产上传前置命令**：")
            lines.append("```bash")
            lines.extend(exec_obj["upload_steps"])
            lines.append("```")
        lines.append("")
        lines.append("**执行命令 / API 载荷**：")
        lines.append(f"```{lang}")
        lines.append(cmd or "# （未填写 execution.command_or_payload）")
        lines.append("```")
        lines.append("")

    return "\n".join(lines)


# ─── Phase 8 NLE / Compositor Engineering Handoffs (v0.42.0) ─────────────────

def _parse_sec_f(val, default: float = 4.0) -> float:
    if isinstance(val, (int, float)):
        return float(val)
    if isinstance(val, str):
        m = re.search(r"(\d+(?:\.\d+)?)", val)
        if m:
            return float(m.group(1))
    return default


def _load_take_trim_map(take_log_path: Optional[Path]) -> dict[str, tuple[float, float]]:
    """Read optional Phase 8 renders/take-log.csv to apply verified usable_in_s..usable_out_s trims."""
    if not take_log_path or not take_log_path.exists():
        return {}
    latest: dict[str, dict] = {}
    with take_log_path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            sid = (row.get("shot_id") or "").strip()
            if not sid:
                continue
            tno = int(row.get("take_no") or 1)
            prev = latest.get(sid)
            if not prev or tno >= int(prev.get("take_no") or 0):
                latest[sid] = row
    trims: dict[str, tuple[float, float]] = {}
    for sid, row in latest.items():
        st = (row.get("status") or "").strip().lower()
        if st in ("approved", "trim"):
            in_s = _parse_sec_f(row.get("usable_in_s"), 0.0)
            out_s = _parse_sec_f(row.get("usable_out_s"), 0.0)
            if out_s > in_s:
                trims[sid] = (in_s, out_s)
    return trims


def _collect_nle_timeline(
    state: dict,
    base_root: Path,
    input_path: Optional[Path] = None,
    take_log_path: Optional[Path] = None,
) -> dict:
    """Build normalized timeline model shared by FCPXML, Jianying, and HyperFrames exporters."""
    proj = state.get("project") or {}
    mc = state.get("model_compilation") or {}
    shots = mc.get("shots") if isinstance(mc.get("shots"), list) and mc.get("shots") else []
    sb = state.get("storyboard") if isinstance(state.get("storyboard"), list) else []
    output_root = infer_output_root(state, input_path, base_root)
    trims = _load_take_trim_map(take_log_path)

    cut_plan_by_panel = {}
    for cp in ((state.get("editorial") or {}).get("cut_plan") or []):
        if isinstance(cp, dict) and cp.get("from_panel") is not None:
            cut_plan_by_panel[cp["from_panel"]] = cp

    panel_by_id = {p.get("panel_id"): p for p in sb if isinstance(p, dict) and p.get("panel_id") is not None}

    aspect = str(proj.get("aspect_ratio") or "16:9")
    res_map = {"9:16": (1080, 1920), "1:1": (1080, 1080), "21:9": (2560, 1080), "4:3": (1440, 1080)}
    width, height = res_map.get(aspect, (1920, 1080))

    clips = []
    cursor = 0.0
    source_list = shots if shots else sb
    for idx, item in enumerate(source_list, 1):
        if not isinstance(item, dict):
            continue
        is_shot = bool(shots)
        pid = item.get("panel_id") if item.get("panel_id") is not None else idx
        sid = str(item.get("shot_id") or f"S{idx:02d}")
        panel = panel_by_id.get(pid) or (item if not is_shot else {})
        sc_id = item.get("scene_id") or panel.get("scene_id") or 1

        raw_dur = _parse_sec_f(item.get("duration"), 4.0)
        cp = cut_plan_by_panel.get(pid) or {}
        if sid in trims:
            src_in, src_out = trims[sid]
            dur = round(max(0.5, src_out - src_in), 3)
        elif cp.get("target_edit_s"):
            target_d = _parse_sec_f(cp.get("target_edit_s"), raw_dur)
            head_pad = max(0.0, (raw_dur - target_d) / 2.0)
            src_in = round(head_pad, 3)
            dur = round(max(0.5, min(raw_dur, target_d)), 3)
        else:
            src_in = 0.0
            dur = round(max(0.5, raw_dur), 3)

        fn = shot_output_filename(item, idx) if is_shot else f"shot_p{pid}.mp4"
        exec_obj = item.get("execution") if isinstance(item.get("execution"), dict) else {}
        out_dir = resolve_output_dir(exec_obj.get("output_dir"), base_root, input_path) if exec_obj.get("output_dir") else (output_root / f"s{sc_id}").resolve()
        media_abs = str((out_dir / fn).resolve())

        clips.append({
            "index": idx,
            "shot_id": sid,
            "panel_id": pid,
            "scene_id": sc_id,
            "name": f"{sid}_P{pid}",
            "media_path": media_abs,
            "timeline_start_s": round(cursor, 3),
            "duration_s": dur,
            "source_in_s": src_in,
            "source_total_s": round(max(raw_dur, src_in + dur), 3),
            "description": str(panel.get("description") or item.get("shot_intent") or ""),
            "camera_notes": str(panel.get("camera_notes") or ""),
            "cut_note": str(cp.get("cut_type") or "") + (f" · {cp.get('audio_lead')}" if cp.get("audio_lead") else ""),
        })
        cursor += dur

    clip_by_panel = {c["panel_id"]: c for c in clips}
    subtitles = []
    raw_subs = mc.get("subtitles") or state.get("subtitles") or []
    for s_idx, sub in enumerate(raw_subs, 1):
        if not isinstance(sub, dict):
            continue
        pid = sub.get("panel_id")
        host = clip_by_panel.get(pid)
        st = _parse_sec_f(sub.get("start_s"), host["timeline_start_s"] if host else 0.0)
        en = _parse_sec_f(sub.get("end_s"), (host["timeline_start_s"] + host["duration_s"]) if host else st + 2.5)
        if en <= st:
            en = st + 2.0
        subtitles.append({
            "subtitle_id": str(sub.get("subtitle_id") or f"SUB{s_idx:02d}"),
            "panel_id": pid,
            "start_s": round(st, 3),
            "end_s": round(en, 3),
            "duration_s": round(en - st, 3),
            "text_zh": str(sub.get("text_zh") or ""),
            "text_en": str(sub.get("text_en") or ""),
            "font_family": str(sub.get("font_family") or "sans"),
            "position": str(sub.get("position") or "bottom"),
        })

    return {
        "title": str(proj.get("title") or "Muse Video Project"),
        "aspect_ratio": aspect,
        "width": width,
        "height": height,
        "total_duration_s": round(cursor, 3),
        "clips": clips,
        "subtitles": subtitles,
        "sound": state.get("sound") or {},
    }


def _fcp_time(seconds: float, fps: int = 24) -> str:
    frames = max(0, int(round(seconds * fps)))
    return f"{frames}/{fps}s"


def _file_uri(abs_path: str) -> str:
    norm = abs_path.replace("\\", "/")
    if not norm.startswith("/"):
        norm = "/" + norm
    return "file://" + quote(norm, safe="/:")


def build_fcpxml(
    state: dict,
    base_root: Path,
    input_path: Optional[Path] = None,
    fps: int = 24,
    take_log_path: Optional[Path] = None,
) -> str:
    """Generate valid FCPXML v1.10 timeline skeleton (Final Cut Pro / DaVinci Resolve / Premiere)."""
    tl = _collect_nle_timeline(state, base_root, input_path=input_path, take_log_path=take_log_path)
    root = ET.Element("fcpxml", version="1.10")
    res = ET.SubElement(root, "resources")
    ET.SubElement(
        res, "format",
        id="r1",
        name=f"FFVideoFormat{tl['height']}p{fps}",
        frameDuration=f"1/{fps}s",
        width=str(tl["width"]),
        height=str(tl["height"]),
    )
    for c in tl["clips"]:
        aid = f"r_clip_{c['index']}"
        asset = ET.SubElement(
            res, "asset",
            id=aid,
            name=c["name"],
            start="0/1s",
            duration=_fcp_time(c["source_total_s"], fps),
            hasVideo="1",
            hasAudio="1",
            format="r1",
        )
        ET.SubElement(asset, "media-rep", kind="original-media", src=_file_uri(c["media_path"]))

    lib = ET.SubElement(root, "library")
    ev = ET.SubElement(lib, "event", name="Muse Video Timeline")
    proj = ET.SubElement(ev, "project", name=tl["title"])
    seq = ET.SubElement(
        proj, "sequence",
        format="r1",
        duration=_fcp_time(tl["total_duration_s"], fps),
        tcStart="0/1s",
        tcFormat="NDF",
    )
    spine = ET.SubElement(seq, "spine")

    for c in tl["clips"]:
        clip_el = ET.SubElement(
            spine, "asset-clip",
            name=c["name"],
            ref=f"r_clip_{c['index']}",
            offset=_fcp_time(c["timeline_start_s"], fps),
            start=_fcp_time(c["source_in_s"], fps),
            duration=_fcp_time(c["duration_s"], fps),
        )
        note_parts = [x for x in (c["description"], c["camera_notes"], c["cut_note"]) if x]
        if note_parts:
            ET.SubElement(
                clip_el, "marker",
                start=_fcp_time(c["source_in_s"], fps),
                duration=f"1/{fps}s",
                value=" | ".join(note_parts)[:220],
            )

    for sub in tl["subtitles"]:
        lbl = " / ".join(x for x in (sub["text_zh"], sub["text_en"]) if x)
        if not lbl:
            continue
        ET.SubElement(
            spine, "gap",
            name=f"SUB_{sub['subtitle_id']}",
            offset=_fcp_time(sub["start_s"], fps),
            duration=_fcp_time(sub["duration_s"], fps),
        )
        ET.SubElement(
            spine, "marker",
            start=_fcp_time(sub["start_s"], fps),
            duration=_fcp_time(sub["duration_s"], fps),
            value=f"[{sub['subtitle_id']} · {sub['position']}] {lbl}",
        )

    ET.indent(root, space="  ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n' + ET.tostring(root, encoding="unicode") + "\n"


def build_jianying_skeleton(
    state: dict,
    base_root: Path,
    input_path: Optional[Path] = None,
    fps: int = 24,
    take_log_path: Optional[Path] = None,
) -> dict:
    """Generate Jianying / CapCut microsecond timeline interchange skeleton JSON."""
    tl = _collect_nle_timeline(state, base_root, input_path=input_path, take_log_path=take_log_path)
    us = lambda s: int(round(s * 1_000_000))
    return {
        "schema": "muse-jianying-timeline/1.0",
        "project_name": tl["title"],
        "canvas_config": {"width": tl["width"], "height": tl["height"], "ratio": tl["aspect_ratio"], "fps": fps},
        "duration_us": us(tl["total_duration_s"]),
        "materials": {
            "videos": [
                {
                    "id": f"vid_{c['shot_id']}",
                    "material_name": c["name"],
                    "path": c["media_path"],
                    "duration_us": us(c["source_total_s"]),
                }
                for c in tl["clips"]
            ],
            "texts": [
                {
                    "id": sub["subtitle_id"],
                    "text_zh": sub["text_zh"],
                    "text_en": sub["text_en"],
                    "font_family": sub["font_family"],
                    "position": sub["position"],
                }
                for sub in tl["subtitles"]
            ],
        },
        "tracks": [
            {
                "type": "video",
                "segments": [
                    {
                        "id": f"seg_{c['shot_id']}",
                        "material_id": f"vid_{c['shot_id']}",
                        "target_timerange": {"start": us(c["timeline_start_s"]), "duration": us(c["duration_s"])},
                        "source_timerange": {"start": us(c["source_in_s"]), "duration": us(c["duration_s"])},
                        "note": c["cut_note"] or c["description"],
                    }
                    for c in tl["clips"]
                ],
            },
            {
                "type": "text",
                "segments": [
                    {
                        "id": f"seg_{sub['subtitle_id']}",
                        "material_id": sub["subtitle_id"],
                        "target_timerange": {"start": us(sub["start_s"]), "duration": us(sub["duration_s"])},
                    }
                    for sub in tl["subtitles"]
                ],
            },
        ],
        "sound_guide": {
            "music_style": tl["sound"].get("music_style", ""),
            "silence_usage": tl["sound"].get("silence_usage", ""),
            "sfx_notes": tl["sound"].get("sfx_notes") or [],
        },
        "how_to_import": "可直接按 materials.videos 路径批量拖入剪映/CapCut 轨道，或使用配套 timeline.fcpxml 导入 DaVinci Resolve / Final Cut Pro 后二次精剪。",
    }


def build_hyperframes_manifest(
    state: dict,
    base_root: Path,
    input_path: Optional[Path] = None,
    fps: int = 24,
    take_log_path: Optional[Path] = None,
) -> dict:
    """Generate HyperFrames deterministic composition manifest for HTML-to-MP4 assembly & decoupled overlays."""
    tl = _collect_nle_timeline(state, base_root, input_path=input_path, take_log_path=take_log_path)
    return {
        "schema": "muse-hyperframes-manifest/1.0",
        "title": tl["title"],
        "composition": {
            "width": tl["width"],
            "height": tl["height"],
            "fps": fps,
            "duration_s": tl["total_duration_s"],
        },
        "video_track": [
            {
                "id": c["shot_id"],
                "panel_id": c["panel_id"],
                "src": c["media_path"],
                "data_start": c["timeline_start_s"],
                "data_duration": c["duration_s"],
                "trim_start_s": c["source_in_s"],
                "description": c["description"],
                "cut_note": c["cut_note"],
            }
            for c in tl["clips"]
        ],
        "subtitle_overlay_track": [
            {
                "id": sub["subtitle_id"],
                "data_start": sub["start_s"],
                "data_duration": sub["duration_s"],
                "text_zh": sub["text_zh"],
                "text_en": sub["text_en"],
                "font_family": sub["font_family"],
                "position": sub["position"],
            }
            for sub in tl["subtitles"]
        ],
        "audio_notes": {
            "music_style": tl["sound"].get("music_style", ""),
            "narration_tone": tl["sound"].get("narration_tone", ""),
            "silence_usage": tl["sound"].get("silence_usage", ""),
            "sfx_notes": tl["sound"].get("sfx_notes") or [],
        },
    }


# ─── CLI ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Muse Video Skill — Export copy-paste handoff packs, Web Studio runbooks, API bundles, or NLE timelines (FCPXML/Jianying/HyperFrames)"
    )
    parser.add_argument("--input", "-i", required=True, help="Path to Project State JSON")
    parser.add_argument("--out-dir", "-o", required=True, help="Output directory for generated handoff files")
    parser.add_argument(
        "--format", "-f",
        choices=["auto", "agent", "studio", "api", "fcpxml", "jianying", "hyperframes", "nle", "all"],
        default="auto",
        help="Delivery format to export (default: auto; use nle/fcpxml/jianying/hyperframes for Phase 8 editing handoff)",
    )
    parser.add_argument("--agent-name", type=str, default="WorkBuddy", help="Target general agent name for agent_handoff")
    parser.add_argument("--group-by", choices=["scene", "all"], default="scene", help="Batch grouping for agent_handoff")
    parser.add_argument("--project-root", type=str, default=None, help="Override local root path for resolving asset paths")
    parser.add_argument("--provider", type=str, default="official", help="Execution provider route id (default: official)")
    parser.add_argument("--fps", type=int, default=24, help="Timeline framerate for NLE exports (default: 24)")
    parser.add_argument("--take-log", type=str, default=None, help="Optional Phase 8 renders/take-log.csv to apply TRIM_ONLY ranges")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"FATAL: Input not found: {input_path}", file=sys.stderr)
        sys.exit(2)

    state = json.loads(input_path.read_text(encoding="utf-8"))
    mc = state.get("model_compilation") or {}
    fmt = args.format
    is_nle_only = fmt in ("fcpxml", "jianying", "hyperframes", "nle")
    if not mc.get("shots") and not (is_nle_only and state.get("storyboard")):
        print("FATAL: model_compilation.shots is empty — run Phase 7.5 first.", file=sys.stderr)
        sys.exit(1)

    skill_root = Path(__file__).resolve().parent.parent
    project_root = Path(args.project_root) if args.project_root else None
    base_root = infer_base_root(state, input_path, skill_root, project_root)
    take_log_p = Path(args.take_log) if args.take_log else None
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if fmt == "auto":
        ch = mc.get("delivery_channel") or "api_bundle"
        fmt = {"agent_handoff": "agent", "studio_runbook": "studio", "api_bundle": "api"}.get(ch, "api")

    written = []
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", (args.agent_name or "agent").lower()).strip("-") or "agent"
    prov_slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", str(mc.get("provider") or mc.get("target_model") or "model").lower()).strip("-") or "model"

    if fmt in ("agent", "all"):
        groups = build_agent_handoff_groups(
            state, base_root, input_path=input_path, skill_root=skill_root,
            agent_name=args.agent_name, group_by=args.group_by,
        )
        for g in groups:
            out_file = out_dir / f"handoff-{slug}-{g['group_id']}.md"
            out_file.write_text(g["markdown"], encoding="utf-8")
            written.append(out_file)
        if len(groups) > 1:
            full_groups = build_agent_handoff_groups(
                state, base_root, input_path=input_path, skill_root=skill_root,
                agent_name=args.agent_name, group_by="all",
            )
            out_all = out_dir / f"handoff-{slug}-all.md"
            out_all.write_text(full_groups[0]["markdown"], encoding="utf-8")
            written.append(out_all)

    if fmt in ("studio", "all"):
        md = build_studio_runbook_markdown(state, base_root, input_path=input_path, skill_root=skill_root)
        out_file = out_dir / f"runbook-{prov_slug}.md"
        out_file.write_text(md, encoding="utf-8")
        written.append(out_file)

    if fmt in ("api", "all"):
        md = build_api_bundle_markdown(
            state, base_root, input_path=input_path, skill_root=skill_root, provider=args.provider
        )
        out_file = out_dir / f"api-bundle-{prov_slug}.md"
        out_file.write_text(md, encoding="utf-8")
        written.append(out_file)

    if fmt in ("fcpxml", "nle", "all"):
        xml_str = build_fcpxml(state, base_root, input_path=input_path, fps=args.fps, take_log_path=take_log_p)
        out_file = out_dir / "timeline.fcpxml"
        out_file.write_text(xml_str, encoding="utf-8")
        written.append(out_file)

    if fmt in ("jianying", "nle", "all"):
        jy_obj = build_jianying_skeleton(state, base_root, input_path=input_path, fps=args.fps, take_log_path=take_log_p)
        out_file = out_dir / "draft_muse_timeline.json"
        out_file.write_text(json.dumps(jy_obj, ensure_ascii=False, indent=2), encoding="utf-8")
        written.append(out_file)

    if fmt in ("hyperframes", "nle", "all"):
        hf_obj = build_hyperframes_manifest(state, base_root, input_path=input_path, fps=args.fps, take_log_path=take_log_p)
        out_file = out_dir / "hyperframes-manifest.json"
        out_file.write_text(json.dumps(hf_obj, ensure_ascii=False, indent=2), encoding="utf-8")
        written.append(out_file)

    for w in written:
        print(f"✅ Handoff exported → {w}", file=sys.stderr)


if __name__ == "__main__":
    main()
