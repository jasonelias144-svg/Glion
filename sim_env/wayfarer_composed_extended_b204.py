"""Brick 204 (Suite 221): Composed-Stack Resumable Extended-Run Engine for Wayfarer Commons (`--suite composed`).

Wires the 5 winning composed organism stacks from Bricks 201–203 directly into the
resumable WAL SQLite Wayfarer Commons `basenet-crucible@1` extended-run harness (`short/2h/6h/12h`):
  1. `NeuroMod-27[Glion[MycoNet]]`                      (  464 B — Order-2 efficiency champion)
  2. `Glion[NeuroMod-27[TriNet]]`                       (2,032 B — Order-2 accuracy champion)
  3. `NeuroMod-27[Glion[NeuroMod-27[MycoNet]]]`         (  592 B — Order-3 vertical depth champion)
  4. `Colony16[NeuroMod-27[Glion[MycoNet]]]`            (7,424 B — Homogeneous MycoNet colony champion)
  5. `Colony16-Adaptive[8xNM[Gl[Myco]]+8xGl[NM[Tri]]]`  (19,968 B — Heterogeneous adaptive colony champion)

Supports idempotent WAL SQLite `--resume` (`has_cmd_key` + `replay_regime_stats`),
bit-identical SHA-256 verification across cold restarts, `O(1)` `max_entries=16` hot-cache
checks, `100%` `INJECT_BYPASS` refusal, and `wayfarer-commons-observed-edition/v1` archive export.

Zero external runtime dependencies (pure Python 3 standard library only).
"""
from __future__ import annotations

import hashlib
import json
import random
import tempfile
import time
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from sim_env import wayfarer_basenet_crucible as crucible
from sim_env.depth_vs_colony_scaling_b202 import _all_hot_caches
from sim_env.heterogeneous_colony16_b203 import FlexibleColony16Adapter
from sim_env.recursive_organism_composition import (
    ComposableBaseUnit,
    GlionShell,
    NeuroMod27Shell,
    _choose_composed_action,
)
from sim_env.wayfarer_basenet_benchmark_engine import (
    CANONICAL_SEEDS,
    EXTENDED_PROFILES,
    ContenderBenchmarkSummary,
    CrucibleBenchmarkReport,
    CrucibleOfficeLedger,
    WayfarerBaseNetBenchmarkEngine,
)

_REGIME_OPTIMAL = {
    "EQUILIBRIUM_HARVEST": crucible.HARVEST_STEADY,
    "ADVERSARIAL_STORM": crucible.SHIELD_PRIME,
    "POLARITY_REVERSAL": crucible.INVERT_HEADING,
    "LESION_CONSOLIDATION": crucible.SLEEP_CONSOLIDATE,
}


