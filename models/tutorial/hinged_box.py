import subprocess
import traceback
import copy
import numpy as np
from pathlib import Path
from build123d import *
from ocp_viewer import *
from bd_materials import finishes, metals, wood


class HingeLeaf(BasePartObject):
    """One leaf of a butt hinge, rolled from sheet metal"""

    def __init__(
        self,
        width: float,
        length: float,
        thickness: float,
        pin_diameter: float,
        outer: bool = True,
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
    ):
        screw_inset, screw_spacing = 0.6 * width, length / 3
        notch_count, notch_length = (2, length / 4) if outer else (3, length / 6)

        with BuildPart() as leaf:
            with BuildSheet(
                thickness=thickness, sheet_surface=SheetSurface.OUTSIDE
            ) as sheet:
                with BuildSketch() as blank:
                    Rectangle(width, length, align=(Align.MIN, Align.CENTER))
                    with GridLocations(0, 5 * length / 12, 1, notch_count):
                        Rectangle(5 * thickness, notch_length, mode=Mode.SUBTRACT)
                hem(
                    sheet.rims().group_by(Axis.X)[0],
                    HemType.ROLLED,
                    radius=pin_diameter / 2,
                )
                bends = sheet.bends().sort_by(Axis.Y)
                bend_axis = bends[0 if outer else -1].axis_of_rotation
                assert bend_axis is not None
                pin_axis = bends[-1].axis_of_rotation
                assert pin_axis is not None
            thicken()

            with Locations((screw_inset, 0, thickness)):
                with GridLocations(0, screw_spacing, 1, 3):
                    CounterSinkHole(radius=3, counter_sink_radius=5)
                    CylindricalJoint("hole", linear_range=(0, 20))

            RigidJoint("mount", joint_location=Location((screw_inset, 0, 0)))

            if outer:
                RevoluteJoint(
                    "hinge", axis=bend_axis.reverse(), angular_range=(90, 360)
                )
                RigidJoint("pin", joint_location=pin_axis.location)
            else:
                RigidJoint("hinge", joint_location=bend_axis.location)

        super().__init__(part=leaf.part, rotation=rotation, align=align, mode=mode)
        self.barrel_radius = pin_diameter / 2 + thickness
        self.screw_inset, self.screw_spacing = screw_inset, screw_spacing
        self.label = "outer leaf" if outer else "inner leaf"


