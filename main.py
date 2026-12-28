"""Count CSV fields per line using the brief's quote scanner.

Input: the only file in /input, named <id>.in.
Output: /output/<id>.out with one decimal field count per input line.
Lines end at LF only; every line, including the last, is LF-terminated.
Only U+002C (comma) and U+0022 (double-quote) are special, so the work
is done on raw bytes: UTF-8 multibyte sequences never contain those
byte values, and BOM/NUL/other separators pass through untouched.
"""

import os


def count_fields(line):
    """Field count of one line (without its LF) under the scanner.

    The flag starts off. A double-quote toggles it, except that a
    double-quote immediately followed by another double-quote while
    inside quotes consumes both as one literal quote and leaves the
    flag on. A comma while the flag is off is a field boundary.
    """
    # Fast equivalent of walking the scanner byte by byte: a doubled
    # quote inside quotes leaves the flag on, and toggling twice for
    # the pair would too -- with no comma between the adjacent quotes,
    # the two readings never disagree about any comma. So a comma is
    # a boundary exactly when an even number of double-quotes precede
    # it, i.e. when it sits in an even-indexed piece of the line split
    # at double-quotes. Splitting and counting are C-level byte work,
    # which keeps 1 MB lines and 500k-line files well inside the caps.
    if b'"' not in line:
        return line.count(b",") + 1
    pieces = line.split(b'"')
    commas = 0
    for piece in pieces[::2]:
        commas += piece.count(b",")
    return commas + 1


def main():
    names = sorted(name for name in os.listdir("/input") if name.endswith(".in"))
    name = names[0]
    with open(os.path.join("/input", name), "rb") as handle:
        data = handle.read()
    lines = data.split(b"\n")
    if lines and lines[-1] == b"":
        lines.pop()  # the trailing LF ends the last line; no line follows it
    count = count_fields
    out = b"".join(b"%d\n" % count(line) for line in lines)
    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", name[:-3] + ".out"), "wb") as handle:
        handle.write(out)


if __name__ == "__main__":
    main()
