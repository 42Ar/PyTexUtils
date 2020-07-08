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


import unittest
import random
import math
import re

from texTable import texTable, format_with_error_simple, NumVal, MultiCol


def example_1():
    return texTable(
        [["$n$", "$n^2$"]] + [[n, n ** 2] for n in range(3)],
        booktab=False,
        siunitx=False,
        gen_label=False,
    )


def example_2():
    return texTable(
        [["", MultiCol(2, "multicol")], ["$n$", "$1/n$", "$n/2$"]]
        + [[n, 1 / n, n / 2] for n in range(1, 10)],
        headerLine=2,
        firstColumnSep=True,
        gen_label=False,
    )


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


test_fixture_folder = "tests"
table_fixtures = [example_1, example_2, example_3, inf_nan]


class Test(unittest.TestCase):
    def testTexTable(self):
        print()
        for fixture in table_fixtures:
            print("testing: " + fixture.__name__)
            result = fixture()
            self.assertNotEqual(result, "")
            with open(
                test_fixture_folder + "/" + fixture.__name__ + ".result", "w"
            ) as f:
                f.write(result)
            with open(test_fixture_folder + "/" + fixture.__name__, "r") as f:
                self.assertEqual(result, f.read())

    def doTestErrorFormat(self, valBounds, errBounds, prec, e_notation, n=100):
        for i in range(n):
            val = random.uniform(*valBounds)
            err = random.uniform(*errBounds)
            roundedVal, roundedErr = format_with_error_simple(
                val, err, prec, e_notation
            ).split(" +- ")
            # print(roundedVal, "+-", roundedErr, "/", val, "+-", err, "/", prec)
            valExp = int("{:.1e}".format(val).split("e")[1])
            if "e" in roundedErr:
                self.assertGreaterEqual(abs(valExp), e_notation)
                roundedErr, exp = roundedErr.split(" e")
                self.assertEqual(int(exp), valExp)
                digits_after_decimal = prec - 1
                if abs(val) > abs(err):
                    self.assertEqual(
                        len(roundedErr[re.search(r"[^-^0^.]", roundedErr).start() :]),
                        prec,
                    )
                    roundedErr += "e" + str(exp)
                    roundedVal += "e" + str(exp)
                    self.assertEqual(len(roundedVal.replace("-", "")), len(roundedErr))
            else:
                self.assertGreater(e_notation, abs(valExp))
                if "." in roundedErr:
                    digits_after_decimal = len(roundedErr) - 2
                else:
                    digits_after_decimal = 0
            roundedVal = float(roundedVal)
            roundedErr = float(roundedErr)
            if abs(val) > abs(err):
                self.assertEqual(
                    "{:.{}e}".format(roundedErr, prec - 1),
                    "{:.{}e}".format(err, prec - 1),
                )
                self.assertEqual(
                    "{:.{}e}".format(roundedVal, digits_after_decimal),
                    "{:.{}e}".format(val, digits_after_decimal),
                )

    def testErrorFormat(self):
        random.seed(42)
        self.assertRaises(ValueError, lambda: format_with_error_simple(5, -1))
        self.assertRaises(ValueError, lambda: format_with_error_simple(5, 0))
        for i in (float("nan"), float("inf"), float("-inf")):
            self.assertRaises(ValueError, lambda: format_with_error_simple(5, i))
            self.assertRaises(
                ValueError, lambda: format_with_error_simple(float("-inf"), 5)
            )
        self.doTestErrorFormat((-10, 10), (0.01, 5), 1, 3)
        self.doTestErrorFormat((-10, 10), (0.1, 5), 2, 3)
        self.doTestErrorFormat((-10, 10), (1000, 100), 2, 3)
        self.doTestErrorFormat((-10, 10), (1000, 100), 2, 0)
        self.doTestErrorFormat((-1000, 1000), (0.1, 5), 2, 3)
        self.doTestErrorFormat((-1000, 1000), (0.1, 5), 3, 0)
        self.doTestErrorFormat((0.1, 5), (1000, 1000), 3, 0)


if __name__ == "__main__":
    unittest.main()
