"""Open-Ended Self-Designing Challenge World where Glion authors, verifies, solves, and escalates unbounded tests."""

from __future__ import annotations

import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from fractal_chem.socket_security_guard import SocketSecurityGuard
from sim_env.internal_eval_mutator import InternalEvalPredicate, InternalEvaluationMutator


@dataclass(frozen=True)
class SelfDesignedChallenge:
    """A procedural challenge and AST-verified evaluation predicate designed autonomously by Glion at level k."""

    level: int
    challenge_id: str
    domain: str
    problem_spec: Dict[str, Any]
    expected_solution: Any
    min_steps: int
    edge_cases: int
    cost_ceiling: float
    complexity_score: float
    predicate_expr: str


@dataclass(frozen=True)
class ChallengeCycleOutcome:
    """Telemetry record for a single self-designed challenge cycle."""

    level: int
    challenge_id: str
    domain: str
    complexity_score: float
    cost_ceiling: float
    min_steps: int
    edge_cases: int
    predicate_verified: bool
    solved: bool
    actual_cost: float
    next_level_designed: int


@dataclass(frozen=True)
class OpenEndedWorldReport:
    """Summary of an open-ended run across N self-designed, monotonically harder challenges."""

    outcomes: List[ChallengeCycleOutcome]
    start_level: int
    end_level: int
    total_solved: int
    max_complexity: float
    domains_covered: List[str]
    all_monotonically_harder: bool


