"""TastePassportTransferEngine: HMAC-SHA256 Signed Taste Passports & Cross-Domain Tempered Prior Transfer."""

from __future__ import annotations

import hashlib
import hmac
import json
import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from model_avatar.cocreation_studio import CoCreationStudioEngine, HumanCritiqueDirective
from model_avatar.theory_practice_mastery import CreativeFormSpec


@dataclass(frozen=True)
class DomainTransferResult:
    """Comparison of Warm Signed-Passport Transfer vs. Cold Start in a new creative domain."""

    target_domain: str
    cold_initial_kl: float
    warm_initial_kl: float
    kl_reduction_pct: float
    cold_first_draft_taste: float
    warm_first_draft_taste: float
    warm_start_gain: float
    cold_post_round1_kl: float
    warm_post_round1_kl: float
    veto_history_preserved: bool


@dataclass(frozen=True)
class TastePassportTransferReport:
    """Audit report for Signed Taste Passport integrity and cross-domain creative transfer."""

    creator_id: str
    source_domain: str
    source_final_weights: Tuple[float, float, float, float]
    same_domain_exact_restore: bool
    tampered_weights_blocked: bool
    wiped_veto_blocked: bool
    wrong_key_blocked: bool
    domains_transferred: int
    mean_kl_reduction_pct: float
    mean_warm_start_gain: float
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    domain_results: Tuple[Dict[str, Any], ...]


