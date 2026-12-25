"""Opt-in HiAPI async tasks. See references/providers/hiapi.md."""

from __future__ import annotations

import io
import json
import time
import urllib.error
import urllib.request
from dataclasses import replace
from http.client import HTTPException
from pathlib import Path
from urllib.parse import quote, urlsplit
from uuid import uuid4

from adapters.base import (
    AdapterConfig, AdapterError, AssetRef, AuthError, BaseVideoAdapter,
    ContentPolicyError, InsufficientBalanceError, InvalidParamError, NormalizedShot,
    RateLimitError, TaskReceipt, TaskStatus, TransientNetworkError, register_adapter,
)

IMAGE_LIMIT = 2 * 1024 * 1024
# Max duration, resolutions, max reference images (zero means no reference mode).
VIDEO = {
    "seedance-2.6": (30, ("720p", "1080p", "4k"), 30),
    "seedance-2.6-flash": (30, ("480p", "720p", "1080p"), 10),
    "kling-4.5-preview": (45, ("480p", "1080p"), 0),
    "happywan": (45, ("480p", "720p", "1080p"), 50),
    "happywan-prime": (45, ("480p", "720p", "1080p"), 50),
    "pixverse-v7": (60, ("480p", "720p", "1080p", "2k"), 30),
}
STATES = {"queued": "queued", "handling": "running", "archiving": "running",
          "success": "succeeded", "fail": "failed"}
PUBLIC_ERRORS = {
    "INVALID_REQUEST", "PROMPT_TOO_LONG", "RATE_LIMITED", "CONTENT_POLICY_VIOLATION",
    "TEMPORARILY_UNAVAILABLE", "UNSUPPORTED_MEDIA_TYPE", "INSUFFICIENT_QUOTA",
    "IDEMPOTENCY_KEY_PROCESSING", "IDEMPOTENCY_KEY_MISMATCH", "MODEL_UNAVAILABLE",
    "TASK_NOT_FOUND", "MODEL_PRICING_UNAVAILABLE", "TASK_FAILED", "TASK_TIMEOUT", "STORAGE_UNAVAILABLE",
}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None  # Never forward Authorization or uploaded files.


def _image_bytes(path: Path) -> tuple[bytes, str]:
    try:
        with path.open("rb") as f:
            raw = f.read(IMAGE_LIMIT + 1)
        if len(raw) <= IMAGE_LIMIT:
            if raw.startswith(b"\xff\xd8\xff"):
                return raw, "jpeg"
            if raw.startswith(b"\x89PNG\r\n\x1a\n"):
                return raw, "png"
            if raw.startswith(b"RIFF") and raw[8:12] == b"WEBP":
                return raw, "webp"
            raise InvalidParamError("Expected a JPEG, PNG or WebP reference image")

        # Optional local codec only. No installation, shell command or remote conversion.
        from PIL import Image, ImageOps

        with Image.open(path, formats=("JPEG", "PNG", "WEBP")) as source:
            image = ImageOps.exif_transpose(source).convert("RGB")
            for size, quality in ((2560, 88), (1920, 80), (1280, 72)):
                image.thumbnail((size, size))
                buf = io.BytesIO()
                image.save(buf, "JPEG", quality=quality)
                if buf.tell() <= IMAGE_LIMIT:
                    return buf.getvalue(), "jpeg"
    except ImportError:
        raise InvalidParamError("No local Pillow codec. Supply an image at most 2 MiB.") from None
    except (OSError, ValueError):
        raise InvalidParamError("Cannot read or convert reference image") from None
    raise InvalidParamError("JPEG still exceeds 2 MiB")


def _check_url(url: str) -> str:
    try:
        parsed = urlsplit(url if isinstance(url, str) else "")
        if parsed.scheme == "https" and parsed.hostname and parsed.username is None:
            return url
    except ValueError:
        pass
    raise InvalidParamError("Expected an HTTPS media URL")


