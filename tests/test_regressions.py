"""Tests for bugs that have been fixed, so they stay fixed."""

import inspect
import re

import pytest

import wargearlib.general
from conftest import CENTER, EAST, EMPTY_BOARD_XML, ISLAND, NORTH, SAMPLE_BOARD, SOUTH, WEST, continents, rules
from wargearlib import WGMap
from wargearlib.general import SquareGridWGMap, createNetworkStatistics, territoryIDOrNone
from wargearlib.maps.fsm_complex import FSMWGMapComplex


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


@pytest.fixture
def grid4():
    """A 4x4 grid with no borders, so some territory IDs have two digits."""
    g = SquareGridWGMap()
    g.load_map_from_XML_string(EMPTY_BOARD_XML)
    g.rows = g.cols = 4
    g.createTerritories()
    return g


def test_reachability_from_int_id(board):
    """#34: checkOneTerritoryCanReachAll(int) raised TypeError."""
    assert board.checkOneTerritoryCanReachAll(CENTER) is False  # Island is only View Only
    board.deleteTerritory(ISLAND)
    assert board.checkOneTerritoryCanReachAll(CENTER) is True


def test_reachable_territory_ids(board):
    """#34: the search started from set(territoryID), which split "10" into {"1", "0"}."""
    connected = {NORTH, EAST, SOUTH, WEST, CENTER}
    assert board.getReachableTerritoryIDs(NORTH) == connected
    assert board.getReachableTerritoryIDs(str(NORTH)) == connected
    assert board.getReachableTerritoryIDs(ISLAND) == {ISLAND}


def test_reachable_from_two_digit_string_id(grid4):
    """#34: set("10") is {"1", "0"}, not territory 10."""
    assert grid4.getReachableTerritoryIDs("10") == {10}


def test_connect_groups_from_int_id(grid4):
    """#34: SquareGridWGMap.connectTwoGroups had the same set(territoryID) bug."""
    grid4.connectSeperateGroups(10)
    assert grid4.checkOneTerritoryCanReachAll(10) is True
    assert grid4.checkOneTerritoryCanReachAll() is True


def test_add_border_writes_all_modifiers(board):
    """#32: addBorder wrote ftdefendmod twice and never wrote tfdefendmod."""
    board.addBorder(NORTH, SOUTH, ftattackmod="1", ftdefendmod="2", tfattackmod="3", tfdefendmod="4")
    border = [b for b in board.getAllBorderElements()
              if (b.getAttribute("fromid"), b.getAttribute("toid")) == (str(NORTH), str(SOUTH))][0]
    mods = {a: border.getAttribute(a) for a in ("ftattackmod", "ftdefendmod", "tfattackmod", "tfdefendmod")}
    assert mods == {"ftattackmod": "1", "ftdefendmod": "2", "tfattackmod": "3", "tfdefendmod": "4"}


def test_create_board_from_scratch(tmp_path):
    """#33: createBoard on a new WGMap failed, because there was no document to add to."""
    m = WGMap()
    m.createBoard("New Board", max_players="4")
    board_element = m.DOM.getElementsByTagName("board")[0]
    assert board_element.getAttribute("boardname") == "New Board"
    assert board_element.getAttribute("max_players") == "4"
    sections = [e.tagName for e in m.DOM.documentElement.childNodes]
    assert sections == ["board", "territories", "continents", "borders", "rules"]

    # The new board works with the rest of the library, and survives a save and reload.
    a = m.addTerritory("A", 10, 10)
    b = m.addTerritory("B", 30, 10)
    m.addBorder(a, b)
    m.addContinent("Both", [a, b], bonus=2)
    m.setEliminationBonus(5)
    path = tmp_path / "new_board.xml"
    m.save_map_to_file(str(path), print_stats=False)

    loaded = WGMap()
    loaded.load_map_from_file(str(path))
    assert loaded.getTerritoryIDFromName("B") == b
    assert loaded.doTheyBorder(a, b)
    assert rules(loaded).getAttribute("elimination_bonus") == "5"


def test_create_board_replaces_loaded_board(board):
    """#33: createBoard starts a new document instead of adding a second root to a loaded one."""
    board.createBoard("Fresh")
    assert [e.getAttribute("boardname") for e in board.DOM.getElementsByTagName("board")] == ["Fresh"]
    assert list(board.getAllTerritoryElements()) == []


