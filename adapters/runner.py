#!/usr/bin/env python3
"""
Muse Video Skill — adapters/runner.py
Optional, explicitly user-invoked execution runner for Phase 7.5 model_compilation.

Safety contract:
  - Defaults to --dry-run (0 network requests, 0 charges).
  - Requires explicit --execute to submit/poll/download videos.
  - Persists idempotent renders/render-manifest.json so --resume polls existing
    task_ids without ever double-submitting or double-billing.
  - Saves outputs strictly to renders/s<scene_id>/shot_p<panel_id>.mp4 and runs
    optional ffprobe verification if ffprobe is installed.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from http.client import HTTPException
from pathlib import Path
from typing import Any, Callable, Optional
from urllib.parse import urljoin, urlparse

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))
_SCRIPTS_DIR = _REPO_ROOT / "scripts"
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

import adapters.providers  # noqa: E402, F401 — triggers provider registration
from adapters.base import (  # noqa: E402
    AdapterConfig,
    AdapterError,
    AssetRef,
    BaseVideoAdapter,
    HostNotAllowedError,
    NormalizedShot,
    create_adapter,
    get_adapter_class,
    list_registered_adapters,
)
from export_handoff import (  # noqa: E402
    derive_shot_assets,
    get_registry,
    infer_base_root,
    infer_output_root,
    infer_prompt_mode,
    infer_shot_intent,
    resolve_output_dir,
    shot_output_filename,
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_normalized_shots(
    state: dict[str, Any],
    input_path: Path,
    skill_root: Path,
    project_root: Optional[Path] = None,
    shot_filter: Optional[set[str]] = None,
) -> tuple[list[tuple[NormalizedShot, list[AssetRef]]], Path]:
    mc = state.get("model_compilation") or {}
    shots = mc.get("shots") or []
    registry = get_registry(state)
    base_root = infer_base_root(state, input_path, skill_root, project_root)
    input_dir = input_path.resolve().parent
    output_root = infer_output_root(state, input_path, base_root)

    project = state.get("project") or {}
    aspect_ratio = str(project.get("aspect_ratio") or "16:9")
    audio_route = str((state.get("audio_gen") or {}).get("route") or "")
    target_model = str(mc.get("target_model") or (mc.get("_meta") or {}).get("target_model") or "")

    items: list[tuple[NormalizedShot, list[AssetRef]]] = []
    for idx, s in enumerate(shots, 1):
        if not isinstance(s, dict):
            continue
        sid = str(s.get("shot_id") or f"S{idx:02d}")
        if shot_filter and sid not in shot_filter:
            continue

        raw_assets = derive_shot_assets(s, registry, base_root, input_dir, skill_root)
        assets = [
            AssetRef(
                registry_key=str(a.get("registry_key") or ""),
                role=str(a.get("role") or "reference_image"),
                local_path=str(a.get("local_path") or ""),
                abs_path=str(a.get("abs_path") or ""),
                exists=bool(a.get("exists")),
                remote_url=str(
                    (a.get("remote_refs") or {}).get("public_url")
                    or (a.get("remote_refs") or {}).get("oss_url")
                    or ""
                ),
                remote_asset_id=str(
                    (a.get("remote_refs") or {}).get("sand_asset_id")
                    or (a.get("remote_refs") or {}).get("volcengine_file_id")
                    or (a.get("file_id") if str(a.get("file_id") or "").upper() != "PENDING" else "")
                    or ""
                ),
                weight_hint=a.get("weight_hint"),
                model_slot=str(a.get("model_slot") or ""),
            )
            for a in raw_assets
        ]

        intent = infer_shot_intent(s, raw_assets)
        pmode = infer_prompt_mode(s, intent)
        fn = shot_output_filename(s, idx)
        exec_obj = s.get("execution") if isinstance(s.get("execution"), dict) else {}
        sc_id = int(s.get("scene_id") or 1)
        if exec_obj.get("output_dir"):
            out_dir = resolve_output_dir(str(exec_obj["output_dir"]), base_root, input_path)
        else:
            out_dir = (output_root / f"s{sc_id}").resolve()

        norm = NormalizedShot(
            shot_id=sid,
            scene_id=sc_id,
            panel_id=s.get("panel_id"),
            target_model=target_model,
            sub_model=str(s.get("sub_model") or ""),
            compiled_prompt=str(s.get("compiled_prompt") or "").strip(),
            negative_prompt=str(s.get("negative_prompt") or "").strip(),
            duration=float(s.get("duration") or 5),
            resolution=str(s.get("resolution") or "1080p"),
            aspect_ratio=aspect_ratio,
            shot_intent=intent,
            prompt_mode=pmode,
            generate_audio=(audio_route == "native"),
            camera_control=s.get("camera_control") if isinstance(s.get("camera_control"), dict) else None,
            output_filename=fn,
            output_dir=out_dir,
            output_path=out_dir / fn,
            raw_shot=s,
        )
        items.append((norm, assets))
    return items, output_root


def load_manifest(manifest_path: Path) -> dict[str, Any]:
    if manifest_path.exists():
        try:
            return json.loads(manifest_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return {"schema_version": "1.0", "updated_at": _utc_now(), "shots": {}}


def save_manifest(manifest_path: Path, manifest: dict[str, Any]) -> None:
    manifest["updated_at"] = _utc_now()
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")


def probe_video_ffprobe(video_path: Path) -> Optional[dict[str, Any]]:
    ffprobe_bin = shutil.which("ffprobe")
    if not ffprobe_bin or not video_path.exists():
        return None
    cmd = [
        ffprobe_bin,
        "-v", "error",
        "-show_entries", "format=duration,size,bit_rate",
        "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
        "-of", "json",
        str(video_path),
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=20, check=False)
        if proc.returncode != 0 or not proc.stdout.strip():
            return None
        parsed = json.loads(proc.stdout)
        fmt = parsed.get("format") or {}
        streams = parsed.get("streams") or []
        v_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
        a_stream = next((s for s in streams if s.get("codec_type") == "audio"), {})
        return {
            "duration_s": float(fmt["duration"]) if fmt.get("duration") else None,
            "size_bytes": int(fmt["size"]) if fmt.get("size") else video_path.stat().st_size,
            "bit_rate": int(fmt["bit_rate"]) if fmt.get("bit_rate") else None,
            "width": v_stream.get("width"),
            "height": v_stream.get("height"),
            "video_codec": v_stream.get("codec_name"),
            "fps": v_stream.get("r_frame_rate"),
            "audio_codec": a_stream.get("codec_name"),
            "audio_sample_rate": a_stream.get("sample_rate"),
        }
    except Exception:
        return None


class _SafeDownloadRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Validate every redirect hop against the provider allowlist and block HTTPS downgrades."""

    def __init__(self, *, validate_url: Optional[Callable[[str], None]] = None, max_redirects: int = 5):
        self._validate_url = validate_url
        self._max_redirects = max_redirects
        self._hops = 0

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self._hops += 1
        if self._hops > self._max_redirects:
            raise AdapterError(
                f"Download exceeded maximum redirects ({self._max_redirects})",
                error_code="TOO_MANY_REDIRECTS",
            )
        target = urljoin(req.full_url, newurl)
        src_scheme = urlparse(req.full_url).scheme.lower()
        dst_scheme = urlparse(target).scheme.lower()
        if src_scheme == "https" and dst_scheme != "https":
            raise HostNotAllowedError(f"Refusing HTTPS downgrade redirect to {target!r}")
        if self._validate_url is not None:
            self._validate_url(target)
        redirected = super().redirect_request(req, fp, code, msg, headers, target)
        if redirected is not None:
            redirected.remove_header("Authorization")
        return redirected