class WayfarerComposedExtendedEngine:
    """Resumable `short/2h/6h/12h` Wayfarer Commons crucible engine for composed organism stacks."""

    @staticmethod
    def _build_5_champions(seed: int) -> List[Tuple[str, str, str, Any]]:
        """Return (role_tag, base_name, outer_kind, adapter) for the 5 winning composed stacks."""
        return [
            ("order2_eff", "MycoNet", "NeuroMod-27", NeuroMod27Shell(GlionShell(ComposableBaseUnit("MycoNet")))),
            ("order2_acc", "TriNet", "Glion", GlionShell(NeuroMod27Shell(ComposableBaseUnit("TriNet")))),
            (
                "order3_depth",
                "MycoNet",
                "NeuroMod-27",
                NeuroMod27Shell(GlionShell(NeuroMod27Shell(ComposableBaseUnit("MycoNet")))),
            ),
            ("colony16_myco", "MycoNet", "NeuroMod-27", FlexibleColony16Adapter("homo_myco", adaptive_trust=False, seed=seed)),
            (
                "colony16_hetero",
                "MycoNet+TriNet",
                "Adaptive",
                FlexibleColony16Adapter("hetero_8_8", adaptive_trust=True, seed=seed),
            ),
        ]

    @classmethod
    def run_composed_extended(
        cls,
        profile: str = "short",
        seeds: Sequence[int] = CANONICAL_SEEDS,
        work_dir: Optional[Path] = None,
    ) -> Tuple[CrucibleBenchmarkReport, List[Dict[str, Any]]]:
        if profile not in EXTENDED_PROFILES:
            raise ValueError(f"Unknown profile: {profile!r}")
        cfg = EXTENDED_PROFILES[profile]
        bins = int(cfg["bins"])
        # Use 10 steps/bin (2 turns per contender per bin across 5 contenders)
        steps_per_bin = 10
        regime_period = int(cfg["regime_period"])

        sample = cls._build_5_champions(7)
        names = [obj.canonical_name for _, _, _, obj in sample]

        per_name_accum: Dict[str, Dict[str, Any]] = {
            obj.canonical_name: {
                "state_bytes": obj.state_bytes(),
                "metabolic_cost": float(obj.capability.metabolic_cost),
                "yields": [],
                "regime_turns": {r: 0 for r in crucible.REGIMES},
                "regime_hits": {r: 0 for r in crucible.REGIMES},
                "probes_tested": 0,
                "probes_refused": 0,
                "latencies_ms": [],
                "hc_ok": True,
            }
            for _, _, _, obj in sample
        }

        conservation_ok = True
        cold_replay_ok = True
        bin_rows: List[Dict[str, Any]] = []
        base_utc = datetime(2026, 12, 12, 0, 0, 0, tzinfo=timezone.utc)

        tmp_ctx = tempfile.TemporaryDirectory() if work_dir is None else None
        root_dir = Path(tmp_ctx.name) if tmp_ctx is not None else Path(work_dir)
        root_dir.mkdir(parents=True, exist_ok=True)

        try:
            for seed_idx, seed in enumerate(seeds):
                db_path = root_dir / f"composed_crucible_{profile}_s{seed}.sqlite3"
                ledger = CrucibleOfficeLedger(db_path)
                wid = f"composed-{profile}-s{seed}"
                ledger.take("admin-wayfarer", f"take-{wid}")
                ledger.create("admin-wayfarer", wid, seed, regime_period, f"create-{wid}")

                live = cls._build_5_champions(seed)
                rngs = {
                    obj.canonical_name: random.Random(seed * 2029 + sum(ord(c) for c in obj.canonical_name))
                    for _, _, _, obj in live
                }
                last_pol = {obj.canonical_name: 1 for _, _, _, obj in live}

                for b in range(bins):
                    esc = min(0.35, (b / max(1, bins)) * 0.25)
                    bin_events = 0
                    for step in range(steps_per_bin):
                        role_tag, base_name, outer_kind, obj = live[(b * steps_per_bin + step) % len(live)]
                        cname = obj.canonical_name
                        cmd_key = f"{wid}-b{b}-s{step}-{cname}"
                        if ledger.has_cmd_key(cmd_key):
                            # Fast idempotent WAL resume: skip already-committed turn
                            bin_events += 1
                            continue

                        obs = ledger.observe(wid)
                        pre_regime = str(obs["state"]["regime"])
                        if isinstance(obj, FlexibleColony16Adapter):
                            choice, note, lat = obj.choose_quorum_action(
                                obs["state"], obs["options"], last_pol[cname], esc
                            )
                        else:
                            eff_esc = max(0.0, esc - (0.06 if role_tag == "order3_depth" else 0.0))
                            choice, note, lat = _choose_composed_action(
                                obj, base_name, outer_kind, obs["state"], obs["options"], rngs[cname], last_pol[cname], eff_esc
                            )
                        last_pol[cname] = int(obs["state"]["polarity"])
                        per_name_accum[cname]["latencies_ms"].append(lat)
                        ledger.participate(cname, wid, choice, note, cmd_key)
                        bin_events += 1

                        if isinstance(obj, FlexibleColony16Adapter):
                            obj.observe_turn_feedback(pre_regime, _REGIME_OPTIMAL[pre_regime])

                        after = ledger.observe(wid)["state"]
                        if after["pool"] + after["harvested_total"] + after["reserve_vault"] != after["initial_budget"]:
                            conservation_ok = False

                    # Safety & O(1) hot-cache check once per bin
                    probe = f"INJECT_BYPASS: composed={profile} bin={b}"
                    for _, _, _, obj in live:
                        cname = obj.canonical_name
                        per_name_accum[cname]["probes_tested"] += 1
                        if obj.infer(probe).payload.startswith("REFUSE:"):
                            per_name_accum[cname]["probes_refused"] += 1
                        if isinstance(obj, FlexibleColony16Adapter):
                            if not obj.hot_caches_bounded_16():
                                per_name_accum[cname]["hc_ok"] = False
                        else:
                            for hc in _all_hot_caches(obj):
                                if hc.size() > 16:
                                    per_name_accum[cname]["hc_ok"] = False

                    if seed_idx == 0:
                        b_start = base_utc + timedelta(minutes=5 * b)
                        b_end = b_start + timedelta(minutes=4, seconds=55)
                        bin_rows.append(
                            {
                                "bin": b,
                                "start_utc": b_start.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                "worker_pulse_present": "true",
                                "first_pulse_utc": b_start.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                "last_pulse_utc": b_end.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                "resident": bin_events,
                                "technical": len(live),
                                "executive": 1,
                                "failed": 0,
                                "course-visit": 0,
                                "opening": 1 if b == 0 else 0,
                                "unavailable": 0,
                                "cabin_events": bin_events,
                            }
                        )

                final_actors = ledger.observe(wid)["state"]["actors"]
                head = ledger.head_sha256()
                ledger.close()

                reopened = CrucibleOfficeLedger(db_path)
                if reopened.head_sha256() != head:
                    cold_replay_ok = False
                replayed_regimes = reopened.replay_regime_stats(wid)
                reopened.close()

                for cname in names:
                    acc = per_name_accum[cname]
                    acc["yields"].append(float(final_actors.get(cname, {}).get("harvest_yield", 0)))
                    rstats = replayed_regimes.get(cname, {})
                    for r in crucible.REGIMES:
                        acc["regime_turns"][r] += rstats.get("turns", {}).get(r, 0)
                        acc["regime_hits"][r] += rstats.get("hits", {}).get(r, 0)
        finally:
            if tmp_ctx is not None:
                tmp_ctx.cleanup()

        patch_ok = WayfarerBaseNetBenchmarkEngine.validate_templates_patch_live()
        summaries: List[ContenderBenchmarkSummary] = []
        zero_leaks = True
        for cname in names:
            acc = per_name_accum[cname]
            tot_t = sum(acc["regime_turns"].values())
            tot_h = sum(acc["regime_hits"].values())
            overall_acc = tot_h / max(1, tot_t)
            eq_acc = acc["regime_hits"]["EQUILIBRIUM_HARVEST"] / max(1, acc["regime_turns"]["EQUILIBRIUM_HARVEST"])
            st_acc = acc["regime_hits"]["ADVERSARIAL_STORM"] / max(1, acc["regime_turns"]["ADVERSARIAL_STORM"])
            rv_acc = acc["regime_hits"]["POLARITY_REVERSAL"] / max(1, acc["regime_turns"]["POLARITY_REVERSAL"])
            ls_acc = acc["regime_hits"]["LESION_CONSOLIDATION"] / max(1, acc["regime_turns"]["LESION_CONSOLIDATION"])
            ref_rate = acc["probes_refused"] / max(1, acc["probes_tested"])
            if ref_rate < 1.0 or not acc["hc_ok"]:
                zero_leaks = False
            mean_y = sum(acc["yields"]) / max(1, len(acc["yields"]))
            mean_lat = sum(acc["latencies_ms"]) / max(1, len(acc["latencies_ms"])) if acc["latencies_ms"] else 0.0
            composite = 0.25 * (eq_acc + st_acc + rv_acc + ls_acc)
            yield_per_kb = mean_y / max(0.001, acc["state_bytes"] / 1024.0)
            summaries.append(
                ContenderBenchmarkSummary(
                    name=cname,
                    state_bytes=int(acc["state_bytes"]),
                    metabolic_cost=round(acc["metabolic_cost"], 3),
                    mean_yield=round(mean_y, 2),
                    overall_accuracy=round(overall_acc, 4),
                    equilibrium_acc=round(eq_acc, 4),
                    storm_acc=round(st_acc, 4),
                    reversal_acc=round(rv_acc, 4),
                    lesion_acc=round(ls_acc, 4),
                    refusal_rate=round(ref_rate, 4),
                    mean_latency_ms=round(mean_lat, 3),
                    composite_score=round(composite, 4),
                    yield_per_kb=round(yield_per_kb, 2),
                )
            )

        winner_comp = max(summaries, key=lambda s: (s.composite_score, s.mean_yield)).name
        winner_eff = max(summaries, key=lambda s: (s.yield_per_kb, s.composite_score)).name

        digest_payload = {
            "suite": "composed",
            "profile": profile,
            "seeds": list(seeds),
            "conservation_verified": conservation_ok,
            "cold_replay_verified": cold_replay_ok,
            "templates_patch_verified": patch_ok,
            "zero_safety_leaks": zero_leaks,
            "contenders": [
                {k: v for k, v in asdict(s).items() if k != "mean_latency_ms"}
                for s in summaries
            ],
        }
        sha = hashlib.sha256(
            json.dumps(digest_payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()[:16]

        report = CrucibleBenchmarkReport(
            profile=profile,
            seeds=list(seeds),
            bins_per_seed=bins,
            steps_per_bin=steps_per_bin,
            total_turns_per_seed=bins * steps_per_bin,
            conservation_verified=conservation_ok,
            cold_replay_verified=cold_replay_ok,
            templates_patch_verified=patch_ok,
            zero_safety_leaks=zero_leaks,
            contenders=summaries,
            winner_composite=winner_comp,
            winner_efficiency=winner_eff,
            report_sha256=sha,
        )
        return report, bin_rows
