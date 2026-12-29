#!/usr/bin/env python3
"""Unit tests for Muse Video v0.40.0 (Milestone 2):
- Cinema Craft atomic library (131 recipes) & FTS5 search
- Zero-LLM creative & anti-slop linter (COPY/VIS/DYN/GOV rules)
- Hybrid Mode standalone sub-skills budget & registry governance
- Additive v0.40.0 JSON Schema & version-sync checks
"""

import json
import re
import sys
import unittest
from pathlib import Path

import jsonschema
import yaml

SKILL_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import build_index  # noqa: E402
import kb_search  # noqa: E402
import lint_creative  # noqa: E402


class TestCraftLibraryAndSearch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kb = kb_search.MuseKnowledgeBase(SKILL_ROOT)

    def test_craft_summary_exact_counts(self):
        summary, errors = build_index.load_craft_summary(SKILL_ROOT / "references" / "craft")
        self.assertEqual(errors, [], f"Craft validation errors: {errors}")
        self.assertEqual(summary["shot"], 60)
        self.assertEqual(summary["lighting"], 25)
        self.assertEqual(summary["look"], 30)
        self.assertEqual(summary["hooks"], 12)
        self.assertEqual(summary["beats"], 4)
        total = summary["shot"] + summary["lighting"] + summary["look"] + summary["hooks"] + summary["beats"]
        self.assertEqual(total, 131)

    def test_search_craft_shot_with_ai_min(self):
        res = self.kb.search_craft("逆光 饮料", sub="shot", ai_min=4, top=6)
        self.assertTrue(res, "Expected non-empty shot craft results")
        for r in res:
            self.assertEqual(r["sub"], "shot")
            self.assertGreaterEqual(r["ai_feasibility"], 4)

    def test_search_craft_lighting_and_look_and_hooks(self):
        lit = self.kb.search_craft("伦勃朗", sub="lighting", top=3)
        self.assertTrue(lit, "Expected lighting results for 伦勃朗")
        self.assertEqual(lit[0]["sub"], "lighting")

        look = self.kb.search_craft("奢华", sub="look", top=3)
        self.assertTrue(look, "Expected look results for 奢华")
        self.assertEqual(look[0]["sub"], "look")

        hooks = self.kb.search_craft("3秒", sub="hooks", top=3)
        self.assertTrue(hooks, "Expected hook/beat results for 3秒")
        self.assertEqual(hooks[0]["sub"], "hooks")


