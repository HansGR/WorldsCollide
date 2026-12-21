"""builds every final boss with random mixes of the flags that touch enemy scripts or attack values, and says which fail.
usage (from the randomizer's directory): flag_sweep.py ROM MIXES_PER_BOSS [SEED]"""
import sys, random, subprocess, concurrent.futures, os
rom, mixes = sys.argv[1], int(sys.argv[2]); random.seed(sys.argv[3] if len(sys.argv) > 3 else "sweep")
BOSSES = "kefka ultimaro uncleulty grampaluma kingpug czardragon juggernaut negarapa atmorpheus darkunicorn stareater reactorex kijin number060 ctrlaltdel random".split()
def mix():
    flags = []
    scaling = random.choice(["", "-ase %s" % random.choice(["0.5", "1", "2", "3", "5"]), "-asr %s" % random.choice(["0.5", "2", "5"])])
    if scaling: flags.append(scaling)
    for flag, chance in (("-sfb", .5), ("-sed", .5), ("-be", .5), ("-cmd", .5), ("-dgne", .5), ("-wnz", .5), ("-mmnu", .5), ("-pd", .3), ("-rechu", .5), ("-fbhm", .3)):
        if random.random() < chance: flags.append(flag)
    flags.append(random.choice(["", "-bbs", "-bbr"])); flags.append(random.choice(["", "-msl 30", "-msl 99"]))
    flags.append(random.choice(["", "-stl 20", "-stl 50"]))
    return " ".join(f for f in flags if f)
jobs = [(boss, mix()) for boss in BOSSES for _ in range(mixes)]
def build(job):
    boss, flags = job
    out = "/tmp/sweep_%d.smc" % (abs(hash(job)) % 10 ** 9)
    r = subprocess.run([sys.executable, "wc.py", "-i", rom, "-o", out, "-s", "sweep", "-fb", boss] + flags.split(), capture_output = True, text = True)
    ok = r.returncode == 0 and os.path.exists(out)
    if os.path.exists(out): os.remove(out)
    return boss, flags, ok, (r.stderr.strip().splitlines() or [""])[-1]
failed = 0
with concurrent.futures.ThreadPoolExecutor(8) as pool:
    for boss, flags, ok, error in pool.map(build, jobs):
        if not ok: failed += 1; print("FAILED -fb %s %s: %s" % (boss, flags, error), flush = True)
print("%d builds, %d failed" % (len(jobs), failed))
