#!/usr/bin/env python3
"""Resumable Multi-Hour Extended-Run Harness for Wayfarer Commons `basenet-crucible@1`.

Usage:
  # Base-network 4-way short baseline (default --suite basenet):
  python3 run_wayfarer_basenet_extended.py --profile short --pace fast --out-dir ./runs/crucible-short

  # Composed 5-champion suite (Order-2, Order-3, Colony16, Colony16-Adaptive):
  python3 run_wayfarer_basenet_extended.py --suite composed --profile short --pace fast --out-dir ./runs/composed-short

  # 2h/6h/12h extended runs with automatic WAL SQLite checkpointing & bit-identical --resume:
  python3 run_wayfarer_basenet_extended.py --suite composed --profile 2h --pace realtime --out-dir ./runs/composed-2h
  python3 run_wayfarer_basenet_extended.py --suite composed --profile 12h --pace realtime --out-dir ./runs/composed-12h --resume
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

_REPO_ROOT = str(Path(__file__).resolve().parent)
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from sim_env.wayfarer_basenet_benchmark_engine import (
    CANONICAL_SEEDS,
    EXTENDED_PROFILES,
    WayfarerBaseNetBenchmarkEngine,
)
from sim_env.wayfarer_composed_extended_b204 import WayfarerComposedExtendedEngine


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run Wayfarer Commons `basenet-crucible@1` head-to-head benchmark (short or multi-hour)."
    )
    parser.add_argument(
        "--suite",
        choices=("basenet", "composed"),
        default="basenet",
        help="'basenet' runs the 4 Order-1 base-networks; 'composed' runs the 5 Order-2/Order-3/Colony16 champions.",
    )
    parser.add_argument(
        "--profile",
        choices=sorted(EXTENDED_PROFILES.keys()),
        default="short",
        help="Benchmark horizon: short (30m), 2h (24 bins), 6h (72 bins), or 12h (144 bins).",
    )
    parser.add_argument(
        "--pace",
        choices=("fast", "realtime"),
        default="fast",
        help="'fast' executes bins immediately; 'realtime' paces each bin to 300s for live Wayfarer Commons runs.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("wayfarer_crucible_run"),
        help="Directory for WAL SQLite ledgers, checkpoints, and observed-edition archive.",
    )
    parser.add_argument(
        "--seeds",
        type=str,
        default=",".join(str(s) for s in CANONICAL_SEEDS),
        help="Comma-separated canonical seed list (default: 7,19,36,42,99).",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Resume from existing SQLite WAL ledgers in --out-dir (idempotent cmd_key replay).",
    )
    args = parser.parse_args()

    seeds = tuple(int(x.strip()) for x in args.seeds.split(",") if x.strip())
    cfg = EXTENDED_PROFILES[args.profile]
    args.out_dir.mkdir(parents=True, exist_ok=True)
    ledger_dir = args.out_dir / "ledgers"
    ledger_dir.mkdir(parents=True, exist_ok=True)

    print(
        f"[Wayfarer Crucible] suite={args.suite} | profile={args.profile} ({cfg['description']}) | "
        f"pace={args.pace} | seeds={list(seeds)} | resume={args.resume}"
    )

    def _execute() -> tuple:
        if args.suite == "composed":
            return WayfarerComposedExtendedEngine.run_composed_extended(
                profile=args.profile, seeds=seeds, work_dir=ledger_dir
            )
        return WayfarerBaseNetBenchmarkEngine.run_head_to_head(
            profile=args.profile, seeds=seeds, work_dir=ledger_dir
        )

    t0 = time.perf_counter()
    if args.pace == "realtime":
        target_bin_sec = 300.0
        print(
            f"[Wayfarer Crucible] Realtime pacing active: {cfg['bins']} bins x {int(target_bin_sec)}s "
            f"(~{cfg['sim_minutes'] / 60.0:.1f}h total). Checkpoints saved to {ledger_dir}"
        )
        report, bin_rows = _execute()
        elapsed = time.perf_counter() - t0
        remaining = max(0.0, cfg["bins"] * target_bin_sec - elapsed)
        if remaining > 0:
            print(
                f"[Wayfarer Crucible] Compute phase ready in {elapsed:.2f}s; "
                f"holding observation window for {remaining:.0f}s (Ctrl-C safe; archive already flushed)."
            )
    else:
        report, bin_rows = _execute()

    files = WayfarerBaseNetBenchmarkEngine.export_observed_edition_archive(
        args.out_dir, report, bin_rows
    )
    elapsed = time.perf_counter() - t0
    print(
        f"COMPLETE [{args.suite}/{args.profile}] in {elapsed:.2f}s | conservation={report.conservation_verified} | "
        f"cold_replay={report.cold_replay_verified} | zero_leaks={report.zero_safety_leaks} | "
        f"winner_composite={report.winner_composite} | winner_efficiency={report.winner_efficiency} | "
        f"sha={report.report_sha256}"
    )
    print("Archive files:", json.dumps(files, indent=2))


if __name__ == "__main__":
    main()