class TestZeroLLMLinter(unittest.TestCase):
    def test_clean_commercial_state_passes(self):
        clean_state = {
            "project": {
                "title": "Clean Tea Ad",
                "scene_type": "studio-ad",
                "genre": "commercial live-action",
            },
            "director_notes": {"vision": "写实商业棚拍茶饮短片"},
            "script": {
                "logline": "冰块坠入琥珀茶汤，水珠顺着瓶身滑落。",
                "scenes": [
                    {
                        "scene_id": 1,
                        "duration": "4s",
                        "dialogue": "冰镇桃香，一口回甘。",
                        "action": "冰块落入玻璃杯",
                        "camera": {"shot_type": "ECU", "movement": "slow push-in"},
                    },
                    {
                        "scene_id": 2,
                        "duration": "4s",
                        "dialogue": "",
                        "action": "少女举杯轻抿",
                        "camera": {"shot_type": "MS", "movement": "static"},
                    },
                ],
            },
            "visual_dev": {
                "style_direction": "实拍电影感棚拍",
                "palette": [
                    {"name": "Amber Tea", "hex": "#D4A84B", "visual_cause": "3200K 逆光透射茶液"}
                ],
            },
            "sound": {"silence_usage": "S02 入口前留 0.5 秒全静音"},
            "storyboard": [
                {
                    "panel_id": 1,
                    "description": "逆光玻璃杯茶汤气泡上升",
                    "prompt": "ARRI Alexa 35, 85mm macro, backlit iced peach oolong tea, crisp condensation",
                }
            ],
            "review_council": [
                {
                    "review_id": "RC-1",
                    "phase": "6",
                    "round": 1,
                    "mode": "multi_agent_parallel",
                    "verdict": "APPROVE",
                    "findings": [
                        {
                            "reviewer": "dp_blocking_critic",
                            "severity": "P0",
                            "target": "P1",
                            "issue": "光位已修正",
                            "recommendation": "固定逆光",
                            "resolved": True,
                        }
                    ],
                }
            ],
        }
        report = lint_creative.lint_project_state(clean_state)
        self.assertTrue(report["passed"])
        self.assertEqual(report["counts"], {"P0": 0, "P1": 0, "P2": 0})

    def test_dirty_state_triggers_expected_rules(self):
        dirty_state = {
            "project": {
                "title": "Slop Stress Test",
                "scene_type": "studio-ad",
                "genre": "实拍商业广告",
            },
            "director_notes": {"vision": "实拍电影感高端饮品广告"},
            "script": {
                "logline": "这不是一杯茶，而是一场关于破茧重生的旅程。",
                "scenes": [
                    {
                        "scene_id": 1,
                        "duration": "2s",
                        "dialogue": "光影交织赋能未来震撼来袭极致体验前所未有这是一句非常长而且超过二十二个字的书面腔旁白台词",
                        "action": "360度绕拍人脸特写",
                        "camera": {"shot_type": "MS", "movement": "dolly in"},
                    },
                    {
                        "scene_id": 2,
                        "duration": "3s",
                        "dialogue": "",
                        "action": "继续推进",
                        "camera": {"shot_type": "MS", "movement": "dolly in"},
                    },
                    {
                        "scene_id": 3,
                        "duration": "3s",
                        "dialogue": "",
                        "action": "继续推进",
                        "camera": {"shot_type": "MS", "movement": "dolly in"},
                    },
                ],
            },
            "visual_dev": {
                "style_direction": "ARRI 实拍棚拍",
                "palette": [{"name": "Bad Hex", "hex": "NOT_A_HEX"}],
            },
            "sound": {"music_style": "upbeat pop"},
            "storyboard": [
                {
                    "panel_id": 1,
                    "description": "过山车轨道滑行并双手拧瓶盖",
                    "prompt": "masterpiece, best quality, ultra detailed, trending on artstation, Miyazaki concept art",
                }
            ],
            "review_council": [
                {
                    "review_id": "RC-1",
                    "phase": "6",
                    "round": 1,
                    "mode": "single_session_staged",
                    "verdict": "REVISE",
                    "findings": [
                        {
                            "reviewer": "continuity_physics_auditor",
                            "severity": "P0",
                            "target": "P1",
                            "issue": "轨道末端无出口",
                            "recommendation": "补画出口或改直滑",
                            "resolved": False,
                        }
                    ],
                }
            ],
        }
        report = lint_creative.lint_project_state(dirty_state)
        self.assertFalse(report["passed"])
        rule_ids = {f["rule_id"] for f in report["findings"]}
        expected = {
            "COPY-001", "COPY-002", "COPY-003", "COPY-004",
            "VIS-001", "VIS-002", "VIS-003", "VIS-004",
            "DYN-001", "DYN-002", "DYN-003", "DYN-004",
            "GOV-001", "GOV-003",
        }
        self.assertTrue(expected.issubset(rule_ids), f"Missing rules: {expected - rule_ids}")
        self.assertGreaterEqual(report["counts"]["P0"], 2)

    def test_real_repo_states_lint_without_crash(self):
        candidates = [
            SKILL_ROOT / "assets" / "examples" / "studio-ad-full" / "project-state.json",
            SKILL_ROOT / "assets" / "examples" / "sci-fi-short" / "project-state.json",
            SKILL_ROOT / "projects" / "peach-oolong-wonderland" / "project-state.json",
        ]
        checked = 0
        for fp in candidates:
            if fp.exists():
                data = json.loads(fp.read_text(encoding="utf-8"))
                rep = lint_creative.lint_project_state(data)
                self.assertIn("counts", rep)
                self.assertIn("findings", rep)
                checked += 1
        self.assertGreaterEqual(checked, 2)


