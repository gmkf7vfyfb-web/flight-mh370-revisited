"""Restore selected large handoff products from GitHub release assets or a local archive directory."""
import argparse
import csv
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parent
TAG = "dec17-2026-claude-handoff"

def digest(stream, output=None):
    hasher = hashlib.sha256()
    while block := stream.read(1024 * 1024):
        hasher.update(block)
        if output is not None:
            output.write(block)
    return hasher.hexdigest()

def records(name):
    with (ROOT / "bulk" / name).open(newline="") as f:
        return list(csv.DictReader(f))

def unpack(asset, members, destination, verify_only):
    remaining = dict(members)
    with subprocess.Popen(["zstd", "-dc", "--", str(asset)], stdout=subprocess.PIPE) as decoder:
        try:
            with tarfile.open(fileobj=decoder.stdout, mode="r|") as archive:
                for entry in archive:
                    row = remaining.pop(entry.name, None)
                    if not row or not entry.isfile() or entry.size != int(row["bytes"]):
                        raise ValueError(f"Unexpected archive member {entry.name}")
                    output = (destination / entry.name).resolve()
                    if destination not in output.parents:
                        raise ValueError(entry.name)
                    data = archive.extractfile(entry)
                    if verify_only:
                        actual = digest(data)
                    elif output.exists():
                        with output.open("rb") as old:
                            existing = digest(old)
                        if existing != row["sha256"]:
                            raise ValueError(f"Different file already exists at {output}")
                        actual = digest(data)
                    else:
                        output.parent.mkdir(parents=True, exist_ok=True)
                        with tempfile.NamedTemporaryFile(dir=output.parent,delete=False) as f:
                            temp = Path(f.name)
                            try:
                                actual = digest(data, f)
                                if actual != row["sha256"]:
                                    raise ValueError(entry.name)
                                f.flush()
                                os.replace(temp, output)
                            finally:
                                temp.unlink(missing_ok=True)
                    if actual != row["sha256"]:
                        raise ValueError(f"Checksum mismatch for {entry.name}")
            # Consume trailing tar padding so the decoder can finish successfully.
            for _ in iter(lambda: decoder.stdout.read(65536), b""):
                pass
        finally:
            decoder.stdout.close()
        if decoder.wait() or remaining:
            raise ValueError(f"Incomplete archive {asset.name}")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", action="append", help="Group prefix, e.g. coefficients, production, or trial-posteriors. Repeatable.")
    parser.add_argument("--asset-dir", type=Path, help="Use existing local assets instead of downloading.")
    parser.add_argument("--repository", help="GitHub OWNER/REPO. Defaults to the repository of this checkout.")
    parser.add_argument("--destination", type=Path, default=ROOT)
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    entries = records("assets.csv")
    groups = sorted({x["asset"].rsplit("-",1)[0] for x in entries})
    if args.list:
        for g in groups:
            subset = [x for x in entries if x["asset"].rsplit("-",1)[0] == g]
            print(f"{g:24} {len(subset):3} archives  {sum(int(x['bytes']) for x in subset)/2**20:9.1f} MiB")
        return
    wanted = set(args.group or groups)
    if wanted - set(groups):
        parser.error(f"Unknown group(s): {wanted - set(groups)}")
    members = {}
    for r in records("members.csv"):
        members.setdefault(r["asset"],{})[r["file"]] = r
    if not args.asset_dir and not shutil.which("gh"):
        parser.error("Install GitHub CLI (gh), or provide --asset-dir.")
    if not shutil.which("zstd"):
        parser.error("Install the zstd command.")
    with tempfile.TemporaryDirectory() as tmp:
        for row in entries:
            name = row["asset"]
            if name.rsplit("-",1)[0] not in wanted:
                continue
            path = (args.asset_dir or Path(tmp)) / name
            if not args.asset_dir:
                cmd = ["gh","release","download",TAG,"--pattern",name,"--dir",tmp]
                if args.repository:
                    cmd.extend(["--repo",args.repository])
                subprocess.run(cmd,cwd=ROOT,check=True)
            with path.open("rb") as f:
                if path.stat().st_size != int(row["bytes"]) or digest(f) != row["sha256"]:
                    raise ValueError(f"Corrupt archive {name}")
            unpack(path,members[name],args.destination.resolve(),args.verify_only)
            if not args.asset_dir:
                path.unlink()
            print("Verified",name,flush=True)
if __name__ == "__main__":
    main()
