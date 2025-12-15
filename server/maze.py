import random
from common.constants import MAZE_WIDTH, MAZE_HEIGHT
# True = wall, False = empty
MAZE = [
    # Row 0
    [True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True],
    # Row 1
    [True, False, False, False, False, False, False, False, False, False, False, False, False, True, False, False, False, False, False, False, False, False,  True, False, False,  False, False, False,  False, False, True],
    # Row 2
    [True, False, False, True, True, True, True, False, False, False, False, False, False, True, False, False, False, False, False, False, False, False, True, False, False, True, False, True, False, False, True],
    # Row 3 / 
    [True, False, False, True, False, False, True, True, True, True, True, True, False, True, False, True, False, False, False, True, True, True, True, False, False, True, False, True, True, True, True],
    # Row 4/
    [True, False, False, True, True, False, True, False, False, False, False, False, False, True, False, True, False, False, False, False, False, False, False, False, False, True, False, False, False, False, True],
    # Row 5/
    [True, False, False, False, True, False, False, False, False, False, False, False, False, False, False, True, False, False, False, False, True, True, True, True, True, True, True, True, False, False, True],
    # Row 6/
    [True, False, True, False, True, False, False, False, False, False, False, True, False, False, False, True, False, False, False, False, False, False, False, False, False, False, False, True, False, False, True],
    # Row 7/
    [True, False, True, False, True, True, True, True, True, True, False, True, False, False, True, True, True, True, True, False, True, False, False, True, False, False, False, True, True, False, True],
    # Row 8/
    [True, False, True, True, True, False, False, False, False, False, False, True, False, False, False, False, False, False, False, False, True, False, False, True, True, False, False, True, False, False, True],
    # Row 9/
    [True, False, False, False, True, False, True, True, False, True, True, True, True, True, False, True, True, True, False, False, True, False, False, False, False, False, False, True, False, False, True],
    # Row 10/
    [True, False, True, False, True, False, True, False, False, False, False, False, False, False, False, False, False, True, False, False, True, True, True, True, True, True, False, True, False, True, True],
    # Row 11/
    [True, False, True, False, True, False, True, False, False, False, False, False, False, True, True, False, False, True, False, False, False, False, False, False, False, False, False, False, False, False, True],
    # Row 12/
    [True, False, True, False, False, False, True, False, False, False, False, False, False, True, False, False, False, True, False, True, False, False, False, False, False, False, False, False, False, False, True],
    # Row 13/
    [True, False, True, True, True, False, True, False, False, False, True, False, False, True, False, False, False, True, False, True, False, False, False, True, True, True, True, True, True, False, True],
    # Row 14/
    [True, False, False, False, True, False, True, False, False, True, True, False, False, False, False, False, False, False, False, True, False, False, False, False, False, False, False, False, True, False, True],
     # Row 15/
    [True, False, True, False, True, False, False, False, False, False, False, False, False, False, False, False, False, True, False, True, False, True, True, True, False, False, True, False, True, False, True],
    # Row 16
    [True, True, True, False, True, False, True, True, True, True, True, True, True, True, True, True, True, True, False, True, False, True, False, False, False, False, True, False, True, False, True],
    # Row 17
    [True, False, False, False, True, False, False, False, False, False, False, False, False, False, False, False, False, False, False, False, False, True, False, False, True, False, True, False, False, False, True],
     # Row 18            
    [True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True, True],
]
# False


def is_wall(x: int, y: int) -> bool:
    if x < 0 or y < 0 or x >= MAZE_WIDTH or y >= MAZE_HEIGHT:
        return True
    
    return MAZE[y][x]


def random_empty_cell():
    while True:
        x = random.randint(1, MAZE_WIDTH - 2)
        y = random.randint(1, MAZE_HEIGHT - 2)

        if not is_wall(x, y):
            return x, y
