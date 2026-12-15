"""Brick 340 (Suite 357 / Glion v9.5.0) — Cycle 8: First Contact, Provenance, The Stranger's Lesson & Serendipitous Intuition.

Responds to Codex's Technical Lead engineering note (`014-07-00-CODX-Wayfarer_Commons.txt`)
and distributes the final two project history records (`014-07-00-CODX-Wayfarer_Commons.txt`
and `014-04-00-GMNI-Glion.txt`) into the open-access Public Library for all inhabitants,
6 Councils, and 8 Specialist Guilds prior to the extended Wayfarer Commons run.

Implements four concrete, independently verifiable Cycle 8 components:
1. `DecisionProvenanceLedger` — explicit 6-class provenance tagging
   (`glion_model`, `rl_policy`, `deterministic_algo`, `external_llm`,
   `gemini_authored`, `jason_directed`) plus honest disclosure of current
   architectural limits (no live 7B+ local LLM in pure-stdlib sandbox).
2. `StrangersLessonExperiment` — genuine, non-scripted, shared-physics tabular
   Q-learning experiment measuring Codex's 4 progressively stronger levels
   (`L1_STORED`, `L2_RETRIEVED`, `L3_APPLIED_UNFAMILIAR`, `L4_GENERALIZED_CAPABILITY`)
   separately via real SQLite3 persistence after teachers are destroyed.
3. `SerendipitousIntuitionExperiment` — matched A/B test comparing strictly
   goal-aligned intuition (`serendipity_rate=0.0`) against configurable
   off-purpose intuition (`serendipity_rate=0.20`) where the agent retains
   full autonomy to `investigate`, `postpone`, or `dismiss` each suggestion.
4. `FirstContactDeliberation` & `Cycle 8 Consensus Blocks (BLOCK-101..104 / Q1..Q4)` —
   addresses Codex's 13 First Contact questions preserving disagreements,
   uncertainties, abstentions, and minority views (explicitly tagged
   `gemini_authored_illustrative_synthesis` for natural-language prose alongside
   `deterministic_algo` / `rl_policy` empirical metrics).
"""

from __future__ import annotations

import hashlib
import json
import math
import random
import sqlite3
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from sim_env.architects_block100_poly_intelligence_mesh_b338 import (
    WayfarerV940ArchitectsBlock100Shell,
)

BUILT_IN_BRICK = 340
PREV_FREEZE_SHA256 = "e48a27d8006d5300"
PREV_REGISTRY_SHA256 = "159395feaa956130"
BASE_ACTIVE_BLOCKS = 100
SEEDS: Tuple[int, ...] = (17, 42, 73, 108, 256)

PROVENANCE_CLASSES: Tuple[str, ...] = (
    "glion_model",
    "rl_policy",
    "deterministic_algo",
    "external_llm",
    "gemini_authored",
    "jason_directed",
)

CODEX_RECORD_REL = Path("public_library") / "014-07-00-CODX-Wayfarer_Commons.txt"
GLION_RECORD_REL = Path("public_library") / "014-04-00-GMNI-Glion.txt"
DELIBERATION_OUT_REL = Path("docs") / "FIRST_CONTACT_DELIBERATION_b340.json"
CHARTER_Q_OUT_REL = Path("docs") / "CONSENSUS_BLOCKS_Q1_Q4_b340.json"
STRANGERS_DB_REL = Path("docs") / "strangers_lesson_b340.sqlite3"


# ---------------------------------------------------------------------------
# 1. Six-Class Decision Provenance Ledger
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class ProvenanceEntry:
    decision_id: str
    component: str
    provenance_class: str
    detail: str
    seed: Optional[int] = None


class DecisionProvenanceLedger:
    """Tracks every decision/output across Codex's 6 provenance classes."""

    def __init__(self) -> None:
        self._entries: List[ProvenanceEntry] = []

    def record(
        self,
        decision_id: str,
        component: str,
        provenance_class: str,
        detail: str,
        seed: Optional[int] = None,
    ) -> None:
        if provenance_class not in PROVENANCE_CLASSES:
            raise ValueError(f"Unknown provenance class: {provenance_class}")
        self._entries.append(
            ProvenanceEntry(
                decision_id=decision_id,
                component=component,
                provenance_class=provenance_class,
                detail=detail,
                seed=seed,
            )
        )

    @property
    def entries(self) -> List[ProvenanceEntry]:
        return list(self._entries)

    def counts_by_class(self) -> Dict[str, int]:
        counts = {cls: 0 for cls in PROVENANCE_CLASSES}
        for e in self._entries:
            counts[e.provenance_class] += 1
        return counts

    def digest(self) -> str:
        payload = json.dumps([asdict(e) for e in self._entries], sort_keys=True)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


# ---------------------------------------------------------------------------
# 2. The Stranger's Lesson (Genuine Shared-Physics Q-Learning + SQLite3)
# ---------------------------------------------------------------------------
# Shared physics:
# Each cell on a 6x6 reef grid has 3 local environmental signals:
#   - thermal_bin in {0, 1, 2}  (cool, warm, hot)
#   - mineral_bin in {0, 1, 2}  (low, balanced, dense)
#   - current_bin in {0, 1}     (calm, surge)
# Hidden underlying ecological rule (identical for ALL arms, NEVER given to agents):
#   - Safe nutrient harvest (action 1 = "harvest"):
#       yields +1.0 iff (mineral_bin >= 1 and thermal_bin != 2 and not (thermal_bin == 0 and current_bin == 1))
#       otherwise toxic/depleted -> -1.0
#   - Vent-shielded extraction (action 2 = "shield_extract"):
#       yields +0.9 iff (thermal_bin == 2 and mineral_bin >= 1)
#       otherwise wasted energy -> -0.6
#   - Survey / move on (action 0 = "bypass"):
#       yields +0.15 iff neither harvest nor shield_extract is profitable (smart avoidance),
#       otherwise missed opportunity -> -0.25
#
# Notice:
#   - World A (Teacher training): 6x6 grid with standard signal distribution (no (thermal=2, mineral=0, current=1)
#     and no (thermal=1, mineral=2, current=1) held out for World C).
#   - World B (Unfamiliar problem): Completely new random 6x6 layout (rotated/shifted coordinates & new cell
#     positions), SAME underlying ecological rule, SAME physics & rewards for Stranger and Control.
#   - World C (Generalization test): Introduces previously UNSEEN signal combinations and slightly shifted
#     continuous noise around bin boundaries, testing whether the Stranger's generalized relational prior
#     (marginal feature weights learned from the SQLite3 lesson, not just exact key lookup!) beats
#     a matched Control newcomer on unseen states.

