"""End-to-end verification of chem_lang adapters over lightweight modular_ai stubs."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

from chem_lang import ChemicalField, CoreLexicon
from chem_lang.adapters import (
    ChemicalGlialAdapter,
    ChemicalPlanCacheAdapter,
    ChemicalRouterAdapter,
    ChemicalTopologyAdapter,
)


@dataclass
class StubFacadeResponse:
    mode_used: str
    succeeded: bool
    draft_abandoned: bool = False
    steps_used: int = 1


class StubRouter:
    def __init__(self) -> None:
        self.weights: Dict[str, float] = {"fast_coder": 1.0, "deep_coder": 1.0}

    def update_weight(self, name: str, delta: float) -> None:
        self.weights[name] = self.weights.get(name, 1.0) + delta


class StubPlanCache:
    def __init__(self) -> None:
        self.store: Dict[str, str] = {"sort list": "cached_plan_v1"}

    def get(self, query: str) -> Any:
        return self.store.get(query)

    def put(self, query: str, plan: Any) -> None:
        self.store[query] = plan


class StubTriModalTopology:
    def __init__(self, fail_static: bool = True) -> None:
        self.fail_static = fail_static
        self.history: List[str] = []

    def dispatch(self, request: str, mode: str) -> StubFacadeResponse:
        self.history.append(mode)
        if mode == "static" and self.fail_static:
            return StubFacadeResponse(mode_used=mode, succeeded=False, draft_abandoned=True, steps_used=1)
        return StubFacadeResponse(mode_used=mode, succeeded=True, draft_abandoned=False, steps_used=3)


class StubGlialMemory:
    def __init__(self) -> None:
        self.promoted: List[str] = []
        self.last_min_conf: float = 0.0

    def recall(self, query: str, domain: str, min_confidence: float) -> List[str]:
        self.last_min_conf = min_confidence
        return ["fact:use_timsort"] if min_confidence < 0.75 else []

    def promote(self, fact: str, domain: str) -> None:
        self.promoted.append(f"{domain}:{fact}")


def run_verification() -> None:
    field = ChemicalField(["code"], CoreLexicon.DEFAULT_TAUS)
    router_stub = StubRouter()
    cache_stub = StubPlanCache()
    topo_stub = StubTriModalTopology(fail_static=True)
    glial_stub = StubGlialMemory()

    router = ChemicalRouterAdapter(router_stub, field, "code")
    cache = ChemicalPlanCacheAdapter(cache_stub, field, "code")
    topo = ChemicalTopologyAdapter(topo_stub, field, "code")
    glial = ChemicalGlialAdapter(glial_stub, field, "code")

    # Turn 1: Calm baseline -> cache hits, static draft fails -> emits NE + ACh burst!
    hit_before = cache.get("sort list", similarity=0.88)
    resp_1 = topo.run("sort list", base_mode="static")
    assert hit_before == "cached_plan_v1" and not resp_1.succeeded
    print(f"[Turn 1] Calm cache={hit_before}, mode={resp_1.mode_used} (failed) -> NE={field.get('code', 'NE'):.2f}, ACh={field.get('code', 'ACh'):.2f}")

    # Turn 2: Elevated NE + ACh automatically bypasses stale cache, rescues alt specialist, and escalates topology!
    hit_during_surprise = cache.get("sort list", similarity=0.88)
    winner, scores = router.route_scores({"fast_coder": 0.40, "deep_coder": 0.42})
    resp_2 = topo.run("sort list", base_mode="static")
    assert hit_during_surprise is None
    assert router.last_mode == "sensitivity_rescue" and scores[winner] > 0.0
    assert resp_2.mode_used == "cascade" and resp_2.succeeded
    print(
        f"[Turn 2] Surprise cache={hit_during_surprise}, router={router.last_mode} winner={winner}({scores[winner]:.2f}), "
        f"escalated mode={resp_2.mode_used} (succeeded) -> DA={field.get('code', 'DA'):.2f}"
    )

    # Turn 3: DA burst from Turn 2 success gates PlanCache write, Router SGD reinforcement, and Glial promotion!
    field.set_level("code", "DA", 1.10)  # reinforce peak DA burst
    cached_new = cache.put("sort list v2", "verified_cascade_plan")
    delta_w = router.apply_feedback(winner, base_lr=0.20)
    field.set_level("code", "ACh", 0.10)  # calm ACh so recall fires eligibility trace
    glial.recall("sort list")
    promoted = glial.maybe_promote("cascade_beats_static_on_edge_cases")
    assert cached_new and delta_w > 0.0 and promoted
    print(
        f"[Turn 3] DA burst: cache_put={cached_new}, router_delta=+{delta_w:.4f}, "
        f"glial_promoted={glial_stub.promoted}"
    )

    # Turn 4: Sustained ADO load crosses A2A switch -> triggers viticulture/bonsai compaction
    field.set_level("code", "ADO", 0.95)
    prune_now = glial.should_prune()
    assert prune_now
    print(f"[Turn 4] High ADO={field.get('code', 'ADO'):.2f} -> glial.should_prune()={prune_now}")
    print("All modular_ai adapter checks passed.")


if __name__ == "__main__":
    run_verification()
