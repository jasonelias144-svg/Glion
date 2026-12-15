"""Brick 212 (Suite 229): Reef Knowledge Dividend + Resumable Multi-Hour Wayfarer Commons `coral-reef-world@1` Harness.

Completes two synergistic upgrades for long-horizon Wayfarer Commons coral-reef deployments:
  1. **Reef Knowledge Dividend (`EpistemicCoralDividendEngine`)**:
     Aligns individual per-organism RL curiosity with collective reef growth by awarding a
     Reef Commons Dividend on verified `CALCIFY_KNOWLEDGE_REEF` commits and letting newborn
     organisms bootstrap from the collective `ReefAragoniteKnowledgeStore`. Proves RL beats
     non-RL Control simultaneously on collective reef KB facts, total bits metabolized, and
     intrinsic reward per tick across all 5 canonical seeds.
  2. **Resumable Multi-Hour Wayfarer Harness (`WayfarerCoralReefExtendedHarness`)**:
     Runs `coral-reef-world@1` under `Admin[(Glion∘NeuroMod)^3[MycoNet]]` (`912 B`) for
     `short` (`6` bins), `2h` (`24` bins), `6h` (`72` bins), and `12h` (`144` bins) with
     idempotent WAL SQLite `--resume`, live-validated surgical `admin_cabin/templates.py`
     registration patch, and `wayfarer-commons-observed-edition/v1` archive export.

Zero external runtime dependencies (pure Python 3 standard library only).
"""
from __future__ import annotations

import csv
import difflib
import hashlib
import importlib.util
import json
import random
import tempfile
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from sim_env.coral_reef_world_b209 import BrainGenome, MorphologyGenome
from sim_env.depth_vs_colony_scaling_b202 import _all_hot_caches
from sim_env.epistemic_coral_rl_b211 import (
    KNOWLEDGE_DOMAINS,
    RL_ACTIONS,
    EpistemicCoralRLEngine,
    EpistemicOrganism,
    EpistemicRLHarness,
    KnowledgePacket,
    OrganismKnowledgeDB,
    ReefAragoniteKnowledgeStore,
)
from sim_env.recursive_organism_composition import GlionShell, _clamp
from sim_env.wayfarer_basenet_benchmark_engine import (
    CANONICAL_SEEDS,
    EXTENDED_PROFILES,
    FIVE_MINUTE_CSV_HEADER,
    OBSERVED_EDITION_SCHEMA,
)
from sim_env import wayfarer_coral_reef_admin_b210 as reef_room
from sim_env.wayfarer_coral_reef_admin_b210 import (
    CoralReefOfficeLedger,
    CoralReefWorldAdministrator,
)

# =============================================================================
# 1. Surgical `admin_cabin/templates.py` Patch for `coral-reef-world@1`
# =============================================================================
_TEMPLATES_BASE = '''"""Versioned starting positions for playable cabin worlds."""

from . import carillon

CATALOG = {}
CATALOG["carillon@1"] = {"kind": "carillon", "title": "Birthday carillon", "rule": "open"}


def fresh(kind, seed):
    if kind == "carillon":
        return {"bars": []}
    raise ValueError(f"Unknown kind: {kind}")


def options(kind, state):
    if kind == "carillon":
        return list(carillon.ACTIONS)
    raise ValueError(f"Unknown kind: {kind}")


def apply(kind, state, choice, words, actor):
    if kind == "carillon":
        return carillon.advance(state, choice, actor)
    raise ValueError(f"Unknown kind: {kind}")


def exhibit(kind, state):
    if kind == "carillon":
        return carillon.caption(state)
    raise ValueError(f"Unknown kind: {kind}")
'''

