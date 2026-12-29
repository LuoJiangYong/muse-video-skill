#!/usr/bin/env python3
"""
Muse Video Skill — lint_creative.py
Deterministic zero-LLM creative & anti-slop auditor for Project State JSON.

Runs in milliseconds without API calls. Outputs P0 (blocking) / P1 (suggestion) /
P2 (polish) findings across four rule suites:
  - COPY-* : Chinese/English AI-slop copywriting, ad clichés, speech-rate overload
  - VIS-*  : Quality-tag stuffing, 2D-drift tokens in live-action, hex & visual_cause checks
  - DYN-*  : High-risk AI camera moves, topology/hand-interaction capsule reminders, pacing monotony
  - GOV-*  : Unresolved P0 review_council items, silence planning, meta traceability

Usage:
  python scripts/lint_creative.py --input projects/peach-oolong-wonderland/project-state.json
  python scripts/lint_creative.py --input state.json --strict
  python scripts/lint_creative.py --input state.json --json

Exit codes:
  0 — Clean (or only P1/P2 findings when --strict is off)
  1 — Blocking P0 findings detected (when --strict is enabled)
  2 — Fatal file/JSON error
"""

import argparse
import json
import re
import sys
from pathlib import Path

VERSION = "0.3.0"

DIRECTOR_NAME_DROP_PATTERNS = [
    (r"\bwes\s+anderson(?:\s+style)?\b|韦斯[·\s]?安德森风格", "wes-anderson"),
    (r"\bwong\s+kar[- ]?wai(?:\s+style)?\b|王家卫风格", "wong-kar-wai"),
    (r"\bmakoto\s+shinkai(?:\s+style)?\b|新海诚风格", "makoto-shinkai"),
    (r"\bdenis\s+villeneuve(?:\s+style)?\b|维伦纽瓦风格", "denis-villeneuve"),
    (r"\bdavid\s+fincher(?:\s+style)?\b|大卫[·\s]?芬奇风格", "david-fincher"),
    (r"\bchristopher\s+nolan(?:\s+style)?\b|诺兰风格", "christopher-nolan"),
    (r"\bridley\s+scott(?:\s+style)?\b|雷德利[·\s]?斯科特风格", "ridley-scott"),
    (r"\bzhang\s+yimou(?:\s+style)?\b|张艺谋风格", "zhang-yimou"),
    (r"\bsatoshi\s+kon(?:\s+style)?\b|今敏风格", "satoshi-kon"),
]

SKILL_ROOT = Path(__file__).resolve().parent.parent


def _load_director_forbidden_moves(dna_id: str) -> list[str]:
    """Read forbidden_camera_moves from references/directors/<dna_id>.md using stdlib only."""
    fp = SKILL_ROOT / "references" / "directors" / f"{dna_id}.md"
    if not fp.exists():
        return []
    text = fp.read_text(encoding="utf-8")
    parts = text.split("---", 2)
    if len(parts) < 3:
        return []
    fm_lines = parts[1].splitlines()
    moves: list[str] = []
    in_block = False
    for line in fm_lines:
        stripped = line.strip()
        if stripped.startswith("forbidden_camera_moves:"):
            inline = stripped.split(":", 1)[1].strip()
            if inline.startswith("[") and inline.endswith("]"):
                for item in inline[1:-1].split(","):
                    cleaned = item.strip().strip("'\"")
                    if cleaned:
                        moves.append(cleaned.lower())
                in_block = False
            else:
                in_block = True
            continue
        if in_block:
            if line.startswith("  -") or line.startswith("- "):
                cleaned = stripped.lstrip("-").strip().strip("'\"")
                if cleaned:
                    moves.append(cleaned.lower())
            elif stripped and not stripped.startswith("#"):
                in_block = False
    return moves


