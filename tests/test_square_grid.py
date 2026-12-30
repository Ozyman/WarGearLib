"""SquareGridWGMap: grid naming, wrapping and territory creation."""

from conftest import continents, territory_names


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


# --- Name lookups (#31: int() accepts underscores, so "1_1" is not ID 11) ---------

def test_lookup_by_grid_name(grid):
    assert grid.getTerritoryElement("1_1").getAttribute("name") == "1_1"


def test_delete_territory_by_grid_name(grid):
    assert grid.deleteTerritory("1_1") is True
    assert "1_1" not in territory_names(grid)


def test_block_continents_from_grid_names(grid):
    grid.createBlockContinents(2)
    assert len(continents(grid)) == 4  # one per 2x2 block in a 3x3 grid
