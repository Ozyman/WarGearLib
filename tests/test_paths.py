"""wargearlib.paths: where the board scripts find their data (#10)."""

import pathlib
import re

import pytest

import wargearlib
from wargearlib import paths
from wargearlib.paths import data_path

REPO = pathlib.Path(__file__).resolve().parent.parent


def test_defaults_to_resources(monkeypatch):
    monkeypatch.delenv(paths.ENV_VAR, raising=False)
    assert paths.data_dir() == REPO / "resources"
    assert pathlib.Path(data_path("Maze/Random Mazes.xml")).is_file()


def test_env_var_overrides_default(monkeypatch, tmp_path):
    monkeypatch.setenv(paths.ENV_VAR, str(tmp_path))
    assert paths.data_dir() == tmp_path
    assert data_path("Maze/x.xml") == str(tmp_path / "Maze" / "x.xml")


def test_joined_as_text(monkeypatch, tmp_path):
    """Scripts extend the result with +, and some pass a folder with a trailing /."""
    monkeypatch.setenv(paths.ENV_VAR, str(tmp_path))
    assert data_path("Maze/RandomMaze") + "-Board.png" == str(tmp_path / "Maze" / "RandomMaze-Board.png")
    assert data_path("Knights Tour/").endswith("Knights Tour/")


def test_missing_folder_says_how_to_fix(monkeypatch, tmp_path):
    monkeypatch.setenv(paths.ENV_VAR, str(tmp_path / "nowhere"))
    with pytest.raises(FileNotFoundError, match="WARGEAR_DATA_DIR"):
        data_path("Maze/x.xml")


# One machine's folders: the NAS share (DISKSTATION, or its old name BHO) or a Windows user folder,
# with / or \ separators, single or doubled.
HARD_CODED_ROOT = re.compile(r"DISKSTATION|[/\\]{2}BHO[/\\]|[A-Za-z]:(/|\\{1,2})Users(/|\\{1,2})", re.IGNORECASE)


@pytest.mark.parametrize("line", [
    "load('//DISKSTATION/data/wargear development/Maze/x.xml')",
    r"# \\DISKSTATION\data\wargear development\test",
    "save('//BHO/data/wargear development/qbert/qbertOut.xml')",
    r'image_path=r"C:\Users\me\Desktop\wargear development\map.png"',
    'image_path="C:\\\\Users\\\\me\\\\map.png"',
    "image_path='C:/Users/me/map.png'",
])
def test_hard_coded_root_pattern(line):
    """The check below has to recognize every form these paths took."""
    assert HARD_CODED_ROOT.search(line)


def test_no_hard_coded_data_roots():
    """#10: nothing should point at one machine's folders again."""
    offenders = [
        f"{path.relative_to(REPO)}:{number}"
        for path in pathlib.Path(wargearlib.__file__).parent.rglob("*.py")
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if HARD_CODED_ROOT.search(line)
    ]
    assert offenders == []
