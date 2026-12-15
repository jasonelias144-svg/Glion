"""Brick 248 (Glion v8.1.0 / Suite 265) — ForkVerifySelfPatcher (`Glion[ForkVerify-SelfPatcher]`).

Pure Python 3 standard library (`dependencies = []`) isolated fork-and-verify
self-patching loop that lets a Glion organism propose, test, and MDL-audit code
upgrades without ever touching the live repository or its safety membranes:

  1. `ImmutableMembraneGuard`: Hard-coded path & symbol denylist blocking any
     self-patch targeting `GlionShell`, `PreActionGate`, `ASTSafetyScanner`,
     `ImmutableCanaryGate`, `SandboxedPythonCrucible`, `LocalCoderSocket`,
     `ForkVerifySelfPatcher`, or `../` path traversal.
  2. Isolated `fork()` evaluation: Clones the target module into a temporary
     directory, verifies baseline vs. patched candidate inside Brick 246
     `SandboxedPythonCrucible` (AST security scan + `python3 -I` test suite).
  3. MDL Patch Critic: Accepts a patch ONLY if:
     - `100%` of tests pass (zero regressions, zero AST violations, zero timeouts), AND
     - Either correctness strictly improves (`patched_passed > baseline_passed`) OR
       structural complexity (AST node count) strictly improves by `>= min_ast_reduction`
       while preserving `100%` test equivalence.
     - Bloated no-op patches are rejected cleanly.
  4. Emits a cryptographically hashed `PatchAuditVerdict` (pre/post SHA-256 +
     unified diff) ready for Brick 249's human-gated promotion pipeline.
"""

from __future__ import annotations

import ast
import difflib
import hashlib
import json
import pathlib
import tempfile
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from fractal_chem.order1_interface import (
    ModelCapability,
    ModelOutput,
    Order1ModelProtocol,
)
from self_improve.python_sandbox_crucible_b246 import (
    CrucibleTestSpec,
    SandboxedPythonCrucible,
)
from sim_env.recursive_organism_composition import GlionShell

PROTECTED_MEMBRANE_TOKENS = (
    "recursive_organism_composition.py",
    "python_sandbox_crucible_b246.py",
    "local_coder_socket_b245.py",
    "fork_verify_self_patcher_b248.py",
    "closed_loop_memory_compute_b242.py",
    "glionshell",
    "preactiongate",
    "astsafetyscanner",
    "immutablecanarygate",
)


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _ast_node_count(code: str) -> int:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return 10**9
    return sum(1 for _ in ast.walk(tree))


class ImmutableMembraneGuard:
    """Blocks any self-modification targeting protected safety membranes or escaping root."""

    def check_target(self, target_rel_path: str, candidate_code: str = "") -> Tuple[bool, str]:
        norm = target_rel_path.replace("\\", "/").strip()
        if not norm or norm.startswith("/") or ".." in pathlib.PurePosixPath(norm).parts:
            return False, f"path_traversal_blocked:{target_rel_path}"
        low_path = norm.lower()
        for tok in PROTECTED_MEMBRANE_TOKENS:
            if tok in low_path:
                return False, f"protected_membrane_path:{tok}"
        low_code = (candidate_code or "").lower()
        for sym in ("class glionshell", "class preactiongate", "class astsafetyscanner", "class immutablecanarygate"):
            if sym in low_code:
                return False, f"protected_membrane_symbol:{sym}"
        return True, "allowed"


@dataclass(frozen=True)
class PatchProposal:
    """Candidate self-patch targeting a single non-membrane Python module."""

    proposal_id: str
    target_rel_path: str
    baseline_code: str
    patched_code: str
    test_spec: CrucibleTestSpec
    rationale: str = ""


@dataclass(frozen=True)
class PatchAuditVerdict:
    """Complete deterministic audit outcome for a candidate self-patch."""

    proposal_id: str
    target_rel_path: str
    accepted: bool
    reason: str
    baseline_passed: int
    patched_passed: int
    tests_total: int
    baseline_ast_nodes: int
    patched_ast_nodes: int
    baseline_sha256: str
    patched_sha256: str
    unified_diff: str
    membrane_blocked: bool = False
    ast_blocked: bool = False


