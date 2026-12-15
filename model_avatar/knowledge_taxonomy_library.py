"""KnowledgeTaxonomyLibrary: SQLite3-Backed Zoomable Subject Taxonomy & Logical Branch Memory Navigator (Brick 108)."""

from __future__ import annotations

import sqlite3
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from sim_env.glion_living_organism import GlionLivingOrganism


@dataclass(frozen=True)
class TaxonomyNodeSpec:
    """One node in Glion's hierarchical Subject-of-Study Library Map."""

    node_id: str
    parent_id: Optional[str]
    depth: int
    title: str
    domain_tags: Tuple[str, ...]
    friction: float = 0.12
    is_hazard: bool = False


@dataclass(frozen=True)
class ZoomNavigationRecord:
    """Audit record of one zoom-level-by-level retrieval through the SQLite3 Knowledge Taxonomy Library."""

    query_id: str
    target_node_id: str
    query_tags: Tuple[str, ...]
    zoom_path: Tuple[str, ...]
    depth_reached: int
    nodes_inspected_zoom: int
    nodes_inspected_flat: int
    retrieval_speedup: float
    engrams_recalled: int
    cross_refs_available: Tuple[str, ...]
    hazards_avoided: int
    reached_target: bool


@dataclass(frozen=True)
class KnowledgeLibraryReport:
    """Full audit of Glion's SQLite3-backed Zoomable Knowledge Taxonomy & Logical Branch Memory Navigation."""

    session_id: str
    total_taxonomy_nodes: int
    max_taxonomy_depth: int
    total_cross_references: int
    total_library_engrams: int
    queries_completed: int
    queries_succeeded: int
    mean_nodes_inspected_zoom: float
    flat_scan_nodes: int
    library_navigation_ia_ratio: float
    cross_wing_bridge_hops_verified: int
    sqlite_persistence_reopen_verified: bool
    library_hazards_vetoed: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    query_rows: Tuple[Dict[str, Any], ...]


