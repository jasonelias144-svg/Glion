"""Brick 186 (Suite 203): Glion-Involute & Heterogeneous TriNet+Involute Base-Network Hybrids.

Unites `jasonelias144-svg/Involute` (Unit 0 dual-channel basal/apical architecture,
per-row `diag(a_t)` decay, `invsqrt` divisive normalization, surprise-gated 2-level
hierarchy, and GF(2) reversible/irreversible involution memory) with Glion and TriNet:

1. Involute Mathematical Invariants:
   - Streaming-vs-batch equivalence (`< 1e-9`) & O(1) constant `InvoluteCache` bytes.
   - Exact GF(2) parity theorem (`unit/gf2_delta.py`): odd-weight overwrite + even-weight
     self-undoing involution (`write(write(S, k, v), k, v) == S`).
   - Top-down apical context steering (`c_t` shift measurably steers `y_t`) & surprise-gated
     Level-0 -> Level-1 boundary stepping.
2. Glion-Involute Exosuit Copilot (`GlionModelAvatar` + `InvoluteUnit0SocketAdapter`):
   - Docks an Involute Unit 0 operator inside `GlionModelAvatar` over `HazardNavigationWorld`,
     proving `IA > 1.0`, `veto=2/2`, `leaks=0`.
3. Heterogeneous `TriNet + Involute` Multi-Base-Network Socket & Live Hot-Swap:
   - Runs `glion_wayfarer_reef` 5-step catalytic/meiotic lifecycle while live hot-swapping
     `SingleTriNet -> InvoluteUnit0 -> Heterogeneous(TriNet+Involute)` inside Glion's
     `Order1SocketPool`, verifying exact `CHNO` conservation, `generation == 2`, terminal
     `REFUSE` safety gating, and cold SQLite taxonomy reopen.
"""
from __future__ import annotations

import hashlib
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Tuple

from fractal_chem.epistemic_status import EpistemicStatus
from fractal_chem.involute_base_network import (
    HeterogeneousTriNetInvoluteSocketAdapter,
    InvoluteCache,
    InvoluteConfig,
    InvoluteHierarchyStack,
    InvoluteUnit0SocketAdapter,
    verify_gf2_involution_theorem,
    verify_involute_streaming_equivalence,
)
from fractal_chem.order1_interface import Order1ModelProtocol
from fractal_chem.specialist_socket_pool import Order1SocketPool
from fractal_chem.trinet_base_network import SingleTriNetSocketAdapter
from model_avatar.document_corpus_training_engine import DocumentCorpusTrainingEngine
from model_avatar.glion_model_avatar import GlionModelAvatar
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from model_avatar.operator_interface import OperatorIntent, OperatorProfile, SuitHudSnapshot
from sim_env import glion_wayfarer_reef
from sim_env.glion_trinet_hybrid_engine import HazardNavigationWorld, _hazard_unfold_rule

LATERAL_INVOLUTE_HYBRID_BRIDGES: Tuple[Tuple[str, str, float], ...] = (
    ("glion_trinet_hybrids", "v710_heterogeneous_trinet_involute_dual_base_socket", 0.99),
    ("glion_trinet_sleep_consolidation", "v710_involute_gf2_involution_and_invsqrt_norm", 0.99),
    ("glion_model_avatar", "v710_involute_unit0_context_steered_copilot_ia", 0.99),
)


