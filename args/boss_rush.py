import boss_rush.budget as budget
from boss_rush.plan import DIFFICULTIES, NORMAL_MODE
from boss_rush.affixes import CHANCE as AFFIX_CHANCE

FLAG = "-rush"

# The flagset -rush stands for (see utils/flag_presets.py: any of these can be
# overridden by giving the flag, or dropped with `-no FLAG`).
#
# Provisional entries, until their Boss Rush replacements exist:
#   -sc1..3     the starting party (to be replaced by the character draft)
FIRST_CHUNK_LEVEL = 15
LAST_CHUNK_LEVEL = 40
DEFAULT_FLAGS = [
    ["-open"],
    ["-sc1", "random"], ["-sc2", "random"], ["-sc3", "random"],
    ["-stl", str(FIRST_CHUNK_LEVEL)],
    ["-sal"],
    # boss level, hp/mp and exp/gp by chunk: from the first chunk's level to -msl
    ["-lsbr", str(FIRST_CHUNK_LEVEL)], ["-hmbr", str(FIRST_CHUNK_LEVEL)], ["-xgbr", str(FIRST_CHUNK_LEVEL)],
    ["-msl", str(LAST_CHUNK_LEVEL)],
    ["-sed"],           # dragons are ordinary bosses here: scale them
    ["-dgne"],          # a boss that flees is no boss
    ["-mmnu"],          # a parting Ultima would end the whole chunk, not one fight
    ["-wnz"],           # nor does anyone hide inside the party
    ["-be"],
    ["-nosaves"],
    ["-ssf4"],          # vendors buy at a quarter
    ["-sli"],           # and sell what they have once
    ["-npi"],           # everything has its price

    # ---- how the game plays: what a usual Worlds Collide flagset sets (nothing here scales or
    # pays, and nothing decides what the mode's own drafts, vendors, vault and awards hold)
    # characters and their commands
    ["-com", "98989898989898989898989898"], ["-rec", "28.27"],
    ["-csrp", "80", "125"],
    ["-eu"],
    ["-fst"], ["-brl"],
    ["-lmprp", "75", "125"], ["-lel"],
    ["-rnl"], ["-rnc"],
    ["-das"], ["-dda"], ["-dns"],
    ["-sch"], ["-scis"],
    ["-sto", "2"],
    # bosses
    ["-bnu"], ["-cmd"],
    # magic
    ["-esr", "2", "5"], ["-elrt"], ["-ebr", "82"], ["-emprp", "75", "125"], ["-emi"],
    ["-nm1", "random"], ["-rnl1"], ["-rns1"], ["-nm2", "random"], ["-rnl2"], ["-rns2"], ["-nmmi"],
    ["-mmprp", "75", "125"],
    ["-u254"],
    # equipment
    ["-ieor", "38"], ["-ieror", "38"],
    ["-csb", "7", "15"], ["-mca"], ["-stra"], ["-saw"],
    ["-nmc"], ["-noshoes"], ["-nfps"],
    # the game's own bugs (-fvd: or a boss that "starts with Clear" would fall to a Doom)
    ["-fs"], ["-fe"], ["-fvd"], ["-fr"], ["-fj"], ["-fbs"], ["-fedc"], ["-fc"],
    # display
    ["-ond"], ["-frw"],
]

def name():
    return "Boss Rush"