def _load_brand_kit_rules(brand_id: str) -> dict:
    """Read forbidden_terms & forbidden_visuals from references/brand-kits/<brand_id>.md using stdlib only."""
    fp = SKILL_ROOT / "references" / "brand-kits" / f"{brand_id}.md"
    if not fp.exists():
        return {}
    text = fp.read_text(encoding="utf-8")
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    forbidden_terms: list[str] = []
    forbidden_visuals: list[str] = []
    block = None
    for line in parts[1].splitlines():
        s = line.strip()
        if s.startswith("forbidden_terms:"):
            block = "terms"
            continue
        if s.startswith("forbidden_visuals:"):
            block = "visuals"
            continue
        if block in ("terms", "visuals"):
            if s.startswith("- "):
                val = s[2:].strip().strip("'\"")
                if val:
                    (forbidden_terms if block == "terms" else forbidden_visuals).append(val)
            elif s and not s.startswith("#") and ":" in s:
                block = None
    return {"forbidden_terms": forbidden_terms, "forbidden_visuals": forbidden_visuals}

# ─── Rule Dictionaries ───────────────────────────────────────────────────────

CN_FLIP_SLOP_PATTERNS = [
    (r"不是.{1,16}而是", "大模型翻案腔「不是……而是……」"),
    (r"不仅.{1,16}更是", "大模型递进模板腔「不仅……更是……」"),
    (r"一场关于.{1,16}的旅程", "大模型伪史诗套话「一场关于……的旅程」"),
    (r"不止于.{1,12}更在于", "大模型排比空话「不止于……更在于……」"),
]

CN_AD_CLICHES = [
    "破茧重生", "光影交织", "赋能未来", "重新定义", "颠覆想象",
    "震撼来袭", "极致体验", "宛如梦境", "前所未有", "史诗级震撼",
    "行业第一", "全方位赋能",
]

PROMPT_STUFFING_TOKENS = [
    "masterpiece", "best quality", "ultra detailed", "ultra-detailed",
    "trending on artstation", "hyperrealistic", "unreal engine 5",
    "8k uhd", "extremely detailed", "award winning",
]

DRIFT_2D_TOKENS = [
    "concept art", "miyazaki", "ghibli", "cel shading", "cel-shading",
    "2d illustration", "anime style", "hand-drawn anime",
]

HIGH_RISK_CAMERA_PATTERNS = [
    (r"360\s*[°度].{0,10}(人|脸|面部|portrait|face)", "连续 360° 绕拍人脸极易五官漂移（建议拆为 ≤60° 弧推 + 反打）"),
    (r"whip\s*pan|高速甩镜", "高速甩镜易触发 AI 空间错乱（建议拆镜后期加运动模糊缝合）"),
    (r"barrel\s*roll|桶滚翻转", "俯冲叠加 360° 桶滚极易重力崩坏（建议改用顺向俯冲 + 10° 荷兰角）"),
]

TOPOLOGY_RISK_RE = re.compile(r"过山车|轨道|滑道|滑行|coaster|track\s+ride|water\s*slide|leaf\s*slide", re.IGNORECASE)
HAND_INTERACTION_RE = re.compile(r"拧开|拧瓶盖|开盖|twist\s+open|unscrew\s+cap", re.IGNORECASE)
HEX_RE = re.compile(r"^#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?$")


def _parse_seconds(val) -> float:
    if isinstance(val, (int, float)):
        return float(val)
    if not isinstance(val, str):
        return 0.0
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:s|秒)?", val.strip().lower())
    return float(m.group(1)) if m else 0.0


