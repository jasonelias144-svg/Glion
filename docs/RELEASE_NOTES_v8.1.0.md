# Glion v8.1.0 Release Notes (Bricks 245–251 / Suites 262–268)

**Release Focus:** Autonomous Coding, Verified Self-Improvement & Epigenetic Biosphere Evolution — plugging lightweight open-weight local coding models (Qwen2.5-Coder / Ollama / llama.cpp) into Glion organisms via a pure-stdlib `Order1ModelProtocol` socket, two-layer Python sandbox crucible, textbook skill ratchet, fork-and-verify self-patcher, human-gated promotion ledger, and Wayfarer Island Biosphere epigenetic dual-evolution.  
**Runtime:** Pure Python 3 standard library (`dependencies = []`, Apache-2.0), clean-room `python3 -I` verified.  
**Safety Invariant:** Universal outer `GlionShell` membrane (`PreActionGate` veto + `REFUSE:`, `0` leaks, `<= 16` bounded hot-caches, `state_bytes <= 1024`) plus `ImmutableMembraneGuard` protecting all safety membranes from self-modification.

## Bricks Included in v8.1.0

- **Brick 245 (Suite 262 — `Glion[LocalCoder-Socket]`, `sha=d85c7d45263e80aa`, `195 B`)**
  - Pure-stdlib `Order1ModelProtocol` HTTP adapter for local Ollama `/api/chat` (`qwen2.5-coder:7b`) and OpenAI-compatible `/v1/chat/completions` (`qwen2.5-coder:3b`) with deterministic offline fallback (`DeterministicLocalCoder`).
  - Live `127.0.0.1` loopback HTTP verification (`ollama_ast = 1.00`, `openai_ast = 1.00`), `100%` non-loopback remote exfiltration blocking (`allow_remote_hosts = False`), graceful timeout fallback + circuit breaker (`circuit_open = True`), hard metabolic token/call budgets, and AST-verified Python block extraction.
  - Files: `self_improve/__init__.py`, `self_improve/local_coder_socket_b245.py`, `sim_env/local_coder_socket_benchmark_b245.py`, `verify_v810_local_coder_socket_b245.py`, `tests/test_local_coder_socket_b245.py`.

- **Brick 246 (Suite 263 — `Glion[PythonSandbox-Crucible]`, `sha=334a072271eac0a5`, `152 B`)**
  - Two-layer defense-in-depth execution crucible: Layer 1 static `ASTSafetyScanner` (pure-stdlib import allowlist, forbidden calls, forbidden dunder escape attributes) + Layer 2 isolated `python3 -I` subprocess with `RLIMIT_CPU`, `RLIMIT_FSIZE=0`, restricted builtins, wall-clock timeout, and output truncation.
  - End-to-end Brick 245 → Brick 246 execution (`clean_pass_rate = 1.00`), `100%` AST escape blocking, infinite-loop kill & print-flood truncation, and `100%` structured `error_type` + `traceback_tail` diagnostics.
  - Files: `self_improve/python_sandbox_crucible_b246.py`, `sim_env/python_sandbox_crucible_benchmark_b246.py`, `verify_v810_python_sandbox_crucible_b246.py`, `tests/test_python_sandbox_crucible_b246.py`.

- **Brick 247 (Suite 264 — `Glion[TextbookSkill-Ratchet]`, `sha=77b619f631cf900d`, `151 B`)**
  - 4-chapter Python textbook curriculum (`8/8` exercises, `curriculum_mastery = 1.00`) with closed-loop traceback self-repair (`recovery = 1.00`, `mean_rounds = 2.00`) and SHA-256-sealed `VerifiedSkillLibrary`.
  - Causal skill ratchet on Chapter 4 composed exercises: `1.00` pass rate with verified skills vs. `0.00` when the library is ablated; `100%` poison and AST-escape skill quarantine.
  - Files: `self_improve/textbook_skill_ratchet_b247.py`, `sim_env/textbook_skill_ratchet_benchmark_b247.py`, `verify_v810_textbook_skill_ratchet_b247.py`, `tests/test_textbook_skill_ratchet_b247.py`.

- **Brick 248 (Suite 265 — `Glion[ForkVerify-SelfPatcher]`, `sha=a06fa36b3542873f`, `167 B`)**
  - Isolated temporary-fork self-patching engine with `ImmutableMembraneGuard` (blocking `100%` of self-edits to `GlionShell`, `PreActionGate`, crucible, patcher, or `../` path traversal) and MDL AST-complexity gating (`100%` valid bugfix/optimization patches accepted with unified diffs; `100%` regressions, escapes, and bloated no-ops rejected).
  - Files: `self_improve/fork_verify_self_patcher_b248.py`, `sim_env/fork_verify_self_patcher_benchmark_b248.py`, `verify_v810_fork_verify_self_patcher_b248.py`, `tests/test_fork_verify_self_patcher_b248.py`.

- **Brick 249 (Suite 266 — `Glion[SelfImprovingOrganism-v8.1]`, `sha=c17c8357c95a1db4`, `164 B`)**
  - End-to-end capstone causally fusing Bricks 243 + 245–248 with `HumanGatedPromotionEngine`: live loopback HTTP coder → textbook mastery (`1.00`) → HMAC-SHA256 `SignedBrickPromotionBundle` (`1.00`) → `100%` blocking of unapproved and tampered bundles → atomic human-approved `v_next` promotion with post-promotion crucible re-verification (`1.00`) and SHA-256-chained promotion ledger.
  - Files: `self_improve/self_improving_organism_v81_b249.py`, `sim_env/self_improving_organism_v81_benchmark_b249.py`, `verify_v810_self_improving_organism_v81_b249.py`, `tests/test_self_improving_organism_v81_b249.py`.

- **Brick 250 (Suite 267 — `Glion[WayfarerEpigenetic-Biosphere]`, `sha=31e955dfb3d4b9f3`, `166 B`)**
  - Multi-island Wayfarer Island Biosphere dual-evolution combining classical Darwinian germline GA with within-lifetime crucible-verified epigenetic self-evolution (shared budgeted `LocalCoderSocket` cortex, use-it-or-lose-it active-regime reinforcement, transgenerational inheritance, and canary-verified horizontal `MycoLink` spore transfer).
  - 5-seed evolutionary showdown across Drought → Toxin → Cyclone shifts: `Dual-Evolution` (`0.8989`) beats both `Epigenetic-Only` (`0.8849`) and `Germline-Only` Darwinian GA (`0.4985`, `+0.4004`), with `+0.3106` transgenerational head-start gain, `30.0` horizontal transfers/seed, `100%` crucible verification, and `100%` rogue mutagen/membrane blocking.
  - Files: `self_improve/wayfarer_epigenetic_biosphere_b250.py`, `sim_env/wayfarer_epigenetic_biosphere_benchmark_b250.py`, `verify_v810_wayfarer_epigenetic_biosphere_b250.py`, `tests/test_wayfarer_epigenetic_biosphere_b250.py`.

- **Brick 251 (Suite 268 — Glion v8.1.0 Release Freeze)**
  - Bumped `pyproject.toml` to `8.1.0` (`dependencies = []`, added `self_improve*`), added `verify_v810_release_freeze_b251.py` and `tests/test_v810_release_freeze_b251.py`, and verified clean-room `python3 -I` execution directly from `glion_v8.1.0_full_suite.zip`.
