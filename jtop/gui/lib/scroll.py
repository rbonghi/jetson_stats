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
        returns a stdscr-like proxy. Rows are shifted up by the scroll offset and
        anything outside [top, bottom) is dropped, so content never lands on the
        menu bar. The tallest row drawn is remembered so the next frame can clamp
        the offset and show the "more" hint.
    """

    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.offset = 0
        self._top = 0
        self._bottom = 0
        self._reserved = False
        self._max_y = 0

    def begin(self, top):
        height, _ = self.stdscr.getmaxyx()
        self._top = top
        # Last row (height - 1) is the menu bar
        self._bottom = height - 1
        # Reserve one row for the hint when the last frame overflowed
        self._reserved = self._max_y >= self._bottom
        if self._reserved:
            self._bottom -= 1
        self.offset = max(0, min(self.offset, self._max_offset()))
        self._max_y = 0
        return _ScrollProxy(self)

    def end(self):
        """ Draw the scroll hint row, if the content overflows """
        # Overflow first seen this frame: the hint row is reserved from the next one
        if not self._reserved:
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
        """ Translate a screen click into page coordinates """
        if not mouse:
            return mouse
        return (mouse[0], mouse[1] + self.offset)

    def _map(self, y):
        self._max_y = max(self._max_y, y)
        screen_y = y - self.offset
        if self._top <= screen_y < self._bottom:
            return screen_y
        return None


class _ScrollProxy:
    """ stdscr stand-in: y-addressed calls are shifted/clipped, the rest pass through """

    def __init__(self, view):
        self._view = view

    def _call(self, name, y, x, *args):
        screen_y = self._view._map(y)
        if screen_y is None:
            return
        try:
            getattr(self._view.stdscr, name)(screen_y, x, *args)
        except curses.error:
            pass

    def addstr(self, y, x, text, *args):
        # Clip at the right edge: curses would otherwise wrap onto the next row
        _, width = self._view.stdscr.getmaxyx()
        text = text[:max(0, width - 1 - x)]
        if text:
            self._call('addstr', y, x, text, *args)

    def addnstr(self, y, x, *args):
        self._call('addnstr', y, x, *args)

    def addch(self, y, x, *args):
        self._call('addch', y, x, *args)

    def hline(self, y, x, *args):
        self._call('hline', y, x, *args)

    def chgat(self, y, x, *args):
        self._call('chgat', y, x, *args)

    def __getattr__(self, name):
        return getattr(self._view.stdscr, name)
# EOF
