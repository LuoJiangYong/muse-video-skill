#!/usr/bin/env python3
"""Unit tests for Muse Video v0.42.0 (Milestone 4):
- Brand Kits archive, FTS5 search, and Linter Suite 6 (BRAND-001/002 P0 guardrails)
- Phase 8 take_review.py (--init & --diagnose across KEEP / TRIM_ONLY / VIDEO_EDIT / REGEN_VIDEO / REGEN_FRAME)
- Storyboard HTML zero-cost offline Animatic preview injection (export_html.py v0.8.0)
- NLE engineering handoffs (export_handoff.py v0.3.0: FCPXML v1.10 XML parse + Jianying JSON + HyperFrames manifest + take-log trim integration)
- Additive v0.42.0 Schema fields (project.brand_kit_ref & post_production)
"""

import csv
import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import jsonschema

SKILL_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import build_index  # noqa: E402
import export_handoff  # noqa: E402
import export_html  # noqa: E402
import kb_search  # noqa: E402
import lint_creative  # noqa: E402
import take_review  # noqa: E402


class TestBrandKitsAndLinterSuite6(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kb = kb_search.MuseKnowledgeBase(SKILL_ROOT)

    def test_brand_kits_load_validate_and_search(self):
        cases = build_index.load_all_cases(SKILL_ROOT / "references" / "cases")
        dirs, d_errs = build_index.load_all_directors(
            SKILL_ROOT / "references" / "directors", valid_case_ids={c.id for c in cases}
        )
        self.assertEqual(d_errs, [])
        kits, errs = build_index.load_all_brand_kits(
            SKILL_ROOT / "references" / "brand-kits",
            valid_dir_ids={d["id"] for d in dirs},
        )
        self.assertEqual(errs, [], f"Brand kit errors: {errs}")
        self.assertGreaterEqual(len(kits), 2)
        ids = {k["id"] for k in kits}
        self.assertIn("peach-oolong-tea", ids)
        self.assertIn("minimalist-tech-saas", ids)

        hits = self.kb.search_brand_kits("茶饮 桃韵", top=3)
        self.assertTrue(hits)
        self.assertEqual(hits[0]["id"], "peach-oolong-tea")

    def test_linter_suite6_blocks_brand_taboos(self):
        state = {
            "project": {
                "title": "Peach Oolong Season 2",
                "scene_type": "studio-ad",
                "genre": "实拍商业广告",
                "brand_kit_ref": "peach-oolong-tea",
            },
            "director_notes": {"vision": "写实茶饮短片"},
            "script": {
                "logline": "全网最低价买它！",
                "scenes": [{"scene_id": 1, "duration": "4s", "dialogue": "冰镇桃香。"}],
            },
            "visual_dev": {
                "style_direction": "实拍",
                "palette": [{"name": "Amber", "hex": "#D48A3B", "visual_cause": "逆光"}],
            },
            "sound": {"silence_usage": "0.5s 静默"},
            "storyboard": [
                {
                    "panel_id": 1,
                    "description": "廉价塑料杯饮品",
                    "prompt": "cheap neon plastic cup on dark desk",
                }
            ],
        }
        rep = lint_creative.lint_project_state(state)
        self.assertFalse(rep["passed"])
        rule_ids = {f["rule_id"] for f in rep["findings"]}
        self.assertIn("BRAND-001", rule_ids)
        self.assertIn("BRAND-002", rule_ids)
        self.assertGreaterEqual(rep["counts"]["P0"], 2)


class TestPhase8TakeReviewAndNLE(unittest.TestCase):
    def setUp(self):
        self.state = {
            "project": {
                "title": "NLE & Take Review Test",
                "scene_type": "studio-ad",
                "aspect_ratio": "16:9",
                "duration_est": "12s",
                "brand_kit_ref": "peach-oolong-tea",
            },
            "director_notes": {"vision": "实拍茶饮测试"},
            "sound": {"music_style": "轻灵拨弦", "silence_usage": "S02 前 0.5s 静默"},
            "subtitles": [
                {"subtitle_id": "SUB01", "panel_id": 1, "text_zh": "一口入夏", "text_en": "Sip Summer", "position": "bottom", "font_family": "serif"}
            ],
            "storyboard": [
                {"panel_id": 1, "scene_id": 1, "layout": "close-up", "description": "冰块落入茶杯", "camera_notes": "85mm macro", "approved": True},
                {"panel_id": 2, "scene_id": 1, "layout": "medium", "description": "逆光畅饮", "camera_notes": "50mm push", "approved": True},
                {"panel_id": 3, "scene_id": 2, "layout": "wide", "description": "桃木滑道俯冲", "camera_notes": "24mm track", "approved": True},
            ],
            "model_compilation": {
                "target_model": "google-flow-omni1.2-flash",
                "delivery_channel": "studio_runbook",
                "shots": [
                    {"shot_id": "S01", "panel_id": 1, "scene_id": 1, "duration": 4},
                    {"shot_id": "S02", "panel_id": 2, "scene_id": 1, "duration": 5},
                    {"shot_id": "S03", "panel_id": 3, "scene_id": 2, "duration": 5},
                ],
            },
        }

    def test_take_review_init_and_diagnose(self):
        with tempfile.TemporaryDirectory() as tmp:
            tl_path = Path(tmp) / "renders" / "take-log.csv"
            n = take_review.init_take_log(self.state, tl_path)
            self.assertEqual(n, 3)
            self.assertTrue(tl_path.exists())

            # Simulate real post-generation review entries
            rows = [
                {"shot_id": "S01", "panel_id": "1", "take_no": "1", "status": "approved", "defect_code": "none", "usable_in_s": "0.0", "usable_out_s": "4.0", "notes": "一次过"},
                {"shot_id": "S02", "panel_id": "2", "take_no": "1", "status": "trim", "defect_code": "tail_glitch", "usable_in_s": "0.5", "usable_out_s": "3.5", "notes": "尾段0.8s抖动"},
                {"shot_id": "S03", "panel_id": "3", "take_no": "1", "status": "reject", "defect_code": "track_deadend", "usable_in_s": "0.0", "usable_out_s": "0.0", "notes": "滑道死胡同"},
            ]
            with tl_path.open("w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=take_review.CSV_HEADERS)
                w.writeheader()
                w.writerows(rows)

            rep = take_review.diagnose_takes(self.state, tl_path)
            self.assertEqual(rep["summary"]["keep"], 1)
            self.assertEqual(rep["summary"]["trim_only"], 1)
            self.assertEqual(rep["summary"]["regen_frame"], 1)
            routes = {it["shot_id"]: it["route"] for it in rep["items"]}
            self.assertEqual(routes, {"S01": "KEEP", "S02": "TRIM_ONLY", "S03": "REGEN_FRAME"})

            # Verify NLE exports consume take-log TRIM_ONLY range (S02 -> 0.5s..3.5s = 3.0s)
            base_root = Path(tmp)
            fcpxml_str = export_handoff.build_fcpxml(self.state, base_root, fps=24, take_log_path=tl_path)
            xml_body = fcpxml_str.split("<!DOCTYPE fcpxml>\n", 1)[1]
            root = ET.fromstring(xml_body)
            self.assertEqual(root.tag, "fcpxml")
            self.assertEqual(root.attrib.get("version"), "1.10")
            clips = root.findall(".//asset-clip")
            self.assertEqual(len(clips), 3)
            self.assertEqual(clips[1].attrib["start"], "12/24s")     # 0.5s * 24fps
            self.assertEqual(clips[1].attrib["duration"], "72/24s")  # 3.0s * 24fps

            jy = export_handoff.build_jianying_skeleton(self.state, base_root, fps=24, take_log_path=tl_path)
            self.assertEqual(jy["schema"], "muse-jianying-timeline/1.0")
            self.assertEqual(jy["tracks"][0]["segments"][1]["source_timerange"]["start"], 500_000)
            self.assertEqual(jy["tracks"][0]["segments"][1]["target_timerange"]["duration"], 3_000_000)
            self.assertEqual(len(jy["tracks"][1]["segments"]), 1)

            hf = export_handoff.build_hyperframes_manifest(self.state, base_root, fps=24, take_log_path=tl_path)
            self.assertEqual(hf["schema"], "muse-hyperframes-manifest/1.0")
            self.assertEqual(hf["video_track"][1]["trim_start_s"], 0.5)
            self.assertEqual(hf["video_track"][1]["data_duration"], 3.0)
            self.assertEqual(len(hf["subtitle_overlay_track"]), 1)

    def test_animatic_player_embedded_in_storyboard_html(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_html = Path(tmp) / "storyboard.html"
            export_html.export_storyboard(self.state, str(out_html))
            text = out_html.read_text(encoding="utf-8")
            self.assertIn("openAnimaticBtn", text)
            self.assertIn("museAnimaticData", text)
            self.assertIn("一口入夏", text)
            self.assertIn("S01", text)
            self.assertNotIn("{{_animatic_json}}", text)

    def test_v042_schema_validates_brand_kit_and_post_production(self):
        schema = json.loads((SKILL_ROOT / "assets" / "schemas" / "project-state.json").read_text(encoding="utf-8"))
        validator = jsonschema.Draft202012Validator(schema)
        sample = {
            "project": {
                "title": "Brand Kit Campaign 2",
                "scene_type": "studio-ad",
                "brand_kit_ref": "peach-oolong-tea",
            },
            "director_notes": {"vision": "延续桃韵乌龙视觉基因"},
            "post_production": {
                "take_log_path": "renders/take-log.csv",
                "repair_summary": {"keep": 7, "trim_only": 1, "video_edit": 0, "regen": 1},
                "nle_exports": {
                    "fcpxml": "exports/timeline.fcpxml",
                    "jianying": "exports/draft_muse_timeline.json",
                    "hyperframes": "exports/hyperframes-manifest.json",
                },
            },
        }
        errs = list(validator.iter_errors(sample))
        self.assertEqual(errs, [], f"Schema errors: {[e.message for e in errs]}")


if __name__ == "__main__":
    unittest.main()
