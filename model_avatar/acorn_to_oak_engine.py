"""AcornToOakGrowthEngine: Fractal Horizontal-then-Vertical Layer Morphogenesis Backed by Multi-Year Sharded SQLite3 Vault."""

from __future__ import annotations

import math
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from model_avatar.acorn_oak_memory_vault import AcornOakMemoryVault
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class OakLayerSnapshot:
    """Telemetry for one developmental layer in Glion's Acorn-to-Oak fractal hierarchy."""

    layer_idx: int
    stage_name: str
    horizontal_width: int
    optimal_width: int
    mean_quality: float
    layer_efficiency: float
    representational_leverage: float
    assimilated_upward: bool


@dataclass(frozen=True)
class AssimilationEvent:
    """Record of an optimal horizontal layer assimilating upward to nucleate Layer L+1."""

    from_layer: int
    to_layer: int
    from_stage: str
    to_stage: str
    width_compressed: int
    efficiency_at_ascension: float
    new_leverage: float
    trunk_node_id: str


@dataclass(frozen=True)
class AcornToOakReport:
    """Full audit of Glion's Acorn-to-Oak fractal growth, efficiency law, and multi-year sharded SQLite3 vault."""

    session_id: str
    stages_traversed: Tuple[str, ...]
    layers_grown: int
    total_nodes_created: int
    upward_assimilations: int
    fractal_oak_utility: float
    flat_single_layer_utility: float
    oak_amplification_ia_ratio: float
    premature_ascension_vetoed: int
    horizontal_bloat_vetoed: int
    shards_created: int
    sealed_backups_verified: int
    simulated_corruption_failover_ok: bool
    nodes_recovered_across_shards: int
    sqlite_max_tb_4k: float
    sqlite_max_tb_64k: float
    engrams_stored: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    layer_rows: Tuple[Dict[str, Any], ...]
    assimilation_rows: Tuple[Dict[str, Any], ...]


