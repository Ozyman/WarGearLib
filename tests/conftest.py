from pathlib import Path

import pytest

from wargearlib import SquareGridWGMap, WGMap

FIXTURES = Path(__file__).parent / "fixtures"
SAMPLE_BOARD = FIXTURES / "sample_board.xml"

# Territory IDs on the sample board (see the diagram in sample_board.xml).
NORTH, EAST, SOUTH, WEST, CENTER, ISLAND = 1, 2, 3, 4, 5, 6

EMPTY_BOARD_XML = (
    '<WarGearXML><board boardid="1" boardname="Empty"/>'
    '<rules elimination_bonus="0"/>'
    "<territories/><continents/><borders/></WarGearXML>"
)


@pytest.fixture
def board():
    """The sample board, freshly loaded for each test."""
    m = WGMap()
    m.load_map_from_file(str(SAMPLE_BOARD))
    return m


@pytest.fixture
def empty_board():
    """A board with no territories, continents or borders."""
    m = WGMap()
    m.load_map_from_XML_string(EMPTY_BOARD_XML)
    return m


@pytest.fixture
def grid():
    """A 3x3 SquareGridWGMap with territories named "row_col"."""
    g = SquareGridWGMap()
    g.load_map_from_XML_string(EMPTY_BOARD_XML)
    g.rows = g.cols = 3
    g.createTerritories()
    return g


def rules(m):
    return m.DOM.getElementsByTagName("rules")[0]


def territory_names(m):
    return sorted(t.getAttribute("name") for t in m.getAllTerritoryElements())


def border_pairs(m):
    return sorted(
        (int(b.getAttribute("fromid")), int(b.getAttribute("toid")), b.getAttribute("direction"), b.getAttribute("type"))
        for b in m.getAllBorderElements()
    )


def continents(m):
    return {c.getAttribute("name"): (c.getAttribute("bonus"), c.getAttribute("members")) for c in m.getAllContinentElements()}
