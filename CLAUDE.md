# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## Memory Routine

**How this works:** I (Setzer) maintain a prioritized list of the 10 most important concepts for working on this project. After each request, I revisit the list and decide whether the order should change or a new item should be added. Items that fall past #10 are moved to ARCHIVE.md, which I can scan when looking for specific information.

**To interface with this system:**
- The Top 10 list below contains the most critical knowledge, ranked by importance
- Reference sections below the Top 10 contain detailed supporting information
- ARCHIVE.md contains useful but less frequently needed information
- After completing a task, I update the list based on what proved most important

---

## Top 10 Most Important Concepts

### 1. FinishCheck Timing (Critical Bug Source)
When modifying events that give rewards and then transition to another map, `field.FinishCheck()` must be called **before** any screen transitions. The relevant event bit must be set **before** `FinishCheck()` is called. Getting this wrong causes rewards to not register.

### 2. NPC ID Offset (+0x10)
NPC IDs used in `maps.get_npc(map_id, npc_id)` are **offset by 0x10** from the map-local index. Slots 0x00-0x0f are reserved for the 14 playable characters. Formula: `npc_id = map_local_index + 0x10`.

### 3. Door ID Ranges
- **< 2000**: Two-way connections (normal doors)
- **2000-2999**: One-way exits (traps)
- **3000+**: One-way entrances (pits)
- Full range table (WoR copies +4000, door-as-trap landings +6000, virtual/protect ids 10000+/30000+): `doors/ids.py`

### 4. LoadMap Must Opt Into Entrance Events
The LoadMap flags byte's bit `$80` runs the destination map's entrance event — and **WC's `field.LoadMap(...)` defaults `entrance_event=False`**. Entrance events (re)load palettes, grant NPC pass-through, and re-apply tile arrangements, and they **replay on every battle return** (their `$1B6` check exists to skip only the fresh-entry animation setup). A scripted reload that skips the entrance event silently loses that state: the FC save-room tube return (flags `$00` vs vanilla `$C0`) caused both a statue-scene softlock and a statue palette swap. When rebuilding a vanilla LoadMap from raw bytes, byte-compare against the vanilla ROM — don't trust the decompile's prose for the flags byte. Post-mortem: ARCHIVE.md "Floating Continent Save-Room Return".

### 5. Event Exit Info Runtime Updates
Event tiles (IDs 1500-2000) acting as doors need runtime connection data. When adding new event tile connections, ensure **BOTH sides' partners** are included in `used_events` if they need runtime updates. Connections are stored as `[exit_id, entrance_id]`, so check both `m[0]` and `m[1]` partners.

### 6. Code Organization Principle
Event-specific modifications go in their respective event files (e.g., `event/burning_house.py`), not in top-level files like `event/events.py` or generic modules. For mode-specific changes, add a method like `ruination_mod()` or `no_free_heals_mod()` to the event class and call it conditionally from `mod()` (gated on `args.ruination_mode` / `args.no_free_heals` etc.). Cross-event "sweepers" that run once per build belong in their own module (e.g., `event/free_heals.py` for `-nfh`), invoked from a top-level `Events` method (e.g., `events.no_free_heals_mod()`).

### 7. Execution Flow (wc.py)
1. **Memory** - Loads ROM, initializes free space tracking
2. **Data** - Reads/modifies game data (including door randomization)
3. **Events** - Modifies event scripts, distributes rewards
4. **Memory.write()** - Outputs the modified ROM

**All** door planning — including ruination — happens in one contiguous RNG
window inside `Doors.mod` (Data phase) via the `doors/` package, producing a
`DoorPlan` on `doors.plan` (one planning site). Events only *binds* it:
`Start.init_rewards` consumes the planned party, `events.ruination_mod` →
`event/ruination_bind.py` binds Reward slots. The door map is applied and postprocessed in the Data phase for every mode (Doors.mod / Maps.mod).
Realization lives in `doors/realize/`.

