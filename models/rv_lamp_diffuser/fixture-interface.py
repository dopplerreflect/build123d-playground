from build123d import *
from ocp_viewer import *
from dimensions import *

a = make_face(Plane.XY * Circle(if_ring_or))
a -= Circle(if_ring_ir)
a = extrude(a, if_ring_height)

pb = Plane.XY.offset(if_ring_height)

b = pb * Sketch(
    Circle(if_ring_or - if_ring_minor_thickness) -
    Circle(if_ring_ir)
)
b = extrude(b, -if_ring_minor_height)

c = a - b

dp = Plane.YZ.offset(if_ring_or - if_ring_minor_thickness)

d = make_face(pb * Sketch(
    Pos(if_ring_or, 0) * Circle(if_ring_tab_d)
))

d = extrude(d, -(if_ring_or - if_ring_minor_thickness - if_ring_ir), taper=45)

d = split(d, dp, keep=Keep.BOTTOM)

l = PolarLocations(0, 3) * d


show(c, l)
