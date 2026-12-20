import os

PAIR = [None] * 128
for _l in range(97, 123):
    PAIR[_l] = [bytes((_l,)) + str(_c).encode() for _c in range(19)]


def encode_parts(d):
    parts = []
    ap = parts.append
    prev = d[0]
    cnt = 1
    row = PAIR[prev]
    for c in d[1:]:
        if c == prev:
            cnt += 1
        else:
            try:
                ap(row[cnt])
            except IndexError:
                ap(bytes((prev,)) + str(cnt).encode())
            prev = c
            cnt = 1
            row = PAIR[c]
    try:
        ap(row[cnt])
    except IndexError:
        ap(bytes((prev,)) + str(cnt).encode())
    return b"".join(parts)


def block_entry(b):
    runs = []
    prev = b[0]
    cnt = 1
    for c in b[1:]:
        if c == prev:
            cnt += 1
        else:
            runs.append((prev, cnt))
            prev = c
            cnt = 1
    runs.append((prev, cnt))
    if len(runs) == 1:
        return (prev, cnt, b"", prev, cnt, True)
    mid = b"".join(
        PAIR[l][c] if c < 19 else bytes((l,)) + str(c).encode()
        for l, c in runs[1:-1]
    )
    return (runs[0][0], runs[0][1], mid, runs[-1][0], runs[-1][1], False)


def encode_blocks(d):
    cache = {}
    get = cache.get
    parts = []
    ap = parts.append
    tail_l = 0
    tail_c = 0
    n = len(d)
    i = 0
    while i < n:
        b = d[i:i + 256]
        i += 256
        e = get(b)
        if e is None:
            e = block_entry(b)
            cache[b] = e
        hl, hc, mid, tl, tc, single = e
        if single:
            if hl == tail_l:
                tail_c += hc
            else:
                if tail_c:
                    try:
                        ap(PAIR[tail_l][tail_c])
                    except IndexError:
                        ap(bytes((tail_l,)) + str(tail_c).encode())
                tail_l = hl
                tail_c = hc
        else:
            if hl == tail_l:
                cc = tail_c + hc
                try:
                    ap(PAIR[tail_l][cc])
                except IndexError:
                    ap(bytes((tail_l,)) + str(cc).encode())
            else:
                if tail_c:
                    try:
                        ap(PAIR[tail_l][tail_c])
                    except IndexError:
                        ap(bytes((tail_l,)) + str(tail_c).encode())
                ap(PAIR[hl][hc])
            if mid:
                ap(mid)
            tail_l = tl
            tail_c = tc
    if tail_c:
        try:
            ap(PAIR[tail_l][tail_c])
        except IndexError:
            ap(bytes((tail_l,)) + str(tail_c).encode())
    return b"".join(parts)


def main():
    inp = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(inp)[0]
    with open(inp + "/" + name, "rb") as f:
        d = f.read()
    if d.endswith(b"\n"):
        d = d[:-1]
        if d.endswith(b"\r"):
            d = d[:-1]
    if not d:
        result = b""
    elif len(d) >= 8192:
        s = d[:16384]
        distinct = len({s[i:i + 64] for i in range(0, len(s) - 63, 64)})
        result = encode_blocks(d) if distinct <= 40 else encode_parts(d)
    else:
        result = encode_parts(d)
    stem = name[:-3] if name.endswith(".in") else name
    with open(out + "/" + stem + ".out", "wb") as f:
        f.write(result + b"\n")


main()
