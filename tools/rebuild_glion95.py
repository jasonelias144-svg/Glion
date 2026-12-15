"""Rebuild the private 9.5 reference tree offline, without executing any input."""
import argparse
import hashlib
import io
import os
from pathlib import Path
import re
import shutil
import stat
from zipfile import BadZipFile, ZipFile

ARCHIVE_SIZE = 82_985_682
ARCHIVE_HASH = "b9d346e4ea50bb5482c6d55195b0628cc898bcdfe30f122e305308c6c56b01b0"
TREE_HASH = "8875bc83ec5bf4540ebe944375eb56c565558ced2d8fd5545f5dce82b614eeb5"

# Zero-based member index in the pinned archive, role, SHA-256 of nested ZIP.
PACKAGES = (
    (225, "8.3", "70602fc7e1e80d9cb4947c13c5eeea2302dacdb968a1f3f6e02b04e1cbd5533f"),
    (207, "8.4", "0677a50cec02007fb72a542ca234a454940d80d20c7f4093fb1f7867df491fa7"),
    (202, "8.5", "aafdb3706632db17bfab57ed4d1c1fa6e453262415f202fe07b4ef6ddecb7282"),
    (197, "8.6", "7d60277245a60b24e8d83f31d67e477e0b0def7fcda7e32cd8d562f775899f13"),
    (192, "8.7", "e3eed9c22da4c2a2245dc2d7ff1338fbe1059d8fa6838acea6fb783182963d90"),
    (187, "8.8", "706165c77ec55b0dd20c135b20f11af75b945071c98686030096f59c96946058"),
    (177, "9.0", "64d043e87725d301ae8e4f5c931362c6f8e1ef2969380ffaacc890ddbf0d64d5"),
    (166, "9.2", "a16114f5d30626d5a2242e7fd723b62326ea8072f7a95e04b03c9ffd68b58322"),
    (161, "9.3", "e1e6cf125a19eced2be92042802aa0c64b5ac088c1299ac7efaea458743382b6"),
    (154, "9.4", "11bf04f55af17563c693663653259f1158911848c55e10aa9db557c824cc97b4"),
    (147, "9.5", "66acd82b3285992efd45b7e084874669e85163e781fd16b72cac1fba3d21c06c"),
    (148, "handoff", "7cf3369dfeceb80212d04cd004f8c410c518a74a32ccf4ea0e8022cb60b31705"),
    (186, "brick304", "709890d9c2e7e26697f0dfac795102081002d99a817559911a5e9b056d0f1e21"),
    (185, "brick305", "2fd35f60c7dee7a2b5a1706e5475b3faeeb3250dec6e41e7530ddeeab17b338f"),
    (184, "brick306", "8dbfb748c30781a6ac0ef987cdf5aff1740547162edeb93bb5e08386819f5b9f"),
    (183, "brick307", "fa84d95e6a341b07f2ed292e99cb8c9092ce65e45a40b4d146c5fd3a7a633d7c"),
    (182, "brick308", "00bbb8145af1a071bd8f794e7dd3c26bde39267417ed1260d58bdba424259b93"),
    (176, "brick316", "a8d01f752c5b10c9f2376c2cd00338d26460b4e49e1c2337a4669889e62a5435"),
    (175, "brick317", "4559efb80ec81848f3a4ab4e5055ee92e5036499fb1212a4a6d26200aeed93c4"),
    (174, "brick318", "7360e68a1b0d8834d8b577f64b19811917e4719c987c22eb387f93c169354287"),
    (173, "brick319", "a119e4045ffe7951a3864d1b6271dff9378400b9506d006bded27de60b4c1a8c"),
    (172, "brick320", "2f13558481ce817f9bf3b77e9a0165fb88d125ff03e2aa4ddd8c09037fbfca9f"),
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def tree_hash(files):
    records = (f"{digest(files[name])}  {name}\n" for name in sorted(files))
    return digest("".join(records).encode("utf-8"))


def overlay(tree, package, role):
    """Apply one authenticated pack, rejecting ambiguous paths and conflicts."""
    seen = set()
    with ZipFile(io.BytesIO(package)) as archive:
        for member in archive.infolist():
            name = member.orig_filename
            if role == "handoff":
                if not name.startswith("project/"):
                    continue
                name = name.removeprefix("project/")
            if (stat.S_IFMT(member.external_attr >> 16) not in (0, stat.S_IFREG)
                    or not re.fullmatch(r"[a-zA-Z0-9_-][a-zA-Z0-9_.-]*(/[a-zA-Z0-9_-][a-zA-Z0-9_.-]*)*", name)
                    or name.casefold() in seen):
                raise ValueError(f"unsafe or repeated path in {role}")
            seen.add(name.casefold())
            data = archive.read(member)
            if name in tree and tree[name] != data:
                if name != "pyproject.toml" or not role[0].isdigit():
                    raise ValueError(f"unexpected replacement in {role}")
            tree[name] = data


def reconstruct(source):
    if not source.is_file() or source.stat().st_size != ARCHIVE_SIZE:
        raise ValueError("expected the original archive with exactly 82,985,682 bytes")
    with source.open("rb") as stream:
        data = stream.read(ARCHIVE_SIZE + 1)
    if digest(data) != ARCHIVE_HASH:
        raise ValueError("archive SHA-256 mismatch")
    tree = {}
    with ZipFile(io.BytesIO(data)) as archive:
        for index, role, expected in PACKAGES:
            package = archive.read(archive.infolist()[index])
            if digest(package) != expected:
                raise ValueError(f"package SHA-256 mismatch for {role}")
            overlay(tree, package, role)
    if tree_hash(tree) != TREE_HASH:
        raise ValueError("reconstructed tree SHA-256 mismatch")
    return tree


def destination(path):
    if os.name != "posix" or path.name in ("", ".", "..", ".git"):
        raise ValueError("choose a new directory on a POSIX filesystem")
    target = path.parent.resolve(strict=True) / path.name
    if os.path.lexists(target):
        raise ValueError("destination already exists")
    for root in target.parents:
        bare = (root / "HEAD").is_file() and (root / "objects").is_dir()
        if bare or root.name == ".git" or os.path.lexists(root / ".git"):
            raise ValueError("choose a destination outside all Git repositories")
    return target


def rebuild(source, output):
    target = destination(output)
    files = reconstruct(source)
    target.mkdir(mode=0o700)
    try:
        for name, payload in files.items():
            entry = target / name
            entry.parent.mkdir(parents=True, exist_ok=True)
            with entry.open("xb") as stream:
                stream.write(payload)
        saved = {p.relative_to(target).as_posix(): p.read_bytes()
                 for p in target.rglob("*") if p.is_file()}
        if saved != files:
            raise ValueError("output readback mismatch")
    except BaseException:
        shutil.rmtree(target)
        raise
    return len(files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="owner's original ZIP")
    parser.add_argument("output", type=Path, help="new private directory outside Git")
    args = parser.parse_args()
    try:
        count = rebuild(args.archive, args.output)
    except (OSError, ValueError, BadZipFile) as error:
        parser.exit(1, f"Rebuild failed. {error}\n")
    print(f"Verified {count} files. Tree SHA-256 {TREE_HASH}")
