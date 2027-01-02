# LLM Developer Guide for Final Fantasy VI Worlds Collide

This guide is designed for LLMs (such as Claude, GPT-4, Cursor, Gemini, Copilot) to understand the codebase structure, coding paradigms, core abstractions, and constraints of the Final Fantasy VI Worlds Collide randomizer project.

> [!IMPORTANT]
> **SELF-UPDATE MANDATE**: If any changes you make to the codebase during your work affect existing patterns, add new modules, change core APIs, or introduce new paradigms, you **MUST** update this file (`llms.md`) and `agents.md` as part of your changes to keep future AI agents correctly instructed.

---

## 1. Repository Blueprint

The repository is modular and structured as follows:

- **Root Directory**:
  - [wc.py](wc.py): Central entry point. Orchestrates memory loading, parsing, modding, and writing.
  - [seed.py](seed.py): Manages random number generation and seeding based on seed strings and flags.
  - [sprite_hash.py](sprite_hash.py): Generates validation hashes based on settings and versions.
- [args/](args/): Flag and argument parsing. Every gameplay subsystem has a corresponding file here (e.g. `items.py`, `bosses.py`, `scaling.py`).
- [memory/](memory/): Core ROM memory abstractions. Manages memory range reservations, heap allocations, and bank writing.
- [data/](data/): Data modeling representing ROM records (characters, items, spells, shops, bosses). Parses bytes into objects, modifies them, and writes them back.
- [instruction/](instruction/):
  - [asm.py](instruction/asm.py): Python wrappers for 65816 CPU assembly instructions.
  - [field/instructions.py](instruction/field/instructions.py): Python classes for SNES map event script bytecodes.
  - [field/custom.py](instruction/field/custom.py): Dynamically generated assembly-level custom event commands.
- [event/](event/): Game event logic. Each key quest/location has its own script (e.g. `airship.py`, `daryl_tomb.py`).
- [battle/](battle/): Battle logic, level scaling math, and multipliers.
- [bug_fixes/](bug_fixes/): Assembly-level bug fixes for the original game engine (e.g. Magic Evade bug).
- [settings/](settings/): Handles specific gameplay patches (e.g. speed-up/sprint mechanics, permadeath).
- [utils/](utils/): Helper functions for compression, random weightings, and lists.

---

## 2. Dynamic Option Processing (`args/`)

All CLI options must be declared inside a module in `args/` and registered in [arguments.py](args/arguments.py).

### How to Add a New Option
Every module in `args/` (e.g., `args/misc.py`) must implement three key hook functions:

1. `parse(parser)`: Register command-line arguments using standard `argparse` options.
2. `process(args)`: Validate options and assign computed properties to the `args` object.
3. `flags(args)`: Return the string flags corresponding to the active setting (crucial for seed RNG hash consistency).

#### Example Module Pattern:
```python
# args/my_new_subsystem.py
def parse(parser):
    group = parser.add_argument_group("My Subsystem Settings")
    group.add_argument("-mns", "--my-new-setting", action="store_true", help="Enable awesome new feature")

def process(args):
    # args is the global Arguments object
    if args.my_new_setting:
        # Perform computation or set internal flags
        args.calculated_setting_value = 42

def flags(args):
    # Return string representation of settings for the seed generator
    if args.my_new_setting:
        return " -mns"
    return ""
```

---

## 3. ROM Space & Allocation Abstractions (`memory/`)

Worlds Collide manages ROM modifications through the `Space` class in [memory/space.py](memory/space.py). **Never** write bytes directly to raw offsets manually.

### Core Functions:
- `Reserve(start_address, end_address, description, clear_value = None)`: Claims a static block of the original ROM. Useful for overwriting/hooking vanilla code.
- `Allocate(bank, size, description, clear_value = None)`: Dynamically allocates an unused chunk of the specified size in a designated SNES bank (e.g. `Bank.C0`, `Bank.C4`, `Bank.F0`).
- `Write(destination, data, description)`: Wraps `Reserve` or `Allocate` depending on whether `destination` is a bank or an address, flatly writing the instruction array.
- `Read(start_address, end_address)`: Extracts a list of raw bytes from the ROM.

