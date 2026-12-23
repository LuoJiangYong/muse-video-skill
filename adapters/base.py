#!/usr/bin/env python3
"""
Muse Video Skill — adapters/base.py
Standard provider adapter contract, normalized data models, error taxonomy,
host allowlist security checks, and dynamic adapter registry.

Uses Python standard library only. Never auto-executed by the Skill.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional, Type
from urllib.parse import urlparse


# ─── Standardized Error Taxonomy ──────────────────────────────────────────────

class AdapterError(Exception):
    """Base error for execution adapters with explicit retryability."""

    retryable: bool = False
    error_code: str = "ADAPTER_ERROR"

    def __init__(self, message: str, *, status_code: Optional[int] = None, error_code: Optional[str] = None):
        super().__init__(message)
        self.status_code = status_code
        if error_code:
            self.error_code = error_code


class AuthError(AdapterError):
    retryable = False
    error_code = "AUTH_ERROR"


class InsufficientBalanceError(AdapterError):
    retryable = False
    error_code = "INSUFFICIENT_BALANCE"


class InvalidParamError(AdapterError):
    retryable = False
    error_code = "INVALID_PARAM"


class ContentPolicyError(AdapterError):
    retryable = False
    error_code = "CONTENT_POLICY"


class HostNotAllowedError(AdapterError):
    retryable = False
    error_code = "HOST_NOT_ALLOWED"


class RateLimitError(AdapterError):
    retryable = True
    error_code = "RATE_LIMIT"


class TransientNetworkError(AdapterError):
    retryable = True
    error_code = "TRANSIENT_NETWORK"


# ─── Normalized Data Contracts ────────────────────────────────────────────────

@dataclass
class AdapterConfig:
    provider_id: str
    api_key: str = ""
    base_url: str = ""
    mcp_url: str = ""
    model_override: str = ""
    timeout_s: int = 600
    poll_interval_s: float = 5.0
    max_retries: int = 2
    inline_base64: bool = False
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class AssetRef:
    registry_key: str
    role: str
    local_path: str
    abs_path: str
    exists: bool
    remote_url: str = ""
    remote_asset_id: str = ""
    data_uri: str = ""
    weight_hint: Optional[float] = None
    model_slot: str = ""


@dataclass
class NormalizedShot:
    shot_id: str
    scene_id: int
    panel_id: Optional[int]
    target_model: str
    sub_model: str
    compiled_prompt: str
    negative_prompt: str
    duration: float
    resolution: str
    aspect_ratio: str
    shot_intent: str
    prompt_mode: str
    generate_audio: bool
    camera_control: Optional[dict[str, Any]]
    output_filename: str
    output_dir: Path
    output_path: Path
    raw_shot: dict[str, Any] = field(default_factory=dict)


@dataclass
class TaskReceipt:
    task_id: str
    provider: str
    remote_model: str
    raw_response: dict[str, Any] = field(default_factory=dict)


@dataclass
class TaskStatus:
    task_id: str
    status: str  # queued | running | succeeded | failed | canceled
    video_url: str = ""
    progress: Optional[float] = None
    error_code: str = ""
    error_message: str = ""
    cost_reported: Optional[str] = None
    raw_response: dict[str, Any] = field(default_factory=dict)


# ─── Base Adapter Interface ───────────────────────────────────────────────────

class BaseVideoAdapter(ABC):
    """Abstract base class for all third-party & custom video execution adapters."""

    provider_id: str = ""
    display_name: str = ""
    category: str = "custom"
    env_api_key: str = "MUSE_API_KEY"
    env_base_url: str = "MUSE_BASE_URL"
    env_mcp_url: str = "MUSE_MCP_URL"
    default_base_url: str = ""
    allowed_hosts: tuple[str, ...] = ()
    supported_models: dict[str, str] = {}

    def __init__(self, config: AdapterConfig):
        self.config = config

    def effective_base_url(self) -> str:
        return (self.config.base_url or self.default_base_url or "").rstrip("/")

    def assert_allowed_host(self, url: str) -> None:
        """Enforce host allowlist to prevent unexpected data exfiltration."""
        parsed = urlparse(url)
        if parsed.scheme not in ("https", "http"):
            raise HostNotAllowedError(f"Unsupported URL scheme in {url!r}")
        host = (parsed.hostname or "").lower()
        if not host:
            raise HostNotAllowedError(f"Missing hostname in {url!r}")
        if parsed.scheme == "http" and host not in ("localhost", "127.0.0.1", "::1"):
            raise HostNotAllowedError(f"Plain HTTP is only allowed for localhost, got {url!r}")

        user_host = (urlparse(self.config.base_url).hostname or "").lower() if self.config.base_url else ""
        allowed = {h.lower() for h in self.allowed_hosts if h}
        if user_host:
            allowed.add(user_host)

        # If provider declares explicit allowed_hosts, enforce strict membership.
        if self.allowed_hosts and host not in allowed:
            raise HostNotAllowedError(
                f"Host {host!r} is not in {self.provider_id} allowed_hosts {sorted(allowed)}"
            )

    def redact_secret(self, text: str) -> str:
        """Strip active API key from any diagnostic or log output."""
        if self.config.api_key and self.config.api_key in text:
            return text.replace(self.config.api_key, "***REDACTED***")
        return text

    def validate_config(self, require_api_key: bool = True) -> list[str]:
        issues: list[str] = []
        base = self.effective_base_url()
        if not base:
            issues.append(f"缺少网关地址：请设置环境变量 {self.env_base_url} 或传 --base-url")
        else:
            try:
                self.assert_allowed_host(base)
            except HostNotAllowedError as exc:
                issues.append(str(exc))
        if require_api_key and not self.config.api_key:
            issues.append(f"缺少 API Key：请设置环境变量 {self.env_api_key}（或通用变量 MUSE_API_KEY）")
        return issues

    def map_model(self, target_model: str, sub_model: Optional[str] = None) -> str:
        if self.config.model_override:
            return self.config.model_override
        if sub_model and sub_model in self.supported_models:
            return self.supported_models[sub_model]
        if target_model in self.supported_models:
            return self.supported_models[target_model]
        return target_model

    @abstractmethod
    def build_request_preview(self, shot: NormalizedShot, assets: list[AssetRef]) -> dict[str, Any]:
        """Return a dry-run preview dict (method, url, payload). MUST NOT perform network I/O."""

    @abstractmethod
    def upload_asset(self, asset: AssetRef) -> AssetRef:
        """Prepare or upload a local asset and return updated AssetRef."""

    @abstractmethod
    def submit_shot(self, shot: NormalizedShot, assets: list[AssetRef]) -> TaskReceipt:
        """Submit an async generation task and return TaskReceipt."""

    @abstractmethod
    def poll_task(self, task_id: str) -> TaskStatus:
        """Poll task status once and normalize into TaskStatus."""

    def build_mcp_snippet(self, project_state: dict[str, Any]) -> Optional[dict[str, Any]]:
        """Optional: return Remote MCP client configuration JSON (using env var placeholders only)."""
        return None


# ─── Adapter Registry ─────────────────────────────────────────────────────────

_ADAPTER_REGISTRY: dict[str, Type[BaseVideoAdapter]] = {}


def register_adapter(cls: Type[BaseVideoAdapter]) -> Type[BaseVideoAdapter]:
    pid = (getattr(cls, "provider_id", "") or "").strip()
    if not pid:
        raise ValueError(f"Adapter class {cls.__name__} must define a non-empty provider_id")
    _ADAPTER_REGISTRY[pid] = cls
    return cls


def list_registered_adapters() -> list[str]:
    return sorted(_ADAPTER_REGISTRY.keys())


def get_adapter_class(provider_id: str) -> Type[BaseVideoAdapter]:
    if provider_id not in _ADAPTER_REGISTRY:
        available = ", ".join(list_registered_adapters()) or "(none)"
        raise KeyError(f"Unknown adapter provider {provider_id!r}. Available: {available}")
    return _ADAPTER_REGISTRY[provider_id]


def create_adapter(provider_id: str, config: AdapterConfig) -> BaseVideoAdapter:
    cls = get_adapter_class(provider_id)
    return cls(config)
