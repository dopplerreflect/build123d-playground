from math import sqrt
from typing import Literal
from build123d import *
from ocp_viewer import *
from lib.platonic_solids import make_platonic_solid

solids = [
    Pos(x * 30, 0, 0) * make_platonic_solid(f, circumradius=10.0)
    for x, f in enumerate([4, 6, 8, 12, 20])
]

show(solids, solids[4].edges())
