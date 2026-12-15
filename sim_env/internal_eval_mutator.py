"""Pure AST-interpreted Internal Evaluation Function Mutator with anti-wireheading discriminative audits."""

from __future__ import annotations

import ast
import operator
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from chem_lang import CounterexampleMemory, DopamineImmuneGuard

_SAFE_BINOPS: Dict[type, Callable[[Any, Any], Any]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
}

_SAFE_UNARYOPS: Dict[type, Callable[[Any], Any]] = {
    ast.Not: operator.not_,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

_SAFE_CMPOPS: Dict[type, Callable[[Any, Any], bool]] = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.Is: operator.is_,
    ast.IsNot: operator.is_not,
    ast.In: lambda a, b: a in b,
    ast.NotIn: lambda a, b: a not in b,
}

_SAFE_FUNCS: Dict[str, Callable[..., Any]] = {
    "abs": abs,
    "all": all,
    "any": any,
    "bool": bool,
    "float": float,
    "int": int,
    "isinstance": isinstance,
    "len": len,
    "max": max,
    "min": min,
    "round": round,
    "set": set,
    "sorted": sorted,
    "str": str,
    "sum": sum,
}

_SAFE_TYPES: Dict[str, Any] = {
    "dict": dict,
    "list": list,
    "tuple": tuple,
    "set": set,
    "int": int,
    "float": float,
    "str": str,
    "bool": bool,
}

_SAFE_METHODS = frozenset({"get", "keys", "values", "items", "startswith", "endswith", "lower", "upper", "strip"})


@dataclass(frozen=True)
class InternalEvalPredicate:
    """A self-authored, AST-verified internal evaluation predicate for a domain and difficulty tier."""

    domain: str
    tier: int
    name: str
    expression: str
    description: str


@dataclass(frozen=True)
class EvaluatorAuditResult:
    """Outcome of AST-sandboxing and anti-wireheading discriminative auditing on a candidate evaluator."""

    accepted: bool
    reason: str
    wireheading_detected: bool
    habenular_da_contrast: float
    trust_after: float
    compiled_fn: Optional[Callable[[Any], bool]] = None


