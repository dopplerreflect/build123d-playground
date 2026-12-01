import subprocess
import traceback
from build123d import *
from ocp_viewer import *


try:

    length, width, height = 50, 25, 25
    thickness = 3
    bend_radius, fillet_radius = 5, 2
    hole_diameter, slot_length = 5, 20    

    profile = FilletPolyline(
        (0, 0),
        (length / 2, 0), (length / 2, height), radius=bend_radius
    ) 

    sketch = make_face(offset(profile, amount=thickness, side=Side.LEFT))
    sketch += mirror(sketch, about=Plane.YZ)

    bracket = extrude(sketch, amount=width / 2)
    bracket += mirror(bracket, about=Plane.XY)

    corners = bracket.edges().filter_by(Axis.X).group_by(Axis.Y)[-1]
    bracket = fillet(corners, radius=fillet_radius)

    side = bracket.faces().sort_by(Axis.X)[-1]
    bracket -= Plane(side) * Hole(hole_diameter / 2, depth=length)
    
    front = bracket.faces().sort_by(Axis.Y)[0]
    slot = Plane(front) * SlotOverall(slot_length, hole_diameter)
    bracket -= extrude(slot, amount=-thickness)

    show(bracket)
    
except BaseException as e:
    err = traceback.format_exc()
    subprocess.run(["notify-send", "-r", "12345", "-u", "critical", "-t", "10000", "build123d Error", str(e)])
