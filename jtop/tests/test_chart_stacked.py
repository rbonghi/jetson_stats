# -*- coding: UTF-8 -*-
# This file is part of the jetson_stats package (https://github.com/rbonghi/jetson_stats or http://rnext.it).
# Copyright (c) 2019-2026 Raffaello Bonghi.
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program. If not, see <http://www.gnu.org/licenses/>.

import pytest
from ..gui.lib.chart import Chart


@pytest.mark.parametrize("targets, limit, height", [
    ((3, 2, 1), 8, 3),               # One row, three colors and empty space
    ((7, 5, 3, 1), 56, 7),           # More rows cannot resolve the crowded bottom cell
    ((3.08, 0.93, 0.65, 0.12), 24, 3),
    ((0.3, 0.2, 0.1), 80, 1),       # Keep a non-zero total visible
    ((15, 14, 13, 12, 6, 2), 16, 15),
])
def test_crowded_stack_preserves_visible_height(targets, limit, height):
    tops = Chart._stacked_tops(targets, limit)
    assert len(tops) == len(targets)
    assert all(0 <= low <= high <= limit for high, low in zip(tops, tops[1:]))
    assert tops[0] == height
    # A colored background fills the rest of the cell. Checking tops alone
    # would miss a partially filled row rendered as a full row.
    cells = Chart._column_cells(tops)
    assert sum(8 if bg is not None else size for _, size, bg in cells) == height
    for bottom in range(0, height, 8):
        assert len({top for top in tops if bottom < top < bottom + 8}) <= 1


def test_stacked_zero_width_bands():
    assert Chart._stacked_tops((1.3, 1.3, 1.3), 56) == (1, 1, 1)
    assert Chart._stacked_tops((0, 0, 0), 8) == (0, 0, 0)
    assert Chart._stacked_tops((), 8) == ()
    assert Chart._stacked_tops((3, 1), 0) == (0, 0)


def test_stack_that_already_fits():
    tops = Chart._stacked_tops((12, 8, 4), 16)
    assert tops == (12, 8, 4)
    assert Chart._column_cells(tops) == [(2, 4, 1), (0, 4, None)]
# EOF
