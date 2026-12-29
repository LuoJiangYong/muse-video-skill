#!/usr/bin/env python3
"""Unit tests for Muse Video v0.41.0 (Milestone 3):
- 16 Director Style DNA profiles, bidirectional case links, and role-scoped DNA slicing
- Case Library 2.0 (44 cases, T1/T2/T3 evidence grading, AI replicability, DNA refs)
- 6 Forensic Anti-Cases & FTS5 search
- Zero-LLM Linter Suite 5 (DNA-001 raw name-drop & DNA-002 forbidden camera moves)
- Offline static interactive Muse Inspiration Gallery (build_gallery.py)
- Additive director_notes.style_dna JSON Schema validation
"""

import json
import sys
import unittest
from pathlib import Path

import jsonschema

SKILL_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import build_gallery  # noqa: E402
import build_index  # noqa: E402
import kb_search  # noqa: E402
import lint_creative  # noqa: E402


class TestDirectorDNAAndCaseLibrary2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kb = kb_search.MuseKnowledgeBase(SKILL_ROOT)
        cls.cases = build_index.load_all_cases(SKILL_ROOT / "references" / "cases")
        cls.valid_case_ids = {c.id for c in cls.cases}

    def test_sixteen_director_dnas_and_bidirectional_refs(self):
        directors, errors = build_index.load_all_directors(
            SKILL_ROOT / "references" / "directors",
            valid_case_ids=self.valid_case_ids,
        )
        self.assertEqual(errors, [], f"Director DNA errors: {errors}")
        self.assertGreaterEqual(len(directors), 16)
        dir_ids = {d["id"] for d in directors}
        for must_have in ("wes-anderson", "denis-villeneuve", "wong-kar-wai", "apple-marcom", "luxury-maison", "oriental-neo-craft"):
            self.assertIn(must_have, dir_ids)
        for c in self.cases:
            if c.director_dna_ref:
                self.assertIn(c.director_dna_ref, dir_ids, f"Case {c.id} has unknown director_dna_ref '{c.director_dna_ref}'")

    def test_case_library_2_has_44_graded_cases_covering_all_scenes(self):
        self.assertGreaterEqual(len(self.cases), 44)
        valid_tiers = {"T1_frame_verified", "T2_video_analyzed", "T3_secondary_research"}
        t1_ids = {c.id for c in self.cases if c.evidence_tier == "T1_frame_verified"}
        self.assertTrue({"LJZ-COFFEE", "PUDONG-CAT", "PEACH-OOLONG", "GD-SLIPPER"}.issubset(t1_ids))
        covered_scenes = set()
        for c in self.cases:
            self.assertIn(c.evidence_tier, valid_tiers, f"{c.id} missing valid evidence_tier")
            self.assertTrue(1 <= c.ai_replicability <= 5, f"{c.id} invalid ai_replicability: {c.ai_replicability}")
            covered_scenes.add(c.primary_scene)
            covered_scenes.update(c.scene_relations.get("strong") or [])
        for sc in ("studio-ad", "product-demo", "logo-animation", "sci-fi", "city-culture", "narrative-short", "saas-launch"):
            self.assertIn(sc, covered_scenes, f"Scene type {sc} has no strong case coverage")

    def test_director_fts5_search_and_role_slice(self):
        res = self.kb.search_directors("对称 粉彩", top=3)
        self.assertTrue(res)
        self.assertEqual(res[0]["id"], "wes-anderson")

        sliced = self.kb.extract_director_slice("wes-anderson", role="dp")
        self.assertIsNotNone(sliced)
        self.assertGreater(sliced["saved_percent"], 60.0)
        self.assertIn("摄影与运镜签名", sliced["content"])
        self.assertIn("planimetric", sliced["safe_prompt_core"])

    def test_six_forensic_anti_cases_load_and_search(self):
        anti, errors = build_index.load_all_anti_cases(SKILL_ROOT / "references" / "cases" / "anti-cases")
        self.assertEqual(errors, [], f"Anti-case errors: {errors}")
        self.assertGreaterEqual(len(anti), 6)

        hits = self.kb.search_anti_cases("轨道 死胡同", top=3)
        self.assertTrue(hits)
        self.assertEqual(hits[0]["id"], "ANTI-001")


