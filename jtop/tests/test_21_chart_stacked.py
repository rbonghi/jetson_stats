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

import random
import pytest
from ..gui.lib.chart import Chart


def check_tops(targets, limit):
    tops = Chart._stacked_tops(targets, limit)
    assert len(tops) == len(targets)
    assert all(a >= b for a, b in zip(tops, tops[1:]))
    assert all(0 <= top <= limit for top in tops)
    return tops


@pytest.mark.parametrize("targets,limit", [
    # Equal inner series: RAM 'shared' is 0 on Jetson AGX Thor (issue #955)
    ((1.28, 0.94, 0.92, 0.92), 32),
    # Several thin series that do not fit within one row of their targets
    ((3.08, 0.93, 0.65, 0.12), 24),
])
def test_stacked_tops_no_fit(targets, limit):
    check_tops(targets, limit)


def test_stacked_tops_random():
    rnd = random.Random(955)
    for _ in range(2000):
        rows = rnd.randint(2, 80)
        values = sorted((rnd.random() * rnd.choice([0.02, 0.3, 1]) for _ in range(rnd.randint(1, 5))), reverse=True)
        if len(values) > 1 and rnd.random() < 0.4:
            values[-1] = values[-2]
        check_tops(tuple(round(min(v * rows * 8, rows * 8), 2) for v in values), rows * 8)
# EOF
