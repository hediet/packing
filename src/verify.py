"""Verify a packing JSON file: check non-overlap and boundary containment."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from packing import Packing
from collision import overlap_penalty

def verify(path: str):
    d = json.loads(open(path).read())
    p = Packing.from_dict(d)
    s = d.get("s") or p.s
    print(f"n={p.n}  s={s:.10f}")
    ok = True
    import numpy as np
    for i, sq in enumerate(p.squares):
        for corner in sq.corners():
            if any(c < -1e-9 or c > s + 1e-9 for c in corner):
                print(f"  Square {i} corner {corner} out of bounds [0, {s}]")
                ok = False
    for i in range(p.n):
        for j in range(i+1, p.n):
            d_ = overlap_penalty(p.squares[i], p.squares[j])
            if d_ > 1e-9:
                print(f"  Overlap between square {i} and {j}: depth={d_:.2e}")
                ok = False
    print("VALID" if ok else "INVALID")

if __name__ == "__main__":
    verify(sys.argv[1])
