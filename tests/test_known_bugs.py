"""Open bugs, written as the behavior we want.

Each test is marked xfail (expected to fail) and strict, so:
- while the bug exists, the test "xfails" and the suite still passes;
- once the bug is fixed, the test passes, pytest reports it as XPASS(strict)
  and fails the run as a reminder to delete the marker.
"""

import pytest

from conftest import ISLAND, SAMPLE_BOARD
from wargearlib import WGMap
from wargearlib.general import createNetworkStatistics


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
