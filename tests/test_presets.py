import argparse
import os
import subprocess
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def parse_flags(*flags):
    return subprocess.run(
        [sys.executable, os.path.join("args", "arguments.py"), "-i", "rom.smc", *flags],
        cwd = REPO_ROOT, capture_output = True, text = True, timeout = 60,
    )

from utils import flag_presets as presets

def make_parser():
    parser = argparse.ArgumentParser()
    parser.add_argument("-mode", "--mode-flag", action = "store_true")
    parser.add_argument("-lvl", "--level", type = int)
    parser.add_argument("-ns", "--no-saves", action = "store_true")
    parser.add_argument("-no", dest = "removed", action = "append", default = [])
    exclusive = parser.add_mutually_exclusive_group()
    exclusive.add_argument("-open", action = "store_true")
    exclusive.add_argument("-cg", action = "store_true")
    return parser

DEFAULTS = [["-open"], ["-lvl", "15"], ["-ns"]]

class TestExpand(unittest.TestCase):
    def expand(self, *argv):
        return presets.expand(make_parser(), list(argv), DEFAULTS)

    def test_all_defaults_are_added(self):
        self.assertEqual(self.expand("-mode"), ["-mode", "-open", "-lvl", "15", "-ns"])

    def test_given_flag_wins(self):
        expanded = self.expand("-mode", "-lvl", "30")
        self.assertEqual(expanded.count("-lvl"), 1)
        self.assertEqual(make_parser().parse_args(expanded).level, 30)

    def test_long_option_counts_as_given(self):
        self.assertEqual(self.expand("-mode", "--level", "30").count("-lvl"), 0)

    def test_exclusive_partner_blocks_default(self):
        expanded = self.expand("-mode", "-cg")
        self.assertNotIn("-open", expanded)
        make_parser().parse_args(expanded)      # no "not allowed with" error

    def test_no_removes_a_default(self):
        expanded = self.expand("-mode", "-no", "ns")
        self.assertEqual(expanded.count("-ns"), 0)
        args = make_parser().parse_args(expanded)
        self.assertFalse(args.no_saves)
        self.assertEqual(args.removed, ["ns"])

    def test_no_accepts_the_dash(self):
        self.assertEqual(presets.removed_flags(["-no", "ns", "-no", "lvl"]), ["-ns", "-lvl"])

    def test_unknown_default_is_an_error(self):
        with self.assertRaises(ValueError):
            presets.expand(make_parser(), ["-mode"], [["-nonsense"]])

class TestBossRushDefaults(unittest.TestCase):
    def test_every_default_is_a_real_flag(self):
        # the whole argument parser, without touching sys.argv or a rom
        # (in a subprocess: importing the args package parses the command line)
        flags = parse_flags("-rush").stdout
        for default in ("-open", "-stl 15", "-nosaves", "-dgne", "-rush", "-mmnu", "-wnz",
                        "-lsbr 15", "-hmbr 15", "-xgbr 15", "-msl 40", "-ssf4", "-sli", "-npi",
                        # how a usual flagset plays
                        "-com 98989898989898989898989898", "-rec 28.27", "-csrp 80 125", "-eu", "-sch", "-sto 2",
                        "-esr 2 5", "-elrt", "-ebr 82", "-nm1 random", "-nm2 random", "-ieor 38", "-ieror 38",
                        "-u254", "-nfps", "-fs", "-fe", "-fvd", "-fr", "-fj", "-fbs", "-fedc", "-fc"):
            self.assertIn(default, flags)

    def test_the_preset_pays_and_scales_nothing_of_its_own(self):
        # what a chunk pays and what the bosses are is the mode's own arithmetic (boss_rush/economy.py, scaling.py)
        flags = " " + parse_flags("-rush").stdout.strip() + " "
        for flag in ("-xpm", "-gpm", "-mpm", "-nxppd", "-lsced", "-hmced", "-xgced", "-ase", "-gp", "-si"):
            self.assertNotIn(f" {flag} ", flags)

    def test_overrides_and_removals_round_trip(self):
        flags = parse_flags("-rush", "hard", "-brc", "5", "-cg", "-stl", "20", "-no", "dgne").stdout.strip()
        self.assertIn("-rush hard -brc 5 -no dgne", flags)
        self.assertIn("-cg", flags)
        self.assertNotIn("-open", flags)
        self.assertIn("-stl 20", flags)
        self.assertNotIn("-stl 15", flags)
        self.assertNotIn(" -dgne", flags)

        # the flag string a seed logs builds the same seed again
        again = parse_flags(*flags.split()).stdout.strip()
        self.assertEqual(again, flags)

    def test_without_the_mode_flag_nothing_changes(self):
        self.assertEqual(parse_flags().stdout.strip(), parse_flags("-brc", "7").stdout.strip())
        self.assertNotIn("-rush", parse_flags().stdout)

if __name__ == "__main__":
    unittest.main()
