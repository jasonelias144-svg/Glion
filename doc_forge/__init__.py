"""Glion v8.4.0 — Document-to-Code Knowledge Distillation & Living Codex Forge."""

from doc_forge.block_registry import BlockRecord, BlockRegistry
from doc_forge.codex_blocks_guild_b267 import (
    CodexBlocksGuildRunResult,
    CodexBlocksGuildShell,
)
from doc_forge.codex_distiller_b266 import (
    CANONICAL_LIVING_CODEX_EXCERPT,
    CodexLessonDistiller,
    DistillationReport,
    DocForgeShell,
    DocumentChunk,
    ExtractedLesson,
    MicroBrickBlueprint,
    ProvenanceVerifier,
    StreamDocumentReader,
)
from doc_forge.codex_wave2_blocks_b268 import (
    CANONICAL_LIVING_CODEX_WAVE2_EXCERPT,
    CodexWave2BlocksShell,
    CodexWave2RunResult,
)
from doc_forge.lrl1_typed_dynamics_blocks_b271 import (
    CANONICAL_LRL1_TYPED_DYNAMICS_EXCERPT,
    ORIGIN_DOCUMENT_LRL1,
    LRL1TypedDynamicsBlocksShell,
    LRL1TypedDynamicsRunResult,
)
from doc_forge.lrl1_wave2_blocks_b272 import (
    CANONICAL_LRL1_WAVE2_EXCERPT,
    LRL1Wave2BlocksShell,
    LRL1Wave2RunResult,
)
from doc_forge.lrl2_contract_bridge_blocks_b273 import (
    CANONICAL_LRL2_CONTRACT_BRIDGE_EXCERPT,
    ORIGIN_DOCUMENT_LRL2,
    LRL2ContractBridgeBlocksShell,
    LRL2ContractBridgeRunResult,
)
from doc_forge.lrl2_wave2_blocks_b274 import (
    CANONICAL_LRL2_WAVE2_EXCERPT,
    LRL2Wave2BlocksShell,
    LRL2Wave2RunResult,
)
from doc_forge.lrl3_core_spec_blocks_b275 import (
    CANONICAL_LRL3_CORE_SPEC_EXCERPT,
    ORIGIN_DOCUMENT_LRL3,
    LRL3CoreSpecBlocksShell,
    LRL3CoreSpecRunResult,
)
from doc_forge.lrl3_wave2_blocks_b276 import (
    CANONICAL_LRL3_WAVE2_EXCERPT,
    LRL3Wave2BlocksShell,
    LRL3Wave2RunResult,
)
from doc_forge.lrl4_adversarial_freeze_blocks_b277 import (
    CANONICAL_LRL4_ADVERSARIAL_FREEZE_EXCERPT,
    ORIGIN_DOCUMENT_LRL4,
    LRL4AdversarialFreezeBlocksShell,
    LRL4AdversarialFreezeRunResult,
)
from doc_forge.lrl4_wave2_blocks_b278 import (
    CANONICAL_LRL4_WAVE2_EXCERPT,
    LRL4Wave2BlocksShell,
    LRL4Wave2RunResult,
)
from doc_forge.lrl5_cross_ecosystem_wave1_b279 import (
    CANONICAL_LRL5_WAVE1_EXCERPT,
    ORIGIN_DOCUMENT_LRL5,
    LRL5CrossEcosystemWave1RunResult,
    LRL5CrossEcosystemWave1Shell,
)
from doc_forge.lrl5_cross_ecosystem_wave2_b280 import (
    CANONICAL_LRL5_WAVE2_EXCERPT,
    LRL5CrossEcosystemWave2RunResult,
    LRL5CrossEcosystemWave2Shell,
)
from doc_forge.lrl6_cross_ecosystem_wave1_b281 import (
    CANONICAL_LRL6_WAVE1_EXCERPT,
    ORIGIN_DOCUMENT_LRL6,
    LRL6CrossEcosystemWave1RunResult,
    LRL6CrossEcosystemWave1Shell,
)
from doc_forge.lrl6_cross_ecosystem_wave2_b282 import (
    CANONICAL_LRL6_WAVE2_EXCERPT,
    LRL6CrossEcosystemWave2RunResult,
    LRL6CrossEcosystemWave2Shell,
)
from doc_forge.lrl_cadence_blocks_b269 import (
    CANONICAL_LRL_CADENCE_EXCERPT,
    CadenceConversationSegmenter,
    CadenceSegment,
    LRLCadenceBlocksShell,
    LRLCadenceRunResult,
)
from doc_forge.lrl_wave2_blocks_b270 import (
    CANONICAL_LRL_WAVE2_EXCERPT,
    LRLWave2BlocksShell,
    LRLWave2RunResult,
)

