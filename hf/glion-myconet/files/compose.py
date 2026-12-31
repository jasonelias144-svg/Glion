#!/usr/bin/env python3
"""Glion[MycoNet]: Glion's shell around MycoNet, from the two packages (CC0-1.0).

    python3 -B compose.py --glion Glion --myconet MycoNet "a prompt" ...

--glion and --myconet are the folders of the two packages.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def build(glion: str | Path, myconet: str | Path):
    """Return Glion's shell wrapped around MycoNet's socket adapter."""
    for folder in (glion, myconet):
        if not Path(folder).is_dir():
            raise FileNotFoundError(f"not a folder: {folder}")
    sys.path[:0] = [str(Path(myconet).resolve()), str(Path(glion).resolve())]
    from myconet import MycoNetSocketAdapter
    from sim_env.recursive_organism_composition import GlionShell
    return GlionShell(MycoNetSocketAdapter())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run prompts through Glion[MycoNet].")
    ap.add_argument("--glion", required=True, help="folder of the Glion package")
    ap.add_argument("--myconet", required=True, help="folder of the MycoNet package")
    ap.add_argument("prompts", nargs="*", default=["route a nutrient pulse north"])
    a = ap.parse_args(argv)
    model = build(a.glion, a.myconet)
    for prompt in a.prompts:
        out = model.infer(prompt)
        print(f"{model.canonical_name}: {out.payload} (confidence {out.confidence:.3f})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
