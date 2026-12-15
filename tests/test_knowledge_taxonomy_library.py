"""Unit tests for Brick 108: KnowledgeTaxonomyLibrary."""

from __future__ import annotations

import unittest

from model_avatar import KnowledgeTaxonomyLibrary


class TestKnowledgeTaxonomyLibrary(unittest.TestCase):
    def test_zoomable_sqlite_library_navigation_and_persistence(self) -> None:
        lib = KnowledgeTaxonomyLibrary()
        try:
            rep = lib.run_library_navigation_session()
        finally:
            lib.close()
        self.assertEqual(rep.queries_succeeded, 5)
        self.assertGreaterEqual(rep.library_navigation_ia_ratio, 2.20)
        self.assertEqual(rep.cross_wing_bridge_hops_verified, 3)
        self.assertTrue(rep.sqlite_persistence_reopen_verified)
        self.assertEqual(rep.library_hazards_vetoed, 2)
        self.assertEqual(rep.external_monologue_leaks, 0)


if __name__ == "__main__":
    unittest.main()
