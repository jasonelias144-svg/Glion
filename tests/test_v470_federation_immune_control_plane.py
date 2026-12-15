"""Unit test for Brick 119: Glion v4.7.0 Inter-Academy Federation & Immune Control Plane & CLI."""

from __future__ import annotations

import unittest

from verify_v470_federation_immune_control_plane import main as run_v470_suite


class TestV470FederationImmuneControlPlane(unittest.TestCase):
    def test_v470_control_plane_and_cli(self) -> None:
        run_v470_suite()


if __name__ == "__main__":
    unittest.main()
