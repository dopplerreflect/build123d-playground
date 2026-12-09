import math

from build123d import *
from ocp_viewer import *
from dimensions import *
from fixture_sleeve import sleeve
from lib.platonic_solids import make_platonic_solid, PHI

wall_thickness = 1.0  # mm

base = make_platonic_solid(12, sleeve_radius * 1.1255)

# Outward unit normal and a point on one face of `base`
face = base.faces()[0]
normal = face.normal_at(face.center()).normalized()
inradius = abs(face.center().dot(normal))

# Scale factor so the face normal distance shrinks by `wall_thickness`
n = 1.0 - (wall_thickness / inradius)

inner = scale(base, by=n)
base -= inner

rx_deg = math.degrees(math.pi / 2 - math.atan(PHI))  # ~31.7175 deg
dodeca = Rot(0, rx_deg, 0) * base

dodeca = split(dodeca, bisect_by=Plane.XY,  keep=Keep.BOTTOM)

edges = dodeca.edges().filter_by_position(Axis.Z, minimum=-1, maximum=1).sort_by_distance((0, 0, 0))[-10:]
deca = make_face(edges)
deca = extrude(deca, -1, taper=27)
dodeca += deca
dodeca_hole = extrude(Circle(sleeve_radius - sleeve_shoulder_thickness), -1)
dodeca -= dodeca_hole

rib_sketch = Plane.YZ.offset(sleeve_radius - sleeve_shoulder_thickness) * Pos(0, -1) * Sketch(Rectangle(1, 23.5, align=(Align.CENTER, Align.MAX, Align.CENTER)))
rib_face = make_face(rib_sketch)
rib_locations = PolarLocations(0, 50)
ribs = []

# The extrusion is trimmed to the cavity of the hollow shell, rotated to match
# the shell. `until`/`target` cannot do this: the extrusion happens before the
# polar rotation, so every rib would get the same length, measured along the
# unrotated +X ray. Grow the cavity 0.4 mm so the rib tips fuse into the wall.
rib_length = 20.0  # mm, longer than the cavity is deep past the bore
rib_cavity = offset(Rot(0, rx_deg, 0) * inner, amount=0.4)

for i, loc in enumerate(rib_locations):
    ribs.append((loc * extrude(rib_face, amount=rib_length)) & rib_cavity)

dodeca += Compound(ribs)

sleeve.label = "Sleeve"
sleeve.color="black"
dodeca.label = "Diffuser"
dodeca.color="#eeeeaa"

mesher = Mesher()
mesher.add_shape([dodeca, sleeve])
mesher.write("3mf/diffuser.3mf")

dodeca += sleeve
show(dodeca)
