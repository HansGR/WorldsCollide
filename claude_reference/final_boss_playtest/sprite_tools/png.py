import zlib, struct
def read_png(path):
    d = open(path, "rb").read(); assert d[:8] == b"\x89PNG\r\n\x1a\n"
    i = 8; idat = b""; pal = None; trns = None
    while i < len(d):
        n, t = struct.unpack(">I4s", d[i:i+8]); c = d[i+8:i+8+n]; i += 12 + n
        if t == b"IHDR": w, h, bd, ct, _, _, il = struct.unpack(">IIBBBBB", c)
        elif t == b"PLTE": pal = c
        elif t == b"tRNS": trns = c
        elif t == b"IDAT": idat += c
    assert bd == 8 and il == 0, (bd, il)
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ct]; raw = zlib.decompress(idat); stride = w * ch; rows = []; prev = bytearray(stride); p = 0
    for y in range(h):
        f = raw[p]; line = bytearray(raw[p+1:p+1+stride]); p += 1 + stride
        for x in range(stride):
            a = line[x-ch] if x >= ch else 0; b = prev[x]; c = prev[x-ch] if x >= ch else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line); prev = line
    out = []
    for line in rows:
        r = []
        for x in range(w):
            px = line[x*ch:(x+1)*ch]
            if ct == 3: k = px[0]; r.append((pal[3*k], pal[3*k+1], pal[3*k+2], trns[k] if trns and k < len(trns) else 255))
            elif ct == 2: r.append((px[0], px[1], px[2], 255))
            elif ct == 6: r.append(tuple(px))
            elif ct == 0: r.append((px[0],) * 3 + (255,))
            else: r.append((px[0],) * 3 + (px[1],))
        out.append(r)
    return w, h, out