class TestDirectorDNALinterAndSchema(unittest.TestCase):
    def test_linter_catches_dna_name_drop_and_forbidden_camera(self):
        state = {
            "project": {"title": "Wes Tea Test", "scene_type": "studio-ad", "genre": "实拍商业广告"},
            "director_notes": {
                "vision": "写实对称粉彩商业广告",
                "style_dna": [
                    {"id": "wes-anderson", "weight": 0.7, "borrow_roles": ["dp", "art-director"]},
                    {"id": "apple-marcom", "weight": 0.3, "borrow_roles": ["writer", "editor"]},
                ],
            },
            "script": {
                "scenes": [
                    {
                        "scene_id": 1,
                        "duration": "4s",
                        "dialogue": "",
                        "action": "主角端杯穿过走廊",
                        "camera": {"shot_type": "MS", "movement": "shaky cam handheld follow"},
                    }
                ]
            },
            "visual_dev": {"style_direction": "ARRI 实拍", "palette": [{"name": "Pink", "hex": "#F2C6C2", "visual_cause": "漫射窗光"}]},
            "sound": {"silence_usage": "结尾 0.5s 静默"},
            "storyboard": [
                {
                    "panel_id": 1,
                    "description": "对称走廊人物特写",
                    "prompt": "Wes Anderson style symmetrical hallway shot, pastel pink walls",
                }
            ],
        }
        rep = lint_creative.lint_project_state(state)
        rule_ids = {f["rule_id"] for f in rep["findings"]}
        self.assertIn("DNA-001", rule_ids)
        self.assertIn("DNA-002", rule_ids)

    def test_schema_validates_style_dna_blending(self):
        schema = json.loads((SKILL_ROOT / "assets" / "schemas" / "project-state.json").read_text(encoding="utf-8"))
        validator = jsonschema.Draft202012Validator(schema)
        sample = {
            "project": {"title": "DNA Blend Sample", "scene_type": "studio-ad"},
            "director_notes": {
                "vision": "以几何粉彩置景叠加极简产品节奏。",
                "style_dna": [
                    {"id": "wes-anderson", "weight": 0.7, "borrow_roles": ["dp", "art-director"], "notes": "使用去导演名光学转译"},
                    {"id": "apple-marcom", "weight": 0.3, "borrow_roles": ["writer", "editor"]},
                ],
            },
        }
        errs = list(validator.iter_errors(sample))
        self.assertEqual(errs, [], f"Schema errors: {[e.message for e in errs]}")


class TestOfflineInspirationGallery(unittest.TestCase):
    def test_gallery_compiles_offline_with_all_domains(self):
        html, data = build_gallery.render_gallery_html(SKILL_ROOT)
        self.assertGreaterEqual(data["counts"]["directors"], 16)
        self.assertGreaterEqual(data["counts"]["cases"], 44)
        self.assertEqual(data["counts"]["craft"], 131)
        self.assertGreaterEqual(data["counts"]["anti_cases"], 6)
        self.assertGreaterEqual(data["counts"]["capsules"], 8)
        self.assertIn("wes-anderson", html)
        self.assertIn("PEACH-OOLONG", html)
        self.assertIn("ANTI-001", html)
        # Ensure zero external CDN dependencies
        self.assertNotIn("https://cdn.", html)
        self.assertNotIn("https://unpkg.com", html)
        self.assertNotIn("https://fonts.googleapis.com", html)
        # Verify built output file exists on disk
        self.assertTrue((SKILL_ROOT / "docs" / "gallery" / "index.html").exists())


if __name__ == "__main__":
    unittest.main()
