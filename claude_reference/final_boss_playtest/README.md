# Final boss playtest tooling

Scratch tools for the final boss work on branch `final-boss`, kept here so a reset of the cloud
container does not lose them (it did once, 2026-11-30). They are not part of the randomizer. The
vanilla ROM is never committed: ask for it to be uploaded again.

## A playtest seed

`uc_playtest_seed.py` is `wc.py` with two NPCs on the airship deck (map 0x06). The one at (15, 4)
heals the party and starts the final boss's fight (the last tier alone, on its own background,
with no game over). The one at (17, 4) starts the final battle at its third tier (Girl and Sleep):
it shows the "Determine order" screen first, the first four of the order fight the tier, and when
it is beaten the battle goes on to the final boss with the dead replaced from the rest of the
order, as in the real thing. A wipe or a win brings the party back to the deck. Up to eight of the
characters who are not in the party are listed with it (the screen holds twelve). The second NPC
needs two changes to the battle program, in these seeds only: the game takes a battle for the
four tiers only when it starts with the first tier's formation, in what it does and in what it
draws, and here also with the third's. The tiers' song (one song for the three, which does not
follow the tiers) starts with the battle, so tier 3 is heard with its first movement.
`t3_test.py` runs that NPC's script in the emulator. Run it from a checkout of `final-boss` with
`wc.py`'s arguments:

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
python3 wc.py -i vanilla.smc -o d.smc -s fbtest; md5sum d.smc  # c42108fa02b5... (no final boss: unchanged by boss work)
python3 wc.py -i vanilla.smc -o h.smc -s sp1 -fb <boss> -ase 2 -sfb -be -dgne -wnz -mmnu -cmd -bbr
python3 wc.py -i vanilla.smc -o f.smc $(cat flags_playtest.txt) -fb <boss>
python3 tests/rom_smoke.py --rom vanilla.smc                   # 150 ok
```

## Packs for the playtesters

`build_packs.sh TAG` (edit the scratchpad path at its top) builds every boss, the extended catalog
included, at party levels 35, 40 and 45 (the flags' `-stl 45` replaced), and zips them by level:
`final_boss_TAG_lvNN.zip` for the eight of the roster (and a hard-mode Atmorpheus, `-fbhm`) and `final_boss_extended_TAG_lvNN.zip` for
the extended catalog, which Hans wants kept apart. TAG is `YYMMDD` and a letter for the day's
sequence (`261207a`, `261207b`, ...). 30 ROMs take about five minutes: run it in the background.
After every boss change, build the next pack and send the roster zips (the extended ones only when
an extended boss changed).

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

More of `uc_image.py`'s environment: `NOATTACK=1` (the party does nothing, so his own turns are
not buried under counters), `FAKECMD=2` (he believes he was hit by that command: 2 is Magic),
`SHOTAT=id,id` with `SHOTLEN`, `SHOTEVERY` and `SHOTDIR` (screenshots from when `$B6` shows one of
those ids; text ids and the laughing head, 10, work too). `pngdiff.py X0 Y0 X1 Y1 FILES` counts
the pixels that differ from the first screenshot in a rectangle (Pillow is broken here, so there
are no contact sheets: read single PNGs).

## One script per mechanic

Each takes `<checkout of this branch> seed.smc` first; the docstring has the rest.

| Script | What it shows |
|---|---|
| `uc_death.py` | an ordinary kill and the frames after: **run it for every new boss** to see the final death still plays |
| `uc_selfkill.py` | Atmorpheus killed by his own Quake, by recoil on his turn, by recoil in a counter |
| `uc_charge.py` | Atmorpheus's charged Empower: no answers to hits while he charges, answers after |
| `uc_recoil.py` | what Atmorpheus's attacks do to him and to the party, and the order of his turns (`FLOAT`, `ATTACK`, `HPPCT`, `HOLD`; `DROP=pct` sets his HP when he glows, for a stage change during the charge) |
| `se_test.py` | Star Eater's fight logged, with its Spirits (`MKILL`, `MHP`, `TIMER`) |
| `du_test.py` | Dark Unicorn's fight logged, with switches for every case of its rules (see its docstring); `du_evade.py` counts blows landed |
| `du_debug_seed.py` | a Dark Unicorn seed whose first turn is Ice 3, Muddle, Mute, Doom, to watch the Reflect rule |
| `uc_roster.py` | who is recruited at the start and at what level (playtest seeds recruit everyone) |
| `uc_rare_menu.py` | opens the Rare items menu and takes screenshots (the Secret Book's name and description) |
| `uc_grudge.py` | King Pug's Grudge Ray: who is stopped or slowed, and the HP lost (`LEVELS`, `HP`, `GONE`) |
| `uc_iceage.py` | Ultimaro's Ice Age: who is frozen (`WAIT` varies the rolls, `KILLBY` slots die to it) |
| `uc_poison.py` | Ultimaro poisoned, and cured by U'ghaaaa |
| `uc_condemned.py`, `uc_lastrites.py` | Negarapa's Condemned counts; whom Last Rites condemns |
| `uc_aegis.py`, `uc_aegis_end.py`, `uc_aegis_heal.py` | Dark Unicorn's DeathAegis: reversal and what kills him; the end by a status; healed out of it and raised again |
| `uc_levels.py` | starting levels (`-sal`, `-stlr`), then a later recruit |
| `uc_magic.py`, `uc_special.py`, `uc_self.py` | counters to magic; special-attack blows; his attacks used on himself |
| `rom_dump.py` | no emulator: a built ROM's enemy record, script with attack names, and attack data (run from the `final-boss` checkout; ROMs in `../fact/<boss>.smc`). What the README fact check used |

`sprite_tools/`: `png.py` (a PNG reader with no dependencies), `esper_sprite.py` (dumps a monster
or esper sprite and palette from the ROM: espers are graphics 384 and up), `convert.py` (a picture
of pixel art to PIXELS/PALETTE by sampling its cells and reducing to 15 colors). **Dump the game's
own sprite first**: Dark Unicorn's picture was the game's Unicorn enlarged, and converting it gave
a worse sprite than recoloring the original.

When a test forces his HP, set it before the attack: `$B6` shows an attack's id only at the
instant it is resolved, which is too late.