> [!CAUTION]
> **Space Conflicts**: The `Space` framework asserts that no two spaces overlap. Overlapping address reservations will raise a `RuntimeError` immediately upon randomizer execution. Always use `Allocate` when writing new subroutines to let the memory manager handle addresses safely.

---

## 4. 65816 Assembly Engine (`instruction/asm.py`)

When modifying the game engine's assembly, use the instruction classes defined in [instruction/asm.py](instruction/asm.py) rather than raw bytes or custom compiler scripts.

### Basic Assembly Example:
```python
import instruction.asm as asm
from memory.space import Bank, Write

src = [
    asm.A8(),                   # Set 8-bit accumulator register mode
    asm.LDA(0x1F60, asm.ABS),   # Load byte from RAM address $1F60
    asm.XOR(0xFF, asm.IMM8),    # Bitwise XOR with $FF
    asm.STA(0x1F60, asm.ABS),   # Store byte back to RAM address $1F60
    asm.RTS(),                  # Return from subroutine
]

# Dynamically allocate this subroutine in Bank C0
space = Write(Bank.C0, src, "my custom memory toggle routine")
subroutine_address = space.start_address
```

### Register Modes & Width Modifiers:
- `A8()`, `XY8()`, `AXY8()`: Sets register sizes to 8-bit.
- `A16()`, `XY16()`, `AXY16()`: Sets register sizes to 16-bit.
- Always match the operand widths in instruction wrappers (`asm.IMM8` vs `asm.IMM16`, `asm.ABS` vs `asm.LNG_X`).
- Use labels inside source lists for branches to avoid hardcoded byte counts:
  ```python
  src = [
      asm.LDA(0x0200, asm.ABS),
      asm.BNE("SKIP_ACTION"),  # Branch to label string
      asm.INC(),
      "SKIP_ACTION",            # Label declaration
      asm.RTS(),
  ]
  ```

---

## 5. Event and Custom Opcode Scripting

Worlds Collide handles quest and dialogue scripting using SNES map event bytecodes.

### 5.1 Standard Field Scripting (`instruction/field/instructions.py`)
Field scripts represent in-game engine scripts. Standard instructions mapped to Python classes include:
- `SetEventBit(bit)`, `ClearEventBit(bit)`
- `BranchIfEventBitSet(bit, destination)`, `BranchIfEventBitClear(bit, destination)`
- `Dialog(dialog_id)`, `AddItem(item_id)`, `AddEsper(esper_id)`
- `LoadMap(map_id, direction, default_music, x, y)`, `FadeLoadMap(...)`

> [!WARNING]
> Every script path **MUST** terminate with `Return()` or `End()` (or transfer control permanently). Failing to terminate a script path results in the SNES engine executing subsequent memory bytes as garbage instructions, crashing the emulator.

### 5.2 Dynamic Custom Field Opcodes (`instruction/field/custom.py`)
If a script feature requires complex logic not supported by vanilla FF6 event scripting, Worlds Collide compiles custom assembly, registers it as a new event bytecode, and binds it to an unused opcode in the SNES event interpreter:

```python
# instruction/field/custom.py
class RecruitCharacter(_Instruction):
    def __init__(self, character):
        recruit_character_function = START_ADDRESS_SNES + c0.recruit_character
        src = [
            asm.JSL(recruit_character_function),
            asm.LDA(0x02, asm.IMM8),        # 2-byte event command size (opcode + arg)
            asm.JMP(0x9b5c, asm.ABS),       # Return control to field interpreter
        ]
        space = Write(Bank.C0, src, "custom recruit_character command")
        address = space.start_address

        # Register the bytecode $76 to point to our newly compiled custom assembly routine
        opcode = 0x76
        _set_opcode_address(opcode, address)

        # Initialize base bytecode instruction
        super().__init__(opcode, character)
```

---

## 6. Dynamic Import Guardrails

