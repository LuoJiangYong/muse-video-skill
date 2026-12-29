#!/usr/bin/env python3
"""
Muse Video Skill — take_review.py
Phase 8 deterministic post-generation take logger & repair decision diagnoser.

Zero external dependencies (Python stdlib only). Never calls paid APIs.
Implements the repair decision matrix in references/media/repair-decision-matrix.md:
  - KEEP         : Approved as-is for NLE timeline
  - TRIM_ONLY    : Zero-credit fix — trim head/tail glitch, keep golden middle
  - VIDEO_EDIT   : Motion is perfect; apply local color/artifact video edit only
  - REGEN_VIDEO  : Keep clean start frame; fix ref slots/channel/prompt & re-run video
  - REGEN_FRAME  : Fix broken start-frame geometry/axis/style FIRST, then re-run video

Usage:
  python scripts/take_review.py --init --input project-state.json --output renders/take-log.csv
  python scripts/take_review.py --diagnose --input project-state.json --take-log renders/take-log.csv
  python scripts/take_review.py --diagnose --input project-state.json --take-log renders/take-log.csv --json
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path

VERSION = "0.1.0"

DEFECT_CATALOG = {
    "none": {
        "route": "KEEP",
        "label": "画面合格，直接采用",
        "action": "锁定为成片镜头，写入 NLE 工程时间轴（export_handoff.py --format nle）",
        "refs": [],
    },
    "tail_glitch": {
        "route": "TRIM_ONLY",
        "label": "尾段轻微畸变/闪烁（中段完美）",
        "action": "✂️ 严禁盲目重跑！按 usable_in_s..usable_out_s 在剪辑软件直接裁掉尾段（0 额外算力）",
        "refs": ["CAP-004", "ANTI-004"],
    },
    "head_stiff": {
        "route": "TRIM_ONLY",
        "label": "前 0.5s 起步略僵硬（中后段流畅）",
        "action": "✂️ 在剪辑软件裁掉前 0.3–0.6s 缓冲，保留中后段自然动作（0 额外算力）",
        "refs": ["ANTI-004"],
    },
    "pacing_too_long": {
        "route": "TRIM_ONLY",
        "label": "成片合格但时长略冗长",
        "action": "✂️ 按 editorial.cut_plan 目标时长裁切并保留 Head/Tail 呼吸余量",
        "refs": ["references/roles/editor.md"],
    },
    "color_temp_shift": {
        "route": "VIDEO_EDIT",
        "label": "动作完美，仅色温/色调轻微偏差",
        "action": "🎨 保留完美光流！优先在后期剪辑 LUT 调色或单次局部 Video Edit 统一色温",
        "refs": ["CAP-004"],
    },
    "minor_artifact": {
        "route": "VIDEO_EDIT",
        "label": "动作完美，仅边缘小瑕疵/杂点",
        "action": "🎨 保留原片光流做局部修复/擦除（严禁要求 Video Edit 改动整体动作）",
        "refs": ["CAP-004", "CAP-006"],
    },
    "hand_morph": {
        "route": "REGEN_VIDEO",
        "label": "手指穿模/多指/手持道具形变",
        "action": "🔄 收紧动作幅度，避免单镜复杂旋转拧盖；如首帧未预摆起手势则升格为 REGEN_FRAME",
        "refs": ["CAP-007", "ANTI-005"],
    },
    "ref_contamination": {
        "route": "REGEN_VIDEO",
        "label": "参考图多主体污染/服装串戏",
        "action": "🔄 清空含无关角色/背景的脏参考图，改为纯单张首帧或洁净白底锚点卡后重跑视频",
        "refs": ["CAP-003", "CAP-005", "ANTI-002"],
    },
    "camera_drift": {
        "route": "REGEN_VIDEO",
        "label": "运镜方向跑偏或旋转过度崩坏",
        "action": "🔄 替换为高 AI 可拍度降级运镜（如 360° 环绕→≤30° 微弧推），保留首帧重跑",
        "refs": ["references/craft/camera-motion-diagnostics.md"],
    },
    "label_garble": {
        "route": "REGEN_VIDEO",
        "label": "包装中文字/Logo 扭曲变形",
        "action": "🔄 切换纯首帧单轨低幅度推进（≤15° 偏转），或改后期矢量字卡叠层",
        "refs": ["CAP-005", "CAP-006"],
    },
    "track_deadend": {
        "route": "REGEN_FRAME",
        "label": "轨道/滑道拓扑死胡同致撞墙穿模",
        "action": "🛠 必须先重画首帧：确保单轨无岔、高位起滑、末端直连开放出口，再重跑视频",
        "refs": ["CAP-001", "CAP-002", "ANTI-001"],
    },
    "style_2d_drift": {
        "route": "REGEN_FRAME",
        "label": "写实片漂移为 2D 动画/描边插画",
        "action": "🛠 清除 2D/宫崎骏/导演名直写词，补足 ARRI 实拍光学与材质词后重画首帧（加 --watermark=false）",
        "refs": ["CAP-006", "ANTI-003"],
    },
    "axis_jump": {
        "route": "REGEN_FRAME",
        "label": "180° 越轴或主光方向左右反转",
        "action": "🛠 对照 continuity_ledger 锁死 screen_direction 与 key_light 方向重画首帧",
        "refs": ["ANTI-005", "references/roles/continuity-supervisor.md"],
    },
    "wrong_pose_start": {
        "route": "REGEN_FRAME",
        "label": "精细动作缺少起手势/未敞口",
        "action": "🛠 重画首帧至已敞口/起手势预摆态，留出 3s 情绪微表情预算再跑视频",
        "refs": ["CAP-007", "ANTI-005"],
    },
}

CSV_HEADERS = [
    "shot_id", "panel_id", "take_no", "status",
    "defect_code", "usable_in_s", "usable_out_s", "notes",
]


def _parse_sec(val, default: float = 4.0) -> float:
    if isinstance(val, (int, float)):
        return float(val)
    if isinstance(val, str):
        m = re.search(r"(\d+(?:\.\d+)?)", val)
        if m:
            return float(m.group(1))
    return default


def init_take_log(state: dict, output_path: Path) -> int:
    """Create a fresh renders/take-log.csv template from Project State shots/storyboard."""
    mc_shots = (state.get("model_compilation") or {}).get("shots") or []
    rows = []
    if mc_shots:
        for idx, sh in enumerate(mc_shots, 1):
            sid = str(sh.get("shot_id") or f"S{idx:02d}")
            pid = sh.get("panel_id") or (sh.get("panel_ids")[0] if sh.get("panel_ids") else idx)
            dur = _parse_sec(sh.get("duration"), 5.0)
            rows.append({
                "shot_id": sid,
                "panel_id": pid,
                "take_no": 1,
                "status": "pending",
                "defect_code": "none",
                "usable_in_s": 0.0,
                "usable_out_s": dur,
                "notes": "",
            })
    else:
        sb = state.get("storyboard") or []
        for idx, p in enumerate(sb, 1):
            pid = p.get("panel_id", idx)
            dur = _parse_sec(p.get("duration"), 4.0)
            rows.append({
                "shot_id": f"S{idx:02d}",
                "panel_id": pid,
                "take_no": 1,
                "status": "pending",
                "defect_code": "none",
                "usable_in_s": 0.0,
                "usable_out_s": dur,
                "notes": "",
            })

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def diagnose_takes(state: dict, take_log_path: Path) -> dict:
    """Diagnose logged takes and generate a deterministic Phase 8 repair action plan."""
    # Keep latest take per shot_id
    latest_by_shot: dict[str, dict] = {}
    with take_log_path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            sid = (row.get("shot_id") or "").strip()
            if not sid:
                continue
            tno = int(row.get("take_no") or 1)
            prev = latest_by_shot.get(sid)
            if not prev or tno >= int(prev.get("take_no") or 0):
                latest_by_shot[sid] = row

    counts = {"KEEP": 0, "TRIM_ONLY": 0, "VIDEO_EDIT": 0, "REGEN_VIDEO": 0, "REGEN_FRAME": 0, "PENDING": 0}
    items = []
    for sid, row in latest_by_shot.items():
        status = (row.get("status") or "pending").strip().lower()
        defect = (row.get("defect_code") or "none").strip().lower()
        in_s = _parse_sec(row.get("usable_in_s"), 0.0)
        out_s = _parse_sec(row.get("usable_out_s"), 0.0)
        notes = (row.get("notes") or "").strip()

        if status == "pending":
            route = "PENDING"
            spec = {"label": "尚未出片/待验收", "action": "按交付控制台执行后回填 take-log.csv", "refs": []}
        elif status == "approved" and defect in ("", "none"):
            route = "KEEP"
            spec = DEFECT_CATALOG["none"]
        elif defect in DEFECT_CATALOG:
            spec = DEFECT_CATALOG[defect]
            route = spec["route"]
        else:
            # Unknown defect fallback: if status is trim, route TRIM_ONLY, else REGEN_VIDEO
            if status == "trim":
                route = "TRIM_ONLY"
                spec = {"label": f"自定义裁切 ({defect})", "action": "✂️ 在剪辑软件按 usable_in_s..usable_out_s 裁切", "refs": ["CAP-004"]}
            else:
                route = "REGEN_VIDEO"
                spec = {"label": f"未归类缺陷 ({defect})", "action": "🔄 对照 repair-decision-matrix.md 确认根因后再重跑", "refs": ["references/media/repair-decision-matrix.md"]}

        counts[route] = counts.get(route, 0) + 1
        items.append({
            "shot_id": sid,
            "panel_id": row.get("panel_id", ""),
            "take_no": int(row.get("take_no") or 1),
            "status": status,
            "defect_code": defect,
            "route": route,
            "usable_range_s": [in_s, out_s],
            "label": spec["label"],
            "action": spec["action"],
            "refs": spec["refs"],
            "notes": notes,
        })

    return {
        "version": VERSION,
        "title": (state.get("project") or {}).get("title", "—"),
        "take_log": str(take_log_path),
        "summary": {
            "total_shots": len(items),
            "keep": counts["KEEP"],
            "trim_only": counts["TRIM_ONLY"],
            "video_edit": counts["VIDEO_EDIT"],
            "regen": counts["REGEN_VIDEO"] + counts["REGEN_FRAME"],
            "regen_video": counts["REGEN_VIDEO"],
            "regen_frame": counts["REGEN_FRAME"],
            "pending": counts["PENDING"],
        },
        "items": items,
    }


def print_diagnosis(report: dict):
    s = report["summary"]
    print(f"🎬 Phase 8 拍片复盘与修片决策报告 — {report['title']}")
    print(
        f"   总镜头：{s['total_shots']} ｜ ✅ KEEP={s['keep']} · ✂️ TRIM_ONLY={s['trim_only']} (0算力) · "
        f"🎨 VIDEO_EDIT={s['video_edit']} · 🔄 REGEN_VIDEO={s['regen_video']} · "
        f"🛠 REGEN_FRAME={s['regen_frame']} · ⏳ PENDING={s['pending']}"
    )
    print("━" * 68)
    icons = {
        "KEEP": "✅", "TRIM_ONLY": "✂️", "VIDEO_EDIT": "🎨",
        "REGEN_VIDEO": "🔄", "REGEN_FRAME": "🛠", "PENDING": "⏳",
    }
    for it in report["items"]:
        ic = icons.get(it["route"], "•")
        ref_s = f" [{', '.join(it['refs'])}]" if it["refs"] else ""
        trim_s = f" ({it['usable_range_s'][0]}s–{it['usable_range_s'][1]}s)" if it["route"] in ("KEEP", "TRIM_ONLY") else ""
        print(f"  {ic} {it['shot_id']} (P{it['panel_id']} · Take #{it['take_no']}) → {it['route']}{trim_s}{ref_s}")
        print(f"     诊断：{it['label']}" + (f" ｜ 备注：{it['notes']}" if it["notes"] else ""))
        print(f"     行动：{it['action']}")
    print("━" * 68)


def main():
    parser = argparse.ArgumentParser(description="Muse Video Skill — Phase 8 take logger & repair diagnoser")
    parser.add_argument("--input", "-i", required=True, help="Path to project-state.json")
    parser.add_argument("--init", action="store_true", help="Initialize renders/take-log.csv from Project State")
    parser.add_argument("--output", "-o", default=None, help="Output CSV path for --init")
    parser.add_argument("--diagnose", action="store_true", help="Diagnose takes and output repair decision plan")
    parser.add_argument("--take-log", default=None, help="Input take-log.csv path for --diagnose")
    parser.add_argument("--json", dest="as_json", action="store_true", help="JSON output for --diagnose")
    args = parser.parse_args()

    inp = Path(args.input)
    if not inp.exists():
        print(f"❌ 文件不存在：{inp}", file=sys.stderr)
        sys.exit(2)
    state = json.loads(inp.read_text(encoding="utf-8"))

    if args.init:
        out = Path(args.output) if args.output else (inp.parent / "renders" / "take-log.csv")
        n = init_take_log(state, out)
        print(f"✅ 已初始化 Phase 8 拍片复盘表 → {out}（共 {n} 镜）")
        return

    if args.diagnose:
        tl = Path(args.take_log) if args.take_log else (inp.parent / "renders" / "take-log.csv")
        if not tl.exists():
            print(f"❌ take-log.csv 不存在：{tl}（请先运行 --init）", file=sys.stderr)
            sys.exit(2)
        rep = diagnose_takes(state, tl)
        if args.as_json:
            print(json.dumps(rep, ensure_ascii=False, indent=2))
        else:
            print_diagnosis(rep)
        return

    parser.print_help()


if __name__ == "__main__":
    main()
