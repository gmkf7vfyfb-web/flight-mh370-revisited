"""Keep active terminal inputs on local storage while Documents is synchronising."""
import fcntl
import gzip
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

def copy_local(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.is_file():
        return
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as f:
        temp = Path(f.name)
    try:
        if sys.platform == "darwin":
            copied = subprocess.run(["/bin/cp", "-c", str(source), str(temp)], capture_output=True)
            if copied.returncode:
                shutil.copyfile(source, temp)
        else:
            shutil.copyfile(source, temp)
        target_size = temp.stat().st_size
        if target_size != source.stat().st_size:
            raise OSError(f"Incomplete local copy of {source}")
        # A clone of a cloud placeholder must be readable before its name becomes visible.
        with temp.open("rb") as stream:
            for _ in iter(lambda: stream.read(4 * 1024 ** 2), b""):
                pass
        os.replace(temp, target)
    finally:
        temp.unlink(missing_ok=True)

def local_gzip(source, target):
    if target.is_file():
        return
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as f:
        temp=Path(f.name)
    try:
        with source.open("rb") as reader, gzip.open(temp,"wb",compresslevel=2) as writer:
            shutil.copyfileobj(reader,writer,1024 ** 2)
        temp.replace(target)
    finally:
        temp.unlink(missing_ok=True)

def cache_root(root):
    note=root/"logs/terminal-work-path"
    with note.open("a+") as manager:
        fcntl.flock(manager,fcntl.LOCK_EX)
        manager.seek(0)
        stored=manager.read().strip()
        if stored:
            cache=Path(stored)
            cache.mkdir(mode=0o700,parents=True,exist_ok=True)
        else:
            cache=Path(tempfile.mkdtemp(prefix="mh370-run-j-active-"))
            manager.write(str(cache)+"\n")
        return cache

def watch(root):
    work=cache_root(root)
    for seed in range(1,17):
        core=root/"core"/f"seed-{seed:02d}"
        while not (core/"verified.json").is_file():
            time.sleep(5)
        base=root/"terminal"/f"seed-{seed:02d}"
        if (base/"verified.json").is_file() or (base/"compact"/f"seed-{seed}"/"SHA256SUMS").is_file():
            continue
        source=core/"bto-bfo"/f"seed-{seed}"/"handoff-m0011"
        local=work/f"seed-{seed:02d}"
        for name in ["handoff.toml","handoff.npy"]:
            for attempt in range(5):
                try:
                    copy_local(source/name,local/name)
                    break
                except (TimeoutError,OSError):
                    if attempt==4: raise
                    time.sleep(5)
        print("Cached flight handoff",seed,flush=True)

if __name__=="__main__":
    watch(Path(__file__).resolve().parent)
