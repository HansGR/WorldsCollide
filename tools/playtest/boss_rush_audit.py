"""Audit the Boss Rush pool: fight every boss in the arena at least once.

Builds nine-chunk seeds (26 pool bosses each) and plays each to the ending
with boss_rush_run.py, until every boss of the pool has been met.  A boss
passes when its battle starts with the planned formation, ends, and the
chunk's script carries on; a seed that stalls or ends in a game over is
charged to the boss it stopped at.

It audits the plumbing (packs, death scripts, the way back to the script),
with the cheating party of boss_rush_run.py: not whether a fight is fair.

    python3 tools/playtest/boss_rush_audit.py vanilla.smc work_dir [max_seeds]

work_dir receives the built seeds and their logs; keep it outside the repository.
"""
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO)
from boss_rush import bosses

FLAGS = ["-brush", "-brc", "9", "-sl", "-wnz", "-srp3"]   # -srp3: Phunbaba 3 joins the pool

def schedule(log_path):
    """The seed's fights in order, by name."""
    names = []
    for line in open(log_path):
        match = re.match(r"Chunk \d+ \(.*?\)\s+(.*)", line)
        if match:
            names += [re.sub(r" \[\d\]$", "", name) for name in match.group(1).strip().split(", ")]
    return names

def play(rom, work_dir, seed):
    """(fights in order, number of them completed, last line of output)"""
    out = os.path.join(work_dir, f"audit_{seed}.smc")
    build = subprocess.run([sys.executable, "wc.py", "-i", rom, "-o", out, "-s", seed] + FLAGS,
                           cwd = REPO, capture_output = True, text = True)
    if build.returncode != 0:
        return [], 0, "build failed: " + build.stderr.strip().splitlines()[-1]

    fights = schedule(os.path.splitext(out)[0] + ".txt")
    run = subprocess.run([sys.executable, os.path.join("tools", "playtest", "boss_rush_run.py"), out],
                         cwd = REPO, capture_output = True, text = True)
    lines = (run.stdout + run.stderr).strip().splitlines()
    started = sum(1 for line in lines if line.startswith("  battle "))
    if lines and lines[-1].startswith("OK"):
        return fights, len(fights), lines[-1]
    return fights, max(started - 1, 0), lines[-1] if lines else "no output"

def main():
    rom, work_dir = sys.argv[1], sys.argv[2]
    max_seeds = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    os.makedirs(work_dir, exist_ok = True)

    pool = [boss.name for boss in bosses.POOL]
    passed = {}     # name -> times fought and won
    failed = {}     # name -> [(seed, what happened)]

    for index in range(max_seeds):
        seed = f"audit{index}"
        fights, completed, last_line = play(rom, work_dir, seed)
        for name in fights[:completed]:
            passed[name] = passed.get(name, 0) + 1
        if completed < len(fights):
            failed.setdefault(fights[completed], []).append((seed, last_line))
        elif not fights:
            failed.setdefault("(no schedule)", []).append((seed, last_line))

        missing = [name for name in pool if name not in passed and name not in failed]
        print(f"{seed}: {completed}/{len(fights)} fights; {len(pool) - len(missing)}/{len(pool)} bosses met", flush = True)
        if not missing:
            break

    print()
    for name in pool:
        boss = bosses.BY_NAME[name]
        result = "FAILED" if name in failed else ("ok" if name in passed else "not met")
        print(f"  {name:<16} {boss.points} pt  {boss.kind:<8} fought {passed.get(name, 0):2d}  {result}")
    for name, events in failed.items():
        for seed, what in events:
            print(f"FAILED {name}: seed {seed}: {what}")

    not_met = [name for name in pool if name not in passed and name not in failed]
    print()
    if failed or not_met:
        print(f"{len(failed)} failed, {len(not_met)} not met")
        sys.exit(1)
    print(f"OK: all {len(pool)} bosses of the pool fought in the arena")

if __name__ == "__main__":
    main()
