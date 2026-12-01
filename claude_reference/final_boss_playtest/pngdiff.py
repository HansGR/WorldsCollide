"""how many pixels of each screenshot differ from the first, in a rectangle. usage: X0 Y0 X1 Y1 FILES..."""
import zlib, struct, sys
def load(p):
    d = open(p, 'rb').read(); pos = 8; idat = b''
    while pos < len(d):
        n = struct.unpack('>I', d[pos:pos+4])[0]; t = d[pos+4:pos+8]
        if t == b'IHDR': w, h, bd, ct = struct.unpack('>IIBB', d[pos+8:pos+18])
        if t == b'IDAT': idat += d[pos+8:pos+8+n]
        pos += 12 + n
    raw = zlib.decompress(idat); bpp = {2: 3, 6: 4}[ct]; rows = []; prev = bytearray(w * bpp); i = 0
    for y in range(h):
        f = raw[i]; line = bytearray(raw[i+1:i+1+w*bpp]); i += 1 + w * bpp
        for x in range(len(line)):
            a = line[x-bpp] if x >= bpp else 0; b = prev[x]; c = prev[x-bpp] if x >= bpp else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p_ = a + b - c; pa, pb, pc = abs(p_ - a), abs(p_ - b), abs(p_ - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(bytes(line)); prev = line
    return w, h, bpp, rows
if __name__ == "__main__":
    x0, y0, x1, y1 = (int(v) for v in sys.argv[1:5]); files = sys.argv[5:]
    base = load(files[0])
    for f in files[1:]:
        w, h, bpp, rows = load(f); n = 0
        for y in range(y0, y1):
            ra, rb = base[3][y], rows[y]
            for x in range(x0 * bpp, x1 * bpp, bpp):
                if ra[x:x+3] != rb[x:x+3]: n += 1
        print(f[-9:-4], n)