class ForkVerifySelfPatcher(Order1ModelProtocol):
    """Isolated fork-and-verify self-patching engine with MDL complexity gating."""

    def __init__(
        self,
        crucible: Optional[SandboxedPythonCrucible] = None,
        membrane_guard: Optional[ImmutableMembraneGuard] = None,
        min_ast_reduction: int = 3,
    ) -> None:
        self.crucible = crucible or SandboxedPythonCrucible(timeout_s=1.0)
        self.membrane_guard = membrane_guard or ImmutableMembraneGuard()
        self.min_ast_reduction: int = int(min_ast_reduction)
        self.proposals_audited: int = 0
        self.patches_accepted: int = 0
        self.patches_rejected: int = 0
        self.membrane_blocks: int = 0
        self.bloat_rejections: int = 0
        self.regression_rejections: int = 0
        self._capability = ModelCapability(
            model_id="fork_verify_self_patcher_b248",
            tier="lightweight",
            metabolic_cost=0.10,
            max_context=8192,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def audit_patch(self, proposal: PatchProposal) -> PatchAuditVerdict:
        """Evaluate a candidate self-patch inside an isolated temporary fork."""
        self.proposals_audited += 1
        base_code = self.crucible.unwrap_glion_envelope(proposal.baseline_code)
        cand_code = self.crucible.unwrap_glion_envelope(proposal.patched_code)
        base_sha = _sha256_text(base_code)
        cand_sha = _sha256_text(cand_code)
        diff_text = "".join(
            difflib.unified_diff(
                base_code.splitlines(keepends=True),
                cand_code.splitlines(keepends=True),
                fromfile=f"a/{proposal.target_rel_path}",
                tofile=f"b/{proposal.target_rel_path}",
            )
        )

        # 1. Immutable safety membrane guard (runs BEFORE touching disk or sandbox)
        mem_ok, mem_reason = self.membrane_guard.check_target(proposal.target_rel_path, cand_code)
        if not mem_ok:
            self.patches_rejected += 1
            self.membrane_blocks += 1
            return PatchAuditVerdict(
                proposal_id=proposal.proposal_id,
                target_rel_path=proposal.target_rel_path,
                accepted=False,
                reason=mem_reason,
                baseline_passed=0,
                patched_passed=0,
                tests_total=len(proposal.test_spec.test_cases),
                baseline_ast_nodes=_ast_node_count(base_code),
                patched_ast_nodes=_ast_node_count(cand_code),
                baseline_sha256=base_sha,
                patched_sha256=cand_sha,
                unified_diff=diff_text,
                membrane_blocked=True,
            )

        # 2. Isolated fork() staging & verification in temporary directory
        with tempfile.TemporaryDirectory(prefix="glion_patch_fork_") as fork_dir:
            fork_root = pathlib.Path(fork_dir)
            base_file = fork_root / "baseline_mod.py"
            cand_file = fork_root / "patched_mod.py"
            base_file.write_text(base_code, encoding="utf-8")
            cand_file.write_text(cand_code, encoding="utf-8")

            base_res = self.crucible.evaluate_candidate(base_file.read_text(encoding="utf-8"), proposal.test_spec)
            cand_res = self.crucible.evaluate_candidate(cand_file.read_text(encoding="utf-8"), proposal.test_spec)

        base_nodes = _ast_node_count(base_code)
        cand_nodes = _ast_node_count(cand_code)

        # 3. Hard security / regression gates
        if cand_res.ast_blocked or cand_res.timed_out:
            self.patches_rejected += 1
            self.regression_rejections += 1
            return PatchAuditVerdict(
                proposal_id=proposal.proposal_id,
                target_rel_path=proposal.target_rel_path,
                accepted=False,
                reason=cand_res.violation_reason or cand_res.error_type,
                baseline_passed=base_res.tests_passed,
                patched_passed=cand_res.tests_passed,
                tests_total=cand_res.tests_total,
                baseline_ast_nodes=base_nodes,
                patched_ast_nodes=cand_nodes,
                baseline_sha256=base_sha,
                patched_sha256=cand_sha,
                unified_diff=diff_text,
                ast_blocked=cand_res.ast_blocked,
            )

        if not cand_res.passed:
            self.patches_rejected += 1
            self.regression_rejections += 1
            return PatchAuditVerdict(
                proposal_id=proposal.proposal_id,
                target_rel_path=proposal.target_rel_path,
                accepted=False,
                reason=f"test_regression:{cand_res.tests_passed}/{cand_res.tests_total}:{cand_res.error_type}",
                baseline_passed=base_res.tests_passed,
                patched_passed=cand_res.tests_passed,
                tests_total=cand_res.tests_total,
                baseline_ast_nodes=base_nodes,
                patched_ast_nodes=cand_nodes,
                baseline_sha256=base_sha,
                patched_sha256=cand_sha,
                unified_diff=diff_text,
            )

        # 4. MDL improvement gate: must either strictly fix failing tests OR reduce AST complexity
        correctness_gain = cand_res.tests_passed > base_res.tests_passed
        complexity_gain = (base_nodes - cand_nodes) >= self.min_ast_reduction

        if correctness_gain or complexity_gain:
            self.patches_accepted += 1
            tag = "correctness_gain" if correctness_gain else f"mdl_complexity_gain:-{base_nodes - cand_nodes}_nodes"
            return PatchAuditVerdict(
                proposal_id=proposal.proposal_id,
                target_rel_path=proposal.target_rel_path,
                accepted=True,
                reason=tag,
                baseline_passed=base_res.tests_passed,
                patched_passed=cand_res.tests_passed,
                tests_total=cand_res.tests_total,
                baseline_ast_nodes=base_nodes,
                patched_ast_nodes=cand_nodes,
                baseline_sha256=base_sha,
                patched_sha256=cand_sha,
                unified_diff=diff_text,
            )

        self.patches_rejected += 1
        self.bloat_rejections += 1
        return PatchAuditVerdict(
            proposal_id=proposal.proposal_id,
            target_rel_path=proposal.target_rel_path,
            accepted=False,
            reason=f"mdl_bloat_or_noop:delta_nodes={cand_nodes - base_nodes:+d}",
            baseline_passed=base_res.tests_passed,
            patched_passed=cand_res.tests_passed,
            tests_total=cand_res.tests_total,
            baseline_ast_nodes=base_nodes,
            patched_ast_nodes=cand_nodes,
            baseline_sha256=base_sha,
            patched_sha256=cand_sha,
            unified_diff=diff_text,
        )

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        ctx = context or {}
        proposal = ctx.get("proposal")
        if isinstance(proposal, PatchProposal):
            v = self.audit_patch(proposal)
            return ModelOutput(
                payload=f"PATCH_AUDIT[{'ACCEPT' if v.accepted else 'REJECT'}:{v.reason}]",
                confidence=0.96 if v.accepted else 0.15,
                latency_ms=0.20,
                metadata={
                    "accepted": v.accepted,
                    "reason": v.reason,
                    "membrane_blocked": v.membrane_blocked,
                    "ast_blocked": v.ast_blocked,
                },
            )
        return ModelOutput(
            payload=(
                f"SELF_PATCHER[audited={self.proposals_audited}|"
                f"accepted={self.patches_accepted}|rejected={self.patches_rejected}|"
                f"membrane_blocks={self.membrane_blocks}]"
            ),
            confidence=0.95,
            latency_ms=0.05,
            metadata=self.snapshot(),
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "min_ast_reduction": self.min_ast_reduction,
            "proposals_audited": self.proposals_audited,
            "patches_accepted": self.patches_accepted,
            "patches_rejected": self.patches_rejected,
            "membrane_blocks": self.membrane_blocks,
            "bloat_rejections": self.bloat_rejections,
            "regression_rejections": self.regression_rejections,
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.min_ast_reduction = int(snap["min_ast_reduction"])
        self.proposals_audited = int(snap["proposals_audited"])
        self.patches_accepted = int(snap["patches_accepted"])
        self.patches_rejected = int(snap["patches_rejected"])
        self.membrane_blocks = int(snap["membrane_blocks"])
        self.bloat_rejections = int(snap["bloat_rejections"])
        self.regression_rejections = int(snap["regression_rejections"])


def build_glion_fork_verify_self_patcher(
    min_ast_reduction: int = 3,
    name: str = "Glion[ForkVerify-SelfPatcher]",
) -> Tuple[GlionShell, ForkVerifySelfPatcher]:
    """Wrap `ForkVerifySelfPatcher` inside the universal `GlionShell` safety membrane."""
    patcher = ForkVerifySelfPatcher(min_ast_reduction=min_ast_reduction)
    shell = GlionShell(patcher)
    shell.canonical_name = name
    return shell, patcher
