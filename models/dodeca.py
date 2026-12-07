import math
from build123d import *
from ocp_viewer import *
from lib.platonic_solids import make_platonic_solid

PHI = (1 + math.sqrt(5)) / 2

circumradius = 100

outer = make_platonic_solid(12, circumradius) 
inner = make_platonic_solid(12, circumradius - 2)

dodeca = outer - inner
dodeca = Rot(0, 32, 0) * dodeca

top = dodeca.faces().sort_by(Axis.Z)[-1]

p = Sketch(Plane(top) * RegularPolygon((circumradius * (1 - PHI)) + 0, 5))
p = extrude(p, -2, taper=39.5)
p.color = "blue"
dodeca -= p

show(dodeca)
