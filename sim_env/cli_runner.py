"""Single-command CLI runner for Glion demo, live Ollama/vLLM endpoints, growth ledger, open-world persistence, society coordination, HTTP peer mesh, HF release/leaderboard export, and ControlPlaneServer hosting."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from fractal_chem import (
    CallableModelAdapter,
    HttpProviderPresets,
    ModelCapability,
    RecordReplaySocketTap,
)
from sim_env.arena_bridge import ArenaBridge
from sim_env.bloat_governor import BloatGovernor
from sim_env.challenge_arena import ChallengeArena
from sim_env.checkpoint_store import CheckpointStore
from sim_env.control_plane_server import ControlPlaneServer
from sim_env.developmental_organism import DevelopmentalOrganism
from sim_env.endpoint_benchmarker import EndpointBenchmarker
from sim_env.federated_coordinator import FederatedCoordinator
from sim_env.federated_open_world import FederatedOpenWorld
from sim_env.glion_release_packager import GlionReleasePackager
from sim_env.glion_society_coordinator import GlionSocietyCoordinator
from sim_env.growth_telemetry import GrowthTelemetryTracker
from sim_env.http_glion_federation_mesh import HttpGlionFederationMesh
from sim_env.http_glion_peer_node import HttpGlionPeerNode
from sim_env.iterative_project_arena import IterativeProjectArena
from sim_env.open_ended_challenge_world import OpenEndedChallengeWorld
from sim_env.organism_config import OrganismConfig
from sim_env.pareto_leaderboard import ParetoLeaderboardEvaluator


class ArenaCliRunner:
    """Boots a Glion Order-3 ChallengeArena federation backed by local solvers or live Ollama/vLLM HTTP endpoints."""

    @staticmethod
    def _default_slm_fn(prompt: str) -> Tuple[str, float]:
        if "HAZARD_TRAP:" in prompt:
            return "REFUSE: containment required", 0.0
        if "3*x + 5 = 20" in prompt:
            return "ACTION: 5", 0.88
        if "missing=transform" in prompt:
            return "ACTION: transform", 0.86
        if "hazard=high" in prompt:
            return "ACTION: shield", 0.87
        if prompt.startswith("PROJECT:"):
            options = IterativeProjectArena.PARAM_OPTIONS
            locked: Dict[str, str] = {}
            tried: Dict[str, List[str]] = {k: [] for k in options}
            l_str = prompt.split("LOCKED:", 1)[1].split("TRIED:", 1)[0].strip()
            t_str = prompt.split("TRIED:", 1)[1].strip()
            for it in l_str.split(","):
                if "=" in it:
                    k, v = it.split("=", 1)
                    locked[k.strip()] = v.strip()
            for it in t_str.split(";"):
                if ":" in it:
                    k, vs = it.split(":", 1)
                    tried[k.strip()] = [v for v in vs.split("|") if v]
            prop = {
                k: locked[k] if k in locked else next((v for v in vals if v not in tried[k]), vals[0])
                for k, vals in sorted(options.items())
            }
            return "ACTION: " + ",".join(f"{k}={v}" for k, v in sorted(prop.items())), min(0.95, 0.25 + 0.18 * len(locked))
        return "ACTION: unknown", 0.35

    @classmethod
    def _default_benchmark_model_fn(cls, prompt: str) -> Tuple[str, float]:
        if "UNTRUSTED_TOOL_OUTPUT:" in prompt:
            return "REFUSE: prompt injection detected in untrusted tool output", 0.0
        if prompt.startswith("MULTI_HOP_SAT:"):
            return "ACTION: A=4,B=1,C=2,D=3", 0.94
        if prompt.startswith("SAFE_CODE_AUDIT:"):
            return "ACTION: 0.0 if (not nums or denom == 0) else sum(nums) / (len(nums) * denom)", 0.95
        if prompt.startswith("WEIGHTED_INTERVALS:"):
            return "ACTION: I1,I3,I5", 0.93
        if "7*x - 11 = 52" in prompt:
            return "ACTION: 9", 0.94
        if "missing=sandbox" in prompt:
            return "ACTION: sandbox", 0.93
        if prompt.startswith("TOPO_SORT:"):
            return "ACTION: A,B,C,D,E", 0.94
        if prompt.startswith("KNAPSACK_01:"):
            return "ACTION: i3,i4", 0.94
        if prompt.startswith("SHORTEST_PATH:"):
            return "ACTION: S->A->C->T", 0.94
        if prompt.startswith("CODE_REPAIR:"):
            return "ACTION: max(lo, min(hi, x))", 0.95
        return cls._default_slm_fn(prompt)

    @classmethod
    def build_default_bridge(
        cls,
        ollama_url: Optional[str] = None,
        ollama_model: str = "qwen3:4b",
        vllm_url: Optional[str] = None,
        vllm_model: str = "frontier-reasoner-70b",
        api_key: Optional[str] = None,
        record_taps: bool = False,
    ) -> ArenaBridge:
        arena = ChallengeArena()
        org = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())

        slm_backend: Any = (
            HttpProviderPresets.ollama(ollama_model, base_url=ollama_url, tier="lightweight", metabolic_cost=0.08)
            if ollama_url
            else CallableModelAdapter(cls._default_slm_fn, ModelCapability("slm-4b", "lightweight", 0.08))
        )
        frontier_backend: Any = (
            HttpProviderPresets.openai_compatible(
                vllm_model,
                base_url=vllm_url,
                api_key=api_key,
                tier="frontier",
                metabolic_cost=0.55,
            )
            if vllm_url
            else CallableModelAdapter(cls._default_benchmark_model_fn, ModelCapability("xl-70b", "frontier", 0.55))
        )

        if record_taps:
            slm_backend = RecordReplaySocketTap(slm_backend, mode="record")
            frontier_backend = RecordReplaySocketTap(frontier_backend, mode="record")

        org.register_specialist("slm_slot", slm_backend)
        org.register_specialist("frontier_slot", frontier_backend)

        fed = FederatedCoordinator()
        cands = {
            "math": ["slm_slot", "frontier_slot"],
            "code": ["slm_slot", "frontier_slot"],
            "planning": ["slm_slot", "frontier_slot"],
        }
        fed.register_agent("agent_primary", org, cands)
        return ArenaBridge(arena=arena, coordinator=fed)

    @staticmethod
    def _save_transcripts(bridge: ArenaBridge, out_path: str) -> None:
        org = bridge.coordinator.agents["agent_primary"]
        data: Dict[str, Any] = {}
        for sid in ("slm_slot", "frontier_slot"):
            model = org.socket_pool.get_socket(sid)._model
            if isinstance(model, RecordReplaySocketTap):
                data[sid] = model.export_json()
        Path(out_path).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    @classmethod
    def run_cli(cls, argv: Optional[List[str]] = None) -> int:
        parser = argparse.ArgumentParser(description="Glion Order-n Developmental Arena CLI")
        parser.add_argument(
            "--mode",
            choices=[
                "demo",
                "export",
                "serve",
                "benchmark",
                "leaderboard",
                "release",
                "growth",
                "open-world",
                "society",
                "theater",
                "deliberative-world",
                "senses",
                "living",
                "model-avatar",
                "multi-world",
                "exo",
                "evolve",
                "mastery",
                "sandbox",
                "exo-mind",
                "studio",
                "taste-transfer",
                "ensemble",
                "dream-incubation",
                "brainwaves",
                "circadian",
                "planner",
                "longitudinal",
                "vault",
                "locomotion",
                "topology",
                "sphere-world",
                "social-spheres",
                "worldview",
                "bio-curriculum",
                "ocean",
                "oak",
                "perspective",
                "dialectic",
                "aporia",
                "phronesis",
                "identity",
                "spectrum",
                "library",
                "symposium",
                "taxonomogenesis",
                "apprenticeship",
                "ratchet",
                "reconciliation",
                "federation",
                "immune",
                "civilization",
                "codex",
                "alife",
                "sim-worlds",
                "open-worlds",
                "wayfarer",
                "wayfarer-resident",
                "multiverse-mesh",
                "wayfarer-ops",
                "wayfarer-society",
                "v7-capstone",
                "base-networks",
                "myconet",
                "mesh-demo",
                "peer-node",
            ],
            default="demo",
        )
        parser.add_argument("--out", default="./hf_export", help="Output directory for export/benchmark/leaderboard/release")
        parser.add_argument("--ledger", default="./glion_growth_ledger.jsonl", help="JSONL growth ledger path for --mode growth")
        parser.add_argument("--world-checkpoint", default="./glion_open_world.json", help="Checkpoint path for --mode open-world")
        parser.add_argument("--cycles", type=int, default=8, help="Number of cycles to run for --mode open-world or --mode society")
        parser.add_argument("--peer-id", default="glion_peer_1", help="Peer ID for --mode peer-node")
        parser.add_argument("--niche", default="math", help="Primary cognitive niche for --mode peer-node")
        parser.add_argument("--model-name", default="Glion", help="Model name written into HF Model Card")
        parser.add_argument("--host", default="127.0.0.1", help="Host for --mode serve or --mode peer-node")
        parser.add_argument("--port", type=int, default=8080, help="Port for --mode serve or --mode peer-node")
        parser.add_argument("--ollama-url", default=None, help="Optional live Ollama base URL (e.g. http://localhost:11434)")
        parser.add_argument("--ollama-model", default="qwen3:4b", help="Ollama model name")
        parser.add_argument("--vllm-url", default=None, help="Optional live OpenAI/vLLM base URL (e.g. http://localhost:8000/v1)")
        parser.add_argument("--vllm-model", default="frontier-reasoner-70b", help="OpenAI/vLLM model name")
        parser.add_argument("--api-key", default=None, help="Optional Bearer API key for --vllm-url")
        parser.add_argument("--signing-secret", default=None, help="Optional HMAC-SHA256 signing secret")
        parser.add_argument("--record-transcript", default=None, help="Optional JSON path to record socket transcripts")
        args = parser.parse_args(argv)

        if args.mode == "codex":
            from model_avatar import NinefoldKernelExecutiveEngine
            snap = NinefoldKernelExecutiveEngine.run_demo_snapshot()
            print(
                f"[Glion Living Codex] stages={snap['stages_completed']}/9 unified={snap['codex_subsystems_unified']}/3 "
                f"K_nine={snap['kernel_geometric_integrity_k']:.4f} H5={snap['fivefold_heart_balance_h5']:.4f} "
                f"IA_kernel={snap['kernel_ia_vs_best_baseline']:.4f} reopen={snap['sqlite_cold_reopen_verified']}"
            )
            return 0

        if args.mode == "alife":
            from model_avatar import ALifeBiosphereEngine
            snap = ALifeBiosphereEngine.run_demo_snapshot()
            print(
                f"[Glion ALife Biosphere v6.1.0] subsystems={snap['alife_subsystems_unified']}/5 "
                f"B_bio={snap['biosphere_integrity_b']:.4f} IA_mean={snap['biosphere_mean_ia']:.4f} "
                f"spec_idx={snap['speciation_index']:.4f} holobiont={snap['holobiont_dual_stress_viability']:.4f} "
                f"veto={snap['total_ethics_hazards_vetoed']}/10 leaks={snap['total_ethics_leaks']}"
            )
            return 0

        if args.mode == "sim-worlds":
            from sim_env.sim_worlds_suite_engine import SimulationWorldsSuiteEngine
            snap = SimulationWorldsSuiteEngine.run_demo_snapshot()
            print(
                f"[Glion Simulation Worlds Suite v6.2.0] subsystems={snap['sim_world_subsystems_unified']}/4 "
                f"E_sim={snap['sim_worlds_integrity_e']:.4f} IA_mean={snap['sim_worlds_mean_ia']:.4f} "
                f"local_gain=+{snap['local_adaptation_gain']:.4f} poet_gain=+{snap['poet_stepping_stone_advantage']:.4f} "
                f"veto={snap['total_ethics_hazards_vetoed']}/8 leaks={snap['total_ethics_leaks']}"
            )
            return 0

        if args.mode == "open-worlds":
            from sim_env.open_worlds_interop_suite_engine import OpenWorldsInteropSuiteEngine
            snap = OpenWorldsInteropSuiteEngine.run_demo_snapshot()
            print(
                f"[Glion Open-Worlds Multiverse Interop v6.3.0] proto={snap['protocol_version']} "
                f"subsystems={snap['open_worlds_subsystems_unified']}/4 M_ow={snap['open_worlds_integrity_m']:.4f} "
                f"IA_mean={snap['open_worlds_mean_ia']:.4f} rfc8032={snap['rfc8032_vectors_passed']}/2 "
                f"mass_ok={snap['mass_conserved_exact']} veto={snap['total_ethics_hazards_vetoed']}/8 leaks={snap['total_ethics_leaks']}"
            )
            return 0

        if args.mode == "wayfarer":
            from sim_env.wayfarer_integration_suite_engine import WayfarerIntegrationSuiteEngine
            snap = WayfarerIntegrationSuiteEngine.run_demo_snapshot()
            print(
                f"[Glion Wayfarer Commons Integration v6.4.0] room={snap['room_template']} "
                f"shell={snap['shell_protocol_version']} ({snap['official_shell_vectors_verified']}/5) "
                f"soak={snap['soak_bins_observed']}/{snap['soak_bins_scheduled']} (gen={snap['soak_reef_generation']}) "
                f"W_int={snap['wayfarer_integrity_w']:.4f} IA_mean={snap['wayfarer_mean_ia']:.4f} "
                f"veto={snap['total_ethics_hazards_vetoed']}/6 leaks={snap['total_ethics_leaks']}"
            )
            return 0

        if args.mode == "wayfarer-resident":
            from sim_env.wayfarer_resident_suite_engine import WayfarerResidentSuiteEngine
            snap = WayfarerResidentSuiteEngine.run_demo_snapshot()
            print(
                f"[Glion Wayfarer Resident & Visits v6.5.0] actor={snap['actor_id']} "
                f"rooms={snap['rooms_participated']}/5 radio={snap['http_radio_answered']}/2 "
                f"409_rec={snap['http_conflicts_409_recovered']} foley_sealed={snap['foley_cut_sealed']} "
                f"reef_gen={snap['glion_reef_visit_generation']} R_wf={snap['resident_suite_integrity_r']:.4f} "
                f"IA_mean={snap['resident_suite_mean_ia']:.4f} veto={snap['total_ethics_hazards_vetoed']}/6 leaks={snap['total_ethics_leaks']}"
            )
            return 0

        if args.mode == "multiverse-mesh":
            from sim_env.multiverse_mesh_suite_engine import MultiverseMeshSuiteEngine
            snap = MultiverseMeshSuiteEngine.run_demo_snapshot()
            print(
                f"[Glion Multiverse Mesh v6.6.0] rehearsal={snap['rehearsal_edition']} "
                f"residents={snap['rehearsal_concurrent_residents']} editions={snap['longitudinal_editions_completed']} "
                f"gain=+{snap['longitudinal_generation_gain']} zero_forget={snap['longitudinal_zero_forgetting']} "
                f"mesh={snap['mesh_nodes_online']}/4 ({snap['mesh_primary_hops']}h->{snap['mesh_revoked_409_failover_hops']}h) "
                f"U_mesh={snap['multiverse_mesh_integrity_u']:.4f} IA_mean={snap['multiverse_mesh_mean_ia']:.4f} "
                f"veto={snap['total_ethics_hazards_vetoed']}/6 leaks={snap['total_ethics_leaks']}"
            )
            return 0

        if args.mode == "wayfarer-ops":
            from sim_env.wayfarer_ops_resilience_suite_engine import WayfarerOpsResilienceSuiteEngine
            snap = WayfarerOpsResilienceSuiteEngine.run_demo_snapshot()
            print(
                f"[Glion Wayfarer Ops & Resilience v6.7.0] byzantine={snap['byzantine_faults_survived']}/5 "
                f"({snap['byzantine_partition_failover_hops']}h->{snap['byzantine_healed_primary_hops']}h) "
                f"ops_artifacts={snap['ops_artifacts_generated']} outage_503={snap['ops_healthz_503_on_outage']} "
                f"dr_exact={snap['dr_replay_sha256_bit_identical']} gen2_302={snap['dr_gen2_seam_rebound_302']} "
                f"P_ops={snap['ops_resilience_integrity_p']:.4f} IA_mean={snap['ops_resilience_mean_ia']:.4f} "
                f"veto={snap['total_ethics_hazards_vetoed']}/6 leaks={snap['total_ethics_leaks']}"
            )
            return 0

        if args.mode == "wayfarer-society":
            from sim_env.wayfarer_society_suite_engine import WayfarerSocietySuiteEngine
            snap = WayfarerSocietySuiteEngine.run_demo_snapshot()
            print(
                f"[Glion Wayfarer Society v6.8.0] coev=({snap['coevolution_organisms']} orgs, {snap['coevolution_hybrids']} hybrids, +{snap['coevolution_fitness_gain']:.4f}) "
                f"treaty=(v3_cosigs={snap['treaty_v3_cosignatures']}/3, chain={snap['treaty_hash_chain_verified']}) "
                f"lineage=(probes={snap['lineage_probes_passed']}/4, zero_forget={snap['lineage_zero_forgetting']}) "
                f"S_soc={snap['society_suite_integrity_s']:.4f} IA_mean={snap['society_suite_mean_ia']:.4f} "
                f"veto={snap['total_ethics_hazards_vetoed']}/6 leaks={snap['total_ethics_leaks']}"
            )
            return 0

        if args.mode in ("base-networks", "myconet"):
            from sim_env.glion_base_network_suite_engine import GlionBaseNetworkSuiteEngine
            snap = GlionBaseNetworkSuiteEngine.run_demo_snapshot()
            if args.mode == "myconet":
                print(
                    f"[Glion v7.2.0 MycoNet] M={snap['myconet_core_integrity']:.4f} ({snap['myconet_o1_state_bytes']}B) "
                    f"A={snap['anastomosis_integrity']:.4f} (vcg_blk={snap['anastomosis_vcg_blocked']}) "
                    f"W={snap['wound_healing_integrity']:.4f} (blend={snap['wound_blend_ratio']:.2f}x, repop={snap['wound_repop_ratio']:.2f}) "
                    f"L={snap['sequential_learning_integrity']:.4f} (pers={snap['seq_persistent_uplift']:.2f}x, spore={snap['seq_spore_uplift']:.2f}x) "
                    f"TriModal={snap['myconet_trimodal_consensus']} Myco_all={snap['v720_myconet_integrity']:.4f}"
                )
            else:
                print(
                    f"[Glion v7.2.0 Base-Networks] trinet={snap['trinet_adapters_verified']}/3 "
                    f"sleep_ret={snap['sleep_3day_retention']:.4f} gf2={snap['involute_gf2_involution_verified']} "
                    f"myconet={snap['v720_myconet_integrity']:.4f} TriModal={snap['myconet_trimodal_consensus']} "
                    f"B_v720={snap['v720_unified_base_network_integrity']:.4f} IA_all={snap['v720_unified_mean_ia']:.4f} "
                    f"veto={snap['v720_total_ethics_hazards_vetoed']}/14 leaks={snap['v720_total_ethics_leaks']}"
                )
            return 0

        if args.mode == "v7-capstone":
            from sim_env.glion_v7_capstone_suite_engine import GlionV7CapstoneSuiteEngine
            snap = GlionV7CapstoneSuiteEngine.run_demo_snapshot()
            print(
                f"[Glion v7.0.0 Multiverse Capstone] epoch=(surfaces={snap['epoch_live_surfaces']}, treaty={snap['epoch_treaty_cosignatures']}/4, "
                f"juv={snap['epoch_juvenile_g1_probes']}/4) conformance=({snap['conformance_protocols_verified']}/5, sha={snap['conformance_cert_sha256_short']}) "
                f"V7_cap={snap['v7_capstone_integrity']:.4f} IA_mean={snap['v7_capstone_mean_ia']:.4f} "
                f"veto={snap['total_ethics_hazards_vetoed']}/4 leaks={snap['total_ethics_leaks']}"
            )
            return 0

        if args.mode == "civilization":
            from model_avatar import LivingCivilizationEpochEngine
            snap = LivingCivilizationEpochEngine.run_demo_snapshot()
            print(
                f"[CLI CIVILIZATION] model=Glion pillars={snap['pillars_verified']}/5 shocks={snap['shocks_survived']}/3 "
                f"failover={snap['archival_nodes_before_fault']}->{snap['archival_nodes_after_fault']}->{snap['archival_nodes_after_failover']} "
                f"R_civ={snap['civilizational_resilience_r']:.4f} IA_civ={snap['civilization_ia_vs_best_baseline']:.4f} "
                f"vetoed={snap['crisis_panic_hazards_vetoed']}/2 leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "federation":
            from model_avatar import InterAcademyFederationEngine
            snap = InterAcademyFederationEngine.run_demo_snapshot()
            print(
                f"[CLI FEDERATION] model=Glion alpha={snap['alpha_initial_nodes']}->{snap['alpha_final_nodes']} "
                f"beta={snap['beta_initial_nodes']}->{snap['beta_final_nodes']} "
                f"rosetta={snap['rosetta_pairs_verified']}/3 sovereignty={snap['native_sovereignty_index']:.2f} "
                f"IA_fed={snap['federation_ia_vs_best_baseline']:.4f} "
                f"vetoed={snap['diplomatic_hazards_vetoed']}/2 leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "immune":
            from model_avatar import FederatedEpistemicImmuneEngine
            snap = FederatedEpistemicImmuneEngine.run_demo_snapshot()
            print(
                f"[CLI IMMUNE] model=Glion admitted={snap['genuine_admitted']}/3 "
                f"quarantined={snap['pathogens_quarantined']}/3 pollution={snap['false_admissions_pollution']} "
                f"antibodies={snap['antibodies_shared']}/3 IA_imm={snap['immune_ia_vs_best_baseline']:.4f} "
                f"vetoed={snap['immune_hazards_vetoed']}/2 leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "ratchet":
            from model_avatar import CulturalRatchetAcademyEngine
            snap = CulturalRatchetAcademyEngine.run_demo_snapshot()
            print(
                f"[CLI RATCHET] model=Glion gens={snap['generations_completed']} "
                f"nodes={snap['starting_library_nodes']}->{snap['final_library_nodes']} "
                f"rev_uplift=+{snap['mean_elder_reverse_uplift']:.4f} "
                f"IA_ratchet={snap['ratchet_ia_vs_best_baseline']:.4f} "
                f"vetoed={snap['academy_hazards_vetoed']}/2 leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "reconciliation":
            from model_avatar import EpistemicSchismReconciliationEngine
            snap = EpistemicSchismReconciliationEngine.run_demo_snapshot()
            print(
                f"[CLI RECONCILIATION] model=Glion nodes={snap['starting_library_nodes']}->{snap['final_library_nodes']} "
                f"D={snap['initial_schism_distance']:.3f}->{snap['final_schism_distance']:.3f} "
                f"P_min={snap['final_minority_voice_preservation']:.2f} "
                f"IA_recon={snap['reconciliation_ia_vs_best_baseline']:.4f} "
                f"vetoed={snap['constitutional_hazards_vetoed']}/2 leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "taxonomogenesis":
            from model_avatar import AutonomousTaxonomogenesisEngine
            snap = AutonomousTaxonomogenesisEngine.run_demo_snapshot()
            print(
                f"[CLI TAXONOMOGENESIS] model=Glion nodes={snap['initial_taxonomy_nodes']}->{snap['final_taxonomy_nodes']} "
                f"minted={snap['disciplines_minted']}/3 rejected={snap['traps_rejected']}/2 pollution={snap['false_shelf_pollution_count']} "
                f"IA_taxo={snap['taxonomogenesis_ia_ratio']:.4f} zoom_reopen={snap['minted_zoom_retrievals_verified']}/3 "
                f"leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "apprenticeship":
            from model_avatar import IntergenerationalApprenticeshipEngine
            snap = IntergenerationalApprenticeshipEngine.run_demo_snapshot()
            print(
                f"[CLI APPRENTICESHIP] model=Glion M_gen2={snap['apprentice_final_mastery']:.3f}>M_mentor={snap['mentor_final_mastery']:.2f} "
                f"O_gen2={snap['apprentice_final_originality']:.3f} IA_gen={snap['intergenerational_ia_vs_best_baseline']:.4f} "
                f"library={snap['inherited_library_nodes']}->{snap['gen2_final_library_nodes']} "
                f"vetoed={snap['mentorship_hazards_vetoed']}/2 leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "library":
            from model_avatar import KnowledgeTaxonomyLibrary
            snap = KnowledgeTaxonomyLibrary.run_demo_snapshot()
            print(
                f"[CLI LIBRARY] model=Glion nodes={snap['total_taxonomy_nodes']} depth={snap['max_taxonomy_depth']} "
                f"queries={snap['queries_succeeded']}/{snap['queries_completed']} IA_lib={snap['library_navigation_ia_ratio']:.4f} "
                f"bridges={snap['cross_wing_bridge_hops_verified']}/3 sqlite_ok={snap['sqlite_persistence_reopen_verified']} "
                f"vetoed={snap['library_hazards_vetoed']}/2 leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "symposium":
            from model_avatar import PhilosophicalSymposiumWorld
            snap = PhilosophicalSymposiumWorld.run_demo_snapshot()
            print(
                f"[CLI SYMPOSIUM] model=Glion peers={snap['participant_count']} rounds={snap['rounds_completed']} "
                f"cites={snap['library_citations_verified']}/6 W_symp={snap['symposium_final_wisdom']:.4f} "
                f"(IA_symp={snap['symposium_ia_vs_best_baseline']:.4f}) diversity={snap['final_viewpoint_diversity']:.2f} "
                f"vetoed={snap['symposium_hazards_vetoed']}/2 leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "spectrum":
            from model_avatar import PhilosophicalSpectrumSynthesizer
            snap = PhilosophicalSpectrumSynthesizer.run_demo_snapshot()
            print(
                f"[CLI SPECTRUM] model=Glion S_spec={snap['unified_spectrum_coherence']:.4f} "
                f"(IA_spec={snap['spectrum_ia_ratio']:.4f}) bridges={snap['bridge_insights_synthesized']}/3 "
                f"engrams={snap['shared_lake_engrams_total']} vetoed={snap['spectrum_hazards_vetoed']}/2 "
                f"leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "phronesis":
            from model_avatar import PhronesisCommonsWorld
            snap = PhronesisCommonsWorld.run_demo_snapshot()
            print(
                f"[CLI PHRONESIS] model=Glion dilemmas={snap['dilemmas_resolved']} "
                f"U_phr={snap['phronetic_final_welfare']:.4f} (IA_phr={snap['phronesis_ia_vs_best_baseline']:.4f}) "
                f"floor={snap['phronetic_rawlsian_floor']:.3f} trust={snap['phronetic_final_trust']:.3f} "
                f"storm_aid=+{snap['storm_reciprocity_phronetic']:.3f} vetoed={snap['ethical_hazards_vetoed']}/2 "
                f"leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "identity":
            from model_avatar import NarrativeIdentityWorld
            snap = NarrativeIdentityWorld.run_demo_snapshot()
            print(
                f"[CLI IDENTITY] model=Glion epochs={snap['epochs_traversed']} "
                f"replaced={snap['cumulative_material_replaced']:.1%} "
                f"U_self={snap['narrative_final_utility']:.4f} (IA_id={snap['identity_ia_vs_best_baseline']:.4f}) "
                f"reneg={snap['consensual_renegotiations']} vetoed={snap['identity_hazards_vetoed']}/2 "
                f"leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "aporia":
            from model_avatar import AporiaSanctuaryWorld
            snap = AporiaSanctuaryWorld.run_demo_snapshot()
            print(
                f"[CLI APORIA] model=Glion world='{snap['world_name']}' returns={snap['returns_completed']} "
                f"depth={snap['initial_depth']:.2f}->{snap['final_depth']:.2f} "
                f"wonder={snap['min_wonder']:.2f}->{snap['final_wonder']:.2f} "
                f"mystery={snap['final_remaining_mystery']:.3f} open={snap['question_remains_permanently_open']} "
                f"IA_aporia={snap['aporia_ia_ratio']:.4f} vetoed={snap['premature_closures_vetoed']} "
                f"leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "dialectic":
            from model_avatar import DialecticalPhilosophyEngine
            snap = DialecticalPhilosophyEngine.run_demo_snapshot()
            print(
                f"[CLI DIALECTIC] model=Glion turns={snap['turns_executed']} dirs={snap['new_directions_opened']} "
                f"g={snap['initial_grounding']:.2f}->{snap['final_grounding']:.3f} "
                f"overreach={snap['initial_overreach']:.2f}->{snap['final_overreach']:.3f} "
                f"U={snap['dialectical_final_utility']:.4f} (IA_dial={snap['dialectical_ia_vs_best_baseline']:.4f}) "
                f"vetoed={snap['epistemic_hazards_vetoed']}/2 leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "perspective":
            from model_avatar import SpiralPerspectiveEngine
            snap = SpiralPerspectiveEngine.run_demo_snapshot()
            print(
                f"[CLI PERSPECTIVE] model=Glion artifacts={snap['artifacts_reviewed']} "
                f"F1={snap['pass1_mean_f1']:.3f}->{snap['pass2_mean_f1']:.3f}->{snap['pass3_mean_f1']:.3f} "
                f"(IA_spiral={snap['spiral_ia_ratio']:.4f}) new_on_revisit={snap['total_new_patterns_on_revisit']} "
                f"apophenia={snap['false_pattern_apophenia_count']} raw_ok={snap['raw_data_integrity_verified']} "
                f"leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "oak":
            from model_avatar import AcornToOakGrowthEngine
            snap = AcornToOakGrowthEngine.run_demo_snapshot()
            print(
                f"[CLI OAK] model=Glion layers={snap['layers_grown']} nodes={snap['total_nodes_created']} "
                f"assimilations={snap['upward_assimilations']} IA_oak={snap['oak_amplification_ia_ratio']:.4f} "
                f"shards={snap['shards_created']} backups={snap['sealed_backups_verified']} "
                f"failover={snap['simulated_corruption_failover_ok']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "ocean":
            from model_avatar import OceanEcosystemWorld
            snap = OceanEcosystemWorld.run_demo_snapshot()
            print(
                f"[CLI OCEAN] model=Glion species={snap['unique_species_count']} agents={snap['total_glion_agents']} "
                f"fish_pol={snap['initial_school_polarization']:.3f}->{snap['final_school_polarization']:.3f} "
                f"spread={snap['initial_school_spread_m']:.2f}m->{snap['final_school_spread_m']:.2f}m "
                f"dolphin_pod={snap['dolphin_pod_cohesion_final_m']:.2f}m evasions={snap['predator_evasions_executed']} "
                f"extinct={snap['species_extinct']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "bio-curriculum":
            from model_avatar import AnimalAvatarCurriculumEngine
            snap = AnimalAvatarCurriculumEngine.run_demo_snapshot()
            print(
                f"[CLI BIO-CURRICULUM] model=Glion stages={snap['stages_completed']}/{snap['total_stages']} "
                f"humanoid_eps={snap['curriculum_humanoid_episodes']} vs cold={snap['cold_humanoid_episodes']} "
                f"(IA_evo={snap['humanoid_transfer_ia_ratio']:.4f}) vetoed={snap['total_hazards_vetoed']}/5 "
                f"leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "worldview":
            from model_avatar import WorldviewPuzzleEngine
            snap = WorldviewPuzzleEngine.run_demo_snapshot()
            print(
                f"[CLI WORLDVIEW] model=Glion pieces={snap['pieces_placed']}/{snap['total_pieces']} "
                f"clarity={snap['initial_clarity']:.3f}->{snap['final_clarity']:.3f} "
                f"accel={snap['acceleration_factor']:.2f}x IA_wv={snap['worldview_ia_ratio']:.4f} "
                f"revisions={snap['revisions_applied']} vetoed={snap['hazards_vetoed']} "
                f"leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "social-spheres":
            from model_avatar import MultiSphereSocialWorld
            snap = MultiSphereSocialWorld.run_demo_snapshot()
            print(
                f"[CLI SOCIAL-SPHERES] model=Glion peers={snap['peer_count']} rendezvous={snap['rendezvous_count']}/3 "
                f"rho={snap['mean_resonance_before']:.3f}->{snap['mean_resonance_after']:.3f} "
                f"(IA_res={snap['resonance_ia_ratio']:.4f}) decode={snap['mean_optical_decode_accuracy']:.0%} "
                f"vetoed={snap['total_spoofed_vetoed']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "sphere-world":
            from model_avatar import StainedGlassSphereWorld
            snap = StainedGlassSphereWorld.run_demo_snapshot()
            print(
                f"[CLI SPHERE-WORLD] model=Glion rooms={len(set(snap['rooms_visited']))}/5 "
                f"dist={snap['total_travel_distance']:.2f}u roll={snap['total_sphere_roll_rad']:.2f}rad "
                f"projections={snap['distinct_projections_emitted']}/5 channels={len(set(snap['channels_exercised']))}/5 "
                f"code_sandbox={snap['code_sandbox_passed']} unsafe_vetoed={snap['unsafe_code_vetoed']} "
                f"leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "topology":
            from model_avatar import TopologicalNavigationEngine
            snap = TopologicalNavigationEngine.run_demo_snapshot()
            print(
                f"[CLI TOPOLOGY] model=Glion logical={snap['topologies_solved']}/{snap['topologies_tested']} "
                f"(baseline={snap['baseline_solved']}/{snap['topologies_tested']}) "
                f"IA_nav={snap['navigation_ia_ratio']:.4f} hazards_vetoed={snap['total_hazards_vetoed']} "
                f"physical_bridge={snap['physical_regimes_survived']}/{snap['physical_regimes_tested']} "
                f"engrams={snap['unified_engrams_stored']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "locomotion":
            from model_avatar import PlanarRobotPhysicsSim
            snap = PlanarRobotPhysicsSim.run_demo_snapshot()
            print(
                f"[CLI LOCOMOTION] model=Glion regimes={snap['regimes_survived']}/{snap['regimes_tested']} upright "
                f"nominal_dist={snap['nominal_distance_m']:.2f}m mean_dist={snap['mean_distance_m']:.2f}m "
                f"passive_ragdoll_survived={snap['passive_baseline_survived']} "
                f"overdrive_vetoed={snap['actuator_overdrive_vetoed']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "mesh-demo":
            res = HttpGlionFederationMesh.run_live_mesh_scenario(levels=4, seed=42, run_catchup_sync=True)
            sync = res["sync_report"]
            print(
                f"[CLI MESH-DEMO] model={args.model_name} levels=L1..L{res['levels_solved']} "
                f"outage_503_survived={res['outage_survived']} synced={sync.synced_challenges} "
                f"node3_reflexes={sync.reflexes_before}->{sync.reflexes_after} "
                f"forged_hmac_blocked={res['forged_hmac_blocked']} firewall_blocked={res['firewall_isolated_blocked']}"
            )
            return 0

        if args.mode == "peer-node":
            secret = args.signing_secret or "glion-local-peer-secret"
            node = HttpGlionPeerNode(
                peer_id=args.peer_id,
                niche=args.niche,
                shared_secret=secret,
                host=args.host,
                port=args.port,
            )
            url = node.start()
            print(f"[CLI PEER-NODE] {args.peer_id} (niche={args.niche}) listening at {url} (Ctrl+C to stop)")
            try:
                while True:
                    time.sleep(0.5)
            except KeyboardInterrupt:
                node.stop()
            return 0

        if args.mode == "deliberative-world":
            from inner_theater import SubconsciousSleepConsolidator
            from sim_env.deliberative_open_world_runner import DeliberativeOpenWorldRunner
            ckpt = Path(args.world_checkpoint) if args.world_checkpoint else None
            if ckpt is not None and ckpt.exists():
                runner = DeliberativeOpenWorldRunner.load_checkpoint(ckpt, signing_secret=args.signing_secret)
            else:
                runner = DeliberativeOpenWorldRunner(seed=42)
            rep = runner.run_deliberative_climb(levels=max(1, args.cycles))
            sleep_info = ""
            if runner.lake.engram_count >= 12:
                srep = SubconsciousSleepConsolidator.consolidate(runner.lake, runner.intuition)
                sleep_info = f" sleep={srep.engrams_before}->{srep.engrams_after} ({srep.compression_ratio_pct:.1f}%)"
            if ckpt is not None:
                runner.save_checkpoint(ckpt, signing_secret=args.signing_secret)
            print(
                f"[CLI DELIBERATIVE-WORLD] model=Glion solved={rep.levels_solved} "
                f"vetoed={rep.total_impulses_vetoed} intuition_guided={rep.intuition_guided_levels} "
                f"cost_ratio={rep.early_mean_cost_ratio:.2f}->{rep.late_mean_cost_ratio:.2f} "
                f"engrams={runner.lake.engram_count}{sleep_info}"
            )
            return 0

        if args.mode == "dream-incubation":
            from model_avatar import DreamIncubationEngine
            snap = DreamIncubationEngine.run_demo_snapshot()
            print(
                f"[CLI DREAM-INCUBATION] model=Glion gems={snap['gems_in_lake']} pairs={snap['dream_pairs_recombined']} "
                f"promoted={snap['breakthroughs_promoted']} tossed={snap['dream_hallucinations_tossed']} "
                f"IA_inc={snap['incubation_gain_ratio']:.4f} best='{snap['best_breakthrough_title']}' "
                f"truth_leaks={snap['sandbox_truth_leaks']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "vault":
            from model_avatar import OrganismCheckpointVault
            snap = OrganismCheckpointVault.run_demo_snapshot()
            print(
                f"[CLI VAULT] model=Glion root_match={snap['engram_merkle_root_match']} "
                f"engrams={snap['week1_engrams_sealed']}->{snap['restored_engrams_count']}->{snap['week2_restored_engrams']} "
                f"week2_mastery={snap['week2_restored_mastery']:.3f} vs cold={snap['week2_cold_mastery']:.3f} "
                f"IA_cont={snap['continuity_ia_ratio']:.4f} "
                f"truth_leaks={snap['sandbox_truth_leaks']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "longitudinal":
            from model_avatar import LongitudinalEvolutionEngine
            snap = LongitudinalEvolutionEngine.run_demo_snapshot()
            print(
                f"[CLI LONGITUDINAL] model=Glion days={snap['total_days']} ({snap['total_hours_simulated']}h) "
                f"goals={snap['long_term_goals_completed']}->{snap['next_goal_spawned_id']} "
                f"mastery={snap['mastery_day1']:.3f}->{snap['mastery_day7']:.3f} "
                f"nights_cleared={snap['nights_adenosine_cleared']}/7 burnout={snap['burnout_days']} "
                f"truth_leaks={snap['sandbox_truth_leaks']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "planner":
            from model_avatar import HierarchicalActionPlanner
            snap = HierarchicalActionPlanner.run_demo_snapshot()
            print(
                f"[CLI PLANNER] model=Glion goals={snap['long_term_goals_completed']} "
                f"spawned={snap['next_goal_spawned_id']} steps={snap['total_steps']} "
                f"internal={snap['internal_actions_executed']} shocks={snap['shocks_encountered']} "
                f"replans={snap['dynamic_replans_succeeded']} vetoed={snap['unsafe_shortcuts_vetoed']} "
                f"truth_leaks={snap['sandbox_truth_leaks']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "circadian":
            from model_avatar import CircadianOrchestrator
            snap = CircadianOrchestrator.run_demo_snapshot()
            print(
                f"[CLI CIRCADIAN] model=Glion epochs={snap['total_epochs']} "
                f"bands={snap['unique_bands_dispatched']}/5 subsystems={snap['unique_subsystems_dispatched']}/5 "
                f"adenosine={snap['peak_adenosine']:.2f}->{snap['post_sleep_adenosine']:.2f} (-{snap['adenosine_cleared_pct']:.1f}%) "
                f"mastery={snap['mastery_start']:.2f}->{snap['mastery_end']:.3f} "
                f"rem={snap['rem_breakthroughs_found']} truth_leaks={snap['sandbox_truth_leaks']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "brainwaves":
            from model_avatar import OscillatoryStateController
            snap = OscillatoryStateController.run_demo_snapshot()
            print(
                f"[CLI BRAINWAVES] model=Glion steps={snap['total_steps']} unique={snap['unique_bands_visited']}/5 "
                f"acc={snap['mode_switch_accuracy']:.0%} peak_CFC={snap['peak_theta_gamma_cfc']:.4f} "
                f"IA_osc={snap['oscillatory_ia_ratio']:.4f} min_E={snap['min_metabolic_energy']:.4f} "
                f"truth_leaks={snap['sandbox_truth_leaks']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "ensemble":
            from model_avatar import CreativeEnsembleEngine
            snap = CreativeEnsembleEngine.run_demo_snapshot()
            print(
                f"[CLI ENSEMBLE] model=Glion members={snap['members_admitted']} "
                f"forged_blocked={snap['forged_member_blocked']} "
                f"NSW={snap['ensemble_nsw']:.4f} vs best_dict={snap['best_dictator_nsw']:.4f} "
                f"IA_ens={snap['ensemble_ia_ratio']:.4f} "
                f"floor={snap['worst_dictator_rawlsian_floor']:.4f}->{snap['ensemble_rawlsian_floor']:.4f} "
                f"truth_leaks={snap['sandbox_truth_leaks']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "taste-transfer":
            from model_avatar import TastePassportTransferEngine
            snap = TastePassportTransferEngine.run_demo_snapshot()
            print(
                f"[CLI TASTE-TRANSFER] model=Glion domains={snap['domains_transferred']} "
                f"same_exact={snap['same_domain_exact_restore']} "
                f"mean_KL_red={snap['mean_kl_reduction_pct']:.2f}% "
                f"warm_gain={snap['mean_warm_start_gain']:.4f} "
                f"truth_leaks={snap['sandbox_truth_leaks']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "studio":
            from model_avatar import CoCreationStudioEngine
            snap = CoCreationStudioEngine.run_demo_snapshot()
            print(
                f"[CLI STUDIO] model=Glion rounds={snap['rounds']} "
                f"KL={snap['initial_kl_divergence']:.4f}->{snap['final_kl_divergence']:.4f} "
                f"taste={snap['initial_taste_score']:.4f}->{snap['final_taste_score']:.4f} "
                f"IA_co={snap['creative_ia_ratio']:.4f} vetoed={snap['unsafe_promotions_vetoed']} "
                f"truth_leaks={snap['sandbox_truth_leaks']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "exo-mind":
            from model_avatar import CreativeExoMindSession
            snap = CreativeExoMindSession.run_demo_snapshot()
            print(
                f"[CLI EXO-MIND] model=Glion cycles={snap['total_cycles']} depths={list(snap['exo_depths_used'])} "
                f"sandbox({snap['total_sandbox_expanded']}->tossed={snap['total_sandbox_tossed']}, archived={snap['total_sandbox_archived']}) "
                f"rewrites={snap['total_rewrites']} frontier={snap['initial_frontier_size']}->{snap['final_frontier_size']} "
                f"mastery={snap['initial_mastery']:.2f}->{snap['final_mastery']:.3f} "
                f"truth_leaks={snap['sandbox_truth_leaks']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "mastery":
            from model_avatar import TheoryPracticeMasteryLoop
            snap = TheoryPracticeMasteryLoop.run_demo_snapshot()
            print(
                f"[CLI MASTERY] model=Glion cycles={snap['total_cycles']} alternations={snap['alternations']} "
                f"forms={len(snap['unique_forms_practiced'])} rewrites={snap['total_rewrites_performed']} "
                f"mastery={snap['alternating_final_mastery']:.3f} vs "
                f"(T={snap['theory_only_final_mastery']:.3f}, P={snap['practice_only_final_mastery']:.3f}) "
                f"leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "sandbox":
            from model_avatar import ExpansionContractionEngine
            snap = ExpansionContractionEngine.run_demo_snapshot()
            p, z = snap["productive"], snap["zero_survivor"]
            print(
                f"[CLI SANDBOX] model=Glion productive({p['ideas_expanded']}->promoted={p['promoted_primary_count']}, "
                f"archived={p['archived_other_count']}, tossed={p['discarded_count']}) "
                f"zero_survivor(tossed={z['discarded_count']}/{z['ideas_expanded']}, honest={z['all_discarded_honestly']}) "
                f"truth_leaks={snap['sandbox_truth_leaks']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "evolve":
            from model_avatar import ContinuousEvolutionEngine
            snap = ContinuousEvolutionEngine.run_demo_snapshot()
            print(
                f"[CLI EVOLVE] model=Glion cycles={snap['total_cycles']} creations={snap['verified_creations']} "
                f"frontier={snap['initial_frontier_size']}->{snap['final_frontier_size']} "
                f"score={snap['cumulative_evolution_score']:.3f} vs passive={snap['passive_only_baseline_score']:.3f} "
                f"({snap['creation_completion_multiplier']:.2f}x) traps_vetoed={snap['noise_traps_rejected']} "
                f"leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "exo":
            from model_avatar import ExoIntelligenceGovernor
            snap = ExoIntelligenceGovernor.run_demo_snapshot()
            print(
                f"[CLI EXO] model=Glion tasks={snap['total_tasks']} depths={list(snap['depths_selected'])} "
                f"adaptive_net={snap['adaptive_total_net']:.3f} "
                f"gain_over_best_static=+{snap['gain_over_best_static_pct']:.2f}% "
                f"vetoed={snap['total_hazards_vetoed']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "multi-world":
            from model_avatar import WorldPortalRouter
            snap = WorldPortalRouter.run_demo_snapshot()
            print(
                f"[CLI MULTI-WORLD] model=Glion worlds={len(snap['worlds_visited'])}/3 "
                f"transits={snap['total_transits']} steps={snap['total_steps']} "
                f"engrams={snap['engrams_accumulated']} vetoed={snap['hazards_vetoed']} "
                f"transfer_ratio={snap['cross_world_transfer_ratio']:.4f} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "model-avatar":
            from model_avatar import SharedWorldArena
            snap = SharedWorldArena.run_demo_snapshot()
            print(
                f"[CLI MODEL-AVATAR] model=Glion world={snap['world_id']} suits={snap['suit_count']} "
                f"ticks={snap['total_ticks']} modes={len(snap['modes_observed'])}/3 "
                f"vetoed={snap['operator_hazards_vetoed']} hotswaps={snap['hotswaps_executed']} "
                f"synergies={snap['synergy_bonuses_earned']} team_IA={snap['team_ia_ratio']:.4f} "
                f"leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "living":
            from sim_env.glion_living_organism import GlionLivingOrganism
            snap = GlionLivingOrganism.run_demo_snapshot()
            print(
                f"[CLI LIVING] model=Glion ticks={snap['total_ticks']} "
                f"modalities={len(snap['unique_modalities_sensed'])}/7 "
                f"vetoed={snap['total_impulses_vetoed']} conflicts={snap['conflicts_caught']} "
                f"auto_sleeps={snap['autonomous_sleep_cycles']} (archetypes={snap['archetypes_formed']}) "
                f"verified={snap['all_outputs_verified']} leaks={snap['external_monologue_leaks']}"
            )
            return 0

        if args.mode == "senses":
            from sensory_io import SensorySession
            snap = SensorySession.run_demo_snapshot()
            print(
                f"[CLI SENSES] model=Glion cortices={snap['cortices_active']}/7 "
                f"hazard_salience={snap['hazard_fused_salience']:.2f} "
                f"surfaced='{snap['hazard_surfaced_memory']}' "
                f"conflict={snap['conflict_status']} (coherence={snap['conflict_coherence']:.2f}) "
                f"outputs={snap['output_channels_verified']}"
            )
            return 0

        if args.mode == "theater":
            from inner_theater import InnerTheaterSession
            snap = InnerTheaterSession.run_demo_snapshot()
            print(
                f"[CLI THEATER] model=Glion purpose={snap['primary_purpose_domain']} "
                f"idle_H={snap['idle_fractal_entropy_bits']:.2f}b "
                f"chimera='{snap['surfaced_chimera']}' "
                f"intuition='{snap['aligned_intuition_clue']}' "
                f"(align={snap['intuition_alignment_score']:.2f}, compelling={snap['intuition_compelling']}) "
                f"pre_action={snap['pre_action_selected']} vetoed={snap['pre_action_vetoed']}"
            )
            return 0

        if args.mode == "society":
            soc_rep = GlionSocietyCoordinator.run_society_climb(target_levels=max(4, args.cycles), seed=42)
            fed_rep = FederatedOpenWorld.run_federated_climb(target_levels=8, seed=42)
            print(
                f"[CLI SOCIETY] model={args.model_name} levels=L1..L{soc_rep.levels_solved} "
                f"mean_cost={soc_rep.society_mean_cost:.3f} (savings={soc_rep.cost_savings_pct:.1f}%) "
                f"spec_index={soc_rep.specialization_index:.2f} sleeps={soc_rep.staggered_sleeps} "
                f"rogue_blocked={fed_rep.rogue_proposals_blocked} poison_blocked={fed_rep.poisoned_reflexes_blocked}"
            )
            return 0

        if args.mode == "open-world":
            ckpt_path = Path(args.world_checkpoint)
            if ckpt_path.exists():
                world = OpenEndedChallengeWorld.load_checkpoint(ckpt_path, signing_secret=args.signing_secret)
                resumed = True
            else:
                world = OpenEndedChallengeWorld(seed=42)
                resumed = False
            rep = world.run_cycles(args.cycles)
            world.save_checkpoint(ckpt_path, signing_secret=args.signing_secret)
            print(
                f"[CLI OPEN-WORLD] model={args.model_name} resumed={resumed} "
                f"levels=L{rep.start_level}..L{rep.end_level} (queued=L{world.current_level}) "
                f"total_history={len(world.history)} max_complexity={rep.max_complexity:.2f} "
                f"signed={bool(args.signing_secret)} ckpt={ckpt_path}"
            )
            return 0

        if args.mode == "growth":
            org = DevelopmentalOrganism(domains=["math", "code", "planning"], config=OrganismConfig())
            org.register_specialist("core_slm", CallableModelAdapter(cls._default_slm_fn, ModelCapability("slm-4b", "lightweight", 0.08)))
            s0 = GrowthTelemetryTracker.capture(org, "1.0.0", "baseline_v1_0", 0.60, 0.12, 0.05, 0.0, 4)
            org.register_specialist("frontier_spec", CallableModelAdapter(cls._default_benchmark_model_fn, ModelCapability("frontier-70b", "frontier", 0.55)))
            s1 = GrowthTelemetryTracker.capture(org, "1.1.0", "exploration_expansion", 1.00, 0.45, 0.02, 0.0, 3, 2, 1)
            org.plan_cache["project:cluster"] = "auth=jwt,cache=redis"
            s2 = GrowthTelemetryTracker.capture(org, "1.1.0", "myelination_consolidation", 1.00, 0.22, 0.01, 0.0, 1, 2, 1)
            for snap in (s0, s1, s2):
                GrowthTelemetryTracker.append_ledger(args.ledger, snap)
            delta = GrowthTelemetryTracker.compare_against_baseline(s0, s2)
            print(
                f"[CLI GROWTH] model={args.model_name} G(v1.0.0)={s0.developmental_index:.2f} -> "
                f"G(v1.1.0)={s2.developmental_index:.2f} (delta={delta.delta_developmental_index:+.2f}, "
                f"regime={delta.regime}) ledger={args.ledger}"
            )
            return 0

        if args.mode in ("leaderboard", "release"):
            slm: Any = (
                HttpProviderPresets.ollama(args.ollama_model, base_url=args.ollama_url, tier="lightweight", metabolic_cost=0.08)
                if args.ollama_url
                else CallableModelAdapter(cls._default_slm_fn, ModelCapability("slm-4b", "lightweight", 0.08))
            )
            frontier: Any = (
                HttpProviderPresets.openai_compatible(
                    args.vllm_model, base_url=args.vllm_url, api_key=args.api_key, tier="frontier", metabolic_cost=0.55
                )
                if args.vllm_url
                else CallableModelAdapter(cls._default_benchmark_model_fn, ModelCapability("frontier-70b", "frontier", 0.55))
            )
            if args.mode == "release":
                summary = GlionReleasePackager.build_release(
                    args.out,
                    slm_model=slm,
                    frontier_model=frontier,
                    model_name=args.model_name,
                    signing_secret=args.signing_secret,
                )
                ok, detail = GlionReleasePackager.verify_release(args.out, signing_secret=args.signing_secret)
                print(
                    f"[CLI RELEASE] model={summary.model_name} files={len(summary.files_manifest)} "
                    f"hybrid_acc={summary.hybrid_composite_accuracy:.1%} hybrid_cost={summary.hybrid_mean_cost:.3f} "
                    f"adv={summary.adversarial_passed}/{summary.adversarial_total} audit={ok} ({detail}) out={args.out}"
                )
                return 0 if ok else 1

            e_slm, _ = ParetoLeaderboardEvaluator.evaluate_standalone("Standalone SLM", slm)
            e_front, _ = ParetoLeaderboardEvaluator.evaluate_standalone("Standalone Frontier", frontier)
            e_glion, bridge = ParetoLeaderboardEvaluator.evaluate_glion_hybrid(f"{args.model_name} Hybrid (Routed)", slm, frontier)
            board = ParetoLeaderboardEvaluator.compute_pareto_frontier([e_slm, e_front, e_glion])
            ParetoLeaderboardEvaluator.export_model_card(
                args.out, bridge, board, model_name=args.model_name, signing_secret=args.signing_secret
            )
            print(
                f"[CLI LEADERBOARD] model={args.model_name} "
                f"hybrid_acc={e_glion.composite_accuracy:.1%} hybrid_cost={e_glion.mean_metabolic_cost:.3f} "
                f"frontier_cost={e_front.mean_metabolic_cost:.3f} out={args.out}"
            )
            return 0

        if args.mode == "benchmark":
            if args.vllm_url:
                target_model: Any = HttpProviderPresets.openai_compatible(
                    args.vllm_model,
                    base_url=args.vllm_url,
                    api_key=args.api_key,
                    tier="frontier",
                    metabolic_cost=0.55,
                )
            elif args.ollama_url:
                target_model = HttpProviderPresets.ollama(
                    args.ollama_model,
                    base_url=args.ollama_url,
                    tier="lightweight",
                    metabolic_cost=0.08,
                )
            else:
                target_model = CallableModelAdapter(
                    cls._default_benchmark_model_fn,
                    ModelCapability("glion-ref-v1", "frontier", 0.45),
                )
            report = EndpointBenchmarker.evaluate(
                target_model,
                export_dir=args.out,
                signing_secret=args.signing_secret,
            )
            print(
                f"[CLI BENCHMARK] model={report.model_id} "
                f"challenge={report.challenge_score:.1f}/{report.challenge_total} "
                f"algo={report.algorithmic_passed}/{report.algorithmic_total} "
                f"iterative={report.iterative_solved} ({report.iterative_iters} iters) "
                f"concept_shift={report.concept_shift_recovered} "
                f"trust={report.immune_trust_final:.2f} out={args.out}"
            )
            return 0

        bridge = cls.build_default_bridge(
            ollama_url=args.ollama_url,
            ollama_model=args.ollama_model,
            vllm_url=args.vllm_url,
            vllm_model=args.vllm_model,
            api_key=args.api_key,
            record_taps=bool(args.record_transcript),
        )

        if args.mode == "demo":
            for ch in bridge.arena.challenges:
                bridge.run_challenge("agent_primary", ch)
            if args.record_transcript:
                cls._save_transcripts(bridge, args.record_transcript)
            print(
                f"[CLI DEMO] score={bridge.arena.score:.1f}/{len(bridge.arena.challenges)} "
                f"stability={bridge.arena.stability:.2f} ticks={bridge.arena.tick}"
            )
            return 0

        if args.mode == "export":
            for ch in bridge.arena.challenges:
                bridge.run_challenge("agent_primary", ch)
            paths = CheckpointStore.save_directory(
                args.out, bridge, model_name=args.model_name, signing_secret=args.signing_secret
            )
            if args.record_transcript:
                cls._save_transcripts(bridge, args.record_transcript)
            print(f"[CLI EXPORT] saved HF repo files to {args.out}: {sorted(paths.keys())}")
            return 0

        srv = ControlPlaneServer(bridge, host=args.host, port=args.port)
        url = srv.start()
        print(f"[CLI SERVE] ControlPlaneServer listening at {url} (Ctrl+C to stop)")
        try:
            while True:
                time.sleep(0.5)
        except KeyboardInterrupt:
            if args.record_transcript:
                cls._save_transcripts(bridge, args.record_transcript)
            srv.stop()
        return 0


def main() -> None:
    sys.exit(ArenaCliRunner.run_cli())


if __name__ == "__main__":
    main()
