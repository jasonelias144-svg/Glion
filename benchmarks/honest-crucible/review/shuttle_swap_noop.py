#!/usr/bin/env python3
"""Show that the MycoNet v1.1 shuttle's sector swap never changes the conductances.

Run from this folder's parent:  python3 review/shuttle_swap_noop.py
Prints how often the swap fired on dev episodes 0-19 and the largest gap
between paired sectors G[k] and G[k+4]. A gap of 0 means np.roll(G, 4) is a no-op.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np  # noqa: E402

from honest_crucible.environment import generate_episode  # noqa: E402
from honest_crucible.myconet_v11 import MycoNetV11Policy  # noqa: E402


def main() -> None:
    policy = MycoNetV11Policy()
    swaps, gap = 0, 0.0
    for seed in range(20):
        episode = generate_episode(seed)
        policy.reset()
        for t in range(len(episode.observations)):
            before = policy._polarity_flipped
            policy.act(episode.observations[t], t)
            swaps += before != policy._polarity_flipped
            gap = max(gap, float(np.max(np.abs(policy._G[:4] - policy._G[4:]))))
    print(f"swaps fired: {swaps}; largest |G[k] - G[k+4]|: {gap}")


if __name__ == "__main__":
    main()