def download_video(
    video_url: str,
    dest_path: Path,
    *,
    validate_url: Optional[Callable[[str], None]] = None,
    max_redirects: int = 5,
) -> dict[str, Any]:
    if validate_url is not None:
        validate_url(video_url)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = dest_path.with_suffix(dest_path.suffix + ".part")
    req = urllib.request.Request(video_url, headers={"User-Agent": "muse-video-skill-adapter/0.1.0"})

    # Respect unittest mocks on urllib.request.urlopen while using a strict redirect-checked opener in live runs.
    urlopen_fn = urllib.request.urlopen
    if getattr(urlopen_fn, "__module__", "") == "urllib.request":
        opener = urllib.request.build_opener(
            _SafeDownloadRedirectHandler(validate_url=validate_url, max_redirects=max_redirects)
        )
        open_ctx = opener.open(req, timeout=180)
    else:
        open_ctx = urlopen_fn(req, timeout=180)

    try:
        with open_ctx as resp, open(tmp_path, "wb") as out_f:
            shutil.copyfileobj(resp, out_f)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise

    size = tmp_path.stat().st_size
    if size < 1024:
        tmp_path.unlink(missing_ok=True)
        raise AdapterError(
            f"Downloaded media file is suspiciously small ({size} bytes)",
            error_code="DOWNLOAD_FAILED",
        )
    with open(tmp_path, "rb") as f:
        header = f.read(32)
    container_ok = b"ftyp" in header
    tmp_path.replace(dest_path)
    meta = probe_video_ffprobe(dest_path) or {"size_bytes": size}
    meta["mp4_ftyp_ok"] = container_ok
    return meta


