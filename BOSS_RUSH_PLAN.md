# Boss Rush — Implementation Plan

Source design: "FF6WC Boss Rush" (21 pp.). This document maps that design onto the
Worlds Collide codebase, proposes an order of work, and lists the decisions that are
still open. It is a plan, not a record: nothing below has been built or run yet.

Status of each claim:

- **read** — I read the code on `main` (or the survey I ran over it did).
- **engine** — FF6 engine behaviour taken from the annotated disassemblies on
  `door_rando_ruin_rewrite` (`claude_reference/`), not yet exercised in an emulator.
- **test** — must be checked in an emulator before we rely on it.

---

## 0. Baseline

| Item | State |
|---|---|
| `HansGR/main` vs `ff6wc/dev` | identical, both at `92c5c32` (checked with `git ls-remote`); nothing to bring up to speed |
| Working branch | `claude/confident-gauss-mlbehu`, cut from that commit |
| Unit tests on `main` | 115 pass, 3 skipped (ROM-free suite); 139 with this branch's |
| ROM | supplied to the session and used in place; **never tracked** (`.gitignore` covers `*.smc` / `*.sfc`) |
| Playtest harness, `claude_reference/` | brought over from `door_rando_ruin_rewrite` (tools and reference data only, no Ruination code) |
| `final-boss` | 230 commits ahead of `main`, 0 behind: merges cleanly whenever wanted. Decided: build on plain `main`, bring the custom final bosses over later |

Two things turned up during the survey that are worth knowing regardless of this mode:

1. **`-sli` and the boss/dragon defeated bits: same save RAM in a built seed, no
   symptom seen in play.** In a `-sli` seed built from `main`, the shop tracking
   pointer table sends shops 59-64 (Nikeah WOR, South Figaro WOR ×4, Figaro Castle
   WOR left) to `$1DD6-$1DDB`; `battle/check_dragon_boss.py` writes the 40 boss + 8
   dragon defeated bits to the same six bytes (battle bit `0x68` → `$1DC9 + 0x68/8 =
   $1DD6`). That is read from the ROM, not reproduced in play, and thorough
   playtesting on the other branch has not shown a problem. The expected symptom
   would be narrow: a slot in one of those six shops sold out after a particular
   boss falls, or a boss counted as defeated after buying there. Boss Rush does not
   depend on the answer: its vendor stock will use other bytes (`$1E1D-$1E3F`).
2. The Coliseum is **one map** (`0x19D`): main hall, Siegfried's room (door at 18,2 →
   4,10) and the back room / inn (door at 28,2 → 48,20). That, plus the engine's
   limit of about 32 NPCs per map (engine), is what forces the "replicas" (§3.2).

---

## 1. Architecture

Three layers, following the `doors/` precedent of planning without a ROM:

```
args/boss_rush.py            flag group + flagset expansion (preset)
boss_rush/                   PLANNER: pure Python, no ROM, no argv
    plan.py                    BossRushPlan (dataclass) + plan(rng, options, tables)
    bosses.py                  pool, difficulty points, per-boss notes/exclusions
    budget.py                  chunk budgets, compositions, schedule draw
    affixes.py                 catalogue, redundancy rules, roll
    roster.py                  draft candidates, recruit order, esper order
    loot.py                    treasure room, prize vault, drop/steal tables
    vendors.py                 vendor inventories, unlock chunk, stock, prices
    economy.py                 GP/XP/MP tables per chunk (the tuning knobs)
    spoiler.py                 log section
event/boss_rush.py           Events-side entry (class BossRush), binds the plan
event/boss_rush_*/…          lobby, draft, arena, services, vault, treasure room
battle/chunk_carryover.py    statuses + esper use carried between fights
battle/boss_rush_scaling.py  chunk-indexed scaling source, per-formation level add
data/map_layout.py           tilemap read/write/relocate, map cloning
tools/boss_rush_sim.py       Monte-Carlo over plans (economy and difficulty)
tests/test_boss_rush_*.py    ROM-free tests of the planner
```

**Everything random is decided at seed generation.** The schedule, affixes, draft
offers, recruit order, vault offers, vendor stock and prices are all in the plan; the
ROM only branches on a chunk counter. Consequences: the spoiler log is complete, the
planner is unit-testable without a ROM, the simulator runs the real code, and no
in-game RNG has to be trusted.

**"Build the world, lock the door."** For the first version the normal events still
run, and a final `Events.boss_rush_mod()` sweep (the pattern `-nfh` uses) then
redirects the start of the game, strips the unreachable maps and builds the arena.
Reason: `Events.validate()` requires exactly 6 character/esper-only rewards,
`character_gating_mod` raises if slots run out, and several event files own global
patches (Start owns the entry point and character creation; Veldt owns bank C2
patches). Dropping events means re-homing all of that first. Cost: a longer build
and a ROM that carries an unreachable world. Trimming it is a later, separable job.

What the locked door frees up, since nothing outside the arena can run:

| Resource | Vanilla table | Freed by stripping unused maps |
|---|---|---|
| NPC records | 2192 used, 10 spare | all but the arena's |
| Event tiles | 1164 used, 3 spare | likewise |
| Chest records / opened bits | 417 used, none spare / 512 bits, about half free | the treasure room's 50 records come from maps out of reach (§3.2) |
| Field dialogs | 75 allocatable ids | any vanilla dialog id whose scene is unreachable |
| Event bits, NPC bits | no maintained free list | story bits not read by global ASM (audit needed) |
| Enemies / formations / packs | random-encounter slots | training dummies, standalone final tiers |

