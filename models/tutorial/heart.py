import subprocess
import traceback
from build123d import *
from ocp_viewer import *


try:
    edge_height = 1
    crown_height = 1.5
    frame_width, frame_height = 2, 4

    side = JernArc((0, 0), (1, 1.4), 40, -17)
    lobe = JernArc(side @ 1, side % 1, 4.5, 175)
    center_line = Line((0, 0), (0, 20))
    dip = PolarLine(lobe @ 1, length=center_line, direction=lobe % 1)

    middle = (dip @ 1 + side @ 0) / 2
    ridge = ThreePointArc(dip @ 1, middle + ( 0, 0, crown_height), side @ 0)
    boundary = Wire([side, lobe, dip, ridge])

    crown = lobe.arc_center + (0, 0, crown_height)
    top_right = Pos(Z=edge_height / 2) * -Face.make_surface(boundary, [crown])
    top_left = top_right.mirror(Plane.YZ)
    bottom_right = top_right.mirror(Plane.XY)
    bottom_left = top_left.mirror(Plane.XY)

    rim = Wire([dip, lobe, side])
    left_side = Pos(Z=-edge_height / 2) * Shell.extrude(rim, (0, 0, edge_height))
    right_side = left_side.mirror(Plane.YZ)
    

    skin = Shell([top_right, top_left, bottom_right, bottom_left, left_side, right_side])
    heart = Solid(skin)


    heart_outline = make_face([side, lobe, dip, Line(dip @ 1, side @ 0)])
    heart_outline += mirror(heart_outline, about=Plane.YZ)
    ring = offset(heart_outline, amount=frame_width, kind=Kind.INTERSECTION)
    ring -= heart_outline

    frame = extrude(ring, amount=frame_height / 2, both=True)
    frame = fillet([e for e in frame.edges().filter_by(Axis.Z) if abs(e.center().X) < 1e-6], radius=0.5)
    frame = chamfer(frame.edges().filter_by(Plane.XY).filter_by(Convexity.CONVEX), length=0.35)
    token = frame + heart

    token.color = "#ff88a0"    

    show(token)

except BaseException as e:
    err = traceback.format_exc()
    subprocess.run(["notify-send", "-r", "12345", "-u", "critical", "-t", "10000", "build123d Error", str(e)])
