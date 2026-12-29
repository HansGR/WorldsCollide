"""The final boss: who the last tier of the final battle is (-fb).

Every final boss is final Kefka's enemy, in his formation and with his battle script, made over as
another monster: its looks (giant, where the sprite allows), a name, and whatever of his stats,
script and attacks it changes. final_boss/final_boss.py has what they share, and each has a module
of its own. final_boss/README.md has every boss's battle program and how to add one.

To add one: write its class (final_boss/czar_dragon.py is the shortest example), and add its name
here: to _FINAL_BOSSES for the roster -fb random draws from, or to _EXTENDED_BOSSES for one that
is asked for by name or drawn by -fb randomx (at the end of either: the order decides old random
seeds, and -fb randomx draws from the roster and then the extended catalog).
"""

KEFKA = "kefka"
RANDOM = "random"
RANDOM_EXTENDED = "randomx"            # one of all of them, the extended catalog too

def _kefka():
    from final_boss.final_boss import FinalBoss
    return FinalBoss

def _ultimaro():
    from final_boss.ultimaro import Ultimaro
    return Ultimaro

def _uncle_ulty():
    from final_boss.uncle_ulty import UncleUlty
    return UncleUlty

def _grampaluma():
    from final_boss.grampaluma import Grampaluma
    return Grampaluma

def _king_pug():
    from final_boss.king_pug import KingPug
    return KingPug

def _czar_dragon():
    from final_boss.czar_dragon import CzarDragon
    return CzarDragon

def _juggernaut():
    from final_boss.juggernaut import Juggernaut
    return Juggernaut

def _negarapa():
    from final_boss.negarapa import Negarapa
    return Negarapa

def _atmorpheus():
    from final_boss.atmorpheus import Atmorpheus
    return Atmorpheus

def _star_eater():
    from final_boss.star_eater import StarEater
    return StarEater

def _dark_unicorn():
    from final_boss.dark_unicorn import DarkUnicorn
    return DarkUnicorn

def _reactor_ex():
    from final_boss.reactor_ex import ReactorEX
    return ReactorEX

def _kijin():
    from final_boss.kijin import Kijin
    return Kijin

def _number_060():
    from final_boss.number_060 import Number060
    return Number060

def _ctrl_alt_del():
    from final_boss.ctrl_alt_del import CtrlAltDel
    return CtrlAltDel

def _ziegfried():
    from final_boss.ziegfried import Ziegfried
    return Ziegfried

# name (the -fb value) : its class, imported when it is chosen
_FINAL_BOSSES = {
    KEFKA       : _kefka,
    "ultimaro"  : _ultimaro,
    "uncleulty" : _uncle_ulty,
    "grampaluma": _grampaluma,
    "kingpug"   : _king_pug,
    "czardragon": _czar_dragon,
    "juggernaut": _juggernaut,
    "negarapa"  : _negarapa,
    "atmorpheus": _atmorpheus,
}
NAMES = list(_FINAL_BOSSES)

# the extended catalog: final bosses that can be asked for by name and are never the random one
# (-fb random), only -fb randomx's
_EXTENDED_BOSSES = {
    "darkunicorn": _dark_unicorn,
    "stareater"  : _star_eater,
    "reactorex"  : _reactor_ex,
    "kijin"      : _kijin,
    "number060"  : _number_060,
    "ctrlaltdel" : _ctrl_alt_del,
    "ziegfried"  : _ziegfried,
}
EXTENDED_NAMES = list(_EXTENDED_BOSSES)
ALL_NAMES = NAMES + EXTENDED_NAMES
RANDOM_NAMES = {RANDOM : NAMES, RANDOM_EXTENDED : ALL_NAMES}     # what each random value draws from

# the attacks only final kefka has, which the other final bosses change
OWN_ABILITIES = ("HyperDrive", "Goner")
# the other attack slots the final bosses remake: attacks no script, sketch, control, rage or
# ability tier has (final kefka's revenger, and two the game never uses)
FREE_SLOTS = ("Revenger", "Confusion", "Clear")

_final_boss = None

def own_abilities():
    # with -fb (any final boss but the default: a random one may be kefka), the final boss's attacks
    # are his alone: no other enemy gets them from ability scaling (they are taken out of its tiers,
    # data/enemy_script_custom_commands.py, which would otherwise tell a random final boss apart
    # before the battle), and with -sfb his own are not scaled into others
    # (data/enemy_script_abilities.py)
    import args
    return OWN_ABILITIES if args.final_boss != KEFKA else ()

def get():
    # the seed's final boss. the first call chooses it (so that a random one is chosen at the same
    # point of every roll of a seed), which is when the enemies are modified
    global _final_boss
    if _final_boss is None:
        import args
        name = args.final_boss
        if name in RANDOM_NAMES:
            import random
            name = random.choice(RANDOM_NAMES[name])
        _final_boss = {**_FINAL_BOSSES, **_EXTENDED_BOSSES}[name]()()
    return _final_boss
