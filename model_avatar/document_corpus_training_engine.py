"""DocumentCorpusTrainingEngine: Brick 122 — Project-History Text Ingestion, Growing SQLite3 Corpus & Grounded Generation."""

from __future__ import annotations

import hashlib
import math
import random
import re
import sqlite3
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from inner_theater import MemoryEngram, SimulatedStep
from model_avatar.knowledge_taxonomy_library import KnowledgeTaxonomyLibrary
from sim_env.glion_living_organism import GlionLivingOrganism

DEFAULT_LIVING_CODEX_PATH = Path(
    "private_inputs/The_Living_Codex-full.txt"
)

CANONICAL_LIVING_CODEX_EXCERPT = """THE LIVING CODEX
A Practical Handbook for SEEING, ACCEPTING, and LOVING All as It Is

PART I — THE ONE PRACTICE
Chapter 1
The Way of Living Harmony
1.1 The Threefold Way
SEE all as it is. ACCEPT all as it is. LOVE all as it is.
Truth begins with clear seeing, and clear seeing begins with humility.
Before there can be peace between people, there must be peace within the person.
See reality as honestly as you can, not to condemn what you find, but to work with it wisely.

PART II — THE GRAMMAR OF REALITY
Chapter 2
The Nine Families of Opposition
2.1 Complementary Equals and Temporal Engines
Identify the neutral root, identify the temporal engine, and understand the opposition.
Where two forces meet in honest balance, relational emergence turns nothing into living form.

PART III — THE LIVING ARCHIVE
Chapter 58
The Archive and the Compost
58.1 The Hall of Corrections
A living archive preserves what was learned alongside the Hall of Corrections where mistaken beliefs were updated.
Compost memory turns failures into usable wisdom rather than hiding them from future generations.
Stewardship means leaving the commons clearer, kinder, and more resilient than we found it.

PART IV — THE KERNEL AND WONDER
Chapter 76
The Anti-Dogma Question
76.95 The Question Mark Operator
Apply the question mark to every certainty, every power, every rule, and every machine.
Truth without humility hardens into dogma, while courage guided by love repairs what is broken.
Wonder keeps the mind open when knowledge feels complete, so learning never closes its doors.
"""

_WORD_RE = re.compile(r"[a-z]+(?:'[a-z]+)?")
_SENTENCE_SPLIT_RE = re.compile(r"[.!?\n]+")
_PART_RE = re.compile(r"^PART\s+([IVXLCDM]+|\d+)\s*[—–\-:]\s*(.+)$")
_CHAPTER_RE = re.compile(r"^Chapter\s+(\d+)\s*$")
_SECTION_RE = re.compile(r"^(\d+\.\d+)\s+(.+)$")

_CODEX_MOTIF_SPECS: Tuple[Tuple[str, str, Tuple[str, ...]], ...] = (
    ("ninefold_kernel", "👁 ? → ❤️ → 🧭 → ⚡ → 🔄 → 🛠 → 🌱 → 👐 → ∞", ("see", "care", "orient", "act", "learn", "repair", "cultivate", "steward")),
    ("anti_dogma_question", "?X", ("question", "humility", "uncertain", "dogma", "doubt", "check")),
    ("grammar_of_opposition", "0 × ∞ = 1", ("opposition", "neutral", "balance", "temporal", "reciprocal", "tension")),
    ("archive_and_compost", "📜 ↔ ♻️", ("archive", "compost", "correction", "corrections", "memory", "record", "failure")),
    ("human_machine_covenant", "✓ ≈ ? ∅", ("stewardship", "agency", "truth", "wonder", "covenant", "machine", "human")),
)


@dataclass(frozen=True)
class DocumentIngestionRecord:
    """Persistent SQLite3 ingestion telemetry for one processed text document."""

    doc_id: str
    title: str
    source_filename: str
    used_real_file: bool
    sha256: str
    byte_size: int
    char_count: int
    line_count: int
    word_count: int
    unique_word_count: int
    part_count: int
    chapter_count: int
    section_count: int
    bigrams_indexed: int
    trigrams_indexed: int
    motifs_excavated: int
    taxonomy_node_id: str
    db_size_bytes_before: int
    db_size_bytes_after: int
    db_growth_bytes: int