Doors that must be shut explicitly: out-of-battle Warp and Warp Stone (map "warpable"
flag; main's `MapProperty` does not parse it yet), every map exit, the airship,
fleeing a boss (`no_run` on every pool enemy; `Enemies.set_escapable` skips bosses),
and loading a save after defeat (`-nosaves`; main already patches C0/C4FE so game
over does not auto-reload).

---

## 2. Run state

| State | Storage | Notes |
|---|---|---|
| Chunk number (0 = opening) | event word | drives every per-chunk branch |
| In-chunk flag | event bit | gates the carry-over hook, cleared at chunk end |
| Draft progress, treasure count | event words | 3 of 5, 3 of 8, 15 of 50 |
| Prize claimed, scouted (per chunk) | event bits | reset when the chunk starts |
| Level-sync on/off | event bit | toggled by an NPC |
| Vendor stock | save RAM | 20 shops × 1 byte = 20 bytes; `$1E1D-$1E3F` (35 bytes) showed no conflict |
| Training stock left | event words | per seed, see §3.4 |

Per-chunk content is a seed-built script variant selected by the chunk counter
(for a 7-chunk seed: 7 scouting texts, 6 × 3 vault offers, 6 recruits, 6 espers).

---

## 3. Components

### 3.1 Flags and flagset

- `-rush [easy|normal|hard]`.
  Sub-flags: chunk count 5-9 (default 7, `-brc`), affix chance override (`-bra`),
  affixes on the final chunk (`-braf`), saves between chunks, scouting free/paid/off.
- `main` has **no preset mechanism**: groups emit their flag strings as they parse.
  I would port the `-ruin` approach from `door_rando_ruin_rewrite`
  (`args/ruin_preprocessor.py`: expand argv before argparse, a default table,
  per-difficulty overrides, `-no <flag>`, mutually-exclusive groups handled), made
  generic so both modes can share it later.
- Default flagset (`args/boss_rush.py` `DEFAULT_FLAGS`): the mode's own (`-open`,
  `-stl 15`, `-sal`, `-nosaves`, `-ssf4`, `-sli`, `-npi`, `-sed`, `-dgne`, `-mmnu`,
  `-wnz`, `-be`, the chunk scaling of §3.7), and how a usual Worlds Collide flagset
  plays: random commands (`-com 98...`, `-rec 28.27`), character stats
  (`-csrp 80 125`), `-eu`, `-fst`, `-brl`, lore/rage/dance behaviour (`-lmprp`,
  `-lel`, `-rnl`, `-rnc`, `-das`, `-dda`, `-dns`), `-sch`, `-scis`, `-sto 2`, `-bnu`,
  `-cmd`, espers (`-esr 2 5 -elrt -ebr 82 -emprp 75 125 -emi`), natural magic
  (`-nm1/-nm2 random` with levels and spells, `-nmmi`), `-mmprp 75 125`, `-u254`,
  equipment (`-ieor 38 -ieror 38 -csb 7 15 -mca -stra -saw -nmc -noshoes -nfps`),
  all eight bug fixes (`-fvd` among them: a boss that starts with Clear is otherwise
  open to Doom), `-ond`, `-frw`.
  **Left out on purpose:** what pays or scales (`-xpm -mpm -gpm -nxppd`, the
  `-ls/-hm/-xg` family, `-ase`: the economy of §3.10 is tuned at x1), what the mode
  hands out itself (`-gp`, `-si`, `-ir`, `-ccsr`; shop flags `-sisr -sprp -sdm -sebr
  -snsb -snee`: vendors are built from the item table, not from the shops), how many
  Lores, Rages and Dances one starts with (`-slr -srr -sdr`: to be set together with
  the skill awards), and everything about a world nobody visits (objectives,
  checks, encounters, coliseum, auction, timers, world map).
  No Phunbaba 3 by default.
- The flag exports to the web metadata automatically (argparse introspection) and
  shows in the in-game Flags menu through the group's `menu()`.

### 3.2 Maps

**Replicas.** Copy map `0x19D`'s 33-byte property record onto unused map ids. Each
replica shares the layout, tileset and palette but owns its NPC list, event tiles,
exits, chests and entrance event (test: no precedent in the code, but the engine
reads all of these per map id). Proposed use:

| Map | Room shown | Contents (NPC budget ≈ 32 each) |
|---|---|---|
| A. Opening | main hall | host, 5 candidates, 8 magicite pedestals |
| B. Hall | main hall | 8 → 20 vendors, fight promoter, spectators that accumulate |
| C. Backstage | back room | inn, bookie, prize vault, XP/MP trainers, level-sync NPC, (save NPC) |
| D. Treasure room | custom layout | 50 chests, 5 category markers, exit through Siegfried's door |

Doors between replicas are event tiles calling `LoadMap` (existing pattern:
`event/mt_kolts.py`), since `Maps` has no add-exit API. Vendors and spectators appear
by NPC bit as the chunk counter rises.

**Built so far: one replica, Backstage (map `0x19E`)**, which nothing in the game or
in WC used. The hall keeps the opening, the promoter, the manager and the vendors;
the hall's right-hand door (28,2) is now an event tile that loads `0x19E` at
(48,20), and the tile below that arrival point loads the hall again. The replica
works as the table above hoped: same layout, its own people. Three limits found
on the way, all checked in the emulator:

- **23 sprites a map.** The engine keeps 24 object graphics slots (`$10F7`, filled
  at C0/5592) and draws 24 entries of its list of objects (C0/7230: the party, one
  entry it keeps empty, then the NPCs in the map's order). So with the party's four,
  19 NPCs are *drawn* however many the map lists; the rest stand there invisible and
  can still be talked to. The first version of the hall held the promoter, the
  manager and 18 vendors, 24 objects: the promoter, last in the map's list, vanished
  once the 18th vendor came (after round 5), found in a playtest. The hall now holds
  16 vendors (22 objects, one to spare); later arrivals set up backstage: 4 at 7
  chunks, 8 at 9, the last four down the bedroom's stairs (two behind the bar, two
  in the lounge under it). `vendors_mod` asserts both maps' counts, and
  `boss_rush_run.py` counts the hall's objects after every round.
- **The NPC table is nearly full.** `data/npcs.py` has room for a few dozen records
  beyond vanilla's 2192; a 9-chunk tournament overflowed it. The mode clears the
  30 NPCs of an unreachable map (`0x155`, Thamasa after the fire) to make room.
- **The bottom rows are wall.** The hall's row 14 and the back room's rows 19-20
  can be walked but are drawn as the wall's edge; nobody stands there.

**Treasure room** (built and verified in the emulator) — the one genuinely new map.

- **The map** is id `0x2d`, one the game has no use for, given the Coliseum's
  property record and two tilemaps of its own. `Maps.set_tilemap(index, tiles)`
  compresses a layer into free space (bank F0) and points the tilemap table
  (`0x19CD90`, 3-byte offsets from `0x19D1B0`) at it; `MapProperty.set_layers()`
  names a map's layers. The table's entries 301 and 302 are used by no map.
- **The layout** is `boss_rush/treasure_room.py` (ROM-free, unit tested): drawn
  with the Coliseum's own stone tiles, the walls copied from Siegfried's room and
  stretched. Five rows of ten chests run down the room, three tiles apart, so every
  chest has an aisle on both sides; an aisle crosses above and below them. That
  tileset has no shop signs, so each row is named by an attendant at its head
  ("Weapons.", ...) and by the dialog at the door.
