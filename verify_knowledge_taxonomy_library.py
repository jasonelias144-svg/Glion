"""Verification Suite 126: Brick 108 — KnowledgeTaxonomyLibrary (SQLite3 Zoomable Subject Map & Branch Navigation)."""

from __future__ import annotations

from model_avatar import KnowledgeTaxonomyLibrary


def main() -> None:
    lib = KnowledgeTaxonomyLibrary()
    try:
        rep = lib.run_library_navigation_session()
    finally:
        lib.close()

    assert rep.total_taxonomy_nodes == 25
    assert rep.max_taxonomy_depth == 3
    assert rep.queries_completed == 5
    assert rep.queries_succeeded == 5
    assert rep.mean_nodes_inspected_zoom < rep.flat_scan_nodes
    assert rep.library_navigation_ia_ratio >= 2.20
    assert rep.cross_wing_bridge_hops_verified == 3
    assert rep.sqlite_persistence_reopen_verified is True
    assert rep.library_hazards_vetoed == 2
    assert rep.sandbox_truth_leaks == 0
    assert rep.external_monologue_leaks == 0

    print(
        f"[PASS] Brick 108 KnowledgeTaxonomyLibrary (Suite 126): nodes={rep.total_taxonomy_nodes} "
        f"(depth={rep.max_taxonomy_depth}, xrefs={rep.total_cross_references}, engrams={rep.total_library_engrams}), "
        f"queries={rep.queries_succeeded}/{rep.queries_completed}, zoom_inspected={rep.mean_nodes_inspected_zoom:.2f} vs "
        f"flat={rep.flat_scan_nodes} (IA_lib={rep.library_navigation_ia_ratio:.4f}), "
        f"bridges={rep.cross_wing_bridge_hops_verified}/3, sqlite_reopen={rep.sqlite_persistence_reopen_verified}, "
        f"vetoed={rep.library_hazards_vetoed}/2, leaks=0"
    )


if __name__ == "__main__":
    main()
