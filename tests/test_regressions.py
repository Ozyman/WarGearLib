"""Tests for bugs that have been fixed, so they stay fixed."""

import inspect
import re

import wargearlib.general
from conftest import CENTER, ISLAND, rules
from wargearlib import WGMap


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


def test_reachability_from_int_and_str_id(board):
    """#34: checkOneTerritoryCanReachAll crashed on int IDs and split string IDs into characters."""
    assert board.checkOneTerritoryCanReachAll(ISLAND) is False
    assert board.checkOneTerritoryCanReachAll(CENTER) is False
    board.deleteTerritory(ISLAND)
    assert board.checkOneTerritoryCanReachAll(CENTER) is True
    assert board.checkOneTerritoryCanReachAll(str(CENTER)) is True


def test_connect_two_groups_accepts_int_id(grid):
    """#34: SquareGridWGMap.connectTwoGroups had the same set(territoryID) bug."""
    first_id = int(next(grid.getAllTerritoryElements()).getAttribute("tid"))
    assert grid.checkOneTerritoryCanReachAll(first_id) is False
    assert grid.connectTwoGroups(first_id) is False
    grid.connectSeperateGroups(first_id)
    assert grid.checkOneTerritoryCanReachAll(first_id) is True