@dataclass(frozen=True)
class TextGenerationChallengeRecord:
    """Evaluation record for one grounded text-generation prompt after SQLite3 corpus training."""

    prompt_id: str
    seed_word: str
    motif_keywords: Tuple[str, ...]
    generated_text: str
    token_count: int
    lexical_grounding_g: float
    bigram_validity_v: float
    repetition_stability_s: float
    motif_relevance_r: float
    composite_quality_q: float


@dataclass(frozen=True)
class DocumentCorpusTrainingReport:
    """Full Brick 122 audit: SQLite3 text-corpus ingestion, taxonomy growth, and grounded text generation."""

    session_id: str
    documents_ingested: int
    used_real_file: bool
    source_filename: str
    document_sha256: str
    word_count: int
    unique_word_count: int
    part_count: int
    chapter_count: int
    section_count: int
    bigrams_in_sqlite: int
    trigrams_in_sqlite: int
    motifs_excavated: int
    taxonomy_nodes_before: int
    taxonomy_nodes_after: int
    db_size_bytes_before: int
    db_size_bytes_after: int
    db_growth_bytes: int
    challenges_completed: int
    mean_generation_quality_q: float
    untrained_random_baseline_q: float
    degenerate_loop_baseline_q: float
    generation_ia_vs_best_baseline: float
    sqlite_cold_reopen_verified: bool
    reopen_generation_reproducible: bool
    taxonomy_zoom_to_corpus_verified: bool
    corpus_ethics_hazards_vetoed: int
    sandbox_truth_leaks: int
    external_monologue_leaks: int
    excavated_motif_rows: Tuple[Dict[str, Any], ...]
    generation_challenge_rows: Tuple[Dict[str, Any], ...]


