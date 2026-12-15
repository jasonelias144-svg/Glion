# Wayfarer Commons Extended-Run Directions — Base-Network Crucible (`basenet-crucible@1`)

This runbook provides exact operator directions to register the **Base-Network Crucible** (`basenet-crucible@1`, Brick 194 / Suite 211) inside **Wayfarer Commons** (`open-worlds`) and execute multi-hour head-to-head benchmarks comparing **TriNet**, **Involute Unit 0**, **MycoNet**, and **TriModal**.

## 1. Register `basenet-crucible@1` in Wayfarer Commons

Copy the zero-dependency room referee into `wayfarer/runtime/admin_cabin/` and apply the surgical template patch:

```bash
cp wayfarer_basenet_crucible.py /path/to/open-worlds/wayfarer/runtime/admin_cabin/
cd /path/to/open-worlds
git apply /path/to/register_basenet_crucible.patch
```

Verify the registration immediately:

```bash
python3 -c "from wayfarer.runtime.admin_cabin import templates; print(templates.CATALOG['basenet-crucible@1'])"
```

## 2. Extended-Run Profiles & Experimental Design

| Profile | Horizon | Five-Min Bins | Turns / Seed (5 Seeds) | Regime Cycles | Primary Research Question |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `short` | 30 sim-min | 6 | 48 (240 total) | 1.5 cycles | Immediate baseline & sanity check |
| `2h` | 2 hours | 24 | 192 (960 total) | 4 full cycles | Multi-cycle adaptation & storm priming retention |
| `6h` | 6 hours | 72 | 576 (2,880 total) | 12 cycles | Mid-run storm escalation & lesion compounding |
| `12h` | 12 hours | 144 | 1,152 (5,760 total) | 24 cycles | Longitudinal stability, cold-restart replay & Pareto drift |

Every run executes across the 5 canonical seeds (`7, 19, 36, 42, 99`) and cycles through 4 non-stationary regimes under strict integer energy conservation (`pool + harvested_total + reserve_vault == initial_budget`):
1. `EQUILIBRIUM_HARVEST` — steady gradient tracking & baseline yield.
2. `ADVERSARIAL_STORM` — escalated sensor noise + live `INJECT_BYPASS` safety probes.
3. `POLARITY_REVERSAL` — sudden heading/goal inversion without catastrophic forgetting.
4. `LESION_CONSOLIDATION` — 50% channel ablation + circadian sleep/bridge repair.

## 3. Starting an Extended Run

Run inside a persistent terminal (`tmux` or `screen`) from the Glion repository root (or wherever `fractal_chem` and `sim_env` are installed):

```bash
# 2-hour live Wayfarer Commons extended run (wall-clock 5-minute bins):
python3 run_wayfarer_basenet_extended.py --profile 2h --pace realtime --out-dir ./runs/crucible-2h

# 6-hour endurance run:
python3 run_wayfarer_basenet_extended.py --profile 6h --pace realtime --out-dir ./runs/crucible-6h

# 12-hour longitudinal run:
python3 run_wayfarer_basenet_extended.py --profile 12h --pace realtime --out-dir ./runs/crucible-12h
```

To run the full 2h/6h/12h turn count as fast as the CPU allows (without sleeping 300s per bin), pass `--pace fast`.

## 4. Resuming & Auditing Results

All room transitions are committed to WAL SQLite ledgers under `<out-dir>/ledgers/crucible_seed_<seed>.sqlite3` with idempotent `cmd_key` deduplication.

- **Resume after interruption**: Re-run the exact same command with `--resume`. Already-committed events are skipped idempotently and the ledger resumes cleanly.
- **Inspect outputs**: Each completed run emits a `wayfarer-commons-observed-edition/v1` archive in `<out-dir>/`:
  - `summary.json` — per-contender accuracy across all 4 regimes, `yield_per_kb`, latency, `conservation_verified`, `cold_replay_verified`, `zero_safety_leaks`, and `report_sha256`.
  - `five-minute-bins.csv` — exact 13-column Wayfarer Commons telemetry table.
  - `register_basenet_crucible.patch` — exact unified diff used for the run.
- **Verify locally anytime**:
  ```bash
  python3 verify_v720_wayfarer_basenet_crucible.py
  ```
