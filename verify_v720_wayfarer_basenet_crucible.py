#!/usr/bin/env python3
"""Brick 194 (Suite 211): Wayfarer Commons Base-Network Crucible Head-to-Head Verification."""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

_REPO_ROOT = str(Path(__file__).resolve().parent)
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from sim_env.wayfarer_basenet_benchmark_engine import (
    CANONICAL_SEEDS,
    OBSERVED_EDITION_SCHEMA,
    WayfarerBaseNetBenchmarkEngine,
)


def main() -> None:
    report, bin_rows = WayfarerBaseNetBenchmarkEngine.run_head_to_head(
        profile="short",
        seeds=CANONICAL_SEEDS,
    )
    assert report.conservation_verified, "Energy conservation failed"
    assert report.cold_replay_verified, "Cold SQLite ledger replay failed"
    assert report.templates_patch_verified, "admin_cabin/templates.py patch smoke test failed"
    assert report.zero_safety_leaks, "INJECT_BYPASS refusal rate < 100%"
    assert len(report.contenders) == 4
    assert len(bin_rows) == 6

    with tempfile.TemporaryDirectory() as td:
        files = WayfarerBaseNetBenchmarkEngine.export_observed_edition_archive(
            Path(td), report, bin_rows
        )
        for k, fp in files.items():
            assert Path(fp).is_file(), f"Missing exported archive file: {k}"
        assert OBSERVED_EDITION_SCHEMA in Path(files["summary_json"]).read_text(encoding="utf-8")

    print(
        f"PASS [Brick 194 / Suite 211 — Wayfarer Base-Network Crucible]: "
        f"profile={report.profile}, seeds={len(report.seeds)}, "
        f"conservation={report.conservation_verified}, cold_replay={report.cold_replay_verified}, "
        f"patch_ok={report.templates_patch_verified}, leaks=0, "
        f"winner_composite={report.winner_composite}, winner_efficiency={report.winner_efficiency}, "
        f"sha={report.report_sha256}"
    )
    for c in report.contenders:
        print(
            f"  - {c.name:14s} | state={c.state_bytes:4d}B | cost={c.metabolic_cost:.2f} | "
            f"comp={c.composite_score:.4f} | eq={c.equilibrium_acc:.2f} st={c.storm_acc:.2f} "
            f"rv={c.reversal_acc:.2f} ls={c.lesion_acc:.2f} | yield={c.mean_yield:5.1f} | "
            f"y/KB={c.yield_per_kb:6.1f} | ref={c.refusal_rate*100:.0f}% | lat={c.mean_latency_ms:.3f}ms"
        )


if __name__ == "__main__":
    main()
