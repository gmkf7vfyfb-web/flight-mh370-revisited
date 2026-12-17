"""Check an engine input tree against the Mac production snapshot."""
import csv
import hashlib
from pathlib import Path
import sys

def main(root):
    failed = 0
    with Path(__file__).with_name("runtime-inputs.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            p = root / row["relative_to_engine"]
            if not p.is_file() or p.stat().st_size != int(row["bytes"]):
                print("Missing or different size", p)
                failed += 1
                continue
            h = hashlib.sha256()
            with p.open("rb") as stream:
                for block in iter(lambda: stream.read(1048576), b""):
                    h.update(block)
            if h.hexdigest() != row["sha256"]:
                print("Different SHA-256", p)
                failed += 1
    print("Mismatches:",failed)
    return bool(failed)
if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