- **The chests** are the game's own (tile `0x13`, 50 records, 50 opened bits), so
  the game opens them and draws them open. The chest table is full (417 records of
  417), so `Chests.free_records()` takes 50 off the last maps, which the mode
  cannot reach; the world's chest log is left out of a boss rush's spoiler log.
- **The limit.** For a chest with an item the game runs the little event at
  `CA/0008` ("Received ...!"). The mode points it at a script of its own, which
  counts the chest in an event word (`BOSS_RUSH_TREASURE`, the unused
  checks-complete word, zero again on the way out) and after the fifteenth shows
  the party out. No engine hook was needed.
- **Lots.** The game puts one item in the inventory; cheap supplies would make a
  poor chest, so a routine adds the rest of a lot (up to 500 GP three, up to
  2000 GP two, Shurikens ten, ...) and the dialog says "x3".
- **The door** is Siegfried's, on the hall's upper floor (his room is not used).
  It opens once: the party leaves by the fifteenth chest or by the room's own door
  (which asks first), and after that the door in the hall says it is shut. The
  promoter starts no round before the party has been there.
- **Contents** (`boss_rush/treasure.py`): weapons / shields / armor & helmets /
  relics / supplies (items, tools, breakable rods, thrown weapons). Each chest is
  rolled by itself: a tier by weight (15, 45, 28, 9, 3 for tiers 0-4, the vendors'
  tiers), then any piece of it that a vendor would carry. No duplicate protection,
  as the design says.

Sample check of the numbers: 5 rows × 10 chests = 50; 15 opened = 30% of the
room; tiers 3 and 4 are 12% of the weight, so 15 chests hold 15 × 0.12 = 1.8 such
pieces on average, and 1 − 0.97¹⁵ = 37% of parties see a tier 4 piece.

### 3.3 Opening sequence

**Character draft (3 of 5): the game's own "form a party" menu** (decided; built
and verified in the emulator). The five candidates are recruited for the moment
and the party select screen is opened; pressing A twice on a character shows the
full status sheet, so no stat cards are needed. The menu itself accepts one to
four characters, so the script counts the party afterwards and reopens the menu
("3 fighters. Not more, not fewer.") until the count is right. The two left out
lose their recruited and available bits again and stay in the recruit order
(§3.9). The candidates are the seed's starting party (`-sc1..4`, so a seed can fix
some of them) filled up to five at random. Because the draft empties the party,
the hall is loaded again after every visit to the menu. Later recruits can use
the same screen ("one of these two").

**Starting spells** (built and verified). Every character who can learn magic
(all but Gogo and Umaro) starts with 2-5 spells on top of their natural magic,
drawn from WC's spell tiers up to the one that holds Cure 2 and Fire 2
(`data/esper_spell_tiers.py`, tiers 0, 1, 3, 4, 5; spells removed with `-rls` are
left out). The opening script writes them with one field call before the draft, so
the draft's status sheets already show them. That tier table is WC's, not the
design's: it puts a few strong spells (Haste2, Rflect, Bserk, and depending on the
table Doom or Meteor) level with Fire 2. If that is too generous, the answer is an
own list in `boss_rush/roster.py`.

**Esper draft (3 of 8): magicite on show** (built and verified). Eight magicite
shards stand along the back wall of the upper floor, four to each side of the
promoter. Talking to one shows its card (name, spells × learn rate, level-up bonus)
and on the next page asks "Take X?". `AddEsper` runs only on "Yes"; after the third
pick the other five vanish, and they are in no later award. The promoter starts no
chunk before three are taken. Starting espers (`-stesp`) are given as usual and are
offered neither here nor later. The design asks for a "vendor-like menu"; the shop
menu keys name, price and purchase on item ids (read), so a real esper shop is a
custom menu. Cards are far cheaper.

Dialog cost: 8 cards of two pages. Dialogs come from a pool of 75 free ids
(`data/dialog_id.py` `FREE_RANGE`); the mode uses 39 of them at seven chunks and
46 at nine today (counted at build), so
services and affix announcements will need more. The unreachable world's dialogs
are the obvious supply (reclaim them with `-rush` only).

All Boss Rush dialog goes through one helper (`BossRush._dialog`) that wraps text
to the window by font width and keeps a question and its choices together on the
last page. The game wraps by itself too, but counts no lines, and a choice pushed
off the page cannot be selected.

### 3.4 Preparation area