def _resolve_expected_model(adapter: BaseVideoAdapter, shot: NormalizedShot, assets: list[AssetRef]) -> str:
    try:
        preview = adapter.build_request_preview(shot, assets)
        payload = preview.get("payload") if isinstance(preview, dict) else None
        if isinstance(payload, dict) and payload.get("model"):
            return str(payload["model"])
    except Exception:
        pass
    return adapter.map_model(shot.target_model, shot.sub_model)


def _check_resume_mismatch(
    existing: dict[str, Any],
    adapter: BaseVideoAdapter,
    shot: NormalizedShot,
    resolved_model: str,
) -> Optional[str]:
    prev_provider = existing.get("provider")
    if prev_provider and prev_provider != adapter.provider_id:
        return f"Manifest provider {prev_provider!r} does not match current provider {adapter.provider_id!r}"
    prev_model = existing.get("remote_model")
    if prev_model and prev_model != resolved_model:
        return f"Manifest model {prev_model!r} does not match current model {resolved_model!r}"
    prev_out = existing.get("output_path")
    if prev_out:
        try:
            if Path(prev_out).resolve() != shot.output_path.resolve():
                return f"Manifest output_path {prev_out!r} does not match current output_path {str(shot.output_path.resolve())!r}"
        except OSError:
            if str(prev_out) != str(shot.output_path):
                return f"Manifest output_path {prev_out!r} does not match current output_path {str(shot.output_path)!r}"
    return None


def _is_resumable_task(existing: dict[str, Any]) -> bool:
    if not existing.get("task_id"):
        return False
    remote_status = existing.get("status")
    local_state = existing.get("local_state")
    if local_state in ("poll_timeout", "poll_error", "download_failed"):
        return True
    if remote_status in ("queued", "running", "succeeded"):
        return True
    # Backward compatibility with older manifests where local timeouts overwrote status="failed"
    if remote_status == "failed" and existing.get("error_code") in ("POLL_TIMEOUT", "DOWNLOAD_FAILED"):
        return True
    return False


def call_with_retry(fn, *, max_retries: int, base_delay: float = 2.0):
    attempt = 0
    while True:
        try:
            return fn()
        except AdapterError as exc:
            if not exc.retryable or attempt >= max_retries:
                raise
            attempt += 1
            delay = min(30.0, base_delay * (2 ** (attempt - 1))) + random.uniform(0, 0.5)
            print(f"  ⏳ Retryable error ({exc.error_code}), retrying {attempt}/{max_retries} in {delay:.1f}s...", file=sys.stderr)
            time.sleep(delay)


