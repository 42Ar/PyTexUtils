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


from texTable import texTable, MultiCol, NumVal

rows = [["$n$", "$n^2$"]] + \
       [[n, n**2] for n in range(3)]
print(texTable(rows, booktab=False, siunitx=False))

print("\n")

rows = [["", MultiCol(2, "multicol")],
        ["$n$", "$1/n$", "$n/2$"]] + \
       [[n, 1/n, n/2] for n in range(1, 10)]
print(texTable(rows, header_line=2, first_col_sep=True))

print("\n")

rows = [["$t$", "$U(t)$"],
        [1, NumVal(1.2, 0.3)],
        [2, NumVal(2, 1)],
        [3, NumVal(25, 21)],
        [4, NumVal(252e12, 2e11)]]
print(texTable(rows))
