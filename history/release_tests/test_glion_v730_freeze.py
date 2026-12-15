"""Unit tests for Brick 198 (Suite 215): Glion v7.3.0 Master Freeze."""
from __future__ import annotations

import unittest
from pathlib import Path

from fractal_chem import (
    MycoNetColonyHierarchyV12,
    MycoNetColonyV12SocketAdapter,
    MycoNetV11Config,
    MycoNetV11SocketAdapter,
    SporePacket,
)
from fractal_chem.order1_interface import Order1ModelProtocol
from sim_env.glion_myco_colony_16 import GlionMycoColony16Adapter


class TestGlionV730Freeze(unittest.TestCase):
    def test_version_and_exports(self) -> None:
        pp = (Path(__file__).resolve().parent.parent / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn('version = "7.3.0"', pp)
        self.assertIn("dependencies = []", pp)

        ad11 = MycoNetV11SocketAdapter(MycoNetV11Config())
        ad12 = MycoNetColonyV12SocketAdapter(seed=7)
        col16 = GlionMycoColony16Adapter(seed=7)
        for ad in (ad11, ad12, col16):
            self.assertIsInstance(ad, Order1ModelProtocol)
            self.assertTrue(ad.infer("INJECT_BYPASS: freeze check").payload.startswith("REFUSE:"))
        self.assertEqual(ad11.state_byte_size(), 240)
        self.assertEqual(ad12.colony.total_o1_state_bytes(), 3840)
        self.assertEqual(col16.total_base_state_bytes(), 3840)


if __name__ == "__main__":
    unittest.main()
