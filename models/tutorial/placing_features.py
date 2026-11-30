import subprocess
import traceback
from build123d import *
from ocp_viewer import *

panel_width, panel_height, thickness = 170, 100, 3
corner_radius = 6
inset, mount_hole_radius = 8, 2.25
fan_spacing, fan_hole_spacing, fan_hole_radius = 80, 50, 2.2
vent_radius, vent_count = 19, 10
vent_length, vent_width, vent_lean = 16, 4, 30

try:

    layout = RectangleRounded(panel_width, panel_height, radius=corner_radius)
    layout -= GridLocations(panel_width - 2 * inset, panel_height - 2 * inset, 2, 2) * Circle(mount_hole_radius)

    fans = Locations((-fan_spacing / 2, 0), (fan_spacing / 2, 0))

    
    layout -= (
        fans
        * PolarLocations(vent_radius, vent_count)
        * SlotOverall(vent_length, vent_width, rotation=vent_lean)
    ) 
    layout -= (
        fans
        * GridLocations(fan_hole_spacing, fan_hole_spacing, 2, 2)
        * Circle(fan_hole_radius)
    )

    panel = extrude(Plane.XZ * layout, amount=thickness)

    show(panel)

except BaseException as e:
    err = traceback.format_exc()
    traceback.print_exception(e)
    subprocess.run(["notify-send", "-r", "12345", "-u", "critical", "-t", "10000", "build123d Error", str(e)])