def parse(parser):
    boss_rush = parser.add_argument_group("Boss Rush")
    boss_rush.add_argument(FLAG, "--boss-rush", nargs = "?", const = NORMAL_MODE, default = None,
                           choices = DIFFICULTIES, metavar = "DIFFICULTY",
                           help = "Boss Rush mode: the whole game is a tournament in the Coliseum, "
                                  "fought in chunks of three bosses. Brings its own default flags, "
                                  "which other flags override. DIFFICULTY: %(choices)s. Default: %(const)s")
    boss_rush.add_argument("-brc", "--boss-rush-chunks", type = int, default = budget.DEFAULT_CHUNKS,
                           choices = range(budget.MIN_CHUNKS, budget.MAX_CHUNKS + 1), metavar = "COUNT",
                           help = f"Boss Rush: number of combat chunks, the final one included "
                                  f"[{budget.MIN_CHUNKS}-{budget.MAX_CHUNKS}]. Default: %(default)s")
    boss_rush.add_argument("-bra", "--boss-rush-affixes", type = int, default = None,
                           choices = range(0, 101), metavar = "PERCENT",
                           help = "Boss Rush: chance of each boss having an affix, a random buff announced "
                                  "before the fight [0-100]. Default: by the difficulty "
                                  f"({', '.join(f'{mode} {percent}' for mode, percent in AFFIX_CHANCE.items())})")
    boss_rush.add_argument("-braf", "--boss-rush-final-affixes", action = "store_true",
                           help = "Boss Rush: the bosses of the final chunk may have affixes too "
                                  "(not the final boss himself)")
    boss_rush.add_argument("-no", "--no-default", dest = "preset_removed", action = "append", default = [],
                           metavar = "FLAG",
                           help = "Drop one of the default flags a mode flag brings, named without its dash "
                                  "(e.g. -no dgne). May be given more than once")

def preset(parser, argv):
    """Add the Boss Rush flagset to the command line (called before argparse runs)."""
    if FLAG not in argv and "--boss-rush" not in argv:
        return argv
    from utils.flag_presets import expand
    return expand(parser, argv, DEFAULT_FLAGS)

def process(args):
    args.boss_rush_difficulty = args.boss_rush
    args.boss_rush = args.boss_rush is not None

    if not args.boss_rush:
        for flag, value in (("-lsbr", args.level_scaling_boss_rush), ("-hmbr", args.hp_mp_scaling_boss_rush),
                            ("-xgbr", args.xp_gp_scaling_boss_rush)):
            if value is not None:
                args.parser.error(f"{flag} scales by Boss Rush chunk: it needs {FLAG}")
        if args.boss_rush_affixes is not None or args.boss_rush_final_affixes:
            args.parser.error(f"-bra and -braf are about Boss Rush affixes: they need {FLAG}")

def flags(args):
    flags = ""

    if args.boss_rush:
        flags += f" {FLAG}"
        if args.boss_rush_difficulty != NORMAL_MODE:
            flags += f" {args.boss_rush_difficulty}"
        if args.boss_rush_chunks != budget.DEFAULT_CHUNKS:
            flags += f" -brc {args.boss_rush_chunks}"
        if args.boss_rush_affixes is not None:
            flags += f" -bra {args.boss_rush_affixes}"
        if args.boss_rush_final_affixes:
            flags += " -braf"
        # the removed defaults have to be in the flag string, or giving the
        # string back to the randomizer would add them again
        for flag in args.preset_removed:
            flags += f" -no {flag.lstrip('-')}"

    return flags

def options(args):
    if not args.boss_rush:
        return [("Boss Rush", False, "boss_rush")]
    return [
        ("Boss Rush", args.boss_rush_difficulty.capitalize(), "boss_rush"),
        ("Chunks", args.boss_rush_chunks, "boss_rush_chunks"),
        ("Affix Chance", f"{AFFIX_CHANCE[args.boss_rush_difficulty] if args.boss_rush_affixes is None else args.boss_rush_affixes}%",
         "boss_rush_affixes"),
        ("Final Affixes", args.boss_rush_final_affixes, "boss_rush_final_affixes"),
    ]

def menu(args):
    if not args.boss_rush:
        return None     # no menu lines: seeds without the mode are byte for byte what they were
    return (name(), options(args))

def log(args):
    from log import format_option
    log = [name()]

    entries = options(args)
    for entry in entries:
        log.append(format_option(*entry))

    return log
