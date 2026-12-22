"""the fanatics tower hint seller: called from the game's start with 120000 gp. usage: HOME ROM SHOTDIR [FIELD]"""
import sys, os, ctypes as C
from common import IDLE
from uc_common import boot, start
home, rom_path, shots = sys.argv[1:4]
give = [0x84, 0x60, 0xea] * (2 if os.environ.get("GP", "1") == "1" else 0)
tower = [0x6b, 0x6a, 0x01, 0x02, 0x05, 0x80, 0x96, 0x5c] if os.environ.get("TOWER") else []
h, nav = boot(home, rom_path, {"hint": give + tower + [0xb2, 0xff, 0x51, 0x02] + IDLE})
from core import RETRO_MEMORY_SAVE_RAM
sram = (C.c_ubyte * h.core.lib.retro_get_memory_size(RETRO_MEMORY_SAVE_RAM)).from_address(h.core.lib.retro_get_memory_data(RETRO_MEMORY_SAVE_RAM))
w = h.core.wram
BOOK = 0x1d9
def state(tag):
    markers = [sram[0x1ff8 + i] | (sram[0x1ff9 + i] << 8) for i in (0, 2, 4, 6)]
    files = []
    for f in range(3):
        block = bytes(sram[f * 0xa00 : (f + 1) * 0xa00])
        files.append("gp %d book %d sum %s map %03x pos %s" % (int.from_bytes(block[0x260:0x263], "little"), (block[0x880 + BOOK // 8] >> (BOOK % 8)) & 1,
                     "ok" if sum(block[:0x9fe]) & 0xffff == int.from_bytes(block[0x9fe:], "little") else "BAD", int.from_bytes(block[0x964:0x966], "little") & 0x1ff, block[0x9c0:0x9c2].hex()))
    print(tag, "| gp", h.gp, "book", int(h.event_bit(BOOK)), "map %03x" % h.map_id, "xy", h.party_xy, "| markers", ["%04x" % m for m in markers], "|", files)
state("start")
start(h, "hint")
for n in range(int(os.environ.get("PRESSES", "14"))):
    h.run(70); h.screenshot("%s/h%02d.png" % (shots, n)); state("press %d" % n)
    h.press("A", hold = 6, wait = 20)
h.run(120); h.screenshot("%s/h_end.png" % shots); state("after")
if os.environ.get("RESET"):
    h.core.write_u16(0x1860, 5)        # the gold in memory is lost with the reset
    h.core.lib.retro_reset()
    for _ in range(30):
        h.press('START', hold=6, wait=60)
    h.press('A', hold=8, wait=180)
    h.screenshot("%s/load0.png" % shots)
    h.press('DOWN', hold=6, wait=30)
    h.press('A', hold=8, wait=180)
    h.screenshot("%s/load1.png" % shots)
    h.press('A', hold=8, wait=180)
    h.run(600)
    h.screenshot("%s/load2.png" % shots); state("loaded")
    if os.environ.get("TALK"):
        h.press('UP', hold=10, wait=30)
        h.press('A', hold=6, wait=90)
        h.screenshot("%s/talk0.png" % shots)
        h.press('A', hold=6, wait=90); h.screenshot("%s/talk1.png" % shots)
        h.press('A', hold=6, wait=90); h.screenshot("%s/talk2.png" % shots)
        h.press('A', hold=6, wait=90); h.screenshot("%s/talk3.png" % shots)
        state("talked")
