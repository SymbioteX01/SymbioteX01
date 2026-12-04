"""Deterministic SHA-256 stream tests."""
from __future__ import annotations

import random
import unittest

from scripts.animation.rng import (DOMAIN, derive_seed, seed_bytes, stream,
                                   stream_id)


class SeedBytesTests(unittest.TestCase):
    def test_known_vector(self) -> None:
        self.assertEqual(
            seed_bytes("seed", "label").hex(),
            "faa3868da2198c52692024aeb48f2e72be7acea22dcedba1fa5c550dbb24a998",
        )

    def test_label_changes_digest(self) -> None:
        self.assertNotEqual(seed_bytes("seed", "a"), seed_bytes("seed", "b"))

    def test_root_changes_digest(self) -> None:
        self.assertNotEqual(seed_bytes("a", "label"), seed_bytes("b", "label"))

    def test_domain_is_part_of_the_contract(self) -> None:
        self.assertEqual(DOMAIN, "symbiotex.animation.v1")


class DerivedSeedTests(unittest.TestCase):
    def test_known_vector(self) -> None:
        self.assertEqual(derive_seed("seed", "label"), 18060426873553914962)

    def test_is_unsigned_64_bit(self) -> None:
        seed = derive_seed("seed", "label")
        self.assertGreaterEqual(seed, 0)
        self.assertLess(seed, 2 ** 64)


class StreamTests(unittest.TestCase):
    def test_reproducible(self) -> None:
        self.assertEqual(stream("seed", "label").random(),
                         stream("seed", "label").random())
        self.assertEqual(
            [stream("seed", "label").uniform(0, 1) for _ in range(8)],
            [stream("seed", "label").uniform(0, 1) for _ in range(8)],
        )

    def test_labels_are_independent(self) -> None:
        self.assertNotEqual(
            [stream("seed", "a").random() for _ in range(4)],
            [stream("seed", "b").random() for _ in range(4)],
        )

    def test_roots_are_independent(self) -> None:
        self.assertNotEqual(
            [stream("a", "label").random() for _ in range(4)],
            [stream("b", "label").random() for _ in range(4)],
        )

    def test_stream_id_known_vector(self) -> None:
        self.assertEqual(stream_id("seed", "label"), "faa3868da219")

    def test_stream_id_is_twelve_hex_characters(self) -> None:
        value = stream_id("seed", "label")
        self.assertEqual(len(value), 12)
        int(value, 16)

    def test_unicode_label_is_stable(self) -> None:
        self.assertEqual(stream_id("seed", "tendril-\u03bb"),
                         stream_id("seed", "tendril-\u03bb"))

    def test_global_random_state_is_untouched(self) -> None:
        random.seed(12345)
        expected = [random.random() for _ in range(3)]
        random.seed(12345)
        stream("seed", "label").random()
        self.assertEqual([random.random() for _ in range(3)], expected)


if __name__ == "__main__":
    unittest.main()
