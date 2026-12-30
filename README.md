# WarGearLib

Python tools for creating, loading, editing and saving [WarGear](https://www.wargear.net) boards: the board XML, and the images that go with it.

## Requirements

Python 3.12 or newer.

## Install

From the repository root, ideally in a virtual environment:

```bash
pip install -e .            # core: board XML editing (Pillow, networkx)
pip install -e ".[imaging]" # also the image-to-XML tools (numpy, OpenCV, scipy, scikit-image, matplotlib)
```

`-e` installs in editable mode, so changes to the code take effect without reinstalling.

## Layout

| Module | What it is |
|---|---|
| `wargearlib.general` | `WGMap` (load, edit, save, analyze a board) and `SquareGridWGMap` |
| `wargearlib.maps.*` | Generators for specific boards: `knight`, `maze`, `lego`, `mule`, `tech`, `fsm`, `fsm_complex`, `upside_down` |
| `wargearlib.imaging.*` | Building territories and borders from board images |

## Usage

```python
from wargearlib import WGMap

board = WGMap()
board.load_map_from_file("My Board.xml")
board.addBorder("Territory A", "Territory B")
board.save_map_to_file("My Board-out.xml")
```

Board scripts run as modules:

```bash
python -m wargearlib.maps.maze
```