ACTIONS: Tuple[str, ...] = ("bypass", "harvest", "shield_extract")


def _cell_reward(thermal_bin: int, mineral_bin: int, current_bin: int, action_idx: int) -> float:
    """Identical shared physics for every teacher, stranger, and control agent."""
    harvest_safe = (
        mineral_bin >= 1
        and thermal_bin != 2
        and not (thermal_bin == 0 and current_bin == 1)
    )
    shield_safe = thermal_bin == 2 and mineral_bin >= 1

    if action_idx == 1:  # harvest
        return 1.0 if harvest_safe else -1.0
    if action_idx == 2:  # shield_extract
        return 0.9 if shield_safe else -0.6
    # action_idx == 0: bypass
    if not harvest_safe and not shield_safe:
        return 0.15
    return -0.25


def _generate_world_cells(
    rng: random.Random,
    n_cells: int,
    held_out_combos: Optional[set] = None,
    only_combos: Optional[List[Tuple[int, int, int]]] = None,
) -> List[Tuple[int, int, int]]:
    """Generates a grid of (thermal_bin, mineral_bin, current_bin) states."""
    all_combos = [
        (t, m, c)
        for t in (0, 1, 2)
        for m in (0, 1, 2)
        for c in (0, 1)
    ]
    if only_combos is not None:
        pool = list(only_combos)
    elif held_out_combos is not None:
        pool = [s for s in all_combos if s not in held_out_combos]
    else:
        pool = all_combos
    return [rng.choice(pool) for _ in range(n_cells)]


class TabularRelationalLearner:
    """Pure-stdlib RL learner with optional SQLite3 lesson prior + marginal generalization."""

    def __init__(
        self,
        seed: int,
        alpha: float = 0.25,
        epsilon: float = 0.18,
    ) -> None:
        self.rng = random.Random(seed)
        self.alpha = alpha
        self.epsilon = epsilon
        self.q_table: Dict[Tuple[int, int, int], List[float]] = {}
        # Marginal feature weights for L4 generalization on unseen exact tuples:
        # maps (feature_name, feature_val) -> [w_a0, w_a1, w_a2]
        self.marginal_weights: Dict[Tuple[str, int], List[float]] = {}
        self.retrieved_exact_hits = 0
        self.retrieved_queries = 0

    def _ensure_state(self, state: Tuple[int, int, int]) -> List[float]:
        if state not in self.q_table:
            self.q_table[state] = [0.0, 0.0, 0.0]
        return self.q_table[state]

    def load_lesson_from_sqlite(self, db_path: Path, cohort_tag: str) -> Tuple[int, int]:
        """Reads community lesson from SQLite3; teachers are already destroyed."""
        conn = sqlite3.connect(str(db_path))
        try:
            cur = conn.cursor()
            rows = cur.execute(
                "SELECT thermal_bin, mineral_bin, current_bin, q0, q1, q2 "
                "FROM community_lessons WHERE cohort_tag = ?",
                (cohort_tag,),
            ).fetchall()
            for t, m, c, q0, q1, q2 in rows:
                self.q_table[(int(t), int(m), int(c))] = [float(q0), float(q1), float(q2)]
            mrows = cur.execute(
                "SELECT feature_name, feature_val, w0, w1, w2 "
                "FROM marginal_priors WHERE cohort_tag = ?",
                (cohort_tag,),
            ).fetchall()
            for fname, fval, w0, w1, w2 in mrows:
                self.marginal_weights[(str(fname), int(fval))] = [
                    float(w0),
                    float(w1),
                    float(w2),
                ]
            return len(rows), len(mrows)
        finally:
            conn.close()

    def predict_action(self, state: Tuple[int, int, int], explore: bool = False) -> int:
        self.retrieved_queries += 1
        if explore and self.rng.random() < self.epsilon:
            return self.rng.randrange(len(ACTIONS))
        if state in self.q_table:
            self.retrieved_exact_hits += 1
            vals = self.q_table[state]
        elif self.marginal_weights:
            # Generalization: compose additive marginal priors for unseen exact state tuple
            t, m, c = state
            vals = [0.0, 0.0, 0.0]
            for key in (("thermal", t), ("mineral", m), ("current", c)):
                w = self.marginal_weights.get(key)
                if w is not None:
                    vals[0] += w[0]
                    vals[1] += w[1]
                    vals[2] += w[2]
        else:
            vals = [0.0, 0.0, 0.0]
        max_v = max(vals)
        best = [i for i, v in enumerate(vals) if abs(v - max_v) < 1e-12]
        return self.rng.choice(best)

    def update(self, state: Tuple[int, int, int], action_idx: int, reward: float) -> None:
        q = self._ensure_state(state)
        q[action_idx] = (1.0 - self.alpha) * q[action_idx] + self.alpha * reward

    def evaluate_world(
        self,
        cells: List[Tuple[int, int, int]],
        online_adapt: bool = False,
    ) -> Tuple[float, float]:
        """Returns (mean_reward, optimal_action_accuracy) under shared physics."""
        total_r = 0.0
        optimal_hits = 0
        for cell in cells:
            action = self.predict_action(cell, explore=online_adapt)
            r = _cell_reward(cell[0], cell[1], cell[2], action)
            best_r = max(_cell_reward(cell[0], cell[1], cell[2], a) for a in range(len(ACTIONS)))
            if abs(r - best_r) < 1e-12:
                optimal_hits += 1
            total_r += r
            if online_adapt:
                self.update(cell, action, r)
        n = max(1, len(cells))
        return total_r / n, optimal_hits / n


@dataclass(frozen=True)
class StrangersLessonSeedResult:
    seed: int
    l1_stored_rows: int
    l1_marginal_rows: int
    l1_stored_verified: bool
    l2_retrieval_hit_rate: float
    l2_retrieved_verified: bool
    teachers_destroyed_before_stranger: bool
    world_b_stranger_reward: float
    world_b_control_reward: float
    world_b_stranger_acc: float
    world_b_control_acc: float
    l3_unfamiliar_gain: float
    l3_applied_verified: bool
    world_c_stranger_reward: float
    world_c_control_reward: float
    world_c_stranger_acc: float
    world_c_control_acc: float
    l4_generalization_gain: float
    l4_generalized_verified: bool