All built except the tents (`event/boss_rush.py`; the numbers are §3.10's):

| Service | Where | How it works |
|---|---|---|
| Vendors | hall (overflow backstage) | 8 from the start (2 each: weapons, armor, relics, items), 2 mixed after every chunk won: 20 at 7 chunks. Each is a shop record rewritten from the planner's stock (`boss_rush/vendors.py`) and opened with the vanilla shop command (`field.InvokeShop`, `0x9B`); arrivals are NPCs shown by a bit the award sets. Stock is limited through `-sli` (in the preset): each shelf slot is one lot, bought whole, once, and gone from the shelf after. `-ssf4` makes them buy at a quarter; `-npi` gives everything a price. The design's "N" list is `vendors.NEVER_SOLD`. |
| Inn | backstage, behind the counter | Restores HP, MP and status of **all 14 characters**, party or bench (the game's inn heals the party only); price from the table. The vanilla sleep scene is not used (it can start Shadow's dreams). |
| Bookie | backstage | Names the next three bosses in order, for the table's price; paid once per chunk (a bit the next award clears), then repeats the card for nothing. |
| Trainer | backstage | Sparring (XP) and study (magic points) through §3.4.1's commands, priced by the table, 8 and 12 lessons in a run (two event words count them); also the switch for the bench's level sync (§3.9). |
| Prize vault | backstage, the keeper | After each non-final chunk a dialog offers that chunk's three prizes by name plus "Not yet". Equipment is `AddItem` with the game's "Received" line, XP and magic points the two commands, GP `AddGP`, restoratives `AddItems`. A bit says a prize is waiting: the award sets it, taking a prize or starting the next chunk clears it. |
| Fight promoter | hall | Pays the purse with the chunk's award, says what it was, and warns once more before a chunk starts with a prize unclaimed. |
| Level sync | backstage, the trainer | §3.9. |
| Tents | — | Not built: `-nosaves` keeps Tent use on save points; the prep maps need that condition without offering Save. |

**Prices that change by chunk, one dialog.** What the staff charge is a ROM table of
3-byte prices, a row per service and a column per chunk. Two small routines read
it with the chunk counter: one puts the price where a dialog's `<GP>` token prints
from (through the game's own binary-to-decimal routine at C0/02E5), the other takes
it from the party's GP or sets `NOT_ENOUGH_GP`. So "3750 GP" and "10000 GP" are the
same dialog, and a 24-bit price needs no chain of `RemoveGP` commands.

**Dialogs.** A 9-chunk seed allocates 74 dialogs, one short of WC's free pool of 75.
Under `-rush` the mode therefore adds the opera's and Setzer's negotiation dialogs
(1157-1299, scenes the mode cannot reach) to the pool
(`Dialogs.release_dialogs`); they are only drawn on when the pool runs out.
Checked: nothing later in the build writes to a slot the mode allocated.

Prize vault arithmetic, as a check on the proposed weights (three independent
slots; equipment 40%): P(no equipment offered) = 0.6³ = 21.6%; P(all three are
equipment) = 0.4³ = 6.4%; P(at least one of XP/GP/magic points) = 1 − 0.45³ = 90.9%.

### 3.4.1 Granting XP and magic points outside battle (new ASM)

Built and verified (`instruction/field/custom.py`; `tools/playtest/boss_rush_lessons.py`).
No field instruction adds XP, levels or magic points, so two were added. They take
two of the custom opcode numbers Ruination uses, `0x66` and `0x67` (free on
`main`). Custom opcodes are claimed when first used, and the two modes never run
in one seed, so the numbers cannot collide after a merge.

Both do to every member of the current party what the end of a battle does, by
calling the battle's own routines in bank C2 through 4-byte `JSR … : RTL` stubs
rather than copying them. Whatever a seed changes about levelling or learning
(natural magic, learn rates, level caps) therefore holds here too. Those routines
run as well from the field as from battle on the paths used: they expect 8-bit A,
16-bit X/Y and direct page 0, which the field has too, and they touch RAM below
`$2000` only, which both data banks reach. Their messages belong to the battle
screen, so every path to one is closed (`$F2` = 0: no "gained a level"; `$F0`
bits 6-7 set: no "new technique"), and spells marked "just learned" (`$80`) are
set to known (`$FF`) by a small loop of our own.

**`GrantExperience(amount)`** (`0x66`, 24-bit amount) — each member gains
`amount`, doubled by an Exp. Egg (the design asks for "Exp Egg effects"), capped
where battle caps it (the constant at C2/6276, which `-lc` lowers), then C2/606D
levels them up as often as the total allows: HP and MP for the level, the
equipped esper's bonus, natural magic, SwdTechs and Blitzes. Unlike a battle,
the amount is not divided, the fallen are not left out ("the entire current
party"), and nothing is announced.

Check of the arithmetic, in the emulator: the game's table gives 2056 XP from
level 15 to 16 and 9784 XP in total at level 15.

| Character | XP before | Granted | XP after | Level |
|---|---|---|---|---|
| exactly at level 15 | 9784 | 2056 | 11840 | 16 |
| one point short | 9783 | 2056 | 11839 | 15 |
| with an Exp. Egg | 9784 | 2 × 2056 | 13896 | 16 |
| 100 below the cap | 14 999 900 | 2056 | 15 000 000 | 99 |
| the same under `-lc 30` | 75 396 | 2056 | 75 496 | 30 |

The level also brought the esper's bonus (Ramuh: Stamina 28 → 29) and max HP
(389 → 439); nobody outside the party changed.

**`GrantMagicPoints(points)`** (`0x67`, 8-bit) — each member with a spell list
(not Gogo, not Umaro) progresses on the spells of the equipped esper (C2/602A)
and of each piece of equipment (C2/604B per item; our own loop, so the Cursed
Shield's battle count is not touched): learned percentage += learn rate ×
points, learned at 100. The battle's arithmetic is 8-bit - rate × points must
stay below 256 - so the points are handed over as "battles" of at most 10
(10 × the highest rate, 20, = 200). Morph time is not added.

Check, in the emulator: 10 points at rates ×2 and ×5 give 20 % and 50 %; ten
more give 40 % and learned. 26 points at once at rate ×10 learn the spell
(26 × 10 = 260, which 8 bits would have turned into 4 %: the test fails that way
with the stepping taken out).

One trap worth recording: C2/606D rotates `$F8` as a 16-bit word, so `$F9` is not
free while it runs. The party loop's counter lives in `$F3`.

**Who uses them: the trainer, the purses and the vault** (§3.4, §3.10). A
sparring lesson is the XP one level costs at the coming chunk's boss level (2056
before the first chunk of a default seed, 13 440 at level 40); a study lesson is
10 magic points.

Both commands are party-wide and deterministic, so the planner can price them and
the economy simulator can model them exactly.

### 3.5 Combat chunk

**Recommended shape: three separate battles run back to back from one event script**,
with the things the Kefka climb preserves carried across by a small engine hook.

- Consecutive battles in one script are established (Floating Continent ride:
  five `InvokeBattle`s, the last three 14-26 bytes apart).
- Each boss then pays XP, GP, magic points and drops through the normal spoils
  screen, as the design's reward table wants, and no boss script is edited.
- The alternative — one continuous battle with formation swaps, as the real final
  battle does with AI command `$F2` — means every boss's death handling and reward
  accounting has to be reworked. I do not recommend it.

What vanilla keeps between battles (engine, C2/4957): HP, MP, status byte 1 (Dark,
Zombie, Poison, Imp, Petrify, Wound…), and Dog Block / Float. Everything else is
dropped, and "esper used" is reset. **Decided: everything carries, as in the climb**
(bad statuses as well as good ones), **but a fallen character is not taken out and
replaced** — there are no reserves; they stay down until revived.

**Built** (`battle/chunk_carryover.py`; verified by `tools/playtest/boss_rush_carry.py`):

| Carried between a chunk's fights | How |
|---|---|
| Condemned, Image, Mute, Berserk, Muddle, Seizure, Sleep | saved at battle end, set again at battle start |
| Regen, Slow, Haste, Stop, Shell, Safe, Reflect | same |
| Frozen, Life 3 | through the game's own out-of-battle status byte, with a wider mask |
| Esper summoned, desperation attack used | the engine's once-a-battle masks, saved and restored |
| HP, MP, Dark, Zombie, Poison, Imp, Petrify, Wound, Dog Block, Float | vanilla |

Not carried: Near Fatal (follows from HP), and Dance, Rage, Morph, Chant and Hide,
which are states of a command in progress rather than of the character.

- The event script tells each battle its place in the chunk (first / middle / last)
  in an event word; a battle saves unless it is the last and restores unless it is
  the first, so nothing reaches the next chunk.
- Statuses come back as "status to set", the way a relic's do, so each goes through
  its normal handler and its timer (Stop, Sleep, Reflect, the Condemned count)
  starts afresh.
- Cost: 10 bytes of save RAM (`$1E36-$1E3F`), 96 bytes of code in bank F0,
  two 5-byte patches in C2.
- A character blown out of the battle (BabaBreath) is no longer removed from the
  party (C2/4954): they sit out that fight only. Checked both ways in the emulator:
  removed without the patch, kept with it.

Between fights the field fades in for an announcer line (next boss, its affix),
then the next battle starts; the menu is never reachable. Annihilation is game over
through `CHECK_GAME_OVER`. Characters blown away by BabaBreath are removed from the
party at battle end (C2/4954) — that removal is switched off in this mode so they
simply sit out the rest of that fight. Sneeze only removes from the battle.

**Built:** every fight uses the Coliseum's battle background and is met head on,
as shuffled bosses are elsewhere in the game. The one exception is the Cranes,
whose fight is its formation: they come as a pincer (`boss_rush/bosses.py`
`_BATTLE_TYPE`, passed through the plan to `field.InvokeBattleType`). Seen in the
emulator: pincer on the arena background, chunk continues.

### 3.6 Boss pool, difficulty budget, final chunk

**Pool (read, `data/bosses.py`):** 40 normal packs (the three statues included),
8 dragons, and the final tiers. An event can name any pack directly
(`field.InvokeBattle(name_pack["Marshal"], …)`), so the mode does not go through
the `-bbs`/`-bbr` replacement map — but three existing boss fixes (Chadarnook's
position and flash, SrBehemoth's forced front) were gated on those flags and now
also apply in this mode.

**Difficulty points.** A table of 1/2/3 for every pack in `boss_rush/bosses.py`,
seeded from the design's examples, "when in doubt 2". I will draft the full table
for review rather than guess silently.

**Marshal is rated by his company.** WC replaces his two Lobos with two of one
monster out of eleven (`data/enemy_formations.py`; `-bmkl` keeps the Lobos), and
the fight is as hard as they are. The planner rolls that monster itself, one in
eleven each as WC does, before anything else, and rates Marshal by it; the event
then sets the formation to match, and the spoiler log says who he brings. The
eleven are cut in thirds by their level in the ordinary game - the one number the
ROM offers that tracks how late, and so how nasty, a monster is (their HP, attack
and magic are scaled to the chunk either way; their scripts are not):

| Marshal is | with two of (level in the ordinary game) | chance |
|---|---|---|
| easy (1) | Red Wolf (32), PlutoArmor (39), Barb-e (39), Sky Cap (40); or the Lobos under `-bmkl` | 4/11 |
| moderate (2) | Tap Dancer (43), Covert (44), Ogor (44), Dueller (53) | 4/11 |
| hard (3) | Fortis (54), Tyranosaur (57), Retainer (59) | 3/11 |

That order is a proxy, not a judgement of each fight: it is `MARSHAL_COMPANY` in
`boss_rush/bosses.py`, three tuples to move names between.

**Schedule.** For each non-final chunk: draw a total inside the chunk's range, draw
a composition with that total, draw bosses of those ratings without replacement,
shuffle the order. For the default 7 chunks the ranges are the design's table
(3-4, 4-6, 5-7, 5-8, 6-8, 6-9). For other lengths (5-9 chunks) the table is
interpolated by position, so the first and last normal chunks keep their ranges.
Supply check for the longest run: 9 chunks → 8 normal chunks × 3 = 24 bosses out of
about 50 in the pool.

**Per-boss audit** (the design's "unwinnable transitions"). Known from the code:

| Boss | Issue | Handling |
|---|---|---|
| Doom Gaze | flees; HP tracked across encounters | preset forces `-dgne` (removes Escape, sets `no_run`) ✔ |
| Phunbaba 3 | BabaBreath | excluded by default (`-srp3` to include); party removal off (§3.5) ✔ |
| Cranes | their fight is a pincer | pincer set per battle ✔ |
| Chadarnook | switch animation corrupts any background but its own; sprite's left edge shows | WC's existing fixes for shuffled bosses now also apply in this mode ✔ (before/after compared in the emulator) |
| SrBehemoth | the second one arrives as a back attack | same: forced front ✔ (battle type read in the emulator: 1 before, 0 after) |
| Vargas, Ultros 3 | formation event scripts | already disabled by WC |
| Ghost Train | Suplex bit | harmless |
| MagiMaster | Ultima on death can end a chunk | preset adds `-mmnu` ✔ (decided) |
| Wrexsoul | possession / Zinger | preset adds `-wnz` ✔ (decided) |
| any boss | Overcast, Condemned, Dischord carried into the next fight | carried, by decision (§3.5) |

**Audit, done** (`tools/playtest/boss_rush_audit.py`): nine 9-chunk seeds played to
the ending, in which each of the 48 pool bosses (Phunbaba 3 included, `-srp3`) was
fought in the arena between 1 and 8 times: planned formation starts, battle ends,
the chunk's script carries on. This audits the plumbing with a cheating party
(monsters pinned to 1 HP, party kept alive), not whether a fight is fair, and it
barely exercises long phase scripts; those get looked at by hand as they come up
(Chadarnook and SrBehemoth were, above).

**Standalone final tiers (T1-T3).** Only tier 1 has a pack (357 → formation 471);
tiers 2-3 (formations 512, 513) and Kefka (514) do not, and the tiers hand over to
each other through their AI scripts (engine). Standalone use needs: new packs in
free event-pack slots, the tier scripts cut before the hand-over, a check that the
reserve-replacement rule of the final battle does not fire for them (test), and
the FINAL scaling table split so tiers scale while Kefka does not. This is the
most uncertain part of the pool; it is scheduled late and the mode works without it.

**Final chunk.** The design wants three Final Bosses including Kefka, optionally
from the extended pool. On `main` the only final boss is Kefka; the others are the
`final-boss` roster (Q2). The planner treats the final pool as a list, so the first
version can run "hard, hard, Kefka" and gain the roster by merging that branch.
No 12-character lineup and no reserves: the chunk uses plain battles with the
current party.

### 3.7 Scaling

Existing behaviour (read, `battle/scaling.py`):
`scale = clamp(count × int(2 × factor) / 2, 3, max)`; enemy level = scale plus a
random −1…+2 applied **after** the cap; HP, MP, XP, GP = `(stat // ROM level) × level`,
capped at 65535, and only when the matching option is on. Dragons skip scaling
unless `-sed`; final formations skip it unless `-sfb`.

The design's table follows from characters + espers at 2.5:
(3 + 3) × 2.5 = 15 at the start, +2 per chunk × 2.5 = +5 levels, (8 + 8) × 2.5 = 40
before chunk 6.

**Built: a chunk-indexed scaling source** (`-lsbr`, `-hmbr`, `-xgbr LEVEL`, in the
scaling flag groups, so each excludes the other sources of its kind). The scale
level is read from a seed-built table indexed by the chunk counter
(`boss_rush/scaling.py`): LEVEL in the first chunk, rising evenly to the max scale
level (`-msl`) in the last chunk before the final one, and staying there.

    level(chunk) = first + (last − first) × chunk / (chunks − 2), rounded half up

| Chunks | Levels (preset: 15 → 40) |
|---|---|
| 5 | 15, 23, 32, 40, final 40 |
| 7 | 15, 20, 25, 30, 35, 40, final 40 (the design's table) |
| 9 | 15, 19, 22, 26, 29, 33, 36, 40, final 40 |

Check, 5 chunks, second chunk: 15 + 25 × 1/3 = 23.3 → 23. Unlike a per-count
factor it spans the same range at any length and does not move when characters or
espers are handed out. The random −1…+2 per monster still applies on top.
Read in the emulator over whole runs at 5 and 7 chunks
(`tools/playtest/boss_rush_run.py` asserts it per fight).

The final chunk's two pool bosses fight at the last level; Kefka is not scaled
(level 71), as in the normal game, unless `-sfb`.

### 3.8 Affixes

**As built** (`boss_rush/affixes.py`, `event/boss_rush.py` `affixes_mod`). Rolled per
fight at seed generation from a random stream of its own: 10% / 33% / 100% of fights
by difficulty (`-bra PERCENT` overrides), at most one each, none on the final chunk
unless `-braf` (then its two openers may have one; final Kefka never does). A kind
is drawn by weight among the kinds that fit the fight, then one affix of that kind.

| Kind (weight) | Affixes | Where it is applied |
|---|---|---|
| Stat (3) | Caffeinated / Heavy Hitter / Arcane / Slippery / Elusive: Speed, Battle Power, Magic Power, Evade, MBlock ×1.5 | enemy record (bytes: cap 255; evasions cap 100). Not offered unless the stat gains a tenth. |
| Nullify (3) | Fireproof, Antifreeze, Grounded, Inoculated, Aerodynamic, Shady, Surefooted, Waterproof | enemy record; a weakness to that element goes |
| Absorb (1) | Furnace, Icebox, Capacitor, Acquired Taste, Windmill, Sunbather, Deep Roots, Sponge | enemy record; likewise |
| Starts with (3) | Head Start (Haste), Guarded (Safe), Hard-Shelled (Shell), Mirrored (Reflect), Unseen (Clear) | **battle-load hook**, into the "status to set" bytes (`$3DD4`/`$3DE8`): the status is cast, not innate, so Dispel takes it. A record's own statuses 2-3 also go to `$3C6C` and cannot be removed, which is why the record is left alone. |
| Immunity (2) | twelve, one per status (Unstoppable: Stop, Insomniac: Sleep, ...) | enemy record |
| Toughness (2) | Armored / Warded: takes 1/3 less physical / magic damage | enemy record: defense `d` becomes `255 − (255 − d)·2/3`. (The game lets `(255 − d)/256` of a hit through, so "Defense ×1.5" would be nothing at 0 and everything at 170.) |
| Health (2) | Stout: HP ×1.5 | **hook**, after scaling (cap 65535). In the record it would be lost for those whose HP is capped, and shift what the scaling divides. |
| Levels (2) | Veteran: +5 levels | **hook**, added to `$3B18` after the scale level is set (`enemy.level` with scaling on only lowers HP and XP). |
| Back attack (2) | Backstabber | `InvokeBattleType(pack, BACK)`; only for formations the party meets head on, and not Chadarnook or SrBehemoth |

**Fit.** An affix is offered to a fight only if it changes at least half of the
fight's bosses (the formation's enemies that are boss enemies; hidden forms count):
Goddess, who absorbs Pearl, is offered neither Shady nor Sunbather. It is then given
to every enemy of the formation it changes, company included (Marshal's wolves, the
Piranhas). MagiMaster gets no element affix (WallChange rewrites them). No pool
enemy is shared between packs, so a record edit touches one fight.

**Hook.** One `JSL` at C2/2D4C (where a monster's record has just been loaded and its
level and HP scaled) to a routine in F0 with a table of six bytes per affixed enemy:
id, levels, status byte 1 mask, status byte 3 mask, HP flag. Monsters that join a
battle late (Rizopas, Chupon) are loaded at its start with the rest, and get their
waiting status when they appear (seen in the emulator).

**Announcement.** The promoter's field line before the fight ("Next up: Whelk! /
“Armored”: takes 1/3 less physical damage."), with a fade-in first between fights.
The player is committed by then and cannot open the menu, so it carries what an
in-battle caption would. The bookie's scouting does not tell of affixes. The spoiler
log lists each with the enemies it changed and the record's numbers
(`Rizopas: Heavy Hitter (Battle Power x1.5) - Piranha 13 > 19, Rizopas 14 > 21`).
An in-battle caption needs either a per-formation battle event (no helper exists to
add one) or a new battle-start hook; ~249 multi-line battle dialog ids are free.
Planned as a follow-up (step 9).

**Open.** The numbers are a first draft (×1.5, +5, 1/3, the weights). "Unseen" on a
seed without `-fvd` leaves the boss open to Vanish/Doom as any vanished monster is;
the preset does not add `-fvd`.

### 3.9 Between chunks

Built and verified (the first four items): after the promoter's word for a won
chunk, in this order -

- **Skills:** the planner (`boss_rush/roster.py`) spreads fixed totals evenly over
  the awards: 18 Lores, 150 Rages and 6 Dances at random (WC's objective results,
  called with `field.LongCall`), and the top two SwdTechs and Blitzes by name.
  SwdTechs and Blitzes still come with levels; the last two of each are learned at
  levels a run does not reach (44 and 70; 42 and Duncan), so those are what the
  awards unlock - "learn the next one" would be wasted whenever the specialist
  joins late, at a level that teaches the same techniques anyway. Skills are
  granted whether or not their user is on the roster yet. The totals are numbers
  to tune (`SKILL_TOTALS`).
- **MagiTek:** the advanced abilities (Bio Blast, Confuser, X-fer, TekMissile) are
  one switch in WC - its "Magitek Upgrade" objective result - so they are a
  milestone rather than a progression: the middle award throws it (after chunk 3
  of 7, 2 of 5, 4 of 9). `battle/magitek_upgrade.py` also reads the mode's own bit.
  The award's dialog mentions it only if somebody has the command.
- **Level sync:** every character on the roster but not in the party is raised to
  the average level of the roster (the game's own routine: never lowers, gives no
  esper bonuses, teaches what the level teaches). Their HP and MP are left as they
  were - the game's routine fills them, even when the level does not change, which
  would make the bench a free inn. The trainer by the right counter switches the
  sync off and on.
- **Character:** the planner fixes an order over all characters; the script recruits
  the first not yet on the roster (so the two left out of the draft come back in
  their turn). `RecruitCharacter` with `-sal` gives the roster's average.
- **Esper:** next in a seed-fixed order from those not offered in the draft.
- **Lineup:** the party menu opens, so the newcomer can go straight into the
  party. The manager by the left counter opens it again at any time.
- **The purse** (first of all, with the promoter's word): XP, GP and magic points
  that top the chunk's bosses up to the chunk's worth (§3.10). It also opens the
  vault's new offers, retires the bookie's card and brings the next two vendors.
- **Drops and steals:** setters exist (`set_common_drop` …); the planner assigns
  each boss a drop from a chunk-appropriate tier. (Not built.)
- **Flavor line** after each third boss, one per boss. (Not built.)

Counts at standard length (7 chunks): 3 + 6 = 9 characters and 3 + 6 = 9 espers,
as the design asks; 5 chunks give 7 of each, 9 chunks 11.

The spoiler log lists the draft's eight espers, the recruit order, each chunk's
esper and skills, and everybody's starting spells.

### 3.10 Economy and simulation

Built: `boss_rush/economy.py` and `boss_rush/vendors.py` (ROM-free; every number a
player can feel is a constant at the top of one of them), and
`tools/boss_rush_sim.py`.

**Why a purse.** Measured on a `-rush` seed: scaled to level L, a boss pays about
100-230 × L experience in total (`-be`), next to no GP (most pay 0) and 0-10 magic
points. Left alone that is a tenth of the XP the design's levels need and no
economy at all. So each non-final chunk has a *worth* in the three currencies, and
the promoter's purse is `max(worth − what its bosses are expected to pay, half the
worth)`: a seed of stingy bosses is as rich as one of generous ones, and what is
won above the worth is luck.

| Quantity | Value at 7 chunks | Constant |
|---|---|---|
| Starting GP | 20 000 | `STARTING_GP` |
| GP worth of a chunk | 15 000 rising evenly to 40 000 (165 000 in all) | `PURSE_GP` |
| XP worth of a chunk | what takes a party member from one entry level to the next: 15, 19.5, 24 … 42 | `FINAL_LEVEL` |
| Magic points worth | 50 a chunk | `MAGIC_POINTS` |
| Inn | 700 rising to 4 800 (4 Tents) before the final | `INN_TENTS` |
| Scouting | 15% of the last purse: 2 250 → 6 000 | `SCOUTING_SHARE` |
| Sparring | 25% of the last purse: 3 750 → 10 000; 8 in a run | `SPARRING_SHARE`, `SPARRING_LESSONS` |
| Study | 10% of the last purse: 1 500 → 4 000; 12 in a run | `STUDY_SHARE`, `STUDY_LESSONS` |
| Vault | equipment 40 / XP 20 / GP 20 / magic points 15 / restoratives 5, three independent rolls, no duplicate protection (the design's table); XP = 2 levels' worth at the next bosses' level, GP = half the chunk's worth, 40 magic points; equipment from tier 3 up | `PRIZE_*` |
| Vendor shelves | 8 wares each; tier weights slide from `FIRST_TIERS` (mostly tiers 1-3) to `LAST_TIERS` (mostly 3-5) with the chunk a vendor arrives after; consumables in lots of 1-6, thrown weapons 3-20 | `vendors.py` |

These are first guesses, made to hit the design's level targets and to keep every
purchase a choice; the simulator is the way to move them.

**The simulator** builds one seed's tables the way `wc.py` does (nothing is
written), rolls the planners for N runs and plays each by three ways of spending.
300 runs at the default length:

| | Design's target | Simulated (mean; 5%-95%) |
|---|---|---|
| Level entering the final, ignoring XP | ≈ 42 | 42.0 (42.0-42.0) |
| … most players (3 late bouts, a random vault pick) | 42-46 | 45.8 (44.4-47.5) |
| … chasing XP (all 8 bouts, every XP prize) | ≈ 50, at most +10 | 51.0 (49.2-52.8), +9.0 |
| GP in a run | — | 185 000 (+ up to 40 000 from the vault) |
| Staff's whole menu (inn and bookie every time, all lessons) | — | 144 200, 78% of it |
| Everything the vendors carry | — | 2.3 million, 12.5 × the run's GP |
| New lots one purse can buy | — | about 75% at every stage |

It also reports vault and boss frequencies, and exits non-zero when a target is
missed, so it can gate a change of constants. What it cannot tell us is whether a
schedule is *winnable* or fun; that needs play. Its players are simple: nobody
sells loot, nobody wears an Exp. Egg (which doubles bought and won XP), and a
boss's pay is estimated from the formation it opens with.

## 4. Order of work

| Phase | Deliverable | Done when |
|---|---|---|
| 0 ✔ | ROM available; playtest harness and reference data brought over from `door_rando_ruin_rewrite` (tools only); check the `-sli` overlap on a seed | harness boots a `main` seed |
| 1 ✔ | `-rush` flag + preset; start in the Coliseum; promoter runs the planned chunks of three bosses; Kefka; ending | `tools/playtest/boss_rush_run.py` plays a seed start to finish (21 battles, then the ending) |
| 2 ✔ | Planner: pool, points, budgets, schedule, spoiler | ROM-free tests pass; schedule matches the design's tables at 7 chunks |
| 3 ✔ | Carry-over hook (everything carries; the fallen stay down and in the party); per-boss battle setup (Cranes pincer; Chadarnook and SrBehemoth fixes); boss audit | every pool boss passes its arena scenario; statuses seen to carry in the emulator |
| 2b ✔ | Chunk-indexed scaling (§3.7), replacing the borrowed characters + espers scaling | boss levels 15 → 40 across the normal chunks at 5, 7 and 9 chunks |
| 4 ✔ | Esper draft (magicite on show), starting spells, +1 character and +1 esper per chunk, skill grants, level sync with its trainer, lineup manager | roster and espers grow 3 → 9 over a 7-chunk seed (`boss_rush_run.py`); trainer and manager checked (`boss_rush_staff.py`) |
| 5a ✔ | `GrantExperience` / `GrantMagicPoints` in ASM (§3.4.1); the trainer sells them at a placeholder price | the level 15 → 16 and spell-percentage checks hold in the emulator (`boss_rush_lessons.py`) |
| 5b ✔ | Vendors, inn, bookie, prize vault, purses; economy table (the trainer's prices and stock with it); the Backstage map; simulator | simulator meets the design's level targets (§3.10); every service checked in the emulator (`boss_rush_services.py`) |
| 6 ✔ | Treasure room (layout tooling, 50 chests, 15 limit) | room plays: every chest holds what the log says, the fifteenth shows the party out, the door stays shut (`boss_rush_treasure.py`) |
| 7 ✔ | Affixes (§3.8) | every affix of a seed is checked in battle against the log by `boss_rush_run.py` (a hard seed has one on every fight); announcements seen |
| 8 | Standalone T1-T3; final chunk from the final-boss roster | final chunk draws three final bosses |
| 9 | Crowd growth, lines, in-battle captions, Flags menu, docs, smoke tests | — |

**What phase 1 is and is not.** A `-rush` seed starts in the Coliseum's main hall
with the house emptied and the door to the world removed (Warp is already refused
there: the map's warp bit is clear). The promoter on the carpet offers the next
chunk; accepting runs its three battles back to back on the Coliseum's battle
background, then advances the chunk counter (event word 1). The last chunk is
provisional — two hard bosses, then final Kefka alone (a spare event pack pointed at
formation 514) fought in the real final room, from where the script joins the
game's ending. A game over, with no saves, starts the run again (decided: that is
the defeat). Phase 4 added the esper draft, starting spells and the awards
between chunks (§3.3, §3.9); phase 5 the economy and everybody who takes money
(§3.4, §3.10).

## 5. Testing

- **ROM-free unit tests** (planner): budgets respected, no repeats, compositions
  match the design's table, affix redundancy rules, vault weights within tolerance,
  vendor lists only contain "Y" items, determinism per seed.
- **`tests/rom_smoke.py`** picks up the new flag automatically.
- **Harness scenarios:** opening → first chunk → defeat; one per boss; carry-over
  of each status class; treasure-room ejection; a full 7-chunk run with a cheat
  party to reach the ending.
- **Simulator** for the economy targets.

## 6. Main risks

1. **Custom map work** (treasure room, replicas): no precedent on `main` beyond one
   in-place tile edit.
2. **Standalone final tiers**: depend on untested script and reserve behaviour.
3. **Carry-over hook** in a nearly full bank C2, next to existing hooks.
4. **Balance**: three unscaled final bosses in a row with four characters and no
   reserves is harder than anything WC asks today; the simulator bounds resources,
   not outcomes.
5. **Hidden dependencies of the unreachable world** on bits and RAM the arena
   reuses; mitigated by auditing before claiming anything.

---

## 7. Decisions and open questions

Decided:

- **Tooling and ROM.** Harness and reference data are ported from
  `door_rando_ruin_rewrite`; the ROM is supplied per session and never tracked.
- **Final chunk.** Plain `main` with the provisional final chunk; the custom final
  bosses come over later.
- **Chunk structure.** Three separate battles; everything carries as in the Kefka
  climb; fallen characters are not removed and replaced.
- **Drafts.** Characters through the game's party-select menu; espers through cards.
- **XP and magic points.** New ASM field commands from the start (§3.4.1), on two of
  Ruination's custom opcode numbers. No sparring battle.
- **Defeat.** A game over restarts the whole run: same seed, same schedule.
- **`-sli` save RAM overlap** (§0): being fixed separately; not part of this work.

Defaults taken unless you say otherwise:

- **Q6.** Vendor stock uses `-sli`'s existing model — each slot is one pack, bought
  whole, once — rather than per-unit counts (which need a new buy-menu design and
  ~160 bytes of save RAM instead of 20). Built that way; the vendors' tracking
  bytes are the first 24 of `-sli`'s first region (`$1CF8`-`$1D0F`).
- **Q7.** Chunk-indexed scaling (§3.7) instead of literal characters + espers.
- **Q8.** The normal world is built and left unreachable for now (§1).
- **Q9.** Affixes are announced in the field before each fight at first.
- **Q10.** "Snow Muffler" (item 162) has no Y/N in the addendum; treated as Y.
- **Q11.** Decided: the preset adds `-mmnu` (MagiMaster casts no Ultima) and
  `-wnz` (Wrexsoul hides in nobody). Phunbaba 3 is out (in with `-srp3`).
- **Q12.** The Phantom Train alternative theme is out of scope.

New, from building phase 1:

- **Q15.** Bought or won XP goes to every party member in full, the fallen
  included, with esper level-up bonuses and Exp. Egg doubling, as the design's
  bonus rules say (§3.4.1).
- **Q16.** Decided: "Mtek abilities" are the advanced MagiTek abilities, unlocked
  as one milestone (§3.9).
- **Q17. Defaults taken in phase 4**, all cheap to change: the bench's level sync
  does not heal (§3.9); skills are granted whether or not their user has joined;
  starting spells come from WC's spell tiers (§3.3); every award ends in the
  lineup menu.
- **Q18. Defaults taken in phase 5b**, all constants (§3.10): the economy's numbers;
  lesson stock of 8 sparring and 12 study per run; the inn rests the bench too;
  the vault's equipment starts at tier 3; vendors 19-24 stand backstage (§3.2);
  the preset gains `-sli`, `-ssf4` and `-npi`.
- **Q19. Defaults taken in phase 6** (all constants of `boss_rush/treasure.py`): the
  tier weights; supplies come in lots, thrown weapons and breakable rods count as
  supplies; what no vendor carries, no chest holds; the treasure room is
  compulsory before the first round; leaving early is allowed and final.
- **Q13.** Decided: the difficulty points in `boss_rush/bosses.py` stand, with
  Ultros/Chupon moved to easy and Hidon to hard, and Marshal in whichever third
  his company puts him (§3.6): 13 easy, 23 moderate (all eight dragons among
  them), 11 hard, plus Marshal.
