# WarGearLib

[![Tests](https://github.com/Ozyman/WarGearLib/actions/workflows/tests.yml/badge.svg)](https://github.com/Ozyman/WarGearLib/actions/workflows/tests.yml)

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

### Data folder

The board scripts read and write files in a "wargear development" folder, through `data_path()`:

```python
from wargearlib.paths import data_path

board.load_map_from_file(data_path("Maze/Random Mazes.xml"))
```

By default that folder is this repository's `resources/`, so scripts run from a clone with no setup. To use another copy, such as a network share, set `WARGEAR_DATA_DIR`:

```bash
export WARGEAR_DATA_DIR="/Volumes/data/wargear development"
```

On Windows (PowerShell): `$env:WARGEAR_DATA_DIR = "\\server\share\wargear development"`.

Scripts save their output next to their input, so a run shows up in `git status` as new or changed files under `resources/`.

## Tests

```bash
pip install -e ".[dev]"   # add ,imaging to also test the image tools: ".[dev,imaging]"
pytest
```

The tests use a small sample board, `tests/fixtures/sample_board.xml`. Image-tool and network-statistics tests are skipped when the `imaging` extra (which brings numpy and scipy) isn't installed.

GitHub Actions runs the suite on every pull request and every push to `main` (`.github/workflows/tests.yml`): Python 3.12, 3.13 and 3.14 with the `imaging` extra, and 3.15 without it.

`tests/test_known_bugs.py` describes open bugs as the behavior we want, each marked `xfail` with its issue number. They count as expected failures, so the suite passes. When a fix makes one pass, pytest fails the run with `XPASS(strict)`: delete that test's `@pytest.mark.xfail` line as part of the fix.
