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

import io
import pytest
from ..gui import psysfs


class EagainRaw(io.RawIOBase):
    """Raw file whose read fails with EAGAIN: like FileIO, readinto() returns None."""

    def readable(self):
        return True

    def readinto(self, b):
        return None


@pytest.mark.parametrize("reader", [psysfs._read_int, psysfs._read_str])
def test_read_sensor_not_ready(monkeypatch, reader):
    # A thermal zone whose sensor is not ready fails the read with EAGAIN (#919)
    monkeypatch.setattr(psysfs, "open", lambda path: io.TextIOWrapper(io.BufferedReader(EagainRaw())), raising=False)
    assert reader("/sys/class/thermal/thermal_zone0/temp") is None


def test_parse_fan_max_rpm(tmp_path):
    conf = tmp_path / "nvfancontrol.conf"
    # The largest RPM of each fan is in a later row / later profile, not the first one
    conf.write_text(
        "POLLING_INTERVAL 2\n"
        "<FAN 1>\n"
        "\tFAN_CONTROL close_loop {\n"
        "\t\tRPM_TOLERANCE 100\n"
        "\t}\n"
        "\tFAN_PROFILE quiet {\n"
        "\t\t#TEMP HYST PWM RPM\n"
        "\t\t0 0 77 1750\n"
        "\t\t45 0 200 4000\n"
        "\t}\n"
        "\tFAN_PROFILE cool {\n"
        "\t\t0 0 102 2300\n"
        "\t\t15 0 255 5371  # full speed\n"
        "\t}\n"
        "\tKICKSTART_PWM 51\n"
        "<FAN 2>\n"
        "\tFAN_PROFILE cool {\n"
        "\t\t0 0 140 2900\n"
        "\t\t15 0 255 3600\n"
        "\t}\n")
    assert psysfs._parse_fan_max_rpm(str(conf)) == {1: 5371, 2: 3600}


def test_parse_fan_max_rpm_missing(tmp_path):
    assert psysfs._parse_fan_max_rpm(str(tmp_path / "missing.conf")) == {}
# EOF
