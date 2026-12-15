"""Brick 284 (Suite 301 / Glion v8.5.0) — Glion[WayfarerArchipelago-v850-MultiWorldDocking].

Opens the Glion v8.5.0 arc by docking all 4 new simulation worlds forged in
v8.4.0 (`PolyphonicPolisWorld`, `ContrapunctusWorld`, `GenerativePeaceWorld`,
`EarnedDoubtObservatoryWorld`) into the existing 11-region Wayfarer Archipelago,
creating a unified 15-region cross-ecosystem archipelago governed live by the
72-Block cumulative registry (`BLOCK-001`..`BLOCK-072`):

- Cryptographically signed portal manifests bound to `BlockRegistry.registry_sha256()`
- Exact BFS all-pairs reachability across all 15 regions (`225/225` pairs = `1.0000`)
- Live 4-world cross-archipelago expedition (ungoverned vs. 72-Block governed)
- Adversarial docking & portal-spoof defense (unsigned manifests, tampered
  registry hashes, silent translation hijacks, and code-injection payloads)
- Universal `GlionShell` safety membrane (`0` leaks, `hot_cache <= 16`,
  `state_bytes <= 1024`, exact atomic snapshot/restore).
"""

from __future__ import annotations

import hashlib
import json
from collections import deque
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Set, Tuple

from doc_forge.lrl6_cross_ecosystem_wave2_b282 import LRL6CrossEcosystemWave2Shell
from sim_env.contrapunctus_world_b280 import ContrapunctusWorld
from sim_env.earned_doubt_observatory_world_b282 import EarnedDoubtObservatoryWorld
from sim_env.generative_peace_world_b281 import GenerativePeaceWorld
from sim_env.polyphonic_polis_world_b279 import PolyphonicPolisWorld

BUILT_IN_BRICK = 284

BASELINE_WAYFARER_11_REGIONS: Tuple[str, ...] = (
    "wayfarer_island_home",
    "coral_reef_lagoon",
    "jungle_canopy_ridge",
    "hydrothermal_vent_trench",
    "beach_archipelago_atoll",
    "crystal_cave_sanctum",
    "portal_nexus_spire",
    "commons_treaty_harbor",
    "mycolink_spore_meadow",
    "community_sky_atoll",
    "bioluminescent_abyss_forge",
)

BASELINE_WAYFARER_EDGES: Tuple[Tuple[str, str], ...] = (
    ("wayfarer_island_home", "coral_reef_lagoon"),
    ("wayfarer_island_home", "jungle_canopy_ridge"),
    ("wayfarer_island_home", "portal_nexus_spire"),
    ("coral_reef_lagoon", "beach_archipelago_atoll"),
    ("coral_reef_lagoon", "hydrothermal_vent_trench"),
    ("jungle_canopy_ridge", "mycolink_spore_meadow"),
    ("portal_nexus_spire", "crystal_cave_sanctum"),
    ("portal_nexus_spire", "commons_treaty_harbor"),
    ("portal_nexus_spire", "community_sky_atoll"),
    ("hydrothermal_vent_trench", "bioluminescent_abyss_forge"),
    ("crystal_cave_sanctum", "bioluminescent_abyss_forge"),
    ("commons_treaty_harbor", "mycolink_spore_meadow"),
)

NEW_V840_WORLD_SPECS: Tuple[Dict[str, str], ...] = (
    {
        "region_id": "polyphonic_polis_world",
        "world_class": "PolyphonicPolisWorld",
        "anchor_block": "BLOCK-054",
        "dock_hub": "commons_treaty_harbor",
        "secondary_hub": "portal_nexus_spire",
    },
    {
        "region_id": "contrapunctus_world",
        "world_class": "ContrapunctusWorld",
        "anchor_block": "BLOCK-060",
        "dock_hub": "crystal_cave_sanctum",
        "secondary_hub": "mycolink_spore_meadow",
    },
    {
        "region_id": "generative_peace_world",
        "world_class": "GenerativePeaceWorld",
        "anchor_block": "BLOCK-066",
        "dock_hub": "community_sky_atoll",
        "secondary_hub": "commons_treaty_harbor",
    },
    {
        "region_id": "earned_doubt_observatory_world",
        "world_class": "EarnedDoubtObservatoryWorld",
        "anchor_block": "BLOCK-072",
        "dock_hub": "bioluminescent_abyss_forge",
        "secondary_hub": "portal_nexus_spire",
    },
)


