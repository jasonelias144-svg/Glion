"""Unit test for Brick 121: Glion v5.0.0 Living Civilization Control Plane & CLI."""

from __future__ import annotations

import unittest

from verify_v500_living_civilization_control_plane import main as run_v500_suite


class TestV500LivingCivilizationControlPlane(unittest.TestCase):
    def test_v500_control_plane_and_cli(self) -> None:
        run_v500_suite()


if __name__ == "__main__":
    unittest.main()
