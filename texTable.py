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


import datetime
import time
import math
import numpy as np
import numbers

default_reps = {math.inf: r"$+\infty$", -math.inf: r"$-\infty$", math.nan: ""}


def si_str(*units):
    return "".join(
        [
            "\\"
            + (unit if isinstance(unit, str) else (unit[0] + "^{" + str(unit[1]) + "}"))
            for unit in units
        ]
    )


def si(*units):
    return "\\si{" + si_str(*units) + "}"


def SI(val, *units):
    return "\\SI{" + str(val) + "}{" + si_str(*units) + "}"


def simple_sym_def(sym, unit):
    return (
        ("$" + sym + r" \rm{\quad in \quad " + unit + "}$")
        if unit is not None
        else ("$" + sym + "$")
    )


def sym_def(sym, *units):
    return (
        ("$" + sym + r" \quad in \quad " + si(*units) + "$")
        if len(units) > 0
        else ("$" + sym + "$")
    )


def getlen(row):
    return sum(map(lambda v: v.width if isinstance(v, MultiCol) else 1, row))


def getval(row, index):
    cnt = 0
    for v in row:
        if isinstance(v, MultiCol):
            cnt += v.width
        elif cnt == index:
            return v
        elif cnt > index:
            break
        else:
            cnt += 1
    return None


def digit_cnt(val):
    return int(np.floor(math.log10(abs(val)))) + 1


def format_with_error_simple(x, err, precision=1, e_notation=3):
    """
    Rounds the given value to its sigificant digits, which are calculated using
    the specified uncertainty.
    The uncertainty is also rounded to a given number of digits.
    Outputs a string of the form:

        -rounded_x +- rounded_err e<exponent>

    The "e<exponent>" part is only outputted when abs(exponent) >= e_notation.
    The leading "-" is only outputted when the x is negative (x < 0).

    x: the value, given as a float number
    err: the uncertainty (error) of x, given as a float number
    precision: to which number of digits the uncertainty should be rounded
    e-notation: when the absolute value of the calculated exponent is greater than this argument,
                the result will be ouputted in exponent notation
    """
    if err == math.inf or err == math.nan or err <= 0:
        raise ValueError("err must be a real number > 0")
    if abs(x) == math.inf or x == math.nan:
        raise ValueError("x must be a real number (not inf or nan")
    non_sig = digit_cnt(err) - precision - 1
    digits = digit_cnt(x)
    e = digits - 1
    if abs(e) >= e_notation:
        l = max(0, digits - non_sig - 2)
        return "{:.{}f} +- {:.{}f} e{}".format(x / 10 ** e, l, err / 10 ** e, l, e)
    else:
        l = max(0, -non_sig - 1)
        return "{:.{}f} +- {:.{}f}".format(round(x, l), l, round(err, l), l)


class NumVal:
    def __init__(self, val, err, precision=1, e_notation=3):
        self.val = val
        self.err = err
        self.precision = precision
        self.e_notation = e_notation

    def __str__(self):
        return format_with_error_simple(
            self.val, self.err, self.precision, self.e_notation
        )


class MultiCol:
    def __init__(self, width, val, type="c"):
        self.width = width
        self.val = val
        self.type = type

    def __str__(self):
        return (
            r"\multicolumn{"
            + str(self.width)
            + "}{"
            + str(self.type)
            + "}{"
            + str(self.val)
            + "}"
        )


def get_precision(column, precision_arg):
    if hasattr(precision_arg, "__getitem__"):
        return precision_arg[column]
    else:
        return precision_arg


