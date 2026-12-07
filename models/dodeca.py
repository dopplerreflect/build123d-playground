import subprocess
import traceback
from build123d import *
from ocp_viewer import *
from lib.platonic_solids import make_platonic_solid

try:
    dodeca = Rot(0, 32, 0) * make_platonic_solid(12) 
    
    spheres = []
    indices = []
    
    for i, v in enumerate(dodeca.vertices()):
        spheres.append(Pos(v) * Sphere(1))
        indices.append(Pos(v) * extrude(Text(str(i), font_size=2), amount=1))

    show(dodeca.edges(), spheres, indices)
except BaseException as e:
    err = traceback.format_exc()
    subprocess.run(["notify-send", "-r", "12345", "-u", "critical", "-t", "10000", "build123d Error", str(e)])
