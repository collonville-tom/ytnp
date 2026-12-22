"""Environment resolution helpers for ytnp_proj."""

from pathlib import Path
from typing import Optional

import environ


def resolve_env_file(base_dir: Path, is_test: bool) -> Optional[Path]:
    """Locate test.env (in test mode) or .env from repository root or base_dir."""
    filename = "test.env" if is_test else ".env"
    for directory in (base_dir.parent, base_dir):
        candidate = directory / filename
        if candidate.is_file():
            return candidate
    return None


def load_env(base_dir: Path, is_test: bool) -> environ.Env:
    """Initialize django-environ and read the matching env file when present."""
    env = environ.Env()
    env_file = resolve_env_file(base_dir, is_test)
    if env_file is not None:
        environ.Env.read_env(str(env_file))
    return env


def get_required_secret_key(env: environ.Env) -> str:
    """Return SECRET_KEY or fail explicitly when missing or empty."""
    secret_key = env("SECRET_KEY").strip()
    if not secret_key:
        raise environ.ImproperlyConfigured("La variable SECRET_KEY ne peut pas être vide.")
    return secret_key
