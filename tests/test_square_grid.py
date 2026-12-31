"""SquareGridWGMap: grid naming, wrapping and territory creation."""

from conftest import territory_names


def test_create_territories(grid):
    assert territory_names(grid) == sorted(f"{r}_{c}" for r in range(3) for c in range(3))
    positions = {t.getAttribute("name"): (t.getAttribute("xpos"), t.getAttribute("ypos")) for t in grid.getAllTerritoryElements()}
    assert positions["0_0"] == ("10", "10")
    assert positions["2_1"] == ("30", "50")  # columns step x by 20, rows step y by 20


def test_names_and_coordinates(grid):
    assert grid.getTerritoryName(1, 2) == "1_2"
    t = [t for t in grid.getAllTerritoryElements() if t.getAttribute("name") == "2_0"][0]
    assert grid.getRC(t) == [2, 0]


def test_wrapping(grid):
    assert grid.wrapRC((-1, 3)) == (2, 0)
    assert grid.wrapRC((4, -2)) == (1, 1)
    assert grid.getTerritoryName(3, -1) == "0_2"


def test_no_wrapping(grid):
    grid.doWrap = False
    assert grid.wrapRC((-1, 3)) == (-1, 3)
    assert grid.getTerritoryName(3, -1) == "3_-1"


def test_in_borders(grid):
    assert grid.inBorders((0, 0)) and grid.inBorders((2, 2))
    assert not grid.inBorders((3, 0)) and not grid.inBorders((0, -1))


def test_ids_from_names_keeps_id_zero(grid):
    """#42: getTerritoryIDsFromNames turned ID 0 into None, because 0 == False."""
    first = grid.getTerritoryIDFromName("0_0")
    last = grid.getTerritoryIDFromName("2_2")
    assert first == 0
    assert grid.getTerritoryIDsFromNames(["0_0", "2_2", "nowhere"]) == [first, last, None]