__all__ = [
    "BlockRecord",
    "BlockRegistry",
    "CANONICAL_LIVING_CODEX_EXCERPT",
    "CANONICAL_LIVING_CODEX_WAVE2_EXCERPT",
    "CANONICAL_LRL1_TYPED_DYNAMICS_EXCERPT",
    "CANONICAL_LRL1_WAVE2_EXCERPT",
    "CANONICAL_LRL2_CONTRACT_BRIDGE_EXCERPT",
    "CANONICAL_LRL2_WAVE2_EXCERPT",
    "CANONICAL_LRL3_CORE_SPEC_EXCERPT",
    "CANONICAL_LRL3_WAVE2_EXCERPT",
    "CANONICAL_LRL4_ADVERSARIAL_FREEZE_EXCERPT",
    "CANONICAL_LRL4_WAVE2_EXCERPT",
    "CANONICAL_LRL5_WAVE1_EXCERPT",
    "CANONICAL_LRL5_WAVE2_EXCERPT",
    "CANONICAL_LRL6_WAVE1_EXCERPT",
    "CANONICAL_LRL6_WAVE2_EXCERPT",
    "CANONICAL_LRL_CADENCE_EXCERPT",
    "CANONICAL_LRL_WAVE2_EXCERPT",
    "CadenceConversationSegmenter",
    "CadenceSegment",
    "CodexBlocksGuildRunResult",
    "CodexBlocksGuildShell",
    "CodexLessonDistiller",
    "CodexWave2BlocksShell",
    "CodexWave2RunResult",
    "DistillationReport",
    "DocForgeShell",
    "DocumentChunk",
    "ExtractedLesson",
    "LRL1TypedDynamicsBlocksShell",
    "LRL1TypedDynamicsRunResult",
    "LRL1Wave2BlocksShell",
    "LRL1Wave2RunResult",
    "LRL2ContractBridgeBlocksShell",
    "LRL2ContractBridgeRunResult",
    "LRL2Wave2BlocksShell",
    "LRL2Wave2RunResult",
    "LRL3CoreSpecBlocksShell",
    "LRL3CoreSpecRunResult",
    "LRL3Wave2BlocksShell",
    "LRL3Wave2RunResult",
    "LRL4AdversarialFreezeBlocksShell",
    "LRL4AdversarialFreezeRunResult",
    "LRL4Wave2BlocksShell",
    "LRL4Wave2RunResult",
    "LRL5CrossEcosystemWave1RunResult",
    "LRL5CrossEcosystemWave1Shell",
    "LRL5CrossEcosystemWave2RunResult",
    "LRL5CrossEcosystemWave2Shell",
    "LRL6CrossEcosystemWave1RunResult",
    "LRL6CrossEcosystemWave1Shell",
    "LRL6CrossEcosystemWave2RunResult",
    "LRL6CrossEcosystemWave2Shell",
    "LRLCadenceBlocksShell",
    "LRLCadenceRunResult",
    "LRLWave2BlocksShell",
    "LRLWave2RunResult",
    "MicroBrickBlueprint",
    "ORIGIN_DOCUMENT_LRL1",
    "ORIGIN_DOCUMENT_LRL2",
    "ORIGIN_DOCUMENT_LRL3",
    "ORIGIN_DOCUMENT_LRL4",
    "ORIGIN_DOCUMENT_LRL5",
    "ORIGIN_DOCUMENT_LRL6",
    "ProvenanceVerifier",
    "StreamDocumentReader",
]
