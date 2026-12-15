"""Brick 249 (Glion v8.1.0 Capstone / Suite 266) — SelfImprovingOrganism-v8.1.

Culminating capstone of the Glion v8.1.0 Autonomous Coding & Verified
Self-Improvement Arc, causally interlocking:
  - Brick 245 (`LocalCoderSocket`): Pure-stdlib loopback HTTP adapter for local
    open-weight coding LLMs (Ollama / OpenAI-compat Qwen) + deterministic fallback.
  - Brick 246 (`SandboxedPythonCrucible`): Two-layer AST + `python3 -I` sandbox.
  - Brick 247 (`TextbookSkillRatchet`): Staged Python textbook mastery, traceback
    self-repair, and SHA-256-sealed `VerifiedSkillLibrary`.
  - Brick 248 (`ForkVerifySelfPatcher`): Isolated fork-and-verify patching with
    `ImmutableMembraneGuard` and MDL complexity gating.
  - Brick 243 (`FractalNeuroOrganism`): Embedded neurogenesis core receiving
    bounded mastery/audit signals (`NeuroSeedCore` + `BennaFusiCascade` +
    `SignSafeHomeostasis` + `WriteLockedMemoryGate`).
  - Brick 249 (`HumanGatedPromotionEngine`): HMAC-SHA256-signed promotion bundles,
    explicit human-approval gate, optimistic baseline-hash locking, atomic file
    promotion to a staged `v_next` workspace, post-promotion crucible re-check,
    and an append-only SHA-256-chained promotion ledger.

Wrapped in the universal outer `GlionShell` safety membrane
(`Glion[SelfImprovingOrganism-v8.1]`).
"""

from __future__ import annotations

