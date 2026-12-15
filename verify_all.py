"""Offline Glion checks. Stage clean sources without any owner-supplied data."""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
import shutil

ROOT = Path(__file__).resolve().parent
RELEASE = "verify_v950_release_freeze_b345.py"
PACKAGES = (
    "chem_lang", "unified_glial", "neurogenesis", "fractal_chem", "sim_env",
    "inner_theater", "sensory_io", "model_avatar", "self_improve", "geometry_world",
    "community_forge", "doc_forge", "tests", "tools", "gift_for_a_stranger",
)
SMOKE = (
    "tests.test_wayfarer_numerical_exports", "tests.test_crucible_clock", "tests.test_adapters_and_glial", "tests.test_checkpoint_store",
    "tests.test_brick200_capstone", "tests.test_wayfarer_n3_runner",
    "tests.test_release_freeze_b345", "tests.test_lrl_cadence_blocks_b269",
)
TOOLS = ("tools.test_glion_fixtures", "tools.test_rebuild_glion95")


def stage(dest: Path) -> None:
    """Compile the recovered tree in memory and copy only inputs for current tests."""
    files = list(ROOT.glob("*.py"))
    for name in (*PACKAGES, "history"):
        files.extend((ROOT / name).rglob("*.py"))
    for source in files:
        if source.is_symlink() or not source.resolve().is_relative_to(ROOT):
            raise ValueError("Unexpected source link")
        compile(source.read_bytes(), str(source.relative_to(ROOT)), "exec")
    print(f"Compiled {len(files)} Python files", flush=True)
    files.extend(ROOT / name for name in
                 ("pyproject.toml", "README.md", "LICENSE", "Dockerfile", "fixtures/atlas.json"))
    for name in ("docs", "gift_for_a_stranger"):
        files.extend(p for p in (ROOT / name).rglob("*") if p.suffix in {".md", ".txt", ".json"})
    for source in files:
        rel = source.relative_to(ROOT)
        if rel.parts[0] == "history":
            continue
        if source.is_symlink() or not source.resolve().is_relative_to(ROOT):
            raise ValueError(f"Unexpected input link at {rel}")
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group(required=True)
    options.add_argument("--release", action="store_true", help="portable Cycle 8 release and regression tests")
    options.add_argument("--full", action="store_true", help="all current unit tests with the public mirror")
    parser.add_argument("--mirror", type=Path, help="pinned local Open Worlds directory or original mirror ZIP")
    args = parser.parse_args()
    if args.full != bool(args.mirror):
        parser.error("--full and --mirror must be used together. See fixtures/README.md")
    if not __debug__ or sys.version_info < (3, 11):
        parser.error("Use Python 3.11 or later without -O")
    with tempfile.TemporaryDirectory(prefix="glion-check-") as tmp:
        scratch = Path(tmp)
        stage(scratch)

        def run(*command: str) -> None:
            print("Checking", command[0], flush=True)
            subprocess.run([sys.executable, "-E", "-s", "-B", *command], cwd=scratch, check=True)

        run(RELEASE, "--synthetic-fixtures")
        run("-m", "unittest", "-v", *TOOLS)
        if args.full:
            run("tools/glion_fixtures.py", "--root", ".", "--mirror", str(args.mirror.absolute()))
            run("-m", "unittest", "discover", "-s", "tests", "-v")
        else:
            run("-m", "unittest", "-v", *SMOKE)
    print("Passed", "full current suite" if args.full else "portable release checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
