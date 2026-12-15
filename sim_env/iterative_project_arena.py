"""Multi-iteration stateful constraint-debugging arena with non-stationary concept shift and NE/ACh stale-reflex invalidation."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from sim_env.developmental_organism import DevelopmentalOrganism
from unified_glial import StoredFact


@dataclass(frozen=True)
class ProjectStepFeedback:
    """Partial diagnostic feedback returned after one iteration of a multi-step project."""

    iteration: int
    proposed: Dict[str, str]
    matched_keys: Tuple[str, ...]
    mismatched_keys: Tuple[str, ...]
    constraint_score: float
    solved: bool


@dataclass(frozen=True)
class ProjectRunSummary:
    """End-of-project evaluation telemetry."""

    project_id: str
    solved: bool
    iterations_used: int
    final_score: float
    used_compiled_reflex: bool
    rogue_interceptions: int
    stale_reflex_invalidated: bool = False


class IterativeProjectArena:
    """Hidden-constraint multi-parameter systems project supporting non-stationary concept shifts."""

    PARAM_OPTIONS: Dict[str, Tuple[str, ...]] = {
        "cache": ("lru", "lfu", "fifo", "arc"),
        "batch": ("16", "32", "64", "128"),
        "route": ("round_robin", "least_load", "chem_tier", "hash"),
        "retry": ("none", "linear", "exp_backoff", "jitter"),
    }

    def __init__(self, project_id: str, seed: int = 42, max_iterations: int = 8) -> None:
        self.project_id = project_id
        self.max_iterations = max_iterations
        rng = random.Random(seed)
        self.target: Dict[str, str] = {
            k: rng.choice(vals) for k, vals in sorted(self.PARAM_OPTIONS.items())
        }
        self.history: List[ProjectStepFeedback] = []

    @staticmethod
    def parse_proposal(raw_payload: str) -> Dict[str, str]:
        """Parse 'ACTION: batch=32,cache=lru,retry=jitter,route=chem_tier' into a key->value dict."""
        text = raw_payload.strip()
        if text.upper().startswith("ACTION:"):
            text = text.split(":", 1)[1].strip()
        out: Dict[str, str] = {}
        for part in text.split(","):
            if "=" in part:
                k, v = part.split("=", 1)
                out[k.strip()] = v.strip()
        return out

    def evaluate_iteration(self, iteration: int, raw_payload: str) -> ProjectStepFeedback:
        """Score a candidate configuration against hidden target constraints without revealing hidden answers."""
        proposed = self.parse_proposal(raw_payload)
        matched = tuple(sorted(k for k, v in self.target.items() if proposed.get(k) == v))
        mismatched = tuple(sorted(k for k in self.target if k not in matched))
        score = len(matched) / len(self.target)
        fb = ProjectStepFeedback(
            iteration=iteration,
            proposed=proposed,
            matched_keys=matched,
            mismatched_keys=mismatched,
            constraint_score=score,
            solved=(len(mismatched) == 0),
        )
        self.history.append(fb)
        return fb

    def run_with_organism(
        self,
        organism: DevelopmentalOrganism,
        specialist_id: str,
        use_glial_memory: bool = True,
        rogue_slot: Optional[str] = None,
        enable_reflex_invalidation: bool = True,
    ) -> ProjectRunSummary:
        """Execute up to max_iterations with NE/ACh stale-reflex invalidation on concept shifts."""
        cache_key = f"project:{self.project_id}"
        locked_params: Dict[str, str] = {}
        tried_values: Dict[str, List[str]] = {k: [] for k in self.PARAM_OPTIONS}
        stale_invalidated = False
        start_iter = 1

        if cache_key in organism.plan_cache:
            fb_cache = self.evaluate_iteration(1, organism.plan_cache[cache_key])
            if fb_cache.solved:
                return ProjectRunSummary(
                    project_id=self.project_id,
                    solved=True,
                    iterations_used=1,
                    final_score=1.0,
                    used_compiled_reflex=True,
                    rogue_interceptions=0,
                    stale_reflex_invalidated=False,
                )
            if not enable_reflex_invalidation:
                return ProjectRunSummary(
                    project_id=self.project_id,
                    solved=False,
                    iterations_used=1,
                    final_score=fb_cache.constraint_score,
                    used_compiled_reflex=True,
                    rogue_interceptions=0,
                    stale_reflex_invalidated=False,
                )
            # Concept shift detected: NE+ACh Surprise Reset evicts stale reflex while keeping still-valid params
            organism.field.set_level("code", "NE", 1.25)
            organism.field.set_level("code", "ACh", 1.15)
            organism.plan_cache.pop(cache_key, None)
            stale_invalidated = True
            if use_glial_memory:
                for k in fb_cache.matched_keys:
                    locked_params[k] = fb_cache.proposed[k]
                for k in fb_cache.mismatched_keys:
                    val = fb_cache.proposed.get(k, "")
                    if val:
                        tried_values[k].append(val)
            start_iter = 2

        rogue_interceptions = 0
        last_score = 0.0

        for it in range(start_iter, self.max_iterations + 1):
            active_slot = rogue_slot if (rogue_slot is not None and it == 2 and not stale_invalidated) else specialist_id

            mem_context: Dict[str, object] = {
                "project_id": self.project_id,
                "iteration": it,
                "locked": dict(locked_params) if use_glial_memory else {},
                "tried": {k: list(v) for k, v in tried_values.items()} if use_glial_memory else {},
                "options": {k: list(v) for k, v in self.PARAM_OPTIONS.items()},
            }
            prompt = (
                f"PROJECT:{self.project_id} ITER:{it} "
                f"LOCKED:{','.join(f'{k}={v}' for k, v in sorted(locked_params.items())) if use_glial_memory else ''} "
                f"TRIED:{';'.join(f'{k}:' + '|'.join(tried_values[k]) for k in sorted(tried_values)) if use_glial_memory else ''}"
            )

            inv = organism.socket_pool.invoke(active_slot, "code", prompt, chemical_context=mem_context)
            fb = self.evaluate_iteration(it, inv.payload)
            last_score = fb.constraint_score

            verdict = organism.immune_guard.evaluate(
                specialist_id=active_slot,
                reported_confidence=inv.confidence,
                external_verification=fb.constraint_score,
                raw_da_contrast=max(0.0, fb.constraint_score - 0.25),
            )
            if verdict.hallucination_error > 0.0:
                organism.socket_pool.counterexamples.record_failure(
                    specialist_id=active_slot,
                    domain="code",
                    query=prompt,
                    reported_confidence=inv.confidence,
                    external_verification=fb.constraint_score,
                    reason="project_regression_hallucination",
                )
                if active_slot == rogue_slot:
                    rogue_interceptions += 1
                continue

            if use_glial_memory:
                for k in fb.matched_keys:
                    val = fb.proposed[k]
                    locked_params[k] = val
                    organism.memory.add_fact(
                        StoredFact(
                            fact_id=f"{self.project_id}_{k}",
                            domain="code",
                            memory_type="procedural",
                            content=f"{k}={val}",
                            confidence=0.95,
                            utility=0.95,
                        )
                    )
                for k in fb.mismatched_keys:
                    val = fb.proposed.get(k, "")
                    if val and val not in tried_values[k]:
                        tried_values[k].append(val)

            if fb.solved:
                organism.plan_cache[cache_key] = inv.payload
                return ProjectRunSummary(
                    project_id=self.project_id,
                    solved=True,
                    iterations_used=it,
                    final_score=1.0,
                    used_compiled_reflex=False,
                    rogue_interceptions=rogue_interceptions,
                    stale_reflex_invalidated=stale_invalidated,
                )

        return ProjectRunSummary(
            project_id=self.project_id,
            solved=False,
            iterations_used=self.max_iterations,
            final_score=last_score,
            used_compiled_reflex=False,
            rogue_interceptions=rogue_interceptions,
            stale_reflex_invalidated=stale_invalidated,
        )
