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


def has_colors():
    # start_color() can leave COLORS unset. Our palette needs all eight base colors.
    return getattr(curses, 'COLORS', 0) >= 8


def init_pair(num, fg, bg):
    if has_colors():
        curses.init_pair(num, fg, bg)


def color_pair(num, fallback=curses.A_NORMAL):
    return curses.color_pair(num) if has_colors() else fallback


def init_colorscale_pair(num, fg, bg):
    if not has_colors():
        return
    curses.init_pair(num, fg if curses.COLORS >= 256 else curses.COLOR_WHITE, bg if curses.COLORS >= 256 else curses.COLOR_BLACK)


class NColors:

    RED = 1
    GREEN = 2
    YELLOW = 3
    BLUE = 4
    MAGENTA = 5
    CYAN = 6

    iRED = 7
    iGREEN = 8
    iYELLOW = 9
    iBLUE = 10
    iMAGENTA = 11
    iCYAN = 12

    def __init__(self, color_filter):
        if not has_colors():
            return
        # Define pairing colors
        curses.init_pair(NColors.RED, curses.COLOR_RED if not color_filter else curses.COLOR_BLUE, curses.COLOR_BLACK)
        curses.init_pair(NColors.GREEN, curses.COLOR_GREEN, curses.COLOR_BLACK)
        curses.init_pair(NColors.YELLOW, curses.COLOR_YELLOW, curses.COLOR_BLACK)
        curses.init_pair(NColors.BLUE, curses.COLOR_BLUE, curses.COLOR_BLACK)
        curses.init_pair(NColors.MAGENTA, curses.COLOR_MAGENTA, curses.COLOR_BLACK)
        curses.init_pair(NColors.CYAN, curses.COLOR_CYAN, curses.COLOR_BLACK)
        # background
        curses.init_pair(NColors.iRED, curses.COLOR_WHITE, curses.COLOR_RED if not color_filter else curses.COLOR_BLUE)
        curses.init_pair(NColors.iGREEN, curses.COLOR_WHITE, curses.COLOR_GREEN)
        curses.init_pair(NColors.iYELLOW, curses.COLOR_BLACK, curses.COLOR_YELLOW)
        curses.init_pair(NColors.iBLUE, curses.COLOR_WHITE, curses.COLOR_BLUE)
        curses.init_pair(NColors.iMAGENTA, curses.COLOR_WHITE, curses.COLOR_MAGENTA)
        curses.init_pair(NColors.iCYAN, curses.COLOR_WHITE, curses.COLOR_CYAN)

    @staticmethod
    def init_grey(num):
        init_colorscale_pair(num, 240, curses.COLOR_BLACK)

    @staticmethod
    def italic():
        # Check if Italic is included
        return curses.A_ITALIC if hasattr(curses, 'A_ITALIC') else curses.A_NORMAL

    @staticmethod
    def red():
        return color_pair(NColors.RED)

    @staticmethod
    def green():
        return color_pair(NColors.GREEN)

    @staticmethod
    def yellow():
        return color_pair(NColors.YELLOW)

    @staticmethod
    def blue():
        return color_pair(NColors.BLUE)

    @staticmethod
    def magenta():
        return color_pair(NColors.MAGENTA)

    @staticmethod
    def cyan():
        return color_pair(NColors.CYAN)

    @staticmethod
    def ired():
        return color_pair(NColors.iRED, curses.A_REVERSE)

    @staticmethod
    def igreen():
        return color_pair(NColors.iGREEN, curses.A_REVERSE)

    @staticmethod
    def iyellow():
        return color_pair(NColors.iYELLOW, curses.A_REVERSE)

    @staticmethod
    def iblue():
        return color_pair(NColors.iBLUE, curses.A_REVERSE)

    @staticmethod
    def imagenta():
        return color_pair(NColors.iMAGENTA, curses.A_REVERSE)

    @staticmethod
    def icyan():
        return color_pair(NColors.iCYAN, curses.A_REVERSE)
# EOF
