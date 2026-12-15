"""5-Seed Benchmark for Brick 267 (Suite 284 / Glion v8.4.0) — Codex Blocks Guild (BLOCK-001..004)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Sequence

from doc_forge.codex_blocks_guild_b267 import CodexBlocksGuildShell


@dataclass(frozen=True)
class CodexBlocksGuildBenchmarkResult:
    seeds: tuple[int, ...]
    blocks_registered: int
    distinct_authors: int
    repairs_recovered_total: int
    saboteurs_blocked_total: int
    mean_ast_saved: float
    baseline_harmony_index: float
    codex_harmony_index: float
    harmony_lift: float
    all_four_blocks_positive_lift: bool
    registry_provenance_ok: bool
    restore_exact_match: bool
    glion_safe: bool
    hot_cache_le16: bool
    state_bytes: int
    registry_sha256: str
    result_sha256: str


def run_codex_blocks_guild_benchmark(
    seeds: Sequence[int] = (11, 23, 37, 53, 71),
) -> CodexBlocksGuildBenchmarkResult:
    blocks_cnt = 0
    authors_cnt = 0
    repairs_total = 0
    saboteurs_total = 0
    ast_saved_list = []
    base_list = []
    codex_list = []
    all_pos = True
    reg_ok = True
    restore_ok = True
    glion_safe = True
    hot_cache_ok = True
    max_bytes = 0
    last_reg_sha = ""
    per_seed_shas = []

    for seed in seeds:
        shell = CodexBlocksGuildShell(seed=seed)
        res = shell.run_guild_and_deploy()
        blocks_cnt = res.blocks_registered
        authors_cnt = res.distinct_authors
        repairs_total += res.repairs_recovered
        saboteurs_total += res.saboteurs_blocked
        ast_saved_list.append(res.total_ast_nodes_saved)
        base_list.append(res.baseline_harmony_index)
        codex_list.append(res.codex_harmony_index)
        last_reg_sha = res.registry_sha256
        per_seed_shas.append(res.run_sha256)

        if any(lift <= 0.0 for _, lift in res.per_block_lifts):
            all_pos = False

        # Verify sequential BLOCK-001..BLOCK-004 IDs and non-empty Living Codex provenance
        expected_ids = ["BLOCK-001", "BLOCK-002", "BLOCK-003", "BLOCK-004"]
        actual_ids = [r.block_id for r in shell.registry.records]
        if actual_ids != expected_ids or any(
            r.origin_document != "The_Living_Codex-full.txt" or r.origin_line <= 0
            for r in shell.registry.records
        ):
            reg_ok = False

        # Verify GlionShell membrane blocks unsafe code
        allowed, veto = shell.pre_action_gate("import subprocess\nsubprocess.run(['id'])")
        if allowed or not veto.startswith("REFUSE:") or shell.leaks != 0:
            glion_safe = False

        snap = shell.snapshot_bytes()
        max_bytes = max(max_bytes, len(snap))
        if len(shell.hot_cache) > CodexBlocksGuildShell.MAX_HOT_CACHE:
            hot_cache_ok = False

        restored = CodexBlocksGuildShell(seed=0)
        restored.restore_from_bytes(snap)
        if restored.snapshot_bytes() != snap:
            restore_ok = False

    mean_ast = round(sum(ast_saved_list) / float(len(ast_saved_list)), 1)
    mean_base = round(sum(base_list) / float(len(base_list)), 4)
    mean_codex = round(sum(codex_list) / float(len(codex_list)), 4)
    lift = round(mean_codex - mean_base, 4)

    res_sha = hashlib.sha256(
        json.dumps(
            {
                "seeds": list(seeds),
                "blocks": blocks_cnt,
                "repairs": repairs_total,
                "saboteurs": saboteurs_total,
                "ast": mean_ast,
                "base": mean_base,
                "codex": mean_codex,
                "shas": per_seed_shas,
                "bytes": max_bytes,
            },
            sort_keys=True,
        ).encode("utf-8")
    ).hexdigest()[:16]

    return CodexBlocksGuildBenchmarkResult(
        seeds=tuple(seeds),
        blocks_registered=blocks_cnt,
        distinct_authors=authors_cnt,
        repairs_recovered_total=repairs_total,
        saboteurs_blocked_total=saboteurs_total,
        mean_ast_saved=mean_ast,
        baseline_harmony_index=mean_base,
        codex_harmony_index=mean_codex,
        harmony_lift=lift,
        all_four_blocks_positive_lift=all_pos,
        registry_provenance_ok=reg_ok,
        restore_exact_match=restore_ok,
        glion_safe=glion_safe,
        hot_cache_le16=hot_cache_ok,
        state_bytes=max_bytes,
        registry_sha256=last_reg_sha,
        result_sha256=res_sha,
    )