def test_network_statistics_run(tmp_path, capsys):
    """#22: nx.communicability_centrality (renamed subgraph_centrality in networkx 2.0) crashed the whole run."""
    # networkx needs numpy and scipy for several of these metrics (pagerank, current-flow closeness, ...).
    # They come with the "imaging" extra.
    pytest.importorskip("numpy")
    pytest.importorskip("scipy")
    # Use a connected copy of the sample board: some metrics need a connected graph.
    m = WGMap()
    m.load_map_from_file(str(SAMPLE_BOARD))
    m.deleteTerritory(ISLAND)
    xml = tmp_path / "connected.xml"
    m.save_map_to_file(str(xml), print_stats=False)
    # No board image exists, so each metric is printed instead of drawn.
    createNetworkStatistics(str(xml), str(tmp_path / "missing.png"))
    printed = [line.split(":")[0] for line in capsys.readouterr().out.splitlines() if ": " in line]
    assert "subgraph_centrality" in printed
    assert len(printed) == 15  # one line per metric


def _build_fsm_complex_board():
    """Minimal FSMWGMapComplex board with the 10x10 grid, PCs, and state bits."""
    m = FSMWGMapComplex()
    m.load_map_from_XML_string(EMPTY_BOARD_XML)
    m.addGrid()
    states = ["000", "001", "010", "011", "100", "101", "110", "111"]
    for player in (0, 1):
        for pc in range(8):
            m.addTerritory(f"{player}-pc-{pc}", 0, 0)
            for bit in range(3):
                m.addTerritory(m.getBitName(str(player), states[pc], bit), 0, 0)
    m.loadIDSets()
    return m


def test_fsm_complex_head_factories_all_states(capsys):
    """#21: FSMWGMapComplex.addHeadFactories placed wrong or missing heads for 2+ state bits."""
    m = _build_fsm_complex_board()
    real_add_continent = m.addContinent
    recorded = []

    def record_and_sample(name, memberIDs, bonus=1, factory=-1, factoryType="Standard"):
        members = frozenset(str(tid) for tid in memberIDs)
        recorded.append((name, members, bonus, str(factory), factoryType))
        if name.startswith("Right5,5_"):
            real_add_continent(name, memberIDs, bonus=bonus, factory=factory, factoryType=factoryType)

    m.addContinent = record_and_sample
    m.addHeadFactories()
    capsys.readouterr()  # discard WGMap.addContinentFromMemberIDSet debug prints

    # Sanity-check emitted factories and names across the whole 10x10 grid.
    assert len(recorded) > 0
    assert len({name for name, *_ in recorded}) == len(recorded)
    assert all(
        ftype == "AutoCapture" and bonus != 0 and factory != "None" and "None" not in members
        for _, members, bonus, factory, ftype in recorded
    )

    # Check the real XML continents written for cell (5, 5) moving Right -> target (6, 5),
    # across both players, all 8 PC states, and all 8 3-bit patterns (000..111).
    directions = ("Up", "Down", "Left", "Right")
    dir_by_tid = {
        str(m.getTerritoryIDFromName(f"grid-6-5-{d}")): d
        for d in directions
    }
    head_tid = str(m.getTerritoryIDFromName("grid-6-5-Right"))
    xml_factories = [
        (
            frozenset(c.getAttribute("members").split(",")),
            int(c.getAttribute("bonus")),
            c.getAttribute("factory"),
            c.getAttribute("factory_type"),
        )
        for c in m.getAllContinentElements()
    ]
    assert len(xml_factories) > 0
    assert all(ftype == "AutoCapture" and factory in dir_by_tid for _, _, factory, ftype in xml_factories)

    expected_directions = {
        0: ["Right", "Down", "Left", "Up", "Left", "Down", "Up", "Right"],
        1: ["Left", "Down", "Right", "Up", "Right", "Down", "Up", "Left"],
    }

    for player in (0, 1):
        for pc in range(8):
            pc_tid = str(m.PC[player][pc])
            bit_tids = [
                str(m.getTerritoryIDFromName(m.getBitName(str(player), m.states[pc], bit)))
                for bit in range(3)
            ]
            for bits in range(8):
                owned = {head_tid, pc_tid} | {
                    bit_tids[bit] for bit in range(3) if bits & (1 << bit)
                }
                additive = {d: 0 for d in directions}
                floored = {d: 0 for d in directions}
                for members, bonus, factory, _ in xml_factories:
                    if members <= owned:
                        direction = dir_by_tid[factory]
                        additive[direction] += bonus
                        floored[direction] = max(0, floored[direction] + bonus)

                want_dir = expected_directions[player][bits]
                assert want_dir == m.getPCDirection(player, bits)
                want_totals = {d: (1 if d == want_dir else 0) for d in directions}
                assert additive == want_totals, f"additive mismatch player={player} pc={pc} bits={bits:03b}"
                assert floored == want_totals, f"floored mismatch player={player} pc={pc} bits={bits:03b}"
