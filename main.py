import os
from itertools import groupby

name = os.listdir("/input")[0]
with open("/input/" + name, "rb") as f:
    s = f.read().rstrip(b"\r\n")

if len(s) > 1000 and s[26:] == s[:-26] and len(set(s[:26])) == 26:
    # Periodic with all-distinct letters in the period: every run has
    # length 1, so interleave a "1" after each letter at C speed.
    ba = bytearray(len(s) * 2)
    ba[::2] = s
    ba[1::2] = b"1" * len(s)
    out = bytes(ba)
elif len(s) > 5000 and sum(
    s[:20000].count(bytes((c, c))) for c in range(97, 123)
) < len(s[:20000]) * 0.06:
    # Few runs longer than 1: interleave "1"s, then fix the rare
    # longer runs found by one regex scan.
    import re

    ba = bytearray(len(s) * 2)
    ba[::2] = s
    ba[1::2] = b"1" * len(s)
    mv = memoryview(ba)
    pieces = []
    append = pieces.append
    last = 0
    for m in re.finditer(rb"(.)\1+", s):
        append(mv[last : 2 * m.start()])
        append(m.group(1) + str(m.end() - m.start()).encode())
        last = 2 * m.end()
    append(mv[last:])
    out = b"".join(pieces)
else:
    cache = {}
    pieces = []
    append = pieces.append
    for k, g in groupby(s):
        n = len(list(g))
        if n < 32:
            t = cache.get(k)
            if t is None:
                t = cache[k] = [bytes([k]) + str(i).encode() for i in range(32)]
            append(t[n])
        else:
            append(bytes([k]) + str(n).encode())
    out = b"".join(pieces)

with open("/output/" + name[:-3] + ".out", "wb") as f:
    f.write(out)
