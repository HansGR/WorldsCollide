"""a star eater seed in which star eater does nothing after calling its spirits, to count what the spirits do.
run from a WorldsCollide checkout with wc.py's arguments"""
import sys, os
sys.path.insert(0, os.getcwd())
import args
from final_boss.star_eater import StarEater
original = StarEater.scripts_mod
def scripts_mod(self, scripts):
    original(self, scripts)
    import data.enemy_script_commands as ai
    ins = scripts.get_script(self.ENEMY).instructions
    first = ins.index(ai.EndIf()); end = ins.index(ai.EndMainLoop())
    del ins[first + 1 : end]
StarEater.scripts_mod = scripts_mod
import runpy; runpy.run_path("wc.py", run_name = "__main__")
