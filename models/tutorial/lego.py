from build123d import *
from ocp_viewer import *
from models.tutorial.lego_block import LegoBlock

unit = LegoBlock.unit_size

base = LegoBlock(2, 6)
plate = Pos(unit, 0, base.base_height) * LegoBlock(2, 4, plates=1)
rail = Pos(unit, unit / 2, base.base_height + plate.base_height) * LegoBlock(1, 4)
stack = Compound(children=[base, plate, rail])

show(stack)
for block in stack.children:
    print(block.label)       