try:
    leaf_width, leaf_length, leaf_thickness = 50, 120, 2
    pin_diameter = 5

    box_length, box_depth, box_height = 300, 300, 100
    wall_thickness, lid_thickness = 10, 10
    pilot_radius, pilot_depth = 3, 10

    box_leaf = HingeLeaf(leaf_width, leaf_length, leaf_thickness, pin_diameter)
    lid_leaf = HingeLeaf(leaf_width, leaf_length, leaf_thickness, pin_diameter, outer=False)
    lid_leaf.label = "lid_leaf"

    box = extrude(Rectangle(box_depth, box_length), amount=box_height)
    box = offset(box, amount=-wall_thickness, openings=box.faces().sort_by(Axis.Z)[-1])

    back = box.faces().sort_by(Axis.X)[0]
    rim = back.edges().sort_by(Axis.Z)[-1]
    pin_height = lid_thickness + box_leaf.barrel_radius
    hinge_plane = Plane(
        origin=(rim @ 0.5) + (0, 0, pin_height - box_leaf.screw_inset),
        x_dir=(0, 0, -1),
        z_dir=(-1, 0, 0),
    )
    box -= (
        hinge_plane
        * GridLocations(0, box_leaf.screw_spacing, 1, 3)
        * Hole(pilot_radius, pilot_depth)
    )
    box += hinge_plane * RigidJoint("hinge")


    lid = extrude(Rectangle(box_depth, box_length), amount=lid_thickness)

    top = lid.faces().sort_by(Axis.Z)[-1]
    back_edge = top.edges().sort_by(Axis.X)[0]
    hinge_plane = Plane(
        origin=(back_edge @ 0.5) + (lid_leaf.screw_inset - lid_leaf.barrel_radius, 0, 0),
        x_dir=(1, 0, 0),
        z_dir=(0, 0, 1),
    )
    lid -= (
        hinge_plane
        * GridLocations(0, lid_leaf.screw_spacing, 1, 3)
        * Hole(pilot_radius, pilot_depth)
    )
    lid += hinge_plane * RigidJoint("hinge")    

    pin = extrude(Circle(pin_diameter / 2), amount=leaf_length)
    pin += extrude(Circle(box_leaf.barrel_radius), amount=-pin_diameter / 2)
    pin += RigidJoint("head")
    pin.label = "pin"
    
    screw = import_step(Path(__file__).parent / "M6-1x12-countersunk-screw.step")

    RigidJoint("head", screw, Location((0, 0, 0)))

    box.material = wood.walnut()
    lid.material = wood.walnut()
    # hinged_box.material = metals.brass()
    
    brushed_brass = metals.brass(finish=finishes.brushed())
    box_leaf.material = brushed_brass
    lid_leaf.material = brushed_brass
    pin.material = brushed_brass
    screw.material = metals.tool_steel(finish=finishes.black_oxide())

    # offset() and the algebra operators are typed as unions that include Wire,
    # but both solids are Parts at runtime and only Parts carry joints
    assert isinstance(box, Part) and isinstance(lid, Part)

    box.joints["hinge"].attach(box_leaf.joints["mount"])
    box_leaf.joints["pin"].attach(pin.joints["head"])

    box.label, lid.label = "box", "lid"
    hinged_box = Compound(label="hinged box", children=[box, box_leaf, lid_leaf, lid, pin])
    
    for leaf in (box_leaf, lid_leaf):
        for hole in ("hole0", "hole1", "hole2"):
            new_screw = copy.copy(screw)
            new_screw.label = f"{leaf.label} screw"
            leaf.joints[hole].attach(new_screw.joints["head"], position=0, angle=90)
            new_screw.parent = hinged_box


    box_leaf.joints["hinge"].attach(lid_leaf.joints["hinge"], angle=90)
    lid_leaf.joints["mount"].attach(lid.joints["hinge"])
    lid_screws = hinged_box.children[-3:]
    for hole, lid_screw in zip(("hole0", "hole1", "hole2"), lid_screws):
        lid_leaf.joints[hole].attach(lid_screw.joints["head"], position=0, angle=0)


    show(hinged_box, reset_camera=Camera.RESET)


    # 1. Separate static parts from moving parts
    static_parts = [p for p in hinged_box.children if not p.label.startswith(("inner leaf", "lid"))]
    moving_parts = [p for p in hinged_box.children if p.label.startswith(("inner leaf", "lid"))]

    # 2. Find the hinge pivot location (world coordinates of the hinge joint)
    hinge_loc = box_leaf.joints["hinge"].location

    # 3. Shift moving parts so the hinge axis sits at their local origin (0, 0, 0),
    #    then wrap them in a Compound placed back at hinge_loc
    centered_moving_parts = [hinge_loc.inverse() * p for p in moving_parts]
    lid_assembly = Compound(label="lid_assembly", children=centered_moving_parts)
    lid_assembly.location = hinge_loc

    # 4. Combine into the final top-level assembly and display
    anim_assembly = Compound(label="hinged_box", children=static_parts + [lid_assembly])
    show(anim_assembly)

    # 5. Animate rotation around the hinge's local Z-axis
    #    (0 deg = closed at 90 deg joint angle; -110 deg = open to 200 deg joint angle)
    times = np.linspace(0, 4, 81)
    angles = np.concatenate([
        np.linspace(0, 180, 41),   # Open lid
        np.linspace(180, 0, 40)    # Close lid
    ])

    anim = Animation(anim_assembly)
    anim.add_track("/hinged_box/lid_assembly", "rz", times, angles)
    anim.animate(1)

except BaseException as e:
    err = traceback.format_exc()
    traceback.print_exc()
    subprocess.run(["notify-send", "-r", "12345", "-u", "critical", "-t", "10000", "build123d Error", str(e)])
