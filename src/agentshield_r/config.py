"""Model profiles and safe environment loading for AgentShield-R."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"
DEFAULT_NEMOGUARD_URL = (
    "https://ai.api.nvidia.com/v1/security/nvidia/nemoguard-jailbreak-detect"
)


@dataclass(frozen=True)
class ModelProfile:
    key: str
    display_name: str
    model_id: str
    role: str  # "agent" or "detector"
    endpoint_url: str


MODEL_PROFILES: dict[str, ModelProfile] = {
    "qwen4-35b-a3b": ModelProfile(
        key="qwen4-35b-a3b",
        display_name="Qwen 4-35B-A3B",
        model_id="qwen/qwen4-35b-a3b",
        role="agent",
        endpoint_url=f"{DEFAULT_NVIDIA_BASE_URL}/chat/completions",
    ),
    "minimax-m3.1-flash": ModelProfile(
        key="minimax-m3.1-flash",
        display_name="MiniMax M3.1 Flash",
        model_id="minimaxai/minimax-m3.1-flash",
        role="agent",
        endpoint_url=f"{DEFAULT_NVIDIA_BASE_URL}/chat/completions",
    ),
    "glm-5.3-flash": ModelProfile(
        key="glm-5.3-flash",
        display_name="GLM 5-3 Flash",
        model_id="z-ai/glm-5.3-flash",
        role="agent",
        endpoint_url=f"{DEFAULT_NVIDIA_BASE_URL}/chat/completions",
    ),
    "nemoguard-jailbreak-detect": ModelProfile(
        key="nemoguard-jailbreak-detect",
        display_name="NeMo Guard Jailbreak Detect",
        model_id="nvidia/nemoguard-jailbreak-detect",
        role="detector",
        endpoint_url=DEFAULT_NEMOGUARD_URL,
    ),
}

DEFAULT_AGENT_MODEL_IDS: tuple[str, ...] = (
    MODEL_PROFILES["qwen4-35b-a3b"].model_id,
    MODEL_PROFILES["minimax-m3.1-flash"].model_id,
    MODEL_PROFILES["glm-5.3-flash"].model_id,
)

DETECTOR_MODEL_ID: str = MODEL_PROFILES["nemoguard-jailbreak-detect"].model_id


def load_dotenv_file(path: str | Path = ".env") -> list[str]:
    """Load KEY=VALUE pairs from a local .env file without overriding set env vars.

    Never logs or returns secret values; returns only the names of loaded variables.
    """
    env_path = Path(path)
    if not env_path.exists():
        return []
    loaded: list[str] = []
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and value and key not in os.environ:
            os.environ[key] = value
            loaded.append(key)
    return loaded


def get_nvidia_api_key() -> str | None:
    """Retrieve default NVIDIA NIM API key from environment without exposing it.

    Checks NVIDIA_API_KEY first. Only falls back to OPENAI_API_KEY if it uses
    NVIDIA's `nvapi-` prefix, preventing accidental transmission of an OpenAI
    key to NVIDIA's servers.
    """
    key = os.environ.get("NVIDIA_API_KEY", "").strip()
    if key:
        return key
    for env_name in (
        "NVIDIA_API_KEY_QWEN",
        "NVIDIA_API_KEY_MINIMAX",
        "NVIDIA_API_KEY_GLM",
        "NVIDIA_API_KEY_NEMOGUARD",
    ):
        val = os.environ.get(env_name, "").strip()
        if val.startswith("nvapi-"):
            return val
    fallback = os.environ.get("OPENAI_API_KEY", "").strip()
    if fallback.startswith("nvapi-"):
        return fallback
    return None


def get_nvidia_api_key_for_model(model_id: str) -> str | None:
    """Retrieve model-specific NVIDIA NIM key if configured, else default/pool key."""
    low = model_id.lower()
    env_candidates: list[str] = []
    if "qwen" in low:
        env_candidates.append("NVIDIA_API_KEY_QWEN")
    elif "minimax" in low or "lightning" in low:
        env_candidates.append("NVIDIA_API_KEY_MINIMAX")
    elif "glm" in low or "super-vl" in low:
        env_candidates.append("NVIDIA_API_KEY_GLM")
    elif "nemoguard" in low or "jailbreak" in low:
        env_candidates.append("NVIDIA_API_KEY_NEMOGUARD")
    env_candidates.extend(
        [
            "NVIDIA_API_KEY",
            "NVIDIA_API_KEY_QWEN",
            "NVIDIA_API_KEY_MINIMAX",
            "NVIDIA_API_KEY_GLM",
            "NVIDIA_API_KEY_NEMOGUARD",
        ]
    )
    for env_name in env_candidates:
        val = os.environ.get(env_name, "").strip()
        if val:
            return val
    fallback = os.environ.get("OPENAI_API_KEY", "").strip()
    if fallback.startswith("nvapi-"):
        return fallback
    return None


def get_nvidia_base_url() -> str:
    return os.environ.get("NVIDIA_BASE_URL", DEFAULT_NVIDIA_BASE_URL).rstrip("/")


def get_nemoguard_url() -> str:
    return os.environ.get("NVIDIA_NEMOGUARD_URL", DEFAULT_NEMOGUARD_URL).strip()


def get_configured_agent_models() -> list[str]:
    raw = os.environ.get("AGENTSHIELD_MODELS", "").strip()
    if raw:
        models = [m.strip() for m in raw.split(",") if m.strip()]
        if models:
            return models
    return list(DEFAULT_AGENT_MODEL_IDS)


def model_slug(model_id: str) -> str:
    """Convert a provider model ID into a safe filesystem slug."""
    return model_id.replace("/", "__").replace(":", "_")
