import subprocess
import traceback
from build123d import *
from ocp_viewer import *


try:
    length, width, base_height = 80, 50, 10
    corner_radius, edge_chamfer = 8, 1.5
    boss_radius, boss_height, bore_radius = 16, 22, 10
    blend_radius = 4
    hole_inset, hole_radius = 10, 2.75
    counter_bore_radius, counter_bore_depth = 5, 5
    lead_in = 1

    pedestal = extrude(Rectangle(length, width), amount=base_height)

    pedestal = fillet(pedestal.edges().filter_by(Axis.Z), radius=corner_radius)

    pedestal = chamfer(pedestal.edges().group_by(Axis.Z)[-1], length=edge_chamfer)
    
    top = pedestal.faces().sort_by(Axis.Z)[-1]
    pedestal += extrude(Plane(top) * Circle(boss_radius), amount=boss_height)

    pedestal = fillet(pedestal.edges(Select.LAST).sort_by(Axis.Z)[0], radius=blend_radius)

    rim = pedestal.faces().sort_by(Axis.Z)[-1]
    pedestal -= Plane(rim) * Hole(bore_radius, depth=base_height + boss_height)
    pedestal -= (
        Plane(top)
        * GridLocations(length - 2 * hole_inset, width - 2 * hole_inset, 2, 2)
        * CounterBoreHole(hole_radius, counter_bore_radius, counter_bore_depth, depth=base_height)
    )

    rims = pedestal.edges().group_by(Axis.Z)[-1].filter_by(GeomType.CIRCLE)
    mouth = rims.filter_by_value(Edge.radius, bore_radius)
    pedestal = chamfer(mouth, length=lead_in)
    
    show(pedestal)
    
except BaseException as e:
    err = traceback.format_exc()
    subprocess.run(["notify-send", "-r", "12345", "-u", "critical", "-t", "10000", "build123d Error", str(e)])
