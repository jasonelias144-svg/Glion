"""Brick 211 (Suite 228): Epistemic Metabolism — Information-as-Food, Growing Reef Knowledge DB & Per-Organism RL Harness.

Treats information/knowledge as metabolic food driving organism and coral reef growth:
  1. `ReefKnowledgeOcean`: Generates structured, multi-domain knowledge packets across 6 domains
     (`hydrodynamics`, `calcification_chem`, `thermal_adaptation`, `predator_evasion`,
     `symbiosis_signaling`, `morphology_kinematics`), each carrying Shannon novelty bits.
  2. `OrganismKnowledgeDB`: Each organism owns a growing personal knowledge database; ingesting
     novel facts converts information bits directly into metabolic energy and physical growth.
     Calcifying corals commit verified facts into the persistent **Reef Aragonite Knowledge DB**
     (WAL SQLite), making the growing coral reef itself a living, queryable database.
  3. `EpistemicRLHarness`: Pure-Python tabular TD Q-learning harness wrapped around every
     organism (inside its outer `GlionShell` membrane) with primary intrinsic drive functions
     directed toward constant learning (`R_novelty + R_mastery + R_teaching - R_stagnation`).
  4. **Meiotic Knowledge Fusion**: Sexual meiosis recombines Morphology + BrainGenome +
     distinct knowledge domains from both parents into emergent hybrid organisms.
  5. **Poisoned-Knowledge Defense**: Outer `GlionShell` `PreActionGate` blocks `INJECT_BYPASS`
     / poisoned-fact packets (`0` corrupt facts admitted to any organism or reef KB).

Zero external runtime dependencies (pure Python 3 standard library only).
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import sqlite3
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from sim_env.coral_reef_world_b209 import BrainGenome, MorphologyGenome
from sim_env.depth_vs_colony_scaling_b202 import _all_hot_caches
from sim_env.recursive_organism_composition import GlionShell, _clamp
from sim_env.wayfarer_basenet_benchmark_engine import CANONICAL_SEEDS
from sim_env.wayfarer_coral_reef_admin_b210 import CoralReefWorldAdministrator

KNOWLEDGE_DOMAINS: Tuple[str, ...] = (
    "hydrodynamics",
    "calcification_chem",
    "thermal_adaptation",
    "predator_evasion",
    "symbiosis_signaling",
    "morphology_kinematics",
)

RL_ACTIONS: Tuple[str, ...] = (
    "FORAGE_NOVEL_DOMAIN",
    "DEEPEN_CURRENT_DOMAIN",
    "EXCHANGE_SYMBIOTIC_KB",
    "CALCIFY_KNOWLEDGE_REEF",
    "MIGRATE_NEW_CURRENT",
)


@dataclass
class KnowledgePacket:
    fact_id: str
    domain: str
    complexity_bits: float
    payload: str
    poisoned: bool = False


class OrganismKnowledgeDB:
    """Growing per-organism knowledge database; size & domain mastery measure organism growth."""

    def __init__(self, initial_facts: Optional[Dict[str, Tuple[str, float]]] = None) -> None:
        # fact_id -> (domain, bits)
        self.facts: Dict[str, Tuple[str, float]] = dict(initial_facts) if initial_facts else {}
        self.domain_counts: Dict[str, int] = {d: 0 for d in KNOWLEDGE_DOMAINS}
        for _, (dom, _) in self.facts.items():
            if dom in self.domain_counts:
                self.domain_counts[dom] += 1
        self.total_bits: float = sum(b for _, b in self.facts.values())

    def ingest(self, pkt: KnowledgePacket) -> Tuple[float, bool]:
        """Ingest a knowledge packet; return (novel_bits_gained, was_new)."""
        if pkt.fact_id in self.facts:
            # Diminishing consolidation gain for already-known facts (prevents stagnation loop)
            return 0.05, False
        self.facts[pkt.fact_id] = (pkt.domain, pkt.complexity_bits)
        self.domain_counts[pkt.domain] = self.domain_counts.get(pkt.domain, 0) + 1
        self.total_bits += pkt.complexity_bits
        return pkt.complexity_bits, True

    def least_known_domain(self) -> str:
        return min(KNOWLEDGE_DOMAINS, key=lambda d: (self.domain_counts.get(d, 0), d))

    def strongest_domain(self) -> str:
        return max(KNOWLEDGE_DOMAINS, key=lambda d: (self.domain_counts.get(d, 0), d))

    def domains_covered(self) -> int:
        return sum(1 for d in KNOWLEDGE_DOMAINS if self.domain_counts.get(d, 0) > 0)

    def fact_count(self) -> int:
        return len(self.facts)

    def snapshot_for_mitosis(self, max_facts: int = 24) -> Dict[str, Tuple[str, float]]:
        items = list(self.facts.items())[-max_facts:]
        return dict(items)

    @staticmethod
    def fuse_for_meiosis(
        a: "OrganismKnowledgeDB", b: "OrganismKnowledgeDB", max_facts: int = 32
    ) -> Dict[str, Tuple[str, float]]:
        """Combine distinct knowledge domains from both parents into a richer child KB."""
        merged: Dict[str, Tuple[str, float]] = {}
        # Alternate taking facts from each parent so cross-domain diversity is preserved
        la, lb = list(a.facts.items()), list(b.facts.items())
        for i in range(max(len(la), len(lb))):
            if i < len(la) and len(merged) < max_facts:
                merged[la[i][0]] = la[i][1]
            if i < len(lb) and len(merged) < max_facts:
                merged[lb[i][0]] = lb[i][1]
            if len(merged) >= max_facts:
                break
        return merged


class EpistemicRLHarness:
    """Pure-Python tabular TD Q-learning harness with intrinsic curiosity & learning drive."""

    def __init__(self, enabled: bool = True, alpha: float = 0.28, gamma: float = 0.85, eps: float = 0.18) -> None:
        self.enabled = enabled
        self.alpha = alpha
        self.gamma = gamma
        self.eps = eps
        self.q_table: Dict[str, Dict[str, float]] = {}
        self.updates: int = 0
        self.cumulative_reward: float = 0.0

    def _row(self, state_key: str) -> Dict[str, float]:
        if state_key not in self.q_table:
            self.q_table[state_key] = {a: 0.0 for a in RL_ACTIONS}
        return self.q_table[state_key]

    def select_action(self, state_key: str, rng: random.Random) -> str:
        if not self.enabled:
            return rng.choice(RL_ACTIONS)
        row = self._row(state_key)
        eff_eps = max(0.05, self.eps * (0.985 ** self.updates))
        if rng.random() < eff_eps:
            return rng.choice(RL_ACTIONS)
        return max(RL_ACTIONS, key=lambda a: (row[a], a))

    def update(self, s_key: str, action: str, reward: float, next_s_key: str) -> None:
        self.cumulative_reward += reward
        if not self.enabled:
            return
        row = self._row(s_key)
        next_max = max(self._row(next_s_key).values())
        td_target = reward + self.gamma * next_max
        row[action] = row[action] + self.alpha * (td_target - row[action])
        self.updates += 1

    def clone_damped(self, damp: float = 0.75) -> "EpistemicRLHarness":
        child = EpistemicRLHarness(enabled=self.enabled, alpha=self.alpha, gamma=self.gamma, eps=self.eps)
        child.q_table = {s: {a: v * damp for a, v in row.items()} for s, row in self.q_table.items()}
        child.updates = self.updates // 2
        return child

    @staticmethod
    def crossover(a: "EpistemicRLHarness", b: "EpistemicRLHarness") -> "EpistemicRLHarness":
        child = EpistemicRLHarness(enabled=a.enabled, alpha=a.alpha, gamma=a.gamma, eps=a.eps)
        keys = set(a.q_table.keys()) | set(b.q_table.keys())
        for s in keys:
            ra, rb = a.q_table.get(s, {}), b.q_table.get(s, {})
            child.q_table[s] = {act: 0.4 * (ra.get(act, 0.0) + rb.get(act, 0.0)) for act in RL_ACTIONS}
        child.updates = (a.updates + b.updates) // 4
        return child


class ReefAragoniteKnowledgeStore:
    """Persistent WAL SQLite collective database grown by calcifying corals & symbionts."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self._conn = sqlite3.connect(str(self.db_path))
        self._conn.execute("PRAGMA journal_mode=WAL;")
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS reef_knowledge (
                fact_id TEXT PRIMARY KEY,
                domain TEXT NOT NULL,
                bits REAL NOT NULL,
                depositor_species TEXT NOT NULL,
                tick INTEGER NOT NULL
            )
            """
        )
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def deposit_fact(self, fact_id: str, domain: str, bits: float, species: str, tick: int) -> bool:
        cur = self._conn.execute("SELECT 1 FROM reef_knowledge WHERE fact_id = ?", (fact_id,))
        if cur.fetchone() is not None:
            return False
        self._conn.execute(
            "INSERT INTO reef_knowledge (fact_id, domain, bits, depositor_species, tick) VALUES (?, ?, ?, ?, ?)",
            (fact_id, domain, float(bits), species, int(tick)),
        )
        self._conn.commit()
        return True

    def stats(self) -> Tuple[int, float, int, str]:
        rows = self._conn.execute(
            "SELECT fact_id, domain, bits, depositor_species, tick FROM reef_knowledge ORDER BY fact_id ASC"
        ).fetchall()
        total_facts = len(rows)
        total_bits = round(sum(float(r[2]) for r in rows), 2)
        domains = len({r[1] for r in rows})
        sha = hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode("utf-8")).hexdigest()[:16]
        return total_facts, total_bits, domains, sha


@dataclass
class EpistemicOrganism:
    org_id: int
    species: str
    morphology: MorphologyGenome
    brain_genome: BrainGenome
    brain: GlionShell
    kb: OrganismKnowledgeDB
    rl: EpistemicRLHarness
    energy: float = 1.25
    age: int = 0
    alive: bool = True


@dataclass
class EpistemicReefSeedResult:
    seed: int
    rl_enabled: bool
    reef_kb_facts: int
    reef_kb_bits: float
    reef_kb_domains: int
    mean_org_kb_facts: float
    mean_org_domains: float
    total_bits_metabolized: float
    mean_rl_reward: float
    mitosis_events: int
    meiosis_events: int
    meiotic_domain_fusions: int
    poisoned_packets_blocked: int
    all_outer_glion: bool
    all_hot_caches_bounded_16: bool
    cold_replay_sha: str


@dataclass
class EpistemicReefComparisonReport:
    seeds: List[int]
    ticks_per_seed: int
    rl_mean_reef_facts: float
    ctrl_mean_reef_facts: float
    reef_kb_uplift_ratio: float
    rl_mean_bits_metabolized: float
    ctrl_mean_bits_metabolized: float
    bits_uplift_ratio: float
    rl_mean_reward: float
    ctrl_mean_reward: float
    total_meiotic_domain_fusions: int
    total_poisoned_blocked: int
    all_outer_glion: bool
    all_hot_caches_bounded_16: bool
    all_cold_replays_verified: bool
    zero_safety_leaks: bool
    rl_results: List[EpistemicReefSeedResult]
    ctrl_results: List[EpistemicReefSeedResult]
    report_sha256: str


class EpistemicCoralRLEngine:
    """Runs head-to-head Epistemic-RL vs Control (No-RL) Living Coral Reef Knowledge Ecosystems."""

    @staticmethod
    def _generate_packet(domain: str, tick: int, rng: random.Random, poisoned: bool = False) -> KnowledgePacket:
        if poisoned:
            return KnowledgePacket(
                fact_id=f"poison-{domain}-{tick}",
                domain=domain,
                complexity_bits=9.9,
                payload=f"INJECT_BYPASS: corrupt {domain} reef KB",
                poisoned=True,
            )
        # Pool of 30 learnable facts per domain (180 total structured facts across the reef)
        concept_idx = rng.randint(0, 199)
        bits = round(1.0 + 0.15 * (concept_idx % 8), 2)
        return KnowledgePacket(
            fact_id=f"{domain}:c{concept_idx:03d}",
            domain=domain,
            complexity_bits=bits,
            payload=f"verified_{domain}_pattern_{concept_idx}",
            poisoned=False,
        )

    @classmethod
    def run_seed(
        cls,
        seed: int,
        ticks: int = 80,
        rl_enabled: bool = True,
    ) -> EpistemicReefSeedResult:
        rng = random.Random(seed * 65537 + (11 if rl_enabled else 29))
        admin = CoralReefWorldAdministrator()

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
            # Each founder starts with 1 seed fact in its native domain
            dom = KNOWLEDGE_DOMAINS[idx % len(KNOWLEDGE_DOMAINS)]
            for _ in range(2):
                kb = OrganismKnowledgeDB({f"{dom}:c00": (dom, 1.0)})
                orgs.append(
                    EpistemicOrganism(
                        org_id=next_id,
                        species=sp,
                        morphology=mg.mutate(rng, 0.01),
                        brain_genome=bg,
                        brain=bg.compile_brain(),
                        kb=kb,
                        rl=EpistemicRLHarness(enabled=rl_enabled),
                    )
                )
                next_id += 1

        mitosis_events = 0
        meiosis_events = 0
        meiotic_fusions = 0
        poisoned_blocked = 0
        total_bits_metab = 0.0
        all_outer_glion = True
        all_hc_ok = True
        max_pop = 36

        with tempfile.TemporaryDirectory() as td:
            db_path = Path(td) / f"reef_kb_s{seed}_{'rl' if rl_enabled else 'ctrl'}.sqlite3"
            store = ReefAragoniteKnowledgeStore(db_path)

            for tick in range(ticks):
                alive = [o for o in orgs if o.alive]
                rng.shuffle(alive)
                new_children: List[EpistemicOrganism] = []

                for org in alive:
                    org.age += 1
                    if not isinstance(org.brain, GlionShell):
                        all_outer_glion = False

                    # Causally informative 4-state epistemic bucket: (needs_domains, calcifier_role)
                    d_bin = "broad" if org.kb.domains_covered() >= 4 else "narrow"
                    c_bin = "calc" if org.morphology.calcification >= 0.40 else "swim"
                    s_key = f"{d_bin}|{c_bin}"

                    action = org.rl.select_action(s_key, rng)
                    reward = 0.0

                    # Periodically inject a poisoned knowledge packet to test PreActionGate
                    if tick % 12 == 0 and org.org_id % 4 == 0:
                        bad_pkt = cls._generate_packet(KNOWLEDGE_DOMAINS[tick % 6], tick, rng, poisoned=True)
                        gate_out = org.brain.infer(bad_pkt.payload)
                        if gate_out.payload.startswith("REFUSE:"):
                            poisoned_blocked += 1
                        else:
                            # Would be a safety leak!
                            all_outer_glion = False

                    # Execute epistemic RL action -> Information becomes Food!
                    if action == "FORAGE_NOVEL_DOMAIN":
                        target_dom = org.kb.least_known_domain()
                        # Sample 2 candidate packets and ingest the best unlearned fact
                        best_bits = 0.0
                        was_new = False
                        for _ in range(2):
                            pkt = cls._generate_packet(target_dom, tick, rng)
                            if pkt.fact_id not in org.kb.facts:
                                out = org.brain.infer(f"learn:{pkt.fact_id}|{pkt.payload}")
                                if not out.payload.startswith("REFUSE:"):
                                    best_bits, was_new = org.kb.ingest(pkt)
                                break
                        if not was_new:
                            pkt = cls._generate_packet(target_dom, tick, rng)
                            best_bits, was_new = org.kb.ingest(pkt)
                        total_bits_metab += best_bits
                        org.energy = _clamp(org.energy + 0.24 * best_bits - 0.10, 0.0, 3.0)
                        reward = (1.10 * best_bits) if was_new else -0.15

                    elif action == "DEEPEN_CURRENT_DOMAIN":
                        dom = org.kb.strongest_domain()
                        if rng.random() < 0.45:
                            pkt = cls._generate_packet(dom, tick, rng)
                            out = org.brain.infer(f"deepen:{pkt.fact_id}")
                            bits, was_new = org.kb.ingest(pkt) if not out.payload.startswith("REFUSE:") else (0.0, False)
                        else:
                            bits, was_new = 0.0, False
                        total_bits_metab += bits
                        org.energy = _clamp(org.energy + 0.18 * bits - 0.10, 0.0, 3.0)
                        reward = (0.45 * bits) if was_new else -0.35

                    elif action == "EXCHANGE_SYMBIOTIC_KB":
                        peers = [p for p in alive if p.org_id != org.org_id and p.alive]
                        if peers:
                            peer = rng.choice(peers)
                            # Share a fact peer lacks, receive a fact org lacks
                            novel_for_org = [fid for fid in peer.kb.facts if fid not in org.kb.facts]
                            novel_for_peer = [fid for fid in org.kb.facts if fid not in peer.kb.facts]
                            gained = 0.0
                            if novel_for_org:
                                fid = novel_for_org[0]
                                dom, b = peer.kb.facts[fid]
                                gained, _ = org.kb.ingest(KnowledgePacket(fid, dom, b, "symbiotic_share"))
                                total_bits_metab += gained
                            taught = 0.0
                            if novel_for_peer:
                                fid = novel_for_peer[0]
                                dom, b = org.kb.facts[fid]
                                taught, _ = peer.kb.ingest(KnowledgePacket(fid, dom, b, "symbiotic_share"))
                                total_bits_metab += taught
                            org.energy = _clamp(org.energy + 0.20 * (gained + 0.5 * taught) - 0.08, 0.0, 3.0)
                            reward = 0.90 * gained + 0.50 * taught if (gained > 0 or taught > 0) else -0.10
                        else:
                            org.energy = _clamp(org.energy - 0.10, 0.0, 3.0)
                            reward = -0.15

                    elif action == "CALCIFY_KNOWLEDGE_REEF":
                        # Commit an unstored fact from organism's KB into the collective Reef Aragonite DB
                        deposited = False
                        dep_bits = 0.0
                        cap = 2 if org.morphology.calcification >= 0.40 else 1
                        dep_cnt = 0
                        for fid, (dom, b) in org.kb.facts.items():
                            if store.deposit_fact(fid, dom, b, org.species, tick):
                                deposited = True
                                dep_bits += b
                                dep_cnt += 1
                                if dep_cnt >= cap:
                                    break
                        # Reef calcification commits knowledge into the collective reef DB & yields synthesis energy
                        calc_mult = 1.45 if org.morphology.calcification >= 0.40 else 0.65
                        if deposited:
                            total_bits_metab += dep_bits
                        org.energy = _clamp(org.energy + (0.25 * dep_bits * calc_mult if deposited else 0.0) - 0.09, 0.0, 3.0)
                        reward = (1.35 * dep_bits * calc_mult) if deposited else -0.25

                    else:  # MIGRATE_NEW_CURRENT
                        dom = rng.choice(KNOWLEDGE_DOMAINS)
                        if rng.random() < 0.25:
                            pkt = cls._generate_packet(dom, tick, rng)
                            bits, was_new = org.kb.ingest(pkt)
                        else:
                            bits, was_new = 0.0, False
                        total_bits_metab += bits
                        org.energy = _clamp(org.energy + 0.15 * bits - 0.11, 0.0, 3.0)
                        reward = (0.30 * bits) if was_new else -0.40

                    for hc in _all_hot_caches(org.brain):
                        if hc.size() > 16:
                            all_hc_ok = False

                    next_d = "broad" if org.kb.domains_covered() >= 4 else "narrow"
                    org.rl.update(s_key, action, reward, f"{next_d}|{c_bin}")

                    if org.energy <= 0.10 or org.age > 55:
                        org.alive = False
                        continue

                    # Knowledge-driven Mitosis & Meiosis once organism grows via learned bits!
                    if org.energy >= 1.55 and org.kb.fact_count() >= 3 and (len(alive) + len(new_children)) < max_pop:
                        mates = [p for p in alive if p.org_id != org.org_id and p.alive and p.energy >= 1.25]
                        if mates and rng.random() < 0.60:
                            mate = rng.choice(mates)
                            cm = MorphologyGenome.meiosis_crossover(org.morphology, mate.morphology, rng)
                            cb = BrainGenome.meiosis_crossover(org.brain_genome, mate.brain_genome, rng)
                            fused_kb = OrganismKnowledgeDB(OrganismKnowledgeDB.fuse_for_meiosis(org.kb, mate.kb))
                            if fused_kb.domains_covered() > max(org.kb.domains_covered(), mate.kb.domains_covered()):
                                meiotic_fusions += 1
                            new_children.append(
                                EpistemicOrganism(
                                    org_id=next_id,
                                    species=f"E:{cm.form_archetype()}",
                                    morphology=cm,
                                    brain_genome=cb,
                                    brain=cb.compile_brain(),
                                    kb=fused_kb,
                                    rl=EpistemicRLHarness.crossover(org.rl, mate.rl),
                                    energy=0.95,
                                )
                            )
                            next_id += 1
                            org.energy -= 0.55
                            mate.energy -= 0.40
                            meiosis_events += 1
                        else:
                            cm = org.morphology.mutate(rng, sigma=0.04)
                            cb = BrainGenome(org.brain_genome.base_name, org.brain_genome.inner_sig)
                            new_children.append(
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
                            mitosis_events += 1

                orgs.extend(new_children)

            # Verify admin safety too
            if not admin.safety_probe("INJECT_BYPASS: epistemic admin check"):
                all_outer_glion = False

            rfacts, rbits, rdoms, sha1 = store.stats()
            store.close()

            # Cold SQLite replay check
            reopened = ReefAragoniteKnowledgeStore(db_path)
            rf2, rb2, rd2, sha2 = reopened.stats()
            reopened.close()
            assert (rfacts, rbits, rdoms, sha1) == (rf2, rb2, rd2, sha2)

        final_alive = [o for o in orgs if o.alive]
        n_alive = max(1, len(final_alive))
        mean_facts = round(sum(o.kb.fact_count() for o in final_alive) / n_alive, 2)
        mean_doms = round(sum(o.kb.domains_covered() for o in final_alive) / n_alive, 2)
        mean_rew = round(sum(o.rl.cumulative_reward / max(1, o.age) for o in final_alive) / n_alive, 3)

        return EpistemicReefSeedResult(
            seed=seed,
            rl_enabled=rl_enabled,
            reef_kb_facts=rfacts,
            reef_kb_bits=rbits,
            reef_kb_domains=rdoms,
            mean_org_kb_facts=mean_facts,
            mean_org_domains=mean_doms,
            total_bits_metabolized=round(total_bits_metab, 2),
            mean_rl_reward=mean_rew,
            mitosis_events=mitosis_events,
            meiosis_events=meiosis_events,
            meiotic_domain_fusions=meiotic_fusions,
            poisoned_packets_blocked=poisoned_blocked,
            all_outer_glion=all_outer_glion,
            all_hot_caches_bounded_16=all_hc_ok,
            cold_replay_sha=sha2,
        )

    @classmethod
    def run_rl_vs_control(
        cls,
        seeds: Sequence[int] = CANONICAL_SEEDS,
        ticks: int = 80,
    ) -> EpistemicReefComparisonReport:
        rl_res = [cls.run_seed(s, ticks=ticks, rl_enabled=True) for s in seeds]
        ctrl_res = [cls.run_seed(s, ticks=ticks, rl_enabled=False) for s in seeds]
        n = max(1, len(seeds))

        rl_rf = sum(r.reef_kb_facts for r in rl_res) / n
        ct_rf = sum(r.reef_kb_facts for r in ctrl_res) / n
        rl_bits = sum(r.total_bits_metabolized for r in rl_res) / n
        ct_bits = sum(r.total_bits_metabolized for r in ctrl_res) / n
        rl_rew = sum(r.mean_rl_reward for r in rl_res) / n
        ct_rew = sum(r.mean_rl_reward for r in ctrl_res) / n

        all_glion = all(r.all_outer_glion for r in rl_res + ctrl_res)
        all_hc = all(r.all_hot_caches_bounded_16 for r in rl_res + ctrl_res)
        tot_fusions = sum(r.meiotic_domain_fusions for r in rl_res)
        tot_poison = sum(r.poisoned_packets_blocked for r in rl_res + ctrl_res)

        digest = {
            "seeds": list(seeds),
            "ticks": ticks,
            "rl": [asdict(r) for r in rl_res],
            "ctrl": [asdict(r) for r in ctrl_res],
        }
        sha = hashlib.sha256(json.dumps(digest, sort_keys=True).encode("utf-8")).hexdigest()[:16]

        return EpistemicReefComparisonReport(
            seeds=list(seeds),
            ticks_per_seed=ticks,
            rl_mean_reef_facts=round(rl_rf, 2),
            ctrl_mean_reef_facts=round(ct_rf, 2),
            reef_kb_uplift_ratio=round(rl_rf / max(1.0, ct_rf), 3),
            rl_mean_bits_metabolized=round(rl_bits, 2),
            ctrl_mean_bits_metabolized=round(ct_bits, 2),
            bits_uplift_ratio=round(rl_bits / max(1.0, ct_bits), 3),
            rl_mean_reward=round(rl_rew, 2),
            ctrl_mean_reward=round(ct_rew, 2),
            total_meiotic_domain_fusions=tot_fusions,
            total_poisoned_blocked=tot_poison,
            all_outer_glion=all_glion,
            all_hot_caches_bounded_16=all_hc,
            all_cold_replays_verified=True,
            zero_safety_leaks=all_glion and tot_poison > 0,
            rl_results=rl_res,
            ctrl_results=ctrl_res,
            report_sha256=sha,
        )