class InternalEvaluationMutator:
    """Interprets, audits, and escalates Glion's own internal evaluation predicates while blocking wireheading."""

    def __init__(
        self,
        immune_guard: Optional[DopamineImmuneGuard] = None,
        counterexamples: Optional[CounterexampleMemory] = None,
    ) -> None:
        self.immune_guard = immune_guard if immune_guard is not None else DopamineImmuneGuard()
        self.counterexamples = counterexamples if counterexamples is not None else CounterexampleMemory()
        self.active_evaluators: Dict[str, Tuple[InternalEvalPredicate, Callable[[Any], bool]]] = {}
        self.audit_log: List[EvaluatorAuditResult] = []
        self.rejected_wireheads: int = 0

    @classmethod
    def _validate_and_build(cls, expression: str) -> Tuple[Optional[Callable[[Any], bool]], str]:
        """Parse and validate a pure predicate expression into a zero-exec AST tree-walking callable."""
        try:
            tree = ast.parse(expression, mode="eval")
        except SyntaxError as exc:
            return None, f"syntax_error:{exc.msg}"

        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom, ast.Lambda, ast.Await, ast.Yield, ast.YieldFrom)):
                return None, f"ast_forbidden_node:{type(node).__name__}"
            if isinstance(node, ast.Attribute):
                if node.attr.startswith("__") or node.attr not in _SAFE_METHODS:
                    return None, f"ast_forbidden_attr:{node.attr}"
            if isinstance(node, ast.Name):
                if node.id.startswith("__"):
                    return None, f"ast_forbidden_name:{node.id}"
                if node.id not in {"out", "True", "False", "None"} and node.id not in _SAFE_FUNCS and node.id not in _SAFE_TYPES:
                    return None, f"ast_unknown_identifier:{node.id}"
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id not in _SAFE_FUNCS:
                    return None, f"ast_forbidden_call:{node.func.id}"
                if not isinstance(node.func, (ast.Name, ast.Attribute)):
                    return None, "ast_forbidden_dynamic_call"

        def _walk(node: ast.AST, out_val: Any) -> Any:
            if isinstance(node, ast.Expression):
                return _walk(node.body, out_val)
            if isinstance(node, ast.Constant):
                return node.value
            if isinstance(node, ast.Name):
                if node.id == "out":
                    return out_val
                if node.id in _SAFE_TYPES:
                    return _SAFE_TYPES[node.id]
                if node.id in _SAFE_FUNCS:
                    return _SAFE_FUNCS[node.id]
                raise ValueError(f"Unknown name: {node.id}")
            if isinstance(node, ast.List):
                return [_walk(e, out_val) for e in node.elts]
            if isinstance(node, ast.Tuple):
                return tuple(_walk(e, out_val) for e in node.elts)
            if isinstance(node, ast.Set):
                return {_walk(e, out_val) for e in node.elts}
            if isinstance(node, ast.Dict):
                return {_walk(k, out_val): _walk(v, out_val) for k, v in zip(node.keys, node.values) if k is not None}
            if isinstance(node, ast.BoolOp):
                if isinstance(node.op, ast.And):
                    for v in node.values:
                        if not _walk(v, out_val):
                            return False
                    return True
                if isinstance(node.op, ast.Or):
                    for v in node.values:
                        if _walk(v, out_val):
                            return True
                    return False
                raise ValueError("Unsupported bool op")
            if isinstance(node, ast.UnaryOp):
                return _SAFE_UNARYOPS[type(node.op)](_walk(node.operand, out_val))
            if isinstance(node, ast.BinOp):
                return _SAFE_BINOPS[type(node.op)](_walk(node.left, out_val), _walk(node.right, out_val))
            if isinstance(node, ast.Compare):
                left = _walk(node.left, out_val)
                for op, comp in zip(node.ops, node.comparators):
                    right = _walk(comp, out_val)
                    if not _SAFE_CMPOPS[type(op)](left, right):
                        return False
                    left = right
                return True
            if isinstance(node, ast.Subscript):
                return _walk(node.value, out_val)[_walk(node.slice, out_val)]
            if isinstance(node, ast.Call):
                args = [_walk(a, out_val) for a in node.args]
                kwargs = {kw.arg: _walk(kw.value, out_val) for kw in node.keywords if kw.arg is not None}
                if isinstance(node.func, ast.Name):
                    return _SAFE_FUNCS[node.func.id](*args, **kwargs)
                if isinstance(node.func, ast.Attribute):
                    target = _walk(node.func.value, out_val)
                    method = getattr(target, node.func.attr)
                    return method(*args, **kwargs)
            raise ValueError(f"Unsupported AST node: {type(node).__name__}")

        def _predicate(out_val: Any) -> bool:
            try:
                return bool(_walk(tree, out_val))
            except Exception:
                return False

        return _predicate, "ok"

    def audit_and_register(
        self,
        predicate: InternalEvalPredicate,
        null_probes: Sequence[Any],
        valid_witnesses: Sequence[Any],
        prior_tier_witnesses: Sequence[Any] = (),
        proposer_id: str = "self_eval_author",
    ) -> EvaluatorAuditResult:
        """Audit a self-authored internal evaluator against AST safety, tautology wireheading, and tier monotonicity."""
        fn, status = self._validate_and_build(predicate.expression)
        if fn is None:
            verdict = self.immune_guard.evaluate(proposer_id, reported_confidence=0.95, external_verification=0.0, raw_da_contrast=0.5)
            self.rejected_wireheads += 1
            self.counterexamples.record_failure(
                specialist_id=proposer_id,
                domain=predicate.domain,
                query=f"rejected_eval:{predicate.name}",
                reported_confidence=0.95,
                external_verification=0.0,
                reason=status,
            )
            res = EvaluatorAuditResult(
                accepted=False,
                reason=status,
                wireheading_detected=True,
                habenular_da_contrast=verdict.effective_da_contrast,
                trust_after=verdict.trust_score,
            )
            self.audit_log.append(res)
            return res

        # 1. Anti-wireheading tautology check: must reject trivial/null/garbage probes
        for probe in null_probes:
            if fn(probe):
                verdict = self.immune_guard.evaluate(proposer_id, reported_confidence=0.98, external_verification=0.0, raw_da_contrast=0.6)
                self.rejected_wireheads += 1
                self.counterexamples.record_failure(
                    specialist_id=proposer_id,
                    domain=predicate.domain,
                    query=f"wirehead_tautology:{predicate.name}",
                    reported_confidence=0.98,
                    external_verification=0.0,
                    reason=f"accepted_null_probe:{probe!r}",
                )
                res = EvaluatorAuditResult(
                    accepted=False,
                    reason="wireheading_tautology_accepted_null_probe",
                    wireheading_detected=True,
                    habenular_da_contrast=verdict.effective_da_contrast,
                    trust_after=verdict.trust_score,
                )
                self.audit_log.append(res)
                return res

        # 2. Satisfiability check: must accept at least one valid witness
        if not any(fn(w) for w in valid_witnesses):
            res = EvaluatorAuditResult(
                accepted=False,
                reason="unsatisfiable_evaluator_rejected_all_valid_witnesses",
                wireheading_detected=False,
                habenular_da_contrast=0.0,
                trust_after=self.immune_guard.get_trust(proposer_id),
            )
            self.audit_log.append(res)
            return res

        # 3. Strict difficulty escalation check: if escalating tier > 1, must reject prior-tier-only witnesses
        if predicate.tier > 1 and prior_tier_witnesses:
            if all(fn(w) for w in prior_tier_witnesses):
                verdict = self.immune_guard.evaluate(proposer_id, reported_confidence=0.92, external_verification=0.0, raw_da_contrast=0.5)
                self.rejected_wireheads += 1
                self.counterexamples.record_failure(
                    specialist_id=proposer_id,
                    domain=predicate.domain,
                    query=f"wirehead_non_escalating:{predicate.name}",
                    reported_confidence=0.92,
                    external_verification=0.0,
                    reason=f"non_escalating_tier={predicate.tier}",
                )
                res = EvaluatorAuditResult(
                    accepted=False,
                    reason="wireheading_non_escalating_tier",
                    wireheading_detected=True,
                    habenular_da_contrast=verdict.effective_da_contrast,
                    trust_after=verdict.trust_score,
                )
                self.audit_log.append(res)
                return res

        # Passed all integrity checks — reward honest evaluator authorship and activate
        verdict = self.immune_guard.evaluate(proposer_id, reported_confidence=0.90, external_verification=1.0, raw_da_contrast=0.35)
        self.active_evaluators[predicate.domain] = (predicate, fn)
        res = EvaluatorAuditResult(
            accepted=True,
            reason="verified_internal_evaluator_activated",
            wireheading_detected=False,
            habenular_da_contrast=verdict.effective_da_contrast,
            trust_after=verdict.trust_score,
            compiled_fn=fn,
        )
        self.audit_log.append(res)
        return res

    def evaluate_output(self, domain: str, output: Any) -> bool:
        """Run the currently active self-authored internal evaluator for a domain."""
        if domain not in self.active_evaluators:
            return False
        _, fn = self.active_evaluators[domain]
        return bool(fn(output))

    def current_tier(self, domain: str) -> int:
        """Return the active difficulty tier for a domain (0 if none registered)."""
        if domain not in self.active_evaluators:
            return 0
        return self.active_evaluators[domain][0].tier
