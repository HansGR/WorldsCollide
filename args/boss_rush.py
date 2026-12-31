import boss_rush.budget as budget
from boss_rush.plan import DIFFICULTIES, NORMAL_MODE

FLAG = "-brush"

# The flagset -brush stands for (see utils/flag_presets.py: any of these can be
# overridden by giving the flag, or dropped with `-no FLAG`).
#
# Provisional entries, until their Boss Rush replacements exist:
#   -sc1..3     the starting party (to be replaced by the character draft)
#   -lsce etc.  characters + espers scaling (to be replaced by per-chunk scaling)
DEFAULT_FLAGS = [
    ["-open"],
    ["-sc1", "random"], ["-sc2", "random"], ["-sc3", "random"],
    ["-stl", "15"],
    ["-sal"],
    ["-lsce", "2.5"], ["-hmce", "2.5"], ["-xgce", "2.5"],
    ["-msl", "40"],
    ["-sed"],           # dragons are ordinary bosses here: scale them
    ["-dgne"],          # a boss that flees is no boss
    ["-be"],
    ["-nosaves"],
    ["-ssf4"],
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

def flags(args):
    flags = ""

    if args.boss_rush:
        flags += f" {FLAG}"
        if args.boss_rush_difficulty != NORMAL_MODE:
            flags += f" {args.boss_rush_difficulty}"
        if args.boss_rush_chunks != budget.DEFAULT_CHUNKS:
            flags += f" -brc {args.boss_rush_chunks}"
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