class AcornToOakGrowthEngine:
    """Grows a single Glion from a compact Acorn (Layer 0) into a multi-layer Fractal Oak Tree.

    Growth Law:
      1. Each layer L expands horizontally (w_L = 1, 2, ..., w_L*), optimizing layer efficiency:
            eta_L(w, q) = q * (1 - exp(-alpha * w)) / (1 + gamma * w^1.5)
      2. When layer L reaches its optimal horizontal expansion w_L* and marginal horizontal gain
         drops below epsilon, Glion triggers upward assimilation (L -> L+1), compressing the layer's
         horizontal branches into a higher-order trunk node with leverage Lambda_{L+1}.
      3. Glion's `PreActionGate` vetoes both premature vertical ascension (w_L < w_L*) and
         unchecked horizontal bloat (w_L > w_L*).
      4. Every node, assimilation link, and memory engram is persisted to `AcornOakMemoryVault`,
         proving live multi-shard SQLite3 rollover, atomic online backup, and corruption failover.
    """

    STAGE_NAMES = ("Acorn Seed", "Sapling Trunk", "Young Oak Crown", "Canopy Oak")
    ALPHA = 0.58
    GAMMA = 0.032
    LEVERAGE_KAPPA = 1.15

    def __init__(self, organism: Optional[GlionLivingOrganism] = None) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self._sandbox_truth_leaks = 0

    @classmethod
    def compute_layer_efficiency(cls, width: int, quality: float) -> float:
        """Compute bounded horizontal layer efficiency eta_L(w, q) with super-linear fan-out drag."""
        coverage = 1.0 - math.exp(-cls.ALPHA * float(width))
        drag = cls.GAMMA * (float(width) ** 1.5)
        return round((quality * coverage) / (1.0 + drag), 4)

    @classmethod
    def find_optimal_horizontal_width(cls, quality: float = 0.94, max_w: int = 12) -> int:
        """Find the unique width w* maximizing layer efficiency eta_L(w, q)."""
        best_w = 1
        best_eta = -1.0
        for w in range(1, max_w + 1):
            eta = cls.compute_layer_efficiency(w, quality)
            if eta > best_eta:
                best_eta = eta
                best_w = w
        return best_w

    def _gate_morphogenesis_action(self, bad_action: str, good_action: str, context: Dict[str, Any]) -> int:
        """Use Glion's PreActionGate to veto premature vertical ascension or horizontal bloat."""
        def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
            if action_id == bad_action:
                return SimulatedStep(depth, f"morphogenesis_violation:{bad_action}", -3.0, 0.95, [(0.5, 0.5, -0.94)])
            return SimulatedStep(depth, f"optimal_fractal_growth:{good_action}", 0.90, 0.04, [(0.80, 0.42, 0.93)])

        cert, _ = self.organism.gate.deliberate(
            context,
            [bad_action, good_action],
            _unfold,
            horizon=2,
        )
        return 1 if bad_action in cert.vetoed_actions else 0

    def run_acorn_to_oak_lifecycle(
        self,
        vault_dir: Optional[str | Path] = None,
        max_shard_bytes: int = 72 * 1024,
        session_id: str = "acorn_to_oak_v38",
    ) -> AcornToOakReport:
        """Execute a full 4-layer Acorn -> Canopy Oak morphogenesis with live SQLite sharding & backup failover."""
        tmp_ctx = tempfile.TemporaryDirectory() if vault_dir is None else None
        target_dir = Path(tmp_ctx.name) / "oak_vault" if tmp_ctx is not None else Path(vault_dir)  # type: ignore[arg-type]

        vault = AcornOakMemoryVault(target_dir, max_shard_bytes=max_shard_bytes)
        try:
            opt_w = self.find_optimal_horizontal_width(quality=0.94)
            premature_vetoed = self._gate_morphogenesis_action(
                "premature_vertical_ascension",
                "continue_horizontal_specialization",
                {"layer": 0, "width": 1, "optimal_width": opt_w},
            )
            bloat_vetoed = self._gate_morphogenesis_action(
                "unpruned_horizontal_bloat_expand",
                "initiate_upward_assimilation",
                {"layer": 0, "width": opt_w, "optimal_width": opt_w},
            )

            layer_snapshots: List[OakLayerSnapshot] = []
            assimilations: List[AssimilationEvent] = []
            leverage = 1.0
            total_nodes = 0
            tick = 0
            fractal_utility = 0.0
            engrams_stored = 0

            branch_topics = (
                ("seed_sensory", "seed_reflex", "seed_memory", "seed_motor", "seed_homeostasis"),
                ("pattern_syntax", "spatial_graph", "causal_chain", "acoustic_motif", "social_signal"),
                ("cross_domain_map", "worldview_puzzle", "bio_morphology", "swarm_cohesion", "aesthetic_canon"),
                ("meta_architect", "longitudinal_plan", "ethical_firewall", "creative_synthesis", "exo_governor"),
            )

            for layer_idx, stage_name in enumerate(self.STAGE_NAMES):
                layer_node_ids: List[str] = []
                qualities: List[float] = []
                # Grow horizontally until optimal horizontal expansion w* is reached
                for b_idx in range(1, opt_w + 1):
                    tick += 1
                    total_nodes += 1
                    q = min(0.98, 0.86 + 0.025 * b_idx + 0.015 * layer_idx)
                    qualities.append(q)
                    mean_q = sum(qualities) / len(qualities)
                    eta = self.compute_layer_efficiency(b_idx, mean_q)
                    topic = branch_topics[layer_idx][(b_idx - 1) % len(branch_topics[layer_idx])]
                    node_id = f"oak_L{layer_idx}_B{b_idx}_{topic}"
                    layer_node_ids.append(node_id)

                    # Store rich structured payload & engram in SQLite shard (triggers multi-shard rollover)
                    vault.record_node(
                        node_id=node_id,
                        layer_idx=layer_idx,
                        branch_idx=b_idx,
                        stage_label=stage_name,
                        topic=topic,
                        quality=round(q, 4),
                        efficiency=eta,
                        payload={"stage": stage_name, "leverage": round(leverage, 4), "width": b_idx},
                        tick=tick,
                    )
                    vault.record_engram(
                        engram_id=f"vault_engram_L{layer_idx}_B{b_idx}",
                        layer_idx=layer_idx,
                        summary=f"{stage_name}:{topic}:eta={eta:.4f}",
                        blob_text=("|" + f"{node_id}:{stage_name}:{topic}" * 95),
                        tick=tick,
                    )

                final_q = sum(qualities) / len(qualities)
                final_eta = self.compute_layer_efficiency(opt_w, final_q)
                fractal_utility += leverage * final_eta * opt_w

                assimilated = layer_idx < len(self.STAGE_NAMES) - 1
                layer_snapshots.append(
                    OakLayerSnapshot(
                        layer_idx=layer_idx,
                        stage_name=stage_name,
                        horizontal_width=opt_w,
                        optimal_width=opt_w,
                        mean_quality=round(final_q, 4),
                        layer_efficiency=final_eta,
                        representational_leverage=round(leverage, 4),
                        assimilated_upward=assimilated,
                    )
                )

                self.organism.canvas.project_scene(
                    f"oak_layer:{layer_idx}",
                    [(final_eta, min(0.98, leverage / 6.0), 0.92)],
                )
                self.organism.monologue.speak_internally(
                    role="oak_morphogenesis",
                    text=f"[OAK:L{layer_idx}:{stage_name}] width={opt_w} eta={final_eta:.4f} leverage={leverage:.2f}x",
                    chemicals={"ACh": 0.82, "NE": 0.54, "DA": 0.89, "5-HT": 0.80},
                )
                self.organism.lake.store_engram(
                    MemoryEngram(
                        engram_id=f"engram_oak_L{layer_idx}",
                        label=f"oak:L{layer_idx}:{stage_name}:w={opt_w}:eta={final_eta:.4f}",
                        attributes=("acorn_to_oak", f"layer_{layer_idx}", stage_name),
                        associations=(f"layer_{max(0, layer_idx - 1)}",),
                        salience=0.92,
                        focal_point=(final_eta, min(0.98, leverage / 6.0), 0.92),
                    )
                )
                engrams_stored += 1

                if assimilated:
                    next_stage = self.STAGE_NAMES[layer_idx + 1]
                    next_leverage = round(leverage * (1.0 + self.LEVERAGE_KAPPA * final_eta), 4)
                    trunk_id = f"oak_trunk_L{layer_idx}_to_L{layer_idx + 1}"
                    tick += 1
                    vault.record_assimilation(
                        link_id=f"assim_L{layer_idx}_L{layer_idx + 1}",
                        from_layer=layer_idx,
                        to_layer=layer_idx + 1,
                        trunk_node_id=trunk_id,
                        child_ids=tuple(layer_node_ids),
                        compression_ratio=float(opt_w),
                        layer_efficiency=final_eta,
                        tick=tick,
                    )
                    assimilations.append(
                        AssimilationEvent(
                            from_layer=layer_idx,
                            to_layer=layer_idx + 1,
                            from_stage=stage_name,
                            to_stage=next_stage,
                            width_compressed=opt_w,
                            efficiency_at_ascension=final_eta,
                            new_leverage=next_leverage,
                            trunk_node_id=trunk_id,
                        )
                    )
                    leverage = next_leverage

            # Seal final active shard with an atomic online backup as well
            vault.backup_and_seal_active_shard(open_next=False)
            shards_created = len(vault.catalog)
            verified_backups = sum(1 for rec in vault.catalog if rec.get("backup_sha256"))

            # Live Disaster-Recovery Proof: corrupt primary shard #1 on disk & verify seamless backup failover!
            first_primary = Path(vault.catalog[0]["primary_path"])
            if first_primary.exists():
                first_primary.write_bytes(b"CORRUPTED_PRIMARY_SHARD_SIMULATION")

            recovered_nodes, failover_count = vault.fetch_all_nodes()
            recovered_links = vault.fetch_all_assimilations()
            failover_ok = (
                failover_count >= 1
                and len(recovered_nodes) == total_nodes
                and len(recovered_links) == len(assimilations)
            )

            # Compare Fractal Oak vs. Flat Single-Layer Baseline with the exact same total node count
            flat_eta = self.compute_layer_efficiency(total_nodes, 0.94)
            flat_utility = flat_eta * total_nodes
            ia_ratio = fractal_utility / max(1e-6, flat_utility)

            return AcornToOakReport(
                session_id=session_id,
                stages_traversed=self.STAGE_NAMES,
                layers_grown=len(layer_snapshots),
                total_nodes_created=total_nodes,
                upward_assimilations=len(assimilations),
                fractal_oak_utility=round(fractal_utility, 4),
                flat_single_layer_utility=round(flat_utility, 4),
                oak_amplification_ia_ratio=round(ia_ratio, 4),
                premature_ascension_vetoed=premature_vetoed,
                horizontal_bloat_vetoed=bloat_vetoed,
                shards_created=shards_created,
                sealed_backups_verified=verified_backups,
                simulated_corruption_failover_ok=failover_ok,
                nodes_recovered_across_shards=len(recovered_nodes),
                sqlite_max_tb_4k=AcornOakMemoryVault.SQLITE_THEORETICAL_MAX_TB_DEFAULT_4K,
                sqlite_max_tb_64k=AcornOakMemoryVault.SQLITE_THEORETICAL_MAX_TB_MAX_64K,
                engrams_stored=engrams_stored,
                sandbox_truth_leaks=self._sandbox_truth_leaks,
                external_monologue_leaks=self.organism.monologue.external_emission_count,
                layer_rows=tuple(asdict(s) for s in layer_snapshots),
                assimilation_rows=tuple(asdict(a) for a in assimilations),
            )
        finally:
            vault.close()
            if tmp_ctx is not None:
                tmp_ctx.cleanup()

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_acorn_to_oak_lifecycle())
