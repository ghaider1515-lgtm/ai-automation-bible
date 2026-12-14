# Worked answers

1. A ticket belongs to an identifier namespace. Converting 007 to a number collapses it into 7. We convert the quantity for arithmetic.
2. A quoted comma belongs to the part. A CSV reader interprets quoting. Splitting on every comma invents a column.
3. A bad header obscures the meaning of every row. A quantity of zero breaks a rule for one identified record.
4. The set changes after successful validation. If a rejected row reserved a ticket, its correction would be rejected too.
5. Inspect the path printed by the selected interpreter with `-m pip --version`. It should refer to that project's environment.

## Short exercises

The first item is at position zero. Access the accepted list, then the first dictionary, then units. With the sample the integer is 2. Change record two to a quantity of 4 in a copy. Now four records pass and two need attention. Add 4 to the original six units to get ten.

## Challenge

Run `python3 chapter-11/summary.py`. It prints six records and six accepted units. The counts happen to coincide. Changing the last quantity to 004 raises the units to seven without adding a record. The repeated ticket contributes nothing. If every row is invalid, zero accepted units can coexist with a nonzero record count.
