"""Opt-in HiAPI async tasks. See references/providers/hiapi.md."""

from __future__ import annotations

import io
import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, replace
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


@dataclass(frozen=True)
class _Video:
    seconds: tuple[float, float]
    resolutions: tuple[str, ...]
    frames: tuple[str, ...]
    refs: tuple[int, int, int] = (0, 0, 0)  # images, videos, audio clips
    audio: str = ""
    ratios: tuple[str, ...] | None = None  # None keeps the original pass-through behavior
    prompt_limit: int | None = None  # None preserves pass-through, 0 requires text with no stated maximum


_FRAME_URLS = ("first_frame_url", "last_frame_url")
_START_END = ("start_image_url", "end_image_url")
_FRAME_IMAGES = ("first_frame_image", "last_frame_image")
_IMAGE_URLS = ("image_url", "end_image_url")
_RATIOS = ("16:9", "9:16", "1:1", "4:3", "3:4", "21:9")
_ADAPTIVE = _RATIOS + ("adaptive",)
_KLING = ("16:9", "9:16", "1:1", "21:9")
_WAN = _Video((2, 30), ("480P", "720P", "1080P"), _FRAME_URLS, (10, 5, 5), "audio",
              ("16:9", "9:16", "1:1", "4:3", "3:4", "adaptive"), 20000)
_VEO = _Video((4, 8), ("720p", "1080p", "4k"), ("image_url",), audio="generate_audio",
              ratios=("16:9", "9:16"), prompt_limit=20000)
_H3_MAX = _Video((0.92, 15), ("480P", "768P", "1080P"), _FRAME_IMAGES, (9, 3, 3),
                 ratios=_RATIOS, prompt_limit=50000)
