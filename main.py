"""Fastest run-length encoder.

Reads the single input file (one line of lowercase letters) and writes
its run-length encoding: every maximal run becomes the letter followed
by the run length in decimal, e.g. aaabbc -> a3b2c1.

Strategy, chosen by the shape of the input:
  * a single run is answered directly;
  * a period-26 line whose first 26 letters are all distinct has only
    runs of length 1, so "1" is interleaved after every letter;
  * a line with few doubled letters (judged on a 20k sample) is also
    interleaved with "1"s, then the rare runs longer than 1 are
    collapsed by one regular-expression substitution;
  * anything else goes through itertools.groupby, with a lazily built
    table of letter+count pieces for counts below 32.
"""

import os


def encode(data):
    n = len(data)
    if n == 0:
        return b""
    if n == 1:
        return data + b"1"
    if data == data[:1] * n:
        return data[:1] + str(n).encode()

    # Two shapes have only runs of length 1, so "1" interleaved after
    # every letter is already the answer: a two-letter alternation
    # (gated on a 64-letter sample so other inputs pay no full-length
    # comparison), and a period-26 line whose first 26 letters are all
    # distinct (no two neighbours equal, even across the boundary).
    if n >= 66 and data[0] != data[1] and data[2:66] == data[:64] \
            and data[2:] == data[:-2]:
        out = bytearray(2 * n)
        out[0::2] = data
        out[1::2] = b"1" * n
        return bytes(out)
    if n >= 26 and len(set(data[:26])) == 26 and data[26:] == data[:-26]:
        out = bytearray(2 * n)
        out[0::2] = data
        out[1::2] = b"1" * n
        return bytes(out)

    # Judge doubled-letter density on a sample.  Counting each doubled
    # letter with bytes.count is C-speed; non-overlapping counts slightly
    # understate long runs, which is fine for a density estimate.
    sample = data[:20000]
    doubles = 0
    for c in range(97, 123):
        doubles += sample.count(bytes((c, c)))
    if doubles * 13 < len(sample):
        # Mostly runs of 1: interleave "1" after each letter, then fix
        # the rare longer runs.  A run of k copies of a letter looks
        # like a1a1a1... in the interleaved text and collapses to ak.
        # ([1] keeps the backreference from reading as group 11.)
        import re

        out = bytearray(2 * n)
        out[0::2] = data
        out[1::2] = b"1" * n
        return re.sub(
            rb"([a-z])1(?:\1[1])+",
            lambda m: m.group(1) + str(len(m.group(0)) // 2).encode(),
            bytes(out),
        )

    # General case: group equal neighbours.  Pieces for counts below
    # 32 are cached in a table built lazily, one row per letter seen;
    # longer counts are formatted on the spot.
    from itertools import groupby

    table = [None] * 26
    parts = []
    append = parts.append
    for letter, group in groupby(data):
        count = len(list(group))
        if count < 32:
            row = table[letter - 97]
            if row is None:
                row = [bytes((letter,)) + str(i).encode() for i in range(32)]
                table[letter - 97] = row
            append(row[count])
        else:
            append(bytes((letter,)) + str(count).encode())
    return b"".join(parts)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    # Strip whatever line end is present (LF, CR LF or none) so it is
    # never counted as a run.
    if data.endswith(b"\n"):
        data = data[:-1]
        if data.endswith(b"\r"):
            data = data[:-1]
    elif data.endswith(b"\r"):
        data = data[:-1]
    answer = encode(data)
    with open(os.path.join(out_dir, stem + ".out"), "wb") as f:
        f.write(answer)
        f.write(b"\n")


if __name__ == "__main__":
    main()