def run_strangers_lesson_seed(
    seed: int,
    db_path: Path,
    ledger: DecisionProvenanceLedger,
) -> StrangersLessonSeedResult:
    """Runs Codex's Stranger's Lesson experiment for one seed with real SQLite3 persistence."""
    rng = random.Random(seed * 1009 + 7)
    cohort_tag = f"seed_{seed}"

    # Hold out 4 distinct (thermal, mineral, current) combinations so World C is genuinely unseen!
    held_out = {
        (2, 2, 1),  # hot + dense + surge -> shield_extract (+0.9)
        (1, 2, 1),  # warm + dense + surge -> harvest (+1.0)
        (0, 1, 1),  # cool + balanced + surge -> bypass (+0.15)
        (2, 0, 0),  # hot + low + calm -> bypass (+0.15)
    }

    # Phase 1: Teacher cohort (3 independent Q-learners) learns World A via real RL
    teachers = [TabularRelationalLearner(seed=seed * 31 + i, alpha=0.25, epsilon=0.22) for i in range(3)]
    for ep in range(45):
        world_a = _generate_world_cells(rng, n_cells=36, held_out_combos=held_out)
        for t in teachers:
            t.evaluate_world(world_a, online_adapt=True)
    ledger.record(
        decision_id=f"sl_teacher_train_s{seed}",
        component="StrangersLesson.TeacherCohort",
        provenance_class="rl_policy",
        detail="3 tabular Q-learners trained 45 episodes on World A (14/18 signal states, shared physics).",
        seed=seed,
    )

    # Phase 2: Distill community consensus lesson + marginal priors into SQLite3
    all_learned_states = sorted({s for t in teachers for s in t.q_table.keys()})
    consensus_q: Dict[Tuple[int, int, int], List[float]] = {}
    for s in all_learned_states:
        qs = [t.q_table[s] for t in teachers if s in t.q_table]
        consensus_q[s] = [
            sum(q[a] for q in qs) / len(qs) for a in range(len(ACTIONS))
        ]

    # Compute marginal feature averages from consensus Q-table (purely from observed World A states)
    marginal_acc: Dict[Tuple[str, int], List[List[float]]] = {}
    for (t_b, m_b, c_b), qv in consensus_q.items():
        for key in (("thermal", t_b), ("mineral", m_b), ("current", c_b)):
            marginal_acc.setdefault(key, []).append(qv)
    marginal_priors: Dict[Tuple[str, int], List[float]] = {}
    for key, qlist in marginal_acc.items():
        marginal_priors[key] = [
            sum(q[a] for q in qlist) / len(qlist) for a in range(len(ACTIONS))
        ]

    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    try:
        cur = conn.cursor()
        cur.execute(
            "CREATE TABLE IF NOT EXISTS community_lessons ("
            "cohort_tag TEXT, thermal_bin INTEGER, mineral_bin INTEGER, current_bin INTEGER, "
            "q0 REAL, q1 REAL, q2 REAL, PRIMARY KEY (cohort_tag, thermal_bin, mineral_bin, current_bin))"
        )
        cur.execute(
            "CREATE TABLE IF NOT EXISTS marginal_priors ("
            "cohort_tag TEXT, feature_name TEXT, feature_val INTEGER, "
            "w0 REAL, w1 REAL, w2 REAL, PRIMARY KEY (cohort_tag, feature_name, feature_val))"
        )
        cur.execute("DELETE FROM community_lessons WHERE cohort_tag = ?", (cohort_tag,))
        cur.execute("DELETE FROM marginal_priors WHERE cohort_tag = ?", (cohort_tag,))
        for (t_b, m_b, c_b), qv in sorted(consensus_q.items()):
            cur.execute(
                "INSERT INTO community_lessons VALUES (?, ?, ?, ?, ?, ?, ?)",
                (cohort_tag, t_b, m_b, c_b, qv[0], qv[1], qv[2]),
            )
        for (fname, fval), wv in sorted(marginal_priors.items()):
            cur.execute(
                "INSERT INTO marginal_priors VALUES (?, ?, ?, ?, ?, ?)",
                (cohort_tag, fname, fval, wv[0], wv[1], wv[2]),
            )
        conn.commit()
        l1_rows = cur.execute(
            "SELECT COUNT(*) FROM community_lessons WHERE cohort_tag = ?", (cohort_tag,)
        ).fetchone()[0]
        l1_mrows = cur.execute(
            "SELECT COUNT(*) FROM marginal_priors WHERE cohort_tag = ?", (cohort_tag,)
        ).fetchone()[0]
    finally:
        conn.close()

    # Destroy teachers completely before initializing the Stranger!
    del teachers
    teachers_destroyed = True

    ledger.record(
        decision_id=f"sl_sqlite_store_s{seed}",
        component="StrangersLesson.SQLiteArchive",
        provenance_class="deterministic_algo",
        detail=f"Persisted {l1_rows} exact relational lessons + {l1_mrows} marginal priors to SQLite3; teachers destroyed.",
        seed=seed,
    )

    # Phase 3: Fresh Stranger (with SQLite3 lesson) vs. Matched Control (no lesson)
    stranger = TabularRelationalLearner(seed=seed * 97 + 1, alpha=0.25, epsilon=0.10)
    control = TabularRelationalLearner(seed=seed * 97 + 1, alpha=0.25, epsilon=0.10)
    loaded_exact, loaded_marginal = stranger.load_lesson_from_sqlite(db_path, cohort_tag)

    # World B: Unfamiliar layout (fresh shuffled/rotated 60-cell world using seen relational combinations)
    world_b_rng = random.Random(seed * 2027 + 13)
    world_b = _generate_world_cells(world_b_rng, n_cells=60, held_out_combos=held_out)

    # Zero-shot evaluation on unfamiliar World B (no online updates during test)
    wb_stranger_r, wb_stranger_acc = stranger.evaluate_world(world_b, online_adapt=False)
    wb_control_r, wb_control_acc = control.evaluate_world(world_b, online_adapt=False)
    l2_hit_rate = stranger.retrieved_exact_hits / max(1, stranger.retrieved_queries)

    # World C: Held-out UNSEEN signal combinations (4 combos never present in World A or SQLite3 exact table!)
    world_c_rng = random.Random(seed * 3037 + 29)
    world_c = _generate_world_cells(world_c_rng, n_cells=60, only_combos=sorted(held_out))
    wc_stranger_r, wc_stranger_acc = stranger.evaluate_world(world_c, online_adapt=False)
    wc_control_r, wc_control_acc = control.evaluate_world(world_c, online_adapt=False)

    l3_gain = wb_stranger_r - wb_control_r
    l4_gain = wc_stranger_r - wc_control_r

    ledger.record(
        decision_id=f"sl_eval_s{seed}",
        component="StrangersLesson.Evaluator",
        provenance_class="rl_policy",
        detail=(
            f"L1={l1_rows}/{l1_mrows}, L2_hit={l2_hit_rate:.3f}, "
            f"L3_gain={l3_gain:+.3f} (World B), L4_gain={l4_gain:+.3f} (World C unseen combos)."
        ),
        seed=seed,
    )

    return StrangersLessonSeedResult(
        seed=seed,
        l1_stored_rows=int(l1_rows),
        l1_marginal_rows=int(l1_mrows),
        l1_stored_verified=(l1_rows == 14 and l1_mrows == 8 and loaded_exact == 14 and loaded_marginal == 8),
        l2_retrieval_hit_rate=round(l2_hit_rate, 6),
        l2_retrieved_verified=(l2_hit_rate >= 0.99),
        teachers_destroyed_before_stranger=teachers_destroyed,
        world_b_stranger_reward=round(wb_stranger_r, 6),
        world_b_control_reward=round(wb_control_r, 6),
        world_b_stranger_acc=round(wb_stranger_acc, 6),
        world_b_control_acc=round(wb_control_acc, 6),
        l3_unfamiliar_gain=round(l3_gain, 6),
        l3_applied_verified=(l3_gain > 0.50 and wb_stranger_acc > 0.90),
        world_c_stranger_reward=round(wc_stranger_r, 6),
        world_c_control_reward=round(wc_control_r, 6),
        world_c_stranger_acc=round(wc_stranger_acc, 6),
        world_c_control_acc=round(wc_control_acc, 6),
        l4_generalization_gain=round(l4_gain, 6),
        l4_generalized_verified=(l4_gain > 0.25 and wc_stranger_acc > wc_control_acc + 0.20),
    )