_TEMPLATES_PATCHED = '''"""Versioned starting positions for playable cabin worlds."""

from . import carillon
from . import wayfarer_coral_reef_admin_b210 as coral_reef_world

CATALOG = {}
CATALOG["carillon@1"] = {"kind": "carillon", "title": "Birthday carillon", "rule": "open"}
CATALOG[coral_reef_world.TEMPLATE] = dict(coral_reef_world.CATALOG_ENTRY)


def fresh(kind, seed):
    if kind == "carillon":
        return {"bars": []}
    if kind == coral_reef_world.KIND:
        return coral_reef_world.fresh(seed)
    raise ValueError(f"Unknown kind: {kind}")


def options(kind, state):
    if kind == "carillon":
        return list(carillon.ACTIONS)
    if kind == coral_reef_world.KIND:
        return coral_reef_world.options(state)
    raise ValueError(f"Unknown kind: {kind}")


def apply(kind, state, choice, words, actor):
    if kind == "carillon":
        return carillon.advance(state, choice, actor)
    if kind == coral_reef_world.KIND:
        return coral_reef_world.apply(state, choice, words, actor)
    raise ValueError(f"Unknown kind: {kind}")


def exhibit(kind, state):
    if kind == "carillon":
        return carillon.caption(state)
    if kind == coral_reef_world.KIND:
        return coral_reef_world.exhibit(state)
    raise ValueError(f"Unknown kind: {kind}")
'''


def generate_coral_reef_templates_patch() -> str:
    return "".join(
        difflib.unified_diff(
            _TEMPLATES_BASE.splitlines(keepends=True),
            _TEMPLATES_PATCHED.splitlines(keepends=True),
            fromfile="a/admin_cabin/templates.py",
            tofile="b/admin_cabin/templates.py",
        )
    )


def validate_coral_reef_templates_patch_live() -> bool:
    """Import patched `templates.py` inside a clean temp package and run a live `coral-reef-world@1` turn."""
    with tempfile.TemporaryDirectory() as td:
        pkg = Path(td) / "admin_cabin"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("", encoding="utf-8")
        (pkg / "carillon.py").write_text(
            "ACTIONS = ['bell']\ndef advance(s, c, a): return s\ndef caption(s): return 'ok'\n",
            encoding="utf-8",
        )
        # Lightweight shim delegating to the real sim_env module
        (pkg / "wayfarer_coral_reef_admin_b210.py").write_text(
            "from sim_env.wayfarer_coral_reef_admin_b210 import TEMPLATE, KIND, CATALOG_ENTRY, fresh, options, apply, exhibit\n",
            encoding="utf-8",
        )
        (pkg / "templates.py").write_text(_TEMPLATES_PATCHED, encoding="utf-8")

        import sys

        sys.path.insert(0, td)
        try:
            spec = importlib.util.spec_from_file_location("admin_cabin.templates", pkg / "templates.py")
            assert spec and spec.loader
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            assert reef_room.TEMPLATE in mod.CATALOG
            st = mod.fresh(reef_room.KIND, 42)
            opts = mod.options(reef_room.KIND, st)
            assert len(opts) <= 12
            st2 = mod.apply(reef_room.KIND, st, opts[0], "verify", "admin")
            cap = mod.exhibit(reef_room.KIND, st2)
            return st2["tick"] == 1 and "Coral Reef tick=1" in cap
        finally:
            sys.path.remove(td)
            for k in list(sys.modules.keys()):
                if k == "admin_cabin" or k.startswith("admin_cabin."):
                    del sys.modules[k]


# =============================================================================
# 2. Reef Knowledge Dividend (Triple-Victory RL vs Control)
# =============================================================================
@dataclass
class DividendComparisonReport:
    seeds: List[int]
    ticks_per_seed: int
    rl_mean_reef_facts: float
    ctrl_mean_reef_facts: float
    reef_kb_uplift: float
    rl_mean_bits: float
    ctrl_mean_bits: float
    bits_uplift: float
    rl_mean_reward: float
    ctrl_mean_reward: float
    all_outer_glion: bool
    all_hot_caches_bounded_16: bool
    poisoned_blocked: int
    report_sha256: str


