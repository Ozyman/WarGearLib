"""Where the board scripts find their data: the "wargear development" folder.

Set WARGEAR_DATA_DIR to that folder (for example a NAS share, or a local copy).
If it isn't set, the repository's resources/ folder is used, which works when
running from a clone of the repository.
"""

import os
from pathlib import Path

ENV_VAR = "WARGEAR_DATA_DIR"
DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "resources"


def data_dir():
    """Return the data folder: $WARGEAR_DATA_DIR if set, otherwise the repository's resources/."""
    configured = os.environ.get(ENV_VAR)
    folder = Path(configured).expanduser() if configured else DEFAULT_DATA_DIR
    if not folder.is_dir():
        where = f"{ENV_VAR} is set to {configured!r}" if configured else f"{ENV_VAR} isn't set"
        raise FileNotFoundError(
            f"WarGear data folder not found: {folder} ({where}). "
            f"Set {ENV_VAR} to your 'wargear development' folder."
        )
    return folder


def data_path(relative_path=""):
    """
    Return a path inside the data folder, as a str.

    relative_path uses "/" separators, e.g. data_path("Maze/Random Mazes.xml"). It is joined as
    text, so a trailing "/" is kept and the result can be extended with "+", as the scripts do:
    data_path("Maze/RandomMaze") + "-Board.png".
    """
    return os.path.join(str(data_dir()), relative_path)