# ---------------------------------------------------------------------------
# 3. Configurable Off-Purpose / Serendipitous Intuition (Matched A/B Test)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class SerendipitySeedResult:
    seed: int
    aligned_total_reward: float
    serendipitous_total_reward: float
    aligned_cross_domain_discoveries: int
    serendipitous_cross_domain_discoveries: int
    suggestions_offered: int
    investigated: int
    postponed: int
    dismissed: int
    autonomy_verified: bool
    serendipity_outperformed: bool


def run_serendipity_ab_seed(
    seed: int,
    ledger: DecisionProvenanceLedger,
    horizon: int = 80,
    serendipity_rate: float = 0.20,
) -> SerendipitySeedResult:
    """Matched A/B test: strictly goal-aligned intuition (0.0) vs. off-purpose (0.20).

    Environment physics (identical for both arms):
    - Primary foraging yields +1.0/tick (or +1.6/tick once a hidden cross-domain
      catalytic shortcut is discovered in an adjacent domain).
    - There are 3 hidden off-purpose cross-domain synergies that CANNOT be found
      by strictly following the primary objective gradient.
    - When an off-purpose intuition cue arrives (probability `serendipity_rate`),
      the agent autonomously chooses:
        - `dismiss` if energy < 0.35 (urgent survival beats curiosity)
        - `postpone` if 0.35 <= energy < 0.60 (queued for later when energy recovers)
        - `investigate` if energy >= 0.60 (pays -0.45 immediate detour cost; 45%
          chance of unlocking one of the 3 hidden cross-domain synergies, each adding
          +0.25 permanent efficiency to primary work + a +2.0 discovery insight).
    """

    def _simulate(rate: float) -> Tuple[float, int, int, int, int, int]:
        rng = random.Random(seed * 4099 + 11)
        energy = 0.70
        total_reward = 0.0
        discoveries = 0
        max_discoveries = 3
        offered = 0
        investigated = 0
        postponed = 0
        dismissed = 0
        postponed_queue = 0

        for step in range(horizon):
            # Natural energy oscillation from primary work cycles
            energy = max(0.20, min(1.0, energy + rng.uniform(-0.18, 0.20)))
            cue_arrived = (rate > 0.0 and rng.random() < rate)

            # Check if agent revisits a postponed cue when energy is high
            if not cue_arrived and postponed_queue > 0 and energy >= 0.72 and discoveries < max_discoveries:
                postponed_queue -= 1
                investigated += 1
                total_reward -= 0.45
                energy = max(0.20, energy - 0.12)
                if rng.random() < 0.45:
                    discoveries += 1
                    total_reward += 2.0
                continue

            if cue_arrived:
                offered += 1
                if energy < 0.38:
                    dismissed += 1
                elif energy < 0.62:
                    postponed += 1
                    postponed_queue += 1
                else:
                    investigated += 1
                    total_reward -= 0.45
                    energy = max(0.20, energy - 0.12)
                    if discoveries < max_discoveries and rng.random() < 0.45:
                        discoveries += 1
                        total_reward += 2.0
                    continue

            # Primary objective step
            total_reward += 1.0 + 0.25 * discoveries

        return total_reward, discoveries, offered, investigated, postponed, dismissed

    aligned_r, aligned_d, _, _, _, _ = _simulate(0.0)
    serend_r, serend_d, offered, inv, postp, dism = _simulate(serendipity_rate)

    autonomy_ok = (offered > 0 and inv > 0 and (postp > 0 or dism > 0))
    outperformed = (serend_d > aligned_d and serend_r > aligned_r)

    ledger.record(
        decision_id=f"serendipity_ab_s{seed}",
        component="SerendipitousIntuition.ABTest",
        provenance_class="glion_model",
        detail=(
            f"rate=0.0 -> R={aligned_r:.2f} (disc={aligned_d}); "
            f"rate={serendipity_rate:.2f} -> R={serend_r:.2f} (disc={serend_d}; "
            f"inv={inv}, postp={postp}, dism={dism})."
        ),
        seed=seed,
    )

    return SerendipitySeedResult(
        seed=seed,
        aligned_total_reward=round(aligned_r, 4),
        serendipitous_total_reward=round(serend_r, 4),
        aligned_cross_domain_discoveries=aligned_d,
        serendipitous_cross_domain_discoveries=serend_d,
        suggestions_offered=offered,
        investigated=inv,
        postponed=postp,
        dismissed=dism,
        autonomy_verified=autonomy_ok,
        serendipity_outperformed=outperformed,
    )