def run_shots(
    adapter: BaseVideoAdapter,
    items: list[tuple[NormalizedShot, list[AssetRef]]],
    output_root: Path,
    *,
    execute: bool,
    resume: bool,
    sleep_fn=time.sleep,
    downloader=download_video,
) -> dict[str, Any]:
    manifest_path = output_root / "render-manifest.json"
    manifest = load_manifest(manifest_path) if (execute or resume) else {"schema_version": "1.0", "shots": {}}
    report: dict[str, Any] = {
        "mode": "execute" if execute else "dry-run",
        "provider": adapter.provider_id,
        "manifest_path": str(manifest_path),
        "shots": [],
        "succeeded": 0,
        "failed": 0,
        "skipped": 0,
    }

    for shot, assets in items:
        existing = manifest.get("shots", {}).get(shot.shot_id) if resume else None

        if not execute:
            preview = adapter.build_request_preview(shot, assets)
            missing_assets = [a.registry_key for a in assets if not a.exists and not a.remote_url]
            report["shots"].append({
                "shot_id": shot.shot_id,
                "remote_model": adapter.map_model(shot.target_model, shot.sub_model),
                "output_path": str(shot.output_path),
                "missing_assets": missing_assets,
                "preview": preview,
            })
            continue

        resolved_model = _resolve_expected_model(adapter, shot, assets)
        if existing:
            mismatch = _check_resume_mismatch(existing, adapter, shot, resolved_model)
            if mismatch:
                # Preserve existing manifest entry and output file untouched on mismatch.
                report["failed"] += 1
                report["shots"].append({
                    "shot_id": shot.shot_id,
                    "task_id": str(existing.get("task_id") or ""),
                    "status": "failed",
                    "error_code": "RESUME_MISMATCH",
                    "error_message": mismatch,
                })
                continue

        if (
            existing
            and existing.get("status") == "succeeded"
            and existing.get("local_state", "downloaded") != "download_failed"
            and shot.output_path.exists()
        ):
            report["skipped"] += 1
            report["shots"].append({"shot_id": shot.shot_id, "status": "skipped_existing", "output_path": str(shot.output_path)})
            continue

        task_id = ""
        remote_model = resolved_model
        try:
            # Idempotent resume: if a non-terminal or locally-failed task_id exists, NEVER re-submit!
            if existing and _is_resumable_task(existing):
                task_id = str(existing["task_id"])
                remote_model = str(existing.get("remote_model") or resolved_model)
                print(f"🔄 {shot.shot_id}: resuming existing task_id={task_id} (no re-submission)", file=sys.stderr)
            else:
                prepared_assets = [adapter.upload_asset(a) for a in assets]
                receipt = call_with_retry(
                    lambda: adapter.submit_shot(shot, prepared_assets),
                    max_retries=adapter.config.max_retries,
                )
                task_id = receipt.task_id
                remote_model = receipt.remote_model
                manifest["shots"][shot.shot_id] = {
                    "shot_id": shot.shot_id,
                    "provider": adapter.provider_id,
                    "remote_model": remote_model,
                    "task_id": task_id,
                    "status": "queued",
                    "local_state": "submitted",
                    "submitted_at": _utc_now(),
                    "output_path": str(shot.output_path.resolve()),
                }
                save_manifest(manifest_path, manifest)

            entry = manifest["shots"][shot.shot_id]
            # Poll until terminal remote state or local timeout
            deadline = time.monotonic() + adapter.config.timeout_s
            interval = max(1.0, float(adapter.config.poll_interval_s))
            while True:
                try:
                    status = call_with_retry(
                        lambda: adapter.poll_task(task_id),
                        max_retries=adapter.config.max_retries,
                    )
                except AdapterError as poll_exc:
                    # Keep authoritative remote status (queued/running) so --resume polls without double-billing.
                    entry["local_state"] = "poll_error"
                    entry["error_code"] = poll_exc.error_code
                    entry["error_message"] = adapter.redact_secret(str(poll_exc))
                    save_manifest(manifest_path, manifest)
                    report["failed"] += 1
                    report["shots"].append({
                        "shot_id": shot.shot_id,
                        "task_id": task_id,
                        "status": "failed",
                        "error_code": poll_exc.error_code,
                        "error_message": adapter.redact_secret(str(poll_exc)),
                    })
                    break

                entry["status"] = status.status
                entry["last_polled_at"] = _utc_now()
                if status.cost_reported is not None:
                    entry["cost_reported"] = status.cost_reported

                if status.status == "succeeded":
                    if not status.video_url:
                        entry["local_state"] = "download_failed"
                        entry["error_code"] = "DOWNLOAD_FAILED"
                        entry["error_message"] = f"Task {task_id} succeeded but returned no video_url"
                        save_manifest(manifest_path, manifest)
                        report["failed"] += 1
                        report["shots"].append({
                            "shot_id": shot.shot_id,
                            "task_id": task_id,
                            "status": "failed",
                            "error_code": "DOWNLOAD_FAILED",
                            "error_message": entry["error_message"],
                        })
                        break

                    entry["video_url"] = status.video_url
                    save_manifest(manifest_path, manifest)
                    try:
                        if downloader is download_video:
                            dl_meta = download_video(
                                status.video_url,
                                shot.output_path,
                                validate_url=adapter.assert_allowed_host,
                            )
                        else:
                            dl_meta = downloader(status.video_url, shot.output_path)
                    except (AdapterError, OSError, urllib.error.URLError, HTTPException) as dl_exc:
                        # Preserve remote status="succeeded" so --resume retries download without re-submitting!
                        err_code = getattr(dl_exc, "error_code", "DOWNLOAD_FAILED")
                        err_msg = adapter.redact_secret(str(dl_exc))
                        entry["local_state"] = "download_failed"
                        entry["error_code"] = err_code
                        entry["error_message"] = err_msg
                        save_manifest(manifest_path, manifest)
                        report["failed"] += 1
                        report["shots"].append({
                            "shot_id": shot.shot_id,
                            "task_id": task_id,
                            "status": "failed",
                            "error_code": err_code,
                            "error_message": err_msg,
                        })
                        break

                    entry["local_state"] = "downloaded"
                    entry["ffprobe"] = dl_meta
                    entry["completed_at"] = _utc_now()
                    entry.pop("error_code", None)
                    entry.pop("error_message", None)
                    save_manifest(manifest_path, manifest)
                    report["succeeded"] += 1
                    report["shots"].append({
                        "shot_id": shot.shot_id,
                        "task_id": task_id,
                        "status": "succeeded",
                        "output_path": str(shot.output_path),
                        "ffprobe": dl_meta,
                    })
                    break

                if status.status in ("failed", "canceled"):
                    entry["local_state"] = "remote_failed"
                    entry["error_code"] = status.error_code
                    entry["error_message"] = adapter.redact_secret(status.error_message)
                    save_manifest(manifest_path, manifest)
                    report["failed"] += 1
                    report["shots"].append({
                        "shot_id": shot.shot_id,
                        "task_id": task_id,
                        "status": status.status,
                        "error_code": status.error_code,
                        "error_message": adapter.redact_secret(status.error_message),
                    })
                    break

                entry["local_state"] = "polling"
                save_manifest(manifest_path, manifest)
                if time.monotonic() >= deadline:
                    # Keep remote status (queued/running) intact so --resume polls the existing task_id!
                    err_msg = (
                        f"Polling timed out after {adapter.config.timeout_s}s for task_id={task_id} "
                        f"(remote task may still be running; re-run with --resume to poll without resubmitting)"
                    )
                    entry["local_state"] = "poll_timeout"
                    entry["error_code"] = "POLL_TIMEOUT"
                    entry["error_message"] = err_msg
                    save_manifest(manifest_path, manifest)
                    report["failed"] += 1
                    report["shots"].append({
                        "shot_id": shot.shot_id,
                        "task_id": task_id,
                        "status": "failed",
                        "error_code": "POLL_TIMEOUT",
                        "error_message": err_msg,
                    })
                    break
                sleep_fn(interval)
                interval = min(20.0, interval * 1.3)

        except AdapterError as exc:
            entry = manifest["shots"].setdefault(shot.shot_id, {"shot_id": shot.shot_id, "provider": adapter.provider_id})
            if task_id:
                entry["task_id"] = task_id
                entry["local_state"] = "poll_error"
            else:
                entry["status"] = "failed"
                entry["local_state"] = "submit_failed"
            entry["error_code"] = exc.error_code
            entry["error_message"] = adapter.redact_secret(str(exc))
            save_manifest(manifest_path, manifest)
            report["failed"] += 1
            report["shots"].append({
                "shot_id": shot.shot_id,
                "task_id": task_id,
                "status": "failed",
                "error_code": exc.error_code,
                "error_message": adapter.redact_secret(str(exc)),
            })

    return report


