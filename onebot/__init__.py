"""
onebot - A lightweight AI agent framework
"""

import os as _os
from importlib.metadata import PackageNotFoundError, version as _pkg_version
from pathlib import Path
import tomllib


def _migrate_legacy_env() -> None:
    """Backfill ``ONEBOT_*`` env vars from legacy ``NANOBOT_*`` names.

    Runs at import time so any downstream consumer (pydantic-settings
    ``env_prefix``, direct ``os.environ.get``, CLI flags) sees the new names
    transparently. Existing ``ONEBOT_*`` values always win; only unset
    ``ONEBOT_*`` keys are populated from their ``NANOBOT_*`` counterparts.
    """
    for _key in list(_os.environ.keys()):
        if _key.startswith("NANOBOT_"):
            _new_key = "ONEBOT_" + _key[len("NANOBOT_"):]
            if _new_key not in _os.environ:
                _os.environ[_new_key] = _os.environ[_key]


_migrate_legacy_env()


def _read_pyproject_version() -> str | None:
    """Read the source-tree version when package metadata is unavailable."""
    pyproject = Path(__file__).resolve().parent.parent / "pyproject.toml"
    if not pyproject.exists():
        return None
    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    return data.get("project", {}).get("version")


def _resolve_version() -> str:
    try:
        return _pkg_version("onebot")
    except PackageNotFoundError:
        # Source checkouts often import onebot without installed dist-info.
        return _read_pyproject_version() or "1.0.0"


__version__ = _resolve_version()
__logo__ = "🤖"

from onebot.onebot import Onebot, RunResult

__all__ = ["Onebot", "RunResult"]
