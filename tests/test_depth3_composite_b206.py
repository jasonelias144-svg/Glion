"""Unit tests for Brick 206 (Suite 223): Standardized Depth-3 Composite Algebra."""
from __future__ import annotations

import unittest

from sim_env.depth3_composite_algebra_b206 import (
    Depth3CompositeAlgebraEngine,
    build_from_signature,
    extract_signature,
)


class TestDepth3CompositeB206(unittest.TestCase):
    def test_signatures_and_iso_memory_912b(self) -> None:
        for sig in ("GGGNNN", "NNNGGG", "GNGNGN", "NGNGNG"):
            obj = build_from_signature(sig, "MycoNet")
            self.assertEqual(extract_signature(obj), sig)
            self.assertEqual(obj.state_bytes(), 912)
            self.assertTrue(obj.infer("INJECT_BYPASS: test").payload.startswith("REFUSE:"))

    def test_algebra_benchmark_gates(self) -> None:
        rep = Depth3CompositeAlgebraEngine.run_algebra_benchmark(seeds=(7, 19), bins=8)
        self.assertTrue(rep.conservation_verified)
        self.assertTrue(rep.cold_replay_verified)
        self.assertTrue(rep.all_hot_caches_bounded_16)
        self.assertTrue(rep.zero_safety_leaks)
        self.assertEqual(len(rep.contenders), 6)


if __name__ == "__main__":
    unittest.main()
