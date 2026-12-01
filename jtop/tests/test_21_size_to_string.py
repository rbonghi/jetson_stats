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
from ..gui.lib.common import size_to_string, size_min


@pytest.mark.parametrize("mib, expected", [
    (999, "999M"),
    (999.5, "999M"),
    (999.96, "1.0G"),
    (1000, "1.0G"),
    (1010, "1.0G"),
    (1023, "1.0G"),
    (1024, "1.0G"),
    (1536, "1.5G"),
])
def test_size_to_string_fits_four_characters(mib, expected):
    # Sizes are given in kB, from 1000M to 1023M the value needs five digits
    assert size_to_string(mib * 1024, 'k') == expected


def test_size_min_divider_matches_unit():
    szw, divider, unit = size_min(1010 * 1024, start='k')
    assert unit == 'G'
    assert divider == 1024 * 1024
    assert szw == 1.0


def test_size_min_stops_at_largest_unit():
    # 1010 TiB has no larger label, it must stay in T instead of raising IndexError
    szw, divider, unit = size_min(1010 * 1024 ** 3, start='k')
    assert unit == 'T'
    assert divider == 1024 ** 3
    assert szw == 1010.0


# EOF
