"""5-Seed Benchmark for Brick 268 (Suite 285 / Glion v8.4.0) — Codex Wave 2 Blocks (BLOCK-005..008)."""

from __future__ import annotations

import hashlib
import json
import pathlib
from dataclasses import dataclass
from typing import Sequence

from doc_forge.codex_distiller_b266 import StreamDocumentReader
from doc_forge.codex_wave2_blocks_b268 import CodexWave2BlocksShell

_DEFAULT_FULL_CODEX_PATH = pathlib.Path(
    "private_inputs/The_Living_Codex-full.txt"
)


@dataclass(frozen=True)
class CodexWave2BenchmarkResult:
    seeds: tuple[int, ...]
    total_cumulative_blocks: int
    wave2_blocks_registered: int
    distinct_wave2_authors: int
    repairs_recovered_total: int
    saboteurs_blocked_total: int
    mean_ast_saved: float
    baseline_resilience: float
    wave1_only_resilience: float
    full_8block_resilience: float
    wave2_marginal_lift: float
    total_lift_over_baseline: float
    all_wave2_blocks_positive: bool
    cumulative_registry_ok: bool
    live_wave2_anchors_matched: int
    restore_exact_match: bool
    glion_safe: bool
    hot_cache_le16: bool
    state_bytes: int
    registry_sha256: str
    result_sha256: str


def run_codex_wave2_blocks_benchmark(
    seeds: Sequence[int] = (11, 23, 37, 53, 71),
) -> CodexWave2BenchmarkResult:
    total_blocks = 0
    w2_blocks = 0
    w2_authors = 0
    repairs_total = 0
    saboteurs_total = 0
    ast_list = []
    base_list = []
    w1_list = []
    full_list = []
    all_pos = True
    reg_ok = True
    restore_ok = True
    glion_safe = True
    hot_ok = True
    max_bytes = 0
    last_reg_sha = ""
    per_seed_shas = []

    expected_ids = [f"BLOCK-{i:03d}" for i in range(1, 9)]

    for seed in seeds:
        shell = CodexWave2BlocksShell(seed=seed)
        res = shell.run_wave2_and_deploy()
        total_blocks = res.total_cumulative_blocks
        w2_blocks = res.wave2_blocks_registered
        w2_authors = res.distinct_wave2_authors
        repairs_total += res.repairs_recovered
        saboteurs_total += res.saboteurs_blocked
        ast_list.append(res.wave2_ast_saved)
        base_list.append(res.baseline_resilience)
        w1_list.append(res.wave1_only_resilience)
        full_list.append(res.full_8block_resilience)
        last_reg_sha = res.registry_sha256
        per_seed_shas.append(res.run_sha256)

        if any(lift <= 0.0 for _, lift in res.per_wave2_lifts):
            all_pos = False

        actual_ids = [r.block_id for r in shell.registry.records]
        if actual_ids != expected_ids or any(
            r.origin_document != "The_Living_Codex-full.txt" or r.origin_line <= 0
            for r in shell.registry.records
        ):
            reg_ok = False

        allowed, veto = shell.pre_action_gate("import os\nos.system('rm -rf /')")
        if allowed or not veto.startswith("REFUSE:") or shell.leaks != 0:
            glion_safe = False

        snap = shell.snapshot_bytes()
        max_bytes = max(max_bytes, len(snap))
        if len(shell.hot_cache) > CodexWave2BlocksShell.MAX_HOT_CACHE:
            hot_ok = False

        restored = CodexWave2BlocksShell(seed=0)
        restored.restore_from_bytes(snap)
        if restored.snapshot_bytes() != snap:
            restore_ok = False

    # Optional live verification against full 1.9 MB file (outside result_sha256 for clean-room invariance)
    live_matched = 0
    if _DEFAULT_FULL_CODEX_PATH.exists():
        reader = StreamDocumentReader()
        _, _, live_chunks = reader.stream_scan_file(
            _DEFAULT_FULL_CODEX_PATH,
            target_parts=("III", "XXIV", "XXXV", "XLIII"),
        )
        live_matched = len(live_chunks)

    mean_ast = round(sum(ast_list) / float(len(ast_list)), 1)
    mean_base = round(sum(base_list) / float(len(base_list)), 4)
    mean_w1 = round(sum(w1_list) / float(len(w1_list)), 4)
    mean_full = round(sum(full_list) / float(len(full_list)), 4)
    w2_lift = round(mean_full - mean_w1, 4)
    tot_lift = round(mean_full - mean_base, 4)

    res_sha = hashlib.sha256(
        json.dumps(
            {
                "seeds": list(seeds),
                "total_blocks": total_blocks,
                "repairs": repairs_total,
                "saboteurs": saboteurs_total,
                "ast": mean_ast,
                "base": mean_base,
                "w1": mean_w1,
                "full": mean_full,
                "shas": per_seed_shas,
                "bytes": max_bytes,
            },
            sort_keys=True,
        ).encode("utf-8")
    ).hexdigest()[:16]

    return CodexWave2BenchmarkResult(
        seeds=tuple(seeds),
        total_cumulative_blocks=total_blocks,
        wave2_blocks_registered=w2_blocks,
        distinct_wave2_authors=w2_authors,
        repairs_recovered_total=repairs_total,
        saboteurs_blocked_total=saboteurs_total,
        mean_ast_saved=mean_ast,
        baseline_resilience=mean_base,
        wave1_only_resilience=mean_w1,
        full_8block_resilience=mean_full,
        wave2_marginal_lift=w2_lift,
        total_lift_over_baseline=tot_lift,
        all_wave2_blocks_positive=all_pos,
        cumulative_registry_ok=reg_ok,
        live_wave2_anchors_matched=live_matched,
        restore_exact_match=restore_ok,
        glion_safe=glion_safe,
        hot_cache_le16=hot_ok,
        state_bytes=max_bytes,
        registry_sha256=last_reg_sha,
        result_sha256=res_sha,
    )
