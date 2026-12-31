"""Open bugs, written as the behavior we want.

Each test is marked xfail (expected to fail) and strict, so:
- while the bug exists, the test "xfails" and the suite still passes;
- once the bug is fixed, the test passes, pytest reports it as XPASS(strict)
  and fails the run as a reminder to delete the marker.
"""

import pytest

# No open known bugs right now. To add one, describe the behavior we want and mark it:
#
#     @pytest.mark.xfail(strict=True, reason="#NN: what is wrong")
#     def test_something(board):
#         ...
