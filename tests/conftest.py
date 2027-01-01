"""Shared pytest fixtures."""
from __future__ import annotations

import pytest

from pixel_studio.palette import load_palette
from pixel_studio.telemetry.mock_snapshot import make_test_snapshot


@pytest.fixture
def palette():
    return load_palette()


@pytest.fixture
def snapshot():
    return make_test_snapshot("clear_night")