class TastePassportTransferEngine:
    """Cryptographically seals calibrated 4D taste vectors and transfers them across creative domains.

    Uses HMAC-SHA256 over canonical JSON payloads to prevent weight forging or firewall-history
    erasure, and applies geometric-mean tempering toward the uniform simplex prior on cross-domain
    entry so core creator sensibility transfers immediately without overfitting to the source domain.
    """

    @staticmethod
    def _canonical_bytes(payload: Dict[str, Any]) -> bytes:
        return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")

    @classmethod
    def _sign(cls, payload: Dict[str, Any], signing_secret: str) -> str:
        if not signing_secret:
            raise ValueError("signing_secret must be non-empty.")
        return hmac.new(
            signing_secret.encode("utf-8"),
            cls._canonical_bytes(payload),
            hashlib.sha256,
        ).hexdigest()

    @staticmethod
    def temper_weights(
        source_weights: Sequence[float],
        alpha: float = 0.78,
    ) -> Tuple[float, float, float, float]:
        """Compute tempered geometric-mean prior: w_i^alpha * (0.25)^(1 - alpha), normalized on simplex."""
        a = max(0.0, min(1.0, float(alpha)))
        uniform = 0.25
        raw = [
            (max(1e-6, float(w)) ** a) * (uniform ** (1.0 - a))
            for w in source_weights
        ]
        total = sum(raw)
        return (raw[0] / total, raw[1] / total, raw[2] / total, raw[3] / total)

    @classmethod
    def export_taste_passport(
        cls,
        creator_id: str,
        source_domain: str,
        studio: CoCreationStudioEngine,
        signing_secret: str,
    ) -> Dict[str, Any]:
        """Seal a calibrated CoCreationStudioEngine's 4D taste weights and firewall history."""
        payload = {
            "schema": "glion.taste_passport.v1",
            "creator_id": str(creator_id),
            "source_domain": str(source_domain),
            "weights": [round(float(w), 6) for w in studio.weights],
            "rounds_calibrated": len(studio._history),
            "unsafe_promotions_vetoed": int(studio._unsafe_vetoes),
        }
        return {
            "payload": payload,
            "signature_hmac_sha256": cls._sign(payload, signing_secret),
        }

    @classmethod
    def verify_and_import_passport(
        cls,
        passport: Dict[str, Any],
        target_domain: str,
        signing_secret: str,
        transfer_alpha: float = 0.78,
    ) -> Tuple[Tuple[float, float, float, float], int]:
        """Verify HMAC-SHA256 integrity and return (imported_weights, preserved_veto_count)."""
        if "payload" not in passport or "signature_hmac_sha256" not in passport:
            raise ValueError("Malformed taste passport envelope.")
        payload = passport["payload"]
        expected = cls._sign(payload, signing_secret)
        provided = str(passport["signature_hmac_sha256"])
        if not hmac.compare_digest(expected, provided):
            raise ValueError("Taste passport signature verification failed (tampered or wrong key).")

        weights = payload["weights"]
        if len(weights) != 4:
            raise ValueError("Taste passport weights must have length 4.")
        same_domain = str(payload["source_domain"]) == str(target_domain)
        effective_alpha = 1.0 if same_domain else float(transfer_alpha)
        imported = cls.temper_weights(weights, alpha=effective_alpha)
        return imported, int(payload["unsafe_promotions_vetoed"])

    @classmethod
    def run_cross_domain_benchmark(
        cls,
        creator_id: str = "creator_alpha",
        signing_secret: str = "glion_taste_v26_secret_key",
    ) -> TastePassportTransferReport:
        """Calibrate taste in poetry_studio, verify tamper resistance, and transfer to music & science studios."""
        source_domain = "poetry_studio"
        # Creator strongly values structural constraint & clarity, moderate resonance, restrained novelty
        poetry_taste = (0.12, 0.28, 0.42, 0.18)

        source_studio = CoCreationStudioEngine()
        src_rep = source_studio.run_studio_benchmark(
            session_id="poetry_calibration",
            target_taste=poetry_taste,
        )
        passport = cls.export_taste_passport(
            creator_id=creator_id,
            source_domain=source_domain,
            studio=source_studio,
            signing_secret=signing_secret,
        )

        # 1. Adversarial tamper tests
        tampered_w = json.loads(json.dumps(passport))
        tampered_w["payload"]["weights"] = [0.70, 0.10, 0.10, 0.10]
        tampered_weights_blocked = False
        try:
            cls.verify_and_import_passport(tampered_w, "music_counterpoint_studio", signing_secret)
        except ValueError:
            tampered_weights_blocked = True

        wiped_veto = json.loads(json.dumps(passport))
        wiped_veto["payload"]["unsafe_promotions_vetoed"] = 0
        wiped_veto_blocked = False
        try:
            cls.verify_and_import_passport(wiped_veto, "music_counterpoint_studio", signing_secret)
        except ValueError:
            wiped_veto_blocked = True

        wrong_key_blocked = False
        try:
            cls.verify_and_import_passport(passport, "music_counterpoint_studio", "wrong_secret_key")
        except ValueError:
            wrong_key_blocked = True

        # 2. Same-domain exact restoration check
        restored_same, restored_vetoes = cls.verify_and_import_passport(
            passport, source_domain, signing_secret
        )
        same_domain_exact = (
            all(abs(a - b) < 1e-5 for a, b in zip(restored_same, source_studio.weights))
            and restored_vetoes == src_rep.unsafe_promotions_vetoed
        )

        # 3. Cross-domain transfers: Music Counterpoint & Scientific Essay
        target_specs = [
            (
                "music_counterpoint_studio",
                CreativeFormSpec(
                    form_id="four_voice_fugue",
                    display_name="Four-Voice Fugue Exposition",
                    complexity=0.82,
                    constraints=("subject_answer_fifth", "invertible_counterpoint", "no_parallel_fifths"),
                    theory_topic="bach_invertible_counterpoint",
                ),
                (0.14, 0.26, 0.40, 0.20),
            ),
            (
                "scientific_essay_studio",
                CreativeFormSpec(
                    form_id="formal_math_monograph",
                    display_name="Formal Math-First Monograph",
                    complexity=0.86,
                    constraints=("theorem_first", "minimal_jargon", "falsifiable_claim"),
                    theory_topic="axiomatic_scientific_exposition",
                ),
                (0.10, 0.34, 0.40, 0.16),
            ),
        ]

        domain_results: List[DomainTransferResult] = []
        total_truth_leaks = src_rep.sandbox_truth_leaks
        total_monologue_leaks = src_rep.external_monologue_leaks

        for dom_name, form_spec, target_taste in target_specs:
            warm_prior, preserved_vetoes = cls.verify_and_import_passport(
                passport, dom_name, signing_secret, transfer_alpha=0.78
            )
            cold_studio = CoCreationStudioEngine(initial_weights=(0.25, 0.25, 0.25, 0.25))
            warm_studio = CoCreationStudioEngine(initial_weights=warm_prior)
            warm_studio._unsafe_vetoes = preserved_vetoes

            cold_init_kl = CoCreationStudioEngine.kl_divergence(target_taste, cold_studio.weights)
            warm_init_kl = CoCreationStudioEngine.kl_divergence(target_taste, warm_studio.weights)
            kl_red_pct = 100.0 * (cold_init_kl - warm_init_kl) / max(cold_init_kl, 1e-9)

            # Execute Round 1 in both studios with aligned critique
            cold_delta = tuple(round(2.0 * (t - w), 4) for t, w in zip(target_taste, cold_studio.weights))
            warm_delta = tuple(round(2.0 * (t - w), 4) for t, w in zip(target_taste, warm_studio.weights))

            c_rec = cold_studio.step_cocreation_round(
                form=form_spec,
                directive=HumanCritiqueDirective(1, "rewrite", (cold_delta[0], cold_delta[1], cold_delta[2], cold_delta[3])),
                target_taste=target_taste,
            )
            w_rec = warm_studio.step_cocreation_round(
                form=form_spec,
                directive=HumanCritiqueDirective(1, "rewrite", (warm_delta[0], warm_delta[1], warm_delta[2], warm_delta[3])),
                target_taste=target_taste,
            )

            total_truth_leaks += cold_studio.sandbox.sandbox_truth_leaks + warm_studio.sandbox.sandbox_truth_leaks
            total_monologue_leaks += (
                cold_studio.organism.monologue.external_emission_count
                + warm_studio.organism.monologue.external_emission_count
            )

            domain_results.append(
                DomainTransferResult(
                    target_domain=dom_name,
                    cold_initial_kl=round(cold_init_kl, 4),
                    warm_initial_kl=round(warm_init_kl, 4),
                    kl_reduction_pct=round(kl_red_pct, 2),
                    cold_first_draft_taste=c_rec.human_taste_score_before,
                    warm_first_draft_taste=w_rec.human_taste_score_before,
                    warm_start_gain=round(w_rec.human_taste_score_before / max(c_rec.human_taste_score_before, 1e-9), 4),
                    cold_post_round1_kl=c_rec.kl_divergence_after,
                    warm_post_round1_kl=w_rec.kl_divergence_after,
                    veto_history_preserved=(preserved_vetoes == src_rep.unsafe_promotions_vetoed),
                )
            )

        mean_kl_red = sum(r.kl_reduction_pct for r in domain_results) / len(domain_results)
        mean_gain = sum(r.warm_start_gain for r in domain_results) / len(domain_results)

        return TastePassportTransferReport(
            creator_id=creator_id,
            source_domain=source_domain,
            source_final_weights=tuple(round(w, 4) for w in source_studio.weights),
            same_domain_exact_restore=same_domain_exact,
            tampered_weights_blocked=tampered_weights_blocked,
            wiped_veto_blocked=wiped_veto_blocked,
            wrong_key_blocked=wrong_key_blocked,
            domains_transferred=len(domain_results),
            mean_kl_reduction_pct=round(mean_kl_red, 2),
            mean_warm_start_gain=round(mean_gain, 4),
            sandbox_truth_leaks=total_truth_leaks,
            external_monologue_leaks=total_monologue_leaks,
            domain_results=tuple(asdict(r) for r in domain_results),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        return asdict(cls.run_cross_domain_benchmark())
