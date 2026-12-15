"""AcornOakMemoryVault: Multi-Year Sharded SQLite3 Vault with Atomic Online Backup, Hot Rollover & Corruption Failover."""

from __future__ import annotations

import hashlib
import json
import sqlite3
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


@dataclass(frozen=True)
class ShardCatalogEntry:
    """Metadata and SHA-256 integrity record for one SQLite shard in Glion's multi-year oak memory vault."""

    shard_id: str
    shard_index: int
    primary_path: str
    backup_path: str
    status: str  # active | sealed_readonly
    bytes_size: int
    row_count: int
    primary_sha256: str
    backup_sha256: str
    sealed_at_ts: float


@dataclass(frozen=True)
class VaultFailoverEvent:
    """Audit record emitted when a primary shard fails SHA-256 check and is recovered from its verified backup."""

    shard_id: str
    reason: str
    recovered_from_backup: bool
    rows_recovered: int


class AcornOakMemoryVault:
    """Multi-year persistent SQLite3 memory vault supporting hot shard rollover, atomic backups, and automatic failover.

    While SQLite3's theoretical single-file ceiling is ~17.5 TB (4 KB pages) up to ~281 TB (64 KB pages),
    operational multi-year deployments require bounded file sizes for fast backups, low VACUUM overhead,
    and minimal corruption blast radius. AcornOakMemoryVault solves this in pure Python 3 stdlib:
      1. Writes nodes, upward assimilation links, and engrams into the active WAL-mode SQLite shard.
      2. Monitors active shard byte size against `max_shard_bytes` (configurable: e.g. 2 GB in production,
         or 24 KB in fast verification tests).
      3. On rollover: runs `PRAGMA wal_checkpoint(TRUNCATE)`, executes an atomic `sqlite3.Connection.backup()`
         snapshot, seals SHA-256 digests in `vault_catalog.json`, and switches seamlessly to `shard_{k+1}`.
      4. Reads transparently across all shards (active + sealed), automatically failing over to a shard's
         verified backup if a primary shard is missing or corrupted.
    """

    SQLITE_THEORETICAL_MAX_TB_DEFAULT_4K = 17.5
    SQLITE_THEORETICAL_MAX_TB_MAX_64K = 281.0

    def __init__(self, vault_dir: str | Path, max_shard_bytes: int = 24 * 1024) -> None:
        self.vault_dir = Path(vault_dir)
        self.shards_dir = self.vault_dir / "shards"
        self.backups_dir = self.vault_dir / "backups"
        self.catalog_path = self.vault_dir / "vault_catalog.json"
        self.max_shard_bytes = max(8 * 1024, int(max_shard_bytes))

        self.shards_dir.mkdir(parents=True, exist_ok=True)
        self.backups_dir.mkdir(parents=True, exist_ok=True)

        self.catalog: List[Dict[str, Any]] = []
        self.failover_events: List[VaultFailoverEvent] = []
        self._active_index: int = 1
        self._conn: Optional[sqlite3.Connection] = None

        if self.catalog_path.exists():
            self._load_catalog()
        else:
            self._open_new_shard(1)

    @staticmethod
    def _sha256_file(path: Path) -> str:
        if not path.exists():
            return ""
        h = hashlib.sha256()
        with path.open("rb") as fh:
            for chunk in iter(lambda: fh.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()

    def _shard_paths(self, shard_index: int) -> Tuple[str, Path, Path]:
        sid = f"glion_oak_shard_{shard_index:04d}"
        return sid, self.shards_dir / f"{sid}.sqlite", self.backups_dir / f"{sid}.backup.sqlite"

    def _init_schema(self, conn: sqlite3.Connection) -> None:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS oak_nodes (
                node_id TEXT PRIMARY KEY,
                layer_idx INTEGER NOT NULL,
                branch_idx INTEGER NOT NULL,
                stage_label TEXT NOT NULL,
                topic TEXT NOT NULL,
                quality REAL NOT NULL,
                efficiency REAL NOT NULL,
                payload_json TEXT NOT NULL,
                created_tick INTEGER NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_oak_nodes_layer ON oak_nodes(layer_idx);

            CREATE TABLE IF NOT EXISTS assimilation_links (
                link_id TEXT PRIMARY KEY,
                from_layer INTEGER NOT NULL,
                to_layer INTEGER NOT NULL,
                trunk_node_id TEXT NOT NULL,
                child_ids_json TEXT NOT NULL,
                compression_ratio REAL NOT NULL,
                layer_efficiency REAL NOT NULL,
                created_tick INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS engram_journal (
                engram_id TEXT PRIMARY KEY,
                layer_idx INTEGER NOT NULL,
                summary TEXT NOT NULL,
                blob_text TEXT NOT NULL,
                created_tick INTEGER NOT NULL
            );
            """
        )
        conn.commit()

    def _save_catalog(self) -> None:
        data = {
            "active_shard_index": self._active_index,
            "max_shard_bytes": self.max_shard_bytes,
            "sqlite_theoretical_max_tb_4k": self.SQLITE_THEORETICAL_MAX_TB_DEFAULT_4K,
            "sqlite_theoretical_max_tb_64k": self.SQLITE_THEORETICAL_MAX_TB_MAX_64K,
            "shards": self.catalog,
        }
        self.catalog_path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    def _load_catalog(self) -> None:
        data = json.loads(self.catalog_path.read_text(encoding="utf-8"))
        self.catalog = list(data.get("shards", []))
        self._active_index = int(data.get("active_shard_index", 1))
        _, primary, _ = self._shard_paths(self._active_index)
        self._conn = sqlite3.connect(str(primary))
        self._init_schema(self._conn)

    def _open_new_shard(self, shard_index: int) -> None:
        if self._conn is not None:
            self._conn.close()
        sid, primary, backup = self._shard_paths(shard_index)
        self._active_index = shard_index
        self._conn = sqlite3.connect(str(primary))
        self._init_schema(self._conn)
        entry = ShardCatalogEntry(
            shard_id=sid,
            shard_index=shard_index,
            primary_path=str(primary),
            backup_path=str(backup),
            status="active",
            bytes_size=primary.stat().st_size if primary.exists() else 0,
            row_count=0,
            primary_sha256="",
            backup_sha256="",
            sealed_at_ts=0.0,
        )
        self.catalog.append(asdict(entry))
        self._save_catalog()

    def _active_shard_bytes(self) -> int:
        _, primary, _ = self._shard_paths(self._active_index)
        total = primary.stat().st_size if primary.exists() else 0
        wal = Path(f"{primary}-wal")
        if wal.exists():
            total += wal.stat().st_size
        return total

    def _count_rows(self, conn: sqlite3.Connection) -> int:
        c1 = int(conn.execute("SELECT COUNT(*) FROM oak_nodes").fetchone()[0])
        c2 = int(conn.execute("SELECT COUNT(*) FROM assimilation_links").fetchone()[0])
        c3 = int(conn.execute("SELECT COUNT(*) FROM engram_journal").fetchone()[0])
        return c1 + c2 + c3

    def backup_and_seal_active_shard(self, open_next: bool = True) -> ShardCatalogEntry:
        """Checkpoint WAL, run atomic SQLite online backup, seal SHA-256 digests, and optionally switch to next shard."""
        assert self._conn is not None
        sid, primary, backup = self._shard_paths(self._active_index)
        self._conn.commit()
        self._conn.execute("PRAGMA wal_checkpoint(TRUNCATE);")
        rows = self._count_rows(self._conn)

        # Atomic online backup via stdlib sqlite3.Connection.backup
        if backup.exists():
            backup.unlink()
        bconn = sqlite3.connect(str(backup))
        try:
            self._conn.backup(bconn)
            bconn.execute("PRAGMA wal_checkpoint(TRUNCATE);")
            bconn.commit()
        finally:
            bconn.close()

        # Close primary briefly so its on-disk digest is completely settled before sealing
        self._conn.close()
        self._conn = None

        p_sha = self._sha256_file(primary)
        b_sha = self._sha256_file(backup)
        size_b = primary.stat().st_size if primary.exists() else 0

        sealed = ShardCatalogEntry(
            shard_id=sid,
            shard_index=self._active_index,
            primary_path=str(primary),
            backup_path=str(backup),
            status="sealed_readonly" if open_next else "active",
            bytes_size=size_b,
            row_count=rows,
            primary_sha256=p_sha,
            backup_sha256=b_sha,
            sealed_at_ts=round(time.time(), 3),
        )
        for i, rec in enumerate(self.catalog):
            if rec["shard_id"] == sid:
                self.catalog[i] = asdict(sealed)
                break
        self._save_catalog()

        if open_next:
            self._open_new_shard(self._active_index + 1)
        else:
            self._conn = sqlite3.connect(str(primary))
            self._init_schema(self._conn)
        return sealed

    def _maybe_rollover(self) -> bool:
        if self._active_shard_bytes() >= self.max_shard_bytes:
            self.backup_and_seal_active_shard(open_next=True)
            return True
        return False

    def record_node(
        self,
        node_id: str,
        layer_idx: int,
        branch_idx: int,
        stage_label: str,
        topic: str,
        quality: float,
        efficiency: float,
        payload: Dict[str, Any],
        tick: int,
    ) -> bool:
        """Insert a horizontal or trunk oak node; returns True if this write triggered a shard rollover."""
        assert self._conn is not None
        self._conn.execute(
            """
            INSERT OR REPLACE INTO oak_nodes
            (node_id, layer_idx, branch_idx, stage_label, topic, quality, efficiency, payload_json, created_tick)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                node_id,
                int(layer_idx),
                int(branch_idx),
                stage_label,
                topic,
                float(quality),
                float(efficiency),
                json.dumps(payload, sort_keys=True),
                int(tick),
            ),
        )
        self._conn.commit()
        return self._maybe_rollover()

    def record_assimilation(
        self,
        link_id: str,
        from_layer: int,
        to_layer: int,
        trunk_node_id: str,
        child_ids: Tuple[str, ...],
        compression_ratio: float,
        layer_efficiency: float,
        tick: int,
    ) -> bool:
        """Record an upward layer-to-layer assimilation event; returns True if rollover occurred."""
        assert self._conn is not None
        self._conn.execute(
            """
            INSERT OR REPLACE INTO assimilation_links
            (link_id, from_layer, to_layer, trunk_node_id, child_ids_json, compression_ratio, layer_efficiency, created_tick)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                link_id,
                int(from_layer),
                int(to_layer),
                trunk_node_id,
                json.dumps(list(child_ids)),
                float(compression_ratio),
                float(layer_efficiency),
                int(tick),
            ),
        )
        self._conn.commit()
        return self._maybe_rollover()

    def record_engram(
        self,
        engram_id: str,
        layer_idx: int,
        summary: str,
        blob_text: str,
        tick: int,
    ) -> bool:
        """Persist an episodic memory engram; returns True if this write triggered a shard rollover."""
        assert self._conn is not None
        self._conn.execute(
            """
            INSERT OR REPLACE INTO engram_journal
            (engram_id, layer_idx, summary, blob_text, created_tick)
            VALUES (?, ?, ?, ?, ?)
            """,
            (engram_id, int(layer_idx), summary, blob_text, int(tick)),
        )
        self._conn.commit()
        return self._maybe_rollover()

    def _resolve_readable_shard_path(self, rec: Dict[str, Any]) -> Tuple[Path, bool]:
        """Return a verified readable path for a shard, automatically failing over to backup if primary is corrupted."""
        primary = Path(rec["primary_path"])
        backup = Path(rec["backup_path"])
        if rec["status"] == "active":
            return primary, False

        expected_sha = rec.get("primary_sha256", "")
        if primary.exists() and expected_sha and self._sha256_file(primary) == expected_sha:
            return primary, False

        # Primary missing or corrupted -> verify backup and failover cleanly
        expected_b_sha = rec.get("backup_sha256", "")
        if backup.exists() and (not expected_b_sha or self._sha256_file(backup) == expected_b_sha):
            return backup, True
        raise RuntimeError(f"Both primary and backup shards failed integrity check for {rec['shard_id']}")

    def fetch_all_nodes(self) -> Tuple[List[Dict[str, Any]], int]:
        """Federated read across all sealed + active shards with automatic backup failover."""
        nodes_by_id: Dict[str, Dict[str, Any]] = {}
        failovers = 0
        for rec in self.catalog:
            path, used_backup = self._resolve_readable_shard_path(rec)
            conn = sqlite3.connect(str(path))
            try:
                rows = conn.execute(
                    "SELECT node_id, layer_idx, branch_idx, stage_label, topic, quality, efficiency, created_tick FROM oak_nodes"
                ).fetchall()
            finally:
                conn.close()
            if used_backup:
                failovers += 1
                self.failover_events.append(
                    VaultFailoverEvent(
                        shard_id=rec["shard_id"],
                        reason="primary_sha256_mismatch_or_missing",
                        recovered_from_backup=True,
                        rows_recovered=len(rows),
                    )
                )
            for r in rows:
                nodes_by_id[r[0]] = {
                    "node_id": r[0],
                    "layer_idx": r[1],
                    "branch_idx": r[2],
                    "stage_label": r[3],
                    "topic": r[4],
                    "quality": r[5],
                    "efficiency": r[6],
                    "created_tick": r[7],
                    "shard_id": rec["shard_id"],
                }
        return list(nodes_by_id.values()), failovers

    def fetch_all_assimilations(self) -> List[Dict[str, Any]]:
        """Federated read of all upward layer assimilation links across every shard."""
        links: Dict[str, Dict[str, Any]] = {}
        for rec in self.catalog:
            path, _ = self._resolve_readable_shard_path(rec)
            conn = sqlite3.connect(str(path))
            try:
                rows = conn.execute(
                    "SELECT link_id, from_layer, to_layer, trunk_node_id, child_ids_json, compression_ratio, layer_efficiency, created_tick FROM assimilation_links"
                ).fetchall()
            finally:
                conn.close()
            for r in rows:
                links[r[0]] = {
                    "link_id": r[0],
                    "from_layer": r[1],
                    "to_layer": r[2],
                    "trunk_node_id": r[3],
                    "child_ids": json.loads(r[4]),
                    "compression_ratio": r[5],
                    "layer_efficiency": r[6],
                    "created_tick": r[7],
                }
        return list(links.values())

    def close(self) -> None:
        if self._conn is not None:
            self._conn.commit()
            self._conn.close()
            self._conn = None
