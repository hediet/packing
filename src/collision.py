"""
Collision detection using the Separating Axis Theorem (SAT).
Two convex polygons do NOT overlap iff there exists a separating axis.
For two (possibly rotated) unit squares the candidate axes are the 4 edge normals.
"""
from __future__ import annotations
import numpy as np
from packing import Square


def _axes(sq: Square) -> np.ndarray:
    """Return 2 edge normal axes for a square (4 would be redundant due to symmetry)."""
    c, s = np.cos(sq.theta), np.sin(sq.theta)
    return np.array([[c, s], [-s, c]])


def _project(corners: np.ndarray, axis: np.ndarray) -> tuple[float, float]:
    proj = corners @ axis
    return float(proj.min()), float(proj.max())


def overlaps(a: Square, b: Square) -> bool:
    """Return True if the two unit squares overlap."""
    corners_a = a.corners()
    corners_b = b.corners()
    for sq in (a, b):
        for axis in _axes(sq):
            lo_a, hi_a = _project(corners_a, axis)
            lo_b, hi_b = _project(corners_b, axis)
            if hi_a <= lo_b or hi_b <= lo_a:
                return False
    return True


def overlap_penalty(a: Square, b: Square) -> float:
    """
    Return the minimum overlap depth across all axes (0 if separated).
    This is a smooth proxy for collision energy used in optimization.
    """
    corners_a = a.corners()
    corners_b = b.corners()
    min_depth = float("inf")
    for sq in (a, b):
        for axis in _axes(sq):
            lo_a, hi_a = _project(corners_a, axis)
            lo_b, hi_b = _project(corners_b, axis)
            gap = max(lo_a - hi_b, lo_b - hi_a)
            if gap >= 0:
                return 0.0  # separated
            min_depth = min(min_depth, -gap)
    return min_depth
