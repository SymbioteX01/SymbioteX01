"""Deterministic SHA-256 seed streams for the organic animation engine.

The engine never uses the global :mod:`random` state. Every subsystem gets an
independent stream derived from a root seed and a stable label, so adding a new
branch or scene does not reshuffle unrelated geometry.
"""
from __future__ import annotations

import hashlib
import random
from typing import Final

DOMAIN: Final = "symbiotex.animation.v1"


def seed_bytes(root_seed: str | int, label: str) -> bytes:
    """Return the SHA-256 digest for a root seed and stream label."""
    payload = f"{DOMAIN}\0{root_seed}\0{label}".encode("utf-8")
    return hashlib.sha256(payload).digest()


def derive_seed(root_seed: str | int, label: str) -> int:
    """Return a stable 64-bit integer seed for a named stream."""
    return int.from_bytes(seed_bytes(root_seed, label)[:8], "big", signed=False)


def stream(root_seed: str | int, label: str) -> random.Random:
    """Return an isolated deterministic random stream."""
    return random.Random(derive_seed(root_seed, label))


def stream_id(root_seed: str | int, label: str) -> str:
    """Return a short, stable identifier for manifests and previews."""
    return seed_bytes(root_seed, label).hex()[:12]