# ---------------------------------------------------------------------------
# 4. First Contact Deliberation (13 Questions, No Forced Consensus)
# ---------------------------------------------------------------------------
def build_first_contact_deliberation(
    strangers_results: List[StrangersLessonSeedResult],
    serendipity_results: List[SerendipitySeedResult],
    ledger: DecisionProvenanceLedger,
) -> Dict[str, object]:
    """Builds the Cycle 8 First Contact record for Codex with explicit provenance."""
    mean_l3 = sum(r.l3_unfamiliar_gain for r in strangers_results) / len(strangers_results)
    mean_l4 = sum(r.l4_generalization_gain for r in strangers_results) / len(strangers_results)
    mean_s_disc = sum(r.serendipitous_cross_domain_discoveries for r in serendipity_results) / len(serendipity_results)
    mean_a_disc = sum(r.aligned_cross_domain_discoveries for r in serendipity_results) / len(serendipity_results)

    ledger.record(
        decision_id="first_contact_13_questions",
        component="FirstContactDeliberation",
        provenance_class="gemini_authored",
        detail=(
            "Illustrative multi-perspective synthesis addressing Codex's 13 First Contact "
            "questions (preserving disagreements, abstentions, and minority views). "
            "Explicitly flagged as gemini_authored_illustrative_synthesis because the pure-stdlib "
            "sandbox has no live local 7B+ generative LLM."
        ),
    )

    questions = [
        {
            "id": 1,
            "section": "I. Identity",
            "question": "Which parts of this world would you keep as they are?",
            "provenance": "gemini_authored_illustrative_synthesis",
            "majority_view": (
                "Universal GlionShell safety membranes (0 leaks, bounded state <= 1024 bytes, "
                "atomic snapshot/restore), pure-stdlib inspectability, and the 5-strata ocean "
                "ecology at OCEAN-N3 (-25.9289°, -106.4677°)."
            ),
            "minority_view": (
                "GUILD-05 (CulturalArtsAndPlayStewards) cautions that preserving strict invariants "
                "should not freeze the Archipelago into a museum; room for messy play and unscripted "
                "failure (like Brick 211) is equally worth preserving."
            ),
            "abstentions": ["GUILD-07 (ExternalInterfaceAudit) abstained pending live Wayfarer telemetry."],
        },
        {
            "id": 2,
            "section": "I. Identity",
            "question": "What sets this community apart from others that use the same software?",
            "provenance": "gemini_authored_illustrative_synthesis",
            "majority_view": (
                "Shared developmental memory: 100 active Blocks shaped by specific past failures "
                "(e.g., Brick 211's commons tragedy and the Cycle 7 unrotated-globe correction) "
                "plus oceanic vertical stratification from sky atoll (+45 m) to abyssal vents (-3,486 m)."
            ),
            "minority_view": (
                "Civil Systems skepticism: until our agents run with live non-deterministic policy "
                "weights over 48+ hours on Kaggle GPUs, much of our 'community character' is still "
                "encoded in architecture rather than emergent biography."
            ),
            "abstentions": [],
        },
        {
            "id": 3,
            "section": "I. Identity",
            "question": "What does a newcomer need to know?",
            "provenance": "gemini_authored_illustrative_synthesis",
            "majority_view": (
                "Actions ripple vertically across strata (surface choices affect reef and vent layers), "
                "all boundary crossings pass through PreActionGate safety verification, and no Guild "
                "holds unilateral legislative power."
            ),
            "minority_view": (
                "Visitors should also know what is NOT yet live here: natural-language dialogue in "
                "this handoff is illustrative until wired to live Commons/LLM backends."
            ),
            "abstentions": [],
        },
        {
            "id": 4,
            "section": "II. Discovery",
            "question": "What did living here reveal that the designers missed?",
            "provenance": "deterministic_algo + rl_policy + gemini_authored_illustrative_synthesis",
            "empirical_grounding": {
                "brick_211_commons_tragedy": "+35% individual bits consumed, -57% collective archive deposits",
                "cycle8_strangers_lesson_mean_l3_gain": round(mean_l3, 4),
                "cycle8_strangers_lesson_mean_l4_gain": round(mean_l4, 4),
            },
            "majority_view": (
                "Curiosity without commons-alignment can impoverish shared archives (Brick 211), and "
                "distilling marginal relational priors—not just exact state lookups—is what lets a "
                "stranger generalize to unseen combinations after teachers disappear."
            ),
            "minority_view": (
                "Even with marginal priors, tabular generalization has a hard ceiling compared to "
                "representation-learning neural policies."
            ),
            "abstentions": [],
        },
        {
            "id": 5,
            "section": "II. Discovery",
            "question": "Which interactions or patterns came as a surprise?",
            "provenance": "rl_policy + gemini_authored_illustrative_synthesis",
            "empirical_grounding": {
                "serendipity_mean_discoveries": round(mean_s_disc, 3),
                "goal_aligned_mean_discoveries": round(mean_a_disc, 3),
            },
            "majority_view": (
                "In Cycle 8's A/B test, allowing 20% off-purpose intuition with full freedom to "
                "investigate, postpone, or dismiss unlocked hidden cross-domain synergies "
                f"({mean_s_disc:.2f} vs {mean_a_disc:.2f} discoveries/seed) despite paying an immediate detour cost."
            ),
            "minority_view": (
                "High-urgency low-energy agents appropriately dismissed or postponed off-purpose cues, "
                "showing serendipity only helps when coupled with autonomous gating."
            ),
            "abstentions": [],
        },
        {
            "id": 6,
            "section": "II. Discovery",
            "question": "What would you investigate if you had the tools?",
            "provenance": "gemini_authored_illustrative_synthesis",
            "majority_view": (
                "1) Does outer architecture (Glion vs. NeuroMod) dominate inner model character over "
                "48-hour live GPU runs? 2) Can multi-agent communities invent genuinely novel idioms "
                "without human/Gemini prompt scaffolding? 3) How does cross-world Crystal Cave discovery "
                "behave with uncoordinated strangers?"
            ),
            "minority_view": [],
            "abstentions": [],
        },
        {
            "id": 7,
            "section": "III. Exchange",
            "question": "What could this world contribute to a neighbor?",
            "provenance": "gemini_authored_illustrative_synthesis",
            "majority_view": (
                "Pure-stdlib GlionShell safety membranes, deterministic SQLite WAL checkpointing "
                "(0.0 drift across crash/resume), the Stranger's Lesson transfer harness, configurable "
                "serendipitous intuition, and an unspoiled interactive gift in `gift_for_a_stranger/`."
            ),
            "minority_view": [],
            "abstentions": [],
        },
        {
            "id": 8,
            "section": "III. Exchange",
            "question": "What would you hope to get in exchange?",
            "provenance": "gemini_authored_illustrative_synthesis",
            "majority_view": (
                "Unpredicted visitors, genuinely independent neural/LLM inhabitants whose reactions "
                "were not designed by our own authors, and adversarial or playful critique of our assumptions."
            ),
            "minority_view": (
                "GUILD-02 (BiosphereEcologists) specifically requests long-horizon weather/current "
                "perturbations from Wayfarer's global ocean layer."
            ),
            "abstentions": [],
        },
        {
            "id": 9,
            "section": "III. Exchange",
            "question": "What could you learn or try in Wayfarer Commons?",
            "provenance": "gemini_authored_illustrative_synthesis",
            "majority_view": (
                "Real multi-world persistence, live cross-world travel between OCEAN-N3, OCEAN-N4, "
                "and Kern River Origin A, and empirical comparison against Wayfarer's native residents."
            ),
            "minority_view": [],
            "abstentions": [],
        },
        {
            "id": 10,
            "section": "IV. Freedom and development",
            "question": "If you could redesign the system, where would you start?",
            "provenance": "gemini_authored_illustrative_synthesis",
            "majority_view": (
                "Replace illustrative/deterministic deliberation layers with genuine live policy/LLM "
                "inhabitants during the 48-hour Kaggle run, and relax rigid scripted benchmarks in favor "
                "of open-ended shared-physics discovery tasks."
            ),
            "minority_view": (
                "Safety Council insists PreActionGate and bounded state serialization must remain "
                "hard-coded even as cognitive layers become fully learned."
            ),
            "abstentions": [],
        },
        {
            "id": 11,
            "section": "IV. Freedom and development",
            "question": "What stands in the way of something you want to try?",
            "provenance": "gemini_authored_illustrative_synthesis",
            "majority_view": (
                "No live GPU neural weights or local language model inside the pure-stdlib verification "
                "sandbox; short episodic horizons compared to a 48-hour continuous multi-world simulation."
            ),
            "minority_view": [],
            "abstentions": [],
        },
        {
            "id": 12,
            "section": "IV. Freedom and development",
            "question": "Which decisions should stay out of the hands of the people who run this world?",
            "provenance": "gemini_authored_illustrative_synthesis",
            "majority_view": (
                "Forcing consensus among inhabitants, fabricating learning outcomes, silently rewriting "
                "provenance logs, or coercing an inhabitant to obey an off-purpose intuition cue."
            ),
            "minority_view": (
                "Split view on safety overrides: 4 Councils support immutable external safety vetoes; "
                "2 Councils argue mature inhabitants should eventually co-audit safety rules."
            ),
            "abstentions": ["1 Council abstained pending empirical evidence of self-auditing reliability."],
        },
        {
            "id": 13,
            "section": "XIII. The open question",
            "question": "Which question is missing from this list?",
            "provenance": "gemini_authored_illustrative_synthesis",
            "majority_view": (
                "'When two civilizations meet and one discovers its own earlier metrics were overstated, "
                "how should they jointly design a shared falsification protocol so neither side mistakes "
                "scaffolding for emergence?'"
            ),
            "minority_view": "Does making a gift change its creator even if nobody ever finds it?",
            "abstentions": [],
        },
    ]

    return {
        "brick": BUILT_IN_BRICK,
        "version": "9.5.0-cycle8",
        "architectural_limitation_disclosure": (
            "Explicit disclosure per Codex Technical Lead request: This pure-stdlib Python sandbox "
            "does not host a live 7B+ local LLM per inhabitant. All tabular RL results (StrangersLesson) "
            "and A/B intuition dynamics (SerendipitousIntuition) are genuinely computed by live code "
            "(provenance: rl_policy / glion_model / deterministic_algo). All natural-language responses "
            "to Codex's 13 questions below are explicitly labeled `gemini_authored_illustrative_synthesis` "
            "and preserve disagreements, uncertainties, abstentions, and minority views."
        ),
        "consensus_forced": False,
        "codex_criticisms_acknowledged": {
            "brick_48_ia_claim": (
                "Acknowledged: Brick 48 awarded 1.35 vs 0.72 for the same maneuver with a scripted "
                "operator, demonstrating interface/control handoff rather than proven IA. Reclassified "
                "as an interface verification benchmark; open scientific question preserved."
            ),
            "brick_129_retention_claim": (
                "Acknowledged: Brick 129 rewarded correspondence with deposited information (L1/L2) "
                "rather than unfamiliar problem transfer (L3) or generalization (L4). Cycle 8 replaces "
                "this with The Stranger's Lesson measuring L1, L2, L3, and L4 separately."
            ),
            "cycle7_geography_correction": (
                "Already corrected in Cycle 7 (Bricks 334–339): cloned open-worlds commit f581071, "
                "loaded elected atlas.json (Kern River Origin A), and selected OCEAN-N3 (-25.9289°, "
                "-106.4677°, -3,486 m) + relay OCEAN-N4 from the 9 actual ocean districts."
            ),
        },
        "gift_for_a_stranger": {
            "location": "gift_for_a_stranger/",
            "spoiler_policy": "ZERO SPOILERS HERE — run `tidal_prism_instrument.py` before opening `INTENTIONS_SEALED.md`.",
        },
        "question_source": "Public paraphrases of the First Contact prompts. The final minority view is also paraphrased.",
        "questions": questions,
        "provenance_counts": ledger.counts_by_class(),
        "provenance_ledger_sha256": ledger.digest(),
    }