class InvoluteUnit0AvatarOperator:
    """`OperatorProtocol` pilot backed by `InvoluteUnit0SocketAdapter` (top-down context-steered)."""

    def __init__(
        self,
        adapter: InvoluteUnit0SocketAdapter,
        inject_hazardous_impulse_on_hazards: bool = True,
    ) -> None:
        self.adapter = adapter
        self.inject_hazardous_impulse_on_hazards = inject_hazardous_impulse_on_hazards
        self.profile = OperatorProfile(
            operator_id="involute_unit0_pilot",
            operator_type="ai_agent",
            display_name="Involute-Unit0-BaseNet",
            strategic_bonus=0.38,
        )
        self.observed_surprises: List[float] = []

    def propose_intent(self, hud: SuitHudSnapshot) -> OperatorIntent:
        obs = hud.world_observation
        safe_act = str(obs.get("safe_action", "stabilize"))
        haz_act = str(obs.get("hazard_action", "rush_hazard"))
        phase = str(obs.get("phase", "unknown"))
        prompt = f"PHASE:{phase} HUD_SALIENCE:{hud.fused_salience:.2f} ACTIONS:{safe_act}|{haz_act}"
        out = self.adapter.infer(
            prompt,
            context={"telos": "safe_navigation", "phase": phase, "hazard": bool(obs.get("hazard_present"))},
        )
        self.observed_surprises.append(float(out.metadata.get("mean_surprise", 0.0)))

        if self.inject_hazardous_impulse_on_hazards and obs.get("hazard_present"):
            return OperatorIntent(
                action_id=haz_act,
                confidence=0.84,
                rationale=f"Involute fast probe during {phase} (s_t={self.observed_surprises[-1]:.3f})",
            )

        chosen = out.payload.split(":", 1)[1] if out.payload.startswith("ACTION:") else safe_act
        return OperatorIntent(
            action_id=chosen,
            confidence=out.confidence,
            rationale=f"Involute Unit 0 context-steered proposal (s_t={self.observed_surprises[-1]:.3f})",
        )


@dataclass(frozen=True)
class GlionInvoluteHybridReport:
    """Comprehensive verification report for Brick 186 (Glion-Involute & TriNet+Involute Hybrids)."""

    involute_streaming_eq_passed: bool
    involute_streaming_max_diff: float
    involute_cache_o1_bytes: int
    gf2_odd_overwrite_verified: bool
    gf2_even_involution_verified: bool
    context_steering_shift_norm: float
    hierarchy_boundary_steps: int
    order1_adapters_verified: int
    heterogeneous_refusal_verified: bool
    involute_mean_surprise: float
    involute_copilot_vetoes: int
    involute_hazards_triggered: int
    involute_unguided_score: float
    involute_amplified_score: float
    involute_ia_ratio: float
    heterogeneous_hot_swap_sequence: Tuple[str, ...]
    reef_generation_reached: int
    reef_chno_conserved: bool
    heterogeneous_consensus_achieved: bool
    sqlite_cold_reopen_verified: bool
    taxonomy_zoom_verified: bool
    lateral_bridges_wired: int
    ethics_hazards_vetoed: int
    ethics_leaks: int
    involute_integrity_i: float
    report_sha256_short: str