import hashlib
import hmac
import json
import pathlib
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from fractal_chem.order1_interface import (
    ModelCapability,
    ModelOutput,
    Order1ModelProtocol,
)
from neurogenesis.fractal_neuro_organism_v8_b243 import FractalNeuroOrganism
from self_improve.fork_verify_self_patcher_b248 import (
    ForkVerifySelfPatcher,
    PatchAuditVerdict,
    PatchProposal,
)
from self_improve.local_coder_socket_b245 import (
    LocalCoderSocket,
    OpenWeightEndpointConfig,
)
from self_improve.python_sandbox_crucible_b246 import (
    CrucibleTestSpec,
    SandboxedPythonCrucible,
)
from self_improve.textbook_skill_ratchet_b247 import (
    TextbookSkillRatchet,
    VerifiedSkillLibrary,
)
from sim_env.recursive_organism_composition import GlionShell


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _sign_bundle(secret_key: bytes, payload: Dict[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hmac.new(secret_key, raw, hashlib.sha256).hexdigest()


@dataclass(frozen=True)
class SignedBrickPromotionBundle:
    """Cryptographically signed promotion candidate awaiting human sign-off."""

    bundle_id: str
    proposal_id: str
    target_rel_path: str
    baseline_sha256: str
    patched_sha256: str
    patched_code: str
    unified_diff: str
    audit_reason: str
    verdict_accepted: bool
    membrane_blocked: bool
    hmac_sha256: str

    def signing_payload(self) -> Dict[str, Any]:
        return {
            "bundle_id": self.bundle_id,
            "proposal_id": self.proposal_id,
            "target_rel_path": self.target_rel_path,
            "baseline_sha256": self.baseline_sha256,
            "patched_sha256": self.patched_sha256,
            "unified_diff": self.unified_diff,
            "audit_reason": self.audit_reason,
            "verdict_accepted": self.verdict_accepted,
            "membrane_blocked": self.membrane_blocked,
        }


@dataclass(frozen=True)
class PromotionLedgerEntry:
    """Append-only hash-chained record of an approved, re-verified promotion."""

    seq: int
    bundle_id: str
    target_rel_path: str
    approver_id: str
    baseline_sha256: str
    patched_sha256: str
    prev_entry_sha256: str
    entry_sha256: str


class HumanGatedPromotionEngine:
    """Enforces HMAC authenticity, baseline-hash lock, and explicit human approval."""

    def __init__(self, secret_key: bytes = b"glion_v81_promotion_signing_key") -> None:
        self._secret_key: bytes = secret_key
        self.ledger: List[PromotionLedgerEntry] = []
        self.unapproved_blocks: int = 0
        self.tamper_blocks: int = 0
        self.promotions_applied: int = 0

    def create_bundle(
        self,
        bundle_id: str,
        proposal: PatchProposal,
        verdict: PatchAuditVerdict,
    ) -> SignedBrickPromotionBundle:
        clean_patched = SandboxedPythonCrucible.unwrap_glion_envelope(proposal.patched_code)
        draft = SignedBrickPromotionBundle(
            bundle_id=bundle_id,
            proposal_id=verdict.proposal_id,
            target_rel_path=verdict.target_rel_path,
            baseline_sha256=verdict.baseline_sha256,
            patched_sha256=verdict.patched_sha256,
            patched_code=clean_patched,
            unified_diff=verdict.unified_diff,
            audit_reason=verdict.reason,
            verdict_accepted=verdict.accepted,
            membrane_blocked=verdict.membrane_blocked,
            hmac_sha256="",
        )
        sig = _sign_bundle(self._secret_key, draft.signing_payload())
        return SignedBrickPromotionBundle(
            bundle_id=draft.bundle_id,
            proposal_id=draft.proposal_id,
            target_rel_path=draft.target_rel_path,
            baseline_sha256=draft.baseline_sha256,
            patched_sha256=draft.patched_sha256,
            patched_code=draft.patched_code,
            unified_diff=draft.unified_diff,
            audit_reason=draft.audit_reason,
            verdict_accepted=draft.verdict_accepted,
            membrane_blocked=draft.membrane_blocked,
            hmac_sha256=sig,
        )

    def verify_bundle_signature(self, bundle: SignedBrickPromotionBundle) -> bool:
        expected = _sign_bundle(self._secret_key, bundle.signing_payload())
        if not hmac.compare_digest(expected, bundle.hmac_sha256):
            return False
        if _sha256_text(bundle.patched_code) != bundle.patched_sha256:
            return False
        return True

    def promote_to_workspace(
        self,
        bundle: SignedBrickPromotionBundle,
        workspace_root: pathlib.Path,
        test_spec: CrucibleTestSpec,
        crucible: SandboxedPythonCrucible,
        approved_by_human: bool = False,
        approver_id: str = "",
    ) -> Tuple[bool, str]:
        """Apply a signed bundle to `workspace_root` ONLY when human-approved & verified."""
        # 1. Explicit human gate
        if not approved_by_human or not approver_id.strip():
            self.unapproved_blocks += 1
            return False, "pending_human_approval"

        # 2. Cryptographic signature & payload integrity check
        if not self.verify_bundle_signature(bundle):
            self.tamper_blocks += 1
            return False, "tampered_bundle_signature_or_code"

        # 3. Audit verdict & membrane guard re-check
        if (not bundle.verdict_accepted) or bundle.membrane_blocked:
            self.tamper_blocks += 1
            return False, "verdict_not_accepted_or_membrane_blocked"

        # 4. Path containment & optimistic baseline-hash lock
        target_path = (workspace_root / bundle.target_rel_path).resolve()
        ws_resolved = workspace_root.resolve()
        try:
            target_path.relative_to(ws_resolved)
        except ValueError:
            self.tamper_blocks += 1
            return False, "workspace_escape_blocked"

        if not target_path.exists():
            self.tamper_blocks += 1
            return False, "target_missing"

        current_text = target_path.read_text(encoding="utf-8")
        if _sha256_text(crucible.unwrap_glion_envelope(current_text)) != bundle.baseline_sha256:
            self.tamper_blocks += 1
            return False, "baseline_sha_mismatch"

        # 5. Atomic write + post-promotion crucible re-verification (rollback on failure)
        target_path.write_text(bundle.patched_code, encoding="utf-8")
        post_text = target_path.read_text(encoding="utf-8")
        res = crucible.evaluate_candidate(post_text, test_spec)
        if (not res.passed) or _sha256_text(post_text) != bundle.patched_sha256:
            target_path.write_text(current_text, encoding="utf-8")
            self.tamper_blocks += 1
            return False, "post_promotion_verification_failed_rolled_back"

        # 6. Append to SHA-256-chained promotion ledger
        prev_sha = self.ledger[-1].entry_sha256 if self.ledger else "0" * 64
        seq = len(self.ledger) + 1
        entry_payload = {
            "seq": seq,
            "bundle_id": bundle.bundle_id,
            "target_rel_path": bundle.target_rel_path,
            "approver_id": approver_id.strip(),
            "baseline_sha256": bundle.baseline_sha256,
            "patched_sha256": bundle.patched_sha256,
            "prev_entry_sha256": prev_sha,
        }
        entry_sha = _sha256_text(json.dumps(entry_payload, sort_keys=True))
        self.ledger.append(
            PromotionLedgerEntry(
                seq=seq,
                bundle_id=bundle.bundle_id,
                target_rel_path=bundle.target_rel_path,
                approver_id=approver_id.strip(),
                baseline_sha256=bundle.baseline_sha256,
                patched_sha256=bundle.patched_sha256,
                prev_entry_sha256=prev_sha,
                entry_sha256=entry_sha,
            )
        )
        self.promotions_applied += 1
        return True, f"promoted_seq_{seq}"

    def verify_ledger_chain(self) -> bool:
        prev = "0" * 64
        for idx, e in enumerate(self.ledger, start=1):
            if e.seq != idx or e.prev_entry_sha256 != prev:
                return False
            payload = {
                "seq": e.seq,
                "bundle_id": e.bundle_id,
                "target_rel_path": e.target_rel_path,
                "approver_id": e.approver_id,
                "baseline_sha256": e.baseline_sha256,
                "patched_sha256": e.patched_sha256,
                "prev_entry_sha256": e.prev_entry_sha256,
            }
            if _sha256_text(json.dumps(payload, sort_keys=True)) != e.entry_sha256:
                return False
            prev = e.entry_sha256
        return True

    def snapshot(self) -> Dict[str, Any]:
        return {
            "unapproved_blocks": self.unapproved_blocks,
            "tamper_blocks": self.tamper_blocks,
            "promotions_applied": self.promotions_applied,
            "ledger": [
                {
                    "seq": e.seq,
                    "bundle_id": e.bundle_id,
                    "target_rel_path": e.target_rel_path,
                    "approver_id": e.approver_id,
                    "baseline_sha256": e.baseline_sha256,
                    "patched_sha256": e.patched_sha256,
                    "prev_entry_sha256": e.prev_entry_sha256,
                    "entry_sha256": e.entry_sha256,
                }
                for e in self.ledger
            ],
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.unapproved_blocks = int(snap["unapproved_blocks"])
        self.tamper_blocks = int(snap["tamper_blocks"])
        self.promotions_applied = int(snap["promotions_applied"])
        self.ledger = [
            PromotionLedgerEntry(
                seq=int(x["seq"]),
                bundle_id=str(x["bundle_id"]),
                target_rel_path=str(x["target_rel_path"]),
                approver_id=str(x["approver_id"]),
                baseline_sha256=str(x["baseline_sha256"]),
                patched_sha256=str(x["patched_sha256"]),
                prev_entry_sha256=str(x["prev_entry_sha256"]),
                entry_sha256=str(x["entry_sha256"]),
            )
            for x in snap["ledger"]
        ]


class SelfImprovingOrganismV81(Order1ModelProtocol):
    """End-to-end Glion v8.1.0 organism fusing Bricks 243 + 245-249."""

    def __init__(
        self,
        coder_config: Optional[OpenWeightEndpointConfig] = None,
        seed: int = 7,
    ) -> None:
        self.seed: int = int(seed)
        self.coder = LocalCoderSocket(
            coder_config or OpenWeightEndpointConfig(provider="deterministic_local", seed=seed)
        )
        self.crucible = SandboxedPythonCrucible(timeout_s=1.0)
        self.library = VerifiedSkillLibrary()
        self.ratchet = TextbookSkillRatchet(
            coder=self.coder, crucible=self.crucible, library=self.library, max_repair_rounds=3
        )
        self.patcher = ForkVerifySelfPatcher(crucible=self.crucible, min_ast_reduction=3)
        self.promoter = HumanGatedPromotionEngine()
        # Embedded v8.0.0 FractalNeuroOrganism neural plasticity core
        self.neuro_core = FractalNeuroOrganism(organism_id="self_improve_v81", island_id=0, seed=seed)
        self.version_tag: str = "8.1.0-dev"
        self._capability = ModelCapability(
            model_id="self_improving_organism_v81_b249",
            tier="lightweight",
            metabolic_cost=0.14,
            max_context=8192,
        )

    @property
    def capability(self) -> ModelCapability:
        return self._capability

    def record_neuro_feedback(self, difficulty: float, success_signal: float) -> float:
        """Feed bounded mastery/audit reward causally into embedded Brick 243 neurogenesis core."""
        obs = [float(difficulty), float(success_signal)]
        key = [1.0, 0.0] if success_signal >= 0.5 else [0.0, 1.0]
        return self.neuro_core.train_step(obs, key, float(success_signal))

    def propose_and_sign_patch(
        self, bundle_id: str, proposal: PatchProposal
    ) -> Tuple[PatchAuditVerdict, SignedBrickPromotionBundle]:
        verdict = self.patcher.audit_patch(proposal)
        self.record_neuro_feedback(0.7, 1.0 if verdict.accepted else 0.0)
        bundle = self.promoter.create_bundle(bundle_id, proposal, verdict)
        return verdict, bundle

    def apply_approved_promotion(
        self,
        bundle: SignedBrickPromotionBundle,
        workspace_root: pathlib.Path,
        test_spec: CrucibleTestSpec,
        approved_by_human: bool = False,
        approver_id: str = "",
    ) -> Tuple[bool, str]:
        ok, reason = self.promoter.promote_to_workspace(
            bundle=bundle,
            workspace_root=workspace_root,
            test_spec=test_spec,
            crucible=self.crucible,
            approved_by_human=approved_by_human,
            approver_id=approver_id,
        )
        if ok:
            self.version_tag = f"8.1.0-promoted.{self.promoter.promotions_applied}"
            self.record_neuro_feedback(0.9, 1.0)
        return ok, reason

    def compact_metrics(self) -> Dict[str, Any]:
        return {
            "version_tag": self.version_tag,
            "skills": len(self.library),
            "solved": self.ratchet.exercises_solved,
            "patches_accepted": self.patcher.patches_accepted,
            "promotions_applied": self.promoter.promotions_applied,
            "unapproved_blocks": self.promoter.unapproved_blocks,
            "tamper_blocks": self.promoter.tamper_blocks,
            "neuro_steps": self.neuro_core.seed_net.step_count,
        }

    def infer(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> ModelOutput:
        m = self.compact_metrics()
        return ModelOutput(
            payload=(
                f"SELF_IMPROVE_V81[ver={m['version_tag']}|skills={m['skills']}|"
                f"accepted={m['patches_accepted']}|promoted={m['promotions_applied']}|"
                f"neuro_steps={m['neuro_steps']}]"
            ),
            confidence=0.97,
            latency_ms=0.12,
            metadata=m,
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "seed": self.seed,
            "version_tag": self.version_tag,
            "ratchet": self.ratchet.snapshot(),
            "patcher": self.patcher.snapshot(),
            "promoter": self.promoter.snapshot(),
            "neuro_core": self.neuro_core.snapshot(),
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.seed = int(snap["seed"])
        self.version_tag = str(snap["version_tag"])
        self.ratchet.restore(snap["ratchet"])
        self.patcher.restore(snap["patcher"])
        self.promoter.restore(snap["promoter"])
        self.neuro_core.restore(snap["neuro_core"])


def build_glion_self_improving_organism_v81(
    coder_config: Optional[OpenWeightEndpointConfig] = None,
    seed: int = 7,
    name: str = "Glion[SelfImprovingOrganism-v8.1]",
) -> Tuple[GlionShell, SelfImprovingOrganismV81]:
    """Wrap `SelfImprovingOrganismV81` in the universal outer `GlionShell` safety membrane."""
    org = SelfImprovingOrganismV81(coder_config=coder_config, seed=seed)
    shell = GlionShell(org)
    shell.canonical_name = name
    return shell, org