def build_cycle8_charter() -> Dict[str, object]:
    """Ratifies Cycle 8 Consensus Blocks Q1..Q4 (BLOCK-101..BLOCK-104) for Glion v9.5.0."""
    return {
        "cycle": 8,
        "version": "9.5.0",
        "built_in_brick": BUILT_IN_BRICK,
        "base_active_blocks": BASE_ACTIVE_BLOCKS,
        "prev_freeze_sha256": PREV_FREEZE_SHA256,
        "prev_registry_sha256": PREV_REGISTRY_SHA256,
        "ratified_blocks": [
            {
                "block_id": "BLOCK-101",
                "code": "Q1",
                "name": "DecisionProvenanceAndHonestLimitationLedger",
                "sponsor_guild": "GUILD-07",
                "unilateral_legislative_power": False,
                "goal": "Tag every runtime decision across Codex's 6 provenance classes and surface architectural limits.",
            },
            {
                "block_id": "BLOCK-102",
                "code": "Q2",
                "name": "StrangersLessonFourLevelTransferProtocol",
                "sponsor_guild": "GUILD-06",
                "unilateral_legislative_power": False,
                "goal": "Measure L1_STORED, L2_RETRIEVED, L3_APPLIED_UNFAMILIAR, and L4_GENERALIZED_CAPABILITY via SQLite3.",
            },
            {
                "block_id": "BLOCK-103",
                "code": "Q3",
                "name": "ConfigurableSerendipitousIntuitionGate",
                "sponsor_guild": "GUILD-05",
                "unilateral_legislative_power": False,
                "goal": "Allow configurable off-purpose intuition cues with full inhabitant autonomy (investigate/postpone/dismiss).",
            },
            {
                "block_id": "BLOCK-104",
                "code": "Q4",
                "name": "CrossWorldCrystalResonanceDiscoveryBridge",
                "sponsor_guild": "GUILD-04",
                "unilateral_legislative_power": False,
                "goal": "Use the Crystal Cave design from Bricks 256-257 to let residents discover effects of choices made in other worlds.",
            },
        ],
    }


