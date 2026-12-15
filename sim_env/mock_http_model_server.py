"""Local stdlib HTTP mock model server speaking Ollama (/api/generate) and OpenAI/vLLM (/v1/chat/completions)."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List


class MockHttpModelServer:
    """Ephemeral localhost HTTP server for end-to-end testing of Ollama and OpenAI/vLLM Order-1 sockets."""

    def __init__(self, server_name: str = "local_node") -> None:
        self.server_name = server_name
        self.fail_503: bool = False
        self.requests_log: List[Dict[str, Any]] = []
        self._server = self._build_server()
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    @property
    def port(self) -> int:
        return int(self._server.server_address[1])

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def start(self) -> str:
        self._thread.start()
        return self.base_url

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()

    def _build_server(self) -> ThreadingHTTPServer:
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
                return  # silence noisy stderr logs during tests

            def do_POST(self) -> None:  # noqa: N802
                length = int(self.headers.get("Content-Length", "0"))
                raw_body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
                payload = json.loads(raw_body)
                outer.requests_log.append({"path": self.path, "body": payload})

                if outer.fail_503:
                    self.send_response(503)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": "service_unavailable"}).encode("utf-8"))
                    return

                model = str(payload.get("model", "unknown"))
                if self.path == "/api/generate":
                    prompt = str(payload.get("prompt", ""))
                    reply = {
                        "model": model,
                        "response": f"[{outer.server_name}:ollama:{model}] {prompt}",
                        "confidence": 0.88,
                        "done": True,
                    }
                elif self.path == "/v1/chat/completions":
                    messages = payload.get("messages", [])
                    user_text = str(messages[-1].get("content", "")) if messages else ""
                    reply = {
                        "id": "chatcmpl-local",
                        "model": model,
                        "choices": [
                            {
                                "index": 0,
                                "message": {
                                    "role": "assistant",
                                    "content": f"[{outer.server_name}:vllm:{model}] {user_text}",
                                },
                                "finish_reason": "stop",
                            }
                        ],
                        "confidence": 0.94,
                    }
                else:
                    self.send_response(404)
                    self.end_headers()
                    return

                encoded = json.dumps(reply).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)

        return ThreadingHTTPServer(("127.0.0.1", 0), Handler)
