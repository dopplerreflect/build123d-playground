import subprocess
import traceback
from math import sqrt
from build123d import *
from ocp_viewer import *

# The flower of life in one dimension more: the centre and the rings of circles
# become spheres. Radius equals the lattice spacing, so the surface of every
# sphere passes through the centres of its 12 nearest neighbours - the 3D
# reading of the rule that every circle of the flat form passes through the
# centres of the six around it.
lattice_spacing = 12
sphere_radius = lattice_spacing

half_spacing = lattice_spacing / sqrt(2)
axial_spacing = lattice_spacing * sqrt(2)

try:

    # 12 nearest neighbours on the faces of the cube, at distance lattice_spacing.
    neighbours = [
        (x * half_spacing, y * half_spacing, 0) for x in (1, -1) for y in (1, -1)
    ]
    neighbours += [
        (x * half_spacing, 0, z * half_spacing) for x in (1, -1) for z in (1, -1)
    ]
    neighbours += [
        (0, y * half_spacing, z * half_spacing) for y in (1, -1) for z in (1, -1)
    ]

    # 6 next nearest neighbours on the axes, at distance lattice_spacing * sqrt(2).
    neighbours += [(axial_spacing, 0, 0), (-axial_spacing, 0, 0)]
    neighbours += [(0, axial_spacing, 0), (0, -axial_spacing, 0)]
    neighbours += [(0, 0, axial_spacing), (0, 0, -axial_spacing)]

    flower = Sphere(sphere_radius)
    for x, y, z in neighbours:
        flower += Pos(x, y, z) * Sphere(sphere_radius)

    show(flower)

except BaseException as e:
    err = traceback.format_exc()
    subprocess.run(["notify-send", "-r", "12345", "-u", "critical", "-t", "10000", "build123d Error", str(e)])
