"""Core WGMap behavior on the sample board (see tests/fixtures/sample_board.xml)."""

from conftest import (
    CENTER, EAST, ISLAND, NORTH, SAMPLE_BOARD, SOUTH, WEST,
    border_pairs, continents, rules, territory_names,
)
from wargearlib import WGMap


# --- Loading and saving ---------------------------------------------------------

def test_load_from_file(board):
    assert board.DOM.getElementsByTagName("board")[0].getAttribute("boardname") == "Test Board"
    assert territory_names(board) == ["Center", "East", "Island", "North", "South", "West"]
    assert len(border_pairs(board)) == 7
    assert continents(board) == {"Top": ("2", "1,2"), "Bottom": ("3", "3,4")}


def test_load_from_string_matches_file(board):
    m = WGMap()
    m.load_map_from_XML_string(SAMPLE_BOARD.read_text())
    assert territory_names(m) == territory_names(board)
    assert border_pairs(m) == border_pairs(board)
    assert continents(m) == continents(board)


def test_save_and_reload_round_trip(board, tmp_path):
    out = tmp_path / "out.xml"
    board.save_map_to_file(str(out), print_stats=False)
    reloaded = WGMap()
    reloaded.load_map_from_file(str(out))
    assert territory_names(reloaded) == territory_names(board)
    assert border_pairs(reloaded) == border_pairs(board)
    assert continents(reloaded) == continents(board)
    assert rules(reloaded).attributes.items() == rules(board).attributes.items()


def test_save_after_edits_round_trips(board, tmp_path):
    new_id = board.addTerritory("Volcano", 50, 60)
    board.addBorder(new_id, CENTER)
    board.addContinent("Hot", {new_id, CENTER}, bonus=4)
    out = tmp_path / "edited.xml"
    board.save_map_to_file(str(out), print_stats=False)
    reloaded = WGMap()
    reloaded.load_map_from_file(str(out))
    assert "Volcano" in territory_names(reloaded)
    assert reloaded.doTheyBorder(new_id, CENTER)
    assert "Hot" in continents(reloaded)


# --- Looking things up ------------------------------------------------------------

def test_get_territory_element_by_id_and_name(board):
    assert board.getTerritoryElement(SOUTH).getAttribute("name") == "South"
    assert board.getTerritoryElement("3").getAttribute("name") == "South"
    assert board.getTerritoryElement("South").getAttribute("tid") == "3"
    assert board.getTerritoryElement("Atlantis") is None


def test_territory_names_from_ids(board):
    assert board.get_territory_name_from_ID(WEST) == "West"
    assert board.getTerritoryNameFromIDs([NORTH, EAST]) == ["North", "East"]
    assert board.getTerritoryNameFromIDs(WEST) == "West"


def test_territory_id_from_name_first_territory(board):
    # Only the first territory works today; see test_known_bugs for the rest (#30).
    assert board.getTerritoryIDFromName("North") == NORTH


def test_territory_ids_from_name_regex(board):
    assert board.getTerritoryIDsFromNameRegex("^(North|South)$") == {NORTH, SOUTH}
    assert board.getTerritoryIDsFromNameRegex("nothing matches") == set()


# --- Neighbors and borders --------------------------------------------------------

def test_neighbors(board):
    assert board.getNeighborIDsFromID(CENTER) == {NORTH, EAST, SOUTH, WEST}
    assert board.getNeighborIDsFromID(NORTH) == {EAST, CENTER}
    # "either" direction counts the one-way West -> South border from both ends.
    assert board.getNeighborIDsFromID(WEST) == {SOUTH, CENTER}
    assert board.getNeighborIDsFromID(SOUTH) == {WEST, CENTER}


def test_view_only_borders_excluded_by_default(board):
    assert board.getNeighborIDsFromID(ISLAND) == set()
    assert board.getNeighborIDsFromID(ISLAND, borderTypesAllowed=["Default", "View Only"]) == {NORTH}


def test_neighbor_name_regex(board):
    assert board.getNeighborIDsFromID(CENTER, neighborRegex="^(North|East)$") == {NORTH, EAST}


def test_do_they_border(board):
    assert board.doTheyBorder(NORTH, EAST) and board.doTheyBorder(EAST, NORTH)  # two-way
    assert board.doTheyBorder(WEST, SOUTH)                                       # one-way, forward
    assert not board.doTheyBorder(SOUTH, WEST)                                   # one-way, backward
    assert not board.doTheyBorder(NORTH, SOUTH)


def test_border_count(board):
    assert board.getBorderCount(CENTER) == 4
    assert board.getBorderCount(NORTH) == 3  # East, Center, and the view-only Island border


def test_add_border_by_id(board):
    assert not board.doTheyBorder(NORTH, SOUTH)
    board.addBorder(NORTH, SOUTH, direction="One-way", borderType="Attack Only")
    assert board.doTheyBorder(NORTH, SOUTH)
    assert (NORTH, SOUTH, "One-way", "Attack Only") in border_pairs(board)


def test_add_border_rejects_duplicates_and_self_borders(board):
    before = border_pairs(board)
    assert board.addBorder(NORTH, EAST) is False
    assert board.addBorder(EAST, NORTH) is False  # same two-way border, other way round
    assert board.addBorder(NORTH, NORTH) is False
    assert border_pairs(board) == before


