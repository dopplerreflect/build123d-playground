import subprocess
import traceback
from build123d import *
from ocp_viewer import *


try:

    base_length, base_width = 120, 60
    hood_height = 50
    collar_radius, collar_height = 25, 30
    collar_top = hood_height + collar_height
    barb, barb_length = 2, 10
    wall = 3
    skirt_height = 6
    ear_offset, ear_radius, screw_radius = 7, 9, 2.75    


    base = Ellipse(base_length / 2, base_width / 2)
    neck = Plane.XY.offset(hood_height) * Circle(collar_radius)
    adapter = loft([base, neck])

    profile = Plane.XZ * make_face(
        Polyline(
            (0, hood_height),
            (collar_radius, hood_height),
            (collar_radius, collar_top - barb_length),
            (collar_radius + barb, collar_top - barb_length),
            (collar_radius, collar_top),
            (0, collar_top),
            close=True
        )
    )
    adapter += revolve(profile, axis=Axis.Z)

    ends = adapter.faces().sort_by(Axis.Z)
    adapter = offset(adapter, amount=-wall, openings=[ends[0], ends[-1]])

    rim = adapter.faces().sort_by(Axis.Z)[0]
    adapter += extrude(rim, amount=skirt_height)

    ear = Pos(base_length / 2 + ear_offset, 0) * (Circle(ear_radius) - Circle(screw_radius))
    ears = ear + mirror(ear, about=Plane.YZ) - base
    adapter += extrude(Plane.XY.offset(-skirt_height) * ears, amount=skirt_height)

    back_half = split(adapter, bisect_by=Plane.XZ, keep=Keep.BOTTOM)

    show(adapter, Pos(0, -base_width ) * back_half)

except BaseException as e:
    err = traceback.format_exc()
    subprocess.run(["notify-send", "-r", "12345", "-u", "critical", "-t", "10000", "build123d Error", str(e)])
