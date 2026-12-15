"""Unit tests for Fractal Order-n nesting, HomeostaticMembrane bounds, Neurogenesis lifecycle, and HTTP Order-1 adapter."""

from __future__ import annotations

import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from chem_lang import ChemicalField, CoreLexicon
from fractal_chem import (
    CallableModelAdapter,
    FractalNode,
    HomeostaticMembrane,
    HotSwappableSocket,
    HttpJsonModelAdapter,
    ModelCapability,
    OrderNSystem,
)
from neurogenesis import ProbationaryCandidate, RGPCompetence
from unified_glial import UnifiedGlialMemorySystem


class _MockModelHandler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8"))
        reply = json.dumps({"response": f"echo:{body['prompt']}", "confidence": 0.91}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(reply)))
        self.end_headers()
        self.wfile.write(reply)

    def log_message(self, format: str, *args: object) -> None:
        return  # silence test server logs


class TestFractalAndNeurogenesis(unittest.TestCase):
    def test_order_n_rejects_order_below_two(self) -> None:
        n1 = FractalNode("s1", "d", lambda q: ("ok", 0.8))
        with self.assertRaises(ValueError):
            OrderNSystem("bad", order=1, children={"s1": n1})

    def test_four_order_deep_fractal_nesting_and_timescales(self) -> None:
        o1 = FractalNode("slm", "leaf", lambda q: ("deep_ok", 0.95))
        o2 = OrderNSystem("o2", order=2, children={"slm": o1}, scale_ratio=3.0)
        o3 = OrderNSystem("o3", order=3, children={"o2": o2}, scale_ratio=3.0)
        o4 = OrderNSystem("o4", order=4, children={"o3": o3}, scale_ratio=3.0)

        self.assertAlmostEqual(o2.internal_field.taus["DA"], 12.0)
        self.assertAlmostEqual(o3.internal_field.taus["DA"], 36.0)
        self.assertAlmostEqual(o4.internal_field.taus["DA"], 108.0)

        ans, score, _macro = o4("nested_query")
        self.assertIn("deep_ok", ans)
        self.assertGreater(score, 0.0)

    def test_homeostatic_membrane_respects_bounds_under_extremes(self) -> None:
        field = ChemicalField(["d"], CoreLexicon.DEFAULT_TAUS)
        mem = HomeostaticMembrane(theta_bounds=(0.15, 1.40), kappa_bounds=(0.20, 1.50))

        # 100% continuous flood -> must clamp cleanly at upper theta / lower kappa
        field.set_level("d", "NE", 5.0)
        for _ in range(150):
            mem.coarse_grain_upward(field)
        self.assertLessEqual(mem.upward_threshold["NE"], 1.40)
        self.assertGreaterEqual(mem.upward_gain["NE"], 0.20)

        # 100% total silence -> must clamp cleanly at lower theta / upper kappa
        field.set_level("d", "NE", 0.0)
        for _ in range(150):
            mem.coarse_grain_upward(field)
        self.assertGreaterEqual(mem.upward_threshold["NE"], 0.15)
        self.assertLessEqual(mem.upward_gain["NE"], 1.50)

    def test_probationary_candidate_min_age_and_max_age_timeout(self) -> None:
        cand = ProbationaryCandidate("c1", "d", lambda q: ("ok", 0.8), min_age=3, max_age=5)
        # Even with high trophic score, cannot mature before min_age
        cand.trophic_score = 0.90
        self.assertEqual(cand.shadow_eval("q", shadow_correct=True), "PROBATION")
        self.assertEqual(cand.age, 1)

        # Candidate stuck in mediocre zone hits APOPTOSIS at max_age
        mediocre = ProbationaryCandidate("c2", "d", lambda q: ("meh", 0.5), min_age=3, max_age=4, trophic_score=0.55)
        statuses = [mediocre.shadow_eval("q", shadow_correct=(i % 2 == 0)) for i in range(4)]
        self.assertEqual(statuses[-1], "APOPTOSIS")

    def test_rgp_competence_stays_in_unit_interval(self) -> None:
        field = ChemicalField(["d"], CoreLexicon.DEFAULT_TAUS)
        glial = UnifiedGlialMemorySystem()
        rgp = RGPCompetence("d")
        field.set_level("d", "NE", 10.0)
        field.set_level("d", "ACh", 10.0)
        for _ in range(30):
            comp, _, _ = rgp.step(field, glial)
            self.assertGreaterEqual(comp, 0.0)
            self.assertLessEqual(comp, 1.0)

    def test_hot_swap_preserves_receptor_and_eligibility_state(self) -> None:
        field = ChemicalField(["d"], CoreLexicon.DEFAULT_TAUS)
        field.set_level("d", "NE", 1.1)
        m1 = CallableModelAdapter(lambda q: ("v1", 0.95), ModelCapability("m1", "lightweight", 0.08))
        m2 = CallableModelAdapter(lambda q: ("v2", 0.95), ModelCapability("m2", "frontier", 0.50))
        sock = HotSwappableSocket(m1)
        node = FractalNode("slot", "d", sock)

        node("q1", parent_field=field, parent_domain="d")
        r_before = node.specialist.receptors["alpha1"].surface_fraction
        e_before = node.specialist.gate.eligibility
        self.assertLess(r_before, 1.0)
        self.assertGreater(e_before, 0.0)

        sock.swap(m2)
        # Swapping backend does not wipe node's desensitization or eligibility state
        self.assertEqual(node.specialist.receptors["alpha1"].surface_fraction, r_before)
        self.assertEqual(node.specialist.gate.eligibility, e_before)

    def test_http_json_model_adapter_against_local_mock_server(self) -> None:
        server = HTTPServer(("127.0.0.1", 0), _MockModelHandler)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            adapter = HttpJsonModelAdapter(
                endpoint_url=f"http://127.0.0.1:{port}/generate",
                capability=ModelCapability("mock-http-frontier", "frontier", metabolic_cost=0.45),
            )
            node = FractalNode("http_slot", "d", adapter)
            payload, score, releases = node("hello_fractal")
            self.assertEqual(payload, "echo:hello_fractal")
            self.assertAlmostEqual(score, 0.91, places=6)
            self.assertAlmostEqual(releases["ADO"], 0.45, places=6)
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
