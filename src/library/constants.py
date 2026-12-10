# Shared constants: direction vectors, moduli and common regex patterns.
# Grid directions are (row, col) offsets, so North is -1 row and East is +1 column.
import re
from typing import Final

# The four orthogonal directions, clockwise from North.
Cardinals: Final = (
    (-1, 0),  # North
    (0, 1),  # East
    (1, 0),  # South
    (0, -1),  # West
)

# The four diagonal directions, clockwise from North East.
Ordinals: Final = (
    (-1, 1),  # North East
    (1, 1),  # South East
    (1, -1),  # South West
    (-1, -1),  # North West
)

# All eight directions, clockwise from North, alternating cardinal and ordinal.
Compass: Final = tuple(d for pair in zip(Cardinals, Ordinals) for d in pair)

# Letters and arrows commonly used in puzzle inputs, mapped to (row, col) steps.
DirectionNames: Final = {
    "N": (-1, 0),
    "E": (0, 1),
    "S": (1, 0),
    "W": (0, -1),
    "NE": (-1, 1),
    "SE": (1, 1),
    "SW": (1, -1),
    "NW": (-1, -1),
    "U": (-1, 0),
    "R": (0, 1),
    "D": (1, 0),
    "L": (0, -1),
    "^": (-1, 0),
    ">": (0, 1),
    "v": (1, 0),
    "<": (0, -1),
}

# Arrow character for each cardinal step, for drawing paths.
DirectionArrows: Final = dict(zip(Cardinals, "^>v<"))

# The reverse of every compass direction.
Opposites: Final = {d: (-d[0], -d[1]) for d in Compass}

# The six face-adjacent steps in 3D: -x, +x, -y, +y, -z, +z.
Directions3D: Final = (
    (-1, 0, 0),
    (1, 0, 0),
    (0, -1, 0),
    (0, 1, 0),
    (0, 0, -1),
    (0, 0, 1),
)

# Axial (q, r) neighbour steps on a hex grid with pointy-topped cells.
HexPointy: Final = {
    "E": (1, 0),
    "NE": (1, -1),
    "NW": (0, -1),
    "W": (-1, 0),
    "SW": (-1, 1),
    "SE": (0, 1),
}

# Axial (q, r) neighbour steps on a hex grid with flat-topped cells.
HexFlat: Final = {
    "N": (0, -1),
    "NE": (1, -1),
    "SE": (1, 0),
    "S": (0, 1),
    "SW": (-1, 1),
    "NW": (-1, 0),
}

# The eight L-shaped chess knight jumps.
KnightMoves: Final = (
    (-2, -1),
    (-2, 1),
    (-1, -2),
    (-1, 2),
    (1, -2),
    (1, 2),
    (2, -1),
    (2, 1),
)

# Common prime moduli for "answer modulo ..." puzzles; ModNtt also suits NTTs.
Mod: Final = 10**9 + 7
ModNtt: Final = 998244353

# Signed integers anywhere in a string.
IntPattern: Final = re.compile(r"-?\d+")

# Unsigned integers anywhere in a string.
UintPattern: Final = re.compile(r"\d+")

# Signed integers or decimals anywhere in a string.
FloatPattern: Final = re.compile(r"-?\d+(?:\.\d+)?")

Vowels: Final = frozenset("aeiou")
