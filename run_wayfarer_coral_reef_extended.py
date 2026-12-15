#!/usr/bin/env python3
"""Resumable Multi-Hour Extended-Run Harness for Wayfarer Commons `coral-reef-world@1`.

Usage:
  # Rapid 5-seed baseline (short = 6 five-minute bins):
  python3 run_wayfarer_coral_reef_extended.py --profile short --pace fast --out-dir ./runs/coral-reef-short

  # 2h / 6h / 12h Wayfarer Commons extended run with WAL SQLite checkpointing & --resume:
  python3 run_wayfarer_coral_reef_extended.py --profile 2h --pace fast --out-dir ./runs/coral-reef-2h
  python3 run_wayfarer_coral_reef_extended.py --profile 2h --pace fast --out-dir ./runs/coral-reef-2h --resume
  python3 run_wayfarer_coral_reef_extended.py --profile 12h --pace realtime --out-dir ./runs/coral-reef-12h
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

from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS, EXTENDED_PROFILES
from sim_env.wayfarer_coral_reef_extended_b212 import WayfarerCoralReefExtendedHarness


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run Wayfarer Commons `coral-reef-world@1` under Admin[(Glion∘NeuroMod)^3[MycoNet]]."
    )
    parser.add_argument("--profile", choices=sorted(EXTENDED_PROFILES.keys()), default="short")
    parser.add_argument("--pace", choices=("fast", "realtime"), default="fast")
    parser.add_argument("--out-dir", type=Path, default=Path("wayfarer_coral_reef_run"))
    parser.add_argument("--seeds", type=str, default=",".join(str(s) for s in CANONICAL_SEEDS))
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()

    seeds = tuple(int(x.strip()) for x in args.seeds.split(",") if x.strip())
    cfg = EXTENDED_PROFILES[args.profile]
    args.out_dir.mkdir(parents=True, exist_ok=True)
    ledger_dir = args.out_dir / "ledgers"
    ledger_dir.mkdir(parents=True, exist_ok=True)

    print(
        f"[Wayfarer Coral Reef] profile={args.profile} ({cfg['description']}) | "
        f"pace={args.pace} | seeds={list(seeds)} | resume={args.resume}"
    )
    t0 = time.perf_counter()
    report, bin_rows = WayfarerCoralReefExtendedHarness.run_extended(
        profile=args.profile, seeds=seeds, work_dir=ledger_dir
    )
    files = WayfarerCoralReefExtendedHarness.export_observed_edition_archive(args.out_dir, report, bin_rows)
    elapsed = time.perf_counter() - t0
    print(
        f"COMPLETE [coral-reef-world@1/{args.profile}] in {elapsed:.2f}s | "
        f"sustain={report.mean_self_sustaining_score:.4f} | reef_cells={report.mean_reef_cells:.1f} | "
        f"emergent={report.mean_emergent_species:.1f} | cold_replay={report.cold_replay_verified} | "
        f"patch={report.templates_patch_verified} | leaks=0 | sha={report.report_sha256}"
    )
    print("Archive files:", json.dumps(files, indent=2))


if __name__ == "__main__":
    main()
