import subprocess
import traceback
from build123d import *
from ocp_viewer import *

try:

    subprocess.run(["notify-send", "-r", "12345", "-t", "1000", "build123d", "Model Updated"])

    with BuildPart() as plate:
        with BuildSketch():
            RectangleRounded(80, 60, 8)
            Circle(12, mode=Mode.SUBTRACT)
            with GridLocations(60, 40, 2, 2):
                Circle(3, mode=Mode.SUBTRACT)
        extrude(amount=2)
    show(plate)


except BaseException as e:
    err = traceback.format_exc()
    subprocess.run(["notify-send", "-r", "12345", "-u", "critical", "-t", "10000", "build123d Error", str(e)])
