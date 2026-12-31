#!/usr/bin/env python3
"""Glion[MycoNet]: Glion's shell around MycoNet, from the two packages (CC0-1.0).

    python3 -B compose.py --glion Glion --myconet MycoNet "a prompt" ...
    python3 -B compose.py --glion Glion --myconet MycoNet --depth 3 "a prompt"

--glion and --myconet are the folders of the two packages. --depth puts that
many Glion shells around MycoNet: depth 3 is Glion[Glion[Glion[MycoNet]]].
Each extra shell repeats the same gate and confidence blend; see the card.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

MAX_DEPTH = 64


def build(glion: str | Path, myconet: str | Path, depth: int = 1):
    """Return `depth` Glion shells wrapped around MycoNet's socket adapter."""
    if isinstance(depth, bool) or not isinstance(depth, int) or not 1 <= depth <= MAX_DEPTH:
        raise ValueError(f"depth must be a whole number from 1 to {MAX_DEPTH}, not {depth!r}")
    for folder in (glion, myconet):
        if not Path(folder).is_dir():
            raise FileNotFoundError(f"not a folder: {folder}")
    sys.path[:0] = [str(Path(myconet).resolve()), str(Path(glion).resolve())]
    from myconet import MycoNetSocketAdapter
    from sim_env.recursive_organism_composition import GlionShell
    model = MycoNetSocketAdapter()
    for _ in range(depth):
        model = GlionShell(model)
    return model


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run prompts through Glion[MycoNet].")
    ap.add_argument("--glion", required=True, help="folder of the Glion package")
    ap.add_argument("--myconet", required=True, help="folder of the MycoNet package")
    ap.add_argument("--depth", type=int, default=1, help="number of Glion shells around MycoNet (default 1)")
    ap.add_argument("prompts", nargs="*", default=["any text"])
    a = ap.parse_args(argv)
    if not 1 <= a.depth <= MAX_DEPTH:
        ap.error(f"--depth must be from 1 to {MAX_DEPTH}")
    model = build(a.glion, a.myconet, a.depth)
    for prompt in a.prompts:
        out = model.infer(prompt)
        print(f"{model.canonical_name}: {out.payload} (confidence {out.confidence:.3f})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
