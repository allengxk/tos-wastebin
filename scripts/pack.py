#!/usr/bin/env python3
"""Deterministic four-file archive helper; NOT an official TOS validator."""
import argparse, gzip, hashlib, io, re, sys, tarfile
from pathlib import Path

LIMIT = 8 * 1024 * 1024

def names(app_id):
    # Conservative local filename policy, not a declaration of official App ID syntax.
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", app_id) or ".." in app_id:
        raise ValueError("unsafe app ID")
    return sorted(["config.ini", f"{app_id}.lang", f"{app_id}.svg", "docker-compose.yml"])

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def pack(source, app_id, out):
    expected = names(app_id)
    if not source.is_dir() or source.is_symlink():
        raise ValueError("source must be a real directory")
    if sorted(p.name for p in source.iterdir()) != expected:
        raise ValueError("source must contain exactly the four root files")
    content = {}
    for name in expected:
        p = source / name
        if p.is_symlink() or not p.is_file() or not 0 < p.stat().st_size <= LIMIT:
            raise ValueError(f"invalid input: {name}")
        content[name] = p.read_bytes()
    side = Path(str(out) + ".sha256")
    if out.exists() or side.exists() or out.is_symlink() or side.is_symlink():
        raise ValueError("refusing to overwrite release assets")
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("xb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as tar:
                for name in expected:
                    data = content[name]
                    info = tarfile.TarInfo(name)
                    info.size, info.mode, info.mtime = len(data), 0o644, 0
                    info.uid = info.gid = 0
                    tar.addfile(info, io.BytesIO(data))
    verify(out, app_id)
    with side.open("x", encoding="utf-8") as f:
        f.write(f"{digest(out)}  {out.name}\n")

def verify(archive, app_id):
    expected = names(app_id)
    if archive.is_symlink() or not archive.is_file() or archive.stat().st_size > LIMIT * 4 + 65536:
        raise ValueError("invalid archive")
    observed = []
    with tarfile.open(archive, "r:gz") as tar:
        for entry in tar:
            if entry.name not in expected or entry.name in observed or not entry.isfile() or not 0 < entry.size <= LIMIT:
                raise ValueError(f"unsafe/unexpected entry: {entry.name}")
            data = tar.extractfile(entry).read()
            if len(data) != entry.size:
                raise ValueError("truncated member")
            observed.append(entry.name)
    if sorted(observed) != expected:
        raise ValueError("missing root files")
    return digest(archive)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    build = sub.add_parser("pack")
    build.add_argument("--source", type=Path, required=True)
    build.add_argument("--out", type=Path, required=True)
    build.add_argument("--app-id", required=True)
    check = sub.add_parser("verify")
    check.add_argument("--archive", type=Path, required=True)
    check.add_argument("--app-id", required=True)
    args = parser.parse_args()
    try:
        if args.cmd == "pack":
            pack(args.source, args.app_id, args.out)
            path = args.out
        else:
            path = args.archive
        print("STRUCTURE PASS (not official validation):", verify(path, args.app_id), path)
    except (ValueError, OSError, tarfile.TarError, EOFError) as err:
        print(f"FAIL: {err}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
