# Playtest harness

Headless emulation harness for behaviorally testing built seeds: boot a
ROM, drive it with scripted inputs, and assert on live WRAM.

> **On this branch** the harness is a port from `door_rando_ruin_rewrite`:
> `core.py`, `harness.py`, `spike.py` and `selftest.py` only. The sections
> below on `navigate.py`, `override.py`, `regressions.py`, `route.py` and
> `reform.py` describe door-rando / Ruination tooling that stayed on that
> branch. New here: `boss_rush_run.py` (next section).

## Boss Rush run (`boss_rush_run.py`)

Plays a `-rush` seed from the first frame to the ending: checks the starting
spells in the spoiler log are learned, drafts three of the five candidates in
the party menu (and checks that only those three stay recruited), checks the
promoter starts nothing before the esper draft, looks at one magicite's card,
declines it, takes three and checks a fourth cannot be had; then fights every
chunk with a cheating party (monsters pinned
to 1 HP, party to full HP) and checks every battle met against the schedule
in the seed's spoiler log:

```sh
python3 wc.py -i <vanilla.smc> -o seed.smc -rush -sl
python3 tools/playtest/boss_rush_run.py seed.smc [shot_dir]   # also checks Marshal's company against the log, if he is scheduled
```

**Affixes** (`boss_rush_affixes.py`, a module the run uses). A few seconds into
each battle the run takes a snapshot of its monsters, and after the chunk holds
it against the log's `Affix (chunk N)` line for that fight: levels against the
chunk's scale level, HP against the record's scaled HP x1.5, a starting status
set and not permanent (a monster yet to appear has it waiting), immunity and
element bits, the stat as the battle loads it (magic power x1.5, evasion as
255 - 2x + 1) against the log's `before > after`, and the battle type. A fight
without an affix must not be a back attack unless its formation is one. The last
line counts them: `OK: 27 battles in 9 chunks, as planned, 24 of them with the
affix the log gives it`. `-rush hard` puts one on every fight of the normal
chunks; `-braf` adds the final chunk's openers.

