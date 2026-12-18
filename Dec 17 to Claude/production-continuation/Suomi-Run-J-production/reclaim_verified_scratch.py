"""Release transient native scratch once both compact scoring copies pass their manifest."""
from pathlib import Path
import datetime,fcntl,hashlib,os,shutil,time

root=Path(__file__).resolve().parent
work=Path((root/'logs/terminal-work-path').read_text().strip()).resolve()


def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(4*1024*1024),b''):
            h.update(block)
    return h.hexdigest()


def release(local,base,n):
    raw=local/'raw'
    compact=base/'compact'/f'seed-{n}'
    staged=local/'compact'/f'seed-{n}'
    manifest=compact/'SHA256SUMS'
    if not (raw/'run.json').is_file() or not manifest.is_file():
        return
    if (base/'verified.json').exists() or (local/'final.npz').exists() or (base/'final.json').exists():
        return
    pairs=[line.split() for line in manifest.read_text().splitlines() if line.strip()]
    assert pairs and all(Path(name).name==name and len(h)==64 for h,name in pairs)
    if not all((staged/name).is_file() for _,name in pairs):
        return
    for h,name in pairs:
        if sha(staged/name)!=h or sha(compact/name)!=h:
            return
    # At this point a restart can score from the verified compact copy. The original
    # queue also discards this exact scratch directory after it finishes scoring.
    if not raw.is_dir() or (local/'final.npz').exists() or (base/'final.json').exists():
        return
    assert not raw.is_symlink() and raw.resolve().is_relative_to(work) and base.name==local.name==f'seed-{n:02d}'
    dest=local/'verified-raw-scratch-to-release'
    raw.rename(dest)
    shutil.rmtree(dest)
    print(datetime.datetime.now(datetime.timezone.utc).isoformat(),f'Freed temporary native scratch for seed {n} after both compact SHA-256 checks.',flush=True)


def main():
    lock=(root/'logs/reclaim-verified.lock').open('a+')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert work.name.startswith('mh370-run-j-active-')
    while True:
        if len(list((root/'terminal').glob('seed-*/verified.json')))==16:
            return
        if shutil.disk_usage(work).free<30*2**30:
            for n in range(1,17):
                name=f'seed-{n:02d}'
                jobs=[(work/name,root/'terminal'/name)]
                jobs.extend((p/'work'/name,p/'terminal'/name) for p in work.glob(f'mh370-independent-{n}-*'))
                for local,base in jobs:
                    try:
                        release(local,base,n)
                    except (FileNotFoundError,TimeoutError):
                        continue
        time.sleep(25)

if __name__=='__main__':
    main()