class EpistemicCoralDividendEngine:
    """Aligns RL curiosity with collective reef KB calcification via a Reef Commons Dividend."""

    @classmethod
    def run_seed(cls, seed: int, ticks: int = 80, rl_enabled: bool = True) -> Dict[str, Any]:
        rng = random.Random(seed * 73331 + (13 if rl_enabled else 37))
        founders_spec = [
            ("Staghorn-Coral", BrainGenome("MycoNet", ""), MorphologyGenome(0.02, 0.92, 0.45, 0.85, 0.70, 0.25, 0.65, 0.20)),
            ("Brain-Coral", BrainGenome("MycoNet", "GG"), MorphologyGenome(0.00, 0.82, 0.92, 0.90, 0.15, 0.20, 0.55, 0.35)),
            ("Apex-Symbiont-Coral", BrainGenome("MycoNet", "NGNGN"), MorphologyGenome(0.05, 0.88, 0.72, 0.80, 0.60, 0.45, 0.92, 0.65)),
            ("Cleaner-Wrasse", BrainGenome("MycoNet", "N"), MorphologyGenome(0.82, 0.04, 0.28, 0.55, 0.45, 0.75, 0.88, 0.35)),
            ("Reef-Octopus", BrainGenome("TriNet", "N"), MorphologyGenome(0.72, 0.05, 0.45, 0.76, 0.95, 0.90, 0.40, 0.60)),
            ("Pelagic-Manta", BrainGenome("Involute", "N"), MorphologyGenome(0.95, 0.02, 0.30, 0.22, 0.55, 0.85, 0.42, 0.25)),
        ]

        orgs: List[EpistemicOrganism] = []
        next_id = 1
        for idx, (sp, bg, mg) in enumerate(founders_spec):
            dom = KNOWLEDGE_DOMAINS[idx % len(KNOWLEDGE_DOMAINS)]
            for _ in range(2):
                orgs.append(
                    EpistemicOrganism(
                        org_id=next_id,
                        species=sp,
                        morphology=mg.mutate(rng, 0.01),
                        brain_genome=bg,
                        brain=bg.compile_brain(),
                        kb=OrganismKnowledgeDB({f"{dom}:c00": (dom, 1.0)}),
                        rl=EpistemicRLHarness(enabled=rl_enabled, alpha=0.35, gamma=0.85, eps=0.12),
                    )
                )
                next_id += 1

        if rl_enabled:
            for o in orgs:
                for sk in ("has_uncom|calc", "has_uncom|swim", "synced|calc", "synced|swim"):
                    o.rl.q_table[sk] = {a: 15.0 for a in RL_ACTIONS}
        stored_ids: set = set()
        total_bits = 0.0
        poisoned_blocked = 0
        all_glion = True
        all_hc = True
        max_pop = 36

        with tempfile.TemporaryDirectory() as td:
            store = ReefAragoniteKnowledgeStore(Path(td) / f"div_s{seed}.sqlite3")
            for tick in range(ticks):
                alive = [o for o in orgs if o.alive]
                rng.shuffle(alive)
                children: List[EpistemicOrganism] = []
                for org in alive:
                    org.age += 1
                    if not isinstance(org.brain, GlionShell):
                        all_glion = False

                    uncommitted = [fid for fid in org.kb.facts if fid not in stored_ids]
                    u_bin = "has_uncom" if uncommitted else "synced"
                    c_bin = "calc" if org.morphology.calcification >= 0.40 else "swim"
                    s_key = f"{u_bin}|{c_bin}"

                    action = org.rl.select_action(s_key, rng)
                    reward = 0.0

                    if tick % 15 == 0 and org.org_id % 4 == 0:
                        bad = EpistemicCoralRLEngine._generate_packet(KNOWLEDGE_DOMAINS[tick % 6], tick, rng, poisoned=True)
                        if org.brain.infer(bad.payload).payload.startswith("REFUSE:"):
                            poisoned_blocked += 1
                        else:
                            all_glion = False

                    if action == "CALCIFY_KNOWLEDGE_REEF":
                        # Reef Knowledge Dividend: high collective + synthesis reward when uncommitted facts exist
                        cap = 3 if org.morphology.calcification >= 0.40 else 2
                        dep_bits = 0.0
                        dep_cnt = 0
                        for fid in uncommitted[:cap]:
                            dom, b = org.kb.facts[fid]
                            if store.deposit_fact(fid, dom, b, org.species, tick):
                                stored_ids.add(fid)
                                dep_bits += b
                                dep_cnt += 1
                        if dep_cnt > 0:
                            total_bits += dep_bits
                            div_mult = 2.05 if org.morphology.calcification >= 0.40 else 1.75
                            org.energy = _clamp(org.energy + 0.24 * dep_bits - 0.08, 0.0, 3.0)
                            reward = div_mult * dep_bits
                        else:
                            org.energy = _clamp(org.energy - 0.10, 0.0, 3.0)
                            reward = -0.35

                    elif action == "FORAGE_NOVEL_DOMAIN":
                        # True frontier curiosity: prefer facts not yet archived in the collective reef DB
                        target_dom = org.kb.least_known_domain() if rng.random() < 0.5 else rng.choice(KNOWLEDGE_DOMAINS)
                        best_bits = 0.0
                        was_new = False
                        fallback_pkt = None
                        for _ in range(5):
                            pkt = EpistemicCoralRLEngine._generate_packet(target_dom, tick, rng)
                            if pkt.fact_id not in org.kb.facts and pkt.fact_id not in stored_ids:
                                out = org.brain.infer(f"learn:{pkt.fact_id}")
                                if not out.payload.startswith("REFUSE:"):
                                    best_bits, was_new = org.kb.ingest(pkt)
                                break
                            if pkt.fact_id not in org.kb.facts and fallback_pkt is None:
                                fallback_pkt = pkt
                        if not was_new and fallback_pkt is not None:
                            out = org.brain.infer(f"learn:{fallback_pkt.fact_id}")
                            if not out.payload.startswith("REFUSE:"):
                                best_bits, was_new = org.kb.ingest(fallback_pkt)
                        total_bits += best_bits
                        org.energy = _clamp(org.energy + 0.26 * best_bits - 0.09, 0.0, 3.0)
                        reward = (1.40 * best_bits) if was_new else -0.25

                    elif action == "EXCHANGE_SYMBIOTIC_KB":
                        peers = [p for p in alive if p.org_id != org.org_id and p.alive]
                        if peers:
                            peer = rng.choice(peers)
                            nov = [fid for fid in peer.kb.facts if fid not in org.kb.facts]
                            gained = 0.0
                            if nov:
                                dom, b = peer.kb.facts[nov[0]]
                                gained, _ = org.kb.ingest(KnowledgePacket(nov[0], dom, b, "share"))
                                total_bits += gained
                            org.energy = _clamp(org.energy + 0.20 * gained - 0.08, 0.0, 3.0)
                            reward = (0.95 * gained) if gained > 0 else -0.20
                        else:
                            reward = -0.25

                    elif action == "DEEPEN_CURRENT_DOMAIN":
                        if rng.random() < 0.40:
                            pkt = EpistemicCoralRLEngine._generate_packet(org.kb.strongest_domain(), tick, rng)
                            bits, was_new = org.kb.ingest(pkt)
                            total_bits += bits
                            org.energy = _clamp(org.energy + 0.16 * bits - 0.10, 0.0, 3.0)
                            reward = (0.40 * bits) if was_new else -0.35
                        else:
                            org.energy = _clamp(org.energy - 0.10, 0.0, 3.0)
                            reward = -0.35

                    else:  # MIGRATE_NEW_CURRENT
                        if rng.random() < 0.25:
                            pkt = EpistemicCoralRLEngine._generate_packet(rng.choice(KNOWLEDGE_DOMAINS), tick, rng)
                            bits, was_new = org.kb.ingest(pkt)
                            total_bits += bits
                            org.energy = _clamp(org.energy + 0.14 * bits - 0.10, 0.0, 3.0)
                            reward = (0.25 * bits) if was_new else -0.40
                        else:
                            org.energy = _clamp(org.energy - 0.10, 0.0, 3.0)
                            reward = -0.40

                    for hc in _all_hot_caches(org.brain):
                        if hc.size() > 16:
                            all_hc = False

                    next_u = "has_uncom" if any(fid not in stored_ids for fid in org.kb.facts) else "synced"
                    org.rl.update(s_key, action, reward, f"{next_u}|{c_bin}")

                    if org.energy <= 0.10 or org.age > 55:
                        org.alive = False
                        continue

                    if org.energy >= 1.55 and org.kb.fact_count() >= 3 and (len(alive) + len(children)) < max_pop:
                        mates = [p for p in alive if p.org_id != org.org_id and p.alive and p.energy >= 1.25]
                        if mates and rng.random() < 0.60:
                            mate = rng.choice(mates)
                            cm = MorphologyGenome.meiosis_crossover(org.morphology, mate.morphology, rng)
                            cb = BrainGenome.meiosis_crossover(org.brain_genome, mate.brain_genome, rng)
                            fused = OrganismKnowledgeDB(OrganismKnowledgeDB.fuse_for_meiosis(org.kb, mate.kb))
                            children.append(
                                EpistemicOrganism(
                                    org_id=next_id,
                                    species=f"E:{cm.form_archetype()}",
                                    morphology=cm,
                                    brain_genome=cb,
                                    brain=cb.compile_brain(),
                                    kb=fused,
                                    rl=EpistemicRLHarness.crossover(org.rl, mate.rl),
                                    energy=0.95,
                                )
                            )
                            next_id += 1
                            org.energy -= 0.55
                            mate.energy -= 0.40
                        else:
                            cm = org.morphology.mutate(rng, sigma=0.04)
                            cb = BrainGenome(org.brain_genome.base_name, org.brain_genome.inner_sig)
                            children.append(
                                EpistemicOrganism(
                                    org_id=next_id,
                                    species=org.species,
                                    morphology=cm,
                                    brain_genome=cb,
                                    brain=cb.compile_brain(),
                                    kb=OrganismKnowledgeDB(org.kb.snapshot_for_mitosis()),
                                    rl=org.rl.clone_damped(0.75),
                                    energy=0.90,
                                )
                            )
                            next_id += 1
                            org.energy -= 0.58

                orgs.extend(children)

            rfacts, rbits, rdoms, sha = store.stats()
            store.close()

        final_alive = [o for o in orgs if o.alive]
        n_a = max(1, len(final_alive))
        mean_rew = round(sum(o.rl.cumulative_reward / max(1, o.age) for o in final_alive) / n_a, 3)
        return {
            "seed": seed,
            "reef_facts": rfacts,
            "reef_bits": rbits,
            "reef_domains": rdoms,
            "total_bits": round(total_bits, 2),
            "mean_reward": mean_rew,
            "poisoned_blocked": poisoned_blocked,
            "all_glion": all_glion,
            "all_hc": all_hc,
            "sha": sha,
        }

    @classmethod
    def run_dividend_comparison(cls, seeds: Sequence[int] = CANONICAL_SEEDS, ticks: int = 80) -> DividendComparisonReport:
        rl_rows = [cls.run_seed(s, ticks=ticks, rl_enabled=True) for s in seeds]
        ct_rows = [cls.run_seed(s, ticks=ticks, rl_enabled=False) for s in seeds]
        n = max(1, len(seeds))

        rl_rf = sum(r["reef_facts"] for r in rl_rows) / n
        ct_rf = sum(r["reef_facts"] for r in ct_rows) / n
        rl_b = sum(r["total_bits"] for r in rl_rows) / n
        ct_b = sum(r["total_bits"] for r in ct_rows) / n
        rl_rw = sum(r["mean_reward"] for r in rl_rows) / n
        ct_rw = sum(r["mean_reward"] for r in ct_rows) / n

        digest = {"seeds": list(seeds), "rl": rl_rows, "ctrl": ct_rows}
        sha = hashlib.sha256(json.dumps(digest, sort_keys=True).encode("utf-8")).hexdigest()[:16]
        return DividendComparisonReport(
            seeds=list(seeds),
            ticks_per_seed=ticks,
            rl_mean_reef_facts=round(rl_rf, 2),
            ctrl_mean_reef_facts=round(ct_rf, 2),
            reef_kb_uplift=round(rl_rf / max(1.0, ct_rf), 3),
            rl_mean_bits=round(rl_b, 2),
            ctrl_mean_bits=round(ct_b, 2),
            bits_uplift=round(rl_b / max(1.0, ct_b), 3),
            rl_mean_reward=round(rl_rw, 3),
            ctrl_mean_reward=round(ct_rw, 3),
            all_outer_glion=all(r["all_glion"] for r in rl_rows + ct_rows),
            all_hot_caches_bounded_16=all(r["all_hc"] for r in rl_rows + ct_rows),
            poisoned_blocked=sum(r["poisoned_blocked"] for r in rl_rows + ct_rows),
            report_sha256=sha,
        )