After every chunk but the last it collects the awards: one more character (put
in the party's fourth place while there is one), one more esper, the skills the
log promises, everybody available who is recruited. About 90 s for the default
21 battles. It tests the mode's plumbing (right
bosses in the right order, chunk counter, way into the ending), not its
balance. The party is also kept under Life 3 (Doom, MagiMaster's parting
Ultima), and a battle longer than 45 s has its monsters handed a death
(Wrexsoul's SoulSavers). Nothing in the cheat would find a Wrexsoul hiding in a
character; the mode's preset switches that off (`-wnz`). The script also checks the level each
chunk's bosses are scaled to against the seed's flags. A game over, with no saves, starts the game again; the script
reports it as a failure.

## Boss Rush carry-over (`boss_rush_carry.py`)

Checks `battle/chunk_carryover.py` in play: statuses handed out in the first
fight of a chunk (and a spent esper) are there at the start of the second
and third - as far as the characters still had them when the fight before
ended: a boss may dispel, and a death takes every status along, the dead
staying dead -, a character flagged as blown out of the party is still in it
afterwards, and the first fight of the next chunk starts clean.

```sh
python3 tools/playtest/boss_rush_carry.py seed.smc
```

## Boss Rush staff (`boss_rush_staff.py`)

Plays four chunks and checks the trainer (backstage) and the manager (in the
hall): with the
trainer told to leave the reserves be ("About the reserves" in his menu), a benched character set back to level 5
stays there; with the trainer back at work the next awards raise them to about
the roster's average without filling their HP and MP; the manager opens the
lineup menu and hands the same party back. About 2 minutes.

```sh
python3 tools/playtest/boss_rush_staff.py seed.smc
```

## Boss Rush lessons (`boss_rush_lessons.py`)

Checks the field commands `GrantExperience` and `GrantMagicPoints` through the
trainer's lessons, against the seed's own tables: exactly one level's XP gives
exactly one level and one point less does not, an Exp. Egg doubles, the level
brings the esper's bonus, nobody outside the party gains, no gold means no
lesson, nor does a trainer who has given all of a run's lessons, the XP cap holds (also under `-lc`), esper and equipment spells progress
by learn rate x points and are learned at 100, and the party can still win a
chunk afterwards. The last part patches a copy of the seed, in a temporary
folder, to grant 26 magic points at once (more than the battle's 8-bit
arithmetic takes in one go). About 3 minutes.

```sh
python3 tools/playtest/boss_rush_lessons.py seed.smc
```

## Boss Rush treasure room (`boss_rush_treasure.py`)

The promoter has to send the party to the room first. Then, from one saved
state: a short visit (chests hold what the spoiler log says, a lot of supplies
included; the way out asks, "Not yet" keeps the party in, "Leave" is final) and
a full one (the fifteenth chest shows the party out). After either the door in
the hall stays shut and the promoter starts the round. About 2 minutes.

```sh
python3 tools/playtest/boss_rush_treasure.py seed.smc [shot_dir]
```

`Run.loot()` (`boss_rush_run.py`) opens chests and checks them against
`planned_treasure(log)`; `walk_to_promoter()` calls it for a party that has not
been to the room, so every other scenario passes through it.

## Boss Rush services (`boss_rush_services.py`)

Plays three chunks and compares what the money does with the seed's spoiler
log: the starting GP; a vendor's lots at the log's prices, each sold once; the
inn (price, HP, MP and status of the whole roster, a fallen reserve included;
nothing without the gold); the bookie (paid once a round); the vault (nothing
before a round is won, one of three prizes after, a prize left behind gone when
the next round starts); each round's purse in GP and experience; vendors absent
before their round is won. Last, with every arrival bit set by hand, it walks
up to every stall of the hall and the back room and opens its shop - the check
that nobody stands where they cannot be reached or drawn. It assumes the
preset's limited stock (`-sli`). About 4 minutes;
worth running on a `-brc 9` seed as well (24 vendors, 6 of them backstage).

```sh
python3 tools/playtest/boss_rush_services.py seed.smc [shot_dir]
```

The helpers the scenarios share: `Run.to_backstage()` / `to_hall()` /
`walk_to_promoter()` / `upstairs()` / `downstairs()` know the hall's clear
rows (`boss_rush_run.py`), `Staff.face(tile, facing)` walks to a tile of
either room, `Staff.answer(choices...)` talks and chooses, `Staff.finish()`
pages through what is left without starting a new conversation, and
`planned_economy(log)` parses the log's economy section.

## Boss Rush pool audit (`boss_rush_audit.py`)

Builds nine-chunk seeds and plays each to the ending until every boss of the
pool has been fought in the arena, then prints a table (boss, points, times
fought, ok / FAILED / not met). About 2.5 minutes a seed (draft and awards included); seven to nine seeds cover all 48.

```sh
python3 tools/playtest/boss_rush_audit.py vanilla.smc /tmp/audit
```

## Stack

- **Core:** snes9x via its libretro C ABI, loaded with ctypes
  (`core.py`). No RetroArch, no display, no audio device.
- **Core sourcing:** `pip install stable-retro` — the wheel bundles a
  Linux x86_64 `snes9x_libretro.so` (`core.find_core()` locates it).
  No separate download or toolchain needed.
- One `Core` instance per process (libretro cores are stateful
  singletons); fork for parallelism.

## Capabilities (proven by `spike.py`)

- Frame-stepping at ~900 fps headless (~15x realtime).
- `core.wram` — live read/write view of the full 128KB WRAM
  ($7E0000+): event bits at `0x1e80 + byte` (addresses from
  `data/event_bit.py`), character blocks at `0x1600 + 37*slot`
  (max HP at +0x0B, 14-bit), etc.
- `run_until(predicate, timeout)` — condition-driven stepping; prefer
  this over frame counts for robustness.
- Savestates (`save_state`/`load_state`), verified deterministic:
  reload + N frames reproduces WRAM exactly.
- `buttons` set + JOYPAD map for scripted input.
- `screenshot(path)` — RGB565/XRGB8888/1555 framebuffer to PNG,
  stdlib-only encoder.

## Usage

```sh
pip install stable-retro          # once per environment
python3 tools/playtest/spike.py <rom.smc> [shot_dir]
```

```python
from tools.playtest.core import Core
core = Core(rom_path="seed.smc")
core.run(3000)                                   # boot to title
core.buttons = {'START'}; core.run(6); core.buttons = set()
core.run_until(lambda c: c.wram[0x1e9d] & 0x02)  # objective D fired
```

## Harness API (`harness.py`)

`Harness` wraps a `Core` with FF6-aware, named accessors so tests read
as game actions. Imports ROM-free (no Memory/allocation side effects).

- `boot_to_game_start()` — title -> file select -> new game, via state
  predicates (event bits going live), not frame counts.
- Input: `press(*buttons)`, `hold(*buttons, frames=)`.
- Event state: `event_bit(id)` / `set_event_bit(id)` (ids from
  `data.event_bit`, names or literals), `event_word(id)`.
- Characters: `max_hp(slot)`, `cur_hp`, `max_mp`, `cur_mp`, `status`.
- Field: `map_id`, `gp`, `screen_held` (camera-hold flag), `party_xy`,
  `set_party_xy(x, y)` (for door-step teleport in Phase 2).

Validated by `selftest.py` on a `-ruin` seed: map id 0xDA (Esper Gate),
GP 6000 (matches `-gp 6000` default), party at hub.

**Objective slots in ruination:** KT unlock counts come from the `-rce`
flag rather than an objective, and the default `-ruin` flagset provides
objectives A and B — so start bonuses passed explicitly as `-oc`/`-od`
land in `OBJECTIVE` bit slots **2 and 3**. Caveat: ruination still drops
Kefka's Tower results (ids 1-3) from `args.objectives`, so if you pass one
of those yourself, every later objective shifts down a slot.

**Open-world start (airship deck, map 0x006):** to reach the world map,
take two steps LEFT from the starting position, press A to interact with
the console, and select the first option; after a brief animation you are
flying. Pressing B immediately lands right outside Narshe, and after the
landing animation the party can walk the world map (with random
encounters). Interacting from the wrong tile does nothing, which looks
like an unresponsive console.

## Navigation (`navigate.py`)

Cross-map travel = teleport beside a door, then let the engine run its
own transition:

- `wait_for_control(h)` — advance past the start cinematic until the
  player has control (party idle + camera free), by state not timing.
- `doors_on_map(map_id)` — atlas doors physically on a map, as
  `(door_id, (x, y))`.
- `step_through(h, x, y, facing)` — teleport beside door tile `(x, y)`,
  walk into it, return the new map id once it changes.

`Harness.set_party_xy` teleports by setting the **authoritative pixel
position** (tile*16 at object block +0x03/+0x06) plus the derived tile
coords; setting the tile alone is overwritten from the pixel store
within a frame (found the hard way -- see the block-offset notes in
`harness.py`). Poking coordinates moves the party only within the loaded
map; a real door-step is what loads a new map and resyncs the camera.

Validated by `nav_test.py`: boots a `-ruin` seed, teleports to the hub
door, steps through, and confirms the map changed (0xDA -> 0xD9) with the
camera not held on the far side.

## Forced-connection test ROMs (`override.py`)

Playtesting a specific door mechanic usually shouldn't wait on the planner
happening to place that door. `override.py` builds a normal seed but rewires
chosen door pairs AFTER the planner (and its verifier) run -- the map wouldn't
validate as a real seed, but realization, exit events, and gating are all
exercised exactly as in a real build:

```sh
python3 tools/playtest/override.py vanilla.smc out.smc 393:715 394:706
```

connects Narshe School doors 393/394 straight to the two Magitek boss doors,
so their rooms can be entered "backwards" from the hub on frame one. Used to
verify the ruination MTF boss-door shift in-game: enter through the randomized
connection, land one tile above the blocking boss NPC (sprites adjacent, not
stacked), boss collision intact, walk back out through the shifted door,
repeatably, camera free. One build per process (wc machinery is import-once).

## Regressions (`regressions.py`)

Behavioral tests for recent fixes. Each scenario builds the seed(s) it
needs from a vanilla ROM, boots headless, and asserts on live state.
Runner exits nonzero on any failure.

```sh
python3 tools/playtest/regressions.py <vanilla.smc>
```

Current scenarios:
- `maxhp_objective` — the +100 Max HP start objective raises slot-0 max HP
  by exactly 100 (before/after in one build, via the max-HP change; a
  cross-build differential would change RNG and thus the character).
- `full_heal_objective` — every party member is at full HP after start.
- `camera_after_transition` — a normal door transition leaves the camera
  free (the invariant behind the reported camera-hold bugs).
- `phoenix_entry` — route-chain start -> Phoenix Cave and confirm the
  single-party landing animation resolves (no soft-lock).
- `phoenix_two_party_collision` — reform two parties, party 1 declines the
  Phoenix split and stands in the fall column, party 2 falls through it and
  lands (the `DisableEntityCollision` collision fix).
- `minecart_camera` — scaffolded, **skipped**: needs a plan-driven route to
  the Esper-Mountain minecart pitfall (with `DEFEATED_CRANES` set), not the
  party reform.

Current: **5 passing, 1 skipped**.

Lesson baked into the scenarios: cross-build "same seed" comparisons do
**not** hold a variable fixed -- any flag change (even `-no od`) perturbs
the shared RNG stream and changes the party. Isolate an effect within a
single build (before/after) instead.

## Route chaining (`route.py`)

Reach an arbitrary map by walking a seed's realized connectivity:

- `parse_spoiler_map(spoiler)` — `{exit: entrance}` from the spoiler's
  `Map:` section.
- `build_graph(edges)` — map-level adjacency (two-way doors add reverse
  edges; traps/pits stay one-way).
- `bfs` / `reachable_from` — shortest hop list, and reverse closure (used
  to pick which branch a target sits in).
- `step_door(h, door_id)` — teleport to a door by id and step through it
  (each tile, each facing, then horizontal steps from a row above/below for
  doors at the foot of diagonal stairs, e.g. Owzer's painting room 581; a
  landing on the same map counts once the party jumps away).
- `execute_route(h, hops)` — drive a whole hop list.

Validated by `route_test.py`: offline BFS routes to Phoenix Cave's
approach map (a few hops inside its branch), and the live executor chains
real overworld maps (218 -> 217 -> 219) with the camera free.

### Event tiles acting as doors (the missing navigation piece)

`navigate.doors_on_map` / atlas lookups only know **atlas short/long
exits** (ids < ~1281). Ruination routes also traverse **event tiles
acting as doors** (ids 1500-1999), whose positions live in
`data.event_exit_data.event_exit_info[id]` as `[addr, len, split, state,
desc, [map, x, y], method]` -- NOT in the atlas. Step onto the tile
(teleport adjacent, walk onto it) to trigger the transition, exactly like
a door.

**Corrected ruination hub topology** (verified in-emulator):
- Start: the Esper Gate, map 0xDA (218), cinematic, control at (55,33).
- Event tile **1562** ("Esper World gate") at 0xDA (55,29) -> steps to
  the **Narshe School, map 104 (0x68)** -- the real hub. (The map 217/219
  "Esper World overworld" doors 1218-1223 are warp-point *returns*, NOT
  door-rando routes -- ignore them for routing.)
- In the school, the party is reformed into 1/2/3 parties by talking to
  the ghost NPC; `PARTY_n_AWAY` is just bookkeeping for who's available.
- School exits are normal atlas doors: **393** (93,45) -> branch 0,
  **394** (99,45) -> branch 1, **395** (108,45) -> branch 2.
- Phoenix Cave is on branch 1: door 394 -> 451 (Doma Dream) -> ... ->
  map 377, then event-tile/door **1263** -> Phoenix. The offline BFS in
  `route.py` already finds the in-branch hops (104 -> 126 -> 377).

`route.route_from_start(spoiler, substring)` builds the whole door-id hop
list from game start to a target door (found by spoiler description):
start -> event tile 1562 -> Narshe School -> BFS across the branch ->
target. `step_door` handles both atlas exits and event tiles. This
chains start -> Phoenix Cave end to end (validated in
`regressions.scenario_phoenix_entry`).

## Party reform (`reform.py`)

Fielding a *second* party (for the two-party Phoenix collision) means driving
the Narshe School ghost-NPC reform, three interactive UIs deep. All three were
reverse-engineered against live WRAM:

- **Dialog choices** ("Reform parties" -> "How many parties?"). The live choice
  cursor is `0x056E`; `reform.choose(h, i)` navigates it to index `i` and
  confirms, trying both axes so it handles vertical *and* 2x2-grid boxes.
- **The SelectParties "form groups" menu.** Cursor located by pixel coords
  `0x55` (X/column) and `0x57` (Y/row: roster=100, group-box top=164,
  bottom=192). Character->party assignment is one byte per character id at
  `0x1850+`: bit6=available, bits0-2=party, bits3-4=slot, bit7=leader. Group
  boxes sit at fixed pixel coords, so `reform.place(h, col, group, slot)`
  drives the held cursor straight to the next empty slot -- each party's slots
  must fill **contiguously** (0x41,0x49,... for P1) or the menu rejects the
  formation.
- **Finalizing.** The menu does not auto-close and `A` opens a character's
  status screen; the confirm is **B pressed repeatedly** -- `reform.finalize`
  taps B until `ENABLE_Y_PARTY_SWITCHING` flips (the reform event resuming and
  positioning the parties).

`reform.reform_two_parties(h, plan=(1,1,2))` is the full macro: from field
control in the school it talks to the ghost, picks "reform / 2 parties",
assigns the roster per `plan` (party per available-character index, slots
contiguous), and finalizes. Validated by `reform_test.py` on `-ruin -s 1002`:
party 1 = {Terra, Locke}, party 2 = {Cyan}, both placed, Y-switch swaps the
active party.

`scenario_phoenix_two_party_collision` (in `regressions.py`) is built on this:
reform into two parties, route party 1 to Phoenix and decline the split (it
lands in the fall column x=8/y0-7), Y-switch to party 2, and route it to the
same Phoenix entrance -- party 2's blocking fall must pass *through* party 1
(the `DisableEntityCollision` fix) and complete rather than deadlock.

## Status

- Phase 0 (spike) complete: `spike.py`.
- Phase 1 (harness API) complete: `harness.py` + `selftest.py`.
- Phase 2 (navigation) complete: `navigate.py` + `nav_test.py`.
- Phase 3 (regressions) complete: `regressions.py` (4 passing, 2 scaffolded).
- Phase 4 (route chaining) complete: `route.py` + `route_test.py`.
  Event-tile-aware door stepping + spoiler-driven `route_from_start`
  chain game start all the way to Phoenix Cave; `scenario_phoenix_entry`
  passes.
- Party reform complete: `reform.py` + `reform_test.py`. Drives the Narshe
  School ghost-NPC reform into two field parties (dialog choices +
  SelectParties menu + B-to-finalize).
- Two-party Phoenix collision complete: `scenario_phoenix_two_party_collision`
  reforms, declines party 1's split, and drives party 2's fall through it.
  Suite: **5 passing, 1 skipped**.

Next: the minecart-camera scenario (a separate Esper-Mountain pitfall route
with `DEFEATED_CRANES` set; does not use the party reform).
