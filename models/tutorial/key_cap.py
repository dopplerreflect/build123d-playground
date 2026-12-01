import subprocess
import traceback
from build123d import *
from ocp_viewer import *


try:
    width, height = 18, 10
    draft_angle = 15
    dish_radius, dish_low, dish_shift = 40, 7, -3
    wall = 1
    edge_radius = 1
    rib_height, rib_width = 4, 0.5
    stem_radius, stem_length = 2.75, 3.5
    cross_length, cross_width = 4.1, 1.17

    plan = Rectangle(width, width)
    key_cap = extrude(plan, amount=height)
    key_cap.label = "Key Cap"

    sides = key_cap.faces().filter_by(Axis.Z, reverse=True)
    key_cap = draft(sides, Plane.XY, draft_angle)

    dish = Pos(0, dish_shift, dish_low + dish_radius) * Sphere(dish_radius, rotation=(90, 0, 0))
    key_cap -= dish
    
    key_cap = offset(key_cap, amount=-wall, openings=key_cap.faces().sort_by(Axis.Z)[0])
    outside = key_cap.edges().filter_by(Convexity.CONVEX).group_by(Axis.Z)[1:]
    key_cap = fillet(outside, radius=edge_radius)

    cavity = section(key_cap, Plane.XY.offset(rib_height)).face().inner_wires()[0]
    inside = BoundBox(cavity).size
    ribs = (
        Rectangle(inside.X, rib_width)
        + Rectangle(rib_width, inside.Y)
        + Circle(stem_radius)
    )
    key_cap += extrude(Plane.XY.offset(rib_height) * ribs, until=Until.NEXT, target=key_cap)

    socket = Circle(stem_radius)
    socket -= Rectangle(cross_length, cross_width) + Rectangle(cross_width, cross_length)
    key_cap += extrude(Plane.XY.offset(rib_height) * socket, amount=-stem_length)
    
    show(key_cap)
    
except BaseException as e:
    err = traceback.format_exc()
    subprocess.run(["notify-send", "-r", "12345", "-u", "critical", "-t", "10000", "build123d Error", str(e)])
