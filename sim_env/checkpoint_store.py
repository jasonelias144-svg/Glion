"""Hugging Face-compatible CheckpointStore writing config.json, checkpoint.json, and YAML Model Card README.md."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict

from fractal_chem.socket_security_guard import SocketSecurityGuard
from sim_env.arena_bridge import ArenaBridge


class CheckpointStore:
    """Persists and restores ArenaBridge + FederatedCoordinator state in Hugging Face Hub directory layout."""

    SCHEMA_VERSION = "1.0"
    ARCHITECTURE = "chem_lang_order_n_federation"

    @classmethod
    def save_directory(
        cls,
        target_dir: str | Path,
        bridge: ArenaBridge,
        model_name: str = "chem-lang-order-n-organism",
        description: str = "Biologically inspired chemical-language, glial, neurogenic, and fractal Order-n developmental AI organism.",
        signing_secret: str | None = None,
    ) -> Dict[str, Path]:
        """Save config.json, checkpoint.json, and Hugging Face YAML Model Card README.md into target_dir."""
        out_dir = Path(target_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        agents_cfg: Dict[str, Any] = {}
        for aid, org in sorted(bridge.coordinator.agents.items()):
            agents_cfg[aid] = {
                "domains": list(org.domains),
                "config": asdict(org.config),
                "candidates": bridge.coordinator.agent_candidates.get(aid, {}),
            }

        config_payload = {
            "model_type": cls.ARCHITECTURE,
            "schema_version": cls.SCHEMA_VERSION,
            "model_name": model_name,
            "agents": agents_cfg,
        }

        checkpoint_payload = {
            "schema_version": cls.SCHEMA_VERSION,
            "architecture": cls.ARCHITECTURE,
            "arena": {
                "score": bridge.arena.score,
                "stability": bridge.arena.stability,
                "tick": bridge.arena.tick,
            },
            "federation": bridge.coordinator.snapshot(),
        }

        if signing_secret:
            checkpoint_payload = SocketSecurityGuard.sign_checkpoint(checkpoint_payload, signing_secret)

        config_path = out_dir / "config.json"
        ckpt_path = out_dir / "checkpoint.json"
        readme_path = out_dir / "README.md"

        config_path.write_text(json.dumps(config_payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        ckpt_path.write_text(json.dumps(checkpoint_payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        readme_path.write_text(
            cls._render_model_card(model_name, description, bridge),
            encoding="utf-8",
        )
        return {"config": config_path, "checkpoint": ckpt_path, "readme": readme_path}

    @classmethod
    def load_directory(cls, source_dir: str | Path, bridge: ArenaBridge, signing_secret: str | None = None) -> Dict[str, Any]:
        """Restore ArenaBridge + FederatedCoordinator state from an HF-compatible checkpoint directory."""
        src = Path(source_dir)
        config_data = json.loads((src / "config.json").read_text(encoding="utf-8"))
        ckpt_data = json.loads((src / "checkpoint.json").read_text(encoding="utf-8"))

        if signing_secret and not SocketSecurityGuard.verify_checkpoint(ckpt_data, signing_secret):
            raise ValueError("Checkpoint HMAC integrity verification failed")
        if ckpt_data.get("architecture") != cls.ARCHITECTURE:
            raise ValueError(f"Unsupported architecture: {ckpt_data.get('architecture')}")
        if ckpt_data.get("schema_version") != cls.SCHEMA_VERSION:
            raise ValueError(f"Unsupported schema_version: {ckpt_data.get('schema_version')}")

        arena_state = ckpt_data["arena"]
        bridge.arena.score = float(arena_state["score"])
        bridge.arena.stability = float(arena_state["stability"])
        bridge.arena.tick = int(arena_state["tick"])
        bridge.coordinator.restore(ckpt_data["federation"])
        return config_data

    @classmethod
    def _render_model_card(cls, model_name: str, description: str, bridge: ArenaBridge) -> str:
        agent_lines = []
        for aid, org in sorted(bridge.coordinator.agents.items()):
            agent_lines.append(
                f"- `{aid}`: ticks={org.tick_count}, layers={org.layers_active}, "
                f"counterexamples={len(org.socket_pool.counterexamples)}, plan_cache={len(org.plan_cache)}"
            )
        agents_md = "\n".join(agent_lines) if agent_lines else "- (none)"
        return (
            "---\n"
            "license: cc0-1.0\n"
            "library_name: chem-lang-proto\n"
            "tags:\n"
            "  - neuromodulation\n"
            "  - developmental-ai\n"
            "  - fractal-architecture\n"
            "  - multi-agent\n"
            "  - chemical-language\n"
            "---\n\n"
            f"# {model_name}\n\n"
            f"{description}\n\n"
            "## Snapshot Telemetry\n\n"
            f"- **Architecture**: `{cls.ARCHITECTURE}` (schema `{cls.SCHEMA_VERSION}`)\n"
            f"- **Arena Score**: `{bridge.arena.score:.2f}`\n"
            f"- **Arena Stability**: `{bridge.arena.stability:.2f}`\n"
            f"- **Arena Ticks**: `{bridge.arena.tick}`\n\n"
            "## Registered Agents\n\n"
            f"{agents_md}\n\n"
            "## Quick Load\n\n"
            "```python\n"
            "from sim_env import CheckpointStore\n"
            "CheckpointStore.load_directory('./model_export', bridge)\n"
            "```\n"
        )
