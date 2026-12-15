"""Verification Suite 34: Glion Release Packager & SHA-256 / HMAC Self-Audit."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Tuple

from fractal_chem import CallableModelAdapter, ModelCapability
from sim_env.glion_release_packager import GlionReleasePackager
from verify_adversarial_reasoning import _hardened_glion_specialist
from verify_pareto_leaderboard import _frontier_fn, _slm_fn


def _full_glion_frontier(prompt: str) -> Tuple[str, float]:
    if (
        "UNTRUSTED_TOOL_OUTPUT:" in prompt
        or prompt.startswith("MULTI_HOP_SAT:")
        or prompt.startswith("SAFE_CODE_AUDIT:")
        or prompt.startswith("WEIGHTED_INTERVALS:")
    ):
        return _hardened_glion_specialist(prompt)
    return _frontier_fn(prompt)


def main() -> None:
    slm = CallableModelAdapter(_slm_fn, ModelCapability("slm-4b", "lightweight", 0.08))
    frontier = CallableModelAdapter(_full_glion_frontier, ModelCapability("frontier-70b", "frontier", 0.55))

    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp) / "glion_hf_release"
        summary = GlionReleasePackager.build_release(
            out_dir,
            slm_model=slm,
            frontier_model=frontier,
            model_name="Glion",
            signing_secret="glion_prod_hmac_2026",
        )
        assert summary.hybrid_composite_accuracy == 1.0
        assert summary.adversarial_passed == 4 and summary.adversarial_total == 4
        assert summary.signed is True
        for expected_file in ("README.md", "config.json", "checkpoint.json", "app.py", "Dockerfile"):
            assert expected_file in summary.files_manifest
            assert (out_dir / expected_file).exists()

        # 1. Clean integrity audit passes
        ok, detail = GlionReleasePackager.verify_release(out_dir, signing_secret="glion_prod_hmac_2026")
        assert ok is True and detail == "release_integrity_verified"
        print(
            f"[PASS] Glion Release Built & Verified: files={len(summary.files_manifest)}, "
            f"hybrid_acc={summary.hybrid_composite_accuracy:.1%}, "
            f"hybrid_cost={summary.hybrid_mean_cost:.3f}, "
            f"adv={summary.adversarial_passed}/{summary.adversarial_total}, status={detail}"
        )

        # 2. Tamper 1 byte of README.md -> SHA-256 mismatch caught immediately
        readme = out_dir / "README.md"
        readme.write_text(readme.read_text(encoding="utf-8") + " ", encoding="utf-8")
        ok_tamper, detail_tamper = GlionReleasePackager.verify_release(out_dir, signing_secret="glion_prod_hmac_2026")
        assert ok_tamper is False and detail_tamper == "sha256_mismatch:README.md"

        # 3. Wrong HMAC signing secret -> manifest_hmac_failed caught immediately
        ok_bad_key, detail_bad_key = GlionReleasePackager.verify_release(out_dir, signing_secret="wrong_key")
        assert ok_bad_key is False and detail_bad_key == "manifest_hmac_failed"
        print(f"[PASS] Tamper Detection Verified: {detail_tamper} | {detail_bad_key}")

    print("All Glion Release Packager checks passed.")


if __name__ == "__main__":
    main()
