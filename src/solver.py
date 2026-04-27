"""
Simulated Annealing solver for the n-squares-in-square packing problem.

Usage:
    python solver.py --n 11
    python solver.py --n 29 --steps 5000000 --restarts 10
"""
from __future__ import annotations
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import math, random, json, time
from copy import deepcopy
from pathlib import Path

import numpy as np
import click
from tqdm import trange

from packing import Packing, Square
from collision import overlap_penalty


# ── Known lower bounds (best known s values) ─────────────────────────────────
KNOWN_S = {
    1: 1.0, 2: 2.0, 3: 2.0, 4: 2.0,
    5: 2.707106781186548, 6: 3.0, 7: 3.0, 8: 3.0, 9: 3.0,
    10: 3.707106781186548,
    11: 3.877083590022813,
    13: 4.0, 14: 4.0, 15: 4.0,
    17: 4.675530093604550,
    18: 4.822875655532292,
    19: 4.885618083164120,
    22: 5.0, 23: 5.0, 24: 5.0,
    26: 5.621320343559643,
    27: 5.707106781186548,
    28: 5.824444616674050,
    29: 5.933833462676920,
}


def _total_energy(squares: list[Square], s: float, penalty_weight: float = 1e4) -> float:
    """Energy = s + penalty_weight * sum of pairwise overlap depths + boundary violations."""
    energy = s
    n = len(squares)
    half = 0.5

    # Boundary penalty: each corner must lie in [0, s]
    for sq in squares:
        for corner in sq.corners():
            for coord in corner:
                if coord < half:
                    energy += penalty_weight * (half - coord) ** 2
                if coord > s - half:
                    energy += penalty_weight * (coord - s + half) ** 2

    # Overlap penalty
    for i in range(n):
        for j in range(i + 1, n):
            d = overlap_penalty(squares[i], squares[j])
            if d > 0:
                energy += penalty_weight * d ** 2

    return energy


def _random_packing(n: int, s: float) -> list[Square]:
    margin = 0.5
    squares = []
    for _ in range(n):
        cx = random.uniform(margin, s - margin)
        cy = random.uniform(margin, s - margin)
        theta = random.uniform(0, math.pi / 2)
        squares.append(Square(cx, cy, theta))
    return squares


def _tight_s(squares: list[Square]) -> float:
    corners = np.vstack([sq.corners() for sq in squares])
    mn = corners.min()
    mx = corners.max()
    return float(mx - mn)


def _normalize(squares: list[Square]) -> list[Square]:
    """Translate so that min corner is at 0."""
    corners = np.vstack([sq.corners() for sq in squares])
    mn = corners.min()
    for sq in squares:
        sq.cx -= mn
        sq.cy -= mn
    return squares


def simulated_annealing(
    n: int,
    s_init: float,
    steps: int = 1_000_000,
    T_start: float = 1.0,
    T_end: float = 1e-5,
    move_scale: float = 0.1,
    allow_s_change: bool = True,
    seed: int | None = None,
) -> tuple[list[Square], float]:
    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)

    squares = _random_packing(n, s_init)
    s = s_init
    energy = _total_energy(squares, s)
    best_squares = deepcopy(squares)
    best_s = _tight_s(squares)

    alpha = (T_end / T_start) ** (1.0 / steps)
    T = T_start

    for step in range(steps):
        T *= alpha

        # Choose a random move
        idx = random.randrange(n)
        move_type = random.randint(0, 2)

        sq = squares[idx]
        old_cx, old_cy, old_theta = sq.cx, sq.cy, sq.theta
        old_s = s

        if move_type == 0:
            sq.cx += random.gauss(0, move_scale)
            sq.cy += random.gauss(0, move_scale)
        elif move_type == 1:
            sq.theta += random.gauss(0, move_scale * math.pi / 4)
        elif move_type == 2 and allow_s_change:
            s += random.gauss(0, move_scale * 0.1)
            s = max(s, math.sqrt(n) * 0.9)

        new_energy = _total_energy(squares, s)
        delta = new_energy - energy

        if delta < 0 or random.random() < math.exp(-delta / T):
            energy = new_energy
            # Track best valid packing
            tight = _tight_s(squares)
            if tight < best_s:
                # Quick feasibility check
                feasible = True
                for i in range(n):
                    for j in range(i + 1, n):
                        if overlap_penalty(squares[i], squares[j]) > 1e-9:
                            feasible = False
                            break
                    if not feasible:
                        break
                if feasible:
                    best_s = tight
                    best_squares = deepcopy(squares)
        else:
            sq.cx, sq.cy, sq.theta = old_cx, old_cy, old_theta
            s = old_s

    _normalize(best_squares)
    return best_squares, best_s


@click.command()
@click.option("--n", required=True, type=int, help="Number of unit squares to pack")
@click.option("--steps", default=2_000_000, show_default=True)
@click.option("--restarts", default=5, show_default=True)
@click.option("--seed", default=None, type=int)
@click.option("--out", default=None, type=str, help="Output JSON file (default: data/results/n{N}.json)")
def main(n: int, steps: int, restarts: int, seed: int, out: str):
    known = KNOWN_S.get(n)
    s_init = known * 1.05 if known else math.ceil(math.sqrt(n)) + 0.5
    print(f"Solving n={n}  |  known best s={known or '?'}  |  s_init={s_init:.6f}")

    overall_best_s = float("inf")
    overall_best_squares = None

    for restart in range(restarts):
        rseed = (seed or 0) + restart * 1000
        print(f"  Restart {restart+1}/{restarts} ...", end=" ", flush=True)
        t0 = time.time()
        squares, best_s = simulated_annealing(n, s_init, steps=steps, seed=rseed)
        print(f"s={best_s:.10f}  ({time.time()-t0:.1f}s)")
        if best_s < overall_best_s:
            overall_best_s = best_s
            overall_best_squares = squares

    packing = Packing(n=n, squares=overall_best_squares)
    packing_dict = packing.to_dict()
    packing_dict["s"] = overall_best_s
    packing_dict["known_best_s"] = known

    out_path = Path(out) if out else Path(__file__).parent.parent / "data" / "results" / f"n{n}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(packing_dict, indent=2))

    improvement = f"  *** NEW RECORD: {known:.10f} → {overall_best_s:.10f} ***" if known and overall_best_s < known - 1e-10 else ""
    print(f"\nBest s = {overall_best_s:.10f}{improvement}")
    print(f"Saved to {out_path}")


if __name__ == "__main__":
    main()
