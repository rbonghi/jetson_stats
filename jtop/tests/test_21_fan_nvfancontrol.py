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

import os
import pytest
from ..core import fan

NVFANCONTROL_CONF = """
<FAN 1>
    FAN_PROFILE cool {
    }
    FAN_PROFILE quiet {
    }
    FAN_DEFAULT_PROFILE cool
"""


class FakeConfig(dict):

    def set(self, key, value):
        self[key] = value


@pytest.fixture
def make_service(monkeypatch, tmp_path):
    """FanService with nvfancontrol running, reading the hwmon nodes and nvfancontrol.conf from tmp_path"""
    commands = []
    conf = tmp_path / "nvfancontrol.conf"
    isfile = os.path.isfile
    collect = fan.get_all_cooling_system
    monkeypatch.setattr(fan.os.path, "isfile", lambda path: path == '/etc/systemd/system/nvfancontrol.service' or isfile(path))
    monkeypatch.setattr(fan.os, "system", commands.append)
    monkeypatch.setattr(fan, "is_thor", lambda: False)
    monkeypatch.setattr(fan, "get_all_cooling_system", lambda _: collect(str(tmp_path / "hwmon")))
    monkeypatch.setattr(fan, "get_all_legacy_fan", lambda: {})
    monkeypatch.setattr(fan, "_nvfancontrol_paths", lambda: str(conf) if isfile(str(conf)) else "")
    monkeypatch.setattr(fan, "nvfancontrol_is_active", lambda: isfile(str(conf)))
    monkeypatch.setattr(fan, "nvfancontrol_query", lambda: {'fan1': {'profile': 'cool', 'governor': 'pid', 'control': 'open_loop'}})

    def make(num_fans, with_conf=True, text=NVFANCONTROL_CONF):
        for idx in range(num_fans):
            node = tmp_path / "hwmon" / "hwmon{idx}".format(idx=idx)
            node.mkdir(parents=True)
            (node / "name").write_text("pwmfan\n")
            (node / "pwm1").write_text("0\n")
        if with_conf:
            conf.write_text(text)
        return fan.FanService(FakeConfig()), commands
    return make


def test_more_fans_than_nvfancontrol_sections(make_service):
    service, _ = make_service(2)
    # It was a KeyError that stopped jtop.service when the first client connected
    assert service.get_configs() == {'pwmfan': ['cool', 'quiet', 'manual'], 'pwmfan1': ['manual']}
    # nvfancontrol calls "fan1" the fan named "pwmfan"
    assert {name: status['profile'] for name, status in service.get_status().items()} == {'pwmfan': 'cool', 'pwmfan1': 'manual'}
    assert [service.get_profile(name) for name in ['pwmfan', 'pwmfan1']] == ['cool', 'manual']


def test_speed_of_a_manual_only_fan_keeps_nvfancontrol(make_service, tmp_path):
    service, commands = make_service(2)
    service.set_speed('pwmfan1', 100, 0)
    assert (tmp_path / "hwmon" / "hwmon1" / "pwm1").read_text() == "255"
    assert commands == []
    # The fan driven by nvfancontrol still stops it for the manual profile
    service.set_profile('pwmfan', 'manual')
    assert commands == ['systemctl stop nvfancontrol']


def test_speed_of_a_fan_with_only_a_manual_section(make_service):
    service, commands = make_service(1, text="<FAN 1>\n    FAN_PROFILE manual {\n    }\n")
    assert service.get_configs() == {'pwmfan': ['manual']}
    service.set_profile('pwmfan', 'manual')
    del commands[:]
    # nvfancontrol is active again, e.g. after a restart, and would override the speed
    service.set_speed('pwmfan', 100, 0)
    assert commands == ['systemctl stop nvfancontrol']


def test_missing_nvfancontrol_conf(make_service):
    service, _ = make_service(1, with_conf=False)
    assert service.get_configs() == {'pwmfan': ['manual']}
    assert service.get_status()['pwmfan']['profile'] == 'manual'


def test_saved_profile_that_is_not_available_anymore(make_service, monkeypatch):
    service, _ = make_service(2)
    service._config.set('fan', {'pwmfan1': {'profile': 'cool', 'speed': [40, 0]}})
    calls = []
    monkeypatch.setattr(service, "_set_kernel_control", lambda name, enable: calls.append((name, enable)) or True)
    service.initialization()
    # The kernel keeps control of the fan until the user sets a speed
    assert calls == []
    service.set_speed('pwmfan1', 100, 0)
    assert calls == [('pwmfan1', False)]
# EOF
