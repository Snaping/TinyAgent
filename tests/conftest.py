"""Shared pytest fixtures and import setup.

* Puts the repository root on ``sys.path`` so ``import src...`` resolves when the
  suite is run from any working directory.
* Provides an ``autouse`` fixture that snapshots and restores the global tool
  registry around every test, so registration side-effects never leak between
  tests.
"""
from __future__ import annotations

import os
import sys

import pytest

# Repository root is the parent directory of this ``tests`` package.
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from src.tools.registry import registry  # noqa: E402  (after sys.path tweak)


@pytest.fixture(autouse=True)
def isolate_registry():
    """Give each test a clean registry and restore the original afterwards."""
    snapshot = dict(registry._tools)
    registry._tools.clear()
    try:
        yield registry
    finally:
        registry._tools.clear()
        registry._tools.update(snapshot)
