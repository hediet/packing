"""
Core packing data structures.
A Packing is a list of unit squares, each defined by (cx, cy, theta):
  cx, cy  — center coordinates
  theta   — rotation in radians (0 = axis-aligned)
The bounding square has side s, so squares must lie within [0, s] x [0, s].
"""
from __future__ import annotations
import numpy as np
from dataclasses import dataclass, field


@dataclass
class Square:
    cx: float
    cy: float
    theta: float = 0.0  # rotation in radians

    def corners(self) -> np.ndarray:
        """Return 4x2 array of corner coordinates."""
        c, s = np.cos(self.theta), np.sin(self.theta)
        rot = np.array([[c, -s], [s, c]])
        half = 0.5
        offsets = np.array([[-half, -half], [half, -half], [half, half], [-half, half]])
        return np.array([self.cx, self.cy]) + offsets @ rot.T


@dataclass
class Packing:
    n: int
    squares: list[Square] = field(default_factory=list)

    @property
    def s(self) -> float:
        """Minimum bounding square side (tight, axis-aligned)."""
        if not self.squares:
            return 0.0
        corners = np.vstack([sq.corners() for sq in self.squares])
        return float(np.max(corners) - np.min(corners))

    def to_dict(self) -> dict:
        return {
            "n": self.n,
            "squares": [{"cx": sq.cx, "cy": sq.cy, "theta": sq.theta} for sq in self.squares],
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Packing":
        p = cls(n=d["n"])
        p.squares = [Square(**sq) for sq in d["squares"]]
        return p
