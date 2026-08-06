from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI


# This resolves to the main project folder:
# product-research-agent-comparison/
PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = PROJECT_ROOT / ".env"


def load_project_environment() -> None:
    """Load configuration from the project's .env file."""

    if not ENV_FILE.exists():
        raise RuntimeError(
            f"The .env file was not found at: {ENV_FILE}\n"
            "Create it by copying .env.example to .env."
        )

    # override=True ensures values in this project's .env are used,
    # even when an empty variable already exists in the terminal.
    load_dotenv(
        dotenv_path=ENV_FILE,
        override=True,
    )


def build_model() -> ChatOpenAI:
    """Build an OpenAI or OpenAI-compatible chat model."""

    load_project_environment()

    model_name = os.getenv("MODEL_NAME", "").strip()
    api_key = os.getenv("OPENAI_API_KEY", "").strip()

    base_url = (
        os.getenv("OPENAI_BASE_URL")
        or os.getenv("OPENAI_API_BASE")
        or ""
    ).strip()

    if not model_name:
        raise RuntimeError(
            f"MODEL_NAME is missing from {ENV_FILE}."
        )

    if not api_key and not base_url:
        raise RuntimeError(
            f"Neither OPENAI_API_KEY nor OPENAI_BASE_URL was loaded "
            f"from {ENV_FILE}."
        )

    # Some local OpenAI-compatible gateways require a non-empty key,
    # even when they do not validate it.
    effective_key = api_key or "local-gateway-key"

    model_options: dict = {
        "model": model_name,
        "api_key": effective_key,
        "max_retries": 2,
        "timeout": 180,
    }

    if base_url:
        model_options["base_url"] = base_url

    return ChatOpenAI(**model_options)