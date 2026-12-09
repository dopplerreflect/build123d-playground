from build123d import *
from ocp_viewer import *
from dimensions import *

sleeve_sketch_plane = Plane.XY.offset(sleeve_height)

sleeve = make_face(sleeve_sketch_plane * Circle(sleeve_radius))
sleeve = extrude(sleeve, amount=-sleeve_height)

sleeve_cutout = extrude(
    make_face(sleeve_sketch_plane * Circle(sleeve_radius - sleeve_shoulder_thickness)),
    amount=-sleeve_height
)
sleeve -= sleeve_cutout

shoulder_cutout = sleeve_sketch_plane * Sketch(
    Circle(sleeve_radius - sleeve_skirt_thickness) 
)
shoulder_cutout = extrude(shoulder_cutout, -sleeve_skirt_height)
shoulder_cutout.color="red"
sleeve = sleeve - shoulder_cutout


locking_tab = make_face(sleeve_sketch_plane* Sketch(
    Pos(sleeve_radius, 0) * Circle(locking_tab_diameter)
))

locking_tab = extrude(locking_tab, -(sleeve_skirt_height - 1), taper=45)

dp = Plane.YZ.offset(sleeve_radius - sleeve_skirt_thickness)
locking_tab = split(locking_tab, dp, keep=Keep.BOTTOM)

locking_tabs = PolarLocations(0, 3) * locking_tab

sleeve += locking_tabs

label = Plane.YZ * (
    Pos(0, sleeve_shoulder_height) *
    Text(f"{sleeve_radius} mm", font_size=8, align=Align.CENTER)
)

label = project_to_shape(label, sleeve, hit=Hit.FARTHEST)
label = extrude(label, amount=0.25, dir=(1, 0, 0))
sleeve += label

export_stl(sleeve, "stl/fixture-interface.stl")

show(sleeve)
