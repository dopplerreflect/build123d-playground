from build123d import *

class LegoBlock(BasePartObject):
    """A Lego block, such as a 2x4 brick or a 1x8 plate"""

    unit_size, plate_height = 8, 3.2
    wall_thickness = 1.2
    stud_diameter, stud_height = 4.8, 1.8
    tube_outer_diameter, tube_inner_diameter = 6.5, 4.8
    post_diameter = 3.2
    ridge_width, ridge_depth = 0.6, 0.3

    def __init__(
        self,
        studs_wide: int,
        studs_long: int,
        plates: int = 3,
        rotation: RotationLike = (0, 0, 0),
        align: Align | tuple[Align, Align, Align] | None = None,
        mode: Mode = Mode.ADD,
    ):
        if not 1 <= studs_wide <= studs_long:
            raise ValueError("Give the smaller number of studs first, as in 2x4")

        block_length = self.unit_size * studs_long
        block_width = self.unit_size * studs_wide
        base_height = self.plate_height * plates

        plan = Rectangle(block_length, block_width)
        plan -= offset(plan, amount=-self.wall_thickness)
        plan += GridLocations(0, self.unit_size, 1, studs_wide) * Rectangle(
            block_length, self.ridge_width
        )
        plan += GridLocations(self.unit_size, 0, studs_long, 1) * Rectangle(
            self.ridge_width, block_width
        )
        plan -= Rectangle(
            block_length - 2 * (self.wall_thickness + self.ridge_depth),
            block_width - 2 * (self.wall_thickness + self.ridge_depth),
        )
        if studs_wide > 1:
            tubes = GridLocations(
                self.unit_size, self.unit_size, studs_long - 1, studs_wide - 1
            )
            plan += tubes * Circle(self.tube_outer_diameter / 2)
            plan -= tubes * Circle(self.tube_inner_diameter / 2)
        elif studs_long > 1:
            posts = GridLocations(self.unit_size, 0, studs_long - 1, 1)
            plan += posts * Circle(self.post_diameter / 2)
        brick = extrude(plan, amount=base_height - self.wall_thickness)
        lid = Plane.XY.offset(base_height - self.wall_thickness) * Rectangle(
            block_length, block_width
        )
        brick += extrude(lid, amount=self.wall_thickness)
        top = brick.faces().sort_by(Axis.Z)[-1]
        studs = Sketch(
            Plane(top)
            * GridLocations(self.unit_size, self.unit_size, studs_long, studs_wide)
            * Circle(self.stud_diameter / 2)
        )
        brick += extrude(studs, amount=self.stud_height)

        super().__init__(part=brick, rotation=rotation, align=align, mode=mode)
        self.studs_wide, self.studs_long, self.plates = studs_wide, studs_long, plates
        self.base_height = base_height
        kind = "plate" if plates == 1 else "brick"
        self.label = f"Lego {kind} {studs_wide}x{studs_long}"

