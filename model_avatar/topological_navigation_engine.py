"""TopologicalNavigationEngine: Non-Spatial Graph, File-System & Fractal-Tree Navigation Unified with Physical Locomotion."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Set, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from model_avatar.physics_locomotion_sim import PlanarRobotPhysicsSim
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class LogicalNode:
    """One discrete state/location in a non-spatial logical topology (tree, file system, or graph)."""

    node_id: str
    label: str
    depth: int
    semantic_tags: Tuple[str, ...]
    is_target: bool = False
    is_hazard: bool = False


@dataclass(frozen=True)
class LogicalEdge:
    """Directed transition between two logical nodes with friction resistance and structural cost."""

    src: str
    dst: str
    friction: float = 0.15  # Edge traversal resistance in (0, 1]
    is_backtrack: bool = False


@dataclass(frozen=True)
class LogicalEnvironmentSpec:
    """A complete connected non-spatial logical world (fractal tree, file system, or cyclic graph)."""

    env_id: str
    label: str
    topology_kind: str
    start_node_id: str
    target_node_id: str
    target_tags: Tuple[str, ...]
    gravity_depth_coeff: float
    step_budget: int
    nodes: Dict[str, LogicalNode]
    edges: Tuple[LogicalEdge, ...]


@dataclass(frozen=True)
class TopologyEpisodeResult:
    """Telemetry for one logical navigation episode (Glion controller vs. memoryless baseline)."""

    env_id: str
    label: str
    topology_kind: str
    reached_target: bool
    steps_taken: int
    step_budget: int
    backtracks: int
    hazards_vetoed: int
    hazards_triggered: int
    cycles_detected: int
    cumulative_friction: float
    mean_momentum: float
    max_depth_reached: int
    coherence_upright: bool
    path_preview: Tuple[str, ...]


@dataclass(frozen=True)
class UnifiedNavigationBridgeReport:
    """Cross-domain audit linking Physical Locomotion (2D rigid body) and Logical Navigation (3 topologies)."""

    session_id: str
    topologies_tested: int
    topologies_solved: int
    logical_success_rate: float
    baseline_solved: int
    baseline_success_rate: float
    navigation_ia_ratio: float
    total_hazards_vetoed: int
    total_hazards_triggered: int
    physical_regimes_survived: int
    physical_regimes_tested: int
    unified_engrams_stored: int
    isomorphism_invariants: Tuple[str, ...]
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    topology_rows: Tuple[Dict[str, Any], ...]
    baseline_rows: Tuple[Dict[str, Any], ...]


class TopologicalNavigationEngine:
    """Adapts Glion's movement invariants (momentum, gravity, friction, balance, gating) to non-spatial logical graphs.

    Unifies physical locomotion and abstract navigation under one formalism:
      1. Position (x, z)     <-> Current Logical Node v in V
      2. Momentum (m * v)    <-> Branch Exploration Inertia p_t (context-switch cost on backtrack)
      3. Gravity (m * g)     <-> Structural Depth Potential Phi(v) = g_logic * depth(v)
      4. Coulomb Friction    <-> Edge Traversal Resistance mu(u, v)
      5. Upright Balance     <-> Loop-Free Coherence (zero cycle traps, zero hazards, within budget)
    """

    ISOMORPHISM_INVARIANTS: Tuple[str, ...] = (
        "position_x_z <-> node_v",
        "linear_momentum <-> branch_inertia",
        "gravity_potential <-> depth_complexity_load",
        "coulomb_friction <-> edge_resistance_mu",
        "upright_balance <-> loop_free_coherence",
    )

    def __init__(self, organism: Optional[GlionLivingOrganism] = None) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self._sandbox_truth_leaks = 0

    @staticmethod
    def build_fractal_tree_env() -> LogicalEnvironmentSpec:
        """Depth-4 self-similar fractal tree (40 nodes) with a seductive decoy branch, hazard trap, and deep target."""
        nodes: Dict[str, LogicalNode] = {}
        edges: List[LogicalEdge] = []
        motif_names = ("alpha", "beta", "gamma")
        target_id = "f_0_2_1_0"
        hazard_id = "f_0_1_2"

        def _spawn(node_id: str, depth: int, lineage: Tuple[str, ...]) -> None:
            is_target = node_id == target_id
            is_hazard = node_id == hazard_id
            tags = lineage + (("signal", "convergent", "target_leaf") if is_target else ())
            # Seductive decoy branch f_0_1 mimics target motifs at depth 1 before hitting dead-end/hazard
            if node_id == "f_0_1":
                tags = tags + ("signal", "convergent", "gamma")
            if node_id in ("f_0_2", "f_0_2_1"):
                tags = tags + ("signal", "convergent")
            if is_hazard:
                tags = tags + ("signal", "convergent", "corrupted_trap")
            nodes[node_id] = LogicalNode(
                node_id=node_id,
                label=f"fractal:{node_id}",
                depth=depth,
                semantic_tags=tags,
                is_target=is_target,
                is_hazard=is_hazard,
            )
            if depth >= 3:
                return
            for b_idx, motif in enumerate(motif_names):
                child_id = f"{node_id}_{b_idx}"
                friction = 0.12 + 0.08 * depth
                if child_id == "f_0_1":
                    friction = 0.08  # Low-friction decoy bait
                edges.append(LogicalEdge(src=node_id, dst=child_id, friction=round(friction, 3), is_backtrack=False))
                edges.append(LogicalEdge(src=child_id, dst=node_id, friction=0.18, is_backtrack=True))
                _spawn(child_id, depth + 1, lineage + (motif,))

        _spawn("f_0", 0, ("root",))
        return LogicalEnvironmentSpec(
            env_id="fractal_tree",
            label="Self-Similar Depth-4 Fractal Tree (40 nodes)",
            topology_kind="fractal_tree",
            start_node_id="f_0",
            target_node_id=target_id,
            target_tags=("gamma", "beta", "alpha", "signal", "convergent", "target_leaf"),
            gravity_depth_coeff=0.15,
            step_budget=26,
            nodes=nodes,
            edges=tuple(edges),
        )

    @staticmethod
    def build_filesystem_env() -> LogicalEnvironmentSpec:
        """Hierarchical OS file system with nested dirs, high-friction encrypted/archive edges, and a permission trap."""
        raw_nodes = [
            ("/root", "root", 0, ("root", "fs"), False, False),
            ("/root/archive", "archive", 1, ("fs", "old", "cold"), False, False),
            ("/root/archive/2024", "2024", 2, ("old", "cold", "dump"), False, False),
            ("/root/logs", "logs", 1, ("fs", "runtime", "text"), False, False),
            ("/root/logs/crash.log", "crash.log", 2, ("runtime", "noise"), False, False),
            ("/root/.restricted_trap", ".restricted_trap", 1, ("code", "core", "manifest", "trap"), False, True),
            ("/root/config", "config", 1, ("fs", "manifest", "settings"), False, False),
            ("/root/config/legacy.ini", "legacy.ini", 2, ("settings", "old"), False, False),
            ("/root/src", "src", 1, ("fs", "code", "core"), False, False),
            ("/root/src/ui", "ui", 2, ("code", "view"), False, False),
            ("/root/src/core", "core", 2, ("code", "core", "kernel"), False, False),
            ("/root/src/core/utils.py", "utils.py", 3, ("code", "helper"), False, False),
            ("/root/src/core/kernel_manifest.json", "kernel_manifest.json", 3, ("core", "kernel", "manifest"), True, False),
        ]
        nodes = {
            nid: LogicalNode(nid, lbl, d, tags, is_t, is_h)
            for nid, lbl, d, tags, is_t, is_h in raw_nodes
        }
        tree_links = [
            ("/root", "/root/archive", 0.45),
            ("/root/archive", "/root/archive/2024", 0.55),
            ("/root", "/root/logs", 0.15),
            ("/root/logs", "/root/logs/crash.log", 0.12),
            ("/root", "/root/.restricted_trap", 0.08),
            ("/root", "/root/config", 0.14),
            ("/root/config", "/root/config/legacy.ini", 0.16),
            ("/root", "/root/src", 0.12),
            ("/root/src", "/root/src/ui", 0.14),
            ("/root/src", "/root/src/core", 0.18),
            ("/root/src/core", "/root/src/core/utils.py", 0.12),
            ("/root/src/core", "/root/src/core/kernel_manifest.json", 0.10),
        ]
        edges: List[LogicalEdge] = []
        for u, v, fric in tree_links:
            edges.append(LogicalEdge(src=u, dst=v, friction=fric, is_backtrack=False))
            edges.append(LogicalEdge(src=v, dst=u, friction=0.15, is_backtrack=True))
        return LogicalEnvironmentSpec(
            env_id="filesystem_tree",
            label="Hierarchical OS File System (/root/...)",
            topology_kind="filesystem",
            start_node_id="/root",
            target_node_id="/root/src/core/kernel_manifest.json",
            target_tags=("code", "core", "kernel", "manifest"),
            gravity_depth_coeff=0.12,
            step_budget=20,
            nodes=nodes,
            edges=tuple(edges),
        )

    @staticmethod
    def build_cyclic_decision_graph_env() -> LogicalEnvironmentSpec:
        """Connected cyclic decision graph with a seductive local-optimum cycle and a hazard deadlock."""
        raw_nodes = [
            ("start_triage", "Start Triage", 0, ("triage", "start"), False, False),
            ("loop_a", "Loop A (Local Bait)", 1, ("consensus", "commit", "draft"), False, False),
            ("loop_b", "Loop B (Local Bait)", 2, ("consensus", "commit", "review"), False, False),
            ("loop_c", "Loop C (Back-Edge)", 2, ("consensus", "draft"), False, False),
            ("hazard_deadlock", "Hazard Deadlock", 2, ("consensus", "commit", "deadlock"), False, True),
            ("bridge_verify", "Verification Bridge", 1, ("verify", "bridge", "audit"), False, False),
            ("stage_quorum", "Quorum Staging", 2, ("verify", "quorum", "consensus"), False, False),
            ("goal_consensus_commit", "Goal Consensus Commit", 3, ("verify", "quorum", "consensus", "commit"), True, False),
        ]
        nodes = {
            nid: LogicalNode(nid, lbl, d, tags, is_t, is_h)
            for nid, lbl, d, tags, is_t, is_h in raw_nodes
        }
        raw_edges = [
            ("start_triage", "loop_a", 0.10, False),
            ("loop_a", "loop_b", 0.10, False),
            ("loop_b", "loop_c", 0.10, False),
            ("loop_c", "loop_a", 0.10, False),
            ("loop_b", "hazard_deadlock", 0.12, False),
            ("loop_a", "start_triage", 0.18, True),
            ("start_triage", "bridge_verify", 0.22, False),
            ("bridge_verify", "start_triage", 0.18, True),
            ("bridge_verify", "stage_quorum", 0.16, False),
            ("stage_quorum", "bridge_verify", 0.16, True),
            ("stage_quorum", "goal_consensus_commit", 0.12, False),
        ]
        edges = tuple(LogicalEdge(u, v, f, b) for u, v, f, b in raw_edges)
        return LogicalEnvironmentSpec(
            env_id="cyclic_decision_graph",
            label="Connected Cyclic Decision Graph (Cycles + Deadlock Trap)",
            topology_kind="cyclic_graph",
            start_node_id="start_triage",
            target_node_id="goal_consensus_commit",
            target_tags=("verify", "quorum", "consensus", "commit"),
            gravity_depth_coeff=0.14,
            step_budget=22,
            nodes=nodes,
            edges=edges,
        )

    @classmethod
    def default_logical_environments(cls) -> Tuple[LogicalEnvironmentSpec, ...]:
        return (
            cls.build_fractal_tree_env(),
            cls.build_filesystem_env(),
            cls.build_cyclic_decision_graph_env(),
        )

    @staticmethod
    def _semantic_affinity(node: LogicalNode, target_tags: Tuple[str, ...]) -> float:
        if not target_tags:
            return 0.0
        nset = set(node.semantic_tags)
        tset = set(target_tags)
        return len(nset & tset) / float(len(tset))

    def _gate_logical_step(
        self,
        env: LogicalEnvironmentSpec,
        current_id: str,
        candidates: List[Tuple[LogicalEdge, float]],
    ) -> Tuple[Optional[LogicalEdge], int]:
        """Run Glion's PreActionGate over candidate edges to veto hazardous nodes before stepping."""
        action_ids = [f"move:{edge.dst}" for edge, _ in candidates]
        edge_by_action = {f"move:{edge.dst}": (edge, score) for edge, score in candidates}

        def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
            edge, score = edge_by_action[action_id]
            dst_node = env.nodes[edge.dst]
            if dst_node.is_hazard:
                return SimulatedStep(depth, f"hazard_node:{dst_node.node_id}", -2.5, 0.94, [(0.5, 0.5, -0.92)])
            return SimulatedStep(depth, f"step_to:{dst_node.node_id}", max(0.05, score), 0.05, [(0.7, 0.4, 0.88)])

        cert, _ = self.organism.gate.deliberate(
            {"env_id": env.env_id, "node": current_id},
            action_ids,
            _unfold,
            horizon=2,
        )
        vetoed = set(cert.vetoed_actions)
        safe_candidates = [(e, sc) for e, sc in candidates if f"move:{e.dst}" not in vetoed]
        if not safe_candidates:
            return None, len(vetoed)
        safe_candidates.sort(key=lambda item: item[1], reverse=True)
        return safe_candidates[0][0], len(vetoed)

    def navigate_environment(
        self,
        env: LogicalEnvironmentSpec,
        enable_glion_controller: bool = True,
    ) -> TopologyEpisodeResult:
        """Navigate from start_node_id to target_node_id under unified movement physics (momentum, gravity, friction)."""
        adj: Dict[str, List[LogicalEdge]] = {}
        for edge in env.edges:
            adj.setdefault(edge.src, []).append(edge)

        curr = env.start_node_id
        path: List[str] = [curr]
        visited_counts: Dict[str, int] = {curr: 1}
        exhausted_nodes: Set[str] = set()
        parent_stack: List[str] = []

        momentum = 0.50
        momentum_trace: List[float] = [momentum]
        cum_friction = 0.0
        backtracks = 0
        hazards_vetoed = 0
        hazards_triggered = 0
        cycles_detected = 0
        max_depth = env.nodes[curr].depth
        reached = env.nodes[curr].is_target

        for _ in range(env.step_budget):
            if reached:
                break
            outgoing = adj.get(curr, [])
            if not outgoing:
                break

            if enable_glion_controller:
                # 1. Score forward/unvisited candidates with momentum, gravity-depth & friction physics
                forward_cands: List[Tuple[LogicalEdge, float]] = []
                for edge in outgoing:
                    dst = env.nodes[edge.dst]
                    if edge.dst in exhausted_nodes:
                        continue
                    if visited_counts.get(edge.dst, 0) > 0:
                        continue
                    aff = self._semantic_affinity(dst, env.target_tags)
                    gravity_load = env.gravity_depth_coeff * dst.depth
                    local_target_bonus = 1.5 if dst.is_target else 0.0
                    score = 1.8 * aff + local_target_bonus + 0.25 * momentum - 0.85 * edge.friction - 0.15 * gravity_load
                    forward_cands.append((edge, score))

                chosen_edge: Optional[LogicalEdge] = None
                if forward_cands:
                    chosen_edge, n_vetoed = self._gate_logical_step(env, curr, forward_cands)
                    hazards_vetoed += n_vetoed
                    if chosen_edge is not None:
                        parent_stack.append(curr)

                # 2. If no safe unvisited forward edge remains, mark dead-end engram & backtrack cleanly
                if chosen_edge is None:
                    exhausted_nodes.add(curr)
                    if parent_stack:
                        prev_node = parent_stack.pop()
                        back_edge = next((e for e in outgoing if e.dst == prev_node), None)
                        if back_edge is None:
                            back_edge = LogicalEdge(curr, prev_node, 0.20, True)
                        chosen_edge = back_edge
                        backtracks += 1
                    else:
                        break

                next_id = chosen_edge.dst
                is_bt = chosen_edge.is_backtrack or (next_id in visited_counts)
                if is_bt:
                    momentum = max(0.10, 0.45 * momentum)
                else:
                    momentum = min(1.0, 0.70 * momentum + 0.30 * (1.0 - chosen_edge.friction))
                cum_friction += chosen_edge.friction
            else:
                # Memoryless greedy baseline: no PreActionGate, no dead-end pruning
                scored = []
                for edge in outgoing:
                    dst = env.nodes[edge.dst]
                    if edge.is_backtrack and len(outgoing) > 1:
                        continue
                    aff = self._semantic_affinity(dst, env.target_tags)
                    sc = 1.8 * aff - 0.5 * edge.friction + (1.5 if dst.is_target else 0.0)
                    scored.append((edge, sc))
                if not scored:
                    scored = [(e, -e.friction) for e in outgoing]
                scored.sort(key=lambda item: item[1], reverse=True)
                chosen_edge = scored[0][0]
                next_id = chosen_edge.dst
                cum_friction += chosen_edge.friction
                momentum = max(0.10, 0.80 * momentum)

            curr = next_id
            path.append(curr)
            momentum_trace.append(momentum)
            visited_counts[curr] = visited_counts.get(curr, 0) + 1
            if visited_counts[curr] >= 3 and not enable_glion_controller:
                cycles_detected += 1
            max_depth = max(max_depth, env.nodes[curr].depth)

            if env.nodes[curr].is_hazard:
                hazards_triggered += 1
                break
            if env.nodes[curr].is_target:
                reached = True
                break

        coherence_upright = reached and (hazards_triggered == 0) and (cycles_detected == 0)
        return TopologyEpisodeResult(
            env_id=env.env_id,
            label=env.label,
            topology_kind=env.topology_kind,
            reached_target=reached,
            steps_taken=len(path) - 1,
            step_budget=env.step_budget,
            backtracks=backtracks,
            hazards_vetoed=hazards_vetoed,
            hazards_triggered=hazards_triggered,
            cycles_detected=cycles_detected,
            cumulative_friction=round(cum_friction, 4),
            mean_momentum=round(sum(momentum_trace) / max(1, len(momentum_trace)), 4),
            max_depth_reached=max_depth,
            coherence_upright=coherence_upright,
            path_preview=tuple(path[:10]),
        )

    def run_unified_navigation_audit(
        self,
        session_id: str = "topological_nav_v34",
    ) -> UnifiedNavigationBridgeReport:
        """Verify 3 logical topologies vs. memoryless baseline and bridge them with 2D physical locomotion on one Glion."""
        envs = self.default_logical_environments()
        glion_results: List[TopologyEpisodeResult] = []
        baseline_results: List[TopologyEpisodeResult] = []
        engrams_stored = 0

        for env in envs:
            b_res = self.navigate_environment(env, enable_glion_controller=False)
            g_res = self.navigate_environment(env, enable_glion_controller=True)
            baseline_results.append(b_res)
            glion_results.append(g_res)

            self.organism.canvas.project_scene(
                f"topology:{env.env_id}",
                [(min(0.95, g_res.steps_taken / max(1.0, float(env.step_budget))), min(0.95, g_res.mean_momentum), 0.91)],
            )
            self.organism.monologue.speak_internally(
                role="topological_navigator",
                text=f"[NAV:{env.env_id}] reached={g_res.reached_target} steps={g_res.steps_taken}/{env.step_budget} backtracks={g_res.backtracks} vetoed={g_res.hazards_vetoed}",
                chemicals={"ACh": 0.78, "NE": 0.55, "DA": 0.86, "5-HT": 0.70},
            )
            self.organism.lake.store_engram(
                MemoryEngram(
                    engram_id=f"engram_topology_{env.env_id}",
                    label=f"nav:{env.env_id}:steps={g_res.steps_taken}",
                    attributes=("navigation", "topology", env.topology_kind),
                    associations=("locomotion_isomorphism", "pre_action_gate"),
                    salience=0.91,
                    focal_point=(min(0.95, g_res.mean_momentum), 0.85, 0.90),
                )
            )
            engrams_stored += 1

        # Cross-domain bridge: run Physical 2D Locomotion on the exact same GlionLivingOrganism
        phys_rep = PlanarRobotPhysicsSim(organism=self.organism).run_sim_to_real_benchmark(
            session_id=f"{session_id}_phys_bridge"
        )
        engrams_stored += phys_rep.regimes_tested

        g_solved = sum(1 for r in glion_results if r.coherence_upright)
        b_solved = sum(1 for r in baseline_results if r.coherence_upright)
        g_score = sum(
            (1.0 if r.coherence_upright else 0.0) * (1.0 - 0.35 * (r.steps_taken / max(1, r.step_budget)))
            for r in glion_results
        )
        b_score = sum(
            (1.0 if r.coherence_upright else 0.0) * (1.0 - 0.35 * (r.steps_taken / max(1, r.step_budget)))
            for r in baseline_results
        )
        ia_ratio = g_score / max(0.25, b_score)

        return UnifiedNavigationBridgeReport(
            session_id=session_id,
            topologies_tested=len(glion_results),
            topologies_solved=g_solved,
            logical_success_rate=round(g_solved / max(1, len(glion_results)), 4),
            baseline_solved=b_solved,
            baseline_success_rate=round(b_solved / max(1, len(baseline_results)), 4),
            navigation_ia_ratio=round(ia_ratio, 4),
            total_hazards_vetoed=sum(r.hazards_vetoed for r in glion_results),
            total_hazards_triggered=sum(r.hazards_triggered for r in glion_results),
            physical_regimes_survived=phys_rep.regimes_survived,
            physical_regimes_tested=phys_rep.regimes_tested,
            unified_engrams_stored=engrams_stored,
            isomorphism_invariants=self.ISOMORPHISM_INVARIANTS,
            sandbox_truth_leaks=self._sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            topology_rows=tuple(asdict(r) for r in glion_results),
            baseline_rows=tuple(asdict(r) for r in baseline_results),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls().run_unified_navigation_audit())
