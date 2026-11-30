"""emulator helpers: boot a rom with small event scripts written at CA/0490"""
import os, sys, tempfile
from common import IDLE, SCRIPT_AREA

def boot(home, rom_path, scripts):
    sys.path.insert(0, home)
    from tools.playtest.harness import Harness
    from tools.playtest import navigate
    rom = bytearray(open(rom_path, "rb").read())
    at, where = SCRIPT_AREA, {}
    for name, script in scripts.items():
        assert not any(rom[at : at + len(script)]), "script area in use"
        where[name] = 0xc00000 + at
        rom[at : at + len(script)] = bytes(script)
        at += len(script)
    patched = os.path.join(tempfile.mkdtemp(), "uc.smc")
    open(patched, "wb").write(rom)
    h = Harness(patched)
    h.boot_to_game_start()
    navigate.wait_for_control(h)
    h.where = where
    return h, navigate

def start(h, name):
    h.core.run_until(lambda core: (core.wram[0xe5] | core.wram[0xe6] << 8 | core.wram[0xe7] << 16) == 0xca0000 and core.wram[0xe8] == 0,
                     timeout = 6000, step = 10)
    address = h.where[name]
    w = h.core.wram
    w[0xe5], w[0xe6], w[0xe7] = address & 0xff, (address >> 8) & 0xff, address >> 16