def texTable(
    table,
    texFormats=None,
    headerLine=1,
    firstColumnSep=False,
    booktab=True,
    siunitx=True,
    precision=2,
    table_width=72,
    gen_label=True,
    reps={},
):
    nreps = dict(default_reps)
    nreps.update(reps)
    st = datetime.datetime.fromtimestamp(time.time()).strftime("%d/%m/%Y at %H:%M:%S")
    res = ""
    if gen_label:
        res += "%generated " + st + " by texTable\n"
    if len(table) < 1:
        raise ValueError("table must have at least one row")
    columnCount = getlen(table[0])
    for index, row in enumerate(table[1:]):
        got = getlen(row)
        if got != columnCount:
            raise ValueError(
                "inconsistent table row width: expected {0}, got {1} in row {2}".format(
                    columnCount, got, index
                )
            )

    # choose format specifiers for columns
    if texFormats is None and siunitx:
        texFormats = []
        max_i_digits, max_f_digits, can_use_fixed_format = 0, 0, True
        for c in range(columnCount):
            for row in table:
                val = getval(row, c)
                val = nreps.get(val, val)
                if isinstance(val, numbers.Integral) or isinstance(val, float):
                    max_i_digits = max(max_i_digits, digit_cnt(val))
                    if isinstance(val, float):
                        max_f_digits = max(max_f_digits, get_precision(c, precision))
                elif isinstance(val, NumVal):
                    can_use_fixed_format = False
            if can_use_fixed_format and (max_i_digits > 0 or max_f_digits > 0):
                texFormats += [
                    "S[table-format={}.{}]".format(max_i_digits, max_f_digits)
                ]
            else:
                texFormats += ["S"]
    elif texFormats is None and not siunitx:
        texFormats = ["c"] * columnCount
    elif len(texFormats) != columnCount:
        raise ValueError("inconsistent format specifier list length")
    fformats = list(texFormats)
    if firstColumnSep:
        fformats[0] = fformats[0] + "|"
    fformats = [f + "\n" for f in fformats]

    # stingify everything
    stringified = np.full((len(table), columnCount), None, dtype=object)
    sizes = np.zeros((len(table), columnCount), dtype=np.int)
    for r, row in enumerate(table):
        c = 0
        for val in row:
            if isinstance(val, NumVal) or isinstance(val, MultiCol):
                try:
                    val = nreps[val.val]
                except KeyError:
                    pass
            else:
                val = nreps.get(val, val)
            if isinstance(val, MultiCol):
                tbwidth = val.width
            else:
                tbwidth = 1
            if isinstance(val, float):
                p = get_precision(c, precision)
                columnFormat = texFormats[c]
                if columnFormat.startswith("S"):
                    formatter = "{:." + str(p) + "g}"
                else:
                    formatter = "{:." + str(p) + "f}"
            elif (
                isinstance(val, numbers.Integral)
                or isinstance(val, NumVal)
                or isinstance(val, MultiCol)
            ):
                formatter = "{}"
            elif val is None or val == "":
                formatter = "{}"
                val = ""
            else:
                formatter = "{}"
                columnFormat = texFormats[c]
                if columnFormat.startswith("S") and tbwidth == 1:
                    val = "{" + str(val) + "}"
            rstr = formatter.format(val)
            sizes[r, c + tbwidth - 1] = len(rstr)
            stringified[r, c + tbwidth - 1] = rstr
            c += tbwidth

    # calculate width for tex output
    multisize = np.zeros(len(table))
    extraPaddingPerCell = 2
    for c in range(columnCount):
        filled = stringified[:, c] != None
        wdh = np.max(sizes[:, c] - multisize)
        multisize += wdh
        sizes[filled, c] = multisize[filled]
        multisize += extraPaddingPerCell
        multisize[filled] = 0

    # output
    seperator = "& "
    sep_r = seperator.rstrip()
    sep_l = seperator[len(sep_r) :]
    row_comment_prefix = " %row "
    res += "\\begin{tabular}{\n" + "".join(fformats) + "}\n"
    if booktab:
        res += "\\toprule\n"
    for r, row in enumerate(stringified):
        if r == headerLine:
            if booktab:
                res += "\\midrule\n"
            else:
                res += "\\hline\n"
        row_res = [
            "{:>{}}".format(e, sizes[r, c]) for c, e in enumerate(row) if e is not None
        ]
        if len(row_res) > 1:
            res += row_res[0] + sep_r
            cur = len(row_res[0]) + len(sep_r)
            for e in row_res[1:-1]:
                w = len(e) + len(seperator)
                if cur + w > table_width:
                    res += "\n" + e + sep_r  # does not fit, start new line first
                    cur = len(e) + len(sep_r)
                else:
                    res += sep_l + e + sep_r
                    cur += w
        last_one = row_res[-1] + "\\\\" + row_comment_prefix + str(r + 1)
        if len(row_res) > 1:
            if cur + len(last_one) + len(sep_l) > table_width:
                res += "\n"  # last one does not fit, start new line
            else:
                res += sep_l
        res += last_one
        res += "\n"
    if booktab:
        res += "\\bottomrule\n"
    res += "\\end{tabular} %end of generated code"
    return res
