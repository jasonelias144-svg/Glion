"""Unit tests for Brick 43: Glion Sensory Cortices, SensoryThalamus & OutputRouter."""

from __future__ import annotations

import unittest

from inner_theater import PreActionGate, SimulatedStep
from sensory_io import OutputRouter, SensoryThalamus


class TestSensoryIO(unittest.TestCase):
    def test_thalamus_routes_all_seven_modalities(self) -> None:
        thalamus = SensoryThalamus()
        p1, _ = thalamus.perceive([[0, 255], [255, 0]])
        p2, _ = thalamus.perceive({"samples": [0.1, -0.1, 0.9, -0.9], "sample_rate": 8000})
        p3, _ = thalamus.perceive("Hello Glion, how are you?")
        p4, _ = thalamus.perceive({"filename": "notes.md", "content": "# Title\nBody line\n"})
        p5, _ = thalamus.perceive([1.0, 1.0, 1.0, 1.0, 1.0, 20.0])
        p6, _ = thalamus.perceive({"ado": 0.75, "metabolic_load": 0.4})
        p7, _ = thalamus.perceive(b"\x01\x02\x03\x04")

        self.assertEqual(
            [p.modality for p in (p1, p2, p3, p4, p5, p6, p7)],
            ["visual", "auditory", "chat_text", "file_text", "numerical", "proprioceptive", "fallback_general"],
        )

    def test_output_router_requires_deliberation_certificate(self) -> None:
        router = OutputRouter(require_certificate=True)
        with self.assertRaises(PermissionError):
            router.emit("chat_reply", "unverified", certificate=None)

        gate = PreActionGate()
        cert, _ = gate.deliberate({}, ["reply"], lambda _s, a, d: SimulatedStep(d, "ok", 0.8, 0.05, [(0.5, 0.5, 0.8)]), horizon=1)
        pkt = router.emit("chat_reply", "verified reply", certificate=cert)
        self.assertTrue(pkt.verified_deliberated)
        self.assertEqual(pkt.channel, "chat_reply")


if __name__ == "__main__":
    unittest.main()