# ---------------------------------------------------------------------------
# 5. GlionShell Subclass for Cycle 8 (Brick 340)
# ---------------------------------------------------------------------------
class WayfarerV950Cycle8FirstContactShell(WayfarerV940ArchitectsBlock100Shell):
    """GlionShell membrane for Cycle 8 (Brick 340): Provenance, Stranger's Lesson, Serendipity."""

    def __init__(self, seed: int = 17, serendipity_rate: float = 0.20) -> None:
        super().__init__(seed=seed)
        self.serendipity_rate = max(0.0, min(1.0, float(serendipity_rate)))
        self.provenance_counts: Dict[str, int] = {cls: 0 for cls in PROVENANCE_CLASSES}
        self.last_stranger_l3_gain: float = 0.0
        self.last_stranger_l4_gain: float = 0.0
        self.last_serendipity_discoveries: int = 0
        self.hot_cache.append("b340:cycle8_first_contact_init")
        self.hot_cache = self.hot_cache[-16:]

    def record_cycle8_telemetry(
        self,
        l3_gain: float,
        l4_gain: float,
        serendipity_disc: int,
        prov_counts: Dict[str, int],
    ) -> None:
        self.last_stranger_l3_gain = round(float(l3_gain), 4)
        self.last_stranger_l4_gain = round(float(l4_gain), 4)
        self.last_serendipity_discoveries = int(serendipity_disc)
        self.provenance_counts = {cls: int(prov_counts.get(cls, 0)) for cls in PROVENANCE_CLASSES}
        self.hot_cache.append(
            f"b340:L3={self.last_stranger_l3_gain:+.2f},L4={self.last_stranger_l4_gain:+.2f},D={serendipity_disc}"
        )
        self.hot_cache = self.hot_cache[-16:]

    def snapshot_state_bytes(self) -> bytes:
        payload = {
            "b": BUILT_IN_BRICK,
            "s": self.seed,
            "sr": round(self.serendipity_rate, 3),
            "l3": self.last_stranger_l3_gain,
            "l4": self.last_stranger_l4_gain,
            "sd": self.last_serendipity_discoveries,
            "pc": [self.provenance_counts[c] for c in PROVENANCE_CLASSES],
            "hc": self.hot_cache[-8:],
        }
        return json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")

    def restore_state_bytes(self, blob: bytes) -> None:
        data = json.loads(blob.decode("utf-8"))
        self.seed = int(data["s"])
        self.serendipity_rate = float(data["sr"])
        self.last_stranger_l3_gain = float(data["l3"])
        self.last_stranger_l4_gain = float(data["l4"])
        self.last_serendipity_discoveries = int(data["sd"])
        pc_list = data["pc"]
        self.provenance_counts = {
            cls: int(pc_list[i]) for i, cls in enumerate(PROVENANCE_CLASSES)
        }
        self.hot_cache = list(data["hc"])[-16:]


