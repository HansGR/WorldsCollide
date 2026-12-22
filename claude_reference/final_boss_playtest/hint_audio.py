"""the save sound of the hint seller: the audio of the purchase, for comparing two roms. usage: HOME ROM OUT"""
import sys, os, ctypes as C, array
from common import IDLE
from uc_common import boot, start
home, rom_path, out = sys.argv[1:4]
h, nav = boot(home, rom_path, {"hint": [0x84, 0x60, 0xea] * 2 + [0xb2, 0xff, 0x51, 0x02] + IDLE})
import core as core_module
samples = array.array("h")
recording = [False]
def batch(data, frames):
    if recording[0]: samples.extend(data[: frames * 2])
    return frames
cb = core_module.audio_sample_batch_t(batch)
h.core._cb_audio_batch = cb
h.core.lib.retro_set_audio_sample_batch(cb)
start(h, "hint")
for n in range(3):
    h.run(70); h.press("A", hold = 6, wait = 20)
    if n == 1: recording[0] = True          # from the choice on
h.run(240)
samples.tofile(open(out, "wb")); print(len(samples), "samples; gp", h.gp)