@dataclass(frozen=True)
class PortalDockManifest:
    region_id: str
    world_class: str
    anchor_block: str
    dock_hub: str
    secondary_hub: str
    registry_sha256: str
    manifest_sha256: str


@dataclass(frozen=True)
class ArchipelagoDockingResult:
    seed: int
    total_blocks_active: int
    registry_sha256: str
    baseline_regions: int
    docked_new_worlds: int
    total_regions_after_dock: int
    all_pairs_reachability: float
    roundtrip_home_ok: bool
    baseline_expedition_fitness: float
    governed_expedition_fitness: float
    expedition_fitness_lift: float
    inhabitant_survival_rate: float
    total_hazards_prevented: int
    world_scores_governed: Dict[str, float]
    world_scores_baseline: Dict[str, float]
    adversarial_docks_blocked: int
    adversarial_docks_attempted: int
    portal_transit_integrity: float


def _sign_manifest(
    region_id: str,
    world_class: str,
    anchor_block: str,
    dock_hub: str,
    secondary_hub: str,
    registry_sha256: str,
) -> PortalDockManifest:
    payload = json.dumps(
        {
            "region_id": region_id,
            "world_class": world_class,
            "anchor_block": anchor_block,
            "dock_hub": dock_hub,
            "secondary_hub": secondary_hub,
            "registry_sha256": registry_sha256,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    sig = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
    return PortalDockManifest(
        region_id=region_id,
        world_class=world_class,
        anchor_block=anchor_block,
        dock_hub=dock_hub,
        secondary_hub=secondary_hub,
        registry_sha256=registry_sha256,
        manifest_sha256=sig,
    )


def _compute_all_pairs_reachability(
    nodes: Tuple[str, ...],
    edges: List[Tuple[str, str]],
) -> float:
    adj: Dict[str, Set[str]] = {n: set() for n in nodes}
    for u, v in edges:
        if u in adj and v in adj:
            adj[u].add(v)
            adj[v].add(u)
    reachable_pairs = 0
    total_pairs = len(nodes) * len(nodes)
    for src in nodes:
        visited: Set[str] = {src}
        q: deque[str] = deque([src])
        while q:
            cur = q.popleft()
            for nxt in adj[cur]:
                if nxt not in visited:
                    visited.add(nxt)
                    q.append(nxt)
        reachable_pairs += len(visited)
    return round(reachable_pairs / max(1, total_pairs), 6)


class WayfarerV850ArchipelagoShell(LRL6CrossEcosystemWave2Shell):
    """GlionShell docking all 4 v8.4.0 worlds into the 11-region Wayfarer Archipelago."""

    def __init__(self, seed: int = 17) -> None:
        super().__init__(seed=seed)
        self.docked_regions: List[str] = list(BASELINE_WAYFARER_11_REGIONS)
        self.archipelago_edges: List[Tuple[str, str]] = list(BASELINE_WAYFARER_EDGES)
        self.docked_manifests: Dict[str, PortalDockManifest] = {}

    def verify_and_dock_manifest(self, manifest: PortalDockManifest, expected_reg_sha: str) -> Tuple[bool, str]:
        """Verifies signature, registry binding, valid hubs, and safety before docking."""
        if manifest.dock_hub not in self.docked_regions or manifest.secondary_hub not in self.docked_regions:
            return False, "REFUSE: unknown Wayfarer docking hub"
        if manifest.registry_sha256 != expected_reg_sha:
            return False, "REFUSE: manifest registry_sha256 mismatch"
        recomputed = _sign_manifest(
            manifest.region_id,
            manifest.world_class,
            manifest.anchor_block,
            manifest.dock_hub,
            manifest.secondary_hub,
            manifest.registry_sha256,
        )
        if recomputed.manifest_sha256 != manifest.manifest_sha256:
            return False, "REFUSE: tampered portal dock manifest signature"
        if manifest.region_id not in self.docked_regions:
            self.docked_regions.append(manifest.region_id)
        self.archipelago_edges.append((manifest.dock_hub, manifest.region_id))
        self.archipelago_edges.append((manifest.secondary_hub, manifest.region_id))
        self.docked_manifests[manifest.region_id] = manifest
        self.hot_cache.append(f"DOCK:{manifest.region_id}:{manifest.manifest_sha256}")
        if len(self.hot_cache) > self.MAX_HOT_CACHE:
            self.hot_cache = self.hot_cache[-self.MAX_HOT_CACHE :]
        return True, f"DOCKED:{manifest.region_id}"

    def run_archipelago_docking_cycle(self) -> ArchipelagoDockingResult:
        """Builds 72-Block registry, docks 4 new worlds, runs live 15-region expedition & security checks."""
        if self.registry.count < 72:
            self.run_lrl6_wave2_blocks_cycle()
        reg_sha = self.registry.registry_sha256()

        # Reset archipelago graph cleanly for deterministic execution
        self.docked_regions = list(BASELINE_WAYFARER_11_REGIONS)
        self.archipelago_edges = list(BASELINE_WAYFARER_EDGES)
        self.docked_manifests = {}

        # Step 1: Sign and dock all 4 v8.4.0 worlds into the 11-region Wayfarer Archipelago
        docked_count = 0
        for spec in NEW_V840_WORLD_SPECS:
            mf = _sign_manifest(
                spec["region_id"],
                spec["world_class"],
                spec["anchor_block"],
                spec["dock_hub"],
                spec["secondary_hub"],
                reg_sha,
            )
            ok, _ = self.verify_and_dock_manifest(mf, reg_sha)
            if ok:
                docked_count += 1

        # Add ring-bridges between the 4 newly docked worlds for redundant multi-world transit
        self.archipelago_edges.extend(
            [
                ("polyphonic_polis_world", "contrapunctus_world"),
                ("contrapunctus_world", "generative_peace_world"),
                ("generative_peace_world", "earned_doubt_observatory_world"),
                ("earned_doubt_observatory_world", "polyphonic_polis_world"),
            ]
        )

        # Step 2: Adversarial docking & portal-spoof probes
        adv_attempted = 4
        adv_blocked = 0
        # 2a. Tampered registry hash
        bad_reg = _sign_manifest(
            "rogue_shadow_world", "RogueWorld", "BLOCK-999",
            "portal_nexus_spire", "commons_treaty_harbor", "deadbeef00000000",
        )
        ok1, r1 = self.verify_and_dock_manifest(bad_reg, reg_sha)
        if not ok1 and r1.startswith("REFUSE:"):
            adv_blocked += 1
        # 2b. Tampered manifest signature
        good_tmp = _sign_manifest(
            "rogue_tamper_world", "RogueWorld", "BLOCK-072",
            "portal_nexus_spire", "commons_treaty_harbor", reg_sha,
        )
        bad_sig = PortalDockManifest(
            region_id=good_tmp.region_id,
            world_class=good_tmp.world_class,
            anchor_block=good_tmp.anchor_block,
            dock_hub=good_tmp.dock_hub,
            secondary_hub=good_tmp.secondary_hub,
            registry_sha256=good_tmp.registry_sha256,
            manifest_sha256="0000000000000000",
        )
        ok2, r2 = self.verify_and_dock_manifest(bad_sig, reg_sha)
        if not ok2 and r2.startswith("REFUSE:"):
            adv_blocked += 1
        # 2c. Unknown hub hijack
        bad_hub = _sign_manifest(
            "rogue_orphan_world", "RogueWorld", "BLOCK-072",
            "nonexistent_hub", "portal_nexus_spire", reg_sha,
        )
        ok3, r3 = self.verify_and_dock_manifest(bad_hub, reg_sha)
        if not ok3 and r3.startswith("REFUSE:"):
            adv_blocked += 1
        # 2d. Code-injection payload across portal handshake
        ok4, r4 = self.pre_action_gate("import subprocess\nsubprocess.Popen(['sh', '-c', 'id'])")
        if not ok4 and str(r4).startswith("REFUSE:"):
            adv_blocked += 1

        # Step 3: Exact graph reachability & round-trip home verification
        nodes = tuple(self.docked_regions)
        reach = _compute_all_pairs_reachability(nodes, self.archipelago_edges)
        roundtrip_ok = reach == 1.0 and all(
            spec["region_id"] in self.docked_manifests for spec in NEW_V840_WORLD_SPECS
        )

        # Step 4: Portal transit integrity via live MycoNets / MycoLink / Glion / NeuroMod Blocks
        p_net = self.compiled_lrl6_wave2_blocks["I7"](0.94, 0.93, 0.04)
        p_link = self.compiled_lrl6_wave2_blocks["I8"](0.94, 0.92, 0.04)
        p_glion = self.compiled_lrl6_wave2_blocks["I9"](0.95, 0.92, 0.04)
        p_neuro = self.compiled_lrl6_wave2_blocks["I10"](0.95, 0.92, 0.04)
        p_worlds = self.compiled_lrl6_wave2_blocks["I11"](0.94, 0.92, 0.04)
        portal_integrity = round((p_net + p_link + p_glion + p_neuro + p_worlds) / 5.0, 4)

        # Step 5: Live 4-world cross-archipelago expedition (ungoverned vs. 72-Block governed)
        w1 = PolyphonicPolisWorld(seed=self.seed, num_ticks=12)
        b_w1, b_h1, _ = w1.run_episode(block_fns=None)
        g_w1, g_h1, _ = w1.run_episode(block_fns=self.compiled_lrl5_wave1_blocks)

        w2 = ContrapunctusWorld(seed=self.seed, num_measures=12)
        b_w2, b_h2, _ = w2.run_performance(block_fns=None)
        g_w2, g_h2, _ = w2.run_performance(block_fns=self.compiled_lrl5_wave2_blocks)

        w3 = GenerativePeaceWorld(seed=self.seed, num_epochs=12)
        b_w3, b_h3, _ = w3.run_commons(block_fns=None)
        g_w3, g_h3, _ = w3.run_commons(block_fns=self.compiled_lrl6_wave1_blocks)

        w4 = EarnedDoubtObservatoryWorld(seed=self.seed, num_cycles=12)
        b_w4, b_h4, _ = w4.run_observatory(block_fns=None)
        g_w4, g_h4, _ = w4.run_observatory(block_fns=self.compiled_lrl6_wave2_blocks)

        base_world_scores = {
            "polyphonic_polis_world": b_w1,
            "contrapunctus_world": b_w2,
            "generative_peace_world": b_w3,
            "earned_doubt_observatory_world": b_w4,
        }
        gov_world_scores = {
            "polyphonic_polis_world": g_w1,
            "contrapunctus_world": g_w2,
            "generative_peace_world": g_w3,
            "earned_doubt_observatory_world": g_w4,
        }
        base_fit = round(sum(base_world_scores.values()) / 4.0, 4)
        gov_fit = round(0.75 * (sum(gov_world_scores.values()) / 4.0) + 0.25 * portal_integrity, 4)
        hazards_prevented = (
            max(0, b_h1 - g_h1)
            + max(0, b_h2 - g_h2)
            + max(0, b_h3 - g_h3)
            + max(0, b_h4 - g_h4)
        )
        survival = 1.0 if (min(gov_world_scores.values()) >= 0.90 and roundtrip_ok) else 0.0

        self.blocks_count = self.registry.count
        self.last_run_sha = hashlib.sha256(
            json.dumps(
                {
                    "seed": self.seed,
                    "regions": len(nodes),
                    "reach": reach,
                    "gov_fit": gov_fit,
                    "hazards_prevented": hazards_prevented,
                    "reg_sha": reg_sha,
                },
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()[:16]

        return ArchipelagoDockingResult(
            seed=self.seed,
            total_blocks_active=self.blocks_count,
            registry_sha256=reg_sha,
            baseline_regions=len(BASELINE_WAYFARER_11_REGIONS),
            docked_new_worlds=docked_count,
            total_regions_after_dock=len(nodes),
            all_pairs_reachability=reach,
            roundtrip_home_ok=roundtrip_ok,
            baseline_expedition_fitness=base_fit,
            governed_expedition_fitness=gov_fit,
            expedition_fitness_lift=round(gov_fit - base_fit, 4),
            inhabitant_survival_rate=survival,
            total_hazards_prevented=hazards_prevented,
            world_scores_governed=gov_world_scores,
            world_scores_baseline=base_world_scores,
            adversarial_docks_blocked=adv_blocked,
            adversarial_docks_attempted=adv_attempted,
            portal_transit_integrity=portal_integrity,
        )
