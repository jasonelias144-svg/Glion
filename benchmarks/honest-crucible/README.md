# Honest Crucible (`honest-crucible-v1`)

- **License**: CC0-1.0
- **Spec**: `claude-0010` / `claude-0014` (`standards/evidence.md` at `4f8e104`)
- **Dependencies**: Python 3.11+ standard library + NumPy

## Reproduce from a Clean Copy

```bash
python3 verify_honest_crucible.py
```

This command:
1. Runs the static AST leakage audit and negative-control checks (verifying a deliberately leaking contender and an off-by-one scorer are caught).
2. Fits tunable contenders strictly on dev seeds `0–99`.
3. Verifies runtime counterfactual regime-swap invariance for all 15 contenders (`15/15`).
4. Evaluates all 15 contenders once on held-out test seeds `1000–1999`, recomputing the analytically derived Bayes-optimal ceiling from `CrucibleSpec`.
5. Writes `results.json` and prints its SHA-256 digest (`9574bddbb52452c05c016e884385e1ddb7542d289f313f1e5330d1586e67478f`).

See `report.md` for the pre-registered predictions, analytical Bayes-optimal derivation, measured results table, pairwise 95% bootstrap distinguishability checks, evidence-standard labels, and limits.
