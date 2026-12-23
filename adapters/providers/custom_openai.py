#!/usr/bin/env python3
"""
Muse Video Skill — adapters/providers/custom_openai.py
Open-source reference execution adapter for OpenAI-compatible / unified async
video REST gateways (and template for third-party provider PRs).
"""

from __future__ import annotations

import base64
import json
import mimetypes
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from adapters.base import (
    AdapterConfig,
    AssetRef,
    AuthError,
    BaseVideoAdapter,
    ContentPolicyError,
    InsufficientBalanceError,
    InvalidParamError,
    NormalizedShot,
    RateLimitError,
    TaskReceipt,
    TaskStatus,
    TransientNetworkError,
    register_adapter,
)


STATUS_MAP = {
    "queued": "queued",
    "pending": "queued",
    "submitted": "queued",
    "processing": "running",
    "running": "running",
    "in_progress": "running",
    "succeeded": "succeeded",
    "completed": "succeeded",
    "done": "succeeded",
    "success": "succeeded",
    "failed": "failed",
    "error": "failed",
    "canceled": "canceled",
    "cancelled": "canceled",
}


@register_adapter
class CustomOpenAIVideoAdapter(BaseVideoAdapter):
    provider_id = "custom-openai"
    display_name = "自定义兼容 Endpoint（Custom Gateway）"
    category = "custom"
    env_api_key = "MUSE_API_KEY"
    env_base_url = "MUSE_BASE_URL"
    default_base_url = ""
    allowed_hosts: tuple[str, ...] = ()
    supported_models = {
        "doubao-seedance-2-0-260128": "doubao-seedance-2-0-260128",
        "doubao-seedance-2.5": "doubao-seedance-2.5",
        "magi-2": "magi-2",
        "kling-v3-omni": "kling-v3-omni",
        "wan2.7-i2v": "wan2.7-i2v",
        "wan2.7-r2v": "wan2.7-r2v",
        "MiniMax-Hailuo-2.3": "MiniMax-Hailuo-2.3",
    }

    def __init__(self, config: AdapterConfig):
        super().__init__(config)
        self.submit_path = os.environ.get("MUSE_SUBMIT_PATH", "/videos/generations").strip() or "/videos/generations"
        self.poll_path_tpl = (
            os.environ.get("MUSE_POLL_PATH", "/videos/generations/{task_id}").strip()
            or "/videos/generations/{task_id}"
        )

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
            "User-Agent": "muse-video-skill-adapter/0.1.0",
        }

    def _http_json(self, method: str, url: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        self.assert_allowed_host(url)
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
        req = urllib.request.Request(url, data=data, headers=self._headers(), method=method)
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                return json.loads(raw) if raw.strip() else {}
        except urllib.error.HTTPError as exc:
            body = ""
            try:
                body = exc.read().decode("utf-8", errors="replace")
            except Exception:
                body = str(exc)
            body_redacted = self.redact_secret(body[:600])
            code = exc.code
            if code in (401, 403):
                raise AuthError(f"HTTP {code}: {body_redacted}", status_code=code) from exc
            if code == 402:
                raise InsufficientBalanceError(f"HTTP 402: {body_redacted}", status_code=code) from exc
            if code == 429:
                raise RateLimitError(f"HTTP 429: {body_redacted}", status_code=code) from exc
            if code in (400, 422):
                low = body_redacted.lower()
                if any(k in low for k in ("policy", "safety", "moderation", "nsfw", "sensitive")):
                    raise ContentPolicyError(f"HTTP {code}: {body_redacted}", status_code=code) from exc
                raise InvalidParamError(f"HTTP {code}: {body_redacted}", status_code=code) from exc
            if code >= 500:
                raise TransientNetworkError(f"HTTP {code}: {body_redacted}", status_code=code) from exc
            raise InvalidParamError(f"HTTP {code}: {body_redacted}", status_code=code) from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise TransientNetworkError(self.redact_secret(f"Network error: {exc}")) from exc

    def _asset_wire_value(self, asset: AssetRef) -> str:
        if asset.remote_url:
            return asset.remote_url
        if asset.data_uri:
            return asset.data_uri
        if asset.remote_asset_id:
            return asset.remote_asset_id
        return f"<UPLOAD_REQUIRED:{asset.local_path or asset.registry_key}>"

    def _build_payload(self, shot: NormalizedShot, assets: list[AssetRef]) -> dict[str, Any]:
        model = self.map_model(shot.target_model, shot.sub_model)
        payload: dict[str, Any] = {
            "model": model,
            "prompt": shot.compiled_prompt,
            "duration": shot.duration,
            "resolution": shot.resolution,
            "aspect_ratio": shot.aspect_ratio,
            "generate_audio": shot.generate_audio,
        }
        if shot.negative_prompt:
            payload["negative_prompt"] = shot.negative_prompt
        if shot.camera_control:
            payload["camera_control"] = shot.camera_control

        ff = [a for a in assets if a.role == "first_frame"]
        lf = [a for a in assets if a.role == "last_frame"]
        refs = [a for a in assets if a.role not in ("first_frame", "last_frame")]

        if ff:
            payload["first_frame_image"] = self._asset_wire_value(ff[0])
        if lf:
            payload["last_frame_image"] = self._asset_wire_value(lf[0])
        if refs:
            payload["reference_images"] = [self._asset_wire_value(a) for a in refs]
        return payload

    def build_request_preview(self, shot: NormalizedShot, assets: list[AssetRef]) -> dict[str, Any]:
        base = self.effective_base_url() or "https://your-gateway.example.com/v1"
        url = f"{base}{self.submit_path}"
        return {
            "method": "POST",
            "url": url,
            "headers": {"Authorization": f"Bearer ${self.env_api_key}", "Content-Type": "application/json"},
            "payload": self._build_payload(shot, assets),
        }

    def upload_asset(self, asset: AssetRef) -> AssetRef:
        if asset.remote_url or asset.remote_asset_id or asset.data_uri:
            return asset
        if self.config.inline_base64 and asset.abs_path and Path(asset.abs_path).exists():
            raw_bytes = Path(asset.abs_path).read_bytes()
            mime, _ = mimetypes.guess_type(asset.abs_path)
            mime = mime or "image/png"
            b64 = base64.b64encode(raw_bytes).decode("ascii")
            asset.data_uri = f"data:{mime};base64,{b64}"
            return asset
        return asset

    def submit_shot(self, shot: NormalizedShot, assets: list[AssetRef]) -> TaskReceipt:
        base = self.effective_base_url()
        url = f"{base}{self.submit_path}"
        payload = self._build_payload(shot, assets)
        resp = self._http_json("POST", url, payload)
        task_id = str(
            resp.get("id")
            or resp.get("task_id")
            or (resp.get("data") or {}).get("id")
            or (resp.get("data") or {}).get("task_id")
            or ""
        ).strip()
        if not task_id:
            raise InvalidParamError(f"Gateway response missing task id: {json.dumps(resp, ensure_ascii=False)[:300]}")
        return TaskReceipt(
            task_id=task_id,
            provider=self.provider_id,
            remote_model=payload["model"],
            raw_response=resp,
        )

    def poll_task(self, task_id: str) -> TaskStatus:
        base = self.effective_base_url()
        url = f"{base}{self.poll_path_tpl.format(task_id=task_id)}"
        resp = self._http_json("GET", url)
        data = resp.get("data") if isinstance(resp.get("data"), dict) else resp

        raw_status = str(data.get("status") or resp.get("status") or "running").strip().lower()
        norm_status = STATUS_MAP.get(raw_status, "running")

        video_url = str(
            data.get("video_url")
            or data.get("output_url")
            or (data.get("output") or {}).get("video_url")
            or (data.get("result") or {}).get("video_url")
            or ""
        ).strip()

        err_obj = data.get("error") or resp.get("error") or {}
        if isinstance(err_obj, dict):
            err_code = str(err_obj.get("code") or "")
            err_msg = str(err_obj.get("message") or "")
        else:
            err_code = ""
            err_msg = str(err_obj) if err_obj else ""

        progress = data.get("progress")
        try:
            progress = float(progress) if progress is not None else None
        except (TypeError, ValueError):
            progress = None

        cost_val = data.get("cost") or resp.get("cost")
        return TaskStatus(
            task_id=task_id,
            status=norm_status,
            video_url=video_url,
            progress=progress,
            error_code=err_code,
            error_message=err_msg,
            cost_reported=str(cost_val) if cost_val is not None else None,
            raw_response=resp,
        )
