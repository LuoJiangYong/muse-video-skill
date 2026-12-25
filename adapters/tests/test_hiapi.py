"""Offline HiAPI contract tests. No credentials, downloads or real HTTP."""

import io
import json
import os
import tempfile
import unittest
import urllib.error
from argparse import Namespace
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock, call, patch

from adapters.base import (
    AdapterError, AssetRef, AuthError, ContentPolicyError, HostNotAllowedError,
    InsufficientBalanceError, InvalidParamError, RateLimitError, TransientNetworkError,
    create_adapter,
)
from adapters.providers.hiapi import IMAGE_LIMIT
from adapters.runner import build_config_from_env, load_normalized_shots, run_shots

TASK = "tk-hiapi-mock"
MEDIA = "https://temp.hiapi.sh/"


def response(**data):
    return io.BytesIO(json.dumps({"code": 200, "data": data}).encode())


def failure(code, reason=""):
    body = json.dumps({"error_code": reason, "message": "mock-secret"}).encode()
    return urllib.error.HTTPError("https://api.hiapi.sh/v1/tasks", code, "error", {}, io.BytesIO(body))


def asset(role, name="a.png"):
    return AssetRef(name, role, "", "", False, remote_url="https://example.org/" + name)


class TestHiAPI(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        state = {"model_compilation": {"target_model": "seedance-2.6-flash", "shots": [
            {"shot_id": "S01", "panel_id": 1, "compiled_prompt": "A turning wheel."},
        ]}}
        items, self.out = load_normalized_shots(state, self.root / "state.json", self.root)
        self.shot = items[0][0]
        args = Namespace(base_url="", model_override="", timeout=0, poll_interval=0,
                         max_retries=None, inline_base64=False)
        with patch.dict(os.environ, {"MUSE_HIAPI_API_KEY": "mock-secret", "MUSE_API_KEY": "fallback"}, clear=True):
            self.adapter = create_adapter("hiapi", build_config_from_env("hiapi", args))
        self.http = Mock()
        self.adapter._http.open = self.http

    def payload(self, model, *assets, **changes):
        shot = replace(self.shot, target_model=model, **changes)
        return self.adapter._payload(shot, list(assets))

    def test_dry_run_and_configuration(self):
        self.assertEqual(self.adapter.validate_config(), [])
        self.adapter.config.api_key = ""
        self.assertTrue(self.adapter.validate_config())
        self.assertFalse(self.adapter.validate_config(require_api_key=False))
        local = AssetRef("frame", "first_frame", "", "", False)
        report = run_shots(self.adapter, [(self.shot, [local])], self.out, execute=False, resume=False)
        preview = report["shots"][0]["preview"]
        self.assertIn("UPLOAD_REQUIRED", preview["payload"]["input"]["first_frame_url"])
        self.assertEqual(preview["url"], "https://api.hiapi.sh/v1/tasks")
        self.assertFalse(self.out.exists())
        self.http.assert_not_called()

    def test_video_modes_and_audio(self):
        first, last = asset("first_frame"), asset("last_frame", "b.png")
        for model in ("seedance-2.6", "seedance-2.6-flash", "happywan", "happywan-prime",
                      "kling-4.5-preview", "pixverse-v7"):
            with self.subTest(model=model):
                text = self.payload(model)
                self.assertEqual(text["model"], model + "/text-to-video")
                self.assertEqual(text["input"]["aspect_ratio"], "16:9")
                self.assertIs(type(text["input"]["duration"]), int)
                frames = [first] if model == "pixverse-v7" else [first, last]
                image = self.payload(model + "/image-to-video", *frames)["input"]
                if model.startswith("seedance"):
                    self.assertEqual(image["aspect_ratio"], "adaptive")
                    self.assertEqual(image["first_frame_url"], first.remote_url)
                    self.assertEqual(image["last_frame_url"], last.remote_url)
                    self.assertFalse(image["generate_audio"])
                    self.assertTrue(self.payload(model, generate_audio=True)["input"]["generate_audio"])
                elif model == "pixverse-v7":
                    self.assertEqual(image["image_urls"], [first.remote_url])
                else:
                    self.assertEqual(image["start_image_url"], first.remote_url)
                    self.assertEqual(image["end_image_url"], last.remote_url)
                if model.startswith("happywan"):
                    self.assertFalse(image["audio"])
                if model in ("kling-4.5-preview", "pixverse-v7"):
                    self.assertFalse({"generate_audio", "audio"} & image.keys())

    def test_reference_order_and_constraints(self):
        a, b = asset("product_anchor"), asset("character_anchor", "b.png")
        v = asset("video_ref", "v.mp4")
        for model in ("seedance-2.6", "seedance-2.6-flash", "happywan", "happywan-prime", "pixverse-v7"):
            payload = self.payload(model, a, b, *([v] if model == "seedance-2.6" else []))
            self.assertEqual(payload["model"], model + "/reference-to-video")
            key = "image_urls" if model == "pixverse-v7" else "reference_image_urls"
            self.assertEqual(payload["input"][key], [a.remote_url, b.remote_url])
            if model == "seedance-2.6":
                self.assertEqual(payload["input"]["reference_video_urls"], [v.remote_url])
        for model, assets in [("seedance-2.6", [a]), ("happywan", [a, asset("first_frame")]),
                              ("kling-4.5-preview", [a]), ("pixverse-v7", [asset("last_frame")]),
                              ("seedance-2.6-flash", [a] * 11), ("happywan/text-to-video", [a]),
                              ("unknown", [])]:
            with self.subTest(model=model), self.assertRaises(InvalidParamError):
                self.adapter.submit_shot(replace(self.shot, target_model=model), assets)
        self.http.assert_not_called()

    def test_upload_multipart_and_over_limit_without_codec(self):
        path = self.root / "private-name.png"
        path.write_bytes(b"\x89PNG\r\n\x1a\n" + b"x" * (IMAGE_LIMIT - 8))
        local = AssetRef("frame", "first_frame", path.name, str(path), True)
        self.http.return_value = io.BytesIO(json.dumps({"url": MEDIA + "image.png"}).encode())
        self.assertEqual(self.adapter.upload_asset(local).remote_url, MEDIA + "image.png")
        req = self.http.call_args.args[0]
        self.assertTrue(req.full_url.endswith("/v1/uploads"))
        self.assertIn(b'name="file"', req.data)
        self.assertNotIn(path.name.encode(), req.data)
        self.assertIn(b"image/png", req.data)
        with path.open("ab") as f:
            f.write(b"x")
        with patch.dict("sys.modules", {"PIL": None}), self.assertRaises(InvalidParamError):
            self.adapter.upload_asset(local)
        self.http.assert_called_once()

    def test_large_image_compression(self):
        path = self.root / "large.png"
        path.write_bytes(b"x" * (IMAGE_LIMIT + 1))
        codec = Mock()
        codec.Image.open.return_value = io.BytesIO()
        image = codec.ImageOps.exif_transpose.return_value.convert.return_value
        image.save.side_effect = lambda buf, fmt, quality: buf.write(b"\xff\xd8\xff")
        self.http.return_value = io.BytesIO(json.dumps({"url": MEDIA + "a.jpeg"}).encode())
        with patch.dict("sys.modules", {"PIL": codec}):
            self.adapter.upload_asset(AssetRef("a", "first_frame", "", str(path), True))
        self.assertEqual(image.save.call_args.args[1], "JPEG")
        self.assertIn(b"image/jpeg\r\n\r\n\xff\xd8\xff", self.http.call_args.args[0].data)
        self.assertEqual(path.stat().st_size, IMAGE_LIMIT + 1)

    def test_submit_retry_reuses_key_and_does_not_log_it(self):
        self.http.side_effect = [TimeoutError(), response(taskId=TASK), response(taskId="tk-hiapi-new")]
        with self.assertRaises(TransientNetworkError):
            self.adapter.submit_shot(self.shot, [])
        receipt = self.adapter.submit_shot(self.shot, [])
        self.assertEqual(receipt.task_id, TASK)
        self.adapter.submit_shot(replace(self.shot, shot_id="S02"), [])
        first, retry, other = [c.args[0] for c in self.http.call_args_list]
        self.assertEqual(first.get_header("Authorization"), "Bearer mock-secret")
        key = first.get_header("Idempotency-key")
        self.assertTrue(key)
        self.assertEqual(key, retry.get_header("Idempotency-key"))
        self.assertNotEqual(key, other.get_header("Idempotency-key"))
        preview = self.adapter.build_request_preview(self.shot, [])
        self.assertEqual(json.loads(retry.data), preview["payload"])
        self.assertNotIn("mock-secret", json.dumps(preview))

    def test_poll_recovery_backoff_and_output_selection(self):
        self.http.side_effect = [response(taskId=TASK), failure(403), failure(429),
                                 response(taskId=TASK, status="queued"),
                                 response(taskId=TASK, status="handling"),
                                 response(taskId=TASK, status="archiving"),
                                 response(taskId=TASK, status="success", model="seedance-2.6-flash/text-to-video",
                                          output=[{"type": "thumbnail", "url": MEDIA + "t.png"},
                                                  {"type": "video", "url": MEDIA + "v.mp4"}])]
        download = Mock(return_value={})
        intervals = []
        with patch("time.sleep") as sleep:
            report = run_shots(self.adapter, [(self.shot, [])], self.out, execute=True, resume=False,
                               sleep_fn=intervals.append, downloader=download)
        self.assertEqual(report["succeeded"], 1)
        self.assertEqual(sleep.call_args_list, [call(8), call(16)])
        self.assertEqual(intervals, [8, 8 * 1.3, 8 * 1.3 * 1.3])
        download.assert_called_once_with(MEDIA + "v.mp4", self.shot.output_path)
        self.assertEqual([c.args[0].get_method() for c in self.http.call_args_list], ["POST"] + ["GET"] * 6)

    def test_retry_exhaustion_and_auth(self):
        self.adapter.config.max_retries = 3
        for code, error in [(403, AuthError), (429, RateLimitError), (401, AuthError)]:
            self.http.reset_mock()
            self.http.side_effect = [failure(code) for _ in range(4)]
            with patch("time.sleep") as sleep, self.assertRaises(error) as ctx:
                self.adapter.poll_task(TASK)
            self.assertFalse(ctx.exception.retryable)
            self.assertEqual(sleep.call_args_list, [] if code == 401 else [call(8), call(16), call(20)])
            self.assertEqual(self.http.call_count, 1 if code == 401 else 4)

    def test_submit_errors_do_not_expose_body(self):
        for code, reason, error in [(403, "", AuthError), (402, "", InsufficientBalanceError),
                                    (429, "", RateLimitError), (422, "", InvalidParamError),
                                    (400, "CONTENT_POLICY_VIOLATION", ContentPolicyError),
                                    (503, "", TransientNetworkError)]:
            self.http.side_effect = failure(code, reason)
            with self.assertRaises(error) as ctx:
                self.adapter.submit_shot(self.shot, [])
            self.assertNotIn("mock-secret", str(ctx.exception))
        self.assertEqual(self.http.call_count, 6)

    def test_policy_rejection_and_short_timeout_do_not_retry(self):
        self.adapter.config.timeout_s = 5
        self.http.side_effect = [failure(403, "CONTENT_POLICY_VIOLATION"), failure(429)]
        with patch("time.sleep") as sleep:
            with self.assertRaises(ContentPolicyError):
                self.adapter.poll_task(TASK)
            with self.assertRaises(RateLimitError) as ctx:
                self.adapter.poll_task(TASK)
            self.assertFalse(ctx.exception.retryable)
            sleep.assert_not_called()

    def test_model_switch_rejects_stale_output_filename_in_preview_and_submit(self):
        for override, previous, suffix, expected in [
            ("happywan", "seedream-5.5", ".png", ".mp4"),
            ("seedream-5.5", "happywan", ".mp4", ".png"),
            ("pixverse-v7/text-to-video", "happywan", ".mov", ".mp4"),
        ]:
            with self.subTest(override=override):
                self.adapter.config.model_override = override
                dest = self.shot.output_path.with_suffix(suffix)
                shot = replace(self.shot, target_model=previous, output_path=dest, output_filename=dest.name)
                preview = self.adapter.build_request_preview(shot, [])
                self.assertIn(expected, preview["error"])
                self.assertEqual(preview["payload"], {})
                with self.assertRaises(InvalidParamError) as error:
                    self.adapter.submit_shot(shot, [])
                self.assertEqual(str(error.exception), preview["error"])
        self.http.assert_not_called()

    def test_video_override_preserves_existing_png(self):
        state = {"model_compilation": {"target_model": "seedream-5.5", "shots": [
            {"shot_id": "S01", "compiled_prompt": "A turning wheel.",
             "execution": {"output_filename": "shot_p1.png"}},
        ]}}
        items, out = load_normalized_shots(state, self.root / "state.json", self.root)
        dest = items[0][0].output_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        original = b"\x89PNG\r\n\x1a\noriginal"
        dest.write_bytes(original)
        self.adapter.config.model_override = "happywan"
        download = Mock()
        report = run_shots(self.adapter, items, out, execute=True, resume=False, downloader=download)
        self.assertEqual(report["failed"], 1)
        self.assertEqual(report["shots"][0]["error_code"], "INVALID_PARAM")
        self.http.assert_not_called()
        download.assert_not_called()
        self.assertEqual(dest.read_bytes(), original)

    def test_seedream_png_and_resume(self):
        shot = replace(self.shot, sub_model="doubao-seedream-5-5-261028", resolution="2K")
        with self.assertRaises(InvalidParamError):
            self.adapter.submit_shot(shot, [])
        shot = replace(shot, output_path=self.out / "image.png", output_filename="image.png")
        ref = asset("reference_image")
        self.http.side_effect = [response(taskId=TASK), response(taskId=TASK, model="seedream-5.5",
                                 status="success", output=[{"type": "image", "url": MEDIA + "image.png"}])]
        png = b"\x89PNG\r\n\x1a\n" + b"x" * 2048
        with patch("urllib.request.urlopen", return_value=io.BytesIO(png)) as download, \
             patch("adapters.runner.probe_video_ffprobe", return_value=None):
            result = run_shots(self.adapter, [(shot, [ref])], self.out, execute=True, resume=False)
        self.assertEqual(result["succeeded"], 1)
        self.assertEqual(shot.output_path.read_bytes(), png)
        self.assertEqual(download.call_args.args[0].full_url, MEDIA + "image.png")
        self.assertFalse(download.call_args.args[0].has_header("Authorization"))
        body = json.loads(self.http.call_args_list[0].args[0].data)
        self.assertEqual(body, {"model": "seedream-5.5", "input": {"prompt": shot.compiled_prompt,
                         "aspect_ratio": "16:9", "size": "2K", "image_urls": [ref.remote_url], "output_format": "png"}})
        manifest = self.out / "render-manifest.json"
        saved = json.loads(manifest.read_text())
        saved["shots"]["S01"]["status"] = "running"
        manifest.write_text(json.dumps(saved))
        self.http.side_effect = [response(taskId=TASK, status="fail",
                                         error={"code": "TASK_FAILED", "message": "bad mock-secret"})]
        result = run_shots(self.adapter, [(shot, [ref])], self.out, execute=True, resume=True)
        self.assertEqual(self.http.call_args.args[0].get_method(), "GET")
        self.assertEqual(result["shots"][0]["error_code"], "TASK_FAILED")
        self.assertNotIn("mock-secret", manifest.read_text())

    def test_host_and_invalid_responses(self):
        with self.assertRaises(HostNotAllowedError):
            self.adapter.assert_allowed_host("https://api.hiapi.sh.invalid/tasks")
        self.http.side_effect = [response(taskId=TASK, status="success",
                                 output=[{"type": "video", "url": "https://unlisted.invalid/a.mp4"}]),
                                 response(taskId=TASK, status="success", output=[]),
                                 response(taskId=TASK, status="unknown"), response(), io.BytesIO(b"invalid")]
        with self.assertRaises(HostNotAllowedError):
            self.adapter.poll_task(TASK)
        for _ in range(4):
            with self.assertRaises(AdapterError):
                self.adapter.poll_task(TASK)
