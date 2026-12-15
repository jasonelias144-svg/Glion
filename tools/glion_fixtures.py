"""Stage offline test data in a disposable checkout. Never read conversation files."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import shutil
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

ATLAS_PATH = Path("open_worlds/wayfarer/geography/atlas.json")
ATLAS_SHA256 = "31c73a8032a8a30dbda76286c43a9b4502dd6a0c8649f6408141c3aef134ab9c"
MIRROR_SHA256 = "5009f282c6b5f914f231f674acc00f4bf9fd5b5134b74c05226b4ceb0e3a8d9a"
PROTOCOL = "Wayfarer-Commons-Integration-Protocol-v1.0.md"
CYCLE8_RECORDS = {
    "014-07-00-CODX-Wayfarer_Commons.txt": (
        b"SYNTHETIC GLION FIXTURE v1\nTest an encounter on the reef.\n"
    ),
    "014-04-00-GMNI-Glion.txt": (
        b"SYNTHETIC GLION FIXTURE v1\nA new visitor reads an earlier tide mark.\n"
    ),
}


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _library(root: Path) -> Path:
    target = root / "public_library"
    if target.is_symlink() or (root / ".git").exists():
        raise ValueError("Use a disposable copy without .git or a library symlink.")
    target.mkdir(exist_ok=True)
    return target


def _write_new(path: Path, data: bytes) -> None:
    with path.open("xb") as output:
        output.write(data)


def prepare_cycle8(root: Path) -> dict:
    """Write synthetic B340 inputs only. Refuse to mix them with existing records."""
    target = _library(root)
    for name in CYCLE8_RECORDS:
        if (target / name).is_symlink() or (target / name).exists():
            raise FileExistsError("B340 inputs already exist. Use a fresh scratch directory.")
    for name, data in CYCLE8_RECORDS.items():
        _write_new(target / name, data)
    return {"mode": "synthetic", "sha256": {k: _digest(v) for k, v in CYCLE8_RECORDS.items()}}


def _stage_archive(target: Path, archive: Path) -> None:
    # Authenticate the exact local archive before parsing or extracting any member.
    raw = archive.read_bytes()
    if _digest(raw) != MIRROR_SHA256:
        raise ValueError("Expected the pinned Library-open-worlds-f581071.zip archive.")
    with ZipFile(io.BytesIO(raw)) as source:
        for member in source.infolist():
            path = Path(member.filename)
            if not path.is_relative_to("public_library/open_worlds"):
                continue  # Keep the protocol from the current checkout.
            if ".." in path.parts or "\\" in member.filename:
                raise ValueError("Invalid mirror path.")
            output = target / path.relative_to("public_library")
            output.parent.mkdir(parents=True, exist_ok=True)
            _write_new(output, source.read(member))


def _stage_mirror(target: Path, mirror: Path) -> None:
    from sim_env.architects_block097_public_library_commons_b335 import _matches_open_worlds_mirror

    if mirror.is_symlink():
        raise ValueError("The mirror cannot be a symbolic link.")
    with tempfile.TemporaryDirectory(dir=target) as directory:
        scratch = Path(directory)
        staged = scratch / "open_worlds"
        if mirror.is_dir():
            if not _matches_open_worlds_mirror(mirror):
                raise ValueError("Expected an extracted copy of the pinned Open Worlds commit.")
            # Do not follow a symlink even if it appears between checking and copying.
            shutil.copytree(mirror, staged, symlinks=True, copy_function=shutil.copyfile)
        elif mirror.is_file():
            _stage_archive(scratch, mirror)
        else:
            raise ValueError("Supply a pinned Open Worlds directory or archive.")
        if not _matches_open_worlds_mirror(staged):
            raise ValueError("Staged Open Worlds files failed the pinned content check.")
        staged.rename(target / "open_worlds")


def _refresh_manifest(root: Path) -> None:
    # Reuse B334's indexing code without running a simulation or writing any other report.
    from sim_env.cycle7_kaggle48h_prep_and_ocean_siting_genesis_b334 import WayfarerV940Cycle7GenesisShell

    output = root / "docs/PUBLIC_LIBRARY_OPEN_WORLDS_ARCHIPELAGO_b334.json"
    if output.parent.is_symlink() or output.is_symlink():
        raise ValueError("The scratch manifest path must not contain a symbolic link.")
    manifest = WayfarerV940Cycle7GenesisShell(repo_root=root)._index_public_library()
    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        staged = Path(directory) / output.name
        staged.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
        staged.replace(output)


def _stage_archipelago(root: Path, target: Path) -> None:
    """Index current world, adapter, runner and block sources, without count padding."""
    patterns = ("*wayfarer*", "*world*", "*archipelago*", "*wcp*", "*block09[3-6]*")
    paths = set(root.glob("run_*wayfarer*.py"))
    for package in ("sim_env", "fractal_chem"):
        for pattern in patterns:
            paths.update((root / package).glob(pattern + ".py"))
    for path in sorted(paths):
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError("The source index requires local regular files.")
        output = target / "wayfarer_islands_archipelago" / path.relative_to(root)
        output.parent.mkdir(parents=True, exist_ok=True)
        _write_new(output, path.read_bytes())


def prepare_cycle7(root: Path, mirror: Path | None = None) -> dict:
    """Stage the atlas by default. Check a full mirror by content when supplied."""
    target = _library(root)
    if any(target.iterdir()):
        raise FileExistsError("Cycle 7 requires an empty public_library in a scratch copy.")
    if mirror is None:
        atlas = root / "fixtures" / "atlas.json"
        (target / ATLAS_PATH).parent.mkdir(parents=True)
        _write_new(target / ATLAS_PATH, atlas.read_bytes())
    else:
        _stage_mirror(target, mirror)
        _stage_archipelago(root, target)
    if _digest((target / ATLAS_PATH).read_bytes()) != ATLAS_SHA256:
        raise ValueError("The atlas does not match the pinned Open Worlds file.")
    protocol = (root / "docs" / PROTOCOL).read_bytes()
    if len(protocol) <= 1000:
        raise ValueError("Missing or truncated Wayfarer integration protocol.")
    _write_new(target / PROTOCOL, protocol)
    if mirror is not None:
        _refresh_manifest(root)
    files = [p for p in (target / "open_worlds").rglob("*") if p.is_file()]
    modules = list((target / "wayfarer_islands_archipelago").rglob("*.py"))
    return {
        "mode": "pinned-mirror" if mirror else "atlas-only",
        "open_worlds_files": len(files),
        "open_worlds_bytes": sum(p.stat().st_size for p in files),
        "protocol_sha256": _digest(protocol),
        "archipelago": "current-source-index" if mirror else "absent",
        "archipelago_modules": len(modules),
        "archipelago_bytes": sum(p.stat().st_size for p in modules),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path, help="Disposable source copy without .git")
    parser.add_argument("--mirror", type=Path, help="Extracted Open Worlds f581071 directory or Library-open-worlds-f581071.zip")
    parser.add_argument("--cycle", choices=("7", "8", "both"), default="both")
    args = parser.parse_args()
    if args.cycle == "8" and args.mirror:
        parser.error("--mirror only applies to Cycle 7")
    result = {}
    if args.cycle != "8":
        result["cycle7"] = prepare_cycle7(args.root, args.mirror)
    if args.cycle != "7":
        result["cycle8"] = prepare_cycle8(args.root)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    # Load only this tool's project code, never code from the input mirror.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    main()