To prevent circular dependency locks (since subsystems like `args`, `data`, `event`, and `instruction` rely on each other), Worlds Collide frequently imports files inside local methods rather than globally at the top of the file:

```python
# Preferred pattern in event/ or data/ modules
def mod(self):
    from log import section  # Local import prevents startup circular reference crashes
    import random
    ...
```

Keep imports localized to functions unless you are confident the module is a leaf-node helper.

---

## 7. Test Data Isolation

All generated test data, output ROMs, log text files, and metadata manifests generated during manual/automated testing **MUST** be placed in a dedicated `tests/` directory at the root of the workspace.

- **Rule**: Never save output test artifacts (e.g., test ROMs or generated log files) directly to the workspace root.
- **Directory**: `tests/`
- **Output Paths**: Ensure files are explicitly targeted to the isolated subdirectory, for example:
  - Output test ROM: `tests/test_output.smc`
  - Output test Log: `tests/test_output.txt`
  - Manifest file: `tests/test_manifest.json`
- **Unit Tests**: `tests/` also contains the committed unit test suite (`tests/test_*.py`) covering ROM-independent logic (memory allocation, label/branch encoding, compression, seeding, CLI parsing). Run it with `python3 -m unittest discover -s tests -v`; it requires no ROM file. CI (`.github/workflows/ci.yml`) runs it on every push/PR, plus a guard that rejects committed ROM-like files. Generated artifacts in `tests/` are gitignored (`*.smc`, `*.sfc`, `tests/*.txt`, `tests/*.json`); test source files are tracked.
- **Memory Overflow Errors**: Space overflows raise `memory.errors.RomSpaceError` (a `MemoryError` subclass). Bounds are validated *before* writing, so an overflowing `space.write(...)` never corrupts adjacent ROM bytes.

---

## 8. Cosmetic Flag Modifications & WRAM / Sprite Hooks

When implementing visual-only overrides (such as "Who's There?" `-who` / `--who-there` mode):
- **Name Obfuscation**: Modify name fields in `data/enemies.py` directly. The data layer will serialize and write the modified text bytes to the ROM during serialization.
- **Visual Sprite Loader Hooking**: Patch the graphics loader logic at ROM offset `0x01207B` (Bank `C1`) using a 9-byte hook directing to a custom assembly subroutine in Bank `C0`. The hook must be exactly 9 bytes (JSL check_imp_graphics, BEQ $09, and 3 NOPs) so as not to overwrite the subsequent vanilla JSR $202F instruction at 0x012084. The subroutine preserves and restores index register X using PHX/PLX, starts with A8() to ensure 8-bit accumulator mode, clears the 16-bit accumulator using TDC, and loads the slot index $81A7. It evaluates the -who flag status and looks up the active monster's ID directly from WRAM $2001,X (where X = slot * 2 under A16 mode) against a 384-byte boss_table using 24-bit absolute opcodes 0xAF/0xBF. If a match is found, it overwrites WRAM $812F,X with 0 (the Imp ID) to redirect rendering to the Imp sprite dynamically. It uses PLX to restore X and then sets (LDA #$00) or clears (LDA #$01) the Z flag right before RTL to return the comparison result to the caller (avoiding PHP/PLP which would overwrite the Z flag value).
- **Python 3.14 Compatibility**: When selecting random items/espers from a `set` pool (such as `self.available_espers` in `data/espers.py`), never pass the `set` directly to `random.sample()`, as Python 3.9+ deprecates and Python 3.11+ (including Python 3.14) throws `TypeError`. Instead, convert the set to a tuple: `random.sample(tuple(set_pool), 1)[0]`. This satisfies Python's sequence checks while maintaining 100% identical random state consumption and seed choice sequence compatibility with all older Python versions.
- **Character Gating & Reward Types**: In `event/event_reward.py`, `single_possible_type(self)` checks if a reward slot allows only a single type. Because Python's `Flag` allows checking membership for compound flag combinations (`RewardType.CHARACTER | RewardType.ESPER in RewardType` evaluates to `True`), checking `possible_types in RewardType` was a major bug that caused compound slots to be treated as single-type slots. This lead to gating deadlocks (`AssertionError` in `choose_reward`) under specific seed/flag configurations. The fix is to explicitly check against exact single-member flags: `return self.possible_types in (RewardType.CHARACTER, RewardType.ESPER, RewardType.ITEM)`.

