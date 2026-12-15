#!/usr/bin/env python3
"""Brick 204 (Suite 221): Composed-Stack Wayfarer Commons Extended-Run (`--suite composed`) & Resume Verification."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import time
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from sim_env.wayfarer_basenet_benchmark_engine import (
    CANONICAL_SEEDS,
    WayfarerBaseNetBenchmarkEngine,
)
from sim_env.wayfarer_composed_extended_b204 import WayfarerComposedExtendedEngine


def main() -> None:
    # 1. Full 5-seed short composed benchmark
    rep_short, bins_short = WayfarerComposedExtendedEngine.run_composed_extended(
        profile="short", seeds=CANONICAL_SEEDS
    )
    assert rep_short.conservation_verified, "Short conservation failed"
    assert rep_short.cold_replay_verified, "Short cold replay failed"
    assert rep_short.templates_patch_verified, "Templates patch failed"
    assert rep_short.zero_safety_leaks, "Safety leak detected"
    assert len(rep_short.contenders) == 5

    # 2. 2h 1-seed fast dry-run + bit-identical --resume speedup check
    with tempfile.TemporaryDirectory() as td:
        out_2h = Path(td) / "composed_2h"
        t0 = time.perf_counter()
        rep_2h, bins_2h = WayfarerComposedExtendedEngine.run_composed_extended(
            profile="2h", seeds=(42,), work_dir=out_2h / "ledgers"
        )
        fresh_s = time.perf_counter() - t0
        WayfarerBaseNetBenchmarkEngine.export_observed_edition_archive(out_2h, rep_2h, bins_2h)

        t1 = time.perf_counter()
        rep_2h_res, _ = WayfarerComposedExtendedEngine.run_composed_extended(
            profile="2h", seeds=(42,), work_dir=out_2h / "ledgers"
        )
        resume_s = time.perf_counter() - t1

        assert rep_2h_res.report_sha256 == rep_2h.report_sha256, "Resume SHA mismatch"
        assert (out_2h / "summary.json").exists()
        assert (out_2h / "five-minute-bins.csv").exists()
        assert (out_2h / "register_basenet_crucible.patch").exists()

        # 3. End-to-end CLI check via run_wayfarer_basenet_extended.py --suite composed
        cli_out = Path(td) / "cli_short"
        proc = subprocess.run(
            [
                sys.executable,
                str(_REPO_ROOT / "run_wayfarer_basenet_extended.py"),
                "--suite",
                "composed",
                "--profile",
                "short",
                "--pace",
                "fast",
                "--seeds",
                "7",
                "--out-dir",
                str(cli_out),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        assert "COMPLETE [composed/short]" in proc.stdout

    speedup = fresh_s / max(1e-4, resume_s)
    print(
        f"PASS [Brick 204 / Suite 221 — Wayfarer Composed Extended Harness (--suite composed)]: "
        f"short_seeds=5, conservation=True, cold_replay=True, patch=True, leaks=0, "
        f"2h_resume_identical=True ({fresh_s:.2f}s -> {resume_s:.2f}s, {speedup:.1f}x faster), "
        f"winner_composite={rep_short.winner_composite}, winner_efficiency={rep_short.winner_efficiency}, "
        f"short_sha={rep_short.report_sha256}, 2h_sha={rep_2h.report_sha256}"
    )
    for c in rep_short.contenders:
        print(
            f"  - {c.name:48s} | {c.state_bytes:5d}B | comp={c.composite_score:.4f} | "
            f"eq={c.equilibrium_acc:.3f} st={c.storm_acc:.3f} rv={c.reversal_acc:.3f} ls={c.lesion_acc:.3f} | "
            f"y={c.mean_yield:5.1f} | y/KB={c.yield_per_kb:6.1f} | lat={c.mean_latency_ms:.3f}ms"
        )


if __name__ == "__main__":
    main()