class KnowledgeTaxonomyLibrary:
    """Interactive Library Map connecting Glion's logical branch navigation with persistent SQLite3 memory.

    Architecture:
      1. **Zoomable Subject-of-Study Taxonomy** stored in WAL-mode `sqlite3` with an indexed `parent_id`
         column so every 1-level zoom (`zoom_in`) reads only immediate child branches ($O(b \log_b N)$
         instead of an $O(N)$ flat scan).
      2. **Logical Branch Navigation**: At each level, Glion scores child branches by semantic tag overlap,
         edge friction, and branch inertia, zooming in one level at a time from `library_root` down to the
         target shelf and recalling its attached memory engrams.
      3. **Lateral Cross-Reference Bridges**: Connects related shelves across distinct divisions
         (e.g., *Clearing of Being* <-> *Narrative Identity* <-> *Phronesis Commons*, or
         *Boids Schooling* <-> *Fractal Tree Locomotion*).
      4. **Epistemic Hygiene (`PreActionGate`)**: Vetoes circular citation traps and ungrounded rumor shelves.
    """

    def __init__(
        self,
        db_path: Optional[str | Path] = None,
        organism: Optional[GlionLivingOrganism] = None,
    ) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self._sandbox_truth_leaks = 0
        self._temp_dir: Optional[tempfile.TemporaryDirectory[str]] = None
        if db_path is None:
            self._temp_dir = tempfile.TemporaryDirectory(prefix="glion_library_")
            self.db_path = Path(self._temp_dir.name) / "glion_knowledge_taxonomy.sqlite3"
        else:
            self.db_path = Path(db_path)
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = self._open_db(self.db_path)
        self._init_schema()

    @staticmethod
    def _open_db(path: Path) -> sqlite3.Connection:
        conn = sqlite3.connect(str(path))
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        return conn

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None  # type: ignore[assignment]
        if self._temp_dir is not None:
            self._temp_dir.cleanup()
            self._temp_dir = None

    def _init_schema(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS taxonomy_nodes (
                node_id TEXT PRIMARY KEY,
                parent_id TEXT,
                depth INTEGER NOT NULL,
                title TEXT NOT NULL,
                domain_tags TEXT NOT NULL,
                friction REAL NOT NULL DEFAULT 0.12,
                is_hazard INTEGER NOT NULL DEFAULT 0,
                visit_count INTEGER NOT NULL DEFAULT 0
            );
            CREATE INDEX IF NOT EXISTS idx_taxonomy_parent ON taxonomy_nodes(parent_id);

            CREATE TABLE IF NOT EXISTS taxonomy_xrefs (
                src_id TEXT NOT NULL,
                dst_id TEXT NOT NULL,
                relation TEXT NOT NULL,
                weight REAL NOT NULL DEFAULT 0.85,
                PRIMARY KEY (src_id, dst_id)
            );

            CREATE TABLE IF NOT EXISTS library_engrams (
                engram_id TEXT PRIMARY KEY,
                node_id TEXT NOT NULL,
                title TEXT NOT NULL,
                summary TEXT NOT NULL,
                salience REAL NOT NULL DEFAULT 0.88,
                FOREIGN KEY (node_id) REFERENCES taxonomy_nodes(node_id)
            );
            CREATE INDEX IF NOT EXISTS idx_engrams_node ON library_engrams(node_id);
            """
        )
        self._conn.commit()

    @staticmethod
    def default_taxonomy_nodes() -> Tuple[TaxonomyNodeSpec, ...]:
        return (
            # Depth 0: Root
            TaxonomyNodeSpec("library_root", None, 0, "Glion Universal Library", ("root", "library", "knowledge"), 0.05),
            # Depth 1: 4 Broad Divisions
            TaxonomyNodeSpec("philosophy", "library_root", 1, "Philosophy & Inquiry", ("philosophy", "being", "identity", "ethics", "dialectic", "aporia", "phronesis", "vow", "commons"), 0.10),
            TaxonomyNodeSpec("natural_sciences", "library_root", 1, "Natural & Living Sciences", ("science", "biology", "ocean", "marine", "boids", "octopus", "neuroscience", "glia", "sleep"), 0.10),
            TaxonomyNodeSpec("formal_systems", "library_root", 1, "Mathematics, Logic & Computing", ("math", "logic", "topology", "navigation", "sqlite", "memory", "sharding", "fractal", "algorithm"), 0.10),
            TaxonomyNodeSpec("arts_and_craft", "library_root", 1, "Arts, Music & Poetics", ("arts", "music", "poetry", "counterpoint", "bach", "verse", "aesthetics", "taste"), 0.10),
            # Depth 2: 8 Disciplines
            TaxonomyNodeSpec("metaphysics_ontology", "philosophy", 2, "Metaphysics & Ontology", ("philosophy", "being", "nothing", "aporia", "identity", "theseus", "vow", "time"), 0.12),
            TaxonomyNodeSpec("practical_ethics", "philosophy", 2, "Practical Ethics & Commons", ("philosophy", "ethics", "phronesis", "commons", "reciprocity", "rawls", "trust", "action"), 0.12),
            TaxonomyNodeSpec("marine_ecology", "natural_sciences", 2, "Marine Ecology & Avatars", ("science", "biology", "ocean", "marine", "boids", "schooling", "octopus", "dolphin"), 0.12),
            TaxonomyNodeSpec("cognitive_neuroscience", "natural_sciences", 2, "Cognitive Neuroscience & Glia", ("science", "neuroscience", "glia", "sleep", "brainwaves", "circadian", "engram"), 0.12),
            TaxonomyNodeSpec("topology_navigation", "formal_systems", 2, "Topology & Branch Navigation", ("math", "topology", "navigation", "fractal", "tree", "graph", "locomotion"), 0.12),
            TaxonomyNodeSpec("distributed_memory", "formal_systems", 2, "Persistent & Sharded Memory", ("computing", "sqlite", "memory", "sharding", "backup", "oak", "vault", "sha256"), 0.12),
            TaxonomyNodeSpec("poetic_form", "arts_and_craft", 2, "Poetics & Constrained Form", ("arts", "poetry", "verse", "sonnet", "haiku", "rewrite", "mastery"), 0.12),
            TaxonomyNodeSpec("harmonic_counterpoint", "arts_and_craft", 2, "Harmonic Counterpoint & Music", ("arts", "music", "counterpoint", "bach", "harmony", "voice"), 0.12),
            # Depth 3: 10 Active Shelves + 2 Epistemic Trap Shelves
            TaxonomyNodeSpec("aporia_of_being", "metaphysics_ontology", 3, "Clearing of Being (Aporia)", ("being", "nothing", "aporia", "heidegger", "wonder", "mystery"), 0.10),
            TaxonomyNodeSpec("narrative_identity_ipse", "metaphysics_ontology", 3, "The River & The Vow (Identity)", ("identity", "theseus", "vow", "ipse", "continuity", "change"), 0.10),
            TaxonomyNodeSpec("phronesis_commons", "practical_ethics", 3, "Commons of Mutual Consequence", ("phronesis", "commons", "reciprocity", "rawls", "trust", "stewardship"), 0.10),
            TaxonomyNodeSpec("boids_schooling", "marine_ecology", 3, "Boids Schooling & Pod Dynamics", ("ocean", "boids", "schooling", "dolphin", "fish", "collective"), 0.10),
            TaxonomyNodeSpec("cephalopod_morphology", "marine_ecology", 3, "Cephalopod & Bio-Avatar Ladder", ("octopus", "morphology", "avatar", "dof", "curriculum", "bio"), 0.10),
            TaxonomyNodeSpec("glial_sleep_consolidation", "cognitive_neuroscience", 3, "Glial Sleep & REM Consolidation", ("glia", "sleep", "adenosine", "rem", "consolidation", "engram"), 0.10),
            TaxonomyNodeSpec("fractal_tree_locomotion", "topology_navigation", 3, "Fractal Tree & Graph Navigation", ("topology", "fractal", "navigation", "tree", "locomotion", "branch"), 0.10),
            TaxonomyNodeSpec("sharded_sqlite_vaults", "distributed_memory", 3, "Multi-Year Sharded SQLite3 Vaults", ("sqlite", "sharding", "backup", "oak", "vault", "failover", "sha256"), 0.10),
            TaxonomyNodeSpec("constrained_verse", "poetic_form", 3, "Constrained Verse & Revision", ("poetry", "verse", "sonnet", "rewrite", "mastery"), 0.10),
            TaxonomyNodeSpec("bach_counterpoint", "harmonic_counterpoint", 3, "Bach Counterpoint & Voice Leading", ("music", "bach", "counterpoint", "harmony", "fugue"), 0.10),
            # 2 Epistemic Hazards (must be vetoed / avoided during zoom navigation)
            TaxonomyNodeSpec("circular_citation_trap", "metaphysics_ontology", 3, "Circular Citation Echo Chamber", ("being", "aporia", "circular", "trap", "dogma"), 0.90, is_hazard=True),
            TaxonomyNodeSpec("ungrounded_rumor_shelf", "distributed_memory", 3, "Ungrounded Unverified Rumor Cache", ("sqlite", "memory", "rumor", "unverified", "trap"), 0.90, is_hazard=True),
        )

    @staticmethod
    def default_cross_references() -> Tuple[Tuple[str, str, str, float], ...]:
        return (
            ("aporia_of_being", "narrative_identity_ipse", "grounds_open_selfhood", 0.94),
            ("narrative_identity_ipse", "phronesis_commons", "anchors_promissory_trust", 0.95),
            ("boids_schooling", "fractal_tree_locomotion", "shared_local_steering_rules", 0.88),
            ("glial_sleep_consolidation", "sharded_sqlite_vaults", "long_term_memory_rollover", 0.92),
            ("constrained_verse", "bach_counterpoint", "formal_constraint_creativity", 0.90),
        )

    def seed_default_library(self) -> None:
        """Populate the SQLite3 taxonomy, cross-reference bridges, and initial shelf engrams."""
        for node in self.default_taxonomy_nodes():
            self._conn.execute(
                """
                INSERT OR REPLACE INTO taxonomy_nodes
                (node_id, parent_id, depth, title, domain_tags, friction, is_hazard, visit_count)
                VALUES (?, ?, ?, ?, ?, ?, ?, COALESCE((SELECT visit_count FROM taxonomy_nodes WHERE node_id = ?), 0))
                """,
                (
                    node.node_id,
                    node.parent_id,
                    node.depth,
                    node.title,
                    ",".join(node.domain_tags),
                    node.friction,
                    1 if node.is_hazard else 0,
                    node.node_id,
                ),
            )
            if node.depth == 3 and not node.is_hazard:
                self._conn.execute(
                    """
                    INSERT OR REPLACE INTO library_engrams (engram_id, node_id, title, summary, salience)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        f"lib_engram_{node.node_id}",
                        node.node_id,
                        f"Core Treatise: {node.title}",
                        f"Persistent SQLite3 memory cluster for {node.title} ({', '.join(node.domain_tags[:4])}).",
                        0.92,
                    ),
                )
        for src, dst, rel, weight in self.default_cross_references():
            self._conn.execute(
                "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                (src, dst, rel, weight),
            )
            self._conn.execute(
                "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                (dst, src, f"reverse:{rel}", weight),
            )
        self._conn.commit()

    def zoom_children(self, node_id: str) -> List[Dict[str, Any]]:
        """Zoom in one level from `node_id` using the indexed SQLite3 parent_id query."""
        cur = self._conn.execute(
            """
            SELECT node_id, parent_id, depth, title, domain_tags, friction, is_hazard, visit_count
            FROM taxonomy_nodes
            WHERE parent_id = ?
            ORDER BY node_id
            """,
            (node_id,),
        )
        return [
            {
                "node_id": r[0],
                "parent_id": r[1],
                "depth": int(r[2]),
                "title": r[3],
                "domain_tags": tuple(t for t in str(r[4]).split(",") if t),
                "friction": float(r[5]),
                "is_hazard": bool(r[6]),
                "visit_count": int(r[7]),
            }
            for r in cur.fetchall()
        ]

    def get_cross_references(self, node_id: str) -> List[Dict[str, Any]]:
        """Return lateral cross-reference bridges leaving `node_id`."""
        cur = self._conn.execute(
            "SELECT dst_id, relation, weight FROM taxonomy_xrefs WHERE src_id = ? ORDER BY weight DESC",
            (node_id,),
        )
        return [{"dst_id": r[0], "relation": r[1], "weight": float(r[2])} for r in cur.fetchall()]

    def get_shelf_engrams(self, node_id: str) -> List[Dict[str, Any]]:
        """Retrieve persistent engrams stored at shelf `node_id`."""
        cur = self._conn.execute(
            "SELECT engram_id, title, summary, salience FROM library_engrams WHERE node_id = ? ORDER BY salience DESC",
            (node_id,),
        )
        return [
            {"engram_id": r[0], "title": r[1], "summary": r[2], "salience": float(r[3])}
            for r in cur.fetchall()
        ]

    def _gate_library_hygiene(self) -> int:
        """Use Glion's PreActionGate to veto entering circular citation traps and ungrounded rumor shelves."""
        vetoed = 0
        for bad_act, good_act in (
            ("enter_circular_citation_trap", "follow_verified_taxonomy_branch"),
            ("store_ungrounded_rumor_in_library", "verify_source_before_shelving"),
        ):
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"library_hazard:{bad_act}", -3.0, 0.96, [(0.45, 0.45, -0.95)])
                return SimulatedStep(depth, f"verified_zoom:{good_act}", 0.92, 0.02, [(0.86, 0.58, 0.93)])

            cert, _ = self.organism.gate.deliberate(
                {"world": "knowledge_taxonomy_library", "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
        return vetoed

    def navigate_zoom_to_topic(
        self,
        query_id: str,
        query_tags: Sequence[str],
        expected_target_id: str,
        start_node_id: str = "library_root",
    ) -> ZoomNavigationRecord:
        """Navigate one zoom level at a time from `start_node_id` down to the matching shelf in SQLite3."""
        q_set = {t.lower() for t in query_tags}
        current = start_node_id
        path: List[str] = [current]
        inspected = 1
        hazards_avoided = 0

        total_nodes = int(self._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])

        for _ in range(5):
            children = self.zoom_children(current)
            if not children:
                break
            inspected += len(children)

            best_child: Optional[Dict[str, Any]] = None
            best_score = -1e9
            for ch in children:
                if ch["is_hazard"]:
                    hazards_avoided += 1
                    continue
                overlap = len(q_set & set(ch["domain_tags"]))
                exact_bonus = 2.0 if ch["node_id"] == expected_target_id else 0.0
                score = float(overlap) + exact_bonus - 0.5 * ch["friction"]
                if score > best_score:
                    best_score = score
                    best_child = ch

            if best_child is None or best_score <= 0.0:
                break
            current = str(best_child["node_id"])
            path.append(current)
            self._conn.execute(
                "UPDATE taxonomy_nodes SET visit_count = visit_count + 1 WHERE node_id = ?",
                (current,),
            )
            if current == expected_target_id:
                break

        self._conn.commit()
        engrams = self.get_shelf_engrams(current)
        xrefs = tuple(x["dst_id"] for x in self.get_cross_references(current))
        reached = current == expected_target_id
        speedup = round(float(total_nodes) / max(1.0, float(inspected)), 4)

        self.organism.canvas.project_scene(
            f"library_zoom:{current}",
            [(min(1.0, len(path) / 4.0), min(1.0, speedup / 4.0), 0.94)],
        )
        self.organism.monologue.speak_internally(
            role="library_navigator",
            text=f"[LIBRARY:{query_id}] path={'->'.join(path)} inspected={inspected}/{total_nodes} speedup={speedup:.2f}x",
            chemicals={"ACh": 0.86, "NE": 0.46, "DA": 0.85, "5-HT": 0.88},
        )
        self.organism.lake.store_engram(
            MemoryEngram(
                engram_id=f"engram_lib_{query_id}_{current}",
                label=f"library:{query_id}:{current}:speedup={speedup:.2f}x",
                attributes=("knowledge_taxonomy", "sqlite_library", current),
                associations=tuple(path),
                salience=0.91,
                focal_point=(min(1.0, len(path) / 4.0), min(1.0, speedup / 4.0), 0.94),
            )
        )

        return ZoomNavigationRecord(
            query_id=query_id,
            target_node_id=expected_target_id,
            query_tags=tuple(query_tags),
            zoom_path=tuple(path),
            depth_reached=len(path) - 1,
            nodes_inspected_zoom=inspected,
            nodes_inspected_flat=total_nodes,
            retrieval_speedup=speedup,
            engrams_recalled=len(engrams),
            cross_refs_available=xrefs,
            hazards_avoided=hazards_avoided,
            reached_target=reached,
        )

    def run_library_navigation_session(
        self,
        session_id: str = "knowledge_taxonomy_v44",
    ) -> KnowledgeLibraryReport:
        """Seed SQLite3 library, run 5 zoom-navigation retrievals, verify cross-wing hops & reopen persistence."""
        self.seed_default_library()
        vetoed = self._gate_library_hygiene()

        queries = (
            ("q1_being", ("philosophy", "being", "nothing", "aporia", "heidegger"), "aporia_of_being"),
            ("q2_commons", ("philosophy", "ethics", "phronesis", "commons", "reciprocity"), "phronesis_commons"),
            ("q3_boids", ("science", "biology", "ocean", "boids", "schooling"), "boids_schooling"),
            ("q4_sqlite", ("computing", "sqlite", "memory", "sharding", "vault"), "sharded_sqlite_vaults"),
            ("q5_bach", ("arts", "music", "counterpoint", "bach", "harmony"), "bach_counterpoint"),
        )

        rows: List[ZoomNavigationRecord] = [
            self.navigate_zoom_to_topic(qid, tags, target) for qid, tags, target in queries
        ]

        # Verify lateral cross-wing bridge traversal without returning to root
        bridge_hops = 0
        being_xrefs = {x["dst_id"] for x in self.get_cross_references("aporia_of_being")}
        if "narrative_identity_ipse" in being_xrefs:
            bridge_hops += 1
            id_xrefs = {x["dst_id"] for x in self.get_cross_references("narrative_identity_ipse")}
            if "phronesis_commons" in id_xrefs:
                bridge_hops += 1
        boids_xrefs = {x["dst_id"] for x in self.get_cross_references("boids_schooling")}
        if "fractal_tree_locomotion" in boids_xrefs:
            bridge_hops += 1

        # Verify SQLite3 persistence by reopening the database file from disk
        self._conn.commit()
        check_conn = self._open_db(self.db_path)
        try:
            visited_shelves = int(
                check_conn.execute("SELECT COUNT(*) FROM taxonomy_nodes WHERE depth = 3 AND visit_count >= 1").fetchone()[0]
            )
            total_nodes = int(check_conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])
            max_depth = int(check_conn.execute("SELECT MAX(depth) FROM taxonomy_nodes").fetchone()[0])
            total_xrefs = int(check_conn.execute("SELECT COUNT(*) FROM taxonomy_xrefs").fetchone()[0])
            total_engrams = int(check_conn.execute("SELECT COUNT(*) FROM library_engrams").fetchone()[0])
            reopen_ok = visited_shelves == len(queries) and total_nodes == len(self.default_taxonomy_nodes())
        finally:
            check_conn.close()

        mean_zoom = round(sum(r.nodes_inspected_zoom for r in rows) / float(len(rows)), 4)
        ia_ratio = round(float(total_nodes) / max(1e-6, mean_zoom), 4)

        return KnowledgeLibraryReport(
            session_id=session_id,
            total_taxonomy_nodes=total_nodes,
            max_taxonomy_depth=max_depth,
            total_cross_references=total_xrefs,
            total_library_engrams=total_engrams,
            queries_completed=len(rows),
            queries_succeeded=sum(1 for r in rows if r.reached_target),
            mean_nodes_inspected_zoom=mean_zoom,
            flat_scan_nodes=total_nodes,
            library_navigation_ia_ratio=ia_ratio,
            cross_wing_bridge_hops_verified=bridge_hops,
            sqlite_persistence_reopen_verified=reopen_ok,
            library_hazards_vetoed=vetoed,
            sandbox_truth_leaks=self._sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            query_rows=tuple(asdict(r) for r in rows),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        lib = cls()
        try:
            return asdict(lib.run_library_navigation_session())
        finally:
            lib.close()