### 8. Persistent Event State Across Reloads
Field RAM (NPC pointers, party state, etc.) is **not** preserved in saves. Events that need post-defeat state to persist across reloads must use event bits, with two halves:
1. **`init_event_bits`** (called once on every game start, in each event's `init_event_bits(space)`) sets/clears the bit so the world starts in a known state.
2. **In-event update** when the trigger fires, set/clear the bit to record progress.

Companion gotchas:
- The shared `init_event_bits` buffer is **450 bytes in ruination mode, 400 otherwise** (`event/events.py`). Overflow throws an allocator error — bump the size or reduce writes.
- NPC talk-event pointers (`ChangeNPCEventAddress`) are field RAM. In ruination mode, re-bind them on map entry via `field.Call(SET_PARTY_INTERACTION_POINTERS)`. See ARCHIVE.md "Persistent Event State Across Reloads" for examples (burning house fireballs, KT switches, minecart revisit).

### 9. NPC_BIT Calculation
Each NPC has a visibility bit determining if it appears when the map loads. Formula: `npc_bit = (event_byte + 0x60) * 8 + event_bit`. Special values: `ALWAYS_OFF = 0x6ff`, `ALWAYS_ON = 0x301` (in `data/npc_bit.py`).

### 10. SNES Addressing
- **SNES to ROM conversion**: `ROM_address = SNES_address - 0xC00000`
  - Example: SNES `$CEF100` → ROM `$0EF100` (not `$2EF100`!)
- ROM uses little-endian byte order
- The codebase constant `START_ADDRESS_SNES = 0xc00000` reflects this offset

---

## How to Find X (Cheat Sheet)

Quick lookup procedures I re-derive every session. Most JSONs are in `claude_reference/` and large — open with `grep`, not `Read`, unless you've narrowed it down.

| Looking for | Where / how |
|-------------|-------------|
| **Map ID by name** | `grep "<name>" data/map_exit_extra.py` → identify the entrance door (e.g. "Door Outside" goes INTO the building) → `grep '"index": <door_id>' doors/atlas/exits_raw.json` → `dest_map` is the interior map ID. (Worked example: ARCHIVE.md "Finding Map IDs by Name".) |
| **NPC by sprite/position** | `claude_reference/maps_data.json` `maps[map_id].npcs` array (position, sprite). Index in array = map-local index; **`npc_id = map_local_index + 0x10`** for `maps.get_npc(map_id, npc_id)` (Top 10 #2). Cross-reference `claude_reference/npcs_raw.json` for full properties (event_byte, event_bit). |
| **Event bit by name** | `grep -i "<name>" data/event_bit.py`. `npc_bit = (event_byte + 0x60) * 8 + event_bit` (Top 10 #9). Special: `ALWAYS_OFF = 0x6ff`, `ALWAYS_ON = 0x301` in `data/npc_bit.py`. |
| **NPC bit: initial state, owning NPCs, vanilla set/clear sites** | `claude_reference/npc_event_bits_w_init.txt` (by Fast Moon) — one entry per bit $300-$6FF: initial value, every NPC displayed on it, every vanilla script address touching it. To claim a bit (e.g. for warp points), find one marked Unused (or initial-CLEAR with only cut-content references) AND grep the WC code to confirm it stays untouched. Do NOT infer a bit's owner from `npcs_raw.json` alone — that went wrong once (relic shopper vs Lone Wolf). |
| **Event word by name** | `grep -i "<name>" data/event_word.py`. Address: `event_word.address(event_word.NAME)`. |
| **Item ID by name** | `grep -in "<name>" data/items.py`. ID is the index in the `items` list. |
| **Esper / spell / character ID** | `data/espers.py`, `data/spells.py`. Character IDs (constant): 0=Terra, 1=Locke, 2=Cyan, 3=Shadow, 4=Edgar, 5=Sabin, 6=Celes, 7=Strago, 8=Relm, 9=Setzer, 10=Mog, 11=Gau, 12=Gogo, 13=Umaro. |
| **Custom opcode → file/class** | ARCHIVE.md "Custom Opcodes Reference" table. |
| **Vanilla event script for a ROM address** | `claude_reference/EventScriptTxt.txt` — search by SNES address (e.g. `CC/8022`). Decompile is comprehensive. |
| **Dialog text by ID** | `claude_reference/dialog_file.txt` — IDs are decimal. Modify with `dialogs.set_text(dialog_id, "...")`. |
| **Room ID → SNES map ID + name** | `claude_reference/room_map_reference.json` (covers 784/801; Mobliz/switchyard/ruin-logical rooms unresolved). |
| **Door ID → endpoints** | `data/map_exit_extra.py` `exit_data[door_id]` = `[partner_id, description]`. Door ranges: <2000 two-way, 2000-2999 trap (one-way exit), 3000+ pit (one-way entrance) — Top 10 #3; full range table `doors/ids.py`. Full data: `doors/atlas/exits_raw.json` (`dest_map`/`dest_x`/`dest_y`). |
| **Reward room for character X (ruin)** | `ROOM_REWARD` dict in `data/ruin_constants.py`. |
| **Area name → rooms (ruin)** | `RUIN_ROOM_SETS` dict in `data/ruin_areas.py`. |
| **Which branch holds area X (ruin)** | `args.ruination_areas_used[area_name]` (populated from `ruin_map.compute_actual_areas_used()`, NOT raw `AreasUsed`). |
| **ROM address ↔ SNES** | `ROM = SNES - 0xC00000`. SNES `$CEF100` → ROM `$0EF100`. Constant: `START_ADDRESS_SNES = 0xc00000`. (Top 10 #10.) |
| **ROM data structure offset** | `claude_reference/ff3infov2.txt` — comprehensive FF6 ROM map (large; grep). |
| **Battle engine routine (bank C2) / menu code (bank C3)** | `claude_reference/ff6_bank_c2.txt`, `ff6_bank_c3.txt` — full commented disassemblies (also `bankC0/C1/C5.txt`, `ff6_bank_d4/ee.txt`). Grep by SNES address (`C23F22`, `C3/0D2B`) or comment text. These made the MP-crit work possible — check them before theorizing about engine behavior. `bankC1.txt` (battle UI/menus/animation) is being annotated by us in the same style — status, workflow and resume point in ARCHIVE.md "Bank C1 Annotation Project". |
| **Monster sprite / battle animation / palette / attack data / battle text** | ARCHIVE.md "Final Bosses, Monster Sprites, Battle Animations & Palettes" (formats, addresses, script commands, free space). Code: branch `final-boss`, `final_boss/README.md`. |
| **Enemy battle script (how it is read), formation molds, helper enemies** | ARCHIVE.md "Final Boss Helpers, Formation Molds, and How Enemy Scripts Are Read". A script is a priority list of blocks: read that before editing one. |
| **Chest contents at coords** | `claude_reference/chests_raw.json`. |
| **Which ruination room holds a chest / chests per room** | `claude_reference/ruination_chests.csv` (one row per chest: map, x/y, type, rooms, flood/reviewed/kt), generated with `data/ruin_chests.py` (`ROOM_CHEST_IDS` room -> chest ids, `ROOM_CHESTS` counts for `-rrtc`, `KT_ROOM_CHEST_IDS` per Kefka's Tower room) by `tools/ruin_chest_rooms.py VANILLA.smc --write` (flood fill over BG1 tile properties plus Hans's reviewed overrides). Regenerate after changing room doors or `RUIN_ROOM_SETS`; `tests/test_ruin_treasure.py` flags drift. Chest id = index into `data/chests.py` `all_chests` (the seed's contents). |
| **Which chests a ruination seed makes available** | `doors/plan/ruination/chests.py` `seed_chests(plan)`: per branch the rooms reachable from the hub with the game's characters + room keys, per Kefka's Tower lane its own rooms and those it reaches only after the switches. `tools/ruin_seed_chests.py -i ROM -ruin ... -s SEED` prints them with contents; the spoiler log's "Ruination Chests" section tallies them by quantity (`chests.spoiler_columns`). ARCHIVE.md "Chests per seed". |
| **Map event tile at coords** | `claude_reference/events_raw.json` (one record per event tile). |

For the lookups above, prefer the JSON files over reading the corresponding .py because the JSONs are structured for grep-and-jump.

---

## Branches (as of 2026-11)

- **`door_rando_ruin_rewrite`** — the active branch for Ruination and door rando, and where this file and ARCHIVE.md are kept current. Development of those modes is paused for now.
- **`claude_ruination`** — the former Ruination branch, defunct. Cloud sessions may still start checked out at it: do not develop on it, or merge it into anything.
- **`final-boss`** — the final boss customization (`-fb`), the current focus: eight roster bosses and an extended catalog (asked for by name, never random: Dark Unicorn, Star Eater), a hard mode (`-fbhm`, Atmorpheus only so far), and two ways to learn the boss in play (the Fanatics' Tower hint; objective result 76 "Secret Book"). Programs in `final_boss/README.md`. Start with ARCHIVE.md "Final bosses: what is current" (an index of the engine notes and of what they supersede). Its playtest tooling (seed builder, `build_packs.sh`, testing flags, emulator scripts) is kept on this branch in `claude_reference/final_boss_playtest/`: scratch files do not survive a container reset.
- **`bugfix/sal-starting-party`** — one commit on ff6wc `dev`: `-sal` no longer raises the starting party's levels. Merged into `final-boss`; the upstream PR is Hans's.
- **`christmas_boss_special`** — the Christmas Special patch tool (`tools/christmas_final_battle/`).

---

## Module Map

Quick orientation by file. Detailed sections are in ARCHIVE.md.
For the door-randomization modes (`-drdc`, `-ruin`): **DOOR_RANDO_GUIDE.md** is the programmer's guide for the `doors/` package; **doors/HISTORY.md** records the development milestones (with commit ids for the retired design documents).

### Memory & ROM
- **memory/space.py** — `Reserve` (in-place patch), `Allocate` (new code into free space), `Write` (Allocate + write), `Read` (extract bytes), `Free` (mark range free). All take `Bank.XX` enum.
- **memory/free.py** — Static table of vanilla free-space ranges per bank.

### Maps & Doors
- **data/maps.py** — `Maps` class: NPC/event tile management, `door_map`, runtime patching.
- **data/doors.py** — `Doors`: thin Data-phase shell around the `doors/` planner (`mod()` calls `plan_for_args`, owns `self.plan`/`self.map`); also `print()` (spoiler section) and the `-debug_dest` BFS route printer. The per-mode table adjustments (town split exits, ruination forcing exclusions, shuffle-room door edits) are per-plan views built in `doors/plan` and carried on the DoorPlan (`plan.shared_exits`, `plan.forcing`) — the shared data tables are never mutated; the only per-build scratch is exit_data's dc-override + the event_exit_info runtime address column, reset in `Doors.__init__`. `verbose` is a property of `verbose.is_enabled()` — don't add an instance attribute.
- **data/rooms.py** — Room definitions and `forced_connections`. Room ids ARE the human-readable room names (3-letter area codes, grammar + `AREA_CODES` registry at the top of the file; `# was:` comments give the old numeric ids used by `claude_reference/` data). Mode variants carry a `-ruin`/`-dc`/... suffix.
- **data/map_exit_extra.py** — `exit_data` (door ID → `[partner_id, description]`), `eventname_to_door`, `doors_WOB_WOR`.
- **data/event_exit_data.py** — Event tile (1500-2000) connection metadata (`event_exit_info` table, ROM-free). **data/event_exit_patches.py** — the ROM-side patch machinery; `entrance_door_patch` callables live here.
- **data/warps.py** — `WARP_POINTS` registry (incl. save points converted to warp points, e.g. Mt Zozo storm-dragon room, Sealed Gate cave) + `AVAILABLE_NPC_BITS` (verified-unused NPC bits, e.g. $376/$37E; claim new ones via the cheat-sheet "NPC bit" procedure). Also `data/event_exit_patches.py` `room_require_event_bit` — per-ROOM event-bit requirements on entry (auto-propagates to the room's doors; exits are responsible for clearing).

### Door planner (`doors/`)
See DOOR_RANDO_GUIDE.md; `doors/__init__.py` has the layer map, doors/HISTORY.md the milestones. Key facts:
- **ROM-free + argv-free**: the whole package imports without a ROM (tests/harnesses run offline). Never add an `args`/ROM import to it.
- **`doors/atlas/`** — generated exit truth (partners, coordinates, one-ways, room names). Never hand-edit `compiled.py`; curation lives in `curation.py`, regenerate + verify with `python3 tools/compile_atlas.py --check`.
- **`doors/model.py`** — `WorldModel`: journaled union-find of room clusters + one-way DAG + keys/locks. Backtracking = `checkpoint()`/`rollback()`, never deepcopy. `live_kind()` (list membership) is authoritative where id ranges lie (door-as-trap exits).
- **`doors/plan/`** — `walk.py` (backtracking walk + `prune.py` Rules A–F), `modes.py` (`plan_for_args` = the one dispatch for every mode; `door_rando_pool_keys`/`doors_touch` = the derived DOOR_RANDOMIZE predicate events use via `Event.doors_touched()`), `artifact.py` (`DoorPlan`: `ruination: RuinPlan | None`, `gates` = unified exit→keys table, query API `destination_of`/`description_of`/`location_name`), `ruination/` (planner: growth/extend/finalize/kefka_tower/dream_maze; `plan.py` is the Data-phase entry, resolves the starting party in-window; finalize runs the softlock verifiers — character-gated + keychain-lattice, see ARCHIVE.md "Keyless One-Way Softlock").
- **`doors/realize/`** — realization: `door_map.py` (`postprocess_door_map`: plan pairs → realized `door_map`/`trap_map`, +4000 logical WOR ids), `exits.py` (`connect_exits` + exit-event writers + `door_rando_cleanup`; entrance/exit door patches applied here as unified transition logic), `event_tiles.py` (runtime event-exit address updates), `transitions.py` (one-way writer); the entry point `realize_doors` lives in `realize/__init__.py` (called by Maps.write). Functions take the live `Maps` object; import-time ROM-free. Regression gate: `tools/golden_sweep.py` vs the committed 15-config manifest.
- **Event lifecycle hooks** — the Events loop framework-dispatches `door_rando_mod`/`dungeon_crawl_mod`/`ruination_mod` for any event that defines but doesn't inline-call them (`event/events.py`); `tools/mode_manifest.py` derives the mode × event table.
- **`event/ruination_bind.py`** — the ONLY Events-side planner consumer: binds the plan's abstract rewards to live `Reward` slots; `RuinMap` adapts the plan for downstream consumers (area clues, dried meat, ferry, spoiler).
- Tests: `tests/doors/*` (run directly, no pytest needed; CI runs them via `tests/test_doors.py`). Harness: `tools/ruin_stress.py` (offline failure/usage studies).
- **`tools/playtest/`** — headless emulation harness (snes9x libretro via ctypes; core from `pip install stable-retro`): boot built seeds, scripted input, live WRAM read/write, savestates, screenshots. See its README; ~900fps, deterministic. `regressions.py` (the scenario suite; takes the vanilla ROM **positionally**) is a required gate alongside `tools/golden_sweep.py` and the unit tests. Battle-scripting and routing recipes: ARCHIVE.md "Headless Playtest Harness Patterns".

### Ruination Mode
*(Planner: `doors/plan/ruination/` — growth/extend/finalize/kefka_tower/dream_maze, planned in the Data phase. Pure data tables live in `data/ruin_constants.py` (`ROOM_REWARD`, `REWARD_OWNERS`, …) + `data/ruin_areas.py` (`RUIN_ROOM_SETS`). Event-side machinery lives in `event/ruination.py`; reward binding in `event/ruination_bind.py`.)*
- **event/ruination.py** (~1000 lines) — event-side machinery only:
  - `ruination_start_game_mod` — the start-game script.
  - `SET_PARTY_INTERACTION_POINTERS` (Bank.CA, populated by `create_party_interaction_scripts()` before the event mod loop) — shared subroutine to re-bind NPC talk events.
  - `DISABLE_Y_PARTY_SWITCH` / `RESTORE_Y_PARTY_SWITCH` (Bank.CB, populated by `create_y_party_switch_subroutines()` before the event mod loop) — shared save/disable and restore subroutines for events that must suppress y-party switching mid-scene (doma wob, fanatics tower, floating continent, narshe moogle defense). Use the named `SAVED_Y_PARTY_SWITCHING` event bit. See ARCHIVE.md "Y-Party-Switch Disable Shared Subroutines".
  - `disable_chocobo_stables`, `fix_ferry_connections` + the `FERRY_*` tables.
- **Command-gated areas** (`RC.AREA_REQUIREMENTS`, `RuinPlanner._release_areas`) — an area that is due (its character recruited) waits on `pending_areas` until its checks are completable, re-checked after every recruit and esper: Fanatic's Tower needs a Magic/X Magic user with a spell source (own natural magic, or an esper found/starting) or Umaro; the Veldt needs an Item user (Dried Meat). `_pre_plan` and the reserve-area rescue apply the same rules. ARCHIVE.md "Command-gated areas".
- **event/ruination_bind.py** — `bind_ruin_plan` + `RuinMap` (see Door planner section). `compute_actual_areas_used()` — area_name → branch_id from rooms actually placed AND reachable; use this (not raw `AreasUsed`) for Narshe school clue scripts. The KT lane randomizer (`-rkt`) lives in `doors/plan/ruination/kefka_tower.py`: per-lane walks + a joint `(roomA,roomB,roomC,keychain)` state-space `verify()`. See ARCHIVE.md "Kefka's Tower Lane Randomizer".
- **args/ruin_preprocessor.py** — `-ruin` flagset expansion: `RUIN_DEFAULT_FLAGS` (the base set, expanded by a bare `-ruin`; incl. `-nfh`/`-oss`/`-rce 6.9`) + `RUIN_HARD_EXTRAS` (`-ruin hard` roguelike difficulty: `-pd`, `-sfd 3`, `-rls 53,42,50,51`, `-nosaves lite`) + `RUIN_EASY_OVERRIDES`/`RUIN_EASY_EXTRAS` (`-ruin easy`, a tutorial for ruination maps since 2026-10: still `-cg` and `-stl 6`; base values swapped to `-rce 6.6`, `-sc4 random` added after `-sc3`, `-lsced 1.5`, `-hmced 1.5` (`-xgced` stays 2), `-esr 5 5`, `-ebr 100`, `-gp 12000`, no `-ssf4`, `-chrm 2 0`, then `-si 233.6.6`, `-sws 10`, `-sfd 3`, `-sj 12`, `-rrt` and High Tier Item objectives `-oc/-od` at 3/6 espers (`58.1.1.4.N.N`; was three, at 2/4/6, before the boss item rewards), no starting espers; `mode_categories(mode)` builds the list). `-ruin fast` (since 2026-10-28) = the standard flagset on easy's map (`RUIN_FAST_OVERRIDES`: `-rce 6.6`, `-sc4 random`, `-esr 5 5`, `-ebr 100`, no `-lc`, `-xpm 10`, `-lsced`/`-hmced`/`-xgced 2.5`; `RUIN_FAST_EXTRAS`: `-sj 12`, `-rrt`, `-oc`/`-od` High Tier Items at 3/6 espers), with standard's gp, sell prices, MIAB odds and starting items. Command randomization in every flagset: `-comru 90`, every skill weight 1 (since 2026-11-01; was `-comw shock.possess:rare` from 2026-10-29, dropped once Shock gained recoil and Possess became single use), and Shock recoil `-shr 1/4` (easy `-shr` = 1/8, hard `-shr 3/8`, fast as standard; `RUIN_EASY_OVERRIDES`/`RUIN_HARD_OVERRIDES`). `-ruin custom` = no injection; `-no <flag>` removes any default. Tests: `tests/test_ruin_preprocessor.py`. Multi-token default values are fine (one list entry per token + matching `FLAGS_WITH_ARGS` count — e.g. `-csrp 80 125` is `'-csrp','80','125'` with `'-csrp': 2`); the only hard rule is no space *inside* a single value token (spell ids, not names) or the logged flag string won't round-trip. The map size comes from `-rce CC.EE` (or `cc.cc.ee.ee` ranges; default 6.9, min 3.0): CC characters, and EE espers **plus item rewards** (since 2026-10-16: any non-bonus check the planner claims as an esper or an item counts, so `-rirc` item rolls don't grow the map), processed in `args/doors.py` → `args.ruin_characters_required`/`ruin_espers_required`. `-rc` required characters join the starting party (each consumes a default `-scN random` slot; the planner then excludes them from reward distribution automatically) and are pre-placed availability-aware + locked at every ruination party select (`required_characters.available_party_placement`; away characters stay with their away party). Objectives are otherwise mode-independent, with one exception: `args/objectives.py` drops Kefka's Tower results (`KT_RESULT_IDS = {1, 2, 3}`) in ruination — they do nothing there and can softlock — which shifts any later objectives' letters/`OBJECTIVE` bits down a slot.
- **battle/possess.py** (ruination only, since 2026-10-31) — Possess is single use: at battle end (C2/4954) a possessor (removed via `$3a88` AND wounded AND hidden; BabaBreath's living blow-away keeps vanilla) loses its `character_available` bit, so no party select can pick it. `character_recruited` and `CHARACTERS_AVAILABLE` stay (objectives, character gates and Kefka's Tower count recruited). ARCHIVE.md "Possess is single use in ruination".
- **event/narshe_wob.py** — `ruination_mod()` (hub party formation, see ARCHIVE.md "Party Formation & Away-Party System"; the "How many parties?" options count the characters available right now (`count_available`, F0 routine into `SCRATCH`), never the recruited `CHARACTERS_AVAILABLE`, which would offer more parties than can be filled and softlock the select) and `limited_heals()` (gated by `-nfh`, uses `SCHOOL_LIMITED_HEALS_1/2` event bits — does NOT use the `NARSHE_CHECKPOINT` event word any more).
- **`-rirc PERCENT`** (`--ruination-item-reward-chance`) — chance a claimed character/esper/item-capable check is made an item (`growth._choose_kind`), only while enough usable checks remain for the characters and espers/items still to place (`_item_reward_affordable`; the item itself counts toward `-rce`'s second number). The `-ruin` flagsets (standard/hard/easy) inject `-rirc 1` (since 2026-10-17: playtests felt worse without all the espers; the boss item-only rewards supply items instead). Without the flag (`-ruin custom`, `-no rirc`): vanilla WC's item share on the slots that can hold a character, esper or item (item-only slots left out), `data/ruin_constants.standard_item_reward_chance` (27.3% with a three-character start); `-rirc 0` draws nothing and is the previous planner exactly. ARCHIVE.md "Item reward chance: `-rirc`".
- **Ruination boss item rewards** — four item-only slots that exist only in ruination, outside the planner (backfilled with a good item, logged with a suffix): Dadaluma (`zozo.py` `dadaluma_reward` / `dadaluma_item_mod`: after his battle the vanilla hide + fade-in at CA/96B5 runs, then `WaitForFade`, "Received" + `FinishCheck`) and the Sealed Gate terminus boss (`sealed_gate.py`: the gate's reward slot is item-only in ruination; given after the fade-in, before the gate opens) and the Phantom Train smokestack boss (`phantom_train.py` `smokestack_reward`: first win only; in ruination the smokestack never gives the main Phantom Train reward, which is the caboose's alone; repeat fights skip it) and the ferry sea boss (its own ruination-only event `event/ferry_boss.py`, not the Narshe Battle slot; `event/ruination.py` `_ferry_build_boss_reward`, given right after the first voyage's battle on a blacked-out field map 0x009). Regression scenarios `ruin_boss_items`, `ruin_ferry_boss_item`. ARCHIVE.md "Ruination boss item rewards".
- **`-ir ruin`** — item-reward preset for ruination (`constants/items.ruin_items`, 22 items incl. Red Cap, Hero Ring, Economizer, Megalixir); the `-ruin` default in every mode (since 2026-10-16; was `-ir stronger`, `premium` for easy). Base esper defaults are `-esr 3 5 -ebr 88` (were 2 5 / 82; easy keeps 5 5 / 100). Like the other presets, Atma Weapon is dropped without `-saw` (a `-ruin` default). Test: `tests/test_item_rewards.py`.
- **`-rrt`** (`--ruination-require-towns`, part of `-ruin easy`) — `finalize_branch` wires a shop town (`data/ruin_constants.SHOP_TOWN_ROOMS`: the nine towns with shops; Tzen is the only single-door one) into every branch's hub region: an unplaced member town first, else one pulled from the towns no branch holds (`_pull_town`, single-room areas first, shops registered); rescue runs right after the warp rescue, again before step 4 once hub doors exist, and a branch closing without one raises `RuinPlanError` (re-roll). Off by default; without it every draw is unchanged (bare `-ruin` seeds byte-identical).
- **`-rrtc MIN`** (`--ruination-require-treasure-count`; 0/off without `-ruin`, every `-ruin` flagset injects `-rrtc 55` since 2026-10-28): at least MIN chests (MIAB included; Kefka's Tower's 16 not counted) in the wired-in rooms. Counts come from `data/ruin_chests.py` (`ROOM_CHESTS`, `CHEST_GATES`: Tzen's 8 only when the Collapsing House check is doable). Each branch aims at its cumulative share of MIN: single-door treasure rooms become dead ends before step 5 pairs spare doors, swap in or go in line (two-door rooms) before step 6, and step 6 picks the richest dead ends first. A short plan raises `RuinPlanError` (re-roll). Unclaimed checks in those rooms are held to esper/item through `dead_check_restrictions`; `RuinMap.restore_restricted_types` restores the slots after the backfill so `Events.validate` passes. Plain seeds hold about 75 chests; MIN up to about 120 generates reliably. ARCHIVE.md "Ruination Treasure Chests & `-rrtc`".
- **`-maptest ROOM[@IN][/OUT] [ROOM...]`** (requires `-ruin`; `args/doors.py` + `_apply_maptest` in `doors/plan/ruination/plan.py`, entries parsed by `doors/plan/ruination/maptest.py`) — testing override that wires the listed rooms onto branch 1 directly from the hub door, post-finalize (no verifier re-run). Each room is entered by its first door (or `@IN`) and chains on by its first other door (or `/OUT`), e.g. `-maptest ZOZb08@615/619 HUB52-ruin` (Zozo 12F -> Dadaluma -> 14F door -> Sealed Gate). Seeds are NOT completable — event-mechanics testing only. Chained rooms need >= 2 doors.

- **Morph for any number of characters (`battle/morph.py`; since 2026-10-30)** — one shared timer: `$3EE2` = timer running ($FF not), who is morphed = `$3EF9,X` bit 3; every morphed party member drains the gauge each tick, the timeout reverts all, a revert stops the timer only for the last one; after battle every living party member with the Morph command adds 2 x magic points to `$1CF6` (needs only the magic-points battle bit, not a Magic command or a learner). Command assignment (new system) treats Morph as an ordinary skill; the legacy engine keeps its one-holder rules. Upstream as `feature/morph-multiple-characters`; resolving it against PR #178: ARCHIVE.md "Morph for any number of characters".
- **Command randomization (`args/commands.py`, `data/commands.py`; since 2026-10-29)** — `-com` (13 two-digit ids, 99/98/97 marks) unchanged; `-comr F.M.I` / `-comru F.M.I` randomize every slot: Fight/Magic/Item roll per character at their own percent (one value covers all three; Gau never gets Fight), every other slot is a skill; `-comru` keeps skills unique across the seed until every allowed skill is dealt. `-comw GROUP:WEIGHT,...` weights every random skill draw (also `-com` 99/98 slots): skills are names or ids joined by `.`, unlisted weigh 1, weights are numbers or `common/uncommon/rare/veryrare/legendary/never`, `always[:W]` (one holder guaranteed, others draw at W), `none` (empty-slot weight, default 0), `other:W` (every skill no entry names), `randomN:W` (N skills drawn per seed from the unnamed ones, after the rng is seeded: `resolve_random_weights`, called from `args/arguments.py`). `-comr` = per-character weighted choice (weight ratio = per-character chance ratio); `-comru` = seed's skills chosen together by systematic sampling (`share_sample`: weight ratio = seed-frequency ratio until the likelier skills saturate). Equal weights draw exactly as before (`weighted_choice` falls back to `random.choice`), so `-com`-only seeds assign identically to `main`. On `feature/command-randomization-utility-update` (the upstream PR) the old `-compr`/`-compru`/`-comfr`/`-comfru`/`-rec` error with the new form. **On this branch they still work for presets** (since 2026-10-30): a seed with only old flags (or only `-rec`/`-recN` exclusions) and none of `-comr`/`-comru`/`-comw` sets `args.commands_legacy` and runs the pre-overhaul code verbatim (`args/legacy_commands.py`, `data/commands_legacy.py` `LegacyCommands`, `menus/flags_command_chances.py`), the same command assignment as the pre-overhaul branch (ROMs differ only by later battle patches such as Morph); mixing old and new flags is an error; `-rec` with new flags is weight 0. Tests: `tests/test_commands_legacy.py` (the old suite). Don't name an `args` attribute after an `args/` submodule: the package copies parsed attributes onto itself (`args.commands_legacy` shadowed a module of that name). `tools/command_odds.py -- FLAGS` prints seed/character frequencies from the real code. ARCHIVE.md "Command Randomization Overhaul".

### Feature flags
- **event/free_heals.py** — `-nfh` cross-event sweepers, orchestrated by `Events.no_free_heals_mod()`: `modify_inn_costs` (×3 paid + convert free Returners/Figaro), `modify_free_bed_heals` (50% pincer ambush + per-character `BedHealCharacter`), `modify_recovery_springs` (9 randomised outcomes). Per-event `-nfh` patches stay in their own files. See ARCHIVE.md "No Free Heals" for the full table.
- **event/fanatics_tower.py** `battle_commands_mod` — tower battles keep each menu and gray every command but Magic/X Magic/Item/Mimic (vanilla turned Fight into Magic, so command-less characters could cast). ARCHIVE.md "Fanatic's Tower battle menus".
- **battle/shock_recoil.py** — `-shr [FRACTION]` (Challenges; off by default, since 2026-11-01): Shock also damages its user for a fraction of max HP (default 1/8; `-shr 3/16`, `-shr 1/4`, ...; resolution 1/256, `args.shock_recoil_256`) in the same animation (can be fatal). Shock (attack `$82`) gets the unused special effect `$14`, whose once-per-attack routine (table C2/42E1, attacker in y) writes the caster's `$33d0` damage slot (max HP x N / 256 via `c2.multiply_a_e8`); the post-attack pass (C2/62EF) shows and applies it like any damage. ARCHIVE.md "Shock recoil".
- **menus/buy.py** + **data/shops.py** — `-sli` limited-inventory shops (pack-based purchasing). See ARCHIVE.md "Limited Inventory Shops".

### Battle
- **battle/** — battle-engine mods, one module per concern, executed at import from `battle/__init__.py`; C2-bank free space via `Write(Bank.C2, ...)`.
- **battle/keep_battle_mp.py** — battle MP stays live for characters who know a spell or have an esper equipped, even without the Magic command (enables Illumina/Ragnarok MP crits under `-comr`/`-comru`; vanilla Lore loophole preserved). Mechanism deep-dive: ARCHIVE.md "Battle MP Zeroing & MP-Drain Criticals".
- **settings/movement.py** — auto-sprint/b-dash speed subroutine; honors `event_bit.DISABLE_B_DASH` (0x0c1): while set, dash falls back to sprint. Set it around events that break at dash speed (Imperial Camp chase; Owzer door room OWZr04). See ARCHIVE.md "DISABLE_B_DASH Event Bit".

### Custom opcodes
- **instruction/field/custom.py** — Field opcodes (65816 ASM). Pattern: write ASM to Bank.C0, register via `_set_opcode_address`, create `_Instruction` subclass.
- **instruction/field/y_npc/instructions.py** — Y-NPC opcodes (also via `_set_opcode_address`).
- **instruction/vehicle.py** — Vehicle-script opcodes (Bank.EE). `BranchProbability` (0xE1) handler installed lazily on first use.
- **instruction/battle_event.py** — Battle-event opcodes.
- See ARCHIVE.md "Custom Opcodes Reference" for the consolidated table.

### Door-rando integration
- **instruction/field/instructions.py** `RecruitAndSelectParty` — In ruin mode, wraps recruitment with `SetupBranchRecruit`/`FinalizeBranchRecruit` to restrict party select on branches.
- **Local character gating** (door rando) — Three mechanisms: `entrance_door_patch` (callable taking `args`), in-event gating, `-ruin` room variants with lock dicts. See ARCHIVE.md "Local Character Gating".
  - **Gotcha:** `entrance_door_patch` source must NOT terminate with `field.Return()` — see ARCHIVE.md "entrance_door_patch must fall through".

- **In-game scroll menus (`menus/pregame_track_scroll_area.py`) hold at most `MAX_LINES` = 255 lines** (8-bit line count: 256 drew a blank Flags menu on `-ruin easy`). `ScrollArea` asserts it; `Flags.fit_lines()` drops just enough group separators (bottom first), then truncates, when the flags overflow. Long lists belong in a flags submenu (a `ScrollArea` subclass passed as the option value: Item Rewards, Remove Spells, Require Chars, and Skill Weights `menus/flags_command_weights.py`); ruin Flags menus are about 230 lines. **Bank C3 is nearly full** (about 700 bytes free on `-ruin hard`): each scroll area costs about 30 bytes of C3 (the invoke body is in F0, called through `c3.eggers_jump`); put new menu code in F0 where possible. ARCHIVE.md "In-game Flags menu blank".

### Conventions
- **log/verbose.py** `vprint()` — debug output helper. `-debug` → stdout, `-debug-verbose`/`-dv` → spoiler-log temp file, neither → no-op. **Don't** wrap `vprint(...)` in `if self.verbose:`.
- **Race builds** — `feature/race-obfuscation` (not merged) adds `-race`: spoiler tables relocated + masked + decoyed, check rewards slot-indirected. Its docs live on that branch (`RACE_OBFUSCATION_OVERVIEW.md` first). Field opcodes `$E6`/`$FC` (chosen as free on both branches; the reward dialog rides vanilla `$4B` with operand bit 13), handlers in bank F0 behind 20 bytes of C0. See ARCHIVE.md "Race ROM Obfuscation".
- **Branches** — `door_rando_ruin_rewrite` is the live development branch (deployed to the community hub; hub deployments drift from tip — the spoiler's `Commit <hash>` line identifies the build). `feature/command-fully-randomize` captures the command-randomization feature (`-com` plus the old percent flags + consequences like the MP-crit fix; superseded by `feature/command-randomization-utility-update`, the `-comr`/`-comru`/`-comw` overhaul off `ff6wc/dev`, also cherry-picked here); it predates `-ruin` and has no golden manifest, so cherry-picks onto it carry code files only.

---

## Project Overview

Worlds Collide is an open-worlds randomizer for Final Fantasy VI (SNES). It takes a vanilla US v1.0 ROM file, applies randomization and modifications based on configurable flags, and outputs a modified ROM.

## Running the Randomizer

```sh
# Basic usage
python3 wc.py -i ffiii.smc

# Show all available flags
python3 wc.py -h

# Common modes
python3 wc.py -i ffiii.smc -drdc   # Dungeon crawl mode
python3 wc.py -i ffiii.smc -ruin   # Ruination mode
python3 wc.py -i ffiii.smc -debug  # Enable spoiler log
```

## Resources

Note these files are LARGE. Only access them when necessary and be smart about reading them. Don't just load the entire file into context.

- **ROM offset reference**: `./claude_reference/ff3infov2.txt` - Comprehensive FF6 ROM map with addresses for all data structures
- Event script decompile: `./claude_reference/EventScriptTxt.txt`
- Event bits: `./data/event_bit.py`
- Dialog decompile: `./claude_reference/dialog_file.txt`
- Location names: `./claude_reference/location_names.json` - Maps `name_index` to display names
- **Room-to-map reference**: `./claude_reference/room_map_reference.json` - Maps each room ID (from `data/rooms.py`) to its SNES map ID and map name. Covers 784/801 rooms. Unresolved rooms are Mobliz event rooms (no exits), switchyard-based virtual entries, and ruination logical rooms.
- Original map, event, and NPC JSON files: see `MAP_DATA_STRUCTURES.md`
  - Chests data: `./claude_reference/chests_raw.json`
  - Ruination chest → room table: `./claude_reference/ruination_chests.csv` (see `tools/ruin_chest_rooms.py`)
  - MapEvents data: `./claude_reference/events_raw.json`
  - MapExits data: `./doors/atlas/exits_raw.json`
  - Maps data: `./claude_reference/maps_data.json`
  - NPC data: `./claude_reference/npcs_raw.json`
