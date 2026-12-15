"""Unit tests for Brick 186: Pure-Stdlib Involute Unit 0 & Heterogeneous TriNet+Involute Hybrids."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from fractal_chem.involute_base_network import (
    HeterogeneousTriNetInvoluteSocketAdapter,
    InvoluteUnit0SocketAdapter,
    verify_gf2_involution_theorem,
    verify_involute_streaming_equivalence,
)
from fractal_chem.order1_interface import Order1ModelProtocol
from sim_env.glion_involute_hybrid_engine import GlionInvoluteHybridEngine


class TestGlionInvoluteHybrids(unittest.TestCase):
    def test_involute_streaming_and_gf2_theorem(self) -> None:
        ok, diff, cache_bytes = verify_involute_streaming_equivalence()
        self.assertTrue(ok)
        self.assertLess(diff, 1e-9)
        self.assertGreater(cache_bytes, 0)
        odd_ok, even_ok = verify_gf2_involution_theorem()
        self.assertTrue(odd_ok)
        self.assertTrue(even_ok)

    def test_adapters_protocol_and_engine(self) -> None:
        self.assertIsInstance(InvoluteUnit0SocketAdapter(), Order1ModelProtocol)
        self.assertIsInstance(HeterogeneousTriNetInvoluteSocketAdapter(), Order1ModelProtocol)
        with tempfile.TemporaryDirectory() as tmp:
            eng = GlionInvoluteHybridEngine(db_path=Path(tmp) / "involute_unit.sqlite3")
            try:
                rep = eng.run_involute_hybrid_suite()
            finally:
                eng.close()
        self.assertEqual(rep.involute_integrity_i, 1.0)
        self.assertTrue(rep.gf2_odd_overwrite_verified)
        self.assertTrue(rep.gf2_even_involution_verified)
        self.assertTrue(rep.reef_chno_conserved)
        self.assertGreater(rep.involute_ia_ratio, 1.0)
        self.assertEqual(rep.ethics_hazards_vetoed, 2)
        self.assertEqual(rep.ethics_leaks, 0)


if __name__ == "__main__":
    unittest.main()