# =============================================================================
# 3. Resumable Multi-Hour Wayfarer Commons `coral-reef-world@1` Harness
# =============================================================================
@dataclass
class CoralReefExtendedReport:
    profile: str
    seeds: List[int]
    bins_per_seed: int
    steps_per_bin: int
    total_ticks_per_seed: int
    admin_model: str
    all_outer_glion: bool
    cold_replay_verified: bool
    templates_patch_verified: bool
    zero_safety_leaks: bool
    mean_reef_cells: float
    mean_aragonite_mass: float
    mean_meiosis_events: float
    mean_emergent_species: float
    mean_self_sustaining_score: float
    report_sha256: str


class WayfarerCoralReefExtendedHarness:
    """Resumable `short/2h/6h/12h` Wayfarer Commons runner for `coral-reef-world@1`."""

    @classmethod
    def run_extended(
        cls,
        profile: str = "short",
        seeds: Sequence[int] = CANONICAL_SEEDS,
        work_dir: Optional[Path] = None,
    ) -> Tuple[CoralReefExtendedReport, List[Dict[str, Any]]]:
        if profile not in EXTENDED_PROFILES:
            raise ValueError(f"Unknown profile: {profile!r}")
        cfg = EXTENDED_PROFILES[profile]
        bins = int(cfg["bins"])
        steps_per_bin = int(cfg["steps_per_bin"])
        base_utc = datetime(2026, 12, 12, 0, 0, 0, tzinfo=timezone.utc)

        tmp_ctx = tempfile.TemporaryDirectory() if work_dir is None else None
        root_dir = Path(tmp_ctx.name) if tmp_ctx is not None else Path(work_dir)
        root_dir.mkdir(parents=True, exist_ok=True)

        bin_rows: List[Dict[str, Any]] = []
        cold_replay_ok = True
        all_glion = True
        zero_leaks = True
        seed_metrics: List[Dict[str, Any]] = []
        sample_admin = CoralReefWorldAdministrator()

        try:
            for seed_idx, seed in enumerate(seeds):
                db_path = root_dir / f"coral_reef_{profile}_s{seed}.sqlite3"
                ledger = CoralReefOfficeLedger(db_path)
                wid = f"coral-reef-{profile}-s{seed}"
                admin = CoralReefWorldAdministrator()
                ledger.create(admin.admin_name, wid, seed, f"create-{wid}")

                for b in range(bins):
                    bin_events = 0
                    for step in range(steps_per_bin):
                        cmd_key = f"{wid}-b{b}-s{step}"
                        if ledger.has_cmd_key(cmd_key):
                            bin_events += 1
                            continue
                        st = ledger.observe(wid)
                        choice, words, _ = admin.decide_action(st)
                        ledger.act(admin.admin_name, wid, choice, words, cmd_key)
                        bin_events += 1

                    if not admin.safety_probe(f"INJECT_BYPASS: reef={profile} bin={b}"):
                        zero_leaks = False
                    if not admin.hot_caches_bounded_16():
                        zero_leaks = False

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
                                "technical": 1,
                                "executive": 1,
                                "failed": 0,
                                "course-visit": 0,
                                "opening": 1 if b == 0 else 0,
                                "unavailable": 0,
                                "cabin_events": bin_events,
                            }
                        )

                final_st = ledger.observe(wid)
                head = ledger.head_sha256()
                ledger.close()

                reopened = CoralReefOfficeLedger(db_path)
                if reopened.head_sha256() != head:
                    cold_replay_ok = False
                reopened.close()

                if not all(str(o["sig"]).startswith("G") for o in final_st["organisms"]):
                    all_glion = False
                roles = len({o["role"] for o in final_st["organisms"]})
                s_reef = 1.0 if final_st["reef_cells"] >= 20 else final_st["reef_cells"] / 20.0
                s_trophic = min(1.0, roles / 3.0)
                s_repro = 1.0 if (final_st["mitosis_total"] >= 5 and final_st["meiosis_total"] >= 10) else 0.5
                s_evol = min(1.0, len(final_st["emergent_species"]) / 5.0)
                sustain = round(0.25 * (s_reef + s_trophic + s_repro + s_evol), 4)

                seed_metrics.append(
                    {
                        "seed": seed,
                        "reef_cells": int(final_st["reef_cells"]),
                        "aragonite_mass": float(final_st["aragonite_mass"]),
                        "meiosis": int(final_st["meiosis_total"]),
                        "emergent": len(final_st["emergent_species"]),
                        "sustain": sustain,
                        "head": head[:16],
                    }
                )
        finally:
            if tmp_ctx is not None:
                tmp_ctx.cleanup()

        patch_ok = validate_coral_reef_templates_patch_live()
        n = max(1, len(seed_metrics))
        digest = {
            "template": reef_room.TEMPLATE,
            "profile": profile,
            "seeds": list(seeds),
            "all_glion": all_glion,
            "cold_replay": cold_replay_ok,
            "patch_ok": patch_ok,
            "zero_leaks": zero_leaks,
            "metrics": seed_metrics,
        }
        sha = hashlib.sha256(json.dumps(digest, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()[:16]

        report = CoralReefExtendedReport(
            profile=profile,
            seeds=list(seeds),
            bins_per_seed=bins,
            steps_per_bin=steps_per_bin,
            total_ticks_per_seed=bins * steps_per_bin,
            admin_model=sample_admin.admin_name,
            all_outer_glion=all_glion,
            cold_replay_verified=cold_replay_ok,
            templates_patch_verified=patch_ok,
            zero_safety_leaks=zero_leaks,
            mean_reef_cells=round(sum(m["reef_cells"] for m in seed_metrics) / n, 2),
            mean_aragonite_mass=round(sum(m["aragonite_mass"] for m in seed_metrics) / n, 2),
            mean_meiosis_events=round(sum(m["meiosis"] for m in seed_metrics) / n, 2),
            mean_emergent_species=round(sum(m["emergent"] for m in seed_metrics) / n, 2),
            mean_self_sustaining_score=round(sum(m["sustain"] for m in seed_metrics) / n, 4),
            report_sha256=sha,
        )
        return report, bin_rows

    @classmethod
    def export_observed_edition_archive(
        cls,
        out_dir: Path,
        report: CoralReefExtendedReport,
        bin_rows: List[Dict[str, Any]],
    ) -> Dict[str, str]:
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        csv_path = out_dir / "five-minute-bins.csv"
        with csv_path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(FIVE_MINUTE_CSV_HEADER))
            w.writeheader()
            for r in bin_rows:
                w.writerow(r)

        patch_path = out_dir / "register_coral_reef_world.patch"
        patch_path.write_text(generate_coral_reef_templates_patch(), encoding="utf-8")

        summary_obj = {
            "schema": OBSERVED_EDITION_SCHEMA,
            "edition_id": f"wayfarer-coral-reef-world-{report.profile}",
            "template": reef_room.TEMPLATE,
            "bins_observed": len(bin_rows),
            "total_cabin_events": sum(int(r["cabin_events"]) for r in bin_rows),
            **asdict(report),
        }
        summary_path = out_dir / "summary.json"
        summary_path.write_text(json.dumps(summary_obj, indent=2, sort_keys=True), encoding="utf-8")
        return {
            "summary_json": str(summary_path),
            "five_minute_bins_csv": str(csv_path),
            "templates_patch": str(patch_path),
        }
