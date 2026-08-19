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


from math import floor, log10, isnan, isinf
from typing import SupportsFloat, SupportsInt


def format_number(x: SupportsFloat, min_digits: SupportsInt = 3,
        max_integer_digits: SupportsInt = 3, max_decimal_digits: SupportsInt = 3) -> str:
    # input checking
    x = float(x)
    min_digits = int(min_digits)
    max_integer_digits = int(max_integer_digits)
    max_decimal_digits = int(max_decimal_digits)
    if min_digits < 1:
        raise ValueError("min_digits must be >= 1")
    if max_decimal_digits < 0:
        raise ValueError("max_decimal_digits must be >= 0")
    if max_integer_digits < 1:
        raise ValueError("max_integer_digits must be >= 0 (0 enforces scientific notation)")

    # handle non finite values
    if isinf(x):
        return r"\infty" if x > 0 else r"-\infty"
    if isnan(x):
        return r"\mathrm{NaN}"

    # attempt to format as decimal
    if x == 0:
        # avoid domain error for log10
        return "0"
    exponent = floor(log10(abs(x)))
    decimal_digits = min_digits - exponent - 1
    if decimal_digits <= 0:
        integer = f"{x:.0f}"
        decimal = ""
    else:
        integer, decimal = tuple(f"{x:.{decimal_digits}f}".split("."))
        decimal = decimal.rstrip("0")
    integer_digits = len(integer)
    if integer[0] == "-":
        integer_digits -= 1
    if integer_digits <= max_integer_digits and len(decimal) <= max_decimal_digits:
        if decimal != "":
            return f"{integer}.{decimal}"
        else:
            return integer

    # if rounding occurs, this exponent might be different from the previous
    mantissa, exponent = tuple(f"{x:.{min_digits - 1}e}".split("e"))
    exponent = int(exponent)
    mantissa = mantissa.rstrip("0").rstrip(".")
    if exponent == 0:
        return mantissa
    if mantissa == "1":
        return f"10^{{{exponent}}}"
    elif mantissa == "-1":
        return f"-10^{{{exponent}}}"
    else:
       return rf"{mantissa}\times 10^{{{exponent}}}"
