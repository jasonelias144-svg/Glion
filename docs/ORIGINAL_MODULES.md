# Chemical Language, Unified Glial Memory, Neurogenesis & Fractal Order-n Suite

Pure Python 3 standard-library implementation (zero external dependencies, one class per file) formalizing neuromodulation as a functional control language, reconciled glial memory, closed-loop RGP neurogenesis, self-organizing fractal Order-$n$ composition, and model-agnostic Order-1 sockets.

## Package Layout

- `chem_lang/`
  - `chemical_field.py` — `ChemicalField` (release, clearance, Laplacian domain diffusion, tonic baseline contrast, Euler stability check)
  - `receptor.py` — `Receptor` (Hill kinetics, PAM/NAM allosteric co-transmitters, adaptive $K_d$ drift, two-state desensitization ODE)
  - `lexicon.py` — `CoreLexicon` (DA, NE, ACh, 5-HT, and Adenosine dual-affinity receptor pairs)
  - `operators.py` — `ModulationAlgebra` ($\Gamma_g$, $\Theta_\theta$, $\Sigma_\lambda$, $\Pi_\eta$, non-commutative $\Gamma \circ \Theta$ vs. $\Theta \circ \Gamma$, exact commutator)
  - `coincidence_gate.py` — `CoincidenceGate` (eligibility trace ODE + signed Weber–Fechner plasticity)
  - `modulated_specialist.py` — `ModulatedSpecialist` (black-box wrapper preserving `X -> (Y, score)`)
  - `motif_classifier.py` — `MotifClassifier` & `MotifReading` (real-time Exploit, Surprise Reset, Deliberative, and Fatigue detection)
  - `adapters/` — `ChemicalRouterAdapter`, `ChemicalPlanCacheAdapter`, `ChemicalTopologyAdapter`, `ChemicalGlialAdapter` (zero Pydantic contract modifications)
- `unified_glial/`
  - `type_state.py` — `TypeState` (Laplace-smoothed precision, three-way recall telemetry, suppression cooldowns)
  - `gap_junction.py` — `GapJunctionNetwork` & `Junction` (symmetric domain graph + attenuating multi-hop BFS diffusion)
  - `glial_memory_system.py` — `UnifiedGlialMemorySystem` & `StoredFact` (reconciled single module plugging directly into `ChemicalGlialAdapter`)
- `neurogenesis/`
  - `rgp_competence.py` — `RGPCompetence` (closed-loop competence ODE driven by unmet NE/ACh demand and ADO/memory debt)
  - `probationary_candidate.py` — `ProbationaryCandidate` (shadow-routing trophic survival, maturation, and apoptosis)
  - `neurogenic_niche.py` — `NeurogenicNiche` (bounded probationary niche graduating winners into `ModulatedSpecialist`)
- `fractal_chem/`
  - `order1_interface.py` — `Order1ModelProtocol`, `ModelCapability`, `ModelOutput` (universal Order-1 model contract)
  - `model_adapters.py` — `CallableModelAdapter`, `HttpJsonModelAdapter`, `HotSwappableSocket` (plug local SLMs or frontier APIs identically and hot-swap live)
  - `glial_membrane.py` — `GlialMembrane` (upward coarse-graining $\sigma^{(n \to n+1)}$ and downward top-down transduction)
  - `homeostatic_membrane.py` — `HomeostaticMembrane` (self-organizing criticality feedback tuning $\theta_{\text{mem}}$ and $\kappa_\uparrow$)
  - `fractal_node.py` — `FractalNode` (scale-invariant Order-1 node with metabolic cost-scaled ADO emission)
  - `order_n_system.py` — `OrderNSystem` (recursive Order-$n$ system with geometric timescale separation $\tau^{(n)} = r^{n-1}\tau^{(1)}$ and cross-order cluster neurogenesis)

## Run All 9 Verification Suites

```bash
python3 verify_chem_lang.py
python3 verify_morphology_and_motifs.py
python3 verify_modular_ai_adapters.py
python3 verify_unified_glial.py
python3 verify_neurogenesis.py
python3 verify_fractal_neurogenesis.py
python3 verify_causal_emergence.py
python3 verify_homeostatic_criticality.py
python3 verify_universal_order1_socket.py
```
