import subprocess
import traceback
from build123d import *
from ocp_viewer import *


width, reach = 14, 10
back_height, tip_height = 50, 12
thickness = 5
hole_radius, wire_radius = 2.5, 3

try:

    l1 = Line((0, 0), (0, back_height))
    l2 = Line(l1 @ 1, l1 @ 1 + (width, 0))
    l3 = Line(l2 @ 1, l2 @ 1 - (0, back_height))
    a1 = JernArc(start=l3 @ 1, tangent=l3 % 1, radius=reach, arc_size=180)
    l4 = Line(a1 @ 1, a1 @ 1 + (0, tip_height))
    l5 = Line(l4 @ 1, l4 @ 1 + (width, 0))
    l6 = Line(l5 @ 1, l5 @ 1 - (0, tip_height))
    a2 = JernArc(start=l6 @ 1, tangent=l6 % 1, radius=reach + width, arc_size=-180)

    profile = make_face([l1, l2, l3, a1, l4, l5, l6, a2])
    profile -= Pos(width / 2, back_height - width / 2) * Circle(hole_radius)    

    hook = extrude(profile, amount=thickness)

    p1 = Line((0, back_height), (0, 0))
    p2 = JernArc(start=p1 @ 1, tangent=p1 % 1, radius=reach + width / 2, arc_size=180)
    p3 = Line(p2 @ 1, p2 @ 1 + (0, tip_height))
    path = p1 + p2 + p3

    section = Plane.XZ * Circle(wire_radius)
    wire_hook = sweep(section, path=path)
    
    all = hook + Pos(width / 2, 0, thickness) * wire_hook

    show(all)    
except BaseException as e:
    err = traceback.format_exc()
    subprocess.run(["notify-send", "-r", "12345", "-u", "critical", "-t", "10000", "build123d Error", str(e)])
