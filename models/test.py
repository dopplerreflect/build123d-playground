import subprocess
import traceback
from build123d import *
from ocp_viewer import *

length, width, thickness = 80, 50, 4
corner_radius = 8
slot_length, slot_width, slot_spacing = 24, 6, 50
rim_width, rim_height = 3, 10

try:
    outline = RectangleRounded(length, width, radius=corner_radius)
    outline -= RegularPolygon(radius=7, side_count=6)
    for x in (-slot_spacing / 2, slot_spacing / 2):
        outline -= Pos(x, 0) * SlotOverall(slot_length, slot_width, rotation=90)

    plate = extrude(outline, amount=thickness)

    blank = RectangleRounded(length, width, radius=corner_radius)
    rim = blank - offset(blank, amount=-rim_width)

    plate += extrude(rim, amount=rim_height)

    show(plate)

except BaseException as e:
    err = traceback.format_exc()
    subprocess.run(["notify-send", "-r", "12345", "-u", "critical", "-t", "10000", "build123d Error", str(e)])
