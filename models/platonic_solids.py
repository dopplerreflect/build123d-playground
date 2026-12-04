from math import sqrt
from typing import Literal
from build123d import *
from ocp_viewer import *

PHI = (1 + sqrt(5)) / 2  # Golden ratio

VERTICES = {
    4: [  # Tetrahedron
        (1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)
    ],
    6: [  # Cube (Hexahedron)
        (i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)
    ],
    8: [  # Octahedron
        (i, 0, 0) for i in (-1, 1)
    ] + [
        (0, i, 0) for i in (-1, 1)
    ] + [
        (0, 0, i) for i in (-1, 1)
    ],
    12: [  # Dodecahedron
        (i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)
    ] + [
        (0, i / PHI, j * PHI) for i in (-1, 1) for j in (-1, 1)
    ] + [
        (i / PHI, j * PHI, 0) for i in (-1, 1) for j in (-1, 1)
    ] + [
        (i * PHI, 0, j / PHI) for i in (-1, 1) for j in (-1, 1)
    ],
    20: [  # Icosahedron
        (0, i, j * PHI) for i in (-1, 1) for j in (-1, 1)
    ] + [
        (i, j * PHI, 0) for i in (-1, 1) for j in (-1, 1)
    ] + [
        (i * PHI, 0, j) for i in (-1, 1) for j in (-1, 1)
    ],
}

def make_platonic_solid(
    faces: Literal[4, 6, 8, 12, 20],
    circumradius: float = 10.0,
) -> Solid:
    """Create a regular polyhedron scaled to a target circumradius."""
    pts = VERTICES[faces]
    poly = ConvexPolyhedron(pts).clean().solid()
    
    # Normalize vertex distance from origin and scale to circumradius
    current_radius = Vector(poly.vertices()[0]).length
    return poly.scale(circumradius / current_radius)

# Generate all 5 solids arranged in a row
# solids = [
#     Pos(x * 30, 0, 0) * make_platonic_solid(f, circumradius=10.0)
#     for x, f in enumerate([4, 6, 8, 12, 20])
# ]

# show(solids, solids[4].edges())
