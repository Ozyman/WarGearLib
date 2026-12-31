"""Tests for bugs that have been fixed, so they stay fixed."""

import inspect
import re

import pytest

import wargearlib.general
from conftest import CENTER, EAST, NORTH, SOUTH, continents, rules
from wargearlib import WGMap
from wargearlib.general import territoryIDOrNone


def test_neighbor_lookup_is_quiet_unless_debug(board, capsys):
    """#6: getNeighborsFromID printed several lines per border on every call."""
    board.getNeighborIDsFromID(CENTER)
    assert capsys.readouterr().out == ""

    board.debug = True
    board.getNeighborIDsFromID(CENTER)
    assert capsys.readouterr().out.count("adding") == 4


def test_set_elimination_bonus_defined_once(board):
    """#7: setEliminationBonus was defined twice."""
    assert inspect.getsource(wargearlib.general).count("def setEliminationBonus") == 1
    board.setEliminationBonus(7.0)
    assert rules(board).getAttribute("elimination_bonus") == "7"


def test_set_card_bonuses_writes_card_reset(board):
    """#8: setCardBonuses wrote a stray 'card-reset' attribute instead of 'card_reset'."""
    board.setCardBonuses(card_start=6, card_increment=3, card_reset=10)
    r = rules(board)
    assert (r.getAttribute("card_start"), r.getAttribute("card_increment"), r.getAttribute("card_reset")) == ("6", "3", "10")
    assert not r.hasAttribute("card-reset")


def test_set_card_bonuses_keeps_card_reset_when_not_given(board):
    """#8: leaving card_reset out keeps the board's value (36 on the sample board)."""
    board.setCardBonuses(card_start=6, card_increment=3)
    assert rules(board).getAttribute("card_reset") == "36"


def test_seat_balance_labels_each_player(capsys):
    """#9: later rounds labeled every line with the last player."""
    WGMap.calculateSeatBonusBalance(60, [3, 4, 5])
    lines = capsys.readouterr().out.splitlines()
    start = max(i for i, line in enumerate(lines) if line.startswith("For 3 players"))
    labels = [int(re.match(r"Player (\d+)", line).group(1)) for line in lines[start:] if line.startswith("Player")]
    assert labels[3:9] == [0, 1, 2, 0, 1, 2]


def test_territory_id_from_any_name(board):
    """#30: getTerritoryIDFromName gave up after checking the first territory."""
    assert board.getTerritoryIDFromName("North") == NORTH
    assert board.getTerritoryIDFromName("South") == SOUTH
    assert board.getTerritoryIDFromName("Nowhere") is None


def test_add_border_by_name(board):
    """#30: addBorder by name relies on getTerritoryIDFromName."""
    board.addBorder("South", "North")
    assert board.doTheyBorder(SOUTH, NORTH)


def test_add_fixed_bonus_continents_with_base_set(board):
    """#30: addFixedBonusContinents did nothing when baseIDSet was passed."""
    before = continents(board)
    board.addFixedBonusContinents(baseIDSet={CENTER}, targetIDSet={NORTH, EAST}, factoryType="Universal")
    added = set(continents(board)) - set(before)
    assert added == {f"FB-{CENTER}-{NORTH}", f"FB-{CENTER}-{EAST}"}


@pytest.mark.parametrize("identifier, expected", [
    (5, 5), ("5", 5), ("12", 12),
    ("1_0", None), ("0_0", None), ("North", None), ("", None), (" 5", None), (None, None),
])
def test_territory_id_or_none(identifier, expected):
    """#31: int() accepts "1_0" (PEP 515), so grid names were read as IDs."""
    assert territoryIDOrNone(identifier) == expected


def test_grid_lookup_by_name(grid):
    """#31: "1_1" was looked up as territory ID 11."""
    assert grid.getTerritoryElement("1_1").getAttribute("name") == "1_1"


def test_grid_block_continents(grid):
    """#31: createBlockContinents looks territories up by grid name."""
    grid.createBlockContinents(2)
    assert len(continents(grid)) == 4  # one per 2x2 block in a 3x3 grid


def test_grid_delete_territory_by_name(grid):
    """#31: deleteTerritory("0_0") deleted territory ID 0 instead."""
    grid.deleteTerritory("0_0")
    names = {t.getAttribute("name") for t in grid.getAllTerritoryElements()}
    assert "0_0" not in names and len(names) == 8


def test_grid_add_border_by_name(grid):
    """#31: addBorder("0_0", "2_2") added a border between IDs 0 and 22."""
    grid.addBorder("0_0", "2_2")
    assert grid.doTheyBorder(grid.getTerritoryIDFromName("0_0"), grid.getTerritoryIDFromName("2_2"))
