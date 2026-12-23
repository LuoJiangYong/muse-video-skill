#!/usr/bin/env python3
"""
Muse Video Skill — adapters/tests/test_adapter_contract.py
Zero-network contract & static security test suite for all execution adapters.
Runs in CI (.github/workflows/quality-gate.yml) on every PR.
"""

from __future__ import annotations

import ast
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import adapters.providers  # noqa: E402, F401
from adapters.base import (  # noqa: E402
    AdapterConfig,
    AssetRef,
    AuthError,
    BaseVideoAdapter,
    HostNotAllowedError,
    InsufficientBalanceError,
    NormalizedShot,
    RateLimitError,
    TaskReceipt,
    TaskStatus,
    create_adapter,
    get_adapter_class,
    list_registered_adapters,
)
from adapters.providers.custom_openai import CustomOpenAIVideoAdapter  # noqa: E402
from adapters.runner import load_normalized_shots, run_shots  # noqa: E402


FORBIDDEN_CALLS = {"eval", "exec", "compile", "__import__"}
FORBIDDEN_MODULES = {"pickle", "marshal", "subprocess"}
SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"AIza[0-9A-Za-z\-_]{35}"),
]


def _make_sample_shot(tmp_dir: Path) -> tuple[NormalizedShot, list[AssetRef]]:
    img_path = tmp_dir / "frame_p1.png"
    img_path.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 64)
    out_dir = tmp_dir / "renders" / "s1"
    shot = NormalizedShot(
        shot_id="S01",
        scene_id=1,
        panel_id=1,
        target_model="kling-v3-omni",
        sub_model="",
        compiled_prompt="Slow dolly in on brushed titanium watch bezel under single warm rim light.",
        negative_prompt="watermark, on-screen text",
        duration=5,
        resolution="1080p",
        aspect_ratio="16:9",
        shot_intent="first_frame_lock",
        prompt_mode="motion_first",
        generate_audio=False,
        camera_control={"type": "zoom_in", "zoom": 20},
        output_filename="shot_p1.mp4",
        output_dir=out_dir,
        output_path=out_dir / "shot_p1.mp4",
    )
    assets = [
        AssetRef(
            registry_key="first_frame_p1",
            role="first_frame",
            local_path="frames/frame_p1.png",
            abs_path=str(img_path),
            exists=True,
            remote_url="https://cdn.example.com/frame_p1.png",
            model_slot="first_frame",
        )
    ]
    return shot, assets


class TestAdapterStaticSecurityAndParity(unittest.TestCase):
    def test_every_registered_adapter_has_provider_markdown_doc(self):
        providers_doc_dir = REPO_ROOT / "references" / "providers"
        registered = list_registered_adapters()
        self.assertGreaterEqual(len(registered), 1, "At least custom-openai adapter must be registered")
        for pid in registered:
            doc_file = providers_doc_dir / f"{pid}.md"
            self.assertTrue(
                doc_file.exists(),
                f"Registered adapter '{pid}' is missing declarative spec: references/providers/{pid}.md",
            )

    def test_provider_modules_pass_static_security_audit(self):
        providers_py_dir = REPO_ROOT / "adapters" / "providers"
        for py_file in sorted(providers_py_dir.glob("*.py")):
            if py_file.name.startswith("_"):
                continue
            src = py_file.read_text(encoding="utf-8")
            for pat in SECRET_PATTERNS:
                self.assertIsNone(pat.search(src), f"Potential hardcoded secret detected in {py_file.name}")

            tree = ast.parse(src, filename=str(py_file))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".")[0]
                        self.assertNotIn(top, FORBIDDEN_MODULES, f"Forbidden import '{top}' in {py_file.name}")
                elif isinstance(node, ast.ImportFrom) and node.module:
                    top = node.module.split(".")[0]
                    self.assertNotIn(top, FORBIDDEN_MODULES, f"Forbidden import '{top}' in {py_file.name}")
                elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    self.assertNotIn(node.func.id, FORBIDDEN_CALLS, f"Forbidden call '{node.func.id}' in {py_file.name}")

    def test_all_registered_adapters_preview_without_network(self):
        with tempfile.TemporaryDirectory() as td:
            shot, assets = _make_sample_shot(Path(td))
            for pid in list_registered_adapters():
                cfg = AdapterConfig(provider_id=pid, base_url="https://api.example.com/v1")
                adapter = create_adapter(pid, cfg)
                self.assertIsInstance(adapter, BaseVideoAdapter)
                preview = adapter.build_request_preview(shot, assets)
                self.assertIsInstance(preview, dict)
                self.assertIn("url", preview)
                self.assertIn("payload", preview)