---

## 9. Boss Rush Mode (`-rush`) and Mode Presets

`-rush` replaces the game with a tournament in the Coliseum (see `BOSS_RUSH_PLAN.md`). Its pieces show three patterns that differ from the rest of the codebase:
- **ROM-free planner package (`boss_rush/`)**: decides everything random about a run (`boss_rush.plan(rng, options)` returns a `BossRushPlan`) and imports neither `args` nor `memory`, so it is unit tested without a ROM (`tests/test_boss_rush_plan.py`). Keep it that way: anything that needs the ROM belongs in `event/boss_rush.py`, which only *realizes* the plan. Note the three unrelated modules that share the name: the package `boss_rush/`, the flag group `args/boss_rush.py` and the event `event/boss_rush.py`.
- **Built last (`BossRush.arena_mod()`)**: the event's `mod()` is empty; `Events.mod()` calls `arena_mod()` after every other event has been modified, so the arena is written on top of the finished world (which stays in the ROM, unreachable). `Start` loads the Coliseum (`0x19d`) instead of the airship.
- **Mode presets (`utils/flag_presets.py`)**: a mode flag stands for a flagset. A flag group may define `preset(parser, argv)`; `Arguments` calls it before `parse_args`, and it appends the mode's default flags to the command line unless the user gave that flag, gave another flag of the same mutually exclusive group, or dropped it with `-no FLAG`. The helper lives outside `args/` because importing anything from the `args` package parses the command line.
- **Opening draft**: `Start` hands out no party in this mode; it leaves a 6-byte space (`start_game_space`) that `BossRush.opening_mod()` fills with a branch to the opening script. The script recruits the five candidates, opens the party-select menu (`REFRESH_CHARACTERS_AND_SELECT_PARTY`), loops until `BranchIfPartySize(3)` holds, then clears the recruited/available bits of the two left out and sets `CHARACTERS_AVAILABLE` to 3. The party menu empties the party's place on the map, so the hall is loaded again (`_enter_hall_src`) after every visit to it.
- **Carry-over between a chunk's fights (`battle/chunk_carryover.py`, loaded only with `-rush`)**: the event script writes the fight's place in the chunk (`boss_rush/fights.py`: first / middle / last) to event word `BOSS_RUSH_FIGHT` before each `InvokeBattle`. A hook at battle end (C2/4957) saves status bytes 2-3 per battle slot and the esper/desperation "used" masks to `$1E36-$1E3F` unless the fight is the last; a hook at battle start (C2/27F8) ORs them into "status to set" when the fight has one before it, so timers restart through the normal handlers. Status byte 4 (frozen, life 3) travels through the game's own out-of-battle status byte; its mask at C2/2823 is written by `battle/auto_status.py`. The removal of characters blown out of the party (C2/4954) is NOPed. Battle modules are imported after the events are built: do not import `battle.*` from an event module, it moves every battle hook's allocation.
- **Scaling by chunk**: `-lsbr` / `-hmbr` / `-xgbr LEVEL` (in `args/scaling.py`, rejected without `-rush`) select `ScalingFunctions.chunk_mod`, a scaling function that returns the level itself from a table indexed by event word `BOSS_RUSH_CHUNK` (`boss_rush/scaling.py`: LEVEL in the first chunk, evenly up to `-msl` in the last normal chunk). `battle/scaling.py` skips the factor multiply for functions listed in `ScalingFunctions.tabulated`. The preset sets all three to 15 with `-msl 40`.
- **Bosses out of their home**: fixes written for shuffled bosses (`-bbs`/`-bbr`: Chadarnook's switch animation and position, SrBehemoth's forced front) are also switched on by `args.boss_rush`; a new fix of that kind needs the same gate. A new room is a map id the game does not use, with another map's property record and tilemaps of its own: `Maps.set_tilemap()` + `MapProperty.set_layers()`, layout as plain tile lists (`boss_rush/treasure_room.py`; render a tile sheet in the emulator to pick tiles). Chests on it are ordinary records (`Chests.add_item_chest`, after `free_records`: the table is full); to act on a chest being opened, replace the event the game runs for it (`CA/0008` for items) rather than hook the engine. An event tile whose script leaves the party standing on it fires again: step the party off. A boss whose fight depends on its formation says so in `boss_rush/bosses.py` `_BATTLE_TYPE` (Cranes: pincer). A boss whose difficulty depends on something rolled per seed is rated by the planner's own roll, which the event then writes over the randomizer's: Marshal's two companions (`bosses.MARSHAL_COMPANY`, `plan.marshal_company`, `EnemyFormations.set_marshal_minion`).
- **Roster plan and awards (`boss_rush/roster.py` → `BossRush.*_mod`)**: the planner also fixes the esper draft's eight candidates, the recruit order, each chunk's esper, the skill grants and everybody's starting spells (`BossRushPlan` is the fights, `Roster` the rest). In the ROM: starting spells are one `field.LongCall` to an F0 routine that walks a table of `character * 54 + spell` offsets into `$1A6E`; the esper draft is eight magicite NPCs on NPC bits `BOSS_RUSH_ESPER_PEDESTAL..+7` (a run of vanilla-unused bits, `data/npc_bit.py`), gated by comparing event word `ESPERS_FOUND` with starting espers + 3; each non-final chunk ends with `Call(self.awards[n])` (skills, level sync, recruit, esper, lineup menu). `LongCall` targets must end in `RTL` and get their argument in `$EE`; WC's objective results (`objectives/results/learn_*.py`) are such targets and exist in every seed - import them with `from objectives.results.learn_x import fn` (`import objectives` is an object, so `import a.b.c as d` fails).
- **Grants outside battle (`field.GrantExperience(amount)`, `field.GrantMagicPoints(points)`; opcodes `0x66`, `0x67`)**: party-wide XP with level-ups, and spell progress, done by calling the battle's own C2 routines from the field (`instruction/field/custom.py`, class `_Grant`, which documents the conditions: 8-bit A, 16-bit X/Y, battle messages switched off through `$F0`/`$F2`, just-learned spells marked by our own loop). Reuse `_Grant.c2(name, address)` for a far call to another C2 routine that ends in `RTS`. Scratch trap: C2/606D shifts `$F8` as a 16-bit word, so `$F9` is not free around it. The handlers exist only in seeds that use the commands (today: the Boss Rush trainer's lessons, purses and vault prizes).
- **Economy and services (`boss_rush/economy.py`, `boss_rush/vendors.py` → `BossRush.economy_plan` and the `*_mod` methods after it)**: the planners take the seed's tables as arguments (`BossRush.economy_tables()`: experience table, chunk levels, an item catalog of `vendors.Ware`, and `pay(fight, level)` estimating a boss's rewards) and return an `Economy` (purses, staff prices, vault prizes, vendor stock per chunk). Every tunable is a constant at the top of those two modules; `python3 tools/boss_rush_sim.py -i <ROM>` reports what they add up to over 300 simulated runs and exits non-zero if a design target is missed. Do not export a function named like a submodule from `boss_rush/__init__.py` (`economy` once shadowed its module).
- **Staff prices by chunk**: a ROM table of 3-byte prices (`BossRush.prices_mod`), read with event word `BOSS_RUSH_CHUNK` by two `LongCall` routines: `self.price` fills the digits a dialog's `<GP>` token prints (`$22-$24` through the game's C0/02E5, reached by a `JSR; RTL` stub in bank C0) and `self.pay` subtracts from `$1860-$1862` or sets `event_bit.NOT_ENOUGH_GP`. Use `_pay_src(service, label)` / `_no_gp_src(label)` and `_by_chunk_src(label, src_of)` (a branch chain on the chunk counter) for anything that differs by chunk.
- **Vendors are shop records**: `vendors_mod` rewrites the first N shops that `-sli` tracks (type, items, and `shops.pack_sizes[id]` = the lot sizes) after `Shops.mod()` has run and before `shops.write()`; NPCs open them with `field.InvokeShop(id)` (vanilla `0x9B`). Without `-sli` stock is unlimited. A sold lot disappears from the shelf.
- **Backstage (map `0x19E`)**: a vanilla-unused map id given the Coliseum's property record, so it shows the same rooms with its own NPC list. Doors are event tiles (`maps.add_event`) with `FadeLoadMap`. Three limits: the engine draws 23 sprites a map including the party's four (so 19 NPCs; more are listed and can be talked to but are invisible, the map's last NPCs first — hence `HALL_STALLS` has 16 entries and `vendors_mod` asserts the count against `SPRITES_DRAWN`); the ROM's NPC table is almost full (the mode clears map `0x155`'s NPCs to make room); NPC visibility is decided when a map loads, so a bit set in a script shows its NPC only after the next load.
- **Dialog slots**: a 9-chunk seed needs 74 of the 75 free dialogs, so the mode calls `dialogs.release_dialogs(SPARE_DIALOGS)` (opera and Setzer scenes, unreachable under `-rush`) before allocating. Dialogs with tokens that `BossRush._dialog` cannot measure (`<item>`) are allocated directly.
- **MagiTek upgrade in Boss Rush**: `battle/magitek_upgrade.py` switches the menu on WC's objective result and, with `-rush`, also on event bit `npc_bit.BOSS_RUSH_MAGITEK_UPGRADE`, which the middle award sets.
- **Level sync keeps HP/MP**: `c0.average_level` (vanilla C0/9F32) fills HP and MP whenever the average is at least the character's level, even with no change. `BossRush.level_sync_mod` saves and restores them around the call; anything else that re-levels a character outside a recruit should do the same.
- **Dialogs through `BossRush._dialog(text, choices, question)`**: wraps to the window by font width (219 px, `data.fonts.widths`) and puts question and choices together on the last page. The game's own wrapping counts no lines: a choice pushed below the fourth line is not shown and the cursor cannot reach it. The free dialog pool is 75 ids (`data/dialog_id.py`); Boss Rush uses 46 at nine chunks.
- **Affixes (`boss_rush/affixes.py`, `BossRush.affixes_mod`)**: one buff per fight at most, rolled from a stream of its own (`random.Random(rng.getrandbits(64))`), so a change to the catalogue moves no other roll. Most are edits of the enemy records (made after `enemies.mod()`, written by `data.write()`); three cannot be and go through one hook at C2/2D4C (`ENEMY_LOADED_START`, the `LDX $33A8,Y / LDA $CF37C0,X / STA $3C81,Y` after `JSR $2DC1`), which looks the monster's id up in a table in F0: levels are added to `$3B18,Y` (`enemy.level` under scaling only lowers HP), HP x1.5 is taken after scaling (`$3C1C,Y`, `$3BF4,Y`), and starting statuses are ORed into the to-set bytes `$3DD4,Y`/`$3DE8,Y`, because a record's own statuses 2-3 are also copied to `$3C6C,Y` and then nothing removes them. All six monsters of a formation are loaded at battle start, hidden ones included, and a hidden one keeps its to-set status until it appears. A back attack is `field.InvokeBattleType(pack, BACK)`, offered only where the formation's flags leave the front attack on (`BossRush._met`). An affix must change at least half of the fight's boss enemies (`Affix.fits`); `affixes.apply` returns who changed for the spoiler log, which `tools/playtest/boss_rush_affixes.py` holds against battle RAM.
- **Ordinary seeds must not change**: with the mode off, `args/boss_rush.menu()` returns `None` (no Flags-menu lines) and the event writes nothing, so a seed without `-rush` is byte-identical to one built before the mode existed. Check with `cmp` against a build from a clean checkout when touching shared code.