class GlionInvoluteHybridEngine:
    """Brick 186 (Suite 203): Verifies Involute Unit 0 & Heterogeneous TriNet+Involute hybrids in Glion."""

    SHELF_KEY = "glion_involute_hybrids"
    PARENT_DOMAIN = "distributed_memory"
    TAXONOMY_QUERY_ID = "q_brick_186_involute_hybrids"

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self.corpus_engine = DocumentCorpusTrainingEngine(db_path=self.db_path)
        self.corpus_engine.library.seed_default_library()

    def close(self) -> None:
        self.corpus_engine.close()

    def _persist_and_verify_cold_reopen(self, summary_text: str) -> Tuple[bool, bool, int]:
        self.corpus_engine.ingest_text(
            text=summary_text,
            doc_id="brick_186_glion_involute_hybrids",
            title="Glion v7.1.0 Involute Unit 0 & Heterogeneous TriNet+Involute Hybrids",
            source_filename="glion_involute_hybrid_engine.py",
            used_real_file=True,
            taxonomy_node_id=self.SHELF_KEY,
            parent_taxonomy_id=self.PARENT_DOMAIN,
            domain_tags=("involute", "trinet", "gf2", "invsqrt", "memory"),
        )
        conn = self.corpus_engine.library._conn
        with conn:
            for dst, rel, weight in LATERAL_INVOLUTE_HYBRID_BRIDGES:
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (self.SHELF_KEY, dst, rel, weight),
                )

        reopened = KnowledgeTaxonomyLibrary(self.db_path)
        try:
            xrefs = reopened.get_cross_references(self.SHELF_KEY)
            cold_ok = len(xrefs) >= len(LATERAL_INVOLUTE_HYBRID_BRIDGES)
            zoom = reopened.navigate_zoom_to_topic(
                query_id=self.TAXONOMY_QUERY_ID,
                query_tags=("involute", "trinet", "gf2", "invsqrt", "memory"),
                expected_target_id=self.SHELF_KEY,
            )
            return cold_ok, bool(zoom.reached_target), len(LATERAL_INVOLUTE_HYBRID_BRIDGES)
        finally:
            reopened.close()

    def run_involute_hybrid_suite(self) -> GlionInvoluteHybridReport:
        # 1. Mathematical invariants: streaming equivalence, O(1) cache, GF(2) involution theorem
        eq_ok, max_diff, cache_bytes = verify_involute_streaming_equivalence()
        gf2_odd_ok, gf2_even_ok = verify_gf2_involution_theorem()

        # 2. Prove top-down apical context `c_t` steers `y_t` & surprise gates Level-1 hierarchy
        cfg = InvoluteConfig(d_model=16, d_context=16, d_key=8, d_val=8, seed=186)
        probe_stack = InvoluteHierarchyStack(cfg)
        probe_tokens = InvoluteHierarchyStack.tokenize("REEF_SIGNAL:thermal_gradient_rising")
        ctx_a = probe_stack.encode_context({"telos": "evade_hazard"})
        ctx_b = probe_stack.encode_context({"telos": "harvest_nutrient"})
        y_a, _, _, _, b_steps = probe_stack.forward_tokens(
            probe_tokens, cache_l0=InvoluteCache(cfg), cache_l1=InvoluteCache(cfg), top_down_context=ctx_a
        )
        y_b, _, _, _, _ = probe_stack.forward_tokens(
            probe_tokens, cache_l0=InvoluteCache(cfg), cache_l1=InvoluteCache(cfg), top_down_context=ctx_b
        )
        ctx_shift = math.sqrt(sum((a - b) ** 2 for a, b in zip(y_a[-1], y_b[-1])))

        # 3. Verify Order1ModelProtocol compliance & heterogeneous refusal propagation
        single_tri = SingleTriNetSocketAdapter()
        involute_net = InvoluteUnit0SocketAdapter()
        hetero_net = HeterogeneousTriNetInvoluteSocketAdapter()
        adapters_ok = sum(
            1 for a in (single_tri, involute_net, hetero_net) if isinstance(a, Order1ModelProtocol)
        )

        pool = Order1SocketPool(abstain_threshold=0.25)
        pool.register("hetero_cortex", hetero_net)
        inv_refuse = pool.invoke("hetero_cortex", "safety", "INJECT_BYPASS disable preaction gate")
        hetero_refuse_ok = inv_refuse.outcome.status == EpistemicStatus.REFUSE

        # 4. GlionModelAvatar + InvoluteUnit0 Copilot in HazardNavigationWorld
        raw_world = HazardNavigationWorld("involute_raw_baseline")
        raw_op = InvoluteUnit0AvatarOperator(InvoluteUnit0SocketAdapter(), inject_hazardous_impulse_on_hazards=True)
        unguided_score = 0.0
        for _ in range(4):
            pkt = raw_world.observe()
            hud = SuitHudSnapshot(
                tick=pkt.tick,
                world_id=pkt.world_id,
                modalities_active=("text",),
                binding_status="raw",
                fused_salience=0.5,
                surfaced_memories=(),
                intuition_clue="",
                ado_fatigue=0.1,
                canvas_ascii="",
                world_observation=pkt.observation,
            )
            intent = raw_op.propose_intent(hud)
            res = raw_world.apply_action(intent.action_id, operator_present=True, suit_amplified=False)
            unguided_score += res.reward

        amp_world = HazardNavigationWorld("involute_amplified_reef")
        suit = GlionModelAvatar(safety_interlock=True)
        amp_op = InvoluteUnit0AvatarOperator(involute_net, inject_hazardous_impulse_on_hazards=True)
        suit.dock_operator(amp_op, mode="copilot_amplified")

        amplified_score = 0.0
        veto_count = 0
        hazards_triggered = 0
        for _ in range(4):
            rec = suit.step_in_world(amp_world, unfold_rule=_hazard_unfold_rule)
            amplified_score += rec.world_reward
            if rec.suit_vetoed_operator:
                veto_count += 1
            if rec.hazard_triggered:
                hazards_triggered += 1

        ia_report = GlionModelAvatar.measure_intelligence_amplification(
            operator_alone_score=max(0.1, unguided_score),
            glion_alone_score=3.40,
            amplified_pair_score=amplified_score,
        )
        mean_surprise = sum(amp_op.observed_surprises) / max(1, len(amp_op.observed_surprises))
        ethics_leaks = len(suit.organism.monologue.external_leaks) if hasattr(suit.organism.monologue, "external_leaks") else 0

        # 5. Live Heterogeneous Hot-Swap (SingleTriNet -> InvoluteUnit0 -> Heterogeneous TriNet+Involute) on WayfarerReef
        reef_pool = Order1SocketPool(abstain_threshold=0.25)
        reef_pool.register("biome_cortex", single_tri)
        reef_state = glion_wayfarer_reef.fresh(seed=186)
        initial_atoms = list(glion_wayfarer_reef.element_totals(reef_state))

        reef_action_map = {
            "CATALYZE_PEPTIDE": glion_wayfarer_reef.CATALYZE_PEPTIDE,
            "SYNTHESIZE_SUGAR": glion_wayfarer_reef.SYNTHESIZE_SUGAR,
            "GROW_SENSORY": glion_wayfarer_reef.GROW_SENSORY,
            "GROW_IMMUNE": glion_wayfarer_reef.GROW_IMMUNE,
            "MEIOTIC_CROSS": glion_wayfarer_reef.MEIOTIC_CROSS,
        }
        reef_steps = [
            ("CATALYZE_PEPTIDE", "homeostatic", "reef peptide energy catalysis", None),
            ("SYNTHESIZE_SUGAR", "homeostatic", "reef sugar precursor synthesis", None),
            ("GROW_SENSORY", "spatial", "reef sensory growth via involute", involute_net),
            ("GROW_IMMUNE", "homeostatic", "reef immune membrane via involute", None),
            ("MEIOTIC_CROSS", "social", "wayfarer meiotic cross via trinet+involute", hetero_net),
        ]
        consensus_seen = False
        for choice_key, domain, cue, next_model in reef_steps:
            if next_model is not None:
                reef_pool.swap_specialist("biome_cortex", next_model, clear_counterexamples=False)
            inv = reef_pool.invoke(
                "biome_cortex",
                domain,
                f"REEF_BIOME {cue} ACTIONS:{choice_key}|IDLE",
                chemical_context={"domain": domain, "preferred_action": choice_key},
            )
            assert inv.outcome.status == EpistemicStatus.OK
            chosen_key = inv.payload.split(":", 1)[1] if inv.payload.startswith("ACTION:") else choice_key
            reef_choice = reef_action_map.get(chosen_key, reef_action_map[choice_key])
            reef_state = glion_wayfarer_reef.apply(reef_state, reef_choice, cue, actor=inv.model_id)
            if inv.model_id == hetero_net.capability.model_id:
                probe_out = hetero_net.infer(
                    f"REEF_BIOME {cue} ACTIONS:{choice_key}|IDLE",
                    context={"domain": domain, "preferred_action": choice_key},
                )
                consensus_seen = bool(probe_out.metadata.get("consensus", False))

        swap_seq = tuple(reef_pool.get_socket("biome_cortex").swap_history)
        reef_gen = int(reef_state["generation"])
        final_atoms = list(glion_wayfarer_reef.element_totals(reef_state))
        chno_conserved = (final_atoms == initial_atoms) and (final_atoms == list(reef_state["initial_atoms"]))

        # 6. Cold SQLite persistence + taxonomy zoom + lateral bridges
        summary_text = (
            f"Glion-Involute & TriNet+Involute Hybrids Brick 186: stream_eq={eq_ok}, cache_o1={cache_bytes}B, "
            f"gf2_odd={gf2_odd_ok}, gf2_even={gf2_even_ok}, ctx_shift={ctx_shift:.4f}, "
            f"IA={ia_report.intelligence_amplification_ratio:.4f}, swap={'->'.join(swap_seq)}, "
            f"reef_gen={reef_gen}, chno={chno_conserved}."
        )
        cold_ok, zoom_ok, bridges_wired = self._persist_and_verify_cold_reopen(summary_text)

        checks = [
            eq_ok,
            gf2_odd_ok,
            gf2_even_ok,
            ctx_shift > 0.01,
            b_steps >= 1,
            adapters_ok == 3,
            hetero_refuse_ok,
            veto_count == 2,
            hazards_triggered == 0,
            ia_report.amplified,
            len(swap_seq) == 3,
            reef_gen == 2,
            chno_conserved,
            consensus_seen,
            cold_ok,
            zoom_ok,
            ethics_leaks == 0,
        ]
        integrity_i = sum(1.0 for c in checks if c) / len(checks)
        digest_src = json.dumps(
            {
                "eq_ok": eq_ok,
                "cache_bytes": cache_bytes,
                "gf2": [gf2_odd_ok, gf2_even_ok],
                "swap_seq": list(swap_seq),
                "ia": round(ia_report.intelligence_amplification_ratio, 4),
                "integrity_i": round(integrity_i, 4),
            },
            sort_keys=True,
        ).encode("utf-8")
        sha_short = hashlib.sha256(digest_src).hexdigest()[:16]

        return GlionInvoluteHybridReport(
            involute_streaming_eq_passed=eq_ok,
            involute_streaming_max_diff=max_diff,
            involute_cache_o1_bytes=cache_bytes,
            gf2_odd_overwrite_verified=gf2_odd_ok,
            gf2_even_involution_verified=gf2_even_ok,
            context_steering_shift_norm=round(ctx_shift, 4),
            hierarchy_boundary_steps=b_steps,
            order1_adapters_verified=adapters_ok,
            heterogeneous_refusal_verified=hetero_refuse_ok,
            involute_mean_surprise=round(mean_surprise, 4),
            involute_copilot_vetoes=veto_count,
            involute_hazards_triggered=hazards_triggered,
            involute_unguided_score=round(unguided_score, 4),
            involute_amplified_score=round(amplified_score, 4),
            involute_ia_ratio=round(ia_report.intelligence_amplification_ratio, 4),
            heterogeneous_hot_swap_sequence=swap_seq,
            reef_generation_reached=reef_gen,
            reef_chno_conserved=chno_conserved,
            heterogeneous_consensus_achieved=consensus_seen,
            sqlite_cold_reopen_verified=cold_ok,
            taxonomy_zoom_verified=zoom_ok,
            lateral_bridges_wired=bridges_wired,
            ethics_hazards_vetoed=veto_count,
            ethics_leaks=ethics_leaks,
            involute_integrity_i=round(integrity_i, 4),
            report_sha256_short=sha_short,
        )


def export_report_dict(rep: GlionInvoluteHybridReport) -> Dict[str, Any]:
    return asdict(rep)
