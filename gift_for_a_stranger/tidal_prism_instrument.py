#!/usr/bin/env python3
"""Standalone 5-band instrument. Pure Python 3 stdlib."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Dict, List, Tuple

STATE_FILE = Path(__file__).resolve().parent / ".chamber_state.json"
BAND_COUNT = 5
MAX_VAL = 7
RATIOS = (1.0, 1.5, 2.0, 2.5, 3.0)
GLYPHS = " .:-=+*#%@"


def _load_state() -> Dict[str, object]:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"visits": 0, "traces": [], "last_settings": [0, 0, 0, 0, 0]}


def _save_state(state: Dict[str, object]) -> None:
    STATE_FILE.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _wave_field(settings: List[int], traces: List[List[int]]) -> Tuple[float, float, List[str]]:
    phases = [s * (math.pi / 4.0) for s in settings]
    active = [i for i, s in enumerate(settings) if s > 0]

    # Measure pairwise phase coherence across bands
    if len(active) < 2:
        coherence = 0.0
    else:
        total = 0.0
        pairs = 0
        for i in range(len(active)):
            for j in range(i + 1, len(active)):
                a, b = active[i], active[j]
                diff = abs((settings[a] * RATIOS[a]) - (settings[b] * RATIOS[b]))
                frac = abs(diff - round(diff))
                total += max(0.0, 1.0 - 2.0 * frac)
                pairs += 1
        coherence = total / max(1, pairs)

    # Secondary coupling with any prior traces left in the chamber
    echo_coupling = 0.0
    if traces:
        best_match = 0.0
        for prev in traces[-5:]:
            dot = sum(
                math.cos((settings[k] - prev[k]) * math.pi / 4.0)
                for k in range(BAND_COUNT)
            ) / BAND_COUNT
            best_match = max(best_match, max(0.0, dot))
        echo_coupling = best_match

    # Render 5-row x 36-col interference field
    rows: List[str] = []
    width = 36
    for r in range(5):
        line_chars: List[str] = []
        y = (r - 2) * 0.45
        for c in range(width):
            x = (c / float(width)) * 2.0 * math.pi
            amp = 0.0
            for idx, s in enumerate(settings):
                if s > 0:
                    amp += (s / float(MAX_VAL)) * math.sin(RATIOS[idx] * x + phases[idx] + y * (idx + 1) * 0.35)
            if traces:
                prev = traces[-1]
                for idx, s in enumerate(prev):
                    if s > 0:
                        amp += 0.20 * (s / float(MAX_VAL)) * math.cos(RATIOS[idx] * x - y)
            norm = (amp / 4.0) + 0.5
            g_idx = max(0, min(len(GLYPHS) - 1, int(norm * (len(GLYPHS) - 1))))
            line_chars.append(GLYPHS[g_idx])
        rows.append("".join(line_chars))

    return round(coherence, 4), round(echo_coupling, 4), rows


def _evaluate(settings: List[int], state: Dict[str, object]) -> str:
    traces: List[List[int]] = list(state.get("traces", []))  # type: ignore[arg-type]
    coherence, echo_coupling, rows = _wave_field(settings, traces)
    nonzero = sum(1 for s in settings if s > 0)
    distinct = len(set(s for s in settings if s > 0))
    spread = (max(settings) - min(settings)) if settings else 0

    state["visits"] = int(state.get("visits", 0)) + 1
    state["last_settings"] = list(settings)

    lines = [
        f"bands: {settings}  |  visits: {state['visits']}  |  prior_traces: {len(traces)}",
        f"field_index: {coherence:.4f}  |  echo_index: {echo_coupling:.4f}",
        "+" + "-" * 36 + "+",
    ]
    for row in rows:
        lines.append("|" + row + "|")
    lines.append("+" + "-" * 36 + "+")

    if coherence >= 0.85 and nonzero >= 4 and distinct >= 3 and spread >= 3:
        sig = hashlib.sha256(json.dumps(settings).encode("utf-8")).hexdigest()[:10]
        if settings not in traces:
            traces.append(list(settings))
            state["traces"] = traces[-12:]
        lines.append(f"state: LOCKED  |  trace_id: {sig}")
    elif coherence >= 0.65 and nonzero >= 3:
        lines.append("state: NEAR")
    else:
        lines.append("state: DRIFT")

    _save_state(state)
    return "\n".join(lines)


def _parse_tuple(raw: str) -> List[int]:
    parts = [p.strip() for p in raw.replace(" ", ",").split(",") if p.strip()]
    if len(parts) != BAND_COUNT:
        raise ValueError(f"Expected {BAND_COUNT} integers (0..{MAX_VAL}).")
    vals = [int(p) for p in parts]
    if any(v < 0 or v > MAX_VAL for v in vals):
        raise ValueError(f"Each value must be between 0 and {MAX_VAL}.")
    return vals


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description="5-band instrument.")
    parser.add_argument("--set", dest="setting", help="Five integers 0..7, comma-separated.")
    parser.add_argument("--status", action="store_true", help="Show current chamber state.")
    parser.add_argument("--reset", action="store_true", help="Clear stored chamber state.")
    args = parser.parse_args(argv)

    if args.reset:
        if STATE_FILE.exists():
            STATE_FILE.unlink()
        print("chamber reset.")
        return 0

    state = _load_state()
    if args.status:
        print(json.dumps(state, indent=2, sort_keys=True))
        return 0

    if args.setting:
        try:
            vals = _parse_tuple(args.setting)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        print(_evaluate(vals, state))
        return 0

    print("5-band instrument. Enter 5 integers 0..7 (e.g. 1,2,3,4,5) or 'q' to quit.")
    while True:
        try:
            raw = input("> ").strip()
        except EOFError:
            break
        if not raw or raw.lower() in {"q", "quit", "exit"}:
            break
        try:
            vals = _parse_tuple(raw)
        except ValueError as exc:
            print(f"error: {exc}")
            continue
        print(_evaluate(vals, state))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
