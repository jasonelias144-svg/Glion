"""Preset factories for wiring real Ollama, vLLM/OpenAI-compatible, or custom REST endpoints into Order1SocketPool."""

from __future__ import annotations

from typing import Any, Dict, Tuple

from fractal_chem.model_adapters import HttpJsonModelAdapter
from fractal_chem.order1_interface import ModelCapability
from fractal_chem.resilient_http_adapter import ResilientHttpAdapter


class HttpProviderPresets:
    """Builds pure-stdlib Order1ModelProtocol adapters for standard local and cloud HTTP JSON endpoints."""

    @staticmethod
    def ollama(
        model_id: str,
        base_url: str = "http://127.0.0.1:11434",
        tier: str = "lightweight",
        metabolic_cost: float = 0.10,
        timeout_sec: float = 30.0,
        resilient: bool = True,
    ) -> HttpJsonModelAdapter | ResilientHttpAdapter:
        """Adapter for local Ollama /api/generate endpoints."""
        endpoint = base_url.rstrip("/") + "/api/generate"
        cap = ModelCapability(model_id=model_id, tier=tier, metabolic_cost=metabolic_cost)

        def build_req(prompt: str, ctx: Dict[str, Any] | None) -> Dict[str, Any]:
            system_hint = ""
            if ctx:
                system_hint = (
                    f"[chem_state domain={ctx.get('domain', 'general')} "
                    f"NE={ctx.get('NE', 0.0):.2f} ACh={ctx.get('ACh', 0.0):.2f} ADO={ctx.get('ADO', 0.0):.2f}] "
                )
            return {
                "model": model_id,
                "prompt": f"{system_hint}{prompt}",
                "stream": False,
            }

        def parse_resp(data: Dict[str, Any]) -> Tuple[str, float]:
            text = str(data.get("response", ""))
            conf = float(data.get("confidence", 0.88 if text else 0.0))
            return text, conf

        adapter = HttpJsonModelAdapter(
            endpoint_url=endpoint,
            capability=cap,
            request_builder=build_req,
            response_parser=parse_resp,
            timeout_sec=timeout_sec,
        )
        return ResilientHttpAdapter(adapter) if resilient else adapter

    @staticmethod
    def openai_compatible(
        model_id: str,
        base_url: str = "http://127.0.0.1:8000/v1",
        api_key: str | None = None,
        tier: str = "frontier",
        metabolic_cost: float = 0.55,
        timeout_sec: float = 30.0,
        resilient: bool = True,
    ) -> HttpJsonModelAdapter | ResilientHttpAdapter:
        """Adapter for OpenAI-compatible /chat/completions endpoints (vLLM, llama.cpp, LM Studio, cloud APIs)."""
        endpoint = base_url.rstrip("/") + "/chat/completions"
        cap = ModelCapability(model_id=model_id, tier=tier, metabolic_cost=metabolic_cost)
        headers: Dict[str, str] = {}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"

        def build_req(prompt: str, ctx: Dict[str, Any] | None) -> Dict[str, Any]:
            sys_msg = "You are a calibrated Order-1 specialist."
            if ctx:
                sys_msg += (
                    f" Chemical state: domain={ctx.get('domain', 'general')}, "
                    f"NE={ctx.get('NE', 0.0):.2f}, ACh={ctx.get('ACh', 0.0):.2f}, ADO={ctx.get('ADO', 0.0):.2f}."
                )
            return {
                "model": model_id,
                "messages": [
                    {"role": "system", "content": sys_msg},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.2,
            }

        def parse_resp(data: Dict[str, Any]) -> Tuple[str, float]:
            choices = data.get("choices", [])
            if not choices:
                return "", 0.0
            first = choices[0]
            msg = first.get("message", {})
            text = str(msg.get("content", ""))
            if first.get("finish_reason") == "content_filter":
                return f"REFUSE: {text or 'content_filter'}", 0.0
            conf = float(data.get("confidence", 0.92 if text else 0.0))
            return text, conf

        adapter = HttpJsonModelAdapter(
            endpoint_url=endpoint,
            capability=cap,
            headers=headers,
            request_builder=build_req,
            response_parser=parse_resp,
            timeout_sec=timeout_sec,
        )
        return ResilientHttpAdapter(adapter) if resilient else adapter
