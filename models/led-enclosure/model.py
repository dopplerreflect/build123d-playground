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
    inner_face_center = (0, (globe_inner_arc @ 1).Y)
    outer_face_center = (0, (globe_outer_arc @ 1).Y)

    globe_inner_face = Line(globe_inner_arc @ 1, inner_face_center)
    globe_outer_face = Line(globe_outer_arc @ 1, outer_face_center)

    plan = (
        Line(outer_face_center, inner_face_center) +
        globe_inner_face +
        globe_inner_arc +
        Line(globe_inner_arc @ 0, globe_outer_arc @ 0) +
        globe_outer_arc +
        globe_outer_face
    )
    plan = Plane.XZ * plan
    
    plan.color = "yellow"

    profile = make_face(plan)

    profile.color = "yellow"

    globe = revolve(profile, axis=Axis.Z)

    wall_ring = Pos(0, 0, ring_h) * (
        Cylinder(od / 2, 3, align=(Align.CENTER, Align.CENTER, Align.MIN)) -
        Cylinder(od / 2 - boss_od, 3, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )

    # Bosses sit on the seat face at z >= ring_h + 3 and the ribs never reach
    # above ring_h, so the bosses can be added before the ribs are patterned.
    # This keeps them out of the 108-solid boolean below.
    top = wall_ring.faces().sort_by(Axis.Z)[-1]

    boss_locations = PolarLocations(od / 2 - screw_shaft_d / 2 - 4, 4)
    boss = Sketch(
        Plane(top)
        * (Circle(boss_od / 2))
    )
    bosses  = boss_locations  * boss
    envelope = Pos(0, 0, ring_h) * Sphere(od / 2 - 1)

    boss = extrude(boss, dir=(0, 0, 1), until=Until.FIRST, target=envelope)
    globe += Compound(children=boss_locations * boss) & envelope

    # Ribs: the crescent between the outer wall and the seat line. That face is
    # the rib profile, so it is extruded directly instead of clipping 108
    # plates against the revolved crescent (which also left a zero area sliver
    # on each rib). The outer end is pulled 0.5 into the 1 mm wall so each rib
    # is buried in the shell rather than lying tangent to its outer surface.
    rib_profile = make_face(
        Plane.XZ * (
            globe_outer_arc +
            Polyline(globe_outer_arc @ 0, (od / 2 - boss_od, ring_h), globe_inner_arc @ 1, globe_outer_arc @ 1)
        )
    )
    rib = extrude(rib_profile, 0.25, both=True) & Pos(0, 0, ring_h) * Sphere(od / 2 - 0.5)
    ribs = PolarLocations(0, 108) * rib

    globe += Compound(ribs)

    screw_head_hole = Pos(0, 0, ring_h - screw_head_d / 2 + 0.5) * (
        Sphere(screw_head_d / 2) +
        Cylinder(radius=screw_head_d / 2, height=50, align=(Align.CENTER, Align.CENTER, Align.MAX))
    )
    
    screw_shaft_hole = Pos(0, 0, ring_h + 3) * Sketch(Circle(screw_shaft_d / 2))
    screw_shaft_hole = extrude(screw_shaft_hole, -3)

    # One boolean for all 8 screw holes instead of two booleans of four.
    bosses = Compound(
        list(boss_locations * screw_head_hole) + list(boss_locations * screw_shaft_hole)
    )
    globe -= bosses
    wall_ring -= bosses
    # od = 80 # for test print
    
    # disc at z of ring_h
    led_bracket_thickness = 2
    led_bracket_top = ring_h + 3 

    led_bracket_sketch = Plane.XY.offset(led_bracket_top) * Sketch(Circle(od / 2 - ring_d + 3))

    # # pie shape to be removed from disc
    pl1 = PolarLine((0, 0, led_bracket_top), length=od / 2, angle=60) 
    pl2 = PolarLine((0, 0, led_bracket_top), length=od / 2, angle=-60) 
    cutout120 = Plane.XY * Curve() + (
        pl1 + pl2 + RadiusArc(pl1 @ 1, pl2 @ 1, od / 2)
    )
    cutout120 = PolarLocations(16.5, 3) * make_face(cutout120) #, amount=led_bracket_thickness, dir=(0, 0, -1), both=True)
    led_bracket_sketch -= cutout120

    led_bracket = extrude(led_bracket_sketch, amount=-led_bracket_thickness, taper=-22.5)

    # cut out slots in wall_ring for led_bracket
    wall_ring -= led_bracket
    
    # hole in center
    led_bracket -= Pos(0, 0, led_bracket_top) * Cylinder(13, 3, align=(Align.CENTER, Align.CENTER, Align.MAX))

    # ring to surround led board
    led_bracket += revolve(Plane.XZ * Sketch(Pos(15.5, led_bracket_top) * Rectangle(2, 5, align=(Align.CENTER, Align.MIN))))

    # semi-spherical retainer
    loc = Location((0, 0, 21), (0, -33, 0))
    si = loc * Sphere(14.5, -90, 0, 360, align=(Align.CENTER, Align.CENTER, Align.MAX))
    so = loc * Sphere(16.5, -90, 0, 360, align=(Align.CENTER, Align.CENTER, Align.MAX))
    s = so - si
    s = split(s, Plane.XY.offset(21), keep=Keep.TOP)
    led_bracket += s

    # cutout for t10 connector
    led_bracket -= Pos(0, 0, led_bracket_top) * Box(18, 10, 17, align=(Align.MIN, Align.CENTER, Align.MIN))

    # remove some material below t10 cutout
    led_bracket -= Pos(16, 0, led_bracket_top) * Box(10, 25, 2.5, align=(Align.MIN, Align.CENTER, Align.MAX))

    # lip to hold top of circuit board in ring
    ring_lip = Pos(-16.6, 0, led_bracket_top + 2.5) * Box(4.5, 20, 2, align=(Align.MIN, Align.CENTER, Align.MIN))
    rl_clip = Pos(0, 0, -15.1) * Sphere(od / 4)
    rl_clip.color="white"
    led_bracket += ring_lip & rl_clip
    # slot for board to fall into
    c = Pos(1, 0, led_bracket_top + 1.5) * Cylinder(14.5, 3)
    led_bracket -= c

    globe += wall_ring
    
    led_bracket.color = "#111122"
    globe.color = "#f0f0d0"

    globe.label = "Globe"
    led_bracket.label = "LED Bracket"

    show(led_bracket, globe)

    export_stl(globe, "stl/led-enclosure-globe.stl")
    export_stl(led_bracket, "stl/led-enclosure-bracket.stl")

except BaseException as e:
    err = traceback.format_exc()
    subprocess.run(["notify-send", "-r", "12345", "-u", "critical", "-t", "10000", "build123d Error", str(err)])
