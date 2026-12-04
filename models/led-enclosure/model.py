import subprocess
import traceback
from build123d import *
from ocp_viewer import *

thickness = 3
hole_d = 100 # hole in wall
od = 150
ring_h  = 13
ring_d  = 16
boss_od, screw_shaft_d, screw_head_d = 16, 4.2, 12

try:

    globe_outer_arc = CenterArc((0, ring_h), od / 2, 0, -45)
    globe_inner_arc = CenterArc((0, ring_h), od / 2 - 1, 0, -45)
    wall_ring = Polyline(
        globe_inner_arc @ 0,
        (od / 2 - boss_od, ring_h),
        (od / 2 - boss_od, ring_h + 3),
        (od / 2, ring_h + 3),
        globe_outer_arc @ 0
     )

    inner_face_center = (0, (globe_inner_arc @ 1).Y)
    outer_face_center = (0, (globe_outer_arc @ 1).Y)

    globe_inner_face = Line(globe_inner_arc @ 1, inner_face_center)
    globe_outer_face = Line(globe_outer_arc @ 1, outer_face_center)

    # Smooth transition from the inner seat edge of wall_ring down into the inner
    # face of the globe. The start tangent continues the vertical seat face
    # downward (wall_ring travels up it, hence the negation) and the end tangent
    # continues globe_inner_arc, so the profile is tangent continuous at both ends.
    # seat_blend = Spline(
    #     wall_ring @ 0,
    #     globe_inner_arc @ 0,
    #     tangents=[-(wall_ring % 0), globe_inner_arc % 0],
    # )

    plan = Line(outer_face_center, inner_face_center) + globe_inner_face + globe_inner_arc + wall_ring + globe_outer_arc + globe_outer_face

    plan = Plane.XZ * plan
    
    plan.color = "yellow"

    profile = make_face(plan)

    profile.color = "yellow"

    fin_shell_sketch = Plane.XZ * (
        globe_outer_arc +
        Polyline(globe_outer_arc @ 0, (od / 2 - boss_od, ring_h), globe_inner_arc @ 1, globe_outer_arc @ 1)
    )
    fin_shell = revolve(make_face(fin_shell_sketch))
    fin_shell.color = "#440088"
    
    bb = fin_shell_sketch.bounding_box()
    fin_rect = Plane.XZ * Rectangle(bb.max.X - bb.min.X, bb.max.Z - bb.min.Z, align=(Align.MIN, Align.MIN))
    fin_rect = Pos((bb.min.X, 0, bb.min.Z)) * fin_rect
    fin_rect = make_face(fin_rect)
    fin = extrude(fin_rect, 0.25, both=True)
    fins = PolarLocations(0, 108) * fin
    shaped_fins = Compound(fins) & fin_shell 
    
    globe = revolve(profile, axis=Axis.Z)

    globe += shaped_fins
    
    globe.color = "white"
    
    top = globe.faces().sort_by(Axis.Z)[-1]

    boss_locations = PolarLocations(od / 2 - screw_shaft_d / 2 - 4, 4)
    boss = Sketch(
        Plane(top)
        * (Circle(boss_od / 2))
    )
    bosses  = boss_locations  * boss
    envelope = Pos(0, 0, ring_h) * Sphere(od / 2 - 1)

    boss = extrude(boss, dir=(0, 0, 1), until=Until.FIRST, target=envelope)
    globe += Compound(children=boss_locations * boss) & envelope 

    # screw_head_hole = Pos(0, 0, ring_h) * Sketch(Circle(screw_head_d / 2))
    # screw_head_hole = extrude(screw_head_hole, -50)
    screw_head_hole = Pos(0, 0, ring_h - screw_head_d / 2 + 0.5) * (
        Sphere(screw_head_d / 2) +
        Cylinder(radius=screw_head_d / 2, height=50, align=(Align.CENTER, Align.CENTER, Align.MAX))
    )
    
    screw_shaft_hole = Pos(0, 0, ring_h + 3) * Sketch(Circle(screw_shaft_d / 2))
    screw_shaft_hole = extrude(screw_shaft_hole, -3)

    globe -= boss_locations * screw_head_hole
    globe -= boss_locations * screw_shaft_hole

    bracket_ring = Plane.XZ * Sketch( Pos(od / 2 - boss_od, ring_h) * Circle(1.5) )
    bracket_ring = revolve(bracket_ring, Axis.Z)

    globe -= bracket_ring
    
    # od = 80 # for test print
    
    # disc at z of ring_h
    led_bracket = Plane.XZ * Sketch( Pos(od / 2 - boss_od, ring_h) * Circle(1.25) )
    led_bracket = revolve(led_bracket, Axis.Z)
    led_bracket += Pos(0, 0, ring_h) * Cylinder(od / 2 - boss_od, 2.5)

    # # pie shape to be removed from disc
    pl1 = PolarLine((0, 0, ring_h), length=od / 2, angle=60) 
    pl2 = PolarLine((0, 0, ring_h), length=od / 2, angle=-60) 
    cutout120 = Plane.XY * Curve() + (
        pl1 + pl2 + RadiusArc(pl1 @ 1, pl2 @ 1, od / 2)
    )
    cutout120 = PolarLocations(16.5, 3) * extrude(make_face(cutout120), amount=1.25, dir=(0, 0, 1), both=True)
    led_bracket -= cutout120

    # hole in center
    led_bracket -= Pos(0, 0, ring_h) * Cylinder(13, 3)

    # ring to surround led board
    led_bracket += revolve(Plane.XZ * Sketch(Pos(15.5, ring_h + 2.5) * Rectangle(2, 2.5)))

    # cutout for t10 connector
    led_bracket -= Pos(0, 0, ring_h + 2.5) * Box(18, 10, 2.5, align=(Align.MIN, Align.CENTER, Align.CENTER))

    # remove some material below t10 cutout
    led_bracket -= Pos(16, 0, ring_h) * Box(10, 25, 2.5, align=(Align.MIN, Align.CENTER, Align.CENTER))

    # cutout for clips
    led_bracket -= Pos(0, 0, ring_h + 2.5) * Box(2.5, 34, 2.5)

    # clips to hold led circuit board in
    clip_pl = Plane.YZ * Polyline(
         (13.5, ring_h + 1.25 + 3.5),
         (14.5, ring_h + 1.25 + 2.5),
         (14.5, ring_h + 1.25),
         (15.5, ring_h + 1.25),
         (15.5, ring_h + 1.25 + 5),
         close=True
    )
    clips = PolarLocations(0, 2) * extrude(make_face(clip_pl), amount=1, both=True)

    led_bracket += clips
    led_bracket.color = "black"

    show(globe) 

    export_stl(globe, "stl/led-enclosure-globe.stl")
    export_stl(led_bracket, "stl/led-enclosure-bracket.stl")

except BaseException as e:
    err = traceback.format_exc()
    subprocess.run(["notify-send", "-r", "12345", "-u", "critical", "-t", "10000", "build123d Error", str(e)])
