# The battle program, for someone about to read `final_boss/`

This is a tutorial, not a reference. It explains how FF6's battle works where the custom final bosses touch it, what Worlds Collide already changes there, what a new boss can and cannot use, and how the existing bosses are built. `README.md` in this directory is the reference (each boss's program, the helpers, the technical notes on attack values); `ARCHIVE.md` on `door_rando_ruin_rewrite` is the history.

Where a statement comes from watching the emulator and not from reading the game's code, it says "observed". Addresses are SNES addresses in bank C2 unless they say otherwise (`C2/1B25` is ROM offset `0x21B25`).

**Contents**

1. [What a final boss is](#1-what-a-final-boss-is)
2. [The battle engine in ten minutes](#2-the-battle-engine-in-ten-minutes)
3. [Monster scripts](#3-monster-scripts)
4. [Attacks: data, effects, looks](#4-attacks-data-effects-looks)
5. [What Worlds Collide already changes](#5-what-worlds-collide-already-changes)
6. [The `FinalBoss` framework](#6-the-finalboss-framework)
7. [The budget: what a new boss can use](#7-the-budget-what-a-new-boss-can-use)
8. [Where the bosses hook the engine](#8-where-the-bosses-hook-the-engine)
9. [The bosses, as examples to read](#9-the-bosses-as-examples-to-read)
10. [Testing](#10-testing)
11. [Traps we have fallen into](#11-traps-we-have-fallen-into)
12. [A reading order](#12-a-reading-order)

---

## 1. What a final boss is

The final battle is four formations in a row, the "tiers". The first three (the statues' arms, the tiger and machine, Girl and Sleep) are untouched. The fourth is formation `0x202` with one monster: enemy 298, "Kefka (Final)".

**Every custom final boss is enemy 298, in formation `0x202`, running Kefka's battle script, made over.** Nothing is added beside him: his stats, name, script, attack names, attack data, sprite and some of the battle's code are changed in place. That is why:

- the entrance (he descends), the music and the final death (he crumbles, the battle ends, the ending starts) all still work: they are Kefka's, keyed to his enemy and formation;
- a seed has exactly one final boss, so every boss can reuse the same few free resources;
- `-fb kefka` (the default) must change nothing at all: not a byte, not a random number drawn.

A boss is one Python class in one file. The randomizer builds a seed in three phases (CLAUDE.md, "Execution Flow"): read the ROM, modify the data, modify events, write. The boss's class is called at five points of the data phase:

| Method | Called from | What it is for |
|---|---|---|
| `enemies_mod(enemies)` | `data/enemies.py` | Stats, name, elements, status immunities, steal; helper enemies and the formation |
| `scripts_mod(scripts)` | `data/enemy_scripts.py` | His battle script (and helpers'). **Ability scaling runs after this.** |
| `data_mod(data)` | `data/data.py`, as data is written | Attack data, attack names, battle text, control lists |
| `sketch_mod(sketches)` | right after `data_mod` | What Sketch gives (the class's `SKETCH`) |
| `battle_mod()` | `battle/final_boss.py` | Assembly hooks and graphics |

The first three work on Python objects the randomizer later serializes. `battle_mod` writes code and graphics straight into the ROM image through `memory/space.py` (`Write`, `Reserve`, `Read`).

`final_boss/__init__.py` holds the registry: `_FINAL_BOSSES` (the roster, which `-fb random` draws from, in order) and `_EXTENDED_BOSSES` (asked for by name only). `final_boss.get()` returns the one instance for the seed.

---

## 2. The battle engine in ten minutes

All battle logic is in bank C2; battle graphics and animation are in bank C1 (and data in D0-D2). The two talk through a queue: C2 decides what happens and queues "show this" commands, C1 plays them. **Logic runs ahead of what you see**: in the emulator logs, damage is applied about 300 frames before its number appears.

### Entities

There are ten: four characters and six monsters. Almost every battle table is indexed by **entity × 2**: characters are 0, 2, 4, 6 and monsters 8, 10, 12, 14, 16, 18. The final boss is the first monster: **index 8**. In code this index is usually in `X` (the one acting) or `Y` (the target).

The tables you will meet again and again:

| Address | Indexed | What |
|---|---|---|
| `$3BF4` / `$3C1C` | entity | HP / most HP (words) |
| `$3C08` / `$3C30` | entity | MP / most MP (words) |
| `$3EE4`, `$3EE5`, `$3EF8`, `$3EF9` | entity | The four status bytes (below) |
| `$3DD4`, `$3DD5`, `$3DE8`, `$3DE9` | entity | Statuses **to set** by the strike in progress |
| `$331C`, `$331D`, `$3330`, `$3331` | entity | Statuses the entity is *not* protected from |
| `$3BE0`, `$3BE1`, `$3BCC`, `$3BCD` | entity | Elements: weak, half, absorb, nullify |
| `$3018` | entity | The entity's bit in a 16 bit target mask (characters low byte, monsters high byte) |
| `$3A74` | | Mask of who is present and alive |
| `$33A8` | monster | Enemy id (word): how a hook asks "is this the boss?" |
| `$3218` | entity | The wait to act (ATB): counts up, high byte 0 = ready |
| `$3AA1` | entity | Bit 0x20 back row, bit 0x04 protected from instant death |
| `$3C95` | entity | Bit 0x01 dies at 0 MP, bit 0x80 undead |
| `$33D0` | entity | Damage taken by the strike in progress (word, `0xFFFF` = none); `$33E4` = healed |
| `$3EB0` + n | | Script variables (section 3) |

Status bytes, by bit from 0: `$3EE4` dark, zombie, poison, magitek, clear, imp, petrify, death · `$3EE5` condemned, near fatal, image, mute, berserk, muddle, seizure, sleep · `$3EF8` dance, regen, slow, haste, stop, shell, safe, reflect · `$3EF9` rage, frozen, life 3, morph, chant, hide, dog block, float. (In *enemy data* the "dance" bit of the third byte is what makes final Kefka float; clear it to ground a boss.)

Elements, by bit: fire `01`, ice `02`, bolt `04`, poison `08`, wind `10`, pearl `20`, earth `40`, water `80`. Priority when several apply: absorb, nullify, half, weak. Enemy data has fields for absorb, nullify and weak but **not half**: `half_damage_mod` adds it.

### One action, start to finish

1. **Whose turn.** Each entity's wait counts up by its speed; when it is over, a character gets a menu and a monster's script is read.
2. **The script is read** (section 3). Each attack in it is turned into a *command* and an *attack id* (`C2/1DBF`: Fight, Magic `0x02`, enemy attack `0x0C`, Throw `0x08`, Jump `0x16`...), targets are chosen, and the action is **queued**.
3. **The action is carried out.** MP is paid (`C2/32B1`). For each strike: hit or miss, damage worked out, the attack's **special effect** run (a routine per attack, section 4), then **damage applied** to everyone at once (`C2/62EF`), statuses set, numbers and animation queued.
4. **Counters.** Everyone who was hit gets the second half of their script read ("when hit"). Records of what hit them (command, spell, element, attacker) are kept per target for the script's conditions.
5. **Deaths** are handled; a monster that died gets its script read once more as a catch-all, so it can do a last thing.

Three places in that flow carry most of our hooks:

- **`C2/1B25`, where a script's attack becomes a command.** Everything that gives a script attack value a meaning of its own lives here (`choices_mod`, `command_attacks_mod`, `jump_attack_mod`).
- **The special effect tables**, for anything an attack does per strike or per target beyond its data.
- **`C2/62F1`, just before damage is applied.** `X` is the attacker, `$B6` the attack id, `$33D0` holds every entity's damage. Anything like "the next hit is 9999", "he takes half in stage 3", "add up what the party lost" is done here.

### Death, and the final death

An ordinary monster that reaches 0 HP gets the death status and vanishes. Final Kefka's script begins its "when hit" half with *if I am dead: play the final animation and end the battle*. **Every boss keeps that block whole and first.** If a boss can die by its own action and not as a target (a recoil, running out of MP), see `death_in_own_counter_mod`.

---

## 3. Monster scripts

A script is a list of bytes: commands (`0xF0`-`0xFF`) and bare attack ids. It has two halves, split by `0xFF`: what he does on **his turn**, and what he does **when hit**. In Python they are `data/enemy_script_commands.py` objects in `script.instructions`.

| Byte | Python | Meaning |
|---|---|---|
| attack id | `Spell(id)` | Use this attack |
| `F0 a b c` | `RandomAttack(a, b, c)` | One of three, evenly (`0xFE` = nothing) |
| `F1 t` | `SetTarget(t)` | Target for the attacks that follow in this turn, until another is named |
| `F3 lo hi` | `Message(id)` | A line of battle text at the top |
| `F5 anim how mask` | `ChangeEnemies` | Bring monsters in or take them out (`how` 0 = in with all HP) |
| `F6 01 a b` | `RandomItem` | Throw item a or b (a monster's throw is a kill, whatever the weapon) |
| `F8 var val` | `Arithmetic` | Set a variable (`0x80 | n` adds, `0xC0 | n` subtracts) |
| `F9 op var bit` | `Bits` | Set (1) or clear (2) a bit of a variable |
| `FA kind a b` | `Animate` | A script animation (the boss flashes, Kefka's head, ...) |
| `FB a b` | `Misc` | Reset his timer, and other odds |
| `FC cond a b` | `If` | A condition |
| `FD` | `EndTurn` | The turn ends here |
| `FE` | `EndIf` | End of a block |
| `FF` | `EndMainLoop` / `EndScript` | End of a half |

### How it is read (observed)

This is the part to get right, and it is not obvious.

- **Every turn, reading starts at the top.** Conditions are tested again each time.
- A **block** is everything from an `If` (or several in a row, all of which must hold) to the next `EndIf`. If a condition fails, reading skips to just after that `EndIf`.
- Statements outside any condition are simply done as they are read.
- **`EndTurn` ends the turn and leaves a bookmark.** Next turn, when reading gets back into that block, it goes on from the bookmark. So `A, EndTurn, B, EndTurn, C` in a block is three turns in order.
- **A block that runs to its `EndIf` ends the turn and clears the bookmark**, so whatever is below starts over next time.
- To do something *and carry on* in the same turn, end the block with a condition that is never true (we use "five or more characters alive"): what came before it is done, and reading continues after the `EndIf`.

So a staged boss is written highest stage first:

```
If(HP below 35%):  turn, EndTurn, turn, EndTurn, turn, EndIf
If(HP below 60%):  turn, EndTurn, turn, EndIf
turn, EndTurn, turn, EndTurn, turn          (end of the half)
```

The stage is checked before every turn. When he drops a stage mid-list, the new block starts from its first turn.

### Timing: read now, done later

**Conditions and choices are evaluated as the script is read. Attacks, and also variable and bit commands, are queued and done afterwards, in order.** A boss was broken by this: a block set a variable to zero, then a choice (which runs code at read time) wrote that variable; the queued "set to zero" then ran *after* the choice and erased it. Do not initialise in the script what read-time code writes.

A condition on his own HP leaves *himself* as the target of what follows: put `SetTarget(default)` before attacks in HP blocks.

### Conditions we use

| `FC` | Arguments | True when |
|---|---|---|
| `01` | command a or b | He was last hit with that command (Magic `02`, X-Magic `17`, Lore `0C`, esper `19`) |
| `02` | spell a or b | ... with that spell. Sticky: the record is only rewritten by spells, so test `01` first |
| `04` | element mask | ... with one of those elements |
| `05` | | He was hit at all (leaves the attacker as target) |
| `06` | target, percent | HP below this **percent** (WC changed it from a raw number) |
| `08` / `09` | target, status number | Has / lacks a status (number = byte × 8 + bit: haste 19, reflect 23) |
| `0B` | n | His timer is above n |
| `0C` / `0D` | var, n | Variable below / at least n |
| `12` | monster mask | Those monsters are dead or absent (mask 0 = himself) |
| `13` | 0, n | At least n characters alive (n = 5 is never true) |
| `14` / `15` | var, bit | Bit set / clear |

**One condition slot is free, `0x0A`.** Three helpers and two bosses each put a condition of their own there, so a boss has one of: `CHANCE` (true n times in 256), `DAMAGED` (this hit took HP), or its own.

### Targets

`36` himself · `37`/`38` all monsters but him / all monsters · `39`/`3A` one monster but him / one monster · `43` all characters · `44` one character · `45` who hit him last · `47` the default: no target named, so the game aims the attack itself (who hit him, in the "when hit" half). There is no target for "the character in this variable": that needs code (Kijin's `own_targets`).

### Variables

`F8`, `F9`, `FC 0C/0D/14/15` address variables by number.

- **0 to 3** (`$3EB0-3`) are the battle's and start at zero. Final Kefka's entrance uses bits 0 and 1 of variable 0. `DAMAGED` keeps its state in 2 and 3.
- **4 to 35** (`$3EB4` up) are **carried from battle to battle** (the game loads and saves them). A boss that uses them must set them at his first turn.
- **36** (`0x24`) is one byte of the monster's own.

Every monster in the battle reads the same battle variables, which is how helpers and boss talk (Star Eater's Spirits read his "last stage" bit).

---

## 4. Attacks: data, effects, looks

An attack is an id (0-255). Ids 0-53 are spells, 54-80 the espers', 81-84 scrolls, then sword techs, blitzes, dances, slots, magitek, and from 139 up the lores and monsters' own. Each has:

**14 bytes of data** at `0x046AC0 + id × 14`:

| Byte | What |
|---|---|
| 0 | Targeting (`0x43` one, `0x63` whoever the script says, `0x6E` the whole party, `0x04` everyone) |
| 1 | Elements |
| 2 | Flags: `0x01` physical, `0x02` misses the death-protected, `0x20` ignores defense, `0x40` damage not split |
| 3 | Flags: `0x02` not reflected, `0x08` Runic can take it, `0x80` damage is to MP |
| 4 | Flags: `0x20` cannot be dodged, `0x80` damage is a fraction of HP |
| 5 | MP cost |
| 6 | Power |
| 7 | Flags: `0x01` shows "miss" where its status does not land |
| 8 | Hit rate |
| 9 | **Special effect** (`0xFF` none) |
| 10-13 | Statuses it sets (same layout as the status bytes) |

Monsters pay MP too, and "can't cast" when they run out.

**A special effect** is a number that picks a routine from two tables: one run once per strike (`C2/42E1`), one once per target (`C2/3DCD`, `Y` = target). Effects **`0x45`, `0x46`, `0x47` do nothing in the game**: they are ours. A boss that needs more than three shares one and looks at `$B6` (the attack id) inside it.

**An animation** (14 bytes at `0x107FB2 + id × 14`) and **a name**. `new_attack_mod(data, slot, source, name, animation_source)` copies another attack's data into a slot, gives it a name, and takes its looks from any attack.

**A monster's "Special"** is not an attack slot: it is a per-enemy blow with a name and an effect byte (`special_name`, `special_effect`...). A boss has one. A second special-like attack needs a slot.

### Slots

A new attack needs an id nothing else uses. There are five:

- **Goner, HyperDrive, Revenger**: only final Kefka's script has them.
- **Confusion (170), Clear (164)**: the game never uses them.

Every boss draws on those five and nothing else. That is the hardest limit on a design: **five custom attacks**, fewer if the boss casts the real HyperDrive. Ways around it we have used: one slot whose effect behaves differently by a flag; a vanilla attack whose damage is replaced in the damage hook (Kijin's second Ianuki hit is a real Shock Wave).

---

## 5. What Worlds Collide already changes

Before any boss, the randomizer has changed the battle program in ways a boss must live with.

**The HP condition is a percentage** (`hp_check_command_mod`). `If(0x06, target, 56)` is "below 56% of most HP". Thresholds are therefore whole percents: a design's "37000 of 65535" becomes 56% = 36700.

**Enemy levels are scaled** (`-sed`, `-msl`, and friends; `battle/load_enemy_level.py`). Bosses give stats as multiples of final Kefka's, not absolutes, so they follow whatever the seed does to him. `LEVELS` on the class adds levels on top.

**Ability scaling** (`-ase`, `-asr`) is the one that bites, in two places:

- *At build time*, after the boss's script is written, every script is walked and attacks it knows are replaced by "tier" values. The final battle's enemies and the boss's helpers are skipped unless `-sfb`.
- *In battle*, at `C2/1B22`, a tier value in **any** script is turned into a spell picked from that tier, right before `C2/1B25`.

So attack values `0x36-0x50` and `0x55-0x60` belong to ability scaling; a tier pick can come out as almost any real attack id; and with `-sfb` the spells written in a boss's script change. The "Technical notes" at the end of `README.md` have the full map of who owns which values and the eight rules that keep them apart. Read them before giving any script value a new meaning.

**Final Kefka's own attacks are protected.** With any `-fb`, Goner and HyperDrive are taken out of the scaling tiers so no other monster is handed a boss's remade attack. Revenger, Confusion and Clear are in no tier (the build checks).

**Other script changes** are all for named enemies (Wrexsoul, Chadarnook, MagiMaster, Doom Gaze...) and happen before the boss's script is written. They matter only for space: `-cmd`, `-be`, `-rechu` and ability scaling add a few bytes each.

**Who the boss is, is told to the player** by the Fanatics' Tower hint and the Secret Book objective: `HINT_NAME`, `HINT_PRONOUN`.

---

## 6. The `FinalBoss` framework

`final_boss/final_boss.py` is the base class: Kefka, who changes nothing, plus about fifty helper methods the bosses share. A boss file has a predictable shape:

```python
class Example(FinalBoss):
    NAME = "Example"
    SKETCH = "Ultima"
    HP = 60000
    DEFENSE = 1.2                       # of final Kefka's
    # constants: attack slots and names, effect numbers, script conditions, variables...

    def enemies_mod(self, enemies):     # stats
    def scripts_mod(self, scripts):     # the program, as documented in README.md
    def data_mod(self, data):           # new_attack_mod(...) for each custom attack
    def battle_mod(self):               # sprite, then one *_mod() per mechanic
    def some_mechanic_mod(self):        # an assembly hook, with a comment saying where and why
```

Every `scripts_mod` does the same surgery on Kefka's script: keep his **entrance** block (the first block), replace his turns, keep the **end-of-turns marker**, keep the **death block**, replace his answers.

Finding the helper for a need:

| You want | Use | Read it in |
|---|---|---|
| A different sprite, bigger, recoloured | `giant_sprite_mod` | any boss |
| A new named attack | `new_attack_mod` | any boss |
| More than three options in a turn; aimed options; "A then B" options; thrown items | `choices_mod` | Reactor EX (simplest), Kijin (all of it) |
| A script value that is a command (jump, throw) | `command_attacks_mod`, `jump_attack_mod` | Grampaluma, Ultimaro |
| "Was I damaged?" / "one time in n" in a script | `damaged_condition_mod`, `chance_condition_mod` | Reactor EX, Grampaluma |
| Half damage from an element | `half_damage_mod` | Star Eater |
| An attack that also sets a status at its own odds, or a random one | `status_chance_mod`, `random_status_mod` | Uncle Ulty, CzarDragon |
| Damage by experience, damage to MP too | `experience_damage_mod`, `mp_damage_mod` | King Pug, Juggernaut |
| Other monsters in the fight | `helper_enemy_mod`, `helpers_mod`, `helpers_layout_mod`, `helper_palette_mod` / `helper_sprite_mod` | Grampaluma (called in), CTRL/ALT/DEL (there from the start) |
| His attack looks like an enemy's special, or the reverse | `attack_special_animation_mod`, `special_attack_animation_mod` | Negarapa, Uncle Ulty |
| Recolour an attack | `attack_colors_mod` with `tint(r, g, b)` (in `data_mod`, after the slot is made); `battle_attack_colors_mod` for an attack with no slot of its own | Ultimaro, Number 060, Kijin |
| Text before the big attack | `goner_text_mod`, `goner_sprite_mod` | Ultimaro, Reactor EX |
| A harder version behind `-fbhm` | `self.hard_mode` | Juggernaut, King Pug, Atmorpheus |

Everything else is a hook the boss writes itself. The pattern is always:

```python
START, END = 0x262f1, 0x262f4                       # what is there, in a comment
assert Read(START, END) == [0x64, 0xf0, 0x64, 0xf2]  # fail the build if the ROM is not what we think
routine = Write(Bank.F0, [ ...original bytes..., ...our code..., asm.RTL() ], "name")
Reserve(START, END, "name", asm.NOP()).write(asm.JSL(routine.start_address_snes))
```

Code goes in **bank F0** (lots of room); the replaced bytes become a `JSL` there. When the site only has room for a 3-byte `JSR`, a tiny stub in C2 does the `JSL`. Every hook that is not purely about the boss's own attack **asks whose battle or whose script it is** (`$33A8` against `self.enemy_id`) and otherwise does exactly what the game did.

---

## 7. The budget: what a new boss can use

| Resource | How much | Notes |
|---|---|---|
| Attack slots | 5 | Goner, HyperDrive, Revenger, Confusion, Clear |
| Special effects | 3 | `0x45`-`0x47`; share one and switch on `$B6` for more |
| Script conditions | 1 | `0x0A` |
| Script variables | 0-3 freely (mind Kefka's two bits); 4+ if set first | |
| Script space | about 300-380 bytes for his script | All scripts share 14672 bytes. If they do not fit, the boss's script is moved to a 384-byte spare block, so that is the ceiling |
| Choice values | 33 lists, less his own attacks in that range | `choice_value(n)`, `CHOICE_AVOID` |
| Bank C2 | a few bytes per hook | Nearly full with many flags. Put code in F0 |
| Bank F0 | plenty | |
| Battle text lines | Goner's line, plus four of Vargas's that WC frees | `goner_text_mod(..., room = True)` |
| Animation palettes | 8 | `add_palette` |
| Monster palettes | 4 | `add_monster_palette` |
| Graphics | one sheet of 16×16 tiles (128×128 pixels) for the whole formation | One monster can be 2x a normal sprite; three cannot |
| Helper enemies | 2 kinds (enemies 382 and 380) | `HELPER_ENEMY`, `SECOND_HELPER_ENEMY` |

And the rules that are not about size:

- **Change nothing unless the boss is chosen.** Check with the `fbtest` reference checksum.
- **Add to the end of the registry.** `-fb random` draws by position.
- **Nothing shared may change.** Not a spell's data, colors or name. Give the boss a copy in a slot.
- **Prefer the script.** If a script can do it, do not hook the engine. If a hook is needed, scope it to the boss.
- **The opening move must be survivable**: it cannot kill, or is weak, or lands after the party has acted.
- **Meteor and Ultima** belong to CzarDragon in the roster; extended bosses are exempt.
- **Ask about a hard mode** before changing a boss for difficulty.
- **Look at it.** Anything visual is checked in the emulator before it is described.

---

## 8. Where the bosses hook the engine

So that an address in a boss file is not a mystery:

| Address | What the game does there | Used for |
|---|---|---|
| `C2/09B4` | Works out where Condemned counts from | Negarapa, Number 060: their own counts |
| `C2/1323`, `C2/1350` | Applies an entity's net HP / MP change | `mp_damage_mod`; Number 060's cost number that is only shown |
| `C2/1B22` | (WC) ability scaling's tier pick | not ours: see section 5 |
| `C2/1B25` | Chooses the command for a script's attack | `choices_mod`, `command_attacks_mod`, `jump_attack_mod` |
| `C2/1D55` + 2n | Table of script conditions | Condition `0x0A` |
| `C2/2428` | Decides whether this is the final battle's tiers | The playtest ROMs' "start at tier 3" NPC only |
| `C2/2DC9` | Loads a monster's weak elements | `half_damage_mod` |
| `C2/32B6` | Pays an action's MP | Number 060 pays twice, dies without; its own Haste is made unreflectable there (the attack's data, as loaded) |
| `C2/3DCD`, `C2/42E1` | Special effect tables (per target, per strike) | Every `0x45`-`0x47` effect |
| `C2/3F65` | Golem's effect | `golem_mod` |
| `C2/4BFA` | "Has his script run this batch of counters?" | `death_in_own_counter_mod` |
| `C2/62F1` | Applies a strike's damage | Reactor EX, Kijin, Number 060, CTRL/ALT/DEL, and others: the general-purpose hook |
| `C2/642D` | Carries out a script animation (`FA`) | Animations of a boss's own: a shake, a dim, a half wait |
| `C2/3687` | Gives the attack's own id as the name to show | Kijin: Shock Wave after Ianuki is named Ianuki, and made undodgeable there (the attack's data, as loaded) |
| `C2/A96B` | The final death's crumble | Bosses with helpers or lowered sprites |
| `C1/9CD8` | An attack's animation data has been copied to RAM | `battle_attack_colors_mod` |
| `C1/CDC4`, `C1/CDDF` | The two animation commands that step a character to the other row | Kijin's Faultline: only from the back row |
| `C2/D01A`, `C2/C4A4` | Formation molds and their sprite lists | `helpers_layout_mod` |
| `C1/1333` | Draws the tiers | Playtest ROMs only |

Two hooks at the same address cannot coexist; `Reserve` fails the build. In practice: one boss uses one of the three `C2/1B25` mods, and one `C2/62F1` hook.

---

## 9. The bosses, as examples to read

In the order I would read them. Each line says what the file teaches.

**Roster**

- **CzarDragon** (`czar_dragon.py`): the shortest. Stats, a sprite of its own, a script of spells, one attack that sets a random status. Read this first.
- **Negarapa**: an opener that sets Condemned on everyone with her own counts; an attack that looks like an enemy's special. First look at a `C2` hook (`condemned_count_mod`).
- **Ultimaro**: the jump as a script value; recoloured attacks; a custom Goner picture and text.
- **Uncle Ulty**: Seize, Entwine and Discard working for a monster; scripted cycles; a status with odds of its own; his special shown as an attack.
- **Grampaluma**: helpers called in by the script; throws and jumps as script values; Sweep, which resets the party's wait (later reused as CTRL/ALT/DEL's Desync).
- **King Pug**: the most varied. A weakness attack (`WEAKNESS`), a ward that changes his elements, a charge turn, an attack whose damage is by experience, statuses capped per cast, a hard mode.
- **Juggernaut**: mirror-casting the party's espers; Golem's wall for a monster; damage to MP alongside HP; a counter that depends on what he was hit with; a hard mode.
- **Atmorpheus**: two turns that must follow each other whatever his HP (read his `scripts_mod` for how); a condition of his own; a recoil that can kill him.

**Extended**

- **Dark Unicorn**: blows at 1.5 and 2.5 times a normal one; a permanent "aegis" entered by a counter; Reflect handled in the script.
- **Star Eater**: four helpers with a sprite drawn for them, called in waves; answers to particular spells done purely in the script.
- **Reactor EX**: the first `choices_mod` boss and the simplest. A count kept by the script that changes what an attack does; "the next hit does 9999"; "the next attacker takes the same".
- **Kijin**: a marked target kept in a variable, chosen at read time; targets of his own; paired lists; throws through choices; the damage hook used four ways.
- **Number 060**: a second resource (MP) that kills him; costs paid twice with a number shown; stages by a condition of his own; a status that persists.
- **CTRL/ALT/DEL**: three monsters with a script each, present from the start; a revive written in the dying monster's own script; the second helper enemy.

---

## 10. Testing

From the `final-boss` worktree:

| Check | Command | What it tells you |
|---|---|---|
| Unit tests | `python3 -m unittest discover -s tests -q` | Flags and parsing |
| Nothing changed for Kefka | `python3 wc.py -i ROM -o out.smc -s fbtest`, md5 starts `c42108fa02b5` | A boss leaked into the default seed if not |
| Smoke builds | `python3 tests/rom_smoke.py --rom ROM` | Every boss builds, alone and with scaling flags (about 170 builds) |
| Playtest packs | `build_packs.sh TAG` | Every boss and hard mode builds with the **full playtest flag string**. The only check that fills bank C2 |
| Random flags | `flag_sweep.py ROM 6` | Every boss with random mixes of script-related flags |

Then the emulator (`claude_reference/final_boss_playtest/` on the notes branch). `kj_test.py HOME ROM FRAMES` boots a seed straight into the final battle and logs what is shown, HP, MP, statuses and script variables; environment variables set the party up (`HP`, `TOPUP`, `SAFE`, `BACK`), push the boss around (`HISHP`, `HISMP`, `HPS`), force a choice list (`PATCH`), force the stray-byte condition (`POKE=ef:08`), and take screenshots (`SHOT`, `SHOTEVERY`).

**Build the test seed with the playtest's battle flags**, not plain ones:

```
-s uc4 -sc1 terra -sc2 locke -sc3 edgar -sc4 sabin
-stl 40 -lsced 2 -hmced 2 -xgced 2 -ase 2 -msl 40 -sed -bbs -be -bnu -res -fer 0 -escr 100 -dgne -wnz -mmnu -cmd
```

and once more with `-sfb`. Four bosses shipped broken to playtesters because they were only ever run with plain flags.

What "tested" should mean for a new boss: every list seen to produce its attacks; every custom attack seen on screen; each stage entered; an ordinary kill and any special death seen through to the crumble; and the whole thing again under the flags above.

---

## 11. Traps we have fallen into

Each of these cost a debugging session. The README's change history and the ARCHIVE have the full stories.

1. **Plain-flag testing.** See above.
2. **Script values that someone else owns.** Ability scaling claims ranges of attack values and rewrites scripts after the boss's is written. Any value given a meaning must be checked against the map in the README's technical notes.
3. **Unscoped hooks.** A script value given a meaning for the boss had that meaning in every monster's script in the seed. Always ask whose script it is.
4. **Reading a scratch byte you did not set.** A hook read a byte only one path wrote; on the other path it was garbage, and non-zero outside the test harness.
5. **Read time versus queue time** in scripts (section 3).
6. **Variables 4 and up carry over** from earlier battles.
7. **Kefka's own bits** in variable 0.
8. **Immunities come in pairs.** An enemy protected from Slow is protected from Haste. A boss that hastes itself can be slowed.
9. **A monster's throw is a kill**, whatever the weapon: 9999, or for the strongest what is left of more than a damage can be. Kijin sets his throws' damage where it is applied.
10. **Dead entities are kept at 0 HP.** You cannot set a dead monster's HP and then revive it; bring it back first.
11. **Split damage.** Attack powers only compare after halving for multi-target attacks without the "not split" flag.
12. **`FC 02` is sticky**; `FC 03` is "hit by an item", `FC 04` is the element one.
13. **Bank C2 and script space run out** only with heavy flag sets.
14. **Descriptions written from data.** Several animations did not look like what the data suggested. Look.
15. **`$F8` is not scratch** during script reading; `$EE` and `$EF` are.
16. **Rows are kept twice.** The battle's data has a character's row (`$3AA1`); the graphics keep their own (`$2EC5`, 32 bytes a character) and only two animation commands change it (R.Polarity's script). Changing the data alone leaves the character standing in the wrong row.
17. **A heal is not shown unless something shows it.** Adding to HP directly is silent; `$33E4` (healed) of the entity, written where damage is applied, shows the green number. For an attack on MP, what it heals goes to MP: add the HP yourself and write the number.
18. **`battle_mod` runs before the attacks' data is written.** Anything that edits a remade slot's animation record (colors) belongs in `data_mod`, after `new_attack_mod`.
19. **Do not reuse the name of an address.** The hooks are Python that writes assembly: `command = 0xef` and, further down, `for ... command in entries` is a hook that writes to `$00`. It builds, and nothing fails until the value is not 0 (Kijin's Throw froze the game this way). Assert the addresses after any loop near them.
20. **`$00` and `$01` must stay zero.** The graphics code (bank C1) uses them as its zero.
21. **There are disassemblies.** `claude_reference/bankC1.txt` and `ff6_bank_c2.txt` on the notes branch are commented disassemblies of the graphics and logic banks. Read them before guessing from bytes.
22. **A target stays for the rest of the turn.** After an attack that named a target (a `SetTarget`, a choice entry with one, `own_targets` code), the next attack in the same turn has it too unless it names its own. `Target(0x47)` or `(attack, 0x47)` gives an attack back to the game's own aim. (Kijin's last turn hit one character; Number 060 cast Oblivion on itself.) See the README's technical notes.
23. **A turn's attacks are all aimed before the first lands, and `Arithmetic` runs after the choices were read.** The second attack of a turn cannot know what the first did; a variable a choice's code reads cannot be set by `Arithmetic` in the same turn.
24. **MP changed outside the game's own way does not refresh the menus.** Set `0x80` in `$3204` of the character (as `C2/138A` does), or spells stay greyed (or stay white) by the old MP.

---

## 12. A reading order

1. This file.
2. `final_boss/__init__.py`: the registry, forty lines of logic.
3. `final_boss/final_boss.py`, top to `sketch_mod` (the first 90 lines): the base class and its five methods.
4. `czar_dragon.py` whole, with its section in `README.md` beside it: see a program become a script.
5. `README.md`, "How a final boss is made" and "Shared helpers".
6. `reactor_ex.py`: `scripts_mod` (the choice lists and the block structure), then `effects_mod` and `armed_mod` (a special effect and the damage hook). This is the template for a mechanic-heavy boss.
7. `final_boss.py`, `choices_mod`: one long hook, heavily commented; it shows every pattern (scoping, a C2 stub, bank F0 data tables, returning "no action").
8. `README.md`, "Technical notes" at the end.
9. Then whichever boss does what you want to build next (section 9).

When something in a boss file is unclear, the comment above the method says where in the game the hook sits and what the registers hold there; the README says what the player should see; the ARCHIVE (search the boss's name) says what was tried and why it is the way it is.
