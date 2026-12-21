import sys
src, dst = sys.argv[1:3]
rom = bytearray(open(src, 'rb').read()); at = 0x30ff00
assert all(b == 0xff for b in rom[at:at + 0x100])
for n, spec in enumerate(sys.argv[3:], 1):
    s, size = (int(v, 16) for v in spec.split(':'))
    orig = bytes(rom[s:s + size])
    stub = bytes([0x08, 0xe2, 0x20, 0x48, 0xa9, 0xa0 + n, 0x8f, n, 0x1e, 0x7e, 0x68, 0x28]) + orig + b'\x6b'
    rom[at:at + len(stub)] = stub; snes = 0xc00000 + at
    rom[s:s + size] = bytes([0x22, snes & 0xff, (snes >> 8) & 0xff, snes >> 16]) + b'\xea' * (size - 4); at += len(stub)
open(dst, 'wb').write(rom)