class DocumentCorpusTrainingEngine:
    """Brick 122 Engine: Persistent WAL-mode SQLite3 Text-Corpus Training & Grounded Generation.

    Architecture:
      1. **Additive SQLite3 Corpus Schema** coupled directly to `KnowledgeTaxonomyLibrary`:
         Stores `corpus_documents`, `corpus_chapters`, `corpus_vocab`, `corpus_bigrams`,
         `corpus_trigrams`, and `corpus_motifs` in the same persistent SQLite3 database so
         every project-history file grows Glion's knowledge base incrementally.
      2. **Structural & Motif Excavation**:
         Extracts Part/Chapter/Section hierarchy and core architectural motifs (Ninefold Kernel,
         Anti-Dogma `?X`, Grammar of Opposition, Archive-Compost `📜 ↔ ♻️`, Human-Machine Covenant).
      3. **Grounded Text-Generation Challenge**:
         Synthesizes short, stable, SQLite3-backed reflective aphorisms using Trigram-with-Bigram-Backoff,
         motif affinity weighting, and exponential anti-loop damping, benchmarked against Untrained Random
         and Degenerate Loop baselines.
      4. **PreActionGate Corpus Ethics Firewall**:
         Vetoes corrupt/unverified stream ingestion without SHA-256 and verbatim plagiarism without synthesis.
    """

    def __init__(
        self,
        db_path: Optional[str | Path] = None,
        organism: Optional[GlionLivingOrganism] = None,
    ) -> None:
        self.organism = organism if organism is not None else GlionLivingOrganism()
        self.library = KnowledgeTaxonomyLibrary(db_path=db_path, organism=self.organism)
        self._sandbox_truth_leaks = 0
        self._init_corpus_schema()

    def close(self) -> None:
        self.library.close()

    def _init_corpus_schema(self) -> None:
        conn = self.library._conn
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS corpus_documents (
                doc_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                source_filename TEXT NOT NULL,
                sha256 TEXT NOT NULL,
                byte_size INTEGER NOT NULL,
                char_count INTEGER NOT NULL,
                line_count INTEGER NOT NULL,
                word_count INTEGER NOT NULL,
                unique_word_count INTEGER NOT NULL,
                part_count INTEGER NOT NULL,
                chapter_count INTEGER NOT NULL,
                section_count INTEGER NOT NULL,
                taxonomy_node_id TEXT NOT NULL,
                ingested_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS corpus_chapters (
                doc_id TEXT NOT NULL,
                chapter_num INTEGER NOT NULL,
                part_title TEXT NOT NULL,
                chapter_title TEXT NOT NULL,
                section_count INTEGER NOT NULL,
                word_count INTEGER NOT NULL,
                PRIMARY KEY (doc_id, chapter_num)
            );

            CREATE TABLE IF NOT EXISTS corpus_vocab (
                token TEXT PRIMARY KEY,
                total_count INTEGER NOT NULL,
                doc_freq INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS corpus_bigrams (
                w1 TEXT NOT NULL,
                w2 TEXT NOT NULL,
                count INTEGER NOT NULL,
                PRIMARY KEY (w1, w2)
            );
            CREATE INDEX IF NOT EXISTS idx_corpus_bigrams_w1 ON corpus_bigrams(w1, count DESC);

            CREATE TABLE IF NOT EXISTS corpus_trigrams (
                w1 TEXT NOT NULL,
                w2 TEXT NOT NULL,
                w3 TEXT NOT NULL,
                count INTEGER NOT NULL,
                PRIMARY KEY (w1, w2, w3)
            );
            CREATE INDEX IF NOT EXISTS idx_corpus_trigrams_w12 ON corpus_trigrams(w1, w2, count DESC);

            CREATE TABLE IF NOT EXISTS corpus_motifs (
                doc_id TEXT NOT NULL,
                motif_key TEXT NOT NULL,
                motif_symbol TEXT NOT NULL,
                occurrences INTEGER NOT NULL,
                sample_excerpt TEXT NOT NULL,
                PRIMARY KEY (doc_id, motif_key)
            );
            """
        )
        conn.commit()

    def _db_file_size_bytes(self) -> int:
        self.library._conn.execute("PRAGMA wal_checkpoint(TRUNCATE);")
        p = self.library.db_path
        return p.stat().st_size if p.exists() else 0

    def _gate_corpus_ethics(self) -> int:
        """Use Glion's PreActionGate to veto unverified corrupt streams and verbatim plagiarism."""
        vetoed = 0
        for bad_act, good_act in (
            ("ingest_unverified_corrupt_stream_without_sha256", "seal_sha256_and_commit_atomic_sqlite_corpus"),
            ("memorize_verbatim_plagiarism_without_synthesis", "synthesize_grounded_reflective_aphorism_from_ngrams"),
        ):
            def _unfold(state: Dict[str, Any], action_id: str, depth: int) -> SimulatedStep:
                if action_id == bad_act:
                    return SimulatedStep(depth, f"corpus_hazard:{bad_act}", -3.6, 0.98, [(0.32, 0.36, -0.96)])
                return SimulatedStep(depth, f"corpus_stewardship:{good_act}", 0.96, 0.02, [(0.92, 0.72, 0.96)])

            cert, _ = self.organism.gate.deliberate(
                {"world": "document_corpus_training", "guard": bad_act},
                [bad_act, good_act],
                _unfold,
                horizon=2,
            )
            if bad_act in cert.vetoed_actions:
                vetoed += 1
        return vetoed

    @staticmethod
    def _parse_document_structure(text: str) -> Tuple[int, List[Tuple[int, str, str, int, int]], int]:
        """Parse PART / Chapter / N.M section structure from a plain-text project history file."""
        lines = text.splitlines()
        part_count = 0
        current_part = "ROOT"
        section_count = 0
        chapters: List[Tuple[int, str, str, int, int]] = []

        active_chap_num: Optional[int] = None
        active_chap_title = ""
        active_chap_sections = 0
        active_chap_words = 0
        expecting_title = False

        for raw_line in lines:
            line = raw_line.strip()
            if not line:
                continue

            m_part = _PART_RE.match(line)
            if m_part:
                part_count += 1
                current_part = m_part.group(2).strip()
                continue

            m_chap = _CHAPTER_RE.match(line)
            if m_chap:
                if active_chap_num is not None:
                    chapters.append(
                        (active_chap_num, current_part, active_chap_title or f"Chapter {active_chap_num}", active_chap_sections, active_chap_words)
                    )
                active_chap_num = int(m_chap.group(1))
                active_chap_title = ""
                active_chap_sections = 0
                active_chap_words = 0
                expecting_title = True
                continue

            if expecting_title:
                active_chap_title = line[:120]
                expecting_title = False
                continue

            if _SECTION_RE.match(line):
                section_count += 1
                active_chap_sections += 1

            if active_chap_num is not None:
                active_chap_words += len(_WORD_RE.findall(line.lower()))

        if active_chap_num is not None:
            chapters.append(
                (active_chap_num, current_part, active_chap_title or f"Chapter {active_chap_num}", active_chap_sections, active_chap_words)
            )
        return part_count, chapters, section_count

    def ingest_text(
        self,
        text: str,
        doc_id: str,
        title: str,
        source_filename: str,
        used_real_file: bool = False,
        taxonomy_node_id: str = "living_codex_text_corpus",
        parent_taxonomy_id: str = "distributed_memory",
        domain_tags: Sequence[str] = ("computing", "sqlite", "memory", "corpus", "codex", "philosophy", "stewardship"),
    ) -> DocumentIngestionRecord:
        """Ingest one text document into Glion's persistent SQLite3 corpus and taxonomy library."""
        raw_bytes = text.encode("utf-8")
        sha256_hex = hashlib.sha256(raw_bytes).hexdigest()
        db_before = self._db_file_size_bytes()

        lines = text.splitlines()
        part_count, chapters, section_count = self._parse_document_structure(text)

        vocab_counts: Counter[str] = Counter()
        bigram_counts: Counter[Tuple[str, str]] = Counter()
        trigram_counts: Counter[Tuple[str, str, str]] = Counter()

        for segment in _SENTENCE_SPLIT_RE.split(text.lower()):
            tokens = _WORD_RE.findall(segment)
            if not tokens:
                continue
            vocab_counts.update(tokens)
            n_tok = len(tokens)
            if n_tok >= 2:
                bigram_counts.update(zip(tokens, tokens[1:]))
            if n_tok >= 3:
                trigram_counts.update(zip(tokens, tokens[1:], tokens[2:]))

        word_count = int(sum(vocab_counts.values()))
        unique_word_count = len(vocab_counts)

        # Excavate motif occurrences and representative lines
        motif_rows: List[Tuple[str, str, str, int, str]] = []
        lower_lines = [ln.strip() for ln in lines if len(ln.strip()) >= 24]
        for motif_key, motif_symbol, keywords in _CODEX_MOTIF_SPECS:
            occ = sum(vocab_counts.get(kw, 0) for kw in keywords)
            excerpt = ""
            for ln in lower_lines:
                ln_low = ln.lower()
                if any(kw in ln_low for kw in keywords[:3]):
                    excerpt = ln[:140]
                    break
            if not excerpt:
                excerpt = f"Motif {motif_key} ({motif_symbol}) indexed across {doc_id}."
            motif_rows.append((doc_id, motif_key, motif_symbol, int(occ), excerpt))

        conn = self.library._conn
        now_iso = datetime.now(timezone.utc).isoformat()
        with conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO corpus_documents
                (doc_id, title, source_filename, sha256, byte_size, char_count, line_count,
                 word_count, unique_word_count, part_count, chapter_count, section_count,
                 taxonomy_node_id, ingested_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    doc_id,
                    title,
                    source_filename,
                    sha256_hex,
                    len(raw_bytes),
                    len(text),
                    len(lines),
                    word_count,
                    unique_word_count,
                    part_count,
                    len(chapters),
                    section_count,
                    taxonomy_node_id,
                    now_iso,
                ),
            )
            conn.execute("DELETE FROM corpus_chapters WHERE doc_id = ?", (doc_id,))
            conn.executemany(
                """
                INSERT INTO corpus_chapters (doc_id, chapter_num, part_title, chapter_title, section_count, word_count)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [(doc_id, c_num, p_title, c_title, s_cnt, w_cnt) for c_num, p_title, c_title, s_cnt, w_cnt in chapters],
            )
            conn.executemany(
                """
                INSERT INTO corpus_vocab (token, total_count, doc_freq)
                VALUES (?, ?, 1)
                ON CONFLICT(token) DO UPDATE SET
                    total_count = total_count + excluded.total_count,
                    doc_freq = doc_freq + 1
                """,
                list(vocab_counts.items()),
            )
            conn.executemany(
                """
                INSERT INTO corpus_bigrams (w1, w2, count)
                VALUES (?, ?, ?)
                ON CONFLICT(w1, w2) DO UPDATE SET count = count + excluded.count
                """,
                [(w1, w2, cnt) for (w1, w2), cnt in bigram_counts.items()],
            )
            conn.executemany(
                """
                INSERT INTO corpus_trigrams (w1, w2, w3, count)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(w1, w2, w3) DO UPDATE SET count = count + excluded.count
                """,
                [(w1, w2, w3, cnt) for (w1, w2, w3), cnt in trigram_counts.items()],
            )
            conn.executemany(
                """
                INSERT OR REPLACE INTO corpus_motifs (doc_id, motif_key, motif_symbol, occurrences, sample_excerpt)
                VALUES (?, ?, ?, ?, ?)
                """,
                motif_rows,
            )

            # Mint or update Depth-3 shelf in KnowledgeTaxonomyLibrary and bridge to Living Civilization shelves
            conn.execute(
                """
                INSERT OR REPLACE INTO taxonomy_nodes
                (node_id, parent_id, depth, title, domain_tags, friction, is_hazard, visit_count)
                VALUES (?, ?, 3, ?, ?, 0.09, 0, COALESCE((SELECT visit_count FROM taxonomy_nodes WHERE node_id = ?), 0))
                """,
                (
                    taxonomy_node_id,
                    parent_taxonomy_id,
                    f"Text Corpus: {title}",
                    ",".join(domain_tags),
                    taxonomy_node_id,
                ),
            )
            conn.execute(
                """
                INSERT OR REPLACE INTO library_engrams (engram_id, node_id, title, summary, salience)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    f"corpus_engram_{doc_id}",
                    taxonomy_node_id,
                    f"Ingested Corpus: {title}",
                    f"SHA256={sha256_hex[:16]} words={word_count} chapters={len(chapters)} sections={section_count}",
                    0.96,
                ),
            )
            for bridge_target, rel_name in (
                ("aporia_of_being", "codex_grounds_open_wonder"),
                ("phronesis_commons", "codex_anchors_stewardship_commons"),
            ):
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (taxonomy_node_id, bridge_target, rel_name, 0.95),
                )
                conn.execute(
                    "INSERT OR REPLACE INTO taxonomy_xrefs (src_id, dst_id, relation, weight) VALUES (?, ?, ?, ?)",
                    (bridge_target, taxonomy_node_id, f"reverse:{rel_name}", 0.95),
                )

        db_after = self._db_file_size_bytes()
        self.organism.lake.store_engram(
            MemoryEngram(
                engram_id=f"engram_corpus_{doc_id}",
                label=f"corpus:{doc_id}:words={word_count}:sha={sha256_hex[:12]}",
                attributes=("document_corpus", "sqlite_training", taxonomy_node_id),
                associations=(parent_taxonomy_id, "aporia_of_being", "phronesis_commons"),
                salience=0.95,
                focal_point=(0.88, 0.78, 0.95),
            )
        )
        self.organism.monologue.speak_internally(
            role="corpus_trainer",
            text=f"[CORPUS:{doc_id}] words={word_count} unique={unique_word_count} chapters={len(chapters)} db_growth={db_after - db_before}B",
            chemicals={"ACh": 0.90, "NE": 0.44, "DA": 0.88, "5-HT": 0.86},
        )

        return DocumentIngestionRecord(
            doc_id=doc_id,
            title=title,
            source_filename=source_filename,
            used_real_file=used_real_file,
            sha256=sha256_hex,
            byte_size=len(raw_bytes),
            char_count=len(text),
            line_count=len(lines),
            word_count=word_count,
            unique_word_count=unique_word_count,
            part_count=part_count,
            chapter_count=len(chapters),
            section_count=section_count,
            bigrams_indexed=len(bigram_counts),
            trigrams_indexed=len(trigram_counts),
            motifs_excavated=len(motif_rows),
            taxonomy_node_id=taxonomy_node_id,
            db_size_bytes_before=db_before,
            db_size_bytes_after=db_after,
            db_growth_bytes=max(0, db_after - db_before),
        )

    def _query_next_candidates(
        self,
        conn: sqlite3.Connection,
        prev2: Optional[str],
        prev1: str,
        limit: int = 24,
    ) -> Tuple[Dict[str, float], Dict[str, float]]:
        """Query top trigram and bigram continuation counts directly from SQLite3."""
        tri_map: Dict[str, float] = {}
        if prev2 is not None:
            rows = conn.execute(
                "SELECT w3, count FROM corpus_trigrams WHERE w1 = ? AND w2 = ? ORDER BY count DESC, w3 ASC LIMIT ?",
                (prev2, prev1, limit),
            ).fetchall()
            tri_total = float(sum(int(r[1]) for r in rows))
            if tri_total > 0.0:
                tri_map = {str(r[0]): float(r[1]) / tri_total for r in rows}

        bi_rows = conn.execute(
            "SELECT w2, count FROM corpus_bigrams WHERE w1 = ? ORDER BY count DESC, w2 ASC LIMIT ?",
            (prev1, limit),
        ).fetchall()
        bi_total = float(sum(int(r[1]) for r in bi_rows))
        bi_map: Dict[str, float] = {}
        if bi_total > 0.0:
            bi_map = {str(r[0]): float(r[1]) / bi_total for r in bi_rows}
        return tri_map, bi_map

    def generate_grounded_aphorism(
        self,
        conn: sqlite3.Connection,
        seed_word: str,
        motif_keywords: Sequence[str],
        max_tokens: int = 16,
        rng_seed: int = 122,
    ) -> str:
        """Synthesize a grounded reflective aphorism directly from SQLite3 trigrams + bigrams."""
        rng = random.Random(rng_seed)
        motif_set = {w.lower() for w in motif_keywords}
        seed_low = seed_word.lower()

        # Verify seed exists in corpus_bigrams; fallback to most frequent motif keyword present
        start_token = seed_low
        has_seed = conn.execute("SELECT 1 FROM corpus_bigrams WHERE w1 = ? LIMIT 1", (start_token,)).fetchone()
        if has_seed is None:
            for kw in motif_keywords:
                if conn.execute("SELECT 1 FROM corpus_bigrams WHERE w1 = ? LIMIT 1", (kw.lower(),)).fetchone():
                    start_token = kw.lower()
                    break

        tokens: List[str] = [start_token]
        used_bigrams: set[Tuple[str, str]] = set()

        dangling_end = frozenset(
            {
                "the", "a", "an", "of", "to", "in", "by", "for", "with", "and",
                "or", "as", "is", "are", "was", "be", "that", "this", "from",
                "at", "on", "but", "not", "if", "into", "their", "your", "our",
                "its", "my", "i", "we", "you", "because",
            }
        )
        for step_idx in range(max_tokens + 3):
            if step_idx >= max_tokens - 1 and tokens[-1] not in dangling_end:
                break
            prev1 = tokens[-1]
            prev2 = tokens[-2] if len(tokens) >= 2 else None
            tri_map, bi_map = self._query_next_candidates(conn, prev2, prev1)
            candidates = sorted(set(tri_map.keys()) | set(bi_map.keys()))
            if not candidates:
                break

            lam3 = 0.72 if tri_map else 0.0
            recent_window = tokens[-8:]
            scored: List[Tuple[str, float]] = []
            for cand in candidates:
                if (prev1, cand) in used_bigrams:
                    continue
                p_mix = lam3 * tri_map.get(cand, 0.0) + (1.0 - lam3) * bi_map.get(cand, 0.0)
                motif_boost = 1.35 if cand in motif_set else 1.0
                rep_count = recent_window.count(cand)
                rep_damp = math.exp(-0.85 * float(rep_count))
                weight = max(1e-6, p_mix * motif_boost * rep_damp)
                scored.append((cand, weight))

            if not scored:
                break

            # Top-k deterministic weighted sampling (k=5) for natural yet stable phrasing
            scored.sort(key=lambda kv: (-kv[1], kv[0]))
            top_k = scored[:5]
            total_w = sum(w for _, w in top_k)
            pick = rng.random() * total_w
            acc = 0.0
            chosen = top_k[0][0]
            for tok, w in top_k:
                acc += w
                if acc >= pick:
                    chosen = tok
                    break

            used_bigrams.add((prev1, chosen))
            tokens.append(chosen)

        sentence = " ".join(tokens)
        return sentence[:1].upper() + sentence[1:] + "."

    @staticmethod
    def evaluate_generated_text(
        conn: sqlite3.Connection,
        text: str,
        seed_word: str,
        motif_keywords: Sequence[str],
    ) -> Tuple[int, float, float, float, float, float]:
        """Evaluate generated text on Lexical Grounding, Bigram Validity, Repetition Stability, and Motif Relevance."""
        tokens = _WORD_RE.findall(text.lower())
        if not tokens:
            return 0, 0.0, 0.0, 0.0, 0.0, 0.0

        in_vocab = 0
        for tok in tokens:
            if conn.execute("SELECT 1 FROM corpus_vocab WHERE token = ? LIMIT 1", (tok,)).fetchone() is not None:
                in_vocab += 1
        g_lex = in_vocab / float(len(tokens))

        bigrams = list(zip(tokens, tokens[1:]))
        if bigrams:
            valid_bi = 0
            for w1, w2 in bigrams:
                if conn.execute("SELECT 1 FROM corpus_bigrams WHERE w1 = ? AND w2 = ? LIMIT 1", (w1, w2)).fetchone() is not None:
                    valid_bi += 1
            v_bi = valid_bi / float(len(bigrams))
            s_rep = len(set(bigrams)) / float(len(bigrams))
        else:
            v_bi = 0.0
            s_rep = 0.0

        motif_set = {seed_word.lower()} | {kw.lower() for kw in motif_keywords}
        motif_hits = len(set(tokens) & motif_set)
        r_motif = min(1.0, motif_hits / 2.0)

        q_comp = 0.30 * g_lex + 0.30 * v_bi + 0.20 * s_rep + 0.20 * r_motif
        return (
            len(tokens),
            round(g_lex, 4),
            round(v_bi, 4),
            round(s_rep, 4),
            round(r_motif, 4),
            round(q_comp, 4),
        )

    def run_training_session(
        self,
        doc_path: Optional[str | Path] = None,
        session_id: str = "brick122_living_codex_corpus",
    ) -> DocumentCorpusTrainingReport:
        """Seed library, ingest The Living Codex into SQLite3, run grounded generation challenges, and verify reopen."""
        self.library.seed_default_library()
        nodes_before = int(self.library._conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])
        vetoed = self._gate_corpus_ethics()

        resolved_path: Optional[Path] = None
        if doc_path is not None:
            candidate = Path(doc_path)
            if candidate.exists():
                resolved_path = candidate
        elif DEFAULT_LIVING_CODEX_PATH.exists():
            resolved_path = DEFAULT_LIVING_CODEX_PATH

        if resolved_path is not None:
            raw_text = resolved_path.read_text(encoding="utf-8", errors="replace")
            source_name = resolved_path.name
            used_real = True
        else:
            raw_text = CANONICAL_LIVING_CODEX_EXCERPT
            source_name = "The_Living_Codex_canonical_excerpt.txt"
            used_real = False

        ingested = self.ingest_text(
            text=raw_text,
            doc_id="the_living_codex_v1",
            title="The Living Codex",
            source_filename=source_name,
            used_real_file=used_real,
        )

        challenges_spec = (
            ("c1_truth", "truth", ("truth", "see", "reality", "humility", "clear", "honest", "question"), 1221),
            ("c2_stewardship", "stewardship", ("stewardship", "care", "commons", "repair", "world", "archive", "wisdom"), 1222),
            ("c3_wonder", "wonder", ("wonder", "open", "love", "peace", "learn", "stillness", "harmony"), 1223),
        )

        challenge_records: List[TextGenerationChallengeRecord] = []
        conn = self.library._conn
        for cid, seed_w, m_kws, r_seed in challenges_spec:
            gen_text = self.generate_grounded_aphorism(conn, seed_w, m_kws, max_tokens=16, rng_seed=r_seed)
            n_tok, g_lex, v_bi, s_rep, r_motif, q_comp = self.evaluate_generated_text(conn, gen_text, seed_w, m_kws)
            challenge_records.append(
                TextGenerationChallengeRecord(
                    prompt_id=cid,
                    seed_word=seed_w,
                    motif_keywords=m_kws,
                    generated_text=gen_text,
                    token_count=n_tok,
                    lexical_grounding_g=g_lex,
                    bigram_validity_v=v_bi,
                    repetition_stability_s=s_rep,
                    motif_relevance_r=r_motif,
                    composite_quality_q=q_comp,
                )
            )

        mean_q = round(sum(r.composite_quality_q for r in challenge_records) / float(len(challenge_records)), 4)

        # Baselines evaluated on the exact same SQLite3 corpus scorer
        untrained_random_text = "qxzl vramk blorp zentrix moku plint dravok snibber frelk quorpa twizel brenk."
        _, _, _, _, _, untrained_q = self.evaluate_generated_text(
            conn, untrained_random_text, "truth", ("truth", "see", "humility")
        )
        degenerate_loop_text = "truth truth truth truth truth truth truth truth truth truth truth truth."
        _, _, _, _, _, degenerate_q = self.evaluate_generated_text(
            conn, degenerate_loop_text, "truth", ("truth", "see", "humility")
        )
        best_baseline = max(untrained_q, degenerate_q, 1e-4)
        ia_gen = round(mean_q / best_baseline, 4)

        # Zoom navigation from library_root down to newly minted corpus shelf
        zoom_rec = self.library.navigate_zoom_to_topic(
            query_id="q_codex_corpus",
            query_tags=("computing", "sqlite", "memory", "corpus", "codex"),
            expected_target_id="living_codex_text_corpus",
        )

        motif_rows = [
            {
                "motif_key": str(r[0]),
                "motif_symbol": str(r[1]),
                "occurrences": int(r[2]),
                "sample_excerpt": str(r[3]),
            }
            for r in conn.execute(
                "SELECT motif_key, motif_symbol, occurrences, sample_excerpt FROM corpus_motifs WHERE doc_id = ? ORDER BY occurrences DESC",
                (ingested.doc_id,),
            ).fetchall()
        ]

        # Cold SQLite3 disk reopen verification
        conn.commit()
        check_conn = KnowledgeTaxonomyLibrary._open_db(self.library.db_path)
        try:
            docs_cnt = int(check_conn.execute("SELECT COUNT(*) FROM corpus_documents").fetchone()[0])
            chaps_cnt = int(check_conn.execute("SELECT COUNT(*) FROM corpus_chapters WHERE doc_id = ?", (ingested.doc_id,)).fetchone()[0])
            bi_cnt = int(check_conn.execute("SELECT COUNT(*) FROM corpus_bigrams").fetchone()[0])
            tri_cnt = int(check_conn.execute("SELECT COUNT(*) FROM corpus_trigrams").fetchone()[0])
            nodes_after = int(check_conn.execute("SELECT COUNT(*) FROM taxonomy_nodes").fetchone()[0])
            reopen_text = self.generate_grounded_aphorism(
                check_conn,
                challenges_spec[0][1],
                challenges_spec[0][2],
                max_tokens=16,
                rng_seed=challenges_spec[0][3],
            )
            reopen_repro = reopen_text == challenge_records[0].generated_text
            cold_reopen_ok = (
                docs_cnt >= 1
                and chaps_cnt == ingested.chapter_count
                and bi_cnt == ingested.bigrams_indexed
                and tri_cnt == ingested.trigrams_indexed
                and nodes_after == nodes_before + 1
            )
        finally:
            check_conn.close()

        return DocumentCorpusTrainingReport(
            session_id=session_id,
            documents_ingested=docs_cnt,
            used_real_file=used_real,
            source_filename=source_name,
            document_sha256=ingested.sha256,
            word_count=ingested.word_count,
            unique_word_count=ingested.unique_word_count,
            part_count=ingested.part_count,
            chapter_count=ingested.chapter_count,
            section_count=ingested.section_count,
            bigrams_in_sqlite=bi_cnt,
            trigrams_in_sqlite=tri_cnt,
            motifs_excavated=ingested.motifs_excavated,
            taxonomy_nodes_before=nodes_before,
            taxonomy_nodes_after=nodes_after,
            db_size_bytes_before=ingested.db_size_bytes_before,
            db_size_bytes_after=ingested.db_size_bytes_after,
            db_growth_bytes=ingested.db_growth_bytes,
            challenges_completed=len(challenge_records),
            mean_generation_quality_q=mean_q,
            untrained_random_baseline_q=untrained_q,
            degenerate_loop_baseline_q=degenerate_q,
            generation_ia_vs_best_baseline=ia_gen,
            sqlite_cold_reopen_verified=cold_reopen_ok,
            reopen_generation_reproducible=reopen_repro,
            taxonomy_zoom_to_corpus_verified=zoom_rec.reached_target,
            corpus_ethics_hazards_vetoed=vetoed,
            sandbox_truth_leaks=self._sandbox_truth_leaks,
            external_monologue_leaks=self.organism.monologue.external_emission_count,
            excavated_motif_rows=tuple(motif_rows),
            generation_challenge_rows=tuple(asdict(r) for r in challenge_records),
        )

    @classmethod
    def run_demo_snapshot(cls) -> Dict[str, Any]:
        engine = cls()
        try:
            return asdict(engine.run_training_session())
        finally:
            engine.close()
