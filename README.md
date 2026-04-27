# Packing Problem Solver

Improve upon the best known solutions from [Erich's Packing Center](https://erich-friedman.github.io/packing/).

## Goal

Beat existing records for 2D geometric packing problems — primarily **n unit squares in the smallest possible square**. Recent records (2024–2026) use simulated annealing; this project explores better algorithms.

## Quick Start

```bash
pip install -r requirements.txt
python src/solver.py --n 11
```

## Resources

- [Erich's Packing Center](https://erich-friedman.github.io/packing/)
- [Squares in Squares (David Ellsworth)](https://kingbird.myphotos.cc/packing/squares_in_squares.html)

## Algorithm

Core approach: **Simulated Annealing** over the space of `(x, y, θ)` for each square, minimizing the bounding square side `s` subject to non-overlap constraints.