def build_config_from_env(provider_id: str, args: argparse.Namespace) -> AdapterConfig:
    cls = get_adapter_class(provider_id)
    api_key = os.environ.get(cls.env_api_key, "") or os.environ.get("MUSE_API_KEY", "")
    base_url = (
        args.base_url
        or os.environ.get(cls.env_base_url, "")
        or os.environ.get("MUSE_BASE_URL", "")
        or cls.default_base_url
    )
    mcp_url = os.environ.get(cls.env_mcp_url, "") or os.environ.get("MUSE_MCP_URL", "")
    model_override = args.model_override or os.environ.get("MUSE_MODEL_OVERRIDE", "")
    return AdapterConfig(
        provider_id=provider_id,
        api_key=api_key,
        base_url=base_url,
        mcp_url=mcp_url,
        model_override=model_override,
        timeout_s=int(args.timeout or os.environ.get("MUSE_TIMEOUT_S", "600")),
        poll_interval_s=float(args.poll_interval or os.environ.get("MUSE_POLL_INTERVAL_S", "5")),
        max_retries=int(args.max_retries if args.max_retries is not None else os.environ.get("MUSE_MAX_RETRIES", "2")),
        inline_base64=bool(args.inline_base64),
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Muse Video Skill — Optional Phase 7.5 execution runner (defaults to --dry-run)"
    )
    parser.add_argument("--list-providers", action="store_true", help="List registered execution adapters and exit")
    parser.add_argument("--input", "-i", type=str, help="Path to Project State JSON")
    parser.add_argument("--provider", "-p", type=str, default=os.environ.get("MUSE_PROVIDER", "custom-openai"))
    parser.add_argument("--shots", type=str, default="", help="Comma-separated shot IDs to process (e.g. S01,S02)")
    parser.add_argument("--dry-run", action="store_true", help="Validate & preview payloads without network requests (default)")
    parser.add_argument("--execute", action="store_true", help="Explicitly submit tasks, poll, and download MP4s (incurs API cost)")
    parser.add_argument("--resume", action="store_true", help="Resume from renders/render-manifest.json without double-submitting")
    parser.add_argument("--base-url", type=str, default="", help="Override gateway base URL")
    parser.add_argument("--model-override", type=str, default="", help="Override target model ID for all shots")
    parser.add_argument("--inline-base64", action="store_true", help="Encode local reference images as Base64 data URIs")
    parser.add_argument("--project-root", type=str, default="", help="Override local project root for asset resolution")
    parser.add_argument("--timeout", type=int, default=0, help="Per-shot polling timeout in seconds (default 600)")
    parser.add_argument("--poll-interval", type=float, default=0.0, help="Initial polling interval in seconds (default 5)")
    parser.add_argument("--max-retries", type=int, default=None, help="Max retries for transient errors (default 2)")
    parser.add_argument("--emit-mcp", action="store_true", help="Print Remote MCP config snippet if supported and exit")
    parser.add_argument("--json", action="store_true", help="Print structured JSON report")
    args = parser.parse_args()

    if args.list_providers:
        for pid in list_registered_adapters():
            cls = get_adapter_class(pid)
            print(f"{pid}\t{cls.display_name}\t{cls.category}")
        return

    if not args.input:
        parser.error("--input is required unless --list-providers is set")

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"FATAL: Input not found: {input_path}", file=sys.stderr)
        sys.exit(2)

    state = json.loads(input_path.read_text(encoding="utf-8"))
    cfg = build_config_from_env(args.provider, args)
    adapter = create_adapter(args.provider, cfg)

    if args.emit_mcp:
        snippet = adapter.build_mcp_snippet(state)
        if not snippet:
            print(f"Provider '{args.provider}' does not declare a Remote MCP snippet.", file=sys.stderr)
            sys.exit(1)
        print(json.dumps(snippet, ensure_ascii=False, indent=2))
        return

    # Enforce safety: dry-run is default unless --execute is passed
    execute = bool(args.execute) and not bool(args.dry_run)
    issues = adapter.validate_config(require_api_key=execute)
    if issues and execute:
        print("❌ Config validation failed before execution:", file=sys.stderr)
        for iss in issues:
            print(f"  - {iss}", file=sys.stderr)
        sys.exit(1)

    shot_filter = {s.strip() for s in args.shots.split(",") if s.strip()} if args.shots else None
    pr = Path(args.project_root) if args.project_root else None
    items, output_root = load_normalized_shots(state, input_path, _REPO_ROOT, pr, shot_filter)
    if not items:
        print("FATAL: No matching compiled shots found in model_compilation.shots.", file=sys.stderr)
        sys.exit(1)

    report = run_shots(adapter, items, output_root, execute=execute, resume=bool(args.resume))
    if issues and not execute:
        report["config_warnings"] = issues

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        mode_tag = "DRY-RUN（0 网络请求 / 0 费用）" if not execute else "EXECUTE"
        print(f"=== Muse Adapter Runner [{mode_tag}] · provider={adapter.provider_id} ===")
        print(f"Shots matched: {len(items)} | Manifest: {report['manifest_path']}")
        for warn in report.get("config_warnings") or []:
            print(f"  ⚠  {warn}")
        for s in report["shots"]:
            if not execute:
                miss = f" ⚠️ missing={s['missing_assets']}" if s["missing_assets"] else ""
                print(f"  • {s['shot_id']} → model={s['remote_model']} → {s['output_path']}{miss}")
            else:
                print(f"  • {s['shot_id']} → {s['status']} (task_id={s.get('task_id', '—')})")

    sys.exit(0 if report["failed"] == 0 else 1)


if __name__ == "__main__":
    main()
