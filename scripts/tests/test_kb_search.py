#!/usr/bin/env python3
"""Unit tests for Muse Video knowledge base search, controlled taxonomy, and index governance."""

import sys
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import build_index  # noqa: E402
import kb_search  # noqa: E402


class TestTaxonomyAndIndexGovernance(unittest.TestCase):
    def test_zero_errors_and_zero_warnings(self):
        cases = build_index.load_all_cases(SKILL_ROOT / "references" / "cases")
        taxonomy = build_index.load_taxonomy(SKILL_ROOT)
        self.assertIsNotNone(taxonomy, "metadata/taxonomy.yaml must load cleanly")
        errors, warnings = build_index.validate(cases, taxonomy=taxonomy)
        self.assertEqual(errors, [], f"Validation errors found: {errors}")
        self.assertEqual(warnings, [], f"Validation warnings found: {warnings}")

    def test_capsules_load_cleanly(self):
        capsules, errors = build_index.load_all_capsules(SKILL_ROOT / "references" / "capsules")
        self.assertEqual(errors, [], f"Capsule errors: {errors}")
        self.assertGreaterEqual(len(capsules), 8)

    def test_no_dead_links(self):
        dep_errors = build_index.check_deps(SKILL_ROOT)
        self.assertEqual(dep_errors, [], f"Dead links found: {dep_errors}")

    def test_skill_md_within_constitutional_budget(self):
        skill_text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertLessEqual(
            len(skill_text),
            3000,
            f"SKILL.md exceeds 3000-char constitutional budget: {len(skill_text)} chars",
        )


class TestKBSearchEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kb = kb_search.MuseKnowledgeBase(SKILL_ROOT)

    def test_cjk_case_search_cyberpunk(self):
        res = self.kb.search_cases("赛博朋克 巨物 单一光源", scene="sci-fi", role="dp", top=3)
        self.assertTrue(res, "Expected non-empty search results")
        top_ids = [r["id"] for r in res]
        self.assertIn("BR2049", top_ids)

    def test_cjk_case_search_wes_anderson_cat(self):
        res = self.kb.search_cases("橘猫 韦斯安德森 马卡龙 对称", top=3)
        self.assertTrue(res)
        self.assertEqual(res[0]["id"], "PUDONG-CAT")

    def test_role_scoped_case_slice_saves_context(self):
        sliced = self.kb.extract_case_slice("PUDONG-CAT", role="art-director", with_frames=True)
        self.assertIsNotNone(sliced)
        self.assertGreater(sliced["saved_percent"], 65.0)
        self.assertIn("马卡龙", sliced["content"])
        self.assertIn("分镜精选帧", sliced["content"])

    def test_capsule_filter_by_phase_and_model(self):
        res = self.kb.search_capsules(phase="6", model="google-flow-veo", top=10)
        ids = [r["id"] for r in res]
        self.assertIn("CAP-001", ids)
        self.assertIn("CAP-002", ids)
        self.assertIn("CAP-003", ids)

    def test_capsule_semantic_query(self):
        res = self.kb.search_capsules("轨道 死胡同 穿模", top=3)
        self.assertTrue(res)
        self.assertEqual(res[0]["id"], "CAP-001")

    def test_taxonomy_legacy_alias_lookup(self):
        res = self.kb.search_taxonomy("猫形红绿灯", top=3)
        self.assertTrue(res)
        self.assertEqual(res[0]["role"], "vfx")
        self.assertIn("PUDONG-CAT", res[0]["cases"])

    def test_taxonomy_english_lookup(self):
        res = self.kb.search_taxonomy("Symmetrical", role="dp", top=3)
        self.assertTrue(res)
        self.assertEqual(res[0]["id"], "cin_symmetry")


if __name__ == "__main__":
    unittest.main()