@register_adapter
class HiAPIAdapter(BaseVideoAdapter):
    provider_id = "hiapi"
    display_name = "HiAPI"
    category = "aggregator"
    env_api_key = "MUSE_HIAPI_API_KEY"
    env_base_url = "MUSE_HIAPI_BASE_URL"
    default_base_url = "https://api.hiapi.sh/v1"
    allowed_hosts = ("api.hiapi.sh", "temp.hiapi.sh", "temp.hiapi.ai", "cdn.hiapi.ai")
    supported_models = {
        f"{family}/{mode}": f"{family}/{mode}"
        for family, (_, _, refs) in VIDEO.items()
        for mode in ("text-to-video", "image-to-video", "reference-to-video")
        if refs or mode != "reference-to-video"
    }
    supported_models.update({"seedream-5.5": "seedream-5.5", "doubao-seedream-5-5-261028": "seedream-5.5"})

    def __init__(self, config: AdapterConfig):
        # The runner grows this interval by 1.3x up to 20 s between nonterminal polls.
        super().__init__(replace(config, poll_interval_s=min(20, max(8, config.poll_interval_s))))
        self._keys = {}
        self._http = urllib.request.build_opener(_NoRedirect())

    def map_model(self, target_model: str, sub_model: str | None = None) -> str:
        name = self.config.model_override or sub_model or target_model
        return self.supported_models.get(name, name)

    def _payload(self, shot: NormalizedShot, assets: list[AssetRef], preview=False) -> dict:
        model = self.map_model(shot.target_model, shot.sub_model)
        family, separator, mode = model.partition("/")
        refs = {"image": [], "audio": [], "video": []}
        frames = {}
        for asset in assets:
            url = asset.remote_url
            if not url and preview and asset.role not in ("audio_ref", "video_ref"):
                url = f"<UPLOAD_REQUIRED:{asset.registry_key}>"
            else:
                _check_url(url)
            if asset.role in ("first_frame", "last_frame"):
                if asset.role in frames:
                    raise InvalidParamError("Duplicate first or last frame")
                frames[asset.role] = url
            else:
                kind = {"audio_ref": "audio", "video_ref": "video"}.get(asset.role, "image")
                refs[kind].append(url)

        params = {"prompt": shot.compiled_prompt, "aspect_ratio": shot.aspect_ratio}
        if model == "seedream-5.5":
            if frames or refs["audio"] or refs["video"] or len(assets) > 10:
                raise InvalidParamError("Seedream accepts up to ten image references only")
            if not preview and shot.output_path.suffix.lower() != ".png":
                raise InvalidParamError("Set execution.output_filename to a .png file for Seedream")
            params["output_format"] = "png"
            if shot.resolution.upper() in ("1K", "1.5K", "2K"):
                params["size"] = shot.resolution.upper()
            elif shot.raw_shot.get("resolution"):
                raise InvalidParamError("Seedream size must be 1K, 1.5K or 2K")
            if assets:
                params["image_urls"] = refs["image"]
            return {"model": model, "input": params}

        if family not in VIDEO:
            raise InvalidParamError("Unsupported HiAPI model. Select a documented --model-override.")
        max_duration, resolutions, max_images = VIDEO[family]
        if not float(shot.duration).is_integer() or not 4 <= shot.duration <= max_duration:
            raise InvalidParamError(f"Expected 4–{max_duration} whole seconds")
        if shot.resolution.lower() not in resolutions:
            raise InvalidParamError(f"Expected resolution in {resolutions}")
        params.update(duration=int(shot.duration), resolution=shot.resolution.lower())
        seedance = family.startswith("seedance-")
        if seedance:
            params["generate_audio"] = shot.generate_audio
        elif family.startswith("happywan"):
            params["audio"] = shot.generate_audio

        if frames:
            if "first_frame" not in frames or any(refs.values()):
                raise InvalidParamError("Use a first frame with optional last frame, without extra references")
            expected = "image-to-video"
            if family == "pixverse-v7":
                if "last_frame" in frames:
                    raise InvalidParamError("PixVerse V7 accepts one first frame only")
                params["image_urls"] = [frames["first_frame"]]
            else:
                if seedance:
                    params["aspect_ratio"] = "adaptive"
                params["first_frame_url" if seedance else "start_image_url"] = frames["first_frame"]
                if "last_frame" in frames:
                    params["last_frame_url" if seedance else "end_image_url"] = frames["last_frame"]
        elif assets:
            expected = "reference-to-video"
            if not max_images or len(refs["image"]) > max_images:
                raise InvalidParamError(f"{family} accepts up to {max_images} reference images")
            if family == "seedance-2.6" and not refs["video"]:
                raise InvalidParamError("Seedance 2.6 reference mode requires a video reference")
            if family == "pixverse-v7":
                if refs["audio"] or refs["video"]:
                    raise InvalidParamError("PixVerse V7 accepts image references only")
                params["image_urls"] = refs["image"]
            else:
                limit = 5 if family == "seedance-2.6-flash" else 10
                if max(len(refs["audio"]), len(refs["video"])) > limit:
                    raise InvalidParamError(f"At most {limit} references per audio or video field")
                params.update({f"reference_{kind}_urls": urls for kind, urls in refs.items() if urls})
        else:
            expected = "text-to-video"
        if separator and mode != expected:
            raise InvalidParamError("Selected HiAPI model mode does not match shot assets")
        return {"model": f"{family}/{expected}", "input": params}

    def build_request_preview(self, shot: NormalizedShot, assets: list[AssetRef]) -> dict:
        preview = {"method": "POST", "url": self.effective_base_url() + "/tasks",
                   "headers": {"Authorization": "Bearer $MUSE_HIAPI_API_KEY",
                               "Idempotency-Key": "<per-submission>", "Content-Type": "application/json"}}
        try:
            payload = self._payload(shot, assets, preview=True)
            if payload["model"] == "seedream-5.5" and shot.output_path.suffix.lower() != ".png":
                preview["error"] = "Set execution.output_filename to a .png file for Seedream"
            return {**preview, "payload": payload}
        except InvalidParamError as exc:
            return {**preview, "payload": {}, "error": str(exc)}

    def _request(self, path: str, body: bytes | None = None, **headers) -> dict:
        url = self.effective_base_url() + path
        self.assert_allowed_host(url)
        if not self.config.api_key:
            raise AuthError("Missing MUSE_HIAPI_API_KEY or MUSE_API_KEY")
        req = urllib.request.Request(url, data=body, headers=headers)
        req.add_unredirected_header("Authorization", f"Bearer {self.config.api_key}")
        try:
            with self._http.open(req, timeout=min(60, self.config.timeout_s)) as response:
                result = json.load(response)
        except urllib.error.HTTPError as exc:
            with exc:
                try:
                    result = json.load(exc)
                except (ValueError, OSError, HTTPException):
                    result = {}
            code = exc.code
        except (OSError, HTTPException):
            raise TransientNetworkError("HiAPI network error") from None
        except ValueError:
            raise AdapterError("Invalid HiAPI JSON response") from None
        else:
            if not isinstance(result, dict):
                raise AdapterError("Invalid HiAPI response")
            code = result.get("code", 200)
            if code == 200:
                return result

        # Never echo server-provided diagnostics (they may include request data).
        reason = result.get("error_code") if isinstance(result, dict) else None
        if reason == "CONTENT_POLICY_VIOLATION":
            raise ContentPolicyError("HiAPI content policy violation", status_code=code)
        if not isinstance(code, int):
            raise AdapterError("Invalid HiAPI status code")
        errors = {401: AuthError, 403: AuthError, 402: InsufficientBalanceError, 429: RateLimitError}
        error = errors.get(code, TransientNetworkError if code >= 500 else InvalidParamError)
        if reason == "IDEMPOTENCY_KEY_PROCESSING":
            error = TransientNetworkError
        raise error(f"HiAPI HTTP {code}", status_code=code)

    def upload_asset(self, asset: AssetRef) -> AssetRef:
        if asset.remote_url:
            _check_url(asset.remote_url)
            return asset
        if asset.role in ("audio_ref", "video_ref"):
            raise InvalidParamError("Supply public HTTPS URLs for audio and video references")
        raw, fmt = _image_bytes(Path(asset.abs_path))
        boundary = uuid4().hex
        header = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="ref.{fmt}"\r\n'
                  f'Content-Type: image/{fmt}\r\n\r\n')
        body = header.encode() + raw + f"\r\n--{boundary}--\r\n".encode()
        result = self._request("/uploads", body, **{"Content-Type": f"multipart/form-data; boundary={boundary}"})
        url = _check_url(result.get("url"))
        self.assert_allowed_host(url)
        return replace(asset, remote_url=url)

    def submit_shot(self, shot: NormalizedShot, assets: list[AssetRef]) -> TaskReceipt:
        payload = self._payload(shot, assets)
        # The runner may repeat this call after a lost response. Retain the key until receipt.
        key = self._keys.setdefault(shot.shot_id, uuid4().hex)
        result = self._request("/tasks", json.dumps(payload).encode(),
                               **{"Content-Type": "application/json", "Idempotency-Key": key})
        data = result.get("data")
        task_id = data.get("taskId") if isinstance(data, dict) else None
        if not isinstance(task_id, str) or not task_id.startswith("tk-hiapi-") or not task_id.isprintable():
            raise AdapterError("Invalid HiAPI data.taskId")
        del self._keys[shot.shot_id]
        return TaskReceipt(task_id, self.provider_id, payload["model"], result)

    def poll_task(self, task_id: str) -> TaskStatus:
        # Only status GETs can recover from a transient 403. Do not multiply
        # this budget by the runner's shorter generic retry loop.
        delay = self.config.poll_interval_s
        deadline = time.monotonic() + self.config.timeout_s
        retries = max(0, self.config.max_retries)
        for attempt in range(retries + 1):
            try:
                result = self._request("/tasks/" + quote(task_id, safe=""))
                break
            except AdapterError as exc:
                if not exc.retryable and not (isinstance(exc, AuthError) and exc.status_code == 403):
                    raise
                if attempt == retries or time.monotonic() + delay >= deadline:
                    exc.retryable = False
                    raise
                time.sleep(delay)
                delay = min(20, delay * 2)

        data = result.get("data")
        if not isinstance(data, dict) or data.get("taskId") != task_id:
            raise AdapterError("Missing or mismatched HiAPI task")
        state = STATES.get(str(data.get("status")))
        if not state:
            raise AdapterError("Unknown HiAPI task status")
        status = TaskStatus(task_id, state, raw_response=result)
        if state == "failed":
            error = data.get("error") if isinstance(data.get("error"), dict) else {}
            # The runner persists both fields. Do not copy free-form service messages into the manifest.
            code = str(error.get("code"))
            status.error_code = code if code in PUBLIC_ERRORS else "TASK_FAILED"
            status.error_message = "HiAPI task failed. Check the task ID in the dashboard."
        if state == "succeeded":
            kind = "image" if data.get("model") == "seedream-5.5" else "video"
            outputs = data.get("output") if isinstance(data.get("output"), list) else []
            url = next((o.get("url") for o in outputs
                        if isinstance(o, dict) and o.get("type") == kind), "")
            status.video_url = _check_url(url)
            self.assert_allowed_host(status.video_url)
        return status
