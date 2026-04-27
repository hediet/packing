"""Visualize a packing JSON as SVG."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(__file__))
from packing import Packing


def to_svg(path: str, scale: float = 200.0) -> str:
    d = json.loads(open(path).read())
    p = Packing.from_dict(d)
    s = d.get("s") or p.s
    W = s * scale
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.1f}" height="{W:.1f}">']
    lines.append(f'<rect x="0" y="0" width="{W:.1f}" height="{W:.1f}" fill="#f8f8f8" stroke="black" stroke-width="2"/>')
    for i, sq in enumerate(p.squares):
        x = sq.cx * scale
        y = (s - sq.cy) * scale  # flip y
        angle_deg = -math.degrees(sq.theta)
        hw = 0.5 * scale
        lines.append(
            f'<rect x="{x-hw:.3f}" y="{y-hw:.3f}" width="{scale:.1f}" height="{scale:.1f}" '
            f'fill="rgba(70,130,200,0.4)" stroke="navy" stroke-width="1" '
            f'transform="rotate({angle_deg:.6f},{x:.3f},{y:.3f})"/>'
        )
    lines.append("</svg>")
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: visualize.py <packing.json> [output.svg]")
        sys.exit(1)
    svg = to_svg(sys.argv[1])
    out = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1].replace(".json", ".svg")
    open(out, "w").write(svg)
    print(f"Wrote {out}")
