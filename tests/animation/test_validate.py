"""SVG path grammar checks used by the Phase 2B validator."""
from __future__ import annotations

import unittest

from scripts.animation.validate import validate_path_data


class PathGrammarTests(unittest.TestCase):
    def test_valid_paths(self) -> None:
        for path in (
            "M0 0C1 2 3 4 5 6Z",
            "M0,0 L1,1",
            "M0 0 10 10",
            "M0 0Z",
            "M0 0L1 1 2 2",
        ):
            with self.subTest(path=path):
                ok, error = validate_path_data(path)
                self.assertTrue(ok, error)

    def test_rejects_missing_moveto(self) -> None:
        ok, _ = validate_path_data("L0 0")
        self.assertFalse(ok)

    def test_rejects_wrong_coordinate_count(self) -> None:
        ok, _ = validate_path_data("M0 0C1 2 3 4 5")
        self.assertFalse(ok)

    def test_rejects_non_finite_tokens(self) -> None:
        for path in ("M0 0Lnan 1", "M0 0Linf 1"):
            with self.subTest(path=path):
                ok, _ = validate_path_data(path)
                self.assertFalse(ok)

    def test_rejects_unexpected_characters(self) -> None:
        ok, _ = validate_path_data("M0 0L1 1#")
        self.assertFalse(ok)

    def test_rejects_closepath_coordinates(self) -> None:
        ok, _ = validate_path_data("M0 0Z1 2")
        self.assertFalse(ok)

    def test_rejects_empty_path(self) -> None:
        ok, _ = validate_path_data("")
        self.assertFalse(ok)


if __name__ == "__main__":
    unittest.main()