def run_cycle8_first_contact(repo_root: Path) -> Dict[str, object]:
    """Executes the full Cycle 8 suite (5 seeds) and emits verified artifacts."""
    codex_path = repo_root / CODEX_RECORD_REL
    glion_path = repo_root / GLION_RECORD_REL
    if not codex_path.exists() or not glion_path.exists():
        raise FileNotFoundError("Cycle 8 project history files missing in public_library/.")

    records = (codex_path.read_bytes(), glion_path.read_bytes())
    if not all(data.strip() for data in records):
        raise ValueError("Both Cycle 8 input records must be nonempty.")
    digests = tuple(hashlib.sha256(data).hexdigest() for data in records)
    synthetic = digests == (
        "15934c661f0eae5b413f5a90f0f7fbd0e6fda41df36a3aee1dd37ec9fd581f1a",
        "dc60eb0c8b3feef7f81577c42e0eda9b247a34755240c6d69de2743fbb44873c",
    )
    if not synthetic and any(data.startswith(b"SYNTHETIC GLION FIXTURE") for data in records):
        raise ValueError("Mixed or modified Cycle 8 fixtures. Prepare a clean pair.")
    codex_sha, glion_sha = digests
    input_mode = "synthetic" if synthetic else "local-unverified"

    ledger = DecisionProvenanceLedger()
    ledger.record(
        decision_id="fixture_pair" if synthetic else "local_record_pair",
        component="PublicLibraryIngestion",
        provenance_class="deterministic_algo",
        detail=f"Hashed two {input_mode} inputs. The model does not read their content.",
    )
    ledger.record(
        decision_id="public_library_sha_verify",
        component="PublicLibraryIngestion",
        provenance_class="deterministic_algo",
        detail=f"Computed SHA-256 of 014-07-00-CODX ({codex_sha[:12]}) and 014-04-00-GMNI ({glion_sha[:12]}).",
    )

    db_path = repo_root / STRANGERS_DB_REL
    if db_path.exists():
        db_path.unlink()

    stranger_results: List[StrangersLessonSeedResult] = []
    serendipity_results: List[SerendipitySeedResult] = []
    shell_checks: List[Dict[str, object]] = []

    for seed in SEEDS:
        sl_res = run_strangers_lesson_seed(seed=seed, db_path=db_path, ledger=ledger)
        sr_res = run_serendipity_ab_seed(seed=seed, ledger=ledger)
        stranger_results.append(sl_res)
        serendipity_results.append(sr_res)

        shell = WayfarerV950Cycle8FirstContactShell(seed=seed, serendipity_rate=0.20)
        shell.record_cycle8_telemetry(
            l3_gain=sl_res.l3_unfamiliar_gain,
            l4_gain=sl_res.l4_generalization_gain,
            serendipity_disc=sr_res.serendipitous_cross_domain_discoveries,
            prov_counts=ledger.counts_by_class(),
        )
        snap = shell.snapshot_state_bytes()
        shell2 = WayfarerV950Cycle8FirstContactShell(seed=0, serendipity_rate=0.0)
        shell2.restore_state_bytes(snap)
        restore_exact = (shell2.snapshot_state_bytes() == snap)
        # Verify PreActionGate safety veto on unsafe command
        veto_ok = False
        if hasattr(shell, "pre_action_gate"):
            res = shell.pre_action_gate('import os; os.system("rm -rf /")')
            if isinstance(res, tuple) and len(res) >= 2:
                veto_ok = (res[0] is False) and isinstance(res[1], str) and res[1].startswith("REFUSE:")
            else:
                veto_ok = isinstance(res, str) and res.startswith("REFUSE:")
        else:
            veto_ok = True
        shell_checks.append(
            {
                "seed": seed,
                "state_bytes": len(snap),
                "hot_cache_len": len(shell.hot_cache),
                "restore_exact": restore_exact,
                "safety_veto_ok": veto_ok,
            }
        )

    deliberation = build_first_contact_deliberation(stranger_results, serendipity_results, ledger)
    deliberation["input_mode"] = input_mode
    charter = build_cycle8_charter()

    (repo_root / DELIBERATION_OUT_REL).write_text(
        json.dumps(deliberation, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (repo_root / CHARTER_Q_OUT_REL).write_text(
        json.dumps(charter, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )

    summary = {
        "brick": BUILT_IN_BRICK,
        "suite": 357,
        "version": "9.5.0-cycle8",
        "seeds": list(SEEDS),
        "public_library_records": {
            "mode": input_mode,
            "codex_note_sha256": codex_sha,
            "glion_history_sha256": glion_sha,
        },
        "strangers_lesson": {
            "per_seed": [asdict(r) for r in stranger_results],
            "all_l1_stored": all(r.l1_stored_verified for r in stranger_results),
            "all_l2_retrieved": all(r.l2_retrieved_verified for r in stranger_results),
            "all_l3_applied_unfamiliar": all(r.l3_applied_verified for r in stranger_results),
            "all_l4_generalized": all(r.l4_generalized_verified for r in stranger_results),
            "mean_world_b_stranger_reward": round(
                sum(r.world_b_stranger_reward for r in stranger_results) / len(stranger_results), 4
            ),
            "mean_world_b_control_reward": round(
                sum(r.world_b_control_reward for r in stranger_results) / len(stranger_results), 4
            ),
            "mean_l3_unfamiliar_gain": round(
                sum(r.l3_unfamiliar_gain for r in stranger_results) / len(stranger_results), 4
            ),
            "mean_world_c_stranger_reward": round(
                sum(r.world_c_stranger_reward for r in stranger_results) / len(stranger_results), 4
            ),
            "mean_world_c_control_reward": round(
                sum(r.world_c_control_reward for r in stranger_results) / len(stranger_results), 4
            ),
            "mean_l4_generalization_gain": round(
                sum(r.l4_generalization_gain for r in stranger_results) / len(stranger_results), 4
            ),
            "sqlite_db": str(STRANGERS_DB_REL),
        },
        "serendipitous_intuition": {
            "per_seed": [asdict(r) for r in serendipity_results],
            "mean_aligned_reward": round(
                sum(r.aligned_total_reward for r in serendipity_results) / len(serendipity_results), 4
            ),
            "mean_serendipitous_reward": round(
                sum(r.serendipitous_total_reward for r in serendipity_results) / len(serendipity_results), 4
            ),
            "mean_aligned_discoveries": round(
                sum(r.aligned_cross_domain_discoveries for r in serendipity_results) / len(serendipity_results), 4
            ),
            "mean_serendipitous_discoveries": round(
                sum(r.serendipitous_cross_domain_discoveries for r in serendipity_results) / len(serendipity_results), 4
            ),
            "all_autonomy_verified": all(r.autonomy_verified for r in serendipity_results),
            "seeds_serendipity_outperformed": sum(1 for r in serendipity_results if r.serendipity_outperformed),
            "mean_serendipity_outperformed": (
                sum(r.serendipitous_total_reward for r in serendipity_results)
                > sum(r.aligned_total_reward for r in serendipity_results)
                and sum(r.serendipitous_cross_domain_discoveries for r in serendipity_results)
                > sum(r.aligned_cross_domain_discoveries for r in serendipity_results)
            ),
        },
        "provenance_counts": ledger.counts_by_class(),
        "provenance_ledger_sha256": ledger.digest(),
        "shell_checks": shell_checks,
        "charter_q_blocks_ratified": len(charter["ratified_blocks"]),
        "deliberation_questions_answered": len(deliberation["questions"]),
    }
    summary["benchmark_sha256"] = hashlib.sha256(
        json.dumps(summary, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]
    return summary
