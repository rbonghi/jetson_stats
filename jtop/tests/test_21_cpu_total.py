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
from ..core.cpu import CPUService


def write_stat(path, cores):
    # user nice system idle iowait irq softirq steal guest guest_nice
    line = "{name} {user} 0 0 {idle} 0 0 0 0 0 0\n"
    total = {key: sum(core[key] for core in cores) for key in ('user', 'idle')}
    text = line.format(name="cpu ", **total)
    for idx, core in enumerate(cores):
        text += line.format(name="cpu{idx}".format(idx=idx), **core)
    path.write_text(text + "intr 0\n")


def test_total_is_measured_between_two_samples(tmp_path):
    stat = tmp_path / "stat"
    service = CPUService.__new__(CPUService)
    service._proc_stat = str(stat)
    service._cpu = [{}, {}]
    service.reset_estimation()
    # 1000 s idle since boot, then cpu0 fully busy and cpu1 half busy
    cores = [{'user': 0, 'idle': 100000}, {'user': 0, 'idle': 100000}]
    write_stat(stat, cores)
    service.get_utilization([{}, {}])
    for _ in range(4):
        cores[0]['user'] += 100
        cores[1]['user'] += 50
        cores[1]['idle'] += 50
        write_stat(stat, cores)
        total, cpus = service.get_utilization([{}, {}])
        assert [cpu['user'] for cpu in cpus] == [100, 50]
        # Not the average since boot, which is close to 0% user
        assert total['user'] == pytest.approx(75)
        assert total['idle'] == pytest.approx(25)
# EOF
