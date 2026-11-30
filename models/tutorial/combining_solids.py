import subprocess
import traceback
from build123d import *
from ocp_viewer import show

try:

    body_radius, height = 15, 20
    flange_radius, flange_height = 18, 3
    flute_radius, flute_count = 2.5, 12
    dome_radius = 25
    shaft_radius, shaft_flat, shaft_depth = 3, 4.5, 12

    plan = Circle(body_radius)
    plan -= PolarLocations(body_radius, flute_count) * Circle(flute_radius)

    knob = extrude(plan, amount=height)
    knob += extrude(Circle(flange_radius), amount=flange_height)

    flange_edge = knob.edges(Select.LAST)[2];
    knob &= chamfer(flange_edge, 0.5)

    knob &= Pos(Z=height - dome_radius) * Sphere(dome_radius)

    top_edges = knob.edges(Select.NEW)
   
    shaft = split(
        Circle(shaft_radius),
        bisect_by=Plane.YZ.offset(shaft_flat - shaft_radius),
        keep=Keep.BOTTOM
    )
    knob -= extrude(shaft, amount=shaft_depth)

    knob_chamfer = chamfer(top_edges, 0.5)
    knob &= knob_chamfer
    
    show(knob)

except BaseException as e:
    err = traceback.format_exc()
    subprocess.run(["notify-send", "-r", "12345", "-u", "critical", "-t", "10000", "build123d Error", str(e)])
