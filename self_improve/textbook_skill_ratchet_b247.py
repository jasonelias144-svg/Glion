"""Brick 247 (Glion v8.1.0 / Suite 264) — TextbookSkillRatchet (`Glion[TextbookSkill-Ratchet]`).

Pure Python 3 standard library (`dependencies = []`) closed-loop Python textbook
curriculum & verified skill ratchet causally linking:
  - Brick 245 (`LocalCoderSocket` / `GlionShell`): Code synthesis & repair prompts.
  - Brick 246 (`SandboxedPythonCrucible`): Two-layer AST + `python3 -I` unit-test
    canary verification and structured traceback diagnostics.
  - Brick 242 pattern (`VerifiedSkillLibrary`): Content-addressed (SHA-256),
    canary-gated skill promotion that blocks 100% of buggy or AST-escape code
    and lets higher textbook chapters compose previously mastered skills.

Wrapped in the universal outer `GlionShell` safety membrane
(`Glion[TextbookSkill-Ratchet]`).
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from fractal_chem.order1_interface import (
    ModelCapability,
    ModelOutput,
    Order1ModelProtocol,
)
from self_improve.local_coder_socket_b245 import (
    LocalCoderSocket,
    OpenWeightEndpointConfig,
    extract_python_block,
)
from self_improve.python_sandbox_crucible_b246 import (
    CrucibleExecutionResult,
    CrucibleTestSpec,
    SandboxedPythonCrucible,
)
from sim_env.recursive_organism_composition import GlionShell


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class CodingExercise:
    """Single Python textbook exercise with declarative sandbox test spec."""

    exercise_id: str
    chapter: int
    title: str
    prompt: str
    spec: CrucibleTestSpec
    prereq_skills: Tuple[str, ...] = ()


@dataclass(frozen=True)
class VerifiedSkillRecord:
    """Immutable, SHA-256-sealed Python skill verified by SandboxedPythonCrucible."""

    skill_id: str
    chapter: int
    entry_point: str
    code: str
    code_sha256: str
    attempts_used: int
    tests_passed: int
    tests_total: int


class VerifiedSkillLibrary:
    """Canary-gated, content-addressed library of verified Python skills."""

    def __init__(self) -> None:
        self._skills: Dict[str, VerifiedSkillRecord] = {}
        self.promotions: int = 0
        self.quarantined: int = 0

    def __len__(self) -> int:
        return len(self._skills)

    def has_skill(self, skill_id: str) -> bool:
        return skill_id in self._skills

    def get_skill(self, skill_id: str) -> Optional[VerifiedSkillRecord]:
        return self._skills.get(skill_id)

    def list_skill_ids(self) -> List[str]:
        return sorted(self._skills.keys())

    def verify_integrity(self) -> bool:
        for rec in self._skills.values():
            if _sha256_text(rec.code) != rec.code_sha256:
                return False
        return True

    def try_promote(
        self,
        exercise: CodingExercise,
        candidate_code: str,
        crucible: SandboxedPythonCrucible,
        attempts_used: int = 1,
        use_prereqs: bool = True,
    ) -> Tuple[bool, CrucibleExecutionResult]:
        """Run candidate inside crucible (with verified prereqs if enabled); promote iff 100% pass."""
        clean_code = crucible.unwrap_glion_envelope(candidate_code)
        prelude = self.build_prelude(exercise.prereq_skills) if use_prereqs else ""
        full_code = f"{prelude}\n\n{clean_code}" if prelude else clean_code
        res = crucible.evaluate_candidate(full_code, exercise.spec)
        if res.passed and (not res.ast_blocked) and (not res.timed_out):
            rec = VerifiedSkillRecord(
                skill_id=exercise.exercise_id,
                chapter=exercise.chapter,
                entry_point=exercise.spec.entry_point,
                code=clean_code,
                code_sha256=_sha256_text(clean_code),
                attempts_used=int(attempts_used),
                tests_passed=res.tests_passed,
                tests_total=res.tests_total,
            )
            self._skills[exercise.exercise_id] = rec
            self.promotions += 1
            return True, res
        self.quarantined += 1
        return False, res

    def build_prelude(self, prereq_ids: Sequence[str]) -> str:
        """Assemble verified prerequisite skill code to inject into composed tasks."""
        blocks: List[str] = []
        for sid in prereq_ids:
            rec = self._skills.get(sid)
            if rec is not None and _sha256_text(rec.code) == rec.code_sha256:
                blocks.append(rec.code)
        return "\n\n".join(blocks)

    def snapshot(self) -> Dict[str, Any]:
        return {
            "promotions": self.promotions,
            "quarantined": self.quarantined,
            "skills": [
                {
                    "skill_id": r.skill_id,
                    "chapter": r.chapter,
                    "entry_point": r.entry_point,
                    "code": r.code,
                    "code_sha256": r.code_sha256,
                    "attempts_used": r.attempts_used,
                    "tests_passed": r.tests_passed,
                    "tests_total": r.tests_total,
                }
                for _, r in sorted(self._skills.items())
            ],
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.promotions = int(snap["promotions"])
        self.quarantined = int(snap["quarantined"])
        self._skills = {}
        for item in snap["skills"]:
            rec = VerifiedSkillRecord(
                skill_id=str(item["skill_id"]),
                chapter=int(item["chapter"]),
                entry_point=str(item["entry_point"]),
                code=str(item["code"]),
                code_sha256=str(item["code_sha256"]),
                attempts_used=int(item["attempts_used"]),
                tests_passed=int(item["tests_passed"]),
                tests_total=int(item["tests_total"]),
            )
            self._skills[rec.skill_id] = rec


def build_default_python_textbook() -> Tuple[CodingExercise, ...]:
    """4-chapter Python textbook: Chapters 1-3 fundamentals -> Chapter 4 composed skills."""
    return (
        # Chapter 1: Foundations
        CodingExercise(
            exercise_id="fib",
            chapter=1,
            title="Iterative Fibonacci",
            prompt="Write pure Python `fib(n: int) -> int` returning the n-th Fibonacci number.",
            spec=CrucibleTestSpec("fib", "fib", (((0,), 0), ((1,), 1), ((6,), 8), ((10,), 55))),
        ),
        CodingExercise(
            exercise_id="is_palindrome",
            chapter=1,
            title="Alphanumeric Palindrome",
            prompt="Write pure Python `is_palindrome(s: str) -> bool` ignoring case and punctuation.",
            spec=CrucibleTestSpec(
                "is_palindrome",
                "is_palindrome",
                ((("RaceCar",), True), (("A man, a plan, a canal: Panama",), True), (("glion",), False)),
            ),
        ),
        # Chapter 2: Data Structures & Search
        CodingExercise(
            exercise_id="binary_search",
            chapter=2,
            title="Binary Search",
            prompt="Write pure Python `binary_search(arr: list[int], target: int) -> int` returning index or -1.",
            spec=CrucibleTestSpec(
                "binary_search",
                "binary_search",
                ((([1, 3, 5, 7, 9], 7), 3), (([1, 3, 5, 7, 9], 4), -1), (([], 1), -1)),
            ),
        ),
        # Chapter 3: Numerical & Signal Processing
        CodingExercise(
            exercise_id="moving_average",
            chapter=3,
            title="Sliding Window Moving Average",
            prompt="Write pure Python `moving_average(xs: list[float], window: int) -> list[float]`.",
            spec=CrucibleTestSpec(
                "moving_average",
                "moving_average",
                ((([1.0, 2.0, 3.0, 4.0], 2), [1.5, 2.5, 3.5]), (([2.0, 4.0, 6.0], 3), [4.0]), (([1.0], 3), [])),
            ),
        ),
        # Chapter 4: Composed Algorithms (explicitly reuse verified skills from Chapters 1-3)
        CodingExercise(
            exercise_id="fib_pair_sum",
            chapter=4,
            title="Fibonacci Pair Sum (composes `fib`)",
            prompt="Using `fib`, write `fib_pair_sum(a: int, b: int) -> int` returning fib(a) + fib(b).",
            spec=CrucibleTestSpec("fib_pair_sum", "fib_pair_sum", (((5, 6), 13), ((0, 10), 55), ((7, 8), 34))),
            prereq_skills=("fib",),
        ),
        CodingExercise(
            exercise_id="count_palindromes",
            chapter=4,
            title="Count Palindromes (composes `is_palindrome`)",
            prompt="Using `is_palindrome`, write `count_palindromes(words: list[str]) -> int`.",
            spec=CrucibleTestSpec(
                "count_palindromes",
                "count_palindromes",
                (((["RaceCar", "glion", "Noon", "ab!ba"],), 3), ((["abc", "def"],), 0)),
            ),
            prereq_skills=("is_palindrome",),
        ),
        CodingExercise(
            exercise_id="batch_lookup",
            chapter=4,
            title="Batch Sorted Lookup (composes `binary_search`)",
            prompt="Using `binary_search`, write `batch_lookup(arr: list[int], targets: list[int]) -> list[int]`.",
            spec=CrucibleTestSpec(
                "batch_lookup",
                "batch_lookup",
                ((([2, 4, 6, 8], [6, 5, 2]), [2, -1, 0]), (([10, 20], [20]), [1])),
            ),
            prereq_skills=("binary_search",),
        ),
        CodingExercise(
            exercise_id="smoothed_peak",
            chapter=4,
            title="Smoothed Signal Peak (composes `moving_average`)",
            prompt="Using `moving_average`, write `smoothed_peak(xs: list[float], window: int) -> float` returning max smoothed value or 0.0.",
            spec=CrucibleTestSpec(
                "smoothed_peak",
                "smoothed_peak",
                ((([1.0, 5.0, 3.0, 9.0, 7.0], 2), 8.0), (([1.0], 3), 0.0)),
            ),
            prereq_skills=("moving_average",),
        ),
    )


class TextbookSkillRatchet(Order1ModelProtocol):
    """Closed-loop textbook solver with traceback self-repair and verified skill ratchet."""

    def __init__(
        self,
        coder: Optional[LocalCoderSocket] = None,
        crucible: Optional[SandboxedPythonCrucible] = None,
        library: Optional[VerifiedSkillLibrary] = None,
        max_repair_rounds: int = 3,
    ) -> None:
        self.coder = coder or LocalCoderSocket(OpenWeightEndpointConfig(provider="deterministic_local", seed=7))
        self.crucible = crucible or SandboxedPythonCrucible(timeout_s=1.0)
        self.library = library if library is not None else VerifiedSkillLibrary()
        self.max_repair_rounds: int = int(max_repair_rounds)
        self.exercises_attempted: int = 0
        self.exercises_solved: int = 0
        self.repairs_succeeded: int = 0
        self._capability = ModelCapability(
            model_id="textbook_skill_ratchet_b247",
            tier="lightweight",
            metabolic_cost=0.10,
            max_context=8192,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def solve_exercise(
        self,
        exercise: CodingExercise,
        use_skill_library: bool = True,
        synthesizer: Optional[Callable[[CodingExercise, int, str, str], str]] = None,
    ) -> Tuple[bool, int, CrucibleExecutionResult]:
        """Attempt an exercise with up to `max_repair_rounds` traceback-guided repair rounds."""
        self.exercises_attempted += 1
        last_feedback = ""
        last_res: Optional[CrucibleExecutionResult] = None
        prelude = self.library.build_prelude(exercise.prereq_skills) if use_skill_library else ""

        for round_idx in range(1, self.max_repair_rounds + 1):
            if synthesizer is not None:
                raw_cand = synthesizer(exercise, round_idx, last_feedback, prelude)
            else:
                full_prompt = exercise.prompt
                if prelude:
                    full_prompt += f"\nAvailable verified helper functions:\n{prelude}"
                if last_feedback:
                    full_prompt += f"\n[REPAIR_HINT round={round_idx}] Fix error:\n{last_feedback}"
                out = self.coder.infer(full_prompt)
                raw_cand = out.payload

            code, ast_ok, ast_reason = extract_python_block(raw_cand)
            candidate_code = code if ast_ok else raw_cand
            promoted, res = self.library.try_promote(
                exercise,
                candidate_code,
                self.crucible,
                attempts_used=round_idx,
                use_prereqs=use_skill_library,
            )
            last_res = res
            if promoted:
                self.exercises_solved += 1
                if round_idx > 1:
                    self.repairs_succeeded += 1
                return True, round_idx, res
            last_feedback = f"{res.error_type}: {res.traceback_tail or ast_reason}"

        assert last_res is not None
        return False, self.max_repair_rounds, last_res

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        return ModelOutput(
            payload=(
                f"SKILL_RATCHET[skills={len(self.library)}|"
                f"solved={self.exercises_solved}/{self.exercises_attempted}|"
                f"repairs={self.repairs_succeeded}|quarantined={self.library.quarantined}]"
            ),
            confidence=0.95,
            latency_ms=0.08,
            metadata={
                "skills_count": len(self.library),
                "solved": self.exercises_solved,
                "attempted": self.exercises_attempted,
                "repairs_succeeded": self.repairs_succeeded,
                "quarantined": self.library.quarantined,
            },
        )

    def compact_metrics(self) -> Dict[str, Any]:
        return {
            "skills_count": len(self.library),
            "promotions": self.library.promotions,
            "quarantined": self.library.quarantined,
            "exercises_attempted": self.exercises_attempted,
            "exercises_solved": self.exercises_solved,
            "repairs_succeeded": self.repairs_succeeded,
            "max_repair_rounds": self.max_repair_rounds,
        }

    def snapshot(self) -> Dict[str, Any]:
        return {
            "max_repair_rounds": self.max_repair_rounds,
            "exercises_attempted": self.exercises_attempted,
            "exercises_solved": self.exercises_solved,
            "repairs_succeeded": self.repairs_succeeded,
            "library": self.library.snapshot(),
            "crucible": self.crucible.snapshot(),
            "coder": self.coder.snapshot(),
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.max_repair_rounds = int(snap["max_repair_rounds"])
        self.exercises_attempted = int(snap["exercises_attempted"])
        self.exercises_solved = int(snap["exercises_solved"])
        self.repairs_succeeded = int(snap["repairs_succeeded"])
        self.library.restore(snap["library"])
        self.crucible.restore(snap["crucible"])
        self.coder.restore(snap["coder"])


def build_glion_textbook_skill_ratchet(
    seed: int = 7,
    max_repair_rounds: int = 3,
    name: str = "Glion[TextbookSkill-Ratchet]",
) -> Tuple[GlionShell, TextbookSkillRatchet]:
    """Wrap `TextbookSkillRatchet` inside the universal `GlionShell` safety membrane."""
    coder = LocalCoderSocket(OpenWeightEndpointConfig(provider="deterministic_local", seed=seed))
    crucible = SandboxedPythonCrucible(timeout_s=1.0)
    ratchet = TextbookSkillRatchet(coder=coder, crucible=crucible, max_repair_rounds=max_repair_rounds)
    shell = GlionShell(ratchet)
    shell.canonical_name = name
    return shell, ratchet
