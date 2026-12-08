"""a dark unicorn seed whose first turn above 53% is ice 3, muddle, mute and doom, to watch the reflect rule.
run from a WorldsCollide checkout with wc.py's arguments"""
import sys, os
sys.path.insert(0, os.getcwd())
import args
from final_boss.dark_unicorn import DarkUnicorn
original = DarkUnicorn.scripts_mod
def scripts_mod(self, scripts):
    original(self, scripts)
    import data.enemy_script_commands as ai
    from data.spell_names import name_id
    ins = scripts.get_script(self.ENEMY).instructions
    at = max(i for i, x in enumerate(ins[:ins.index(ai.EndMainLoop())]) if x == ai.Spell(name_id["R.Polarity"]) and isinstance(ins[i + 1], ai.RandomAttack))
    ins[at:at] = [ai.Spell(name_id[n]) for n in ("Ice 3", "Muddle", "Mute", "Doom")] + [ai.EndTurn()]
DarkUnicorn.scripts_mod = scripts_mod
import runpy; runpy.run_path("wc.py", run_name = "__main__")
