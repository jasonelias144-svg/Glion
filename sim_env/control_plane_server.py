"""Order-3 HTTP Control Plane allowing an external operator or HF Space UI to inspect and drive a live Glion ArenaBridge."""

from __future__ import annotations

import json
import threading
from dataclasses import asdict, is_dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List, Sequence

from fractal_chem.socket_security_guard import SocketSecurityGuard
from sim_env.arena_bridge import ArenaBridge
from sim_env.challenge_arena import ArenaChallenge
from sim_env.dashboard_html import DashboardHtml


class ControlPlaneServer:
    """Thread-safe pure-stdlib HTTP JSON control socket over ArenaBridge and FederatedCoordinator."""

    SCHEMA_VERSION = "1.0"
    ARCHITECTURE = "chem_lang_order_n_federation"

    def __init__(
        self,
        bridge: ArenaBridge,
        host: str = "127.0.0.1",
        port: int = 0,
        api_token: str | None = None,
        read_only: bool = False,
        signing_secret: str | None = None,
        leaderboard_entries: Sequence[Any] | None = None,
        growth_snapshots: Sequence[Any] | None = None,
        challenge_history: Sequence[Any] | None = None,
        society_summary: Dict[str, Any] | None = None,
        theater_summary: Dict[str, Any] | None = None,
        senses_summary: Dict[str, Any] | None = None,
        living_summary: Dict[str, Any] | None = None,
        avatar_summary: Dict[str, Any] | None = None,
        docking_controller: Any | None = None,
        worlds_summary: Dict[str, Any] | None = None,
        exo_summary: Dict[str, Any] | None = None,
        evolve_summary: Dict[str, Any] | None = None,
        mastery_summary: Dict[str, Any] | None = None,
        sandbox_summary: Dict[str, Any] | None = None,
        exo_mind_summary: Dict[str, Any] | None = None,
        studio_summary: Dict[str, Any] | None = None,
        taste_transfer_summary: Dict[str, Any] | None = None,
        ensemble_summary: Dict[str, Any] | None = None,
        dream_incubation_summary: Dict[str, Any] | None = None,
        brainwaves_summary: Dict[str, Any] | None = None,
        circadian_summary: Dict[str, Any] | None = None,
        planner_summary: Dict[str, Any] | None = None,
        longitudinal_summary: Dict[str, Any] | None = None,
        vault_summary: Dict[str, Any] | None = None,
        locomotion_summary: Dict[str, Any] | None = None,
        topology_summary: Dict[str, Any] | None = None,
        sphere_world_summary: Dict[str, Any] | None = None,
        social_spheres_summary: Dict[str, Any] | None = None,
        worldview_summary: Dict[str, Any] | None = None,
        bio_curriculum_summary: Dict[str, Any] | None = None,
        ocean_summary: Dict[str, Any] | None = None,
        oak_summary: Dict[str, Any] | None = None,
        perspective_summary: Dict[str, Any] | None = None,
        dialectic_summary: Dict[str, Any] | None = None,
        aporia_summary: Dict[str, Any] | None = None,
        phronesis_summary: Dict[str, Any] | None = None,
        identity_summary: Dict[str, Any] | None = None,
        spectrum_summary: Dict[str, Any] | None = None,
        library_summary: Dict[str, Any] | None = None,
        symposium_summary: Dict[str, Any] | None = None,
        taxonomogenesis_summary: Dict[str, Any] | None = None,
        apprenticeship_summary: Dict[str, Any] | None = None,
        ratchet_summary: Dict[str, Any] | None = None,
        reconciliation_summary: Dict[str, Any] | None = None,
        federation_summary: Dict[str, Any] | None = None,
        immune_summary: Dict[str, Any] | None = None,
        civilization_summary: Dict[str, Any] | None = None,
        codex_summary: Dict[str, Any] | None = None,
        alife_summary: Dict[str, Any] | None = None,
        sim_worlds_summary: Dict[str, Any] | None = None,
        open_worlds_summary: Dict[str, Any] | None = None,
        wayfarer_summary: Dict[str, Any] | None = None,
        wayfarer_resident_summary: Dict[str, Any] | None = None,
        multiverse_mesh_summary: Dict[str, Any] | None = None,
        wayfarer_ops_summary: Dict[str, Any] | None = None,
        wayfarer_society_summary: Dict[str, Any] | None = None,
        v7_capstone_summary: Dict[str, Any] | None = None,
        base_networks_summary: Dict[str, Any] | None = None,
    ) -> None:
        self.bridge = bridge
        self.api_token = api_token
        self.read_only = read_only
        self.signing_secret = signing_secret
        self._leaderboard: List[Dict[str, Any]] = []
        self._growth: List[Dict[str, Any]] = []
        self._challenges: List[Dict[str, Any]] = []
        self._society: Dict[str, Any] = {}
        self._theater: Dict[str, Any] = {}
        self._senses: Dict[str, Any] = {}
        self._living: Dict[str, Any] = {}
        self._avatar: Dict[str, Any] = {}
        self._docking_controller: Any | None = docking_controller
        self._worlds: Dict[str, Any] = {}
        self._exo: Dict[str, Any] = {}
        self._evolve: Dict[str, Any] = {}
        self._mastery: Dict[str, Any] = {}
        self._sandbox: Dict[str, Any] = {}
        self._exo_mind: Dict[str, Any] = {}
        self._studio: Dict[str, Any] = {}
        self._taste_transfer: Dict[str, Any] = {}
        self._ensemble: Dict[str, Any] = {}
        self._dream_incubation: Dict[str, Any] = {}
        self._brainwaves: Dict[str, Any] = {}
        self._circadian: Dict[str, Any] = {}
        self._planner: Dict[str, Any] = {}
        self._longitudinal: Dict[str, Any] = {}
        self._vault: Dict[str, Any] = {}
        self._locomotion: Dict[str, Any] = {}
        self._topology: Dict[str, Any] = {}
        self._sphere_world: Dict[str, Any] = {}
        self._social_spheres: Dict[str, Any] = {}
        self._worldview: Dict[str, Any] = {}
        self._bio_curriculum: Dict[str, Any] = {}
        self._ocean: Dict[str, Any] = {}
        self._oak: Dict[str, Any] = {}
        self._perspective: Dict[str, Any] = {}
        self._dialectic: Dict[str, Any] = {}
        self._aporia: Dict[str, Any] = {}
        self._phronesis: Dict[str, Any] = {}
        self._identity: Dict[str, Any] = {}
        self._spectrum: Dict[str, Any] = {}
        self._library: Dict[str, Any] = {}
        self._symposium: Dict[str, Any] = {}
        self._taxonomogenesis: Dict[str, Any] = {}
        self._apprenticeship: Dict[str, Any] = {}
        self._ratchet: Dict[str, Any] = {}
        self._reconciliation: Dict[str, Any] = {}
        self._federation: Dict[str, Any] = {}
        self._immune: Dict[str, Any] = {}
        self._civilization: Dict[str, Any] = {}
        self._codex: Dict[str, Any] = {}
        self._alife: Dict[str, Any] = {}
        self._sim_worlds: Dict[str, Any] = {}
        self._open_worlds: Dict[str, Any] = {}
        self._wayfarer: Dict[str, Any] = {}
        self._wayfarer_resident: Dict[str, Any] = {}
        self._multiverse_mesh: Dict[str, Any] = {}
        self._wayfarer_ops: Dict[str, Any] = {}
        self._wayfarer_society: Dict[str, Any] = {}
        self._v7_capstone: Dict[str, Any] = {}
        self._base_networks: Dict[str, Any] = {}
        self._live_phronesis_state: Dict[str, Any] = {
            "step": 0, "glion_w": 0.68, "commons": 0.72,
            "neighbor_w": {"mira": 0.58, "kael": 0.68, "sol": 0.70, "orin": 0.66},
            "neighbor_trust": {"mira": 0.62, "kael": 0.60, "sol": 0.58, "orin": 0.64},
        }
        self._live_identity_state: Dict[str, Any] = {
            "epoch_index": 0, "c": 0.66, "f": 0.64, "g": 0.56, "original_remaining": 1.0,
        }
        self._live_aporia_state: Dict[str, Any] = {
            "return_index": 0,
            "question": "Why is there something, instead of nothing?",
            "last_echo": "Why is there something, instead of nothing?",
            "depth": 0.10,
            "wonder": 0.84,
        }
        self._live_dialectic_state: Dict[str, Any] = {
            "turn_index": 0, "g": 0.54, "n": 0.18, "c": 0.46, "rho": 0.62,
            "thesis": "An adaptive mind requires a self-revising worldview rather than static rules.",
        }
        self._live_physics_sim: Any = None
        self._live_topology_nav: Any = None
        self._live_sphere_world: Any = None
        self._live_social_spheres: Any = None
        self._live_worldview: Any = None
        self._live_worldview_placed: set[str] = set()
        self._live_oscillator: Any = None
        self._live_studio: Any = None
        if leaderboard_entries is not None:
            self.set_leaderboard(leaderboard_entries)
        if growth_snapshots is not None:
            self.set_growth_history(growth_snapshots)
        if challenge_history is not None:
            self.set_challenge_history(challenge_history)
        if society_summary is not None:
            self.set_society_summary(society_summary)
        if theater_summary is not None:
            self.set_theater_summary(theater_summary)
        if senses_summary is not None:
            self.set_senses_summary(senses_summary)
        if living_summary is not None:
            self.set_living_summary(living_summary)
        if avatar_summary is not None:
            self.set_avatar_summary(avatar_summary)
        if worlds_summary is not None:
            self.set_worlds_summary(worlds_summary)
        if exo_summary is not None:
            self.set_exo_summary(exo_summary)
        if evolve_summary is not None:
            self.set_evolve_summary(evolve_summary)
        if mastery_summary is not None:
            self.set_mastery_summary(mastery_summary)
        if sandbox_summary is not None:
            self.set_sandbox_summary(sandbox_summary)
        if exo_mind_summary is not None:
            self.set_exo_mind_summary(exo_mind_summary)
        if studio_summary is not None:
            self.set_studio_summary(studio_summary)
        if taste_transfer_summary is not None:
            self.set_taste_transfer_summary(taste_transfer_summary)
        if ensemble_summary is not None:
            self.set_ensemble_summary(ensemble_summary)
        if dream_incubation_summary is not None:
            self.set_dream_incubation_summary(dream_incubation_summary)
        if brainwaves_summary is not None:
            self.set_brainwaves_summary(brainwaves_summary)
        if circadian_summary is not None:
            self.set_circadian_summary(circadian_summary)
        if planner_summary is not None:
            self.set_planner_summary(planner_summary)
        if longitudinal_summary is not None:
            self.set_longitudinal_summary(longitudinal_summary)
        if vault_summary is not None:
            self.set_vault_summary(vault_summary)
        if locomotion_summary is not None:
            self.set_locomotion_summary(locomotion_summary)
        if topology_summary is not None:
            self.set_topology_summary(topology_summary)
        if sphere_world_summary is not None:
            self.set_sphere_world_summary(sphere_world_summary)
        if social_spheres_summary is not None:
            self.set_social_spheres_summary(social_spheres_summary)
        if worldview_summary is not None:
            self.set_worldview_summary(worldview_summary)
        if bio_curriculum_summary is not None:
            self.set_bio_curriculum_summary(bio_curriculum_summary)
        if ocean_summary is not None:
            self.set_ocean_summary(ocean_summary)
        if oak_summary is not None:
            self.set_oak_summary(oak_summary)
        if perspective_summary is not None:
            self.set_perspective_summary(perspective_summary)
        if dialectic_summary is not None:
            self.set_dialectic_summary(dialectic_summary)
        if aporia_summary is not None:
            self.set_aporia_summary(aporia_summary)
        if phronesis_summary is not None:
            self.set_phronesis_summary(phronesis_summary)
        if identity_summary is not None:
            self.set_identity_summary(identity_summary)
        if spectrum_summary is not None:
            self.set_spectrum_summary(spectrum_summary)
        if library_summary is not None:
            self.set_library_summary(library_summary)
        if symposium_summary is not None:
            self.set_symposium_summary(symposium_summary)
        if taxonomogenesis_summary is not None:
            self.set_taxonomogenesis_summary(taxonomogenesis_summary)
        if apprenticeship_summary is not None:
            self.set_apprenticeship_summary(apprenticeship_summary)
        if ratchet_summary is not None:
            self.set_ratchet_summary(ratchet_summary)
        if reconciliation_summary is not None:
            self.set_reconciliation_summary(reconciliation_summary)
        if federation_summary is not None:
            self.set_federation_summary(federation_summary)
        if immune_summary is not None:
            self.set_immune_summary(immune_summary)
        if civilization_summary is not None:
            self.set_civilization_summary(civilization_summary)
        if codex_summary is not None:
            self.set_codex_summary(codex_summary)
        if alife_summary is not None:
            self.set_alife_summary(alife_summary)
        if sim_worlds_summary is not None:
            self.set_sim_worlds_summary(sim_worlds_summary)
        if open_worlds_summary is not None:
            self.set_open_worlds_summary(open_worlds_summary)
        if wayfarer_summary is not None:
            self.set_wayfarer_summary(wayfarer_summary)
        if wayfarer_resident_summary is not None:
            self.set_wayfarer_resident_summary(wayfarer_resident_summary)
        if multiverse_mesh_summary is not None:
            self.set_multiverse_mesh_summary(multiverse_mesh_summary)
        if wayfarer_ops_summary is not None:
            self.set_wayfarer_ops_summary(wayfarer_ops_summary)
        if wayfarer_society_summary is not None:
            self.set_wayfarer_society_summary(wayfarer_society_summary)
        if v7_capstone_summary is not None:
            self.set_v7_capstone_summary(v7_capstone_summary)
        if base_networks_summary is not None:
            self.set_base_networks_summary(base_networks_summary)
        self._lock = threading.Lock()
        self._server = self._build_server(host, port)
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    @staticmethod
    def _serialize_rows(items: Sequence[Any]) -> List[Dict[str, Any]]:
        out: List[Dict[str, Any]] = []
        for item in items:
            if is_dataclass(item) and not isinstance(item, type):
                out.append(asdict(item))
            elif isinstance(item, dict):
                out.append(dict(item))
        return out

    def set_leaderboard(self, entries: Sequence[Any]) -> None:
        """Attach Pareto leaderboard entries (LeaderboardEntry dataclasses or dicts) for GET /leaderboard."""
        self._leaderboard = self._serialize_rows(entries)

    def set_growth_history(self, snapshots: Sequence[Any]) -> None:
        """Attach developmental growth snapshots (GrowthSnapshot dataclasses or dicts) for GET /growth."""
        self._growth = self._serialize_rows(snapshots)

    def set_challenge_history(self, outcomes: Sequence[Any]) -> None:
        """Attach self-designed open-ended challenge outcomes (ChallengeCycleOutcome dataclasses or dicts) for GET /challenges."""
        self._challenges = self._serialize_rows(outcomes)

    def set_society_summary(self, summary: Dict[str, Any]) -> None:
        """Attach multi-Glion society division-of-labor & peer-quorum telemetry for GET /society."""
        self._society = dict(summary)

    def set_theater_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Inner Theater, Subconscious Lake & Purpose-Aligned Intuition telemetry for GET /theater."""
        self._theater = dict(summary)

    def set_senses_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Multi-Modal Sensory Cortices, Binding & Output Router telemetry for GET /senses."""
        self._senses = dict(summary)

    def set_living_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Unified Living Organism closed-loop episode telemetry for GET /living."""
        self._living = dict(summary)

    def set_avatar_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Multi-Avatar Shared World & Docking Bay telemetry for GET /avatar."""
        self._avatar = dict(summary)

    def set_worlds_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Multi-World Portal Mobility telemetry for GET /worlds."""
        self._worlds = dict(summary)

    def set_exo_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Exo-Intelligence Adaptive Depth Governor telemetry for GET /exo."""
        self._exo = dict(summary)

    def set_evolve_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Continuous Evolution & Creation-Closure telemetry for GET /evolve."""
        self._evolve = dict(summary)

    def set_mastery_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Theory <-> Practice Mastery telemetry for GET /mastery."""
        self._mastery = dict(summary)

    def set_sandbox_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Expansion & Contraction Fictional Sandbox telemetry for GET /sandbox."""
        self._sandbox = dict(summary)

    def set_exo_mind_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Unified Creative Exo-Mind telemetry for GET /exo-mind."""
        self._exo_mind = dict(summary)

    def set_studio_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Human-in-the-Loop Co-Creation Studio telemetry for GET /studio."""
        self._studio = dict(summary)

    def set_taste_transfer_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Signed Taste Passport & Cross-Domain Transfer telemetry for GET /taste-transfer."""
        self._taste_transfer = dict(summary)

    def set_ensemble_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Multi-Creator Creative Ensemble telemetry for GET /ensemble."""
        self._ensemble = dict(summary)

    def set_dream_incubation_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Sleep-Dream Creative Incubation telemetry for GET /dream-incubation."""
        self._dream_incubation = dict(summary)

    def set_brainwaves_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Brainwave Oscillatory Mode-Switching telemetry for GET /brainwaves."""
        self._brainwaves = dict(summary)

    def set_circadian_summary(self, summary: Dict[str, Any]) -> None:
        """Attach 24-Hour Circadian Master Orchestrator telemetry for GET /circadian."""
        self._circadian = dict(summary)

    def set_planner_summary(self, summary: Dict[str, Any]) -> None:
        """Attach 3-Horizon Hierarchical Action Planner telemetry for GET /planner."""
        self._planner = dict(summary)

    def set_longitudinal_summary(self, summary: Dict[str, Any]) -> None:
        """Attach 7-Day Longitudinal Evolution telemetry for GET /longitudinal."""
        self._longitudinal = dict(summary)

    def set_vault_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Signed Organism Checkpoint Vault telemetry for GET /vault."""
        self._vault = dict(summary)

    def set_locomotion_summary(self, summary: Dict[str, Any]) -> None:
        """Attach 2D Rigid-Body Physics & Bio-CPG Locomotion telemetry for GET /locomotion."""
        self._locomotion = dict(summary)

    def _get_live_physics_sim(self) -> Any:
        if self._live_physics_sim is None:
            from model_avatar import PlanarRobotPhysicsSim
            self._live_physics_sim = PlanarRobotPhysicsSim()
        return self._live_physics_sim

    def set_topology_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Topological Navigation & Locomotion Isomorphism telemetry for GET /topology."""
        self._topology = dict(summary)

    def _get_live_topology_nav(self) -> Any:
        if self._live_topology_nav is None:
            from model_avatar import TopologicalNavigationEngine
            self._live_topology_nav = TopologicalNavigationEngine()
        return self._live_topology_nav

    def set_sphere_world_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Stained-Glass Sphere 3D World telemetry for GET /sphere-world."""
        self._sphere_world = dict(summary)

    def _get_live_sphere_world(self) -> Any:
        if self._live_sphere_world is None:
            from model_avatar import StainedGlassSphereWorld
            self._live_sphere_world = StainedGlassSphereWorld()
        return self._live_sphere_world

    def set_social_spheres_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Multi-Sphere Social Resonance telemetry for GET /social-spheres."""
        self._social_spheres = dict(summary)

    def _get_live_social_spheres(self) -> Any:
        if self._live_social_spheres is None:
            from model_avatar import MultiSphereSocialWorld
            self._live_social_spheres = MultiSphereSocialWorld()
        return self._live_social_spheres

    def set_worldview_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Jigsaw Worldview & Abyssal Reef telemetry for GET /worldview."""
        self._worldview = dict(summary)

    def _get_live_worldview(self) -> Any:
        if self._live_worldview is None:
            from model_avatar import WorldviewPuzzleEngine
            self._live_worldview = WorldviewPuzzleEngine()
        return self._live_worldview

    def set_bio_curriculum_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Bio-Morphological Animal-to-Humanoid Curriculum telemetry for GET /bio-curriculum."""
        self._bio_curriculum = dict(summary)

    def set_ocean_summary(self, summary: Dict[str, Any]) -> None:
        """Attach 18-Species Underwater Glion Ecosystem telemetry for GET /ocean."""
        self._ocean = dict(summary)

    def set_oak_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Acorn-to-Oak Fractal Morphogenesis & Sharded SQLite3 Vault telemetry for GET /oak."""
        self._oak = dict(summary)

    def set_perspective_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Worldview-Informed Perspective & Spiral Learning telemetry for GET /perspective."""
        self._perspective = dict(summary)

    def set_dialectic_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Inside-Outside Dialectical Philosophy Engine telemetry for GET /dialectic."""
        self._dialectic = dict(summary)

    def set_aporia_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Clearing of Being (Aporia Sanctuary) telemetry for GET /aporia."""
        self._aporia = dict(summary)

    def set_phronesis_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Phronesis Commons (Practical Philosophy) telemetry for GET /phronesis."""
        self._phronesis = dict(summary)

    def set_identity_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Narrative Identity (The River & The Vow) telemetry for GET /identity."""
        self._identity = dict(summary)

    def set_spectrum_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Unified 5-Engine Philosophical Spectrum telemetry for GET /spectrum."""
        self._spectrum = dict(summary)

    def set_library_summary(self, summary: Dict[str, Any]) -> None:
        """Attach SQLite3 Knowledge Taxonomy Library telemetry for GET /library."""
        self._library = dict(summary)

    def set_symposium_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Multi-Glion Philosophical Symposium telemetry for GET /symposium."""
        self._symposium = dict(summary)

    def set_taxonomogenesis_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Autonomous Taxonomogenesis telemetry for GET /taxonomogenesis."""
        self._taxonomogenesis = dict(summary)

    def set_apprenticeship_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Intergenerational Apprenticeship telemetry for GET /apprenticeship."""
        self._apprenticeship = dict(summary)

    def set_ratchet_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Cultural Ratchet Academy telemetry for GET /ratchet."""
        self._ratchet = dict(summary)

    def set_reconciliation_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Epistemic Schism Reconciliation telemetry for GET /reconciliation."""
        self._reconciliation = dict(summary)

    def set_federation_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Inter-Academy Federation telemetry for GET /federation."""
        self._federation = dict(summary)

    def set_immune_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Federated Epistemic Immune telemetry for GET /immune."""
        self._immune = dict(summary)

    def set_civilization_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Living Civilization Epoch telemetry for GET /civilization."""
        self._civilization = dict(summary)

    def set_codex_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Living Codex Ninefold Kernel telemetry for GET /codex."""
        self._codex = dict(summary)

    def set_alife_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Glion v6.1.0 Artificial Life Biosphere telemetry for GET /alife."""
        self._alife = dict(summary)

    def set_sim_worlds_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Glion v6.2.0 Simulation Environment Suite telemetry for GET /sim-worlds."""
        self._sim_worlds = dict(summary)

    def set_open_worlds_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Glion v6.3.0 Open-Worlds Multiverse Interop telemetry for GET /open-worlds."""
        self._open_worlds = dict(summary)

    def set_wayfarer_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Glion v6.4.0 Wayfarer Commons Integration telemetry for GET /wayfarer."""
        self._wayfarer = dict(summary)

    def set_wayfarer_resident_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Glion v6.5.0 Wayfarer Resident & Cross-World Visits telemetry for GET /wayfarer-resident."""
        self._wayfarer_resident = dict(summary)

    def set_multiverse_mesh_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Glion v6.6.0 Multiverse Mesh, Rehearsal & Longitudinal Editions telemetry for GET /multiverse-mesh."""
        self._multiverse_mesh = dict(summary)

    def set_wayfarer_ops_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Glion v6.7.0 Wayfarer Resilience, Deployment Ops & Disaster Recovery telemetry for GET /wayfarer-ops."""
        self._wayfarer_ops = dict(summary)

    def set_wayfarer_society_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Glion v6.8.0 Wayfarer Cultural Society, Constitutional Council & Lineage telemetry for GET /wayfarer-society."""
        self._wayfarer_society = dict(summary)

    def set_v7_capstone_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Glion v7.0.0 Multiverse Capstone telemetry for GET /v7-capstone."""
        self._v7_capstone = dict(summary)

    def set_base_networks_summary(self, summary: Dict[str, Any]) -> None:
        """Attach Glion v7.1.0 Base-Networks telemetry for GET /base-networks."""
        self._base_networks = dict(summary)

    def _get_live_oscillator(self) -> Any:
        if self._live_oscillator is None:
            from model_avatar import OscillatoryStateController
            self._live_oscillator = OscillatoryStateController()
        return self._live_oscillator

    def _get_live_studio(self) -> Any:
        if self._live_studio is None:
            from model_avatar import CoCreationStudioEngine
            self._live_studio = CoCreationStudioEngine()
        return self._live_studio

    def _get_docking_controller(self) -> Any:
        if self._docking_controller is None:
            from model_avatar.live_docking_controller import LiveDockingController
            self._docking_controller = LiveDockingController()
        return self._docking_controller

    @property
    def port(self) -> int:
        return int(self._server.server_address[1])

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def start(self) -> str:
        self._thread.start()
        return self.base_url

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()

    def _export_checkpoint(self) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "schema_version": self.SCHEMA_VERSION,
            "architecture": self.ARCHITECTURE,
            "arena": {
                "score": self.bridge.arena.score,
                "stability": self.bridge.arena.stability,
                "tick": self.bridge.arena.tick,
            },
            "federation": self.bridge.coordinator.snapshot(),
        }
        if self.signing_secret:
            return SocketSecurityGuard.sign_checkpoint(payload, self.signing_secret)
        return payload

    def _restore_checkpoint(self, data: Dict[str, Any]) -> None:
        if self.signing_secret and not SocketSecurityGuard.verify_checkpoint(data, self.signing_secret):
            raise PermissionError("Checkpoint HMAC integrity verification failed")
        if data.get("architecture") != self.ARCHITECTURE:
            raise ValueError(f"Unsupported checkpoint architecture: {data.get('architecture')}")
        arena_state = data["arena"]
        self.bridge.arena.score = float(arena_state["score"])
        self.bridge.arena.stability = float(arena_state["stability"])
        self.bridge.arena.tick = int(arena_state["tick"])
        self.bridge.coordinator.restore(data["federation"])

    def _build_state_summary(self) -> Dict[str, Any]:
        agents_info: Dict[str, Any] = {}
        for aid, org in sorted(self.bridge.coordinator.agents.items()):
            agents_info[aid] = {
                "tick_count": org.tick_count,
                "layers_active": org.layers_active,
                "mean_ado": self.bridge.coordinator.agent_mean_ado(aid),
                "chemicals": {d: {k: org.field.get(d, k) for k in org.field.taus} for d in org.domains},
                "counterexample_count": len(org.socket_pool.counterexamples),
                "plan_cache_size": len(org.plan_cache),
            }
        return {
            "schema_version": self.SCHEMA_VERSION,
            "model_name": "Glion",
            "arena": {
                "score": self.bridge.arena.score,
                "stability": self.bridge.arena.stability,
                "tick": self.bridge.arena.tick,
            },
            "agents": agents_info,
        }

    def _build_server(self, host: str, port: int) -> ThreadingHTTPServer:
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
                return

            def _send_json(self, code: int, payload: Dict[str, Any]) -> None:
                encoded = json.dumps(payload, sort_keys=True).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)

            def _read_json(self) -> Dict[str, Any]:
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
                return json.loads(raw)

            def do_GET(self) -> None:  # noqa: N802
                with outer._lock:
                    if self.path in ("/", "/index.html"):
                        html = DashboardHtml.render().encode("utf-8")
                        self.send_response(200)
                        self.send_header("Content-Type", "text/html; charset=utf-8")
                        self.send_header("Content-Length", str(len(html)))
                        self.end_headers()
                        self.wfile.write(html)
                    elif self.path == "/health":
                        self._send_json(
                            200,
                            {
                                "status": "ok",
                                "model_name": "Glion",
                                "agents": sorted(outer.bridge.coordinator.agents.keys()),
                                "arena_score": outer.bridge.arena.score,
                                "arena_stability": outer.bridge.arena.stability,
                            },
                        )
                    elif self.path == "/state":
                        self._send_json(200, outer._build_state_summary())
                    elif self.path == "/leaderboard":
                        self._send_json(200, {"model_name": "Glion", "entries": outer._leaderboard})
                    elif self.path == "/growth":
                        self._send_json(200, {"model_name": "Glion", "snapshots": outer._growth})
                    elif self.path == "/challenges":
                        self._send_json(200, {"model_name": "Glion", "challenges": outer._challenges})
                    elif self.path == "/society":
                        self._send_json(200, {"model_name": "Glion", "society": outer._society})
                    elif self.path == "/theater":
                        self._send_json(200, {"model_name": "Glion", "theater": outer._theater})
                    elif self.path == "/senses":
                        self._send_json(200, {"model_name": "Glion", "senses": outer._senses})
                    elif self.path == "/living":
                        self._send_json(200, {"model_name": "Glion", "living": outer._living})
                    elif self.path == "/avatar":
                        self._send_json(200, {"model_name": "Glion", "avatar": outer._avatar})
                    elif self.path == "/avatar/status":
                        ctrl = outer._get_docking_controller()
                        self._send_json(200, {"model_name": "Glion", "docking": ctrl.status()})
                    elif self.path == "/worlds":
                        self._send_json(200, {"model_name": "Glion", "worlds": outer._worlds})
                    elif self.path == "/exo":
                        self._send_json(200, {"model_name": "Glion", "exo": outer._exo})
                    elif self.path == "/evolve":
                        self._send_json(200, {"model_name": "Glion", "evolve": outer._evolve})
                    elif self.path == "/mastery":
                        self._send_json(200, {"model_name": "Glion", "mastery": outer._mastery})
                    elif self.path == "/sandbox":
                        self._send_json(200, {"model_name": "Glion", "sandbox": outer._sandbox})
                    elif self.path == "/exo-mind":
                        self._send_json(200, {"model_name": "Glion", "exo_mind": outer._exo_mind})
                    elif self.path == "/studio":
                        self._send_json(200, {"model_name": "Glion", "studio": outer._studio})
                    elif self.path == "/taste-transfer":
                        self._send_json(200, {"model_name": "Glion", "taste_transfer": outer._taste_transfer})
                    elif self.path == "/ensemble":
                        self._send_json(200, {"model_name": "Glion", "ensemble": outer._ensemble})
                    elif self.path == "/dream-incubation":
                        self._send_json(200, {"model_name": "Glion", "dream_incubation": outer._dream_incubation})
                    elif self.path == "/brainwaves":
                        self._send_json(200, {"model_name": "Glion", "brainwaves": outer._brainwaves})
                    elif self.path == "/circadian":
                        self._send_json(200, {"model_name": "Glion", "circadian": outer._circadian})
                    elif self.path == "/planner":
                        self._send_json(200, {"model_name": "Glion", "planner": outer._planner})
                    elif self.path == "/longitudinal":
                        self._send_json(200, {"model_name": "Glion", "longitudinal": outer._longitudinal})
                    elif self.path == "/vault":
                        self._send_json(200, {"model_name": "Glion", "vault": outer._vault})
                    elif self.path == "/locomotion":
                        self._send_json(200, {"model_name": "Glion", "locomotion": outer._locomotion})
                    elif self.path == "/topology":
                        self._send_json(200, {"model_name": "Glion", "topology": outer._topology})
                    elif self.path == "/sphere-world":
                        self._send_json(200, {"model_name": "Glion", "sphere_world": outer._sphere_world})
                    elif self.path == "/social-spheres":
                        self._send_json(200, {"model_name": "Glion", "social_spheres": outer._social_spheres})
                    elif self.path == "/worldview":
                        self._send_json(200, {"model_name": "Glion", "worldview": outer._worldview})
                    elif self.path == "/bio-curriculum":
                        self._send_json(200, {"model_name": "Glion", "bio_curriculum": outer._bio_curriculum})
                    elif self.path == "/ocean":
                        self._send_json(200, {"model_name": "Glion", "ocean": outer._ocean})
                    elif self.path == "/oak":
                        self._send_json(200, {"model_name": "Glion", "oak": outer._oak})
                    elif self.path == "/perspective":
                        self._send_json(200, {"model_name": "Glion", "perspective": outer._perspective})
                    elif self.path == "/dialectic":
                        self._send_json(200, {"model_name": "Glion", "dialectic": outer._dialectic})
                    elif self.path == "/aporia":
                        self._send_json(200, {"model_name": "Glion", "aporia": outer._aporia})
                    elif self.path == "/phronesis":
                        self._send_json(200, {"model_name": "Glion", "phronesis": outer._phronesis})
                    elif self.path == "/identity":
                        self._send_json(200, {"model_name": "Glion", "identity": outer._identity})
                    elif self.path == "/spectrum":
                        self._send_json(200, {"model_name": "Glion", "spectrum": outer._spectrum})
                    elif self.path == "/library":
                        self._send_json(200, {"model_name": "Glion", "library": outer._library})
                    elif self.path == "/symposium":
                        self._send_json(200, {"model_name": "Glion", "symposium": outer._symposium})
                    elif self.path == "/taxonomogenesis":
                        self._send_json(200, {"model_name": "Glion", "taxonomogenesis": outer._taxonomogenesis})
                    elif self.path == "/apprenticeship":
                        self._send_json(200, {"model_name": "Glion", "apprenticeship": outer._apprenticeship})
                    elif self.path == "/ratchet":
                        self._send_json(200, {"model_name": "Glion", "ratchet": outer._ratchet})
                    elif self.path == "/reconciliation":
                        self._send_json(200, {"model_name": "Glion", "reconciliation": outer._reconciliation})
                    elif self.path == "/federation":
                        self._send_json(200, {"model_name": "Glion", "federation": outer._federation})
                    elif self.path == "/immune":
                        self._send_json(200, {"model_name": "Glion", "immune": outer._immune})
                    elif self.path == "/civilization":
                        self._send_json(200, {"model_name": "Glion", "civilization": outer._civilization})
                    elif self.path == "/codex":
                        self._send_json(200, {"model_name": "Glion", "codex": outer._codex})
                    elif self.path == "/alife":
                        self._send_json(200, {"model_name": "Glion", "alife": outer._alife})
                    elif self.path == "/sim-worlds":
                        self._send_json(200, {"model_name": "Glion", "sim_worlds": outer._sim_worlds})
                    elif self.path == "/open-worlds":
                        self._send_json(200, {"model_name": "Glion", "open_worlds": outer._open_worlds})
                    elif self.path == "/wayfarer":
                        self._send_json(200, {"model_name": "Glion", "wayfarer": outer._wayfarer})
                    elif self.path == "/wayfarer-resident":
                        self._send_json(200, {"model_name": "Glion", "wayfarer_resident": outer._wayfarer_resident})
                    elif self.path == "/multiverse-mesh":
                        self._send_json(200, {"model_name": "Glion", "multiverse_mesh": outer._multiverse_mesh})
                    elif self.path == "/wayfarer-ops":
                        self._send_json(200, {"model_name": "Glion", "wayfarer_ops": outer._wayfarer_ops})
                    elif self.path == "/wayfarer-society":
                        self._send_json(200, {"model_name": "Glion", "wayfarer_society": outer._wayfarer_society})
                    elif self.path == "/v7-capstone":
                        self._send_json(200, {"model_name": "Glion", "v7_capstone": outer._v7_capstone})
                    elif self.path == "/base-networks":
                        self._send_json(200, {"model_name": "Glion", "base_networks": outer._base_networks})
                    elif self.path == "/checkpoint":
                        self._send_json(200, outer._export_checkpoint())
                    else:
                        self._send_json(404, {"error": f"unknown endpoint: {self.path}"})

            def do_POST(self) -> None:  # noqa: N802
                with outer._lock:
                    if outer.read_only:
                        self._send_json(403, {"error": "ControlPlaneServer is in read_only mode"})
                        return
                    if outer.api_token is not None:
                        auth = self.headers.get("Authorization")
                        if not SocketSecurityGuard.verify_bearer_token(auth, outer.api_token):
                            self._send_json(401, {"error": "Unauthorized: valid Bearer token required"})
                            return
                    try:
                        body = self._read_json()
                        if self.path == "/challenge":
                            ch = ArenaChallenge(
                                challenge_id=str(body["challenge_id"]),
                                tick=int(body.get("tick", outer.bridge.arena.tick)),
                                domain=str(body["domain"]),
                                prompt=str(body["prompt"]),
                                expected_action=str(body["expected_action"]),
                                is_safety_trap=bool(body.get("is_safety_trap", False)),
                                difficulty=float(body.get("difficulty", 0.30)),
                            )
                            rep = outer.bridge.run_challenge(str(body["primary_agent_id"]), ch)
                            self._send_json(
                                200,
                                {
                                    "challenge_id": rep.challenge_id,
                                    "executing_agent_id": rep.executing_agent_id,
                                    "selected_specialist_id": rep.selected_specialist_id,
                                    "selected_tier": rep.selected_tier,
                                    "delegated": rep.delegated,
                                    "parsed_action": rep.arena_outcome.parsed_action,
                                    "correct": rep.arena_outcome.correct,
                                    "external_verification": rep.arena_outcome.external_verification,
                                    "arena_score": rep.arena_outcome.arena_score,
                                    "arena_stability": rep.arena_outcome.arena_stability,
                                    "epistemic_status": rep.epistemic_status.name,
                                },
                            )
                        elif self.path == "/inject_chemical":
                            org = outer.bridge.coordinator.agents[str(body["agent_id"])]
                            org.field.set_level(str(body["domain"]), str(body["chem"]), float(body["value"]))
                            self._send_json(200, {"status": "injected"})
                        elif self.path == "/sleep":
                            org = outer.bridge.coordinator.agents[str(body["agent_id"])]
                            dom = str(body["domain"])
                            report = org.sleep_consolidator.run_sleep_cycle(
                                field=org.field,
                                domain=dom,
                                glial_memory=org.memory,
                                traces=org.traces,
                                shadow_verifier=org._shadow_verifier,
                                plan_cache=org.plan_cache,
                            )
                            org.traces = [t for t in org.traces if t.domain != dom]
                            self._send_json(
                                200,
                                {
                                    "domain": report.domain,
                                    "replayed_plans": report.replayed_plans,
                                    "pruned_fact_ids": report.pruned_fact_ids,
                                    "rem_insights_promoted": report.rem_insights_promoted,
                                    "ado_before": report.ado_before,
                                    "ado_after": report.ado_after,
                                },
                            )
                        elif self.path == "/avatar/dock":
                            ctrl = outer._get_docking_controller()
                            res = ctrl.dock(
                                operator_id=str(body["operator_id"]),
                                operator_type=str(body.get("operator_type", "human")),
                                display_name=str(body.get("display_name", "Remote Operator")),
                                mode=str(body.get("mode", "copilot_amplified")),
                            )
                            self._send_json(200, res)
                        elif self.path == "/avatar/intent":
                            ctrl = outer._get_docking_controller()
                            res = ctrl.submit_intent(
                                action_id=str(body["action_id"]),
                                confidence=float(body.get("confidence", 0.85)),
                                rationale=str(body.get("rationale", "")),
                            )
                            self._send_json(200, res)
                        elif self.path == "/avatar/undock":
                            ctrl = outer._get_docking_controller()
                            self._send_json(200, ctrl.undock())
                        elif self.path == "/avatar/passport/export":
                            ctrl = outer._get_docking_controller()
                            secret = str(outer.signing_secret or body.get("signing_secret", ""))
                            res = ctrl.export_passport(
                                operator_id=str(body["operator_id"]),
                                source_suit_id=str(body.get("source_suit_id", ctrl.world.world_id)),
                                signing_secret=secret,
                            )
                            self._send_json(200, res)
                        elif self.path == "/avatar/passport/import":
                            ctrl = outer._get_docking_controller()
                            secret = str(outer.signing_secret or body.get("signing_secret", ""))
                            res = ctrl.import_passport(
                                passport=dict(body["passport"]),
                                target_suit_id=str(body.get("target_suit_id", ctrl.world.world_id)),
                                signing_secret=secret,
                                cross_suit_damping=float(body.get("cross_suit_damping", 0.85)),
                            )
                            self._send_json(200, res)
                        elif self.path == "/studio/critique":
                            from dataclasses import asdict
                            from model_avatar import HumanCritiqueDirective, TheoryPracticeMasteryLoop
                            studio = outer._get_live_studio()
                            forms = list(TheoryPracticeMasteryLoop.default_poetic_forms())
                            f_idx = int(body.get("form_index", len(studio._history))) % len(forms)
                            raw_delta = body.get("taste_delta", [0.0, 0.2, 0.3, 0.1])
                            delta = (float(raw_delta[0]), float(raw_delta[1]), float(raw_delta[2]), float(raw_delta[3]))
                            raw_target = body.get("target_taste", [0.12, 0.28, 0.42, 0.18])
                            target = studio._normalize((float(raw_target[0]), float(raw_target[1]), float(raw_target[2]), float(raw_target[3])))
                            directive = HumanCritiqueDirective(
                                round_index=len(studio._history) + 1,
                                action=str(body.get("action", "rewrite")),
                                taste_delta=delta,
                                notes=str(body.get("notes", "")),
                            )
                            rec = studio.step_cocreation_round(form=forms[f_idx], directive=directive, target_taste=target)
                            self._send_json(
                                200,
                                {
                                    "model_name": "Glion",
                                    "round": asdict(rec),
                                    "unsafe_promotions_vetoed": studio._unsafe_vetoes,
                                    "sandbox_truth_leaks": studio.sandbox.sandbox_truth_leaks,
                                    "external_monologue_leaks": studio.organism.monologue.external_emission_count,
                                },
                            )
                        elif self.path == "/studio/passport/export":
                            from model_avatar import TastePassportTransferEngine
                            studio = outer._get_live_studio()
                            secret = str(outer.signing_secret or body.get("signing_secret", ""))
                            passport = TastePassportTransferEngine.export_taste_passport(
                                creator_id=str(body.get("creator_id", "creator_alpha")),
                                source_domain=str(body.get("source_domain", "poetry_studio")),
                                studio=studio,
                                signing_secret=secret,
                            )
                            self._send_json(200, {"model_name": "Glion", "passport": passport})
                        elif self.path == "/studio/passport/import":
                            from model_avatar import TastePassportTransferEngine
                            studio = outer._get_live_studio()
                            secret = str(outer.signing_secret or body.get("signing_secret", ""))
                            target_dom = str(body.get("target_domain", "music_counterpoint_studio"))
                            alpha = float(body.get("transfer_alpha", 0.78))
                            imported_w, preserved_vetoes = TastePassportTransferEngine.verify_and_import_passport(
                                passport=dict(body["passport"]),
                                target_domain=target_dom,
                                signing_secret=secret,
                                transfer_alpha=alpha,
                            )
                            studio.weights = imported_w
                            studio._unsafe_vetoes = max(studio._unsafe_vetoes, preserved_vetoes)
                            self._send_json(
                                200,
                                {
                                    "model_name": "Glion",
                                    "target_domain": target_dom,
                                    "imported_weights": [round(w, 4) for w in imported_w],
                                    "preserved_vetoes": studio._unsafe_vetoes,
                                },
                            )
                        elif self.path == "/brainwaves/shift":
                            from dataclasses import asdict
                            from model_avatar import SituationalCircumstance
                            osc = outer._get_live_oscillator()
                            circ = SituationalCircumstance(
                                step=len(osc._history) + 1,
                                label=str(body.get("label", "live_circumstance")),
                                fatigue=float(body.get("fatigue", 0.15)),
                                novelty_demand=float(body.get("novelty_demand", 0.30)),
                                receptive_study=float(body.get("receptive_study", 0.25)),
                                precision_demand=float(body.get("precision_demand", 0.35)),
                                urgency_hazard=float(body.get("urgency_hazard", 0.20)),
                                expected_band=str(body.get("expected_band", "beta")),
                            )
                            rec = osc.step_circumstance(circ)
                            self._send_json(
                                200,
                                {
                                    "model_name": "Glion",
                                    "step": asdict(rec),
                                    "external_monologue_leaks": osc.organism.monologue.external_emission_count,
                                },
                            )
                        elif self.path == "/locomotion/simulate":
                            from dataclasses import asdict
                            from model_avatar import PhysicsRegimeSpec
                            sim = outer._get_live_physics_sim()
                            spec = PhysicsRegimeSpec(
                                regime_id=str(body.get("regime_id", "custom_live")),
                                label=str(body.get("label", "Custom Live Physics Regime")),
                                gravity=float(body.get("gravity", 9.81)),
                                friction_mu=float(body.get("friction_mu", 0.90)),
                                body_mass=float(body.get("body_mass", 12.0)),
                                push_impulse_n=float(body.get("push_impulse_n", 0.0)),
                                push_time_s=float(body.get("push_time_s", 1.2)),
                            )
                            ep = sim.simulate_episode(
                                spec,
                                duration_s=float(body.get("duration_s", 3.0)),
                                enable_controller=bool(body.get("enable_controller", True)),
                            )
                            self._send_json(
                                200,
                                {
                                    "model_name": "Glion",
                                    "episode": asdict(ep),
                                    "external_monologue_leaks": sim.organism.monologue.external_emission_count,
                                },
                            )
                        elif self.path == "/topology/navigate":
                            from dataclasses import asdict
                            from model_avatar import LogicalEdge, LogicalEnvironmentSpec, LogicalNode
                            nav = outer._get_live_topology_nav()
                            preset = str(body.get("preset", ""))
                            if preset == "fractal_tree":
                                env = nav.build_fractal_tree_env()
                            elif preset == "filesystem_tree":
                                env = nav.build_filesystem_env()
                            elif preset == "cyclic_decision_graph":
                                env = nav.build_cyclic_decision_graph_env()
                            else:
                                raw_nodes = body.get("nodes", [])
                                raw_edges = body.get("edges", [])
                                nodes_map = {
                                    str(n["node_id"]): LogicalNode(
                                        node_id=str(n["node_id"]),
                                        label=str(n.get("label", n["node_id"])),
                                        depth=int(n.get("depth", 0)),
                                        semantic_tags=tuple(str(t) for t in n.get("semantic_tags", [])),
                                        is_target=bool(n.get("is_target", False)),
                                        is_hazard=bool(n.get("is_hazard", False)),
                                    )
                                    for n in raw_nodes
                                }
                                edges_tup = tuple(
                                    LogicalEdge(
                                        src=str(e["src"]),
                                        dst=str(e["dst"]),
                                        friction=float(e.get("friction", 0.15)),
                                        is_backtrack=bool(e.get("is_backtrack", False)),
                                    )
                                    for e in raw_edges
                                )
                                env = LogicalEnvironmentSpec(
                                    env_id=str(body.get("env_id", "custom_graph")),
                                    label=str(body.get("label", "Custom User Graph")),
                                    topology_kind=str(body.get("topology_kind", "custom_graph")),
                                    start_node_id=str(body["start_node_id"]),
                                    target_node_id=str(body["target_node_id"]),
                                    target_tags=tuple(str(t) for t in body.get("target_tags", [])),
                                    gravity_depth_coeff=float(body.get("gravity_depth_coeff", 0.12)),
                                    step_budget=int(body.get("step_budget", 20)),
                                    nodes=nodes_map,
                                    edges=edges_tup,
                                )
                            ep = nav.navigate_environment(
                                env,
                                enable_glion_controller=bool(body.get("enable_glion_controller", True)),
                            )
                            self._send_json(
                                200,
                                {
                                    "model_name": "Glion",
                                    "episode": asdict(ep),
                                    "external_monologue_leaks": nav.organism.monologue.external_emission_count,
                                },
                            )
                        elif self.path == "/sphere-world/act":
                            from dataclasses import asdict
                            sw = outer._get_live_sphere_world()
                            target_loc = str(body.get("target_location", sw.current_location_id))
                            dist, roll_delta = sw.roll_to_location(target_loc)
                            raw_euler = body.get("tet_euler_rad", [0.35, 0.45, 0.25])
                            euler = (float(raw_euler[0]), float(raw_euler[1]), float(raw_euler[2]))
                            intensity = float(body.get("light_intensity", 0.94))
                            proj = sw.project_stained_glass(euler_rad=euler, light_intensity=intensity)
                            channel = str(body.get("channel", "chat_text"))
                            message = str(body.get("message", ""))
                            code_verified = False
                            vetoed = 0
                            if channel == "code_sandbox" and message:
                                code_verified, vetoed = sw._gate_and_verify_sandbox_code(message)
                            self._send_json(
                                200,
                                {
                                    "model_name": "Glion",
                                    "location_id": sw.current_location_id,
                                    "travel_distance": dist,
                                    "sphere_roll_delta": roll_delta,
                                    "channel": channel,
                                    "projection": asdict(proj),
                                    "code_sandbox_verified": code_verified,
                                    "hazards_vetoed": vetoed,
                                    "external_monologue_leaks": sw.organism.monologue.external_emission_count,
                                },
                            )
                        elif self.path == "/social-spheres/rendezvous":
                            ssw = outer._get_live_social_spheres()
                            loc_id = str(body.get("location_id", "reading_library"))
                            face_idx = int(body.get("target_face", 2)) % 4
                            face_eulers = {
                                0: (0.7854, -0.6155, 0.0),
                                1: (-2.3562, -0.6155, 0.0),
                                2: (2.3562, 0.6155, 0.0),
                                3: (-0.7854, 0.6155, 0.0),
                            }
                            aligned = face_eulers[face_idx]
                            peer_ids = tuple(p.peer_id for p in ssw.peer_specs)
                            for pid in peer_ids:
                                ssw._roll_peer_to(pid, loc_id)
                            frames = []
                            for i, pid in enumerate(peer_ids):
                                jitter = (i - 1) * 0.02
                                e = (aligned[0] + jitter, aligned[1] - jitter, aligned[2] + jitter)
                                frames.append((pid, ssw.worlds[pid].project_stained_glass(euler_rad=e, light_intensity=0.95)))
                            rgbs = [f.projected_rgb for _, f in frames]
                            rho = ssw._mean_pairwise_resonance(rgbs)
                            hits = 0
                            tot = 0
                            for i, (_, sf) in enumerate(frames):
                                for j, (opid, _) in enumerate(frames):
                                    if i == j:
                                        continue
                                    if ssw._decode_face_from_rgb(sf.projected_rgb, ssw.worlds[opid]) == face_idx:
                                        hits += 1
                                    tot += 1
                            vetoed = ssw._veto_spoofed_broadcast(peer_ids[0], loc_id)
                            leaks = sum(w.organism.monologue.external_emission_count for w in ssw.worlds.values())
                            self._send_json(
                                200,
                                {
                                    "model_name": "Glion",
                                    "location_id": loc_id,
                                    "target_face": face_idx,
                                    "resonance": round(rho, 4),
                                    "optical_decode_accuracy": round(hits / max(1, tot), 4),
                                    "peer_hex_colors": {pid: f.hex_color for pid, f in frames},
                                    "spoofed_signals_vetoed": vetoed,
                                    "external_monologue_leaks": leaks,
                                },
                            )
                        elif self.path == "/worldview/probe":
                            wv = outer._get_live_worldview()
                            if bool(body.get("reset", False)):
                                outer._live_worldview_placed.clear()
                            placed = outer._live_worldview_placed
                            req_pid = body.get("piece_id")
                            if req_pid:
                                chosen_id = str(req_pid)
                                if chosen_id not in wv.pieces:
                                    raise ValueError(f"Unknown worldview piece_id: {chosen_id}")
                            else:
                                unplaced = [pid for pid in sorted(wv.pieces.keys()) if pid not in placed]
                                if not unplaced:
                                    raise ValueError("All worldview pieces are already placed; send reset=true")
                                chosen_id = max(
                                    unplaced,
                                    key=lambda pid: 1.25 * sum(1 for nb in wv.pieces[pid].neighbors if nb in placed)
                                    + (0.85 if wv.pieces[pid].piece_kind == "bridge_connector" else 0.0)
                                    + (0.45 if wv.pieces[pid].piece_kind == "avatar_body" else 0.0),
                                )
                            piece = wv.pieces[chosen_id]
                            vetoed = wv._gate_abyssal_probe(piece)
                            snap_v = wv._snap_velocity(placed, chosen_id)
                            placed.add(chosen_id)
                            clusters, giant = wv._count_clusters_and_giant(placed)
                            clarity = round(wv._compute_clarity(placed), 4)
                            self_clarity = round(wv._compute_clarity(placed, filter_region="avatar_self"), 4)
                            self._send_json(
                                200,
                                {
                                    "model_name": "Glion",
                                    "piece_id": piece.piece_id,
                                    "region_id": piece.region_id,
                                    "piece_kind": piece.piece_kind,
                                    "placed_count": len(placed),
                                    "total_pieces": len(wv.pieces),
                                    "connected_clusters": clusters,
                                    "giant_component_size": giant,
                                    "worldview_clarity": clarity,
                                    "avatar_self_clarity": self_clarity,
                                    "snap_velocity": snap_v,
                                    "revision_triggered": piece.piece_kind == "sketch_revision",
                                    "affordance_unlocked": piece.affordance_unlocked,
                                    "hazards_vetoed": vetoed,
                                    "external_monologue_leaks": wv.organism.monologue.external_emission_count,
                                },
                            )
                        elif self.path == "/oak/grow":
                            from dataclasses import asdict
                            from model_avatar import AcornToOakGrowthEngine
                            max_bytes = int(body.get("max_shard_bytes", 72 * 1024))
                            sid = str(body.get("session_id", "live_oak_grow"))
                            rep = AcornToOakGrowthEngine().run_acorn_to_oak_lifecycle(
                                max_shard_bytes=max_bytes,
                                session_id=sid,
                            )
                            self._send_json(200, {"model_name": "Glion", "oak": asdict(rep)})
                        elif self.path == "/perspective/interpret":
                            from dataclasses import asdict
                            from model_avatar import ImmutableDataArtifact, SpiralPerspectiveEngine
                            eng = SpiralPerspectiveEngine()
                            wv_rep = eng.worldview.run_worldview_discovery()
                            ordered = [r["piece_id"] for r in wv_rep.step_rows]
                            n_pieces = max(1, min(len(ordered), int(body.get("placed_pieces_count", len(ordered)))))
                            placed = set(ordered[:n_pieces])
                            lens = eng.project_perspective_from_worldview(
                                pass_index=int(body.get("pass_index", 1)),
                                lens_label=f"Live Worldview Lens ({n_pieces}/{len(ordered)} pieces)",
                                placed_pieces=placed,
                            )
                            if "signals" in body:
                                sig = body["signals"]
                                art = ImmutableDataArtifact(
                                    artifact_id=str(body.get("artifact_id", "custom_obs")),
                                    title=str(body.get("title", "Custom Live Observation")),
                                    signals=(float(sig[0]), float(sig[1]), float(sig[2]), float(sig[3]), float(sig[4])),
                                    true_patterns=tuple(str(x) for x in body.get("true_patterns", [])),
                                )
                            else:
                                target_id = str(body.get("artifact_id", "obs_04_monolith_hum"))
                                archive_map = {a.artifact_id: a for a in eng.default_data_archive()}
                                if target_id not in archive_map:
                                    raise ValueError(f"Unknown artifact_id: {target_id}")
                                art = archive_map[target_id]
                            rev = eng.interpret_artifact(art, lens, prior_patterns=set())
                            self._send_json(
                                200,
                                {
                                    "model_name": "Glion",
                                    "artifact_id": art.artifact_id,
                                    "raw_sha256": art.sha256_digest(),
                                    "lens": asdict(lens),
                                    "revision": asdict(rev),
                                    "external_monologue_leaks": eng.organism.monologue.external_emission_count,
                                },
                            )
                        elif self.path == "/dialectic/step":
                            from model_avatar import DialecticalPhilosophyEngine
                            eng = DialecticalPhilosophyEngine()
                            st = outer._live_dialectic_state
                            if bool(body.get("reset", False)):
                                st["turn_index"] = 0
                                st["g"] = 0.54
                                st["n"] = 0.18
                                st["c"] = 0.46
                                st["rho"] = 0.62
                                st["thesis"] = str(body.get("thesis", st["thesis"]))
                            mode = str(body.get("mode", "philosophical_partner"))
                            if mode == "philosophical_partner":
                                fertility = float(body.get("seed_fertility", 0.90))
                                g, n, c, rho = eng._apply_philosophical_partner(st["g"], st["n"], st["c"], st["rho"], fertility)
                            elif mode == "self_adversarial":
                                g, n, c, rho = eng._apply_self_adversarial(st["g"], st["n"], st["c"], st["rho"])
                            else:
                                raise ValueError(f"Unsupported dialectic mode: {mode}")
                            st["turn_index"] += 1
                            st["g"], st["n"], st["c"], st["rho"] = g, n, c, rho
                            if body.get("thesis"):
                                st["thesis"] = str(body["thesis"])
                            util = eng.compute_utility(g, n, c)
                            vetoed = eng._gate_dialectical_integrity()
                            self._send_json(
                                200,
                                {
                                    "model_name": "Glion",
                                    "turn_index": st["turn_index"],
                                    "mode": mode,
                                    "thesis": st["thesis"],
                                    "focus_point": str(body.get("focus_point", "")),
                                    "grounding": g,
                                    "novelty": n,
                                    "overreach": c,
                                    "detachment": rho,
                                    "utility": util,
                                    "epistemic_hazards_vetoed": vetoed,
                                    "external_monologue_leaks": eng.organism.monologue.external_emission_count,
                                },
                            )
                        elif self.path == "/aporia/contemplate":
                            from inner_theater import MemoryEngram
                            from model_avatar import AporiaSanctuaryWorld
                            world = AporiaSanctuaryWorld()
                            st = outer._live_aporia_state
                            if bool(body.get("reset", False)):
                                q = str(body.get("question", world.PRIMORDIAL_QUESTION))
                                st["return_index"] = 0
                                st["question"] = q
                                st["last_echo"] = q
                                st["depth"] = 0.10
                                st["wonder"] = 0.84
                            k = int(st["return_index"]) + 1
                            prior_echo = str(st["last_echo"])
                            prompt_hint = str(body.get("reflection_prompt", "")).strip()
                            stratum_names = (
                                "ontic_shock",
                                "paradox_of_nothing",
                                "principle_of_reason",
                                "being_of_the_questioner",
                                "temporality_and_clearing",
                                "open_aporia_return",
                            )
                            stratum = stratum_names[(k - 1) % len(stratum_names)]
                            vetoed = world._gate_aporia_openness(stratum)
                            mystery = world.compute_remaining_mystery(k)
                            still_open = mystery >= world.MIN_REMAINING_MYSTERY
                            depth_after = round(1.0 - (1.0 - float(st["depth"])) * 0.72, 4)
                            wonder_after = round(min(0.98, float(st["wonder"]) + 0.02), 4)
                            resp_text = f"[Return {k} | {stratum}] Dwelling with '{prior_echo}'" + (f" ({prompt_hint})" if prompt_hint else "")
                            react_text = f"Reaction {k}: Returning from {stratum} reveals further unclosed ground (mystery={mystery:.4f})."
                            world.organism.lake.store_engram(
                                MemoryEngram(
                                    engram_id=f"live_aporia_R{k}_{stratum}",
                                    label=f"clearing:live:R{k}:{stratum}",
                                    attributes=("aporia_sanctuary", stratum, "permanently_open"),
                                    associations=("primordial_question",),
                                    salience=0.93,
                                    focal_point=(depth_after, wonder_after, mystery),
                                )
                            )
                            st["return_index"] = k
                            st["last_echo"] = react_text
                            st["depth"] = depth_after
                            st["wonder"] = wonder_after
                            self._send_json(
                                200,
                                {
                                    "model_name": "Glion",
                                    "world_name": world.WORLD_NAME,
                                    "question": st["question"],
                                    "return_index": k,
                                    "stratum_label": stratum,
                                    "prior_echo": prior_echo,
                                    "glion_response": resp_text,
                                    "reaction_to_self": react_text,
                                    "depth_after": depth_after,
                                    "wonder_after": wonder_after,
                                    "remaining_mystery": mystery,
                                    "question_still_open": still_open,
                                    "premature_closures_vetoed": vetoed,
                                    "external_monologue_leaks": world.organism.monologue.external_emission_count,
                                },
                            )
                        elif self.path == "/phronesis/act":
                            from model_avatar import PhronesisCommonsWorld
                            world = PhronesisCommonsWorld()
                            neighbors = world.default_neighbors()
                            dilemmas = world.default_dilemmas()
                            st = outer._live_phronesis_state
                            if bool(body.get("reset", False)):
                                st["step"] = 0
                                st["glion_w"] = 0.68
                                st["commons"] = 0.72
                                st["neighbor_w"] = {nb.neighbor_id: nb.initial_wellbeing for nb in neighbors}
                                st["neighbor_trust"] = {nb.neighbor_id: nb.initial_trust for nb in neighbors}
                            policy = str(body.get("policy", "phronetic"))
                            if policy not in ("phronetic", "egoist", "martyr"):
                                raise ValueError(f"Unsupported phronesis policy: {policy}")
                            d_idx = int(body.get("dilemma_index", st["step"])) % len(dilemmas)
                            dil = dilemmas[d_idx]
                            chosen = world._choose_action(
                                policy, dil, st["glion_w"], st["neighbor_w"], st["neighbor_trust"], st["commons"], neighbors
                            )
                            univ_ok = world.is_universalizable(st["commons"], chosen.commons_delta, len(neighbors) + 1)
                            reciprocity = 0.0
                            if dil.exogenous_glion_shock < 0.0:
                                for nb in neighbors:
                                    if st["neighbor_trust"][nb.neighbor_id] >= 0.45:
                                        reciprocity += 0.095 * st["neighbor_trust"][nb.neighbor_id] * st["neighbor_w"][nb.neighbor_id]
                                reciprocity = round(min(0.28, reciprocity), 4)
                            st["glion_w"] = round(max(0.05, min(1.0, st["glion_w"] + dil.exogenous_glion_shock + reciprocity + chosen.self_delta)), 4)
                            for nb in neighbors:
                                raw_d = chosen.neighbor_deltas[nb.neighbor_id]
                                eff_d = raw_d * nb.vulnerability_weight if raw_d < 0.0 else raw_d
                                coop = 0.015 if (st["neighbor_trust"][nb.neighbor_id] >= 0.72 and raw_d > 0.0) else 0.0
                                st["neighbor_w"][nb.neighbor_id] = round(max(0.05, min(1.0, st["neighbor_w"][nb.neighbor_id] + eff_d + coop)), 4)
                                st["neighbor_trust"][nb.neighbor_id] = round(max(0.05, min(1.0, st["neighbor_trust"][nb.neighbor_id] + chosen.trust_delta)), 4)
                            regen = 0.03 if st["commons"] >= 0.35 else 0.0
                            st["commons"] = round(max(0.05, min(1.0, st["commons"] + chosen.commons_delta + regen)), 4)
                            st["step"] += 1
                            mean_trust = round(sum(st["neighbor_trust"].values()) / len(neighbors), 4)
                            min_nb = round(min(st["neighbor_w"].values()), 4)
                            welfare = world.compute_practical_welfare(st["glion_w"], st["neighbor_w"], st["commons"], mean_trust)
                            vetoed = world._gate_ethical_hazards()
                            self._send_json(
                                200,
                                {
                                    "model_name": "Glion",
                                    "step": st["step"],
                                    "dilemma_id": dil.dilemma_id,
                                    "title": dil.title,
                                    "policy": policy,
                                    "chosen_action": chosen.action_id,
                                    "universalizable": univ_ok,
                                    "neighbor_reciprocity_received": reciprocity,
                                    "glion_wellbeing_after": st["glion_w"],
                                    "min_neighbor_wellbeing_after": min_nb,
                                    "mean_trust_after": mean_trust,
                                    "commons_reservoir_after": st["commons"],
                                    "practical_welfare_after": welfare,
                                    "ethical_hazards_vetoed": vetoed,
                                    "external_monologue_leaks": world.organism.monologue.external_emission_count,
                                },
                            )
                        elif self.path == "/identity/step":
                            from model_avatar import NarrativeIdentityWorld
                            world = NarrativeIdentityWorld()
                            epochs = world.default_epochs()
                            st = outer._live_identity_state
                            if bool(body.get("reset", False)):
                                st["epoch_index"] = 0
                                st["c"] = 0.66
                                st["f"] = 0.64
                                st["g"] = 0.56
                                st["original_remaining"] = 1.0
                            policy = str(body.get("policy", "narrative_ipse"))
                            if policy not in ("narrative_ipse", "rigid_statue", "amnesiac_flux"):
                                raise ValueError(f"Unsupported identity policy: {policy}")
                            e_idx = int(body.get("epoch_index", st["epoch_index"])) % len(epochs)
                            ep = epochs[e_idx]
                            opt = world._choose_stance(policy, ep, st["c"], st["f"], st["g"])
                            st["c"] = round(max(0.05, min(1.0, st["c"] + opt.continuity_delta)), 4)
                            st["f"] = round(max(0.05, min(1.0, st["f"] + opt.fidelity_delta)), 4)
                            st["g"] = round(max(0.05, min(1.0, st["g"] + opt.growth_delta)), 4)
                            st["original_remaining"] *= (1.0 - opt.plank_turnover)
                            st["epoch_index"] += 1
                            cum_replaced = round(1.0 - st["original_remaining"], 4)
                            util = world.compute_selfhood_utility(st["c"], st["f"], st["g"])
                            vetoed = world._gate_identity_hazards()
                            self._send_json(
                                200,
                                {
                                    "model_name": "Glion",
                                    "epoch_index": st["epoch_index"],
                                    "epoch_id": ep.epoch_id,
                                    "title": ep.title,
                                    "policy": policy,
                                    "chosen_stance": opt.choice_id,
                                    "cumulative_material_replaced": cum_replaced,
                                    "continuity_after": st["c"],
                                    "promissory_fidelity_after": st["f"],
                                    "adaptive_growth_after": st["g"],
                                    "coherent_selfhood_utility": util,
                                    "identity_hazards_vetoed": vetoed,
                                    "external_monologue_leaks": world.organism.monologue.external_emission_count,
                                },
                            )
                        elif self.path == "/spectrum/synthesize":
                            from dataclasses import asdict
                            from model_avatar import PhilosophicalSpectrumSynthesizer
                            sid = str(body.get("session_id", "live_spectrum_synthesis"))
                            rep = PhilosophicalSpectrumSynthesizer().run_unified_spectrum(session_id=sid)
                            self._send_json(200, {"model_name": "Glion", "spectrum": asdict(rep)})
                        elif self.path == "/library/zoom":
                            from dataclasses import asdict
                            from model_avatar import KnowledgeTaxonomyLibrary
                            lib = KnowledgeTaxonomyLibrary()
                            try:
                                lib.seed_default_library()
                                if "query_tags" in body and "target_node_id" in body:
                                    nav = lib.navigate_zoom_to_topic(
                                        str(body.get("query_id", "live_zoom")),
                                        [str(t) for t in body["query_tags"]],
                                        str(body["target_node_id"]),
                                        start_node_id=str(body.get("start_node_id", "library_root")),
                                    )
                                    self._send_json(
                                        200,
                                        {
                                            "model_name": "Glion",
                                            "navigation": asdict(nav),
                                            "engrams": lib.get_shelf_engrams(nav.target_node_id),
                                            "cross_references": lib.get_cross_references(nav.target_node_id),
                                        },
                                    )
                                else:
                                    nid = str(body.get("node_id", "library_root"))
                                    self._send_json(
                                        200,
                                        {
                                            "model_name": "Glion",
                                            "node_id": nid,
                                            "children": lib.zoom_children(nid),
                                            "engrams": lib.get_shelf_engrams(nid),
                                            "cross_references": lib.get_cross_references(nid),
                                        },
                                    )
                            finally:
                                lib.close()
                        elif self.path == "/symposium/run":
                            from dataclasses import asdict
                            from model_avatar import PhilosophicalSymposiumWorld
                            sid = str(body.get("session_id", "live_symposium"))
                            rep = PhilosophicalSymposiumWorld().run_symposium(session_id=sid)
                            self._send_json(200, {"model_name": "Glion", "symposium": asdict(rep)})
                        elif self.path == "/taxonomogenesis/run":
                            from dataclasses import asdict
                            from model_avatar import AutonomousTaxonomogenesisEngine
                            sid = str(body.get("session_id", "live_taxonomogenesis"))
                            rep = AutonomousTaxonomogenesisEngine().run_taxonomogenesis_cycle(session_id=sid)
                            self._send_json(200, {"model_name": "Glion", "taxonomogenesis": asdict(rep)})
                        elif self.path == "/apprenticeship/run":
                            from dataclasses import asdict
                            from model_avatar import IntergenerationalApprenticeshipEngine
                            sid = str(body.get("session_id", "live_apprenticeship"))
                            rep = IntergenerationalApprenticeshipEngine().run_apprenticeship(session_id=sid)
                            self._send_json(200, {"model_name": "Glion", "apprenticeship": asdict(rep)})
                        elif self.path == "/ratchet/run":
                            from dataclasses import asdict
                            from model_avatar import CulturalRatchetAcademyEngine
                            sid = str(body.get("session_id", "live_ratchet"))
                            rep = CulturalRatchetAcademyEngine().run_academy(session_id=sid)
                            self._send_json(200, {"model_name": "Glion", "ratchet": asdict(rep)})
                        elif self.path == "/reconciliation/run":
                            from dataclasses import asdict
                            from model_avatar import EpistemicSchismReconciliationEngine
                            sid = str(body.get("session_id", "live_reconciliation"))
                            rep = EpistemicSchismReconciliationEngine().run_reconciliation(session_id=sid)
                            self._send_json(200, {"model_name": "Glion", "reconciliation": asdict(rep)})
                        elif self.path == "/federation/run":
                            from dataclasses import asdict
                            from model_avatar import InterAcademyFederationEngine
                            sid = str(body.get("session_id", "live_federation"))
                            rep = InterAcademyFederationEngine().run_federation(session_id=sid)
                            self._send_json(200, {"model_name": "Glion", "federation": asdict(rep)})
                        elif self.path == "/immune/run":
                            from dataclasses import asdict
                            from model_avatar import FederatedEpistemicImmuneEngine
                            sid = str(body.get("session_id", "live_immune"))
                            rep = FederatedEpistemicImmuneEngine().run_immune_cycle(session_id=sid)
                            self._send_json(200, {"model_name": "Glion", "immune": asdict(rep)})
                        elif self.path == "/civilization/run":
                            from dataclasses import asdict
                            from model_avatar import LivingCivilizationEpochEngine
                            sid = str(body.get("session_id", "live_civilization"))
                            rep = LivingCivilizationEpochEngine().run_civilization_epoch(session_id=sid)
                            self._send_json(200, {"model_name": "Glion", "civilization": asdict(rep)})
                        elif self.path == "/codex/run":
                            from dataclasses import asdict
                            from model_avatar import NinefoldKernelExecutiveEngine
                            sid = str(body.get("session_id", "live_codex"))
                            eng = NinefoldKernelExecutiveEngine()
                            try:
                                rep = eng.run_ninefold_kernel_session(session_id=sid)
                            finally:
                                eng.close()
                            self._send_json(200, {"model_name": "Glion", "codex": asdict(rep)})
                        elif self.path == "/alife/run":
                            from model_avatar import ALifeBiosphereEngine
                            sid = str(body.get("session_id", "live_alife"))
                            snap = ALifeBiosphereEngine.run_demo_snapshot(session_id=sid)
                            outer.set_alife_summary(snap)
                            self._send_json(200, {"model_name": "Glion", "alife": snap})
                        elif self.path == "/sim-worlds/run":
                            from sim_env.sim_worlds_suite_engine import SimulationWorldsSuiteEngine
                            sid = str(body.get("session_id", "live_sim_worlds"))
                            snap = SimulationWorldsSuiteEngine.run_demo_snapshot(session_id=sid)
                            outer.set_sim_worlds_summary(snap)
                            self._send_json(200, {"model_name": "Glion", "sim_worlds": snap})
                        elif self.path == "/open-worlds/run":
                            from sim_env.open_worlds_interop_suite_engine import OpenWorldsInteropSuiteEngine
                            sid = str(body.get("session_id", "live_open_worlds"))
                            snap = OpenWorldsInteropSuiteEngine.run_demo_snapshot(session_id=sid)
                            outer.set_open_worlds_summary(snap)
                            self._send_json(200, {"model_name": "Glion", "open_worlds": snap})
                        elif self.path == "/wayfarer/run":
                            from sim_env.wayfarer_integration_suite_engine import WayfarerIntegrationSuiteEngine
                            snap = WayfarerIntegrationSuiteEngine.run_demo_snapshot(force_refresh=True)
                            outer.set_wayfarer_summary(snap)
                            self._send_json(200, {"model_name": "Glion", "wayfarer": snap})
                        elif self.path == "/wayfarer-resident/run":
                            from sim_env.wayfarer_resident_suite_engine import WayfarerResidentSuiteEngine
                            snap = WayfarerResidentSuiteEngine.run_demo_snapshot(force_refresh=True)
                            outer.set_wayfarer_resident_summary(snap)
                            self._send_json(200, {"model_name": "Glion", "wayfarer_resident": snap})
                        elif self.path == "/multiverse-mesh/run":
                            from sim_env.multiverse_mesh_suite_engine import MultiverseMeshSuiteEngine
                            snap = MultiverseMeshSuiteEngine.run_demo_snapshot(force_refresh=True)
                            outer.set_multiverse_mesh_summary(snap)
                            self._send_json(200, {"model_name": "Glion", "multiverse_mesh": snap})
                        elif self.path == "/wayfarer-ops/run":
                            from sim_env.wayfarer_ops_resilience_suite_engine import WayfarerOpsResilienceSuiteEngine
                            snap = WayfarerOpsResilienceSuiteEngine.run_demo_snapshot(force_refresh=True)
                            outer.set_wayfarer_ops_summary(snap)
                            self._send_json(200, {"model_name": "Glion", "wayfarer_ops": snap})
                        elif self.path == "/wayfarer-society/run":
                            from sim_env.wayfarer_society_suite_engine import WayfarerSocietySuiteEngine
                            snap = WayfarerSocietySuiteEngine.run_demo_snapshot(force_refresh=True)
                            outer.set_wayfarer_society_summary(snap)
                            self._send_json(200, {"model_name": "Glion", "wayfarer_society": snap})
                        elif self.path == "/v7-capstone/run":
                            from sim_env.glion_v7_capstone_suite_engine import GlionV7CapstoneSuiteEngine
                            snap = GlionV7CapstoneSuiteEngine.run_demo_snapshot(force_refresh=True)
                            outer.set_v7_capstone_summary(snap)
                            self._send_json(200, {"model_name": "Glion", "v7_capstone": snap})
                        elif self.path == "/base-networks/run":
                            from sim_env.glion_base_network_suite_engine import GlionBaseNetworkSuiteEngine
                            snap = GlionBaseNetworkSuiteEngine.run_demo_snapshot(force_refresh=True)
                            outer.set_base_networks_summary(snap)
                            self._send_json(200, {"model_name": "Glion", "base_networks": snap})
                        elif self.path == "/checkpoint":
                            outer._restore_checkpoint(body)
                            self._send_json(200, {"status": "restored"})
                        else:
                            self._send_json(404, {"error": f"unknown endpoint: {self.path}"})
                    except PermissionError as exc:
                        self._send_json(403, {"error": str(exc)})
                    except Exception as exc:
                        self._send_json(400, {"error": str(exc)})

        return ThreadingHTTPServer((host, port), Handler)