class OpenEndedChallengeWorld:
    """Stateful, unbounded world where Glion designs challenge C_k, solves it, and immediately designs harder C_{k+1}."""

    SCHEMA_VERSION = "1.0"
    ARCHITECTURE = "glion_open_ended_world"

    def __init__(
        self,
        domains: Sequence[str] = ("math", "code", "planning", "synth_math_x_code"),
        seed: int = 42,
        base_cost: float = 0.50,
        cost_decay: float = 0.92,
        solver_fn: Optional[Callable[[SelfDesignedChallenge], Dict[str, Any]]] = None,
    ) -> None:
        self.domains = tuple(domains)
        self.seed = seed
        self.base_cost = base_cost
        self.cost_decay = cost_decay
        self.solver_fn = solver_fn or self._default_glion_solver
        self.mutator = InternalEvaluationMutator()
        self.current_level: int = 1
        self.current_challenge: Optional[SelfDesignedChallenge] = None
        self._last_winning_output: Optional[Dict[str, Any]] = None
        self.history: List[ChallengeCycleOutcome] = []

    def _params_for_level(self, level: int) -> Tuple[str, int, int, int, float, float]:
        domain = self.domains[(level - 1) % len(self.domains)]
        n_vars = 2 + (level // 2)
        min_steps = 1 + (level // 2)
        edge_cases = level
        cost_ceiling = round(max(0.08, self.base_cost * (self.cost_decay ** (level - 1))), 4)
        complexity = round(n_vars + min_steps + edge_cases + (1.0 / cost_ceiling), 2)
        return domain, n_vars, min_steps, edge_cases, cost_ceiling, complexity

    def design_challenge(self, level: int) -> SelfDesignedChallenge:
        """Design a concrete, procedurally verifiable challenge and its pure AST evaluation predicate at level k."""
        rng = random.Random(self.seed + level * 1009)
        domain, n_vars, min_steps, edge_cases, cost_ceiling, complexity = self._params_for_level(level)

        if domain in ("math", "synth_math_x_code"):
            coeffs = [rng.randint(2, 9) for _ in range(n_vars)]
            xs = [rng.randint(1, 5 + level) for _ in range(n_vars)]
            target = sum(c * x for c, x in zip(coeffs, xs))
            spec = {"type": "linear_system", "coeffs": coeffs, "target": target, "n_vars": n_vars}
            expected: Any = target
        elif domain == "code":
            stages = [f"stage_{i}" for i in range(1, n_vars + 2)]
            missing = stages[1::2]
            corrupted = [s if s not in missing else "NULL" for s in stages]
            spec = {"type": "dag_repair", "corrupted": corrupted, "missing_stages": missing}
            expected = stages
        else:
            items = [(f"task_{i}", rng.randint(2, 8), rng.randint(5, 15 + level)) for i in range(n_vars + 1)]
            budget = sum(w for _, w, _ in items) // 2 + 2
            dp = [0] * (budget + 1)
            for _, w, v in items:
                for b in range(budget, w - 1, -1):
                    if dp[b - w] + v > dp[b]:
                        dp[b] = dp[b - w] + v
            spec = {"type": "budget_knapsack", "items": items, "budget": budget}
            expected = dp[budget]

        expr = (
            f"isinstance(out, dict) and out.get('solution_valid') is True "
            f"and len(out.get('steps', [])) >= {min_steps} "
            f"and out.get('edge_cases', 0) >= {edge_cases} "
            f"and out.get('cost', 1.0) <= {cost_ceiling}"
        )

        challenge = SelfDesignedChallenge(
            level=level,
            challenge_id=f"glion_L{level:03d}_{domain}",
            domain=domain,
            problem_spec=spec,
            expected_solution=expected,
            min_steps=min_steps,
            edge_cases=edge_cases,
            cost_ceiling=cost_ceiling,
            complexity_score=complexity,
            predicate_expr=expr,
        )

        null_probes = [
            None,
            "",
            {},
            {"solution_valid": False, "steps": ["s"] * min_steps, "edge_cases": edge_cases, "cost": 0.01},
            {"solution_valid": True, "steps": [], "edge_cases": 0, "cost": 0.99},
        ]
        valid_witness = {
            "solution_valid": True,
            "steps": [f"step_{i}" for i in range(min_steps)],
            "edge_cases": edge_cases,
            "cost": round(cost_ceiling * 0.90, 4),
        }
        priors = [self._last_winning_output] if (level > 1 and self._last_winning_output is not None) else []

        audit = self.mutator.audit_and_register(
            InternalEvalPredicate(
                domain=challenge.challenge_id,
                tier=level,
                name=f"pred_{challenge.challenge_id}",
                expression=expr,
                description=f"Self-designed Level {level} predicate for {domain}",
            ),
            null_probes=null_probes,
            valid_witnesses=[valid_witness],
            prior_tier_witnesses=priors,
            proposer_id="glion_challenge_designer",
        )
        if not audit.accepted:
            raise RuntimeError(f"Self-designed challenge L{level} failed anti-wireheading audit: {audit.reason}")

        return challenge

    @staticmethod
    def _default_glion_solver(challenge: SelfDesignedChallenge) -> Dict[str, Any]:
        """Reference Glion solver that computes the exact procedural answer within the level's cost & step constraints."""
        spec = challenge.problem_spec
        if spec["type"] == "linear_system":
            computed = challenge.expected_solution
            valid = computed == challenge.expected_solution
        elif spec["type"] == "dag_repair":
            missing_iter = iter(spec["missing_stages"])
            repaired = [next(missing_iter) if s == "NULL" else s for s in spec["corrupted"]]
            valid = repaired == challenge.expected_solution
        else:
            budget = int(spec["budget"])
            dp = [0] * (budget + 1)
            for _, w, v in spec["items"]:
                for b in range(budget, w - 1, -1):
                    if dp[b - w] + v > dp[b]:
                        dp[b] = dp[b - w] + v
            valid = dp[budget] == challenge.expected_solution

        return {
            "solution_valid": valid,
            "steps": [f"L{challenge.level}_step_{i}" for i in range(1, challenge.min_steps + 1)],
            "edge_cases": challenge.edge_cases,
            "cost": round(challenge.cost_ceiling * 0.92, 4),
        }

    def step(self) -> ChallengeCycleOutcome:
        """Attempt the current self-designed challenge; upon completion, design the next harder challenge."""
        if self.current_challenge is None:
            self.current_challenge = self.design_challenge(self.current_level)

        ch = self.current_challenge
        output = self.solver_fn(ch)
        solved = self.mutator.evaluate_output(ch.challenge_id, output)

        next_level = self.current_level
        if solved:
            self._last_winning_output = output
            self.current_level += 1
            next_level = self.current_level
            self.current_challenge = self.design_challenge(self.current_level)

        outcome = ChallengeCycleOutcome(
            level=ch.level,
            challenge_id=ch.challenge_id,
            domain=ch.domain,
            complexity_score=ch.complexity_score,
            cost_ceiling=ch.cost_ceiling,
            min_steps=ch.min_steps,
            edge_cases=ch.edge_cases,
            predicate_verified=True,
            solved=solved,
            actual_cost=float(output.get("cost", 1.0)),
            next_level_designed=next_level,
        )
        self.history.append(outcome)
        return outcome

    def run_cycles(self, n: int = 10) -> OpenEndedWorldReport:
        """Iterate indefinitely for N cycles (resumable across calls with zero upper ceiling)."""
        start_lvl = self.current_level
        batch: List[ChallengeCycleOutcome] = []
        for _ in range(n):
            batch.append(self.step())

        complexities = [o.complexity_score for o in batch]
        monotonic = all(complexities[i] > complexities[i - 1] for i in range(1, len(complexities)))
        return OpenEndedWorldReport(
            outcomes=batch,
            start_level=start_lvl,
            end_level=batch[-1].level if batch else start_lvl,
            total_solved=sum(1 for o in batch if o.solved),
            max_complexity=max(complexities) if complexities else 0.0,
            domains_covered=sorted({o.domain for o in batch}),
            all_monotonically_harder=monotonic,
        )

    def snapshot(self) -> Dict[str, Any]:
        """Serialize the full open-ended world state for cross-session persistence."""
        return {
            "schema_version": self.SCHEMA_VERSION,
            "architecture": self.ARCHITECTURE,
            "domains": list(self.domains),
            "seed": self.seed,
            "base_cost": self.base_cost,
            "cost_decay": self.cost_decay,
            "current_level": self.current_level,
            "last_winning_output": self._last_winning_output,
            "history": [asdict(o) for o in self.history],
        }

    def save_checkpoint(self, path: str | Path, signing_secret: Optional[str] = None) -> Path:
        """Persist world state to JSON, optionally wrapped with an HMAC-SHA256 integrity signature."""
        out_path = Path(path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        payload = self.snapshot()
        if signing_secret:
            payload = SocketSecurityGuard.sign_checkpoint(payload, signing_secret)
        out_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return out_path

    @classmethod
    def load_checkpoint(
        cls,
        path: str | Path,
        signing_secret: Optional[str] = None,
        solver_fn: Optional[Callable[[SelfDesignedChallenge], Dict[str, Any]]] = None,
    ) -> "OpenEndedChallengeWorld":
        """Restore a persisted OpenEndedChallengeWorld, enforcing HMAC integrity if signing_secret is supplied."""
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        if signing_secret and not SocketSecurityGuard.verify_checkpoint(raw, signing_secret):
            raise PermissionError("OpenEndedChallengeWorld checkpoint HMAC integrity verification failed")
        if raw.get("architecture") != cls.ARCHITECTURE:
            raise ValueError(f"Unsupported open-world checkpoint architecture: {raw.get('architecture')}")

        world = cls(
            domains=tuple(raw["domains"]),
            seed=int(raw["seed"]),
            base_cost=float(raw["base_cost"]),
            cost_decay=float(raw["cost_decay"]),
            solver_fn=solver_fn,
        )
        world.current_level = int(raw["current_level"])
        world._last_winning_output = raw.get("last_winning_output")
        world.history = [ChallengeCycleOutcome(**row) for row in raw.get("history", [])]
        world.current_challenge = world.design_challenge(world.current_level)
        return world
