"""Open bugs, written as the behavior we want.

Each test is marked xfail (expected to fail) and strict, so:
- while the bug exists, the test "xfails" and the suite still passes;
- once the bug is fixed, the test passes, pytest reports it as XPASS(strict)
  and fails the run as a reminder to delete the marker.
"""

import pytest

from conftest import CENTER, EAST, ISLAND, NORTH, SAMPLE_BOARD, SOUTH, WEST, continents
from wargearlib import WGMap
from wargearlib.general import createNetworkStatistics


@pytest.mark.xfail(strict=True, reason="#30: getTerritoryIDFromName only checks the first territory")
def test_territory_id_from_any_name(board):
    assert board.getTerritoryIDFromName("South") == SOUTH


@pytest.mark.xfail(strict=True, reason="#30: addBorder by name relies on getTerritoryIDFromName")
def test_add_border_by_name(board):
    board.addBorder("South", "North")
    assert board.doTheyBorder(SOUTH, NORTH)


@pytest.mark.xfail(strict=True, reason="#30: addFixedBonusContinents does nothing when baseIDSet is passed")
def test_add_fixed_bonus_continents_with_base_set(board):
    before = len(continents(board))
    board.addFixedBonusContinents(baseIDSet={CENTER}, targetIDSet={NORTH, EAST}, factoryType="Universal")
    assert len(continents(board)) > before


@pytest.mark.xfail(strict=True, reason='#31: "1_1" is parsed as the ID 11 (int() accepts underscores)')
def test_grid_lookup_by_name(grid):
    assert grid.getTerritoryElement("1_1").getAttribute("name") == "1_1"


@pytest.mark.xfail(strict=True, reason='#31: grid names like "1_0" are parsed as IDs')
def test_grid_block_continents(grid):
    grid.createBlockContinents(2)
    assert len(continents(grid)) == 4  # one per 2x2 block in a 3x3 grid


@pytest.mark.xfail(strict=True, reason="#32: tfdefendmod is never written")
def test_add_border_writes_tfdefendmod(board):
    board.addBorder(NORTH, SOUTH, tfdefendmod="3")
    border = [b for b in board.getAllBorderElements()
              if (b.getAttribute("fromid"), b.getAttribute("toid")) == (str(NORTH), str(SOUTH))][0]
    assert border.getAttribute("tfdefendmod") == "3"


@pytest.mark.xfail(strict=True, reason="#33: createBoard needs an existing document")
def test_create_board_from_scratch():
    m = WGMap()
    m.createBoard("New Board")
    assert m.DOM.getElementsByTagName("board")[0].getAttribute("boardname") == "New Board"


@pytest.mark.xfail(strict=True, reason="#34: checkOneTerritoryCanReachAll(int) raises TypeError")
def test_reachability_from_int_id(board):
    board.deleteTerritory(ISLAND)
    assert board.checkOneTerritoryCanReachAll(CENTER) is True


@pytest.mark.xfail(strict=True, reason="#16: getTerritoryIDsByDistance passes self twice")
def test_territory_ids_by_distance(board):
    assert {NORTH, EAST, SOUTH, WEST} <= board.getTerritoryIDsByDistance(CENTER, 1)


@pytest.mark.xfail(strict=True, reason="#22: nx.communicability_centrality was removed from networkx")
def test_network_statistics_run(tmp_path):
    # Use a connected copy of the sample board: some metrics need a connected graph.
    m = WGMap()
    m.load_map_from_file(str(SAMPLE_BOARD))
    m.deleteTerritory(ISLAND)
    xml = tmp_path / "connected.xml"
    m.save_map_to_file(str(xml), print_stats=False)
    # No board image exists, so each metric is printed instead of drawn.
    createNetworkStatistics(str(xml), str(tmp_path / "missing.png"))