class TestHostAllowlistAndCustomOpenAI(unittest.TestCase):
    def test_host_allowlist_blocks_unlisted_domain(self):
        class StrictAdapter(CustomOpenAIVideoAdapter):
            provider_id = "strict-test"
            allowed_hosts = ("api.trusted.example.com",)

        adapter = StrictAdapter(AdapterConfig(provider_id="strict-test", api_key="test-token"))
        adapter.assert_allowed_host("https://api.trusted.example.com/v1/videos")
        with self.assertRaises(HostNotAllowedError):
            adapter.assert_allowed_host("https://evil.example.net/steal")
        with self.assertRaises(HostNotAllowedError):
            adapter.assert_allowed_host("http://api.trusted.example.com/v1/videos")

    def test_error_classification_and_secret_redaction(self):
        import io
        import urllib.error

        adapter = CustomOpenAIVideoAdapter(
            AdapterConfig(provider_id="custom-openai", api_key="TOPSECRET_KEY_123", base_url="https://gw.example.com/v1")
        )
        self.assertEqual(adapter.redact_secret("leak TOPSECRET_KEY_123 here"), "leak ***REDACTED*** here")

        def _fake_http_error(code: int, body: str):
            return urllib.error.HTTPError(
                "https://gw.example.com/v1/videos/generations",
                code,
                "Err",
                hdrs={},
                fp=io.BytesIO(body.encode("utf-8")),
            )

        with patch("urllib.request.urlopen", side_effect=_fake_http_error(401, "bad key TOPSECRET_KEY_123")):
            with self.assertRaises(AuthError) as ctx:
                adapter._http_json("GET", "https://gw.example.com/v1/videos/generations/1")
            self.assertFalse(ctx.exception.retryable)
            self.assertNotIn("TOPSECRET_KEY_123", str(ctx.exception))

        with patch("urllib.request.urlopen", side_effect=_fake_http_error(402, "no credits")):
            with self.assertRaises(InsufficientBalanceError) as ctx:
                adapter._http_json("GET", "https://gw.example.com/v1/videos/generations/1")
            self.assertFalse(ctx.exception.retryable)

        with patch("urllib.request.urlopen", side_effect=_fake_http_error(429, "slow down")):
            with self.assertRaises(RateLimitError) as ctx:
                adapter._http_json("GET", "https://gw.example.com/v1/videos/generations/1")
            self.assertTrue(ctx.exception.retryable)


class TestRunnerDryRunAndIdempotentResume(unittest.TestCase):
    def test_dry_run_never_submits_and_resume_avoids_double_submit(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            state_path = tmp / "project-state.json"
            frame_path = tmp / "frames" / "storyboard_p1.png"
            frame_path.parent.mkdir(parents=True, exist_ok=True)
            frame_path.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 32)

            state = {
                "project": {"title": "QA Test", "scene_type": "studio-ad", "aspect_ratio": "16:9"},
                "audio_gen": {"route": "none"},
                "file_registry": {
                    "first_frame_p1": {
                        "local_path": "frames/storyboard_p1.png",
                        "role": "first_frame",
                        "remote_refs": {"public_url": "https://cdn.example.com/p1.png"},
                    }
                },
                "model_compilation": {
                    "target_model": "kling-v3-omni",
                    "shots": [
                        {
                            "shot_id": "S01",
                            "scene_id": 1,
                            "panel_id": 1,
                            "duration": 5,
                            "resolution": "1080p",
                            "compiled_prompt": "Slow dolly in on ceramic cup.",
                            "multimodal_refs": {"first_frame_ref": "first_frame_p1"},
                        }
                    ],
                },
            }
            state_path.write_text(json.dumps(state), encoding="utf-8")

            items, out_root = load_normalized_shots(state, state_path, REPO_ROOT)
            self.assertEqual(len(items), 1)

            cfg = AdapterConfig(
                provider_id="custom-openai",
                api_key="dummy-key",
                base_url="https://gw.example.com/v1",
                poll_interval_s=0.01,
            )
            adapter = CustomOpenAIVideoAdapter(cfg)

            # 1. Dry-run must NOT call submit_shot or poll_task
            with patch.object(adapter, "submit_shot", side_effect=AssertionError("submit called in dry-run!")):
                dry_rep = run_shots(adapter, items, out_root, execute=False, resume=False)
                self.assertEqual(dry_rep["mode"], "dry-run")
                self.assertEqual(len(dry_rep["shots"]), 1)

            # 2. Seed manifest with an in-flight task_id, verify --resume polls instead of double-submitting
            manifest_path = out_root / "render-manifest.json"
            manifest_path.parent.mkdir(parents=True, exist_ok=True)
            manifest_path.write_text(
                json.dumps({
                    "schema_version": "1.0",
                    "shots": {
                        "S01": {
                            "shot_id": "S01",
                            "provider": "custom-openai",
                            "task_id": "existing-task-999",
                            "status": "running",
                        }
                    },
                }),
                encoding="utf-8",
            )

            def _fake_download(url: str, dest: Path) -> dict:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 2048)
                return {"size_bytes": 2060, "mp4_ftyp_ok": True}

            with patch.object(adapter, "submit_shot", side_effect=AssertionError("double-submitted on --resume!")), \
                 patch.object(
                     adapter,
                     "poll_task",
                     return_value=TaskStatus(
                         task_id="existing-task-999",
                         status="succeeded",
                         video_url="https://cdn.example.com/out.mp4",
                     ),
                 ) as mock_poll:
                exec_rep = run_shots(
                    adapter,
                    items,
                    out_root,
                    execute=True,
                    resume=True,
                    sleep_fn=lambda _: None,
                    downloader=_fake_download,
                )
                mock_poll.assert_called_once_with("existing-task-999")
                self.assertEqual(exec_rep["succeeded"], 1)
                self.assertTrue((out_root / "s1" / "shot_p1.mp4").exists())


if __name__ == "__main__":
    unittest.main()
