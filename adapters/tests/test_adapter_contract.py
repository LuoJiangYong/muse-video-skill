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
from adapters.runner import download_video, load_normalized_shots, run_shots  # noqa: E402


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

    def test_resume_after_timeout_and_download_failure_never_resubmits(self):
        """Regression test for Issue #3 (1): local timeout / download failure must not trigger second POST."""
        import io

        def _make_adapter():
            return CustomOpenAIVideoAdapter(
                AdapterConfig("custom-openai", base_url="https://example.invalid/v1", timeout_s=600, max_retries=0)
            )

        state = {
            "model_compilation": {
                "target_model": "demo",
                "shots": [{"shot_id": "S01", "compiled_prompt": "A turning wheel."}],
            }
        }
        mp4_bytes = b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 2048

        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            items, out = load_normalized_shots(state, tmp / "state.json", tmp)
            manifest = out / "render-manifest.json"

            # 1) Poll timeout on task A, followed by --resume completing task A with 1-byte broken download,
            #    followed by --resume downloading task A cleanly -> MUST have only 1 POST across all 3 runs!
            side_effects = [
                io.BytesIO(json.dumps({"id": "A"}).encode()),
                io.BytesIO(json.dumps({"status": "running"}).encode()),
                # Run 2 (--resume): poll A -> succeeded, download returns 1 byte (fails locally)
                io.BytesIO(json.dumps({"status": "succeeded", "video_url": "https://example.invalid/a.mp4"}).encode()),
                io.BytesIO(b"x"),
                # Run 3 (--resume): poll A -> succeeded, download returns valid MP4
                io.BytesIO(json.dumps({"status": "succeeded", "video_url": "https://example.invalid/a.mp4"}).encode()),
                io.BytesIO(mp4_bytes),
            ]
            with patch("urllib.request.urlopen", side_effect=side_effects) as http, \
                 patch("adapters.runner.probe_video_ffprobe", return_value={"size_bytes": len(mp4_bytes)}):
                with patch("adapters.runner.time.monotonic", side_effect=[0, 601]):
                    rep1 = run_shots(_make_adapter(), items, out, execute=True, resume=False, sleep_fn=lambda _: None)
                self.assertEqual(rep1["failed"], 1)
                self.assertEqual(rep1["shots"][0]["error_code"], "POLL_TIMEOUT")
                entry1 = json.loads(manifest.read_text(encoding="utf-8"))["shots"]["S01"]
                self.assertEqual(entry1["task_id"], "A")
                self.assertEqual(entry1["status"], "running")
                self.assertEqual(entry1["local_state"], "poll_timeout")

                # Run 2: --resume polls A (no POST), download fails on 1-byte payload
                rep2 = run_shots(_make_adapter(), items, out, execute=True, resume=True, sleep_fn=lambda _: None)
                self.assertEqual(rep2["failed"], 1)
                self.assertEqual(rep2["shots"][0]["error_code"], "DOWNLOAD_FAILED")
                entry2 = json.loads(manifest.read_text(encoding="utf-8"))["shots"]["S01"]
                self.assertEqual(entry2["task_id"], "A")
                self.assertEqual(entry2["status"], "succeeded")
                self.assertEqual(entry2["local_state"], "download_failed")

                # Run 3: --resume polls A (still no POST), downloads valid MP4
                rep3 = run_shots(_make_adapter(), items, out, execute=True, resume=True, sleep_fn=lambda _: None)
                self.assertEqual(rep3["succeeded"], 1)
                entry3 = json.loads(manifest.read_text(encoding="utf-8"))["shots"]["S01"]
                self.assertEqual(entry3["task_id"], "A")
                self.assertEqual(entry3["local_state"], "downloaded")

                methods = [c.args[0].get_method() for c in http.call_args_list]
                self.assertEqual(methods.count("POST"), 1, f"Expected exactly 1 POST, got {methods}")
                self.assertEqual(items[0][0].output_path.read_bytes(), mp4_bytes)

    def test_resume_rejects_mismatched_model_or_path_and_preserves_existing_file(self):
        """Regression test for Issue #3 (2): mismatched model/path on --resume must not overwrite files."""
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            manifest = tmp / "renders" / "render-manifest.json"
            manifest.parent.mkdir(parents=True, exist_ok=True)
            orig_manifest = {
                "schema_version": "1.0",
                "shots": {
                    "S01": {
                        "shot_id": "S01",
                        "provider": "custom-openai",
                        "remote_model": "video-model-a",
                        "task_id": "A",
                        "status": "queued",
                        "output_path": str((tmp / "renders" / "s1" / "shot_p1.mp4").resolve()),
                    }
                },
            }
            manifest.write_text(json.dumps(orig_manifest), encoding="utf-8")

            # Change model AND output filename to an existing PNG
            still_png = tmp / "renders" / "s1" / "still.png"
            still_png.parent.mkdir(parents=True, exist_ok=True)
            original_png_bytes = b"\x89PNG\r\n\x1a\nORIGINAL_PNG_DATA"
            still_png.write_bytes(original_png_bytes)

            state = {
                "model_compilation": {
                    "target_model": "image-model-b",
                    "shots": [{
                        "shot_id": "S01",
                        "scene_id": 1,
                        "compiled_prompt": "A still frame.",
                        "execution": {"output_filename": "still.png"},
                    }],
                }
            }
            items, out = load_normalized_shots(state, tmp / "state.json", tmp)
            adapter = CustomOpenAIVideoAdapter(AdapterConfig("custom-openai", base_url="https://example.invalid/v1"))

            with patch.object(adapter, "submit_shot", side_effect=AssertionError("submit should not run")), \
                 patch.object(adapter, "poll_task", side_effect=AssertionError("poll should not run")):
                rep = run_shots(adapter, items, out, execute=True, resume=True)

            self.assertEqual(rep["failed"], 1)
            self.assertEqual(rep["shots"][0]["error_code"], "RESUME_MISMATCH")
            self.assertEqual(still_png.read_bytes(), original_png_bytes)
            self.assertEqual(json.loads(manifest.read_text(encoding="utf-8")), orig_manifest)

    def test_download_video_blocks_disallowed_redirect_before_second_connect(self):
        """Regression test for Issue #3 (3): redirect hops must be validated against allowed_hosts."""
        import io
        import urllib.response
        from email.message import Message

        class StrictAdapter(CustomOpenAIVideoAdapter):
            provider_id = "strict-dl"
            allowed_hosts = ("media.example.invalid",)

        adapter = StrictAdapter(AdapterConfig("strict-dl", base_url="https://media.example.invalid/v1"))
        opened_urls: list[str] = []

        def _fake_https_open(self_handler, req):
            opened_urls.append(req.full_url)
            hdrs = Message()
            hdrs["Location"] = (
                "http://media.example.invalid/downgrade.mp4"
                if "downgrade" in req.full_url
                else "https://other.example.invalid/evil.mp4"
            )
            resp = urllib.response.addinfourl(io.BytesIO(b""), hdrs, req.full_url, code=302)
            resp.msg = "Found"
            return resp

        with tempfile.TemporaryDirectory() as td:
            dest = Path(td) / "out.mp4"
            with patch("urllib.request.HTTPSHandler.https_open", new=_fake_https_open):
                with self.assertRaises(HostNotAllowedError):
                    download_video(
                        "https://media.example.invalid/a.mp4",
                        dest,
                        validate_url=adapter.assert_allowed_host,
                    )
                with self.assertRaises(HostNotAllowedError):
                    download_video(
                        "https://media.example.invalid/downgrade-src.mp4",
                        dest,
                        validate_url=adapter.assert_allowed_host,
                    )
            self.assertEqual(
                opened_urls,
                [
                    "https://media.example.invalid/a.mp4",
                    "https://media.example.invalid/downgrade-src.mp4",
                ],
            )
            self.assertFalse(dest.exists())


if __name__ == "__main__":
    unittest.main()