def _count_cjk(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", text or ""))


def _is_realistic_project(state: dict) -> bool:
    """Detect whether the project intends live-action / photorealistic visuals."""
    proj = state.get("project") or {}
    vd = state.get("visual_dev") or {}
    blob = " ".join([
        str(proj.get("genre", "")),
        str(proj.get("scene_type", "")),
        str(vd.get("style_direction", "")),
        str((state.get("director_notes") or {}).get("vision", "")),
    ]).lower()
    if any(k in blob for k in ("anime", "2d", "手绘", "漫画", "卡通", "国漫", "pixar", "定格")):
        return False
    return any(k in blob for k in ("实拍", "电影", "摄影", "棚拍", "photoreal", "live-action", "studio-ad", "product-demo", "arri", "商业广告"))


def lint_project_state(state: dict) -> dict:
    """Run all deterministic creative & anti-slop rules on a Project State dict."""
    findings: list[dict] = []

    def add(rule_id: str, severity: str, target: str, message: str, suggestion: str, capsule: str = ""):
        entry = {
            "rule_id": rule_id,
            "severity": severity,
            "target": target,
            "message": message,
            "suggestion": suggestion,
        }
        if capsule:
            entry["capsule"] = capsule
        findings.append(entry)

    is_realistic = _is_realistic_project(state)
    scenes = (state.get("script") or {}).get("scenes") or []
    storyboard = state.get("storyboard") or []
    vd = state.get("visual_dev") or {}
    sound = state.get("sound") or {}
    ledger = state.get("continuity_ledger") or []
    ledger_panels = {
        int(x["panel_id"]) for x in ledger if isinstance(x, dict) and str(x.get("panel_id", "")).isdigit()
    }

    # ── Suite 1: COPY & VOICE ANTI-SLOP ──────────────────────────────────────
    def _check_copy_text(text: str, target: str):
        if not text or not isinstance(text, str):
            return
        for pat, desc in CN_FLIP_SLOP_PATTERNS:
            if re.search(pat, text):
                add(
                    "COPY-001", "P1", target,
                    f"检出{desc}",
                    "删除 AI 翻案/伪史诗句式，改为具体感官动词或画面留白（references/meta/anti-slop-rubric.md）",
                )
        hits = [w for w in CN_AD_CLICHES if w in text]
        if hits:
            add(
                "COPY-002", "P1", target,
                f"检出大模型广告黑话：{', '.join(hits[:4])}",
                "替换为空心形容词背后的具体动作、材质或对比事实（Show, Don't Tell）",
            )

    _check_copy_text(str((state.get("script") or {}).get("logline", "")), "script.logline")

    for idx, sc in enumerate(scenes):
        if not isinstance(sc, dict):
            continue
        sid = sc.get("scene_id", idx + 1)
        dlg = sc.get("dialogue")
        dlg_str = " ".join(str(x) for x in dlg) if isinstance(dlg, list) else str(dlg or "")
        _check_copy_text(dlg_str, f"script.scenes[{idx}].dialogue")

        dur_s = _parse_seconds(sc.get("duration"))
        cjk_n = _count_cjk(dlg_str)
        if dur_s > 0 and cjk_n >= 10 and (cjk_n / dur_s) > 4.5:
            add(
                "COPY-003", "P1", f"script.scenes[{idx}] (S{sid})",
                f"对白/旁白语速过载：{cjk_n} 汉字 / {dur_s:.1f}s = {cjk_n / dur_s:.1f} 字/秒（建议 ≤4.0 字/秒）",
                "精简书面修饰词并预留 0.5–1s 呼吸停顿，或延长镜头时长",
            )
        # Check overly long unbroken Chinese sentences
        for sent in re.split(r"[。！？!?；;\n]+", dlg_str):
            if _count_cjk(sent) > 22:
                add(
                    "COPY-004", "P2", f"script.scenes[{idx}].dialogue",
                    f"单句对白偏长（{_count_cjk(sent)} 字）：「{sent.strip()[:24]}…」",
                    "拆为 ≤15 字口语短句，或将其中一半转为可拍微动作",
                )
                break

    for idx, sub in enumerate(state.get("subtitles") or []):
        if isinstance(sub, dict):
            _check_copy_text(str(sub.get("text_zh", "")), f"subtitles[{idx}].text_zh")

    # ── Suite 2: VISUAL & PROMPT ANTI-SLOP ───────────────────────────────────
    palette = vd.get("palette") or []
    has_any_visual_cause = bool(vd.get("visual_cause"))
    for idx, item in enumerate(palette):
        if not isinstance(item, dict):
            continue
        if item.get("visual_cause"):
            has_any_visual_cause = True
        hex_candidates = []
        if "hex" in item:
            hex_candidates.append(("hex", item.get("hex")))
        if isinstance(item.get("palette"), dict):
            for k in ("primary", "secondary", "accent"):
                if item["palette"].get(k):
                    hex_candidates.append((f"palette.{k}", item["palette"][k]))
        for field_name, hv in hex_candidates:
            hv_s = str(hv or "").strip()
            if hv_s and not HEX_RE.match(hv_s):
                add(
                    "VIS-003", "P1", f"visual_dev.palette[{idx}].{field_name}",
                    f"非法色值 '{hv_s}'（非标准 #RRGGBB）",
                    "请使用精确 6 位 hex 色值（如 #D4A84B）",
                )
    if palette and not has_any_visual_cause:
        add(
            "VIS-004", "P2", "visual_dev.palette",
            "色调方案缺少物理光因 `visual_cause` 描述",
            "补充光源方向、色温与大气散射原因，供 DP 与视频编译器消费（可查 `kb_search.py --domain craft --sub lighting`）",
        )

    for idx, panel in enumerate(storyboard):
        if not isinstance(panel, dict):
            continue
        pid = panel.get("panel_id", idx + 1)
        prompt = str(panel.get("prompt") or panel.get("image_prompt") or "")
        prompt_low = prompt.lower()

        stuff_hits = [tok for tok in PROMPT_STUFFING_TOKENS if tok in prompt_low]
        if len(stuff_hits) >= 3:
            add(
                "VIS-001", "P1", f"storyboard[{idx}] (P{pid})",
                f"提示词堆砌空洞画质咒语（{', '.join(stuff_hits[:4])}）",
                "删除冗余画质词，改写具体机身/焦段/光源方向与真实材质特征",
            )

        if is_realistic:
            drift_hits = [tok for tok in DRIFT_2D_TOKENS if tok in prompt_low]
            if drift_hits:
                add(
                    "VIS-002", "P0", f"storyboard[{idx}] (P{pid})",
                    f"写实项目提示词混入 2D 动画漂移词：{', '.join(drift_hits)}",
                    "立即移除 2D/插画风格词，改用实拍物理词（ARRI Alexa / photorealistic VFX），防实拍与二次元闪烁",
                    capsule="CAP-006",
                )

        # Suite 5a: DNA-001 — Avoid raw director name-dropping in image/video prompts
        for d_pat, d_slug in DIRECTOR_NAME_DROP_PATTERNS:
            if re.search(d_pat, prompt, re.IGNORECASE):
                add(
                    "DNA-001", "P1", f"storyboard[{idx}] (P{pid})",
                    f"提示词直接出现导演姓名标签（{d_slug}），易引发风格漂移或二次元化",
                    f"改为物理光学与置景材质转译词（查看 `references/directors/{d_slug}.md` §六 safe_prompt_core）",
                    capsule="CAP-006",
                )
                break

    # ── Suite 3: DYNAMICS, PACING & CONTINUITY ───────────────────────────────
    # Check high-risk camera moves across scenes and storyboard
    cam_seq: list[tuple[str, str, str]] = []
    for idx, sc in enumerate(scenes):
        if not isinstance(sc, dict):
            continue
        cam = sc.get("camera") if isinstance(sc.get("camera"), dict) else {}
        st = str(cam.get("shot_type", "")).strip().lower()
        mv = str(cam.get("movement", "")).strip().lower()
        if st or mv:
            cam_seq.append((f"S{sc.get('scene_id', idx + 1)}", st, mv))
        cam_blob = f"{st} {mv} {sc.get('action', '')}"
        for pat, desc in HIGH_RISK_CAMERA_PATTERNS:
            if re.search(pat, cam_blob, re.IGNORECASE):
                add(
                    "DYN-001", "P1", f"script.scenes[{idx}]",
                    f"高危 AI 运镜告警：{desc}",
                    "核对 references/craft/camera-motion-diagnostics.md 并配置降级方案",
                )

    # Monotony check: >=3 consecutive identical (shot_type, movement)
    if len(cam_seq) >= 3:
        run_len = 1
        for i in range(1, len(cam_seq)):
            if cam_seq[i][1] and cam_seq[i][1] == cam_seq[i - 1][1] and cam_seq[i][2] == cam_seq[i - 1][2]:
                run_len += 1
                if run_len == 3:
                    add(
                        "DYN-004", "P1", f"script.scenes ({cam_seq[i-2][0]}–{cam_seq[i][0]})",
                        f"连续 ≥3 场使用完全相同的景别与运镜（{cam_seq[i][1]} / {cam_seq[i][2]}）",
                        "遵循 30° 剪辑法则与景别呼吸模板，打破单调感（references/roles/editor.md）",
                    )
            else:
                run_len = 1

    # Topology & hand-interaction capsule checks on storyboard
    for idx, panel in enumerate(storyboard):
        if not isinstance(panel, dict):
            continue
        pid = panel.get("panel_id", idx + 1)
        p_blob = f"{panel.get('description', '')} {panel.get('prompt', '')} {panel.get('action', '')}"
        if TOPOLOGY_RISK_RE.search(p_blob) and (not str(pid).isdigit() or int(pid) not in ledger_panels):
            add(
                "DYN-002", "P1", f"storyboard[{idx}] (P{pid})",
                "检测到轨道/滑道/过山车类高拓扑风险镜头，但尚未登记 continuity_ledger 拓扑预审",
                "请场记执行单轨连续无死胡同 + 高位起滑直连预审并记录 continuity_ledger[]",
                capsule="CAP-001 / CAP-002",
            )
        if HAND_INTERACTION_RE.search(p_blob):
            add(
                "DYN-003", "P2", f"storyboard[{idx}] (P{pid})",
                "检测到精细双手交互动作（开盖/拧瓶盖），视频模型易穿帮",
                "确认首帧已预摆起手势，或改用已敞口状态留出微表情预算",
                capsule="CAP-007",
            )

    # ── Suite 4: GOVERNANCE & REVIEW COVERAGE ────────────────────────────────
    council = state.get("review_council") or []
    for r_idx, rev in enumerate(council):
        if not isinstance(rev, dict):
            continue
        for f_idx, fnd in enumerate(rev.get("findings") or []):
            if isinstance(fnd, dict) and str(fnd.get("severity", "")).upper() == "P0" and fnd.get("resolved") is not True:
                add(
                    "GOV-001", "P0", f"review_council[{r_idx}].findings[{f_idx}]",
                    f"存在未闭环 P0 评审阻塞项（{fnd.get('reviewer', '?')}）：{fnd.get('issue', '')}",
                    f"必须修复并标记 resolved=true 后方可进入锁定阶段：{fnd.get('recommendation', '')}",
                )

    if sound and not sound.get("silence_usage"):
        add(
            "GOV-003", "P2", "sound.silence_usage",
            "声音设计未规划静默/呼吸点（silence_usage 为空）",
            "至少为全片指定 1 处微静默/中静默拐点，避免音轨全程塞满（references/roles/sound-designer.md）",
        )

    # ── Suite 5b: DNA-002 — Style DNA Forbidden Camera Moves Compliance ──────
    style_dna = (state.get("director_notes") or {}).get("style_dna") or []
    active_dna_rules: list[tuple[str, list[str]]] = []
    for entry in style_dna:
        if not isinstance(entry, dict) or not entry.get("id"):
            continue
        borrow = [str(r).lower() for r in (entry.get("borrow_roles") or [])]
        if not borrow or "all" in borrow or "dp" in borrow or "cinematography" in borrow:
            did = str(entry["id"]).strip()
            fmoves = _load_director_forbidden_moves(did)
            if fmoves:
                active_dna_rules.append((did, fmoves))

    if active_dna_rules:
        for idx, sc in enumerate(scenes):
            if not isinstance(sc, dict):
                continue
            cam = sc.get("camera") if isinstance(sc.get("camera"), dict) else {}
            mv_blob = f"{cam.get('shot_type', '')} {cam.get('movement', '')} {sc.get('action', '')}".lower()
            for did, fmoves in active_dna_rules:
                hit = next((fm for fm in fmoves if fm in mv_blob), None)
                if hit:
                    add(
                        "DNA-002", "P1", f"script.scenes[{idx}] (S{sc.get('scene_id', idx + 1)})",
                        f"镜头运镜 '{hit}' 违背已绑定的导演风格 DNA `{did}` 禁止运镜红线",
                        f"按 `references/directors/{did}.md` §三 替换为该 DNA 允许的运镜或 AI 降级拍法",
                    )
                    break

    # ── Suite 6: BRAND-001 / BRAND-002 — Brand Kit Guardrails ────────────────
    brand_id = str((state.get("project") or {}).get("brand_kit_ref") or "").strip()
    if brand_id:
        bk = _load_brand_kit_rules(brand_id)
        f_terms = bk.get("forbidden_terms") or []
        f_vis = bk.get("forbidden_visuals") or []
        if f_terms:
            copy_targets: list[tuple[str, str]] = [
                ("script.logline", str((state.get("script") or {}).get("logline", ""))),
            ]
            for idx, sc in enumerate(scenes):
                if isinstance(sc, dict):
                    dlg = sc.get("dialogue")
                    dlg_str = " ".join(str(x) for x in dlg) if isinstance(dlg, list) else str(dlg or "")
                    copy_targets.append((f"script.scenes[{idx}].dialogue", dlg_str))
            for idx, sub in enumerate(state.get("subtitles") or []):
                if isinstance(sub, dict):
                    copy_targets.append((f"subtitles[{idx}].text_zh", str(sub.get("text_zh", ""))))
            for tgt, txt in copy_targets:
                hits = [t for t in f_terms if t and t.lower() in txt.lower()]
                if hits:
                    add(
                        "BRAND-001", "P0", tgt,
                        f"触发品牌档案 `{brand_id}` 文案禁用红线词：{', '.join(hits[:4])}",
                        f"立即删除违禁词，按 `references/brand-kits/{brand_id}.md` §三 品牌语气重写",
                    )
        if f_vis:
            for idx, panel in enumerate(storyboard):
                if not isinstance(panel, dict):
                    continue
                pid = panel.get("panel_id", idx + 1)
                p_txt = f"{panel.get('description', '')} {panel.get('prompt') or panel.get('image_prompt') or ''}".lower()
                vhits = [v for v in f_vis if v and v.lower() in p_txt]
                if vhits:
                    add(
                        "BRAND-002", "P0", f"storyboard[{idx}] (P{pid})",
                        f"触发品牌档案 `{brand_id}` 禁用视觉元素：{', '.join(vhits[:4])}",
                        f"按 `references/brand-kits/{brand_id}.md` §二 品牌视觉系统修正分镜与 Prompt",
                    )

    counts = {"P0": 0, "P1": 0, "P2": 0}
    for f in findings:
        sev = f["severity"]
        if sev in counts:
            counts[sev] += 1

    return {
        "version": VERSION,
        "title": (state.get("project") or {}).get("title", "—"),
        "passed": counts["P0"] == 0,
        "counts": counts,
        "findings": findings,
    }


def print_report(report: dict):
    c = report["counts"]
    status = "✅ PASS（0 P0 阻塞）" if report["passed"] else f"❌ BLOCKED（{c['P0']} 个 P0 阻塞项）"
    print(f"🔍 Muse Creative & Anti-Slop Lint — {report['title']}")
    print(f"   结论：{status} ｜ P0={c['P0']} · P1={c['P1']} · P2={c['P2']}")
    if not report["findings"]:
        print("   ✨ 未检出反 AI 味或动力学规则告警。")
        return
    print("━" * 64)
    icons = {"P0": "🔴", "P1": "🟠", "P2": "🟡"}
    for f in report["findings"]:
        cap = f" [{f['capsule']}]" if f.get("capsule") else ""
        print(f"  {icons.get(f['severity'], '•')} [{f['severity']} · {f['rule_id']}] {f['target']}{cap}")
        print(f"     问题：{f['message']}")
        print(f"     建议：{f['suggestion']}")
    print("━" * 64)


def main():
    parser = argparse.ArgumentParser(
        description="Muse Video Skill — Deterministic zero-LLM creative & anti-slop auditor"
    )
    parser.add_argument("--input", "-i", required=True, help="Path to project-state.json")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any P0 blocking findings exist")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Output structured JSON")
    args = parser.parse_args()

    inp = Path(args.input)
    if not inp.exists():
        print(f"❌ 文件不存在：{inp}", file=sys.stderr)
        sys.exit(2)
    try:
        state = json.loads(inp.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"❌ JSON 解析失败：{e}", file=sys.stderr)
        sys.exit(2)

    report = lint_project_state(state)
    if args.as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_report(report)

    if args.strict and not report["passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
