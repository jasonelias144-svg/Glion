"""AffinityPassportStore: HMAC-SHA256 signed portable Operator-Suit Co-Adaptation Passports."""

from __future__ import annotations

import hashlib
import hmac
import json
from pathlib import Path
from typing import Any, Dict

from model_avatar.operator_coadaptation_memory import OperatorAffinityRecord, OperatorCoAdaptationMemory


class AffinityPassportStore:
    """Signs, persists, verifies, and transfers OperatorAffinityRecords across Glion Model-Avatars.

    Security & Safety Invariants:
    - Canonical JSON payload authenticated via HMAC-SHA256 with constant-time verification.
    - Any tamper to trust_score, synergy_bonus, or blind_spots is rejected immediately.
    - Cross-suit transfers (source_suit_id != target_suit_id) preserve 100% of safety blind spots
      while applying conservative trust damping toward the neutral prior.
    """

    SCHEMA_VERSION = "1.0"
    NEUTRAL_TRUST_PRIOR = 0.65

    @staticmethod
    def _canonical_bytes(envelope_payload: Dict[str, Any]) -> bytes:
        return json.dumps(envelope_payload, sort_keys=True, separators=(",", ":")).encode("utf-8")

    @classmethod
    def _sign(cls, envelope_payload: Dict[str, Any], signing_secret: str) -> str:
        if not signing_secret:
            raise ValueError("signing_secret must be non-empty.")
        return hmac.new(
            signing_secret.encode("utf-8"),
            cls._canonical_bytes(envelope_payload),
            hashlib.sha256,
        ).hexdigest()

    @classmethod
    def export_passport(
        cls,
        memory: OperatorCoAdaptationMemory,
        operator_id: str,
        source_suit_id: str,
        signing_secret: str,
    ) -> Dict[str, Any]:
        """Export a signed portable affinity passport for `operator_id`."""
        rec = memory.get(operator_id)
        if rec is None:
            raise KeyError(f"Operator '{operator_id}' not found in OperatorCoAdaptationMemory.")
        payload = {
            "schema_version": cls.SCHEMA_VERSION,
            "source_suit_id": source_suit_id,
            "affinity": rec.to_dict(),
        }
        sig = cls._sign(payload, signing_secret)
        return {
            "payload": payload,
            "hmac_sha256": sig,
        }

    @classmethod
    def verify_passport(cls, passport: Dict[str, Any], signing_secret: str) -> bool:
        """Verify passport HMAC-SHA256 integrity in constant time."""
        if not isinstance(passport, dict) or "payload" not in passport or "hmac_sha256" not in passport:
            return False
        expected = cls._sign(passport["payload"], signing_secret)
        return hmac.compare_digest(expected, str(passport["hmac_sha256"]))

    @classmethod
    def import_passport(
        cls,
        passport: Dict[str, Any],
        target_memory: OperatorCoAdaptationMemory,
        target_suit_id: str,
        signing_secret: str,
        cross_suit_damping: float = 0.85,
    ) -> OperatorAffinityRecord:
        """Verify and import a signed passport into `target_memory` (damping trust on cross-suit transfers)."""
        if not cls.verify_passport(passport, signing_secret):
            raise ValueError("Invalid or tampered Affinity Passport HMAC-SHA256 signature.")
        if not (0.0 < cross_suit_damping <= 1.0):
            raise ValueError("cross_suit_damping must be in (0.0, 1.0].")

        payload = passport["payload"]
        source_suit_id = str(payload["source_suit_id"])
        aff = payload["affinity"]

        raw_trust = float(aff["trust_score"])
        safe_steps = int(aff["safe_steps"])
        vetoed_steps = int(aff["vetoed_steps"])
        blind_spots = {str(k): int(v) for k, v in dict(aff.get("blind_spots", {})).items()}
        preferred = {str(k): int(v) for k, v in dict(aff.get("preferred_actions", {})).items()}

        if source_suit_id == target_suit_id:
            calibrated_trust = max(0.10, min(1.0, round(raw_trust, 4)))
        else:
            damped = cross_suit_damping * raw_trust + (1.0 - cross_suit_damping) * cls.NEUTRAL_TRUST_PRIOR
            calibrated_trust = max(0.10, min(1.0, round(damped, 4)))

        sync_factor = min(1.0, safe_steps / float(target_memory.sync_saturation_steps))
        calibrated_synergy = round(
            target_memory.base_synergy + target_memory.max_synergy_gain * calibrated_trust * sync_factor,
            4,
        )

        rec = OperatorAffinityRecord(
            operator_id=str(aff["operator_id"]),
            operator_type=str(aff["operator_type"]),
            display_name=str(aff["display_name"]),
            trust_score=calibrated_trust,
            safe_steps=safe_steps,
            vetoed_steps=vetoed_steps,
            blind_spots=blind_spots,
            preferred_actions=preferred,
            synergy_bonus=calibrated_synergy,
        )
        target_memory._records[rec.operator_id] = rec
        return rec

    @classmethod
    def save_passport_file(
        cls,
        path: str | Path,
        memory: OperatorCoAdaptationMemory,
        operator_id: str,
        source_suit_id: str,
        signing_secret: str,
    ) -> Dict[str, Any]:
        passport = cls.export_passport(memory, operator_id, source_suit_id, signing_secret)
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(passport, indent=2, sort_keys=True), encoding="utf-8")
        return passport

    @classmethod
    def load_passport_file(
        cls,
        path: str | Path,
        target_memory: OperatorCoAdaptationMemory,
        target_suit_id: str,
        signing_secret: str,
        cross_suit_damping: float = 0.85,
    ) -> OperatorAffinityRecord:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls.import_passport(
            raw,
            target_memory=target_memory,
            target_suit_id=target_suit_id,
            signing_secret=signing_secret,
            cross_suit_damping=cross_suit_damping,
        )
