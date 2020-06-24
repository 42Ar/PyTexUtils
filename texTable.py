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

def si_str(*units):
    return ("".join(["\\" + (unit if isinstance(unit, str) else (unit[0] + "^{" + str(unit[1]) + "}")) for unit in units]))

def si(*units):
    return "\\si{" + si_str(*units) + "}"

def SI(val, *units):
    return "\\SI{" + str(val) + "}{" + si_str(*units) + "}"

def simple_sym_def(sym, unit):
    return ("$" + sym + r" \rm{\quad in \quad " + unit + "}$") if not unit is None else ("$" + sym + "$")

def sym_def(sym, *units):
    return ("$" + sym + r" \quad in \quad " + si(*units) + "$") if len(units) > 0 else ("$" + sym + "$")

def getlen(row):
    return sum(map(lambda v: v[1] if isinstance(v, tuple) else 1, row))

def getval(row, index):
    cnt = 0
    for v in row:
        if isinstance(v, tuple):
            cnt += v[1]
        elif cnt == index:
            return v
        elif cnt > index:
            break
        else:
            cnt += 1
    return None

def texTable(table, texFormats=None, headerLine=1, firstColumnSep=False, booktab=True, precision=2, tablewidth=70):
    st = datetime.datetime.fromtimestamp(time.time()).strftime('%d/%m/%Y at %H:%M:%S')
    res = "%generated " + st + " by texTable\n"
    if len(table) < 1:
        raise ValueError("table must have at least one row")
    columnCount = getlen(table[0])
    for index, row in enumerate(table[1:]):
        got = getlen(row)
        if got != columnCount:
            raise ValueError("inconsistent table row width: expected {0}, got {1} in row {2}".format(columnCount, got, index))

    #choose format specifiers for columns
    if texFormats == None:
        texFormats = []
        for c in range(columnCount):
            allints = True
            intdigits = 0
            for row in table:
                val = getval(row, c)
                if val == None or isinstance(val, str):
                    continue
                elif isinstance(val, numbers.Integral):
                    if abs(val) < 5:
                        initigits = 1
                    else:
                        intdigits = max(intdigits, int(math.ceil(math.log10(abs(val)))))
                else:
                    allints = False
                    break
            if allints and intdigits > 0:
                texFormats += ["S[table-format=" + str(intdigits) + "]"]
            else:
                texFormats += ["S"]
    elif len(texFormats) != columnCount:
        raise ValueError("inconsistent format specifier list length")
    fformats = list(texFormats)
    if firstColumnSep:
        fformats[0] = fformats[0] + "|"
    fformats = [f + "\n" for f in fformats]

    #stingify everything
    stringified = np.full((len(table), columnCount), None, dtype=object)
    sizes = np.zeros((len(table), columnCount), dtype=np.int)
    for r, row in enumerate(table):
        c = 0
        for e in row:
            if isinstance(e, tuple):
                tbwidth = e[1]
                val = e[0]
            else:
                tbwidth = 1
                val = e
            if isinstance(val, float):
                if hasattr(precision, '__getitem__'):
                    p = precision[c]
                else:
                    p = precision
                formatter = "{:." + str(p) + "f}"
            elif isinstance(val, numbers.Integral):
                formatter = "{}"
            else:
                formatter = "{}"
                columnFormat = texFormats[c]
                if columnFormat.startswith("S") and tbwidth == 1:
                    val = "{" + str(val) + "}"
            rstr = formatter.format(val)
            sizes[r, c + tbwidth - 1] = len(rstr)
            stringified[r, c + tbwidth - 1] = rstr
            c += tbwidth

    #calculate width for tex output
    multisize = np.zeros(len(table))
    extraPaddingPerCell = 2
    for c in range(columnCount): 
        filled = stringified[:, c] != None
        wdh = np.max(sizes[:, c] - multisize)
        multisize += wdh
        sizes[filled, c] = multisize[filled]
        multisize += extraPaddingPerCell
        multisize[filled] = 0

    #output
    res += "\\begin{tabular}{\n" + "".join(fformats) + "}\n"
    if booktab:
        res += "\\toprule\n"
    for r, row in enumerate(stringified):
        if r == headerLine:
            if booktab:
                res += "\\midrule\n"
            else:
                res += "\\hline\n"
        rowRes = []
        for c, e in enumerate(row):
            if e != None:
                rowRes += ["{:>{}}".format(e, sizes[r, c])]
        res += "& ".join(rowRes)
        res += "\\\\"
        res += " %row " + str(r + 1)
        res += "\n"
    if booktab:
        res += "\\bottomrule\n"
    res += "\\end{tabular} %end of generated code"
    return res