_HAPPYWAN = _Video((4, 45), ("480p", "720p", "1080p"), _START_END, (50, 10, 10), "audio")
VIDEO = {
    "seedance-2.6": _Video((4, 30), ("720p", "1080p", "4k"), _FRAME_URLS, (30, 10, 10), "generate_audio"),
    "seedance-2.6-flash": _Video((4, 30), ("480p", "720p", "1080p"), _FRAME_URLS, (10, 5, 5), "generate_audio"),
    "kling-4.5-preview": _Video((4, 45), ("480p", "1080p"), _START_END),
    "happywan": _HAPPYWAN,
    "happywan-prime": _HAPPYWAN,
    "pixverse-v7": _Video((4, 60), ("480p", "720p", "1080p", "2k"), ("image_urls",), (30, 0, 0)),
    "veo-3.1": _VEO,
    "veo-3.1-fast": _VEO,
    "veo-3.1-lite": replace(_VEO, resolutions=("720p", "1080p"), prompt_limit=0),
    "wan3.0-video": _WAN,
    "wan3.0-video-prime": replace(_WAN, refs=(10, 0, 5)),
    "minimax-h3": _Video((4, 15), ("2K",), _FRAME_IMAGES, (5, 3, 3), ratios=_ADAPTIVE, prompt_limit=7000),
    "minimax-h3-lite": _Video((4, 15), ("480P", "768P"), _FRAME_IMAGES, (9, 3, 3),
                              ratios=_RATIOS, prompt_limit=7000),
    "minimax-h3-max": _H3_MAX,
    "minimax-h3-max-turbo": replace(_H3_MAX, seconds=(1, 15), frames=_IMAGE_URLS, refs=(0, 0, 0)),
    "kling-4.0": _Video((3, 30), ("720p", "1080p"), ("image_urls",), ratios=_KLING, prompt_limit=2500),
    "kling-4.0-flash": _Video((3, 20), ("720p",), ("image_urls",), (10, 0, 0), ratios=_KLING, prompt_limit=2500),
    "seedance-2.5": _Video((4, 30), ("720p", "1080p"), _FRAME_URLS, (30, 10, 10), "generate_audio", _ADAPTIVE, 0),
    "seedance-2.5-flash": _Video((4, 30), ("480p", "720p"), _FRAME_URLS, (10, 5, 5), "generate_audio", _ADAPTIVE, 5000),
}
_BARE_IDS = {"wan3.0-video", "wan3.0-video-prime", "minimax-h3"}
_MODE_RULES = {
    "seedance-2.5/image-to-video": replace(VIDEO["seedance-2.5"], prompt_limit=10000, refs=(30, 0, 10)),
    "seedance-2.5/reference-to-video": replace(VIDEO["seedance-2.5"], resolutions=("480p", "720p", "1080p"),
                                               prompt_limit=5000),
    "minimax-h3-max/reference-to-video": replace(_H3_MAX, frames=_IMAGE_URLS, ratios=_ADAPTIVE, prompt_limit=4000),
    "kling-4.0-flash/reference-to-video": replace(VIDEO["kling-4.0-flash"], ratios=_KLING + ("auto",)),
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
    allowed_hosts = ("api.hiapi.sh", "uploads.hiapi.sh", "temp.hiapi.sh", "temp.hiapi.ai", "cdn.hiapi.ai")
    supported_models = {
        f"{family}/{mode}": f"{family}/{mode}"
        for family, spec in VIDEO.items() if family not in _BARE_IDS
        for mode in ("text-to-video", "image-to-video", "reference-to-video")
        if any(spec.refs) or mode != "reference-to-video"
    }
    supported_models.update({name: name for name in _BARE_IDS})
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
        if model != "seedream-5.5" and family not in VIDEO:
            raise InvalidParamError("Unsupported HiAPI model. Select a documented --model-override.")
        suffix = ".png" if model == "seedream-5.5" else ".mp4"
        if shot.output_path.suffix.lower() != suffix:
            raise InvalidParamError(f"Set execution.output_filename to a {suffix} file for {family}")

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

        if model == "seedream-5.5":
            params = {"prompt": shot.compiled_prompt, "aspect_ratio": shot.aspect_ratio}
            if frames or refs["audio"] or refs["video"] or len(assets) > 10:
                raise InvalidParamError("Seedream accepts up to ten image references only")
            params["output_format"] = "png"
            if shot.resolution.upper() in ("1K", "1.5K", "2K"):
                params["size"] = shot.resolution.upper()
            elif shot.raw_shot.get("resolution"):
                raise InvalidParamError("Seedream size must be 1K, 1.5K or 2K")
            if assets:
                params["image_urls"] = refs["image"]
            return {"model": model, "input": params}

        return self._video_payload(shot, family, mode if separator else None, frames, refs)

    def _video_payload(self, shot: NormalizedShot, family: str, mode: str | None, frames: dict, refs: dict) -> dict:
        has_refs = any(refs.values())
        expected = "reference-to-video" if has_refs else "text-to-video"
        if frames:
            expected = "image-to-video"
        if frames and has_refs:
            if family == "minimax-h3-max":
                expected = "reference-to-video"
            elif family != "seedance-2.5":
                raise InvalidParamError("This model cannot combine frames and references")
        if family == "seedance-2.5" and mode == "image-to-video" and refs["image"] and not refs["video"]:
            expected = mode  # This ID also accepts image references without a first frame.
        if mode is not None and (family in _BARE_IDS or mode != expected):
            raise InvalidParamError("Selected HiAPI model mode does not match shot assets")
        model = family if family in _BARE_IDS else f"{family}/{expected}"
        spec = _MODE_RULES.get(model, VIDEO[family])
        params = self._video_params(shot, model, family, expected, spec)
        if frames:
            if "first_frame" not in frames and family != "minimax-h3-max":
                raise InvalidParamError("A last frame requires a first frame")
            if "last_frame" in frames and len(spec.frames) == 1:
                raise InvalidParamError("This model accepts one first frame only")
            if family == "minimax-h3-max-turbo" and len(frames["first_frame"]) > 50000:
                raise InvalidParamError("First frame URL exceeds 50000 characters")
            for role, field in zip(("first_frame", "last_frame"), spec.frames):
                if role in frames:
                    params[field] = [frames[role]] if field == "image_urls" else frames[role]
        if has_refs:
            if expected == "reference-to-video" and family in ("seedance-2.5", "seedance-2.6") and not refs["video"]:
                raise InvalidParamError("Seedance standard reference mode requires a video reference")
            if family in ("wan3.0-video", "wan3.0-video-prime", "minimax-h3", "minimax-h3-lite"):
                if not refs["image"] and not refs["video"]:
                    raise InvalidParamError("Pair reference audio with an image or video")
            # Each Wan reference video must be at least one second. The service measures the actual duration.
            if family == "wan3.0-video" and shot.duration + len(refs["video"]) > 30:
                raise InvalidParamError("Output and reference videos must fit within 30 seconds")
            prefix = "" if family in ("minimax-h3", "pixverse-v7", "kling-4.0-flash") else "reference_"
            for kind, limit in zip(("image", "video", "audio"), spec.refs):
                if len(refs[kind]) > limit:
                    raise InvalidParamError(f"{family} accepts up to {limit} {kind} references")
                if refs[kind]:
                    params[f"{prefix}{kind}_urls"] = refs[kind]
            if model == "minimax-h3-max/reference-to-video":
                params["prompt_expansion_mode"] = "balanced"
        return {"model": model, "input": params}

    @staticmethod
    def _video_params(shot: NormalizedShot, model: str, family: str, expected: str, spec: _Video) -> dict:
        minimum, maximum = spec.seconds
        duration = shot.duration
        auto = expected == "reference-to-video" and family.startswith("seedance-2.5") and duration == -1
        if not auto and not minimum <= duration <= maximum:
            raise InvalidParamError(f"Expected {minimum}–{maximum} seconds")
        if not family.startswith("minimax-h3-max"):
            if not float(duration).is_integer():
                raise InvalidParamError("Expected whole seconds")
            duration = int(duration)
        if family.startswith("veo-") and duration not in (4, 6, 8):
            raise InvalidParamError("Veo accepts 4, 6 or 8 seconds")
        resolution = next((r for r in spec.resolutions if r.lower() == shot.resolution.lower()), None)
        if not resolution:
            raise InvalidParamError(f"Expected resolution in {spec.resolutions}")
        params = {"duration": duration, "resolution": resolution}
        prompt = shot.compiled_prompt
        if spec.prompt_limit is not None and not prompt.strip():
            if model != "kling-4.0-flash/image-to-video":
                raise InvalidParamError("Missing video prompt")
        else:
            if spec.prompt_limit and len(prompt) > spec.prompt_limit:
                raise InvalidParamError(f"Prompt exceeds {spec.prompt_limit} characters")
            params["prompt"] = prompt
        if spec.audio:
            params[spec.audio] = shot.generate_audio
        if family.startswith("veo-") and shot.negative_prompt:
            params["negative_prompt"] = shot.negative_prompt

        ratios = spec.ratios
        if expected == "image-to-video":
            if family.startswith("seedance-"):
                params["aspect_ratio"] = "adaptive"
                ratios = ()
            elif family.startswith("minimax-h3") or family == "kling-4.0-flash":
                ratios = ()  # Frame controls determine the output shape.
            elif family.startswith("veo-"):
                ratios = spec.ratios + ("auto",)
        if ratios is None or ratios:
            if ratios and shot.aspect_ratio not in ratios:
                raise InvalidParamError(f"Expected aspect ratio in {ratios}")
            params["aspect_ratio"] = shot.aspect_ratio

        return params

    def build_request_preview(self, shot: NormalizedShot, assets: list[AssetRef]) -> dict:
        preview = {"method": "POST", "url": self.effective_base_url() + "/tasks",
                   "headers": {"Authorization": "Bearer $MUSE_HIAPI_API_KEY",
                               "Idempotency-Key": "<per-submission>", "Content-Type": "application/json"}}
        try:
            return {**preview, "payload": self._payload(shot, assets, preview=True)}
        except InvalidParamError as exc:
            return {**preview, "payload": {}, "error": str(exc)}

    def _request(self, path: str, body: bytes | None = None, **headers) -> dict:
        url = self.effective_base_url() + path
        self.assert_allowed_host(url)
        if not self.config.api_key:
            raise AuthError("Missing MUSE_HIAPI_API_KEY or MUSE_API_KEY")
        req = urllib.request.Request(url, data=body, headers=headers)
        req.add_header("User-Agent", "muse-video-skill-adapter/0.1.0")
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
