#
#    TexTable - python library to create well formatted latex tables
#    Copyright (C) 2020  Frank Hermann (frank_dot_c_dot_hermann_at_googlemail_dot_com)
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU General Public License as published by
#    the Free Software Foundation, either version 3 of the License, or
#    (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU General Public License for more details.
#
#    You should have received a copy of the GNU General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#

from texTable import texTable, NumVal, MultiCol
import math


test_table_generators = dict()


def test_table_generator(func):
    test_table_generators[func.__name__] = func


@test_table_generator
def example_1():
    return texTable(
        [["$n$", "$n^2$"]] + [[n, n ** 2] for n in range(3)],
        booktab=False,
        siunitx=False,
        gen_label=False,
    )


@test_table_generator
def example_2():
    return texTable(
        [["", MultiCol(2, "multicol")], ["$n$", "$1/n$", "$n/2$"]]
        + [[n, 1 / n, n / 2] for n in range(1, 10)],
        headerLine=2,
        firstColumnSep=True,
        gen_label=False,
    )


@test_table_generator
def example_3():
    return texTable(
        [
            ["$t$", "$U(t)$"],
            [1, NumVal(1.2, 0.3)],
            [2, NumVal(2, 1)],
            [3, NumVal(25, 21)],
            [4, NumVal(252e12, 2e11)],
        ],
        gen_label=False,
    )


@test_table_generator
def inf_nan():
    return texTable(
        [
            ["$t$", "$U(t)$"],
            [1, math.inf],
            [2, -math.inf],
            [3, math.nan],
            [4, NumVal(math.inf, math.nan)],
            [5, NumVal(math.nan, math.nan)],
            [6, NumVal(25, 21)],
        ],
        gen_label=False,
    )


@test_table_generator
def long_table_test():
    return texTable(
        [
            [
                "this",
                "is",
                "a",
                "very",
                "long",
                "table",
                "which",
                "is",
                "used",
                "to",
                "check",
                "if",
                "line",
                "breaks",
                "in",
                "latex",
                "code",
                "works",
            ]
        ],
        gen_label=False,
        table_width=72,
    )


@test_table_generator
def long_table_test2():
    return texTable(
        [
            [
                "this",
                "is",
                "a",
                "very",
                "long",
                "table",
                "which",
                "is",
                "used",
                "to",
                "check",
                "if",
                "line",
                "breaks",
                "in",
                "latex",
                "code",
                "works2",
            ]
        ],
        gen_label=False,
        table_width=72,
    )
