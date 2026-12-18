"""Finish an unclaimed late terminal seed when its independent simulation can run ahead."""
import argparse
import fcntl
import time
from parallel_terminal import r,cache_root,check_exclusive,log,process,ready

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--seed',type=int,choices=[14,16],default=16)
    n=parser.parse_args().seed
    lockname='final-terminal.lock' if n==16 else 'late-terminal-14.lock'
    lock=(r/'logs'/lockname).open('a+')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    cache=cache_root(r)
    while not (r/f'core/seed-{n:02d}/verified.json').is_file():
        time.sleep(15)
    check_exclusive(cache)
    while True:
        if n==14 and ((r/'terminal/seed-13/verified.json').exists() or list(cache.glob('mh370-independent-13-*'))):
            log('The independent lane covered seed 13.')
            return
        state=ready(n,cache)
        if state=='ready':
            process(n,cache)
            return
        if state=='skip' or (r/f'terminal/seed-{n:02d}').exists():
            log(f'The serial queue covers seed {n}.')
            return
        time.sleep(15)
if __name__=='__main__':
    main()