class TestHybridSubSkillsAndGovernance(unittest.TestCase):
    def test_five_subskills_registered_and_under_budget(self):
        subs, errors = build_index.load_all_subskills(SKILL_ROOT / "skills")
        self.assertEqual(errors, [], f"Sub-skill errors: {errors}")
        names = {s["name"] for s in subs}
        expected = {
            "muse-deconstruct",
            "muse-storyboard-dp",
            "muse-continuity",
            "muse-review-council",
            "muse-compiler",
        }
        self.assertEqual(names, expected)
        for s in subs:
            self.assertLessEqual(
                s["_chars"],
                3000,
                f"Sub-skill {s['name']} exceeds 3000-char budget: {s['_chars']}",
            )

    def test_all_eight_scene_types_parsed_from_skill_md(self):
        parsed = build_index.parse_scene_types_from_skill_md(SKILL_ROOT / "SKILL.md")
        expected = [
            "studio-ad", "logo-animation", "product-demo", "sci-fi",
            "city-culture", "narrative-short", "saas-launch", "custom",
        ]
        self.assertEqual(parsed, expected)

    def test_version_sync_across_skill_constitution_changelog(self):
        skill_text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        fm = yaml.safe_load(skill_text.split("---", 2)[1])
        skill_ver = str(fm["version"]).strip()

        const_text = (SKILL_ROOT / "CONSTITUTION.md").read_text(encoding="utf-8")
        self.assertIn(
            f"v{skill_ver}",
            const_text,
            f"CONSTITUTION.md missing version v{skill_ver}",
        )

        cl_text = (SKILL_ROOT / "metadata" / "CHANGELOG.md").read_text(encoding="utf-8")
        m = re.search(r"^##\s+\[(\d+\.\d+\.\d+)\]", cl_text, re.MULTILINE)
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), skill_ver)

    def test_v040_additive_schema_validates_rich_state(self):
        schema = json.loads((SKILL_ROOT / "assets" / "schemas" / "project-state.json").read_text(encoding="utf-8"))
        validator = jsonschema.Draft202012Validator(schema)
        sample = {
            "project": {
                "title": "江南青瓷非遗城市美学短片",
                "scene_type": "city-culture",
                "aspect_ratio": "16:9",
                "duration_est": "45s",
                "genre": "city-culture aesthetic",
            },
            "director_notes": {
                "vision": "以龙泉青瓷开片声为节拍，串起千年窑火与现代城市晨光。",
                "production_feasibility": {
                    "target_model_tier": "google-flow-veo",
                    "max_ref_slots": 3,
                    "target_shot_count": 9,
                    "budget_tier": "medium",
                    "notes": "纯单帧首帧优先，人物镜切参考图模式",
                },
                "_meta": {
                    "role": "director",
                    "revision": 1,
                    "director_approved": True,
                    "approval_status": "human_approved",
                    "approved_by": "human",
                },
            },
            "visual_dev": {
                "palette": [{"name": "Celadon", "hex": "#8AA899", "visual_cause": "5600K 江南阴雨窗光漫射"}],
                "scene_composition": [
                    {
                        "scene_id": 1,
                        "space_contract": {
                            "orientation_anchor": "窗户在画面左侧，拉坯机居右中",
                            "primary_view_bg": "青砖老墙与木架半成品胚体",
                            "reverse_view_bg": "湿润石板院落与竹影",
                            "entrances_exits": ["左侧木门进光"],
                            "fixed_landmarks": ["青瓷素胚水碗", "老木拉坯转盘"],
                            "forbidden_swaps": ["不得将窗光从左侧翻到右侧"],
                        },
                    }
                ],
                "prop_assets": [
                    {
                        "prop_id": "prop_celadon_vase",
                        "name": "梅子青梅瓶",
                        "scale_ref": "高 28cm",
                        "materials": ["釉面青瓷", "冰裂纹光泽"],
                        "states": ["素胚湿润", "出窑釉亮"],
                        "text_guard": "无外部文字，底款不入境",
                    }
                ],
            },
            "editorial": {
                "pacing_curve": "3-Act Slow-Build → Rapid Kiln Cut → Calm Hold",
                "bpm_anchor": 96,
                "ai_trim_strategy": "生成 5s 取中段 3.2s，前后留 0.9s Head/Tail 缓冲",
                "cut_plan": [
                    {
                        "from_panel": 1,
                        "to_panel": 2,
                        "cut_type": "J-cut",
                        "audio_lead": "开片清脆声提前 0.4s 切入",
                        "target_edit_s": 3.0,
                        "generation_s": 5.0,
                        "motivation": "声音牵引从老窑转入现代展厅",
                    }
                ],
                "spotting_sheet": [
                    {"time_s": "00:03.2", "panel_id": 1, "cue_type": "sfx", "note": "瓷器冰裂开片声"}
                ],
                "_meta": {"role": "editor", "revision": 1, "director_approved": True},
            },
            "continuity_ledger": [
                {
                    "panel_id": 1,
                    "scene_id": 1,
                    "axis_side": "camera-left-of-wheel",
                    "screen_direction": "L->R",
                    "eyeline_direction": "down-left",
                    "landmark_anchors": ["左侧窗格", "铜水钵"],
                    "state_in": {"hands": "沾泥", "vase": "旋转成型中"},
                    "state_out": {"hands": "收口离泥", "vase": "瓶颈定型"},
                    "ref_isolation_check": "PASS (仅传入单张首帧 + 道具锚点)",
                    "topology_preflight": "N/A",
                    "notes": "保持窗光自左向右",
                }
            ],
            "review_council": [
                {
                    "review_id": "RC-01",
                    "phase": "6",
                    "round": 1,
                    "mode": "multi_agent_parallel",
                    "lint_summary": {"P0": 0, "P1": 0, "P2": 0},
                    "verdict": "APPROVE",
                    "findings": [],
                    "director_resolution": "四席一致通过，进入 Phase 7 锁定。",
                    "approved_by": "human",
                }
            ],
        }
        errs = list(validator.iter_errors(sample))
        self.assertEqual(errs, [], f"Schema errors: {[e.message for e in errs]}")


if __name__ == "__main__":
    unittest.main()
