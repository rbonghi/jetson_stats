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

import curses


class ScrollView:
    """
        Vertical scroll viewport for text pages that can be taller than the terminal.

        Pages draw with their usual absolute row numbers through `begin()`, which
        returns a stdscr-like proxy that records the calls. `end()` then knows how
        tall this frame is: it clamps the offset, reserves the hint row if the
        content overflows, and replays the calls shifted up by the offset. Rows
        outside [top, bottom) are dropped, so content never lands on the menu bar.
    """

    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.offset = 0
        self._top = 0
        self._bottom = 0
        self._max_y = 0
        self._calls = []

    def begin(self, top):
        self._top = top
        self._calls = []
        # Viewport from the last frame, used to translate clicks during this draw
        self._layout(self._max_y)
        return _ScrollProxy(self)

    def end(self):
        """ Clamp to this frame's height, draw the visible rows and the hint row """
        self._max_y = max([call[1] for call in self._calls] or [0])
        reserved = self._layout(self._max_y)
        for name, y, x, args in self._calls:
            screen_y = y - self.offset
            if self._top <= screen_y < self._bottom:
                try:
                    getattr(self.stdscr, name)(screen_y, x, *args)
                except curses.error:
                    pass
        self._calls = []
        if not reserved:
            return
        visible = self._bottom - self._top
        total = self._max_y - self._top + 1
        first = self.offset + 1
        last = min(self.offset + visible, total)
        hint = " rows {first}-{last} of {total}  wheel Up/Down PgUp/PgDn ".format(first=first, last=last, total=total)
        _, width = self.stdscr.getmaxyx()
        try:
            self.stdscr.addstr(self._bottom, 0, ("{0:-^" + str(width - 1) + "}").format(hint)[:width - 1], curses.A_DIM)
        except curses.error:
            pass

    def _layout(self, max_y):
        """ Set the viewport bottom and clamp the offset for content ending at max_y """
        height, _ = self.stdscr.getmaxyx()
        # Last row (height - 1) is the menu bar; one more row for the hint on overflow
        self._bottom = height - 1
        reserved = max_y >= self._bottom
        if reserved:
            self._bottom -= 1
        self.offset = max(0, min(self.offset, self._max_offset()))
        return reserved

    def _max_offset(self):
        return max(0, self._max_y - self._bottom + 1)

    def keyboard(self, key):
        page = max(1, self._bottom - self._top - 1)
        if key == curses.KEY_DOWN:
            self.offset += 1
        elif key == curses.KEY_UP:
            self.offset -= 1
        elif key == curses.KEY_NPAGE:
            self.offset += page
        elif key == curses.KEY_PPAGE:
            self.offset -= page
        elif key == curses.KEY_HOME:
            self.offset = 0
        elif key == curses.KEY_END:
            self.offset = self._max_offset()
        else:
            return False
        self.offset = max(0, min(self.offset, self._max_offset()))
        return True

    def wheel(self, direction, step=3):
        self.offset = max(0, min(self.offset + direction * step, self._max_offset()))

    def mouse(self, mouse):
        """ Translate a screen click into page coordinates; clicks outside the viewport are dropped """
        if not mouse or not self._top <= mouse[1] < self._bottom:
            return ()
        return (mouse[0], mouse[1] + self.offset)


class _ScrollProxy:
    """ stdscr stand-in: y-addressed calls are recorded for ScrollView.end(), the rest pass through """

    def __init__(self, view):
        self._view = view

    def _record(self, name, y, x, *args):
        self._view._calls.append((name, y, x, args))

    def addstr(self, y, x, text, *args):
        # Clip at the right edge: curses would otherwise wrap onto the next row
        _, width = self._view.stdscr.getmaxyx()
        self._record('addstr', y, x, text[:max(0, width - 1 - x)], *args)

    def addnstr(self, y, x, *args):
        self._record('addnstr', y, x, *args)

    def addch(self, y, x, *args):
        self._record('addch', y, x, *args)

    def hline(self, y, x, *args):
        self._record('hline', y, x, *args)

    def chgat(self, y, x, *args):
        self._record('chgat', y, x, *args)

    def __getattr__(self, name):
        return getattr(self._view.stdscr, name)
# EOF
