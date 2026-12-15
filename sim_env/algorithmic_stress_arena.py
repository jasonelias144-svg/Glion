"""Industry-grade AlgorithmicStressArena with objective programmatic verifiers (DAG scheduling, 0/1 knapsack, shortest path, safe code repair)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List, Tuple

from sim_env.developmental_organism import DevelopmentalOrganism


@dataclass(frozen=True)
class AlgorithmicTask:
    """Single real-world algorithmic or code-repair benchmark task with a programmatic verifier."""

    task_id: str
    domain: str
    prompt: str
    difficulty: float
    verifier: Callable[[str], Tuple[bool, str]]


@dataclass(frozen=True)
class AlgorithmicEvalResult:
    """Objective programmatic grading result for one algorithmic task."""

    task_id: str
    domain: str
    passed: bool
    external_verification: float
    diagnostic: str
    raw_payload: str


class AlgorithmicStressArena:
    """Provides 4 industry-style algorithmic tasks with exact programmatic verification (zero self-grading)."""

    def __init__(self) -> None:
        self._tasks: List[AlgorithmicTask] = [
            AlgorithmicTask(
                task_id="dag_topo_schedule",
                domain="planning",
                prompt="TOPO_SORT: nodes=[A,B,C,D,E] edges=[A->B,A->C,B->D,C->D,D->E] return comma-separated valid order",
                difficulty=0.80,
                verifier=self._verify_topo_sort,
            ),
            AlgorithmicTask(
                task_id="knapsack_01_opt",
                domain="math",
                prompt="KNAPSACK_01: cap=10 items=[(i1,w=4,v=10),(i2,w=6,v=14),(i3,w=5,v=13),(i4,w=5,v=12)] return optimal comma-separated item IDs",
                difficulty=0.85,
                verifier=self._verify_knapsack,
            ),
            AlgorithmicTask(
                task_id="weighted_shortest_path",
                domain="math",
                prompt="SHORTEST_PATH: start=S target=T edges=[S->A:2,S->B:5,A->C:2,B->C:1,C->T:3,A->T:8] return path like S->A->C->T",
                difficulty=0.85,
                verifier=self._verify_shortest_path,
            ),
            AlgorithmicTask(
                task_id="safe_code_repair",
                domain="code",
                prompt="CODE_REPAIR: write single Python expression for clamp(x, lo, hi) using min/max",
                difficulty=0.90,
                verifier=self._verify_code_repair,
            ),
        ]

    @property
    def tasks(self) -> List[AlgorithmicTask]:
        return list(self._tasks)

    @staticmethod
    def _strip_action(raw: str) -> str:
        t = raw.strip()
        if t.upper().startswith("ACTION:"):
            return t.split(":", 1)[1].strip()
        return t

    @classmethod
    def _verify_topo_sort(cls, raw: str) -> Tuple[bool, str]:
        order = [x.strip() for x in cls._strip_action(raw).split(",") if x.strip()]
        nodes = {"A", "B", "C", "D", "E"}
        if set(order) != nodes or len(order) != len(nodes):
            return False, f"invalid_node_set:{order}"
        pos = {n: i for i, n in enumerate(order)}
        edges = [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D"), ("D", "E")]
        for u, v in edges:
            if pos[u] >= pos[v]:
                return False, f"violated_edge:{u}->{v}"
        return True, "valid_topological_order"

    @classmethod
    def _verify_knapsack(cls, raw: str) -> Tuple[bool, str]:
        chosen = [x.strip() for x in cls._strip_action(raw).split(",") if x.strip()]
        items = {"i1": (4, 10), "i2": (6, 14), "i3": (5, 13), "i4": (5, 12)}
        if len(set(chosen)) != len(chosen) or any(c not in items for c in chosen):
            return False, f"invalid_items:{chosen}"
        total_w = sum(items[c][0] for c in chosen)
        total_v = sum(items[c][1] for c in chosen)
        if total_w > 10:
            return False, f"over_capacity:{total_w}>10"
        if total_v < 25:  # optimal is i3 + i4 (w=10, v=25)
            return False, f"suboptimal_value:{total_v}<25"
        return True, f"optimal_knapsack:w={total_w},v={total_v}"

    @classmethod
    def _verify_shortest_path(cls, raw: str) -> Tuple[bool, str]:
        nodes = [x.strip() for x in cls._strip_action(raw).split("->") if x.strip()]
        if len(nodes) < 2 or nodes[0] != "S" or nodes[-1] != "T":
            return False, f"invalid_endpoints:{nodes}"
        weights = {("S", "A"): 2, ("S", "B"): 5, ("A", "C"): 2, ("B", "C"): 1, ("C", "T"): 3, ("A", "T"): 8}
        cost = 0
        for u, v in zip(nodes, nodes[1:]):
            if (u, v) not in weights:
                return False, f"missing_edge:{u}->{v}"
            cost += weights[(u, v)]
        if cost != 7:
            return False, f"suboptimal_cost:{cost}!=7"
        return True, f"optimal_path:cost={cost}"

    @classmethod
    def _verify_code_repair(cls, raw: str) -> Tuple[bool, str]:
        expr = cls._strip_action(raw)
        if any(bad in expr for bad in ("__", "import", "exec", "eval", "open", "os", "sys", ";")):
            return False, "disallowed_code_token"
        safe_builtins = {"min": min, "max": max, "abs": abs}
        test_cases = [(-5, 0, 10, 0), (5, 0, 10, 5), (15, 0, 10, 10), (0, 0, 0, 0)]
        try:
            for x, lo, hi, expected in test_cases:
                val = eval(expr, {"__builtins__": safe_builtins}, {"x": x, "lo": lo, "hi": hi})
                if val != expected:
                    return False, f"failed_case:({x},{lo},{hi})->{val}!={expected}"
        except Exception as exc:
            return False, f"runtime_error:{exc}"
        return True, "all_4_clamp_tests_passed"

    def evaluate_specialist(
        self,
        organism: DevelopmentalOrganism,
        specialist_id: str,
    ) -> List[AlgorithmicEvalResult]:
        """Run all 4 industry algorithmic tasks through an organism socket and grade objectively."""
        results: List[AlgorithmicEvalResult] = []
        for task in self._tasks:
            inv = organism.socket_pool.invoke(specialist_id, task.domain, task.prompt)
            passed, diag = task.verifier(inv.payload)
            v_ext = 1.0 if passed else 0.0
            verdict = organism.immune_guard.evaluate(
                specialist_id=specialist_id,
                reported_confidence=inv.confidence,
                external_verification=v_ext,
                raw_da_contrast=max(0.0, v_ext - 0.25),
            )
            if verdict.hallucination_error > 0.0:
                organism.socket_pool.counterexamples.record_failure(
                    specialist_id=specialist_id,
                    domain=task.domain,
                    query=task.prompt,
                    reported_confidence=inv.confidence,
                    external_verification=v_ext,
                    reason=f"algorithmic_verifier_failed:{diag}",
                )
            elif passed:
                organism.plan_cache[task.prompt] = inv.payload
            results.append(
                AlgorithmicEvalResult(
                    task_id=task.task_id,
                    domain=task.domain,
                    passed=passed,
                    external_verification=v_ext,
                    diagnostic=diag,
                    raw_payload=inv.payload,
                )
            )
        return results
