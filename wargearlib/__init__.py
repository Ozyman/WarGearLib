"""Create, load, edit and save WarGear boards (XML and images).

The core classes live in :mod:`wargearlib.general`; board-specific generators
are in :mod:`wargearlib.maps`, and tools that derive board XML from images are
in :mod:`wargearlib.imaging`.
"""

from wargearlib.general import HexGridWGMap, SquareGridWGMap, WGMap

__all__ = ["WGMap", "SquareGridWGMap", "HexGridWGMap"]
