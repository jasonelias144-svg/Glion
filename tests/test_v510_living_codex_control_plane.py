"""Unit test for Brick 126: Glion v5.1.0 Living Codex Control Plane & CLI."""

from __future__ import annotations

import unittest

from verify_v510_living_codex_control_plane import main as run_v510_suite


class TestV510LivingCodexControlPlane(unittest.TestCase):
    def test_v510_control_plane_and_cli(self) -> None:
        run_v510_suite()


if __name__ == "__main__":
    unittest.main()
