# Final boss playtest tooling

Scratch tools for the final boss work on branch `final-boss`, kept here so a reset of the cloud
container does not lose them (it did once, 2026-11-30). They are not part of the randomizer. The
vanilla ROM is never committed: ask for it to be uploaded again.

## A playtest seed

`uc_playtest_seed.py` is `wc.py` with one addition: an NPC on the airship deck (map 0x06, at 15, 4)
who heals the party and starts the final boss's fight (the last tier alone, on its own background,
with no game over). Run it from a checkout of `final-boss` with `wc.py`'s arguments:

```sh
cd <final-boss checkout>
python3 <here>/uc_playtest_seed.py -i vanilla.smc -o final_boss_playtest_<boss>.smc \
    -s fbplaytest $(cat <here>/flags_playtest.txt) -fb <boss>
```

`flags_playtest.txt` is the testing seed's flags (a level 45 party of Terra, Locke, Celes and
Edgar, with weapons, armor and items from `-si`, and all 54 spells learned: the first objective, `-oa 31.54.54.0.0`, is "learn 54 spells" with no condition, so it is done as the game starts). The script adds what the flags have no room for:
all 27 espers (`-stesp` takes 21 at the most) and `EXTRA_ITEMS`, some 50 more kinds of items (`-si`
takes 30): the relics (Hero Rings, Earrings, Safety Bits, Ribbons, Memento Rings, Economizers, Gem
Boxes, Offerings, Genji Gloves, Marvel Shoes and so on) and the best helmets, shields and weapons.
Checked in the emulator at the start of the game: 74 kinds of items, 27 espers, four characters at
level 45, on the airship deck. **Build every boss change with these flags before committing it**: bank C2 and
the enemy scripts have little room, and a plain build can pass where this one fails.

The checks run before each commit:

```sh
python3 -m unittest discover -s tests -q                      # OK (skipped=3)
python3 wc.py -i vanilla.smc -o d.smc -s fbtest; md5sum d.smc  # 516faaaaf6e6... (no final boss: unchanged)
python3 wc.py -i vanilla.smc -o h.smc -s sp1 -fb <boss> -ase 2 -sfb -be -dgne -wnz -mmnu -cmd -bbr
python3 wc.py -i vanilla.smc -o f.smc $(cat flags_playtest.txt) -fb <boss>
python3 tests/rom_smoke.py --rom vanilla.smc                   # 149 ok
```

## The fight in the emulator

`uc_image.py` boots a built seed with the harness of this branch (`tools/playtest`), starts the
final boss's fight directly, keeps the party alive, and logs what he does and what it does to them.

```sh
cd <here>
python3 uc_image.py <checkout of this branch> seed.smc FRAMES DEF MDEF id=name id=name ...
```

- Build the seed to test with `-s uc4 -sc1 terra -sc2 locke -sc3 edgar -sc4 sabin -fb <boss>`: a
  level 1 party, whose HP (9999), defense and magic defense the script sets each frame.
- `id=name` labels an attack id in the log (`python3 -c "from data.spell_names import name_id; print(name_id['Merton'])"`).
  The label is by `$B6`, which also holds other things: a text id shown in battle reads as the attack with that id.
- Environment: `HPPCT=20` forces his HP (a phase), `WANT=icbn` gives the four slots Image / Clear /
  both / neither, `PROT=1` protects slots 0 and 1 from instant death, `MPSET=300` sets the party's MP.
- About 30 frames a second of wall time: 15000 frames is the most that fits a 10 minute command. Run
  several in the background at once.
- The harness needs the snes9x core of `pip install stable-retro`. If `import stable_retro` fails
  but the core is on disk (`find / -name snes9x_libretro.so`), make a folder `stable_retro/` with
  an empty `__init__.py` and `cores/snes9x_libretro.so` linked into it, and put its parent on `PYTHONPATH`.

`uc_self.py <checkout of this branch> seed.smc FRAMES id=name ...` has the boss use those attacks on
himself, one a turn, and logs what each does to him: what sketching him would do (the game's Sketch
uses the monster's level and stats), and whether an attack damages, heals or misses him.

`common.py` and `uc_common.py` are its helpers: a small event script is written at CA/0490 of a
copy of the seed and the game is pointed at it once it idles.

More scripts of this kind were written and lost (a walk logger for King Pug, an opening-turn
logger, contact sheets of screenshots). ARCHIVE.md describes what each measured; they are short to
write again from `uc_image.py`.
