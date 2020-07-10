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
import re
from texTable import format_with_error_simple
from test_tables import test_table_generators

test_fixture_folder = "tests"


class Test(unittest.TestCase):
    def test_tex_table(self):
        print()
        for name, table_gen in test_table_generators.items():
            print("testing: " + name)
            result = table_gen()
            self.assertNotEqual(result, "")
            with open(test_fixture_folder + "/" + name + ".result", "w") as f:
                f.write(result)
            with open(test_fixture_folder + "/" + name, "r") as f:
                self.assertEqual(result, f.read())

    def do_test_error_format(self, valBounds, errBounds, prec, e_notation, n=100):
        for i in range(n):
            val = random.uniform(*valBounds)
            err = random.uniform(*errBounds)
            rounded_val, rounded_err = format_with_error_simple(
                val, err, prec, e_notation
            ).split(" +- ")
            # print(rounded_val, "+-", rounded_err, "/", val, "+-", err, "/", prec)
            val_exp = int("{:.1e}".format(val).split("e")[1])
            if "e" in rounded_err:
                self.assertGreaterEqual(abs(val_exp), e_notation)
                rounded_err, exp = rounded_err.split(" e")
                self.assertEqual(int(exp), val_exp)
                digits_after_decimal = prec - 1
                if abs(val) > abs(err):
                    self.assertEqual(
                        len(rounded_err[re.search(r"[^-^0^.]", rounded_err).start() :]),
                        prec,
                    )
                    rounded_err += "e" + str(exp)
                    rounded_val += "e" + str(exp)
                    self.assertEqual(len(rounded_val.replace("-", "")), len(rounded_err))
            else:
                self.assertGreater(e_notation, abs(val_exp))
                if "." in rounded_err:
                    digits_after_decimal = len(rounded_err) - 2
                else:
                    digits_after_decimal = 0
            rounded_val = float(rounded_val)
            rounded_err = float(rounded_err)
            if abs(val) > abs(err):
                self.assertEqual(
                    "{:.{}e}".format(rounded_err, prec - 1),
                    "{:.{}e}".format(err, prec - 1),
                )
                self.assertEqual(
                    "{:.{}e}".format(rounded_val, digits_after_decimal),
                    "{:.{}e}".format(val, digits_after_decimal),
                )

    def test_error_format(self):
        random.seed(42)
        self.assertRaises(ValueError, lambda: format_with_error_simple(5, -1))
        self.assertRaises(ValueError, lambda: format_with_error_simple(5, 0))
        for i in (float("nan"), float("inf"), float("-inf")):
            self.assertRaises(ValueError, lambda: format_with_error_simple(5, i))
            self.assertRaises(
                ValueError, lambda: format_with_error_simple(float("-inf"), 5)
            )
        self.do_test_error_format((-10, 10), (0.01, 5), 1, 3)
        self.do_test_error_format((-10, 10), (0.1, 5), 2, 3)
        self.do_test_error_format((-10, 10), (1000, 100), 2, 3)
        self.do_test_error_format((-10, 10), (1000, 100), 2, 0)
        self.do_test_error_format((-1000, 1000), (0.1, 5), 2, 3)
        self.do_test_error_format((-1000, 1000), (0.1, 5), 3, 0)
        self.do_test_error_format((0.1, 5), (1000, 1000), 3, 0)


if __name__ == "__main__":
    unittest.main()
