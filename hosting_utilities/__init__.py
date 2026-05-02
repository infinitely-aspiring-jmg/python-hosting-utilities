from __future__ import annotations

__all__ = [
    "request_cli_input",
    "extract_env_vars",
]


def request_cli_input(*args, **kwargs):
    """Lazily import CLI utilities to avoid side effects at package import time."""
    from hosting_utilities.cli_utils import request_cli_input as _request_cli_input

    return _request_cli_input(*args, **kwargs)


def extract_env_vars(*args, **kwargs):
    """Lazily import CLI utilities to avoid side effects at package import time."""
    from hosting_utilities.cli_utils import extract_env_vars as _extract_env_vars

    return _extract_env_vars(*args, **kwargs)
