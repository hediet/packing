# Agent Context — Packing Problem Solver

## Goal
Improve upon the best known solutions from **Erich's Packing Center**:
https://erich-friedman.github.io/packing/

The site catalogs optimal/best-known solutions for dozens of 2D packing problems (squares in squares, circles in squares, squares in circles, etc.). Many records were set with simulated annealing; we aim to beat them using better algorithms, more compute, or smarter initialization.

## Key Resources
- **Squares in Squares** (maintained by David Ellsworth): https://kingbird.myphotos.cc/packing/squares_in_squares.html
- **Erich's Packing Center index**: https://erich-friedman.github.io/packing/
- Packings are described by SVG files; coordinates are exact or high-precision floating-point.

## What "Improving" Means
For a packing of $n$ unit squares in a square of side $s$:
- A **record** means finding a packing with strictly smaller $s$ than currently listed.
- Many open cases exist (e.g., n=11, 17, 18, 19, 26, 27, 28, 29, 37, 39, 40, 41, 50, 51, 53...).
- Proven optima exist for small cases (n=1..9, 13..15, 22..24, etc.) — skip those.

## Algorithmic Approach
Recent records (2024–2026) use **simulated annealing** (Thomas Schadt, David Ellsworth):
- Start from a random configuration or a known good packing.
- Perturb: translate/rotate individual squares.
- Minimize: the bounding square side length subject to non-overlap.
- Key trick: represent the problem as minimizing overlap penalty + bounding box simultaneously.

Alternative approaches to explore:
- **Basin hopping** (random restart + local gradient descent)
- **CMA-ES** (covariance matrix adaptation evolution strategy)
- **Gradient-based** methods using differentiable overlap penalties
- **Constraint-based** solvers

## Data Format
Each packing is stored as a list of squares: `(x, y, θ)` center and rotation angle.
The bounding square has side `s`, so all squares must lie within `[0, s] × [0, s]`.

Non-overlap constraint: two unit squares (axis-aligned or rotated) must not overlap.
Use SAT/separating axis theorem for collision detection.

## Project Structure
```
src/
  solver.py         # Core SA / optimization solver
  packing.py        # Data structures: Packing, Square
  collision.py      # Separating axis theorem collision detection
  verify.py         # Verify a packing is valid (no overlaps, all within bounds)
  visualize.py      # Render packing to SVG/PNG
  benchmark.py      # Run solver on known cases, compare to records

data/
  known_records.json  # Best known values scraped from Ellsworth's page
  results/            # Our best found packings

notebooks/
  explore.ipynb     # Jupyter for interactive exploration
```

## Getting Started
```bash
# Install dependencies
pip install -r requirements.txt

# Run solver on n=11 (first non-trivial open case)
python src/solver.py --n 11

# Verify a packing
python src/verify.py data/results/n11.json

# Visualize
python src/visualize.py data/results/n11.json
```

## Current Status
- [ ] Implement core SA solver
- [ ] Implement collision detection (SAT)
- [ ] Scrape/encode known records
- [ ] Benchmark against known records
- [ ] Attempt to improve records for n ∈ {11, 17, 19, 28, 29, 37, 39, 41}

## Notes
- David Ellsworth's SVG format: squares specified with center (cx, cy), rotation θ, unit half-side = 0.5
- Precision matters: results should match to 10+ decimal places for verification
- Use numpy/numba for performance; JAX for autodiff approaches