def test_delete_border(board):
    board.deleteBorder(EAST, NORTH)  # either order works
    assert not board.doTheyBorder(NORTH, EAST)
    assert len(border_pairs(board)) == 6


# --- Territories --------------------------------------------------------------------

def test_add_territory_gets_next_id(board):
    new_id = board.addTerritory("Volcano", 50, 60, maxUnits=10, scenario_units="2")
    assert new_id == 7
    t = board.getTerritoryElement(new_id)
    assert (t.getAttribute("name"), t.getAttribute("xpos"), t.getAttribute("ypos")) == ("Volcano", "50", "60")
    assert t.getAttribute("max_units") == "10"
    assert t.getAttribute("scenario_units") == "2"


def test_add_territory_to_empty_board(empty_board):
    assert empty_board.addTerritory("First", 1, 2) == 0
    assert empty_board.addTerritory("Second", 3, 4) == 1


def test_delete_territory_removes_borders_and_continent_membership(board):
    assert board.deleteTerritory(NORTH) is True
    assert "North" not in territory_names(board)
    assert all(NORTH not in (f, t) for f, t, _, _ in border_pairs(board))
    assert continents(board)["Top"] == ("2", "2")


def test_delete_territory_by_name(board):
    assert board.deleteTerritory("Island") is True
    assert "Island" not in territory_names(board)
    assert board.deleteTerritory("Atlantis") is False


def test_deleting_last_member_removes_continent(board):
    board.deleteTerritory(NORTH)
    board.deleteTerritory(EAST)
    assert "Top" not in continents(board)
    assert "Bottom" in continents(board)


# --- Continents ---------------------------------------------------------------------

def test_add_continent_from_set_and_string(board):
    board.addContinent("Middle", {CENTER}, bonus=1)
    board.addContinent("Corners", "1,3", bonus=5, factory=CENTER, factoryType="AutoCapture")
    c = continents(board)
    assert c["Middle"] == ("1", "5")
    assert c["Corners"] == ("5", "1,3")
    corners = [e for e in board.getAllContinentElements() if e.getAttribute("name") == "Corners"][0]
    assert corners.getAttribute("factory") == "5"
    assert corners.getAttribute("factory_type") == "AutoCapture"


def test_continent_lookups(board):
    assert board.getContinentMembersFromName("Bottom") == "3,4"
    assert board.getContinentMembersFromName("Nowhere") is None
    assert {c.getAttribute("name") for c in board.getContinentsWithTerritory(SOUTH)} == {"Bottom"}
    assert board.getContinentsWithTerritory(CENTER) == set()


def test_delete_continent(board):
    board.deleteContinent("Top")
    assert list(continents(board)) == ["Bottom"]


# --- Rules and settings -------------------------------------------------------------

def test_rule_setters(board):
    board.setBoardName("Renamed")
    board.setNumAttacks(3)
    board.setNumFortifies("Unlimited")
    board.setFortifyType("bordered")
    board.setMaxCards(7)
    board.setReturnToAttack("On")
    assert board.DOM.getElementsByTagName("board")[0].getAttribute("boardname") == "Renamed"
    r = rules(board)
    assert [r.getAttribute(a) for a in ("num_attacks", "num_fortifies", "fortify_type", "card_max_accrual", "return_to_attack")] == \
        ["3", "Unlimited", "bordered", "7", "On"]


def test_set_seat_bonuses(board):
    board.setSeatBonuses([5, 6])  # fewer bonuses than seats: seat 3 is left alone
    bonuses = {c.getAttribute("seat"): c.getAttribute("starting_bonus") for c in board.DOM.getElementsByTagName("color")}
    assert bonuses == {"1": "5", "2": "6", "3": "0"}


# --- Whole-board analysis -----------------------------------------------------------

def test_reachability(board):
    # Island only has a view-only border, so it can't be reached.
    assert board.checkOneTerritoryCanReachAll() is False
    board.deleteTerritory(ISLAND)
    assert board.checkOneTerritoryCanReachAll() is True



def test_territories_within_n_borders(board):
    """Replaces the broken getTerritoryIDsByDistance (#16), so it gets its own test."""
    assert board.getAllTerritoriesWithinNBorders(CENTER, 0) == {CENTER}
    assert board.getAllTerritoriesWithinNBorders(CENTER, 1) == {NORTH, EAST, SOUTH, WEST, CENTER}
    assert board.getAllTerritoriesWithinNBorders(NORTH, 1) == {NORTH, EAST, CENTER}
    assert board.getAllTerritoriesWithinNBorders(NORTH, 2) == {NORTH, EAST, SOUTH, WEST, CENTER}
    assert board.getAllTerritoriesWithinNBorders(ISLAND, 3) == {ISLAND}  # its only border is View Only
    assert not hasattr(board, "getTerritoryIDsByDistance")

def test_bonus_totals(board):
    assert board.calculateTotalContinentBonus() == 5
    assert board.calculateTotalTerritoryBonus() == 2  # 6 territories / bonus_per_x_territories=3
    assert board.calculateTotalBoardBonus() == 7


def test_print_statistics_runs(board, capsys):
    board.printStatistics()
    out = capsys.readouterr().out
    assert "Test Board" in out
    assert "# of Territories: 6" in out
