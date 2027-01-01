# ARCHIVE.md

This file contains useful reference information that has been moved from the Top 10 in CLAUDE.md. Scan this file when looking for specific detailed information.

---

## Table of Contents

Sections are grouped by theme. The file is append-only, so on-disk order doesn't match this grouping — use the links below or the section headings as anchors.

### FF6 Internals (vanilla reference)
- [Field Object Data Structure (41 bytes per object)](#field-object-data-structure-41-bytes-per-object-0867-1068)
- [Final Bosses, Monster Sprites, Battle Animations & Palettes (2026-11)](#final-bosses-monster-sprites-battle-animations--palettes-2026-11) (monster graphics and molds, attack data and hit chance, battle animation data and script commands, palettes, battle text and events, how a strike is resolved; code on `final-boss`)
- [Final Boss Helpers, Formation Molds, and How Enemy Scripts Are Read (2026-11)](#final-boss-helpers-formation-molds-and-how-enemy-scripts-are-read-2026-11) (enemy scripts as priority lists of blocks, script conditions and variables, helpers in a formation, molds and monster sprites, new attacks and enemies, status rules; code on `final-boss`)
- [FF6 Text Encoding Types](#ff6-text-encoding-types)
- [Battle MP Zeroing & MP-Drain Criticals (2026-08)](#battle-mp-zeroing--mp-drain-criticals-2026-08)
- [Battle Command-Menu Cursor Engine & the All-Invalid Hardlock (2026-08)](#battle-command-menu-cursor-engine--the-all-invalid-hardlock-2026-08)
- [Experience Table & Level Cap (`-lc`) (2026-10)](#experience-table--level-cap--lc-2026-10) (table encoding, the three readers, 15M cap, 24-bit wrap)

### Ruination Mode — Architecture
- [Ruination Mode (`-ruin`) — Detailed Architecture](#ruination-mode--ruin---detailed-architecture)
- [Narshe Battle Exclusion + Ruination Boss Budget (2026-07)](#narshe-battle-exclusion--ruination-boss-budget-2026-07)
- [Ruination Esper-Capacity Corner (High Esper Counts) (2026-07)](#ruination-esper-capacity-corner-high-esper-counts-2026-07)
- [Post-Rewrite Structural Review + Commentary Sweep (2026-07)](#post-rewrite-structural-review--commentary-sweep-2026-07)

### Ruination Mode — Mapping Algorithm
- [Mapping Algorithm Analysis](#ruination-mode---mapping-algorithm-analysis)
- [Key/Lock Softlock Analysis & Fix (2026-02-10)](#keylock-softlock-analysis--fix-2026-02-10)
- [finalize_map Debug Patterns (2026-02-09)](#ruination-mode---finalize_map-debug-patterns-2026-02-09)
- [Keyless One-Way Softlock — Walk Rule + Keychain-Lattice Verifier (2026-08)](#keyless-one-way-softlock--walk-rule--keychain-lattice-verifier-2026-08)
- [Branch Area Detection for Narshe Clues (2026-04)](#branch-area-detection-for-narshe-clues-2026-04)
- [Walk Reachability Rules G/H + Short Restarts (2026-09)](#walk-reachability-rules-gh--short-restarts-2026-09)

### Ruination Mode — Party Formation
- [Party Formation & Away-Party System (2026-02)](#ruination-mode---party-formation--away-party-system-2026-02)
- [SET_PARTY_INTERACTION_POINTERS shared subroutine (2026-04)](#set_party_interaction_pointers-shared-subroutine-2026-04)
- [Y-Party-Switch Disable Shared Subroutines (2026-06)](#y-party-switch-disable-shared-subroutines-2026-06)

### Ruination Mode — Event Patterns
- [Conditional Area Checks](#ruination-mode---conditional-area-checks)
- [Duplicate Event Tiles for Reverse Entrances (2026-02)](#ruination-mode---duplicate-event-tiles-for-reverse-entrances-2026-02)
- [Patching NPC Events](#ruination-mode---patching-npc-events)
- [Persistent Event State Across Reloads (2026-04)](#persistent-event-state-across-reloads-2026-04)
- [Dialog ID Reservations (2026-05)](#ruination-mode--dialog-id-reservations-2026-05)
- [Floating Continent Tube-Maze Randomizer (2026-06)](#floating-continent-tube-maze-randomizer-2026-06)
- [Kefka's Tower Lane Randomizer (`-rkt`) (2026-06)](#kefkas-tower-lane-randomizer--rkt-2026-06)
- [Terminus Already-Used Events (2026-10)](#terminus-already-used-events-2026-10)

### Door Randomizer
- [Event Exit Info — Detailed Data Structures](#event-exit-info---detailed-data-structures)
- [Local Character Gating (Door Rando)](#local-character-gating-door-rando)
- [entrance_door_patch must fall through (2026-04)](#entrance_door_patch-must-fall-through-2026-04)

### Feature Flags (deep dives)
- [Limited Inventory Shops (`-sli` flag)](#limited-inventory-shops--sli-flag)
- [No Free Heals (`-nfh` / `--no-free-heals`)](#no-free-heals--nfh----no-free-heals)
- [DISABLE_B_DASH Event Bit (2026-08)](#disable_b_dash-event-bit-2026-08)
- [Out-of-Battle Magic Submenu by Spell Knowledge (2026-08, SHELVED)](#out-of-battle-magic-submenu-by-spell-knowledge-2026-08-shelved)
- [Starting Level Random (`-stlr`) (2026-10)](#starting-level-random--stlr-2026-10)
- [Command Probability Modes (`-compr`/`-compru`) — Rolls, Unique Pool, Calculator (2026-10)](#command-probability-modes--compr-compru--rolls-unique-pool-calculator-2026-10)
- [Experience Table & Level Cap (`-lc`) (2026-10)](#experience-table--level-cap--lc-2026-10)

### Custom Opcodes
- [Custom Opcodes Reference](#custom-opcodes-reference) (consolidated table)
- [BranchProbability vehicle-script opcode (0xE1) (2026-04)](#branchprobability-vehicle-script-opcode-0xe1-2026-04)

### Bug Post-Mortems
- [SelectParties Inventory Corruption Bug & Fix (2026-04)](#selectparties-inventory-corruption-bug--fix-2026-04)
- [Persistent Raft Graphic After Re-riding the Magitek Minecart (2026-06)](#persistent-raft-graphic-after-re-riding-the-magitek-minecart-2026-06)
- [Floating Continent Save-Room Return — LoadMap Entrance-Event Flag (2026-08)](#floating-continent-save-room-return--loadmap-entrance-event-flag-2026-08)
- [Mt Zozo Arrival Hardlock (2026-08)](#mt-zozo-arrival-hardlock-2026-08-quick-post-mortem)
- [Phantom Train Car Bits on One-Way Landings (2026-09)](#phantom-train-car-bits-on-one-way-landings-2026-09)
- [Albrook Dock Sailor Showed General Leo (2026-09)](#albrook-dock-sailor-showed-general-leo-2026-09)

### Conventions
- [Debug Output Routing (`-debug` vs `-debug-verbose`) (2026-04)](#debug-output-routing--debug-vs--debug-verbose-2026-04)

### Race ROM Obfuscation (`-race`, branch `feature/race-obfuscation`)
- [Race ROM Obfuscation — Pointers, Resource Claims & Lessons (2026-09)](#race-rom-obfuscation--pointers-resource-claims--lessons-2026-09)

### Testing & Harness
- [Headless Playtest Harness Patterns (2026-08)](#headless-playtest-harness-patterns-2026-08) (incl. the s9xsnp savestate format — inside the FC post-mortem above)
- [World-Map Navigation in the Harness (2026-08)](#world-map-navigation-in-the-harness-2026-08) (airship, on-foot teleporting, routing tables, Figaro Castle route, Lineup screen)
- [Harness Recipes from the Race Project (2026-09)](#harness-recipes-from-the-race-project-2026-09) (savestate transplant, debug-room warp, event-engine state, byte-identity A/B, entrance-event flag)

### Lookups (see CLAUDE.md "How to Find X" cheat sheet first)
- [Finding NPCs in Reference Data — Detailed Procedure](#finding-npcs-in-reference-data---detailed-procedure)
- [Finding Map IDs by Name — Detailed Example](#finding-map-ids-by-name---detailed-example)
- [Bank C1 Annotation Project — Status & Resume Notes (2026-08)](#bank-c1-annotation-project--status--resume-notes-2026-08)

---

## Field Object Data Structure (41 bytes per object, $0867-$1068)

50 objects total: $00-$0F = characters, $10-$2F = NPCs, $30 = camera, $31 = showing character.

### Key offsets within each object:

| Offset | Size | Description |
|--------|------|-------------|
| $00 | 1 | Settings: `verbbppp` — v=Visible, e=Enabled, r=Battle Row, bb=Battle Order, ppp=Party |
| $01 | 1 | Sprite settings: `vvvddoom` — v=Vehicle, d=facing dir, o=layer priority, m=walk anim |
| $02-$04 | 3 | X position (sub-pixel): `tttttttt ttttpppp xxxxxxxx` — tile=(byte0<<4\|byte1>>4) |
| $05-$07 | 3 | Y position (sub-pixel): same format as X |
| $12 | 1 | Character/NPC index (matches slot number for characters) |
| $13 | 1 | **Tile X position** — authoritative tile coordinate used by collision engine |
| $14 | 1 | **Tile Y position** — authoritative tile coordinate used by collision engine |

**Critical:** Offsets $02-$07 are the sub-pixel *rendering* position. Offsets $13-$14 are the *tile-level collision* position. If these desync (e.g., entity not properly deleted before map transition), the object creates an **invisible collision block** at its tile position with no visible sprite.

### Tile Properties (field RAM $A3-$B9)

Adjacent tile indices (BG1) around the party object:
```
+----+----+----+
| A3 | A4 | A5 |
+----+----+----+
| A6 | A7 | A8 |
+----+----+----+
| A9 |*AA*| AB |  <-- party object
+----+----+----+
| AC | AD | AE |
+----+----+----+
```

- **$AF-$B0**: Party tile position (X, Y)
- **$B2**: Party z-level (`------lu`, l=lower, u=upper)
- **$B6-$B7**: Tile properties from A7 (tile above party) — byte 1 + byte 2
- **$B8-$B9**: Tile properties from AA (party's tile) — byte 1 + byte 2

**Tile properties byte 1** (`lrdbtslu`): l/r=stair dirs, d=door, b/t=sprite priority, s=solid/bridge, l=passable-lower-z, u=passable-upper-z. `$F7`=always impassable.

**Tile properties byte 2** (`nu--btrl`): n=NPC can move, u=always face up, b/t/r/l=directional passability.

### Debugging invisible blocks

Check in order: (1) NPC objects $10-$2F enabled at target tile, (2) character objects $00-$0F with tile position ($13-$14) at target tile, (3) tile passability via $B6-$B9. A desynced character (rendering pos != tile pos) is the hardest to spot — look for enabled objects where offsets $02-$07 don't match $13-$14.

---

## Ruination Mode - Mapping Algorithm Analysis

### Overview

The ruination mapping algorithm in `event/ruination.py` constructs a procedurally generated dungeon with **3 branches** from a central hub (Narshe school). Each branch terminates at a "terminus" room providing access to Kefka's Tower.

### Algorithm Phases

1. **Pre-Planning** (`pre_plan_character_acquisition`): Determines which characters will be obtained and ensures sufficient reward capacity before generation begins.

2. **Initialization** (`__init__`): Creates 3 hub rooms, assigns termini, distributes starting party's areas to branches.

3. **Main Generation Loop** (`generate_map_with_characters`): Iteratively extends branches via `extend_branch_path()`, processes rewards, distributes new areas when characters are obtained.

4. **Finalization** (`finalize_map`): Closes all remaining connections (see detailed section below)

### Location-Aware Branch Extension Algorithm

The `extend_branch_path()` method uses a **location-aware** algorithm that understands the branch's topology:

**Branch Regions:**
- **HUB (level 0)**: The central room connected to Narshe school - player can always return here
- **UPSTREAM (level -1)**: Rooms connected TO the hub via pits (forced connections only)
- **DOWNSTREAM (levels 1, 2, ...)**: Rooms reached by falling through traps from hub

**Core Rule**: Never make a connection that leaves no exits at the current level.

**Algorithm Steps:**
1. **Analyze topology** via `classify_topology()` - identifies hub, upstream, and room levels
2. **Check forced exits** - handle any forced connections first
3. **Collect available exits** from the deepest downstream rooms
4. **Determine exit order** - prefer traps, but adjust based on target availability
5. **Validate each connection** using:
   - `get_valid_pit_targets()` for trap→pit (checks PITO/PIDO/HUB room types, loop compression)
   - `get_valid_door_targets()` for door→door (checks DIDO/HUB room types, dead-end restrictions)
6. **Diagnose failure** if no valid connections found

**Room Type Classifications** (for unconnected rooms):
- **PITO**: Pit-in, trap-out - can extend downstream
- **PIDO**: Pit-in, door-out - can reconnect to upstream
- **DITO**: Door-in, trap-out - converts door path to trap
- **DIDO**: Door-in, door-out - forms door loops
- **DEAD_END**: Single door, no other exits - deferred to finalize_map unless has check
- **HUB**: 3+ doors+traps - can become a hub

**Dead-End Room Restriction** (added 2026-02): When the current level has only 1 door and 0 traps, dead-end rooms (with checks) are NOT valid targets. To connect to a dead-end, need either:
- At least 2 doors at current level, OR
- 1 door + 1 trap AND hub/upstream has a pit (loop can be closed)

### Stuck Branch Conditions

A branch becomes **stuck** when:

1. **No hub rooms**: Branch has no rooms with 3+ doors+traps (detected by `has_a_hub()`)
2. **extend_branch_path() fails 3 times**: Returns `(None, None)` when:
   - No exits available from active room + downstream
   - All exits fail to find matching entrances (no available doors/pits)
3. **No recovery possible**: Both reserve areas (from unplanned characters) AND EXTRA areas are exhausted

### Recovery Mechanisms

1. **Retry logic**: Up to 3 retries per branch before marking as stuck
2. **Reserve areas**: Areas from `reserve_characters` can be added to provide more hub rooms
3. **EXTRA areas**: Fallback areas (like ImperialCastle) that can be added to any branch

### Failure Modes (Now Raise Exceptions)

- `RuinationMappingError`: Raised when:
  - No branches have remaining checks
  - No reserve areas available to unstick branches
  - Insufficient characters/espers obtained after main loop
  - `finalize_map` fails on any branch
  - Unconnected exits remain after finalization

- `RuntimeError` in `finalize_map`:
  - Traps remaining with no pits (step 3)
  - Max iterations exceeded (step 6 iteration loop)

### finalize_map - Detailed Step-by-Step Reference

`finalize_map()` (in `RuinationBranch`, ~lines 1849-2580) closes all remaining connections in a branch after the main generation loop. It runs as an **iteration loop** (max 10 iterations) because connecting rooms can apply keys that unlock new traps/doors, requiring a restart from step 1.

**Pre-processing:**
- `ForceConnections()` applies pre-defined forced connections (e.g., multi-room areas that must link internally)
- `_inject_door_if_needed_for_terminus()` handles edge case where network has traps but no doors at all — finds a room with (pit, door, other_exit) and connects a trap to its pit to inject a door

**Topology model** (critical for understanding steps 1-2):
- **Hub (level 0)**: The central merged room. Player can always return here via normal doors.
- **Upstream**: Rooms connected TO the hub via one-way pits (from hub's pit → upstream room). These are accessible from the hub but can only return by falling through their own traps.
- **Downstream (levels 1, 2, ...)**: Rooms reached by falling through traps FROM the hub. These must be reconnected back to the hub/upstream to be escapable.

**Step (1): Trap-to-pit balancing** (~lines 1884-1988)
- Counts unprotected traps and pits in hub + upstream + downstream
- If traps > pits, finds rooms with excess pits (more pits than traps) and connects traps to them
- Ensures the hub doesn't have more one-way exits than one-way entrances

**Step (2): Connect downstream nodes to upstream/hub** (~lines 1989-2270)
- The core reconnection step. Each downstream room must be connected back to the hub or an upstream room so the player can escape.
- Computes a **delta** for each downstream room: `(entrance_count - exit_count)`, processes highest delta first.
- **Fix A (trap priority)**: Rooms with traps are processed BEFORE door-only rooms. This conserves doors for the terminus (step 4). Sort key: `(has_traps, delta)`.
- For each downstream room:
  - Prefer trap→upstream pit (one-way back)
  - Fall back to door→upstream door (two-way connection)
- **Fix B (door guard)**: Before making a door→door connection, counts total branch doors. If ≤ 2 remain, searches reserve areas for a **hub room** (3+ doors), adds it, connects, and restarts finalization. This prevents exhausting all doors before the terminus can be connected.
- **Converter search**: When a downstream room has a trap but upstream has no pits (or vice versa), searches for converter rooms:
  - **PIDO** (pit-in, door-out): Receives a trap, provides a door to upstream
  - **DITO** (door-in, trap-out): Receives a door, provides a trap to connect to upstream pit
  - Falls back to reserve areas if no converter exists in the network
- **Post-step-2 checks**:
  - Verifies all downstream nodes are merged into hub (raises `RuntimeError` if not)
  - **Rescue check**: If no doors remain but terminus still needs connecting, searches reserve areas for a room with (1+ trap, 1+ pit, 1+ door), adds it, and restarts finalization with a WARNING. Step 3 will connect the trap/pit, and the door becomes available for step 4.

**Step (3): Connect remaining traps to pits** (~lines 2309-2340)
- Exhaustively pairs all remaining unlocked traps with pits via `collect_network_traps_and_pits()`
- Re-collects after each connection (keys may unlock new traps)
- Falls back to reserve areas if no pits available

**Step (4): Connect the terminus** (~lines 2345-2373)
- The terminus is the dead-end room that leads to Kefka's Tower
- Uses one of the hub's remaining unprotected doors to connect to the terminus's door
- If terminus was already merged into hub (via loop compression), skip
- If no hub doors available, defers to step 6 (adds terminus to dead_ends list)

**Step (5): Pair excess hub doors** (~lines 2375-2460)
- Connects hub door pairs until `remaining_doors <= dead_ends`
- **Step 5b**: Handles orphan doors (when doors - dead_ends is odd) by finding unconnected rooms with doors to absorb the excess

**Step (6): Connect dead ends to remaining doors** (~lines 2465-2568)
- Assigns each remaining hub door to a dead-end room
- **Key safety**: Key-bearing dead ends are connected FIRST so if they unlock new traps, keyless dead ends remain available. The LAST connection must be keyless.
- If new elements are unlocked during step 6, breaks early to preserve remaining entrances, then restarts from step 1.

**Key invariant**: After finalization, the terminus MUST be merged into the hub. If not, `generate_map_with_characters()` raises `RuinationMappingError`.

**Common failure pattern**: Step (2) consuming all doors via door→door connections, leaving none for step (4) to connect the terminus. Fixes A, B, and the rescue check address this.

---

## Key/Lock Softlock Analysis & Fix (2026-02-10)

### Problem

The mapping algorithm applies keys when rooms are **connected** (during path building), but the player applies keys when rooms are **visited**. Since the player can explore rooms in any order, the algorithm's key ordering guarantee does not hold for the player. This can cause softlocks when a player enters a room (via a one-way pit) whose exits are all locked by keys found in other rooms they haven't visited yet.

The risk directly applies to **pit (one-way) entrances**, because players cannot return through pits. However, it can indirectly apply to doors as well, if the connection to the door results in a downstream node whose only exit was once locked.

### Catalog of All Keyed Rooms in RUIN_ROOM_SETS

#### Character-Keyed Locks

| Room | Area | Free Exits | Locked Exits | Key |
|------|------|-----------|-------------|-----|
| `ruin-thamasa` | VeldtCave | 2 doors, 2 pits | trap 2054 (STRAGO) | Character |
| `ruin-whelk` | Narshe | 2 doors | door 1155 (TERRA) | Character |
| `ruin-zozo` | Zozo | 5 doors | door 4608 (TERRA), key 'zr1' (CYAN) | Character |

#### Self-Unlocking Rooms (key provided by same room -- no softlock risk)

| Room | Area | Free Exits | Lock | Key Source |
|------|------|-----------|------|-----------|
| 216 | PhantomTrain | 1 door | doors 493/494 (pt1) | Self (pt1) |
| 472 | VeldtCave | 1 door | door 989 (vc1) | Self (vc1) |
| 435 | Doma | 1 door | doors 865/866 (cd3) | Self (cd3) |
| `ruin-daryl` | DarylsTomb | 1 door | door 1563 (dtboss) | Self (dtboss) |

#### Non-Character Locks with Free Exits (key from other room -- moderate risk)

These rooms always have at least one free exit. The player may be trapped if the last remaining exit in the downstream node is the initially-locked door, or if the locked door is physically impassible without the key (e.g. door 618 in Zozo).

| Room | Area | Free Exits | Locked Exits | Key Source |
|------|------|-----------|-------------|-----------|
| 202 | PhantomTrain | 9 doors | trap 2068 (pt2) | Room 212 |
| 383 | DarylsTomb | 1 door | door 1512 (dt1) | Room 392 |
| 429 | Doma | 1 door | trap 2070 (cd1+cd2) | Rooms 423, 427 |
| 531 | AncientCastle | 1 door | door 1106 (ac2) | Room 528 |
| `296r` | Zozo | 2 doors | door 618 (zr1) | `ruin-zozo` + CYAN |

#### Key-Providing Rooms (no softlock risk -- these rooms give keys, not locks)

| Room | Area | Keys Provided | Free Exits |
|------|------|-------------|-----------|
| 212 | PhantomTrain | pt2 | 1 door |
| 389 | DarylsTomb | dt2 | 1 door |
| 390 | DarylsTomb | dt3 | 2 doors, 1 trap, 1 pit |
| 392 | DarylsTomb | dt1 | 1 door |
| `301r` | Zozo | clock1 | 3 doors |
| `306r` | Zozo | clock2 | 1 door |
| 299 | ZozoTower | clock5 | 2 doors |
| `303a`/`303b` | ZozoTower | clock3 | 1 door + trap/pit |
| 304 | ZozoTower | clock4 | 2 doors |
| 423 | Doma | cd1 | 1 trap, 1 pit |
| 427 | Doma | cd2 | 1 trap, 1 pit |
| 528 | AncientCastle | ac2 | 4 doors |

#### HIGH RISK -- All Exits Locked, Key From Other Rooms

| Room | Area | Free Exits | Locked Exits | Key Sources |
|------|------|-----------|-------------|------------|
| **391** | **DarylsTomb** | **0 doors, 0 traps, 1 pit (entrance only)** | **door 795 (dt2), trap 2060 (dt3)** | **Room 389 (dt2), Room 390 (dt3)** |

### Room 391 Softlock Scenario

Room 391 is the right-half of the physical map that also contains room 390. It is the only room in ruination mode with zero initially-free exits where all exits are locked by non-character keys from other rooms. The softlock scenario:

1. During `extend_branch_path`, rooms 389 and 390 are connected to the hub. Their keys (dt2, dt3) are applied via `apply_key()`, promoting room 391's locked elements to free: door 795 and trap 2060.
2. Room 391 is now in the upstream and downstream of the hub, due to the forced connection. The algorithm closes the loop, thinking door 795 is now available.
3. Subsequently, `extend_branch_path` connects another trap in the hub to a pit-in, door-out room, creating a downstream node with one door.
4. `get_valid_door_targets` evaluates door 795 as a target. It closes the loop back to the hub, and is deemed valid.
5. Algorithm connects the downstream node door to door 795. Valid from the algorithm's perspective.
6. Player enters the hub, falls through a trap to the downstream room, walks through the door into room 391.
7. The player hasn't visited rooms 389/390 yet. Keys dt2 and dt3 haven't been obtained. Room 391's exits are still locked. **SOFTLOCK.**

### Solution: Track "Initially Locked" Exits (implemented 2026-02-11)

When `apply_key()` unlocks an element (moves it from locks to free), it is recorded in `self.initially_locked_exits` (a set on the Network class in `data/walks.py`). The algorithm then enforces these rules:

1. **`apply_key()`** (`data/walks.py`): When a door or trap is unlocked, adds it to `self.initially_locked_exits`.
2. **`get_valid_door_targets`**: Excludes doors in `initially_locked_exits` from the candidate target list (they can't serve as entrances the player can use without keys).
3. **`get_valid_pit_targets` Rule A1**: After checking `target_exits > 0`, requires at least one originally-free exit (not in `initially_locked_exits`). Rooms with only key-unlocked exits are skipped.
4. **`finalize_map` step 1**: When selecting target rooms for trap-to-pit balancing, skips rooms with no originally-free exits.
5. **`extend_branch_path` STEP 2**: When the active node is downstream (`active_level > 0`), initially-locked doors and traps are excluded from available exits. From the hub, they remain available since the player can visit key-providing rooms first.

This correctly handles all cases:
- Self-unlocking rooms (216, 472, 435, ruin-daryl) always have >= 1 free exit
- Room 391's door 795 is rejected as a door target since it's initially-locked
- Room 391 is rejected as a pit target since it has 0 originally-free exits

---

## Ruination Mode - finalize_map Debug Patterns (2026-02-09)

### Invariant: Hub must always retain entrances
When `get_valid_door_targets` Rule A2 evaluates a door merge for a room in hub/upstream, the merged result must have **both** exits (doors+traps) > 0 **and** entrances (doors+pits) > 0. A room with exits but no entrances creates downstream nodes that can never reconnect. This check only applies when `exit_room_id in hub_and_upstream`; downstream merges only need exits.

Similarly, `get_valid_pit_targets` Rule A1 must not create downstream nodes (via trap→pit to unconnected rooms) when hub+upstream already has 0 entrances.

### Invariant: Upstream is inaccessible from hub
Upstream rooms are connected TO the hub via one-way pits. The player can reach the hub FROM upstream, but NOT the reverse. Therefore:
- Upstream doors cannot serve terminus connections
- Upstream doors/traps must NOT be counted as "accessible exits" when checking if the terminus can be connected
- Only hub + downstream exits are accessible

### Step (2) terminus exit preservation
Before connecting a downstream trap to a hub/upstream pit, step (2) must check: if the terminus is still unconnected, will consuming this trap leave 0 accessible exits (hub+downstream)? If so, reject all hub/upstream pits and instead find a converter room (1+ pit, 1+ door, 1+ other exit) from the network or reserves.

### Reserve area searches must filter by self.protected
All `room_data` lookups MUST filter elements by `self.protected` before evaluating suitability:
```python
# WRONG: list(data[0])
# RIGHT: [d for d in data[0] if d not in self.protected]
```
Protected elements come from forced connections on other branches. A room may appear to have 3 pits in raw data but all 3 could be protected, causing `random.choice([])` → `IndexError`.

### Rescue rooms must be CONNECTED, not just added
`self.add_room(rid)` only adds a room to the network — it does NOT connect it to the topology. Unconnected rooms are invisible to `collect_network_traps_and_pits()` and to steps 1-3 (which only see hub+upstream+downstream). The rescue room logic must:
1. Check for existing unconnected rooms in the network first (from prior iterations)
2. Connect the hub's trap to the room's pit immediately via `self.connect()`
3. Then restart finalization so step (2) can process the now-downstream room

### collect_network_traps_and_pits already includes hub+upstream
Do not add `upstream_doors` to `len(all_branch_doors)` from `collect_network_traps_and_pits(include_doors=True)` — that method already collects from hub + upstream + downstream. Adding upstream_doors again double-counts.

### Break scope in if/else vs for/while
A `break` inside an `if/else` block but outside a `for` loop breaks the nearest enclosing loop — which may be the outer `while` rather than just exiting the `if` block. This caused step (6)'s key-unlock detection to exit the finalize_map loop entirely instead of allowing a restart from step (1).

### Key Data Structures

- **Room elements**: doors (0-1999, 4000-5999), traps (2000-2999), pits (3000-3999, 6000-7999), keys (strings), locks (dict)
- **`stuck_branches`**: Set tracking branches that can't progress
- **`branch.all_rooms_added`**: Tracks rooms including those merged via loop compression
- **`protected`**: Set of elements from forced connections that shouldn't be used for random connections

### Diagnostic Method

`_collect_mapping_diagnostics()` provides detailed state dump when failures occur:
- Rewards state (requested/obtained/available)
- Per-branch state (active room, terminus, hub status, check rooms, dead ends, element counts)
- Areas state (used areas, keychain, locked rewards)
- Troubleshooting hints

---

## Ruination Mode - Party Formation & Away-Party System (2026-02)

### Overview

The ruination hub (Narshe school, map 0x068) allows the player to form up to 3 parties and send them down separate branches. The ghost NPC triggers party reform. Parties that leave the hub through branch doors are marked "away" and their characters become unavailable for new party formation until they return.

### Key RAM / Event Addresses

| Address | Purpose |
|---------|---------|
| `$1850+char` | Party assignment bitmask per character. Bit 0 = party 1, bit 1 = party 2, bit 2 = party 3 |
| `$1A6D` | Active party mask (0x01, 0x02, or 0x04) |
| `$1E9C` bits 1-3 | `PARTY_1/2/3_AWAY` event bits (0x0e1-0x0e3) |
| Event word 2 (`$1FC6`) | `CHARACTERS_AVAILABLE` counter |
| `$1EDE-$1EDF` | `character_available` bitfield (chars 0-7 in $1EDE, 8-13 in $1EDF) |

### Custom Event Opcodes (instruction/field/custom.py)

| Opcode | Class | Purpose |
|--------|-------|---------|
| `0x4a` | `SaveAllFiles` (branch `final-boss`) | Saves the game to all three files where the party stands: what the field does before opening the menu (C0/C6CD: party place, facing, objects) and the menu's save (C3/151D: play time, event timers, checksum, copy `$1600-$1FFF` to `$30:6000 + file * $0A00`, markers `$E41B` at `$30:7FF8-FFE`). The copy and checksum are its own code in bank F0 (bank C3's routine returns near and uses `$E7`, the event pointer's bank). |
| `0x66` | `MarkActivePartyAway` | Sets PARTY_N_AWAY bit, clears character_available for party members, decrements CHARACTERS_AVAILABLE. Idempotent. Fired by event tiles on branch door exits. |
| `0x67` | `RestoreActivePartyAvailable` | Clears PARTY_N_AWAY bit, restores character_available, increments CHARACTERS_AVAILABLE. Idempotent. Fired by hub entrance event when a party returns. |
| `0x68` | `RemapPartiesToFreeSlots` | Remaps $1850 party assignments from SelectParties slots (always 1..count) to actual free slots. Uses character_available to distinguish new from away characters. |

### Party Formation Flow (event/narshe_wob.py, reform_src)

**Step 1 - Determine max new parties:**
```
free_slots = 3 - count(PARTY_N_AWAY bits set)
max_new = min(free_slots, CHARACTERS_AVAILABLE-based cap)
```
- 0 away → up to 3 new parties (subject to character count)
- 1 away → up to 2 new parties
- 2 away → forced to 1 new party (no dialog)

The branching checks each combination of PARTY_1/2/3_AWAY to classify into MAX_1_NEW, MAX_2_NEW, or MAX_3_NEW, then intersects with CHARACTERS_AVAILABLE.

**Step 2 - Select parties:**
1. `remove_available_addr` strips available (non-away) characters from all parties, preserving away characters' $1850 assignments
2. `REFRESH_CHARACTERS_AND_SELECT_N_PARTIES` deletes all entities, creates entities for available characters only, calls `SelectParties(count)` (vanilla opcode 0x99)
3. SelectParties always assigns to slots 1..count regardless of away parties

**Step 3 - Remap to free slots (RemapPartiesToFreeSlots, opcode 0x68):**
1. Reads PARTY_N_AWAY bits from $1E9B to build a free_slots mapping in scratch RAM ($e8-$ea). For each party not away, stores its mask (0x01/0x02/0x04) at the next index.
2. Iterates through all 14 characters. For each with `character_available` set AND `$1850+char != 0`:
   - If $1850 == 0x01: replace with free_slots[0]
   - If $1850 == 0x02: replace with free_slots[1]
   - If $1850 == 0x04: replace with free_slots[2]
3. Characters with character_available clear (away parties) are untouched.

Example: P1 away → free_slots = [0x02, 0x04]. SelectParties(2) assigns to slots 1,2. Remap changes 0x01→0x02 and 0x02→0x04.

**Step 4 - Placement:**
Event script branches on away bits to determine which specific slots to use for `SetPartyMap(N, map_id)` and `SetParty(N)`, then calls position subroutines:
- 1 party: center position (109, 49), Y-switching disabled
- 2 parties: center + upper-right (110, 48), Y-switching enabled
- 3 parties: center + upper-right + lower-right (110, 50), Y-switching enabled

The last party placed becomes active (placed last so SetParty sticks).

### Why character_available Is the Discriminator

When away party P1 occupies slot 1 ($1850 = 0x01) and SelectParties also assigns a new party to slot 1 ($1850 = 0x01), both old and new characters share the same $1850 value. The `character_available` bit distinguishes them:
- Away characters: character_available = 0 (cleared by MarkActivePartyAway)
- Newly assigned characters: character_available = 1

The remap only touches characters with character_available set, leaving away characters' $1850 intact.

### Problems This Architecture Solved

1. **Slot collision**: Without remap, the new party overwrites $1850 for the same slot number as an away party. When the away party returns, RestoreActivePartyAvailable can't find its characters because their party bit was cleared by the overwrite.

2. **Count overflow**: Without the cap, a player could create more parties than available slots (e.g., 3 new + 1 away = 4 total, but only 3 slots exist with SetPartyMap/SetParty support).

### Branch Character Recruitment (2026-02)

When a party on a branch recruits a character, the standard party select flow would show ALL available characters (including hub characters) and assign to slot 1. Two new opcodes fix this:

| Opcode | Class | Purpose |
|--------|-------|---------|
| `0xec` | `SetupBranchRecruit` (alias `SetupBranchPartySelect`) | Takes character ID argument. If active party is away: saves party mask to $e7, zeros character_available, re-sets it only for current party members and the new recruit, clears $1850 for party members (clean slate for SelectParties), recomputes CHARACTERS_AVAILABLE. No-op if not on branch. |
| `0xed` | `FinalizeBranchRecruit` (alias `FinalizeBranchPartySelect`) | No argument. If $e7 is non-zero: remaps slot 1 → saved party mask ($e7), recomputes character_available as `recruited AND NOT in_away_party`, recomputes CHARACTERS_AVAILABLE count, clears $e7. No-op if $e7 is zero. |

**Execution flow (branch recruitment):**
```
RecruitCharacter(char)       → sets recruited + available for new char
SetupBranchRecruit(char)     → restricts select screen to party + new char
Call(REFRESH_CHARACTERS_AND_SELECT_PARTY) → shows party select screen
FinalizeBranchRecruit()      → remaps slot, restores correct available state
```

**After finalization**, the state is correct:
- Selected chars: in original party slot, party is still away → character_available=0
- Unselected former party members: $1850=0 (removed by SelectParties) → character_available=1 (available at hub)
- Unselected new recruit: $1850=0 → character_available=1 (available at hub)
- Hub characters: untouched $1850, character_available=1
- Other away parties: untouched, character_available=0

**Two integration patterns:**
1. Events using `RecruitAndSelectParty(char)` (35+ events): Automatically wrapped in `instructions.py` when `args.ruin` is set
2. Events with separate `RecruitCharacter` + `Call(REFRESH)` (6 events): Individually modified with branch-aware refresh subroutine (baren_falls, lone_wolf, mt_kolts, floating_continent, lete_river, narshe_moogle_defense)

---

## SelectParties Inventory Corruption Bug & Fix (2026-04)

### Symptom

After certain Narshe ghost-NPC reform-parties menus, a phantom Dirk (item $00) appeared in inventory slot 23 (SRAM $1880) and/or a phantom Cat Hood (item $80) in slot 24 (SRAM $1881). Corruption was reproducible and tied to specific pre-menu party configurations with away parties.

### Root Cause: C0/6F67 Leader-Finder

Vanilla opcode 0x99 (SelectParties, body at C0/B035) calls a post-menu leader-finder subroutine `C0/6F67`. The subroutine's job is to update the four "leader offset" cache slots ($07FB/$07FD/$07FF/$0801) and active-party leader ($0803). It does this by:

1. Snapshotting entry `$0803` into zero-page `$1E`.
2. Using SNES hardware divide ($4204/$4206, result `$4214`) to convert `$1E / 41` → character index in Y.
3. Writing the active-party mask to SRAM: `STA $1850,Y` at **C0/7049**.
4. Searching the 14 character objects for the first match belonging to the newly-selected party, stashing the found offset at `$07FB`.
5. Loading `$07FB`, dividing by 41 again, and writing the new party mask with another `STA $1850,Y` at **C0/7062**.

The vanilla code assumes Y is always a character index in `[0, 13]`. That assumption breaks when the divisor input is a **sentinel** value:

| Offset | Decimal | Meaning | `/ 41` quotient |
|--------|---------|---------|-----------------|
| `$07B0` | 1968 | camera object ($30) | **48** |
| `$07D9` | 2009 | empty/vacant object ($31) | **49** |
| `$0867..$106F` | 2151..4207 | valid char slots $00..$0D | 0..13 |

A quotient of 48 or 49 directs the `STA $1850,Y` into `$1850+48=$1880` or `$1850+49=$1881` — inventory slots 23 and 24. The low byte of A at that point is the party mask being written (0x01/0x02/0x04 → Dirk/Cat Hood variants).

### How a Sentinel Reaches the Divider

- **Entry site (C0/7049)**: Uses `$1E` = snapshot of entry `$0803`. `$0803` holds the *active-party* leader offset. If the map was entered without a true active party (e.g., the hub just loaded after returning from a branch and the last placed party's leader wasn't yet cached properly), `$0803` can still hold a sentinel.
- **New-leader site (C0/7062)**: Uses `$07FB`. The SelectParties body (C0/B038) seeds `$07FB` from `$0803` *before* the menu runs. If the subsequent search loop in C0/6F67 finds no character belonging to party 1 (which happens when the menu produced a party assigned to a different slot, or when the away-party machinery has cleared the expected characters), `$07FB` retains that pre-menu sentinel.

In ruination mode, both conditions are routinely produced by the reform flow in `event/narshe_wob.py` (away parties + `RemapPartiesToFreeSlots` remapping slot 1 to a different mask). Neither condition occurs in vanilla flows (e.g., Phoenix Cave's `SelectParties(2)`), so the bug was latent until ruination exercised it.

### Fix: Minimal Range Check (`instruction/field/custom.py`)

Two 3-byte in-place patches replace each `STA $1850,Y` with `JSR safe_store`, where `safe_store` is a small tramp:

```
safe_store:
    CPY #$000E      ; Y is 16-bit (event engine invariant)
    BCS .skip
    STA $1850,Y
.skip:
    RTS
```

The patch is applied only when `args.ruination_mode is not None`. Because event-engine ASM entry to C0/6F67 has `REP #$10` in effect, `CPY #$000E` is a 16-bit compare and correctly distinguishes 0-13 from 48/49. When the quotient is valid the write is identical to vanilla; when it is a sentinel the write is skipped.

### Why the Minimal Approach

An earlier attempt tried to sanitize `$1A6D` / `$07FB` / `$0803` and save/restore `$1E9C` around SelectParties via new hooks on the gen. act. 99 body. That broke unrelated party state (leader-offset caches went stale, Y-switching regressed). Root-causing the corruption to just these two store instructions and guarding only those writes was safer: every register, zero-page, SRAM slot, and control flow path outside the two patched instructions stays byte-identical to vanilla.

### Code Location

- `instruction/field/custom.py` — `_leader_finder_safe_store_mod()` (gated on `args.ruination_mode is not None`)
- Patched ROM addresses: **C0/7049** (first store) and **C0/7062** (second store)
- Safe-store tramp: allocated in Bank.C0 via `Write(Bank.C0, ..., "leader-finder safe store")`

### Testing Notes

- Detection method: write a debug hook that copies `$1880`/`$1881` to a known scratch address and inspect after reform-parties menu invocations.
- Corruption was reproduced by reform sequences involving at least one away party; the vanilla flow (no away parties, no RemapPartiesToFreeSlots, no branch recruitment) does not trigger it because the pre-menu `$0803` always refers to a real character object.

---

## Persistent Raft Graphic After Re-riding the Magitek Minecart (2026-06)

### Symptom

In ruination / door-rando, a playtester took the Returner's Hideout raft exit, which connected (via the shuffled door graph) to the Magitek minecart. On a later pass the party was drawn **persistently on a raft** in Vector. Cosmetic only (gameplay unaffected, fixed by reforming the party), but undesirable.

### Background: how raft state is normally handled

Whether the party is drawn on a raft is a persistent field-RAM sprite state (vehicle `$60`). `data/transitions.py` `Transitions.mod()` is the single source of truth for correcting it across a shuffled connection: when `t.exit.is_on_raft != t.entr.is_on_raft` it appends a `Call` to one of two vanilla subroutines into the `en_patch` byte list:

- **CB/050F** — place party on raft (`field.Call(0xb050f)`, bytes `b2 0f 05 01`)
- **CB/04AA** — remove raft / set vehicle to "none" (`field.Call(0xb04aa)`, bytes `b2 aa 04 01`). Only changes the vehicle; leaves visibility untouched, so it is safe to call even when the party is *not* on a raft.

`en_patch` (raft fix, entity-unhide, song-override, screen-hold, world-bit, parent-map, `require_event_bit`) is inserted into `src_end` — i.e. it only runs on the **default, randomized destination** of a transition.

### Root cause

The Magitek minecart exit (event tile `2028`) is the only entry in `exit_event_patch`/`entrance_event_patch` (`data/event_exit_info.py`) that introduces **alternate fixed destinations**. `minecart_event_mod()` injects two completion-gated branches *before* the default load:

- `DEFEATED_CRANES` (`0x06b`) set → `go_to_vector` (Vector outdoors `0xf2`)
- `RODE_MINE_CART_MAGITEK_FACTORY` (`0x069`) set → `go_to_mtek3_vector` (Vector outdoors `0xf0`)
- otherwise → fall through to the randomized destination (the only path `en_patch` is attached to)

Both `go_to_*` blocks build their **own** `LoadMap … ShowEntity … FadeInScreen … Return` tail and `Return` before reaching `src_end`, so they **bypass `en_patch` entirely**, including the raft correction. When the minecart's randomized destination is an on-raft location (Lete River / Returner's Hideout raft), the default path correctly placed the party on a raft (CB/050F via `en_patch`); once the party was carrying the raft graphic and re-rode the cart with one of those bits set, control diverted to a Vector branch that never removed the raft → stuck raft sprite.

(Note: in door rando the part of the vanilla minecart event that sets `0x069` lives *after* the LoadMap split — CC/8148 — so it is replaced by the randomized destination; the bits that actually drive these branches are set by the crane scene / the `DEFEATED_NUMBER128` revisit hook in `event/magitek_factory.py:minecart_mod`.)

### Fix (`data/event_exit_info.py`, `minecart_event_mod`)

`go_to_vector` and `go_to_mtek3_vector` always land in Vector, which is never an on-raft map, so unconditionally clear the raft graphic by inserting `field.Call(0xb04aa)` immediately after each block's `LoadMap`. Verified in a generated ROM (ruination, `-s 12345`, minecart used as exit `2028 -> 3026`): both Vector blocks now read `6b f2/f0 30 3e 0d c0  b2 aa 04 01  41 31  45 96 fe` (LoadMap, **Call CB/04AA**, ShowEntity, Refresh, FadeIn, Return).

### Generalizable lesson

Any event patch that creates an alternate `LoadMap`+`Return` destination (rather than just inserting instructions into the default tail) sidesteps **all** of `Transitions.mod()`'s common `en_patch`/`ex_patch` state corrections. Such custom destinations must reproduce whatever state the destination map requires. `minecart_event_mod` was the only such patch in the transitions framework; the same pattern occurred twice within it (both Vector branches), and both were fixed.

---

## Ruination Mode - Duplicate Event Tiles for Reverse Entrances (2026-02)

In vanilla FF6, some maps have animation event tiles (e.g., Vargas shadow appearances on Mt Kolts) placed near only one entrance. In ruination mode, players may enter rooms from the opposite side, missing the trigger entirely.

**Fix pattern**: In the event file's `ruination_mod()`, copy the event tile to a second location near the alternate entrance:
```python
old_event = self.maps.get_event(map_id, orig_x, orig_y)
new_event = MapEvent()
new_event.x = new_x
new_event.y = new_y
new_event.event_address = old_event.event_address
self.maps.add_event(map_id, new_event)
```

**Mt Kolts fixes** (`event/mt_kolts.py`):
- Map 0x060: (14,12) → duplicate at (11,8)
- Map 0x060: (16,22) → duplicate at (21,21)
- Map 0x061: (34,24) → duplicate at (47,10)

---

## Ruination Mode - Conditional Area Checks

After `ruin_map.generate_map_with_characters()` is called, `ruin_map.AreasUsed` contains all mapped areas as a dict of `{'AreaName': branch_id}`.

**To check if an area is mapped:**
```python
if 'SouthFigaro' in ruin_map.AreasUsed:
    # South Figaro is accessible in this seed
```

**Area names** (from `RUIN_ROOM_SETS` in ruination.py): `'SouthFigaro'`, `'Nikeah'`, `'Kohlingen'`, `'Jidoor'`, `'Veldt'`, `'Thamasa'`, `'Mobliz'`, `'Maranda'`, `'Albrook'`, `'Vector'`, `'Zozo'`, `'Narshe'`, `'OperaHouse'`, `'FigaroCastle'`, etc.

**For "which branch is area X on?" queries**, use `args.ruination_areas_used` (populated from `ruin_map.compute_actual_areas_used()`, NOT `AreasUsed`). `AreasUsed` records the branch an area was *distributed* to, which can be wrong if the area's rooms ended up in another branch (forced_same_branch, shared rooms, or `CHARACTER_AREAS['ALL']` pre-claim) or if rooms were added but never connected. See "Branch Area Detection for Narshe Clues".

---

## Ruination Mode - Patching NPC Events

To disable an NPC's dialog choice and make them just display a message:

```python
# Patch event to: display dialog (4B), return (FE)
event_bytes = bytes([0x4B, dialog_id & 0xFF, dialog_id >> 8, 0xFE])
rom.set_bytes(event_addr, event_bytes)
```

**Finding NPC event addresses**: Use `maps_data.json` - each map's `npcs` array contains `event_address` for each NPC. The event address is the offset from 0xCA0000 (e.g., `"event_address": "0x77d7"` = ROM address 0x0A77D7).

See `disable_chocobo_stables()` and `fix_ferry_connections()` in `event/ruination.py` for examples.

---

## Ruination Mode (`-ruin`) - Detailed Architecture

Ruination Mode creates a roguelike-style dungeon with three independent branches emanating from a central hub.

### Core Concept

- **Hub**: Narshe School (3 exits)
- **Three Branches**: Each branch connects hub → starting area → Kefka's Tower (left/middle/right)
- **Progression**: Finding characters unlocks new areas, distributed across all branches
- **Goal**: Collect required characters/espers before accessing Kefka's Tower via airship

### Key Files and Functions

**event/ruination.py** (~4400 lines) - Main implementation
- `ruination_map` - Orchestrates three branches, distributes areas, assigns rewards
- `RuinationBranch(Network)` - Individual branch management
- `pre_plan_character_acquisition()` - Pre-plans character distribution
- `generate_map_with_characters()` - Main loop: extends branches until objectives met
- `extend_branch_path()` - Adds one connection to a branch
- `finalize_map()` - Connects remaining loose ends

**event/events.py** - Entry point
- `ruination_mod()` - Populates `ROOM_REWARD` with actual Reward objects, calls map generation

**data/rooms.py** - Custom ruination rooms (prefix `'ruin-'`)
- `ruin_hub`, `ruin_terminus_1/2/3`, etc.

---

## Event Exit Info - Detailed Data Structures

Event tiles (IDs 1500-2000) that act as doors need connection data at runtime. Some are vanilla tiles with existing event code in the ROM; others are new "switchyard" tiles created for door randomization/ruination.

### Data Structures

- **`event_exit_info`** (data/event_exit_info.py): Contains `[event_addr, length, split, state, desc, location, method]` for each event tile. Switchyard tiles have `event_addr = None` because they don't exist in vanilla ROM.

- **`event_door_connection_data`** (data/map_exit_extra.py): Contains door-style connection data `[dest_map, dest_x, dest_y, ...]` for event tiles acting as doors.

- **`exit_data`** (data/map_exit_extra.py): Maps door IDs to their vanilla partners `[partner_id, description]`.

### Runtime Update Flow (maps.py:write)

1. **Build `used_events`**: Collects all event tile IDs that need their `event_exit_info` updated, INCLUDING vanilla partners of event tiles whose partners are also event tiles.

2. **Update addresses**: For each event in `used_events` with `event_addr = None`, find the event at its switchyard location and update `event_exit_info[e][0]` with the actual address.

3. **Transitions**: When `Transitions` creates entrance `EventExit` objects, if the entrance is an event tile (1500-2000) and its vanilla partner is also an event tile, it uses `use_event_info=partner_id` to get the partner's event code. **The partner's `event_exit_info` must have been updated first.**

---

## Finding NPCs in Reference Data - Detailed Procedure

Reference JSON files are located in the remote `claude_ruination` branch under `claude_reference/`:
- `npcs_raw.json` - All NPCs with properties (index, x, y, sprite, event_byte, event_bit, etc.)
- `maps_data.json` - Maps with their NPCs listed (includes map-local index)

**To find an NPC**:
1. Locate the map in `maps_data.json` by map_id (e.g., Narshe WoB = 0x14 = 20 decimal)
2. Find the NPC in that map's `npcs` array by position (x, y) or other properties
3. Note the map-local index (array position) and sprite properties
4. Calculate `npc_id = map_local_index + 0x10` for use in `get_npc()`
5. Cross-reference global index in `npcs_raw.json` for full property details

---

## Finding Map IDs by Name - Detailed Example

**Example**: Sabin's House

1. Search `data/map_exit_extra.py`:
   ```
   grep "Sabin.*House" data/map_exit_extra.py
   ```
   Reveals: `361: [362, "Sabin's House Door Outside"]` - door 361 leads to door 362

2. The "Door Outside" (361) is the entrance going INTO the building

3. Look up in `exits_raw.json`:
   ```
   grep -A5 '"index": 361' claude_reference/exits_raw.json
   ```
   The `dest_map` field shows: `"dest_map": 94` = Interior map ID

- Door 361 ("Outside") → `dest_map: 94` = Interior map ID
- Door 362 ("Inside") → `dest_map: 93` = Exterior map ID

---

## FF6 Text Encoding Types

The codebase has three text encoding types in `data/text/`:

- **TEXT1** (`text1.py`): DTE (Dual-Tile Encoding) compressed format. Used for dialog text and **location names**. Many byte values represent two characters for compression.

- **TEXT2** (`text2.py`): Simple encoding for item names, spell names, esper names, etc. Single bytes map to single characters. Letters: A-Z = 0x80-0x99, a-z = 0x9A-0xB3, 0-9 = 0xB4-0xBD, space = 0xFE.

- **TEXT3** (`text3.py`): Menu/battle text encoding. Similar structure to TEXT2 but with different special codes.

**Usage**: Use `data.text.get_string(bytes, text.TEXT1)` or `text.TEXT2` to decode ROM data. Use `data.text.get_bytes(string, text.TEXT1)` to encode for writing.

**ROM Data Types** (from ff3infov2.txt):
- `TXT1` = TEXT1 encoding (DTE compressed)
- `TXT2` = TEXT2 encoding (simple)

---

## Local Character Gating (Door Rando)

In standard (non-door-rando) modes, character gating is enforced at the area level (e.g., you can't enter Mt. Zozo without Cyan). In door rando modes, the player can reach any room through randomized connections, so gating must be enforced **locally** — inside the room where the reward is given.

### Implementation Patterns

There are three complementary mechanisms:

**1. `entrance_door_patch` (for entrance-event-based checks)**
Used when the reward is triggered by an entrance event (map load). The patch is a static method on the event class that takes `args` and returns event code. When `args.character_gating` is true, use `BranchIfAll` to combine the "not finished" and "character recruited" checks. **Do NOT terminate the returned source with `field.Return()`** — see "entrance_door_patch must fall through" below for why:
```python
@staticmethod
def entrance_door_patch(args):
    CYAN = 2
    if args.character_gating:
        src = [
            field.BranchIfAll([event_bit.FINISHED_MT_ZOZO, False,
                               event_bit.character_recruited(CYAN), True], continue_addr),
            # No Return() — fall through to caller's LoadMap on the miss path
        ]
    else:
        src = [
            field.BranchIfEventBitClear(event_bit.FINISHED_MT_ZOZO, continue_addr),
        ]
    return src
```
In `event_exit_info.py`, store as a callable (not called): `mt_zozo_cliff_check = MtZozo.entrance_door_patch`. The `maps.py` consumption sites detect callables and pass `self.args` at runtime.

**2. In-event gating (for boss/NPC-triggered checks)**
Used when the reward is behind a boss fight or NPC interaction triggered by an event tile. Add the gate check to the existing door-rando event code. Pattern: check with `BranchIfAll`, and if the gate character is missing, play a rejection animation and return. Example rejection animation (from Wrexsoul):
- `FlashScreen(Flash.WHITE)` + `PlaySoundEffect(174)`
- `DisableWalkingAnimation`, `SetSpeed(FAST)`, `AnimateAttacked`, `Move(DOWN, 2)`
- `EnableWalkingAnimation`, `Turn(UP)`, `FreeScreen`, `Return`

**3. `ruin-*` room variants in `data/rooms.py`**
Create a copy of the room with the reward exit locked behind a character gate. This tells the ruination mapping algorithm that the exit is only available when the character is recruited. Format: move the gated exit from the normal list to the lock dict:
```python
# Original:
193 : [ [456], [2074], [ ], 1],  # Doma Dream Throne Room
# Ruination variant with Cyan gate:
'ruin-wrexsoul' : [ [456], [ ], [ ], [], {'CYAN': [2074]}, 1],
```
Then update `ROOM_REWARD` and `RUIN_ROOM_SETS` in `event/ruination.py` to reference the new room key.

### Progress Tracker

Locally gated (ruination-specific, added for door rando):
- [x] **TERRA — Lete River** (LeteRiver3): Boss not fought if Terra not recruited
- [x] **LOCKE — South Figaro Cave** (room 104): Boss not fought if Locke not recruited
- [x] **CYAN — Mt. Zozo** (room 256): `entrance_door_patch` in `event/mt_zozo.py`
- [x] **CYAN — Doma WOR Wrexsoul** (ruin-wrexsoul): In-event gate in `event/doma_wor.py` + room variant
- [x] **SHADOW — Floating Continent** (ms-wob-1556): Need Shadow to land on floating continent
- [X] **SHADOW — Veldt Cave WOR** (room ruin-cotv):  Interceptor animation if Shadow not recruited
- [x] **EDGAR — Ancient Castle** (room 532): Statue unresponsive if Edgar not recruited
- [x] **EDGAR — Figaro Castle Engine Room** (ruin-figarocastle): Can't enter engine room if Edgar not recruited
- [x] **SABIN — Imperial Camp** (dc-1501): Already locally gated in door rando mode
- [x] **SABIN — Mt. Kolts** (room 151): Vargas doesn't attack if no Sabin
- [x] **SABIN — Phantom Train** (ruin-202): NPC in caboose hidden & can't fight boss if Sabin not recruited
- [x] **CELES — Magitek Factory 1** (ruin-mtek1): Can't fight boss if Celes not recruited
- [x] **CELES — Magitek Factory 2** (ruin-mtek2): Can't fight boss if Celes not recruited
- [x] **STRAGO — Burning House** (ruin-bh): Can't fight boss if Strago not recruited
- [x] **RELM — Owzer Mansion** (room 284): Locally gated at Chadarnook painting interaction (tint black + rejection animation)
- [x] **SETZER — Daryl's Tomb** (ruin-daryl): Can't fight boss if Setzer not recruited
- [x] **MOG — Narshe Moogle Defense** (room 65): Collapsed Terra NPC hidden if Mog not recruited via map entrance event (narshe_moogle_defense.py:657-671, ruination_start_mod). Non-ruin path gates via Arvis NPC (lines 278-282).
- [X] **MOG — Lone Wolf** (ruin-lonewolf):  Gated in ruin-narshe.  Mapping logic protected by logical reward room. 
- [x] **GOGO — Zone Eater** (room 363): NPC hidden if Gogo not recruited
- [x] **UMARO — Umaro's Cave** (room 368): Event at Bone statue gated

Locally gated in standard Worlds Collide (no ruination-specific work needed):
- [x] **TERRA — Whelk** (ruin-whelk)
- [x] **TERRA — Zozo** (313)
- [x] **TERRA — Mobliz WOR** (ms-wor-52)
- [x] **LOCKE — Narshe WOR** (ruin-narshe)
- [x] **LOCKE — Phoenix Cave** (ms-wor-1554)
- [x] **SHADOW — Gau Father House** (ms-wob-14)
- [x] **EDGAR — Figaro Castle Throne** (ruin-figarocastle)
- [x] **SABIN — Baren Falls** (ruin-baren-falls)
- [x] **SABIN — Collapsing House** (ms-wor-51)
- [x] **CELES — South Figaro** (ms-wor-58)
- [x] **CELES — Opera House** (ms-wob-40)
- [x] **STRAGO — Fanatic's Tower** (ms-wor-69)
- [x] **STRAGO — Ebot's Rock** (ms-wor-78)
- [x] **RELM — Esper Mountain** (room 488)
- [x] **SETZER — Kohlingen** (ms-wor-59)
- [x] **GAU — Veldt** (wor-veldt)

Not yet locally gated (need gating or decision to ungate):
- [ ] **CYAN — Doma WOR stooges** (room 429): Doma Dream 1
- [ ] **CYAN — Doma WOR throne** (room dc-76): Doma Dream 3 (currently gated by Wrexsoul event)
- [ ] **CELES — Magitek Factory 3** (ruin-mtek3)
- [ ] **GAU — Serpent Trench** (ruin-st-exit)

Not currently used in ruination mode:
- [-] **CYAN — Doma WOB** (ms-wob-18): Doma Siege

---

## Limited Inventory Shops (`-sli` flag)

Pack-based purchasing system for ruination mode. Each shop item slot sells a fixed-size "pack" (1-15 items) and can only be bought once. Tracked via 1 bit per item slot in Save RAM. After purchase, remaining items are compacted (no gaps) in the buy list.

### Original FF6 Buy Menu Code (Bank C3)

**State Machine (driven by jump table at B792):**

| State | Address | Description |
|-------|---------|-------------|
| 25 | B49B | Main shop menu — BUY/SELL/EXIT cursor |
| 26 | B4BD | Buy item list — navigate items, A=select, B=back |
| 27 | B505 | Order menu — quantity ±1/±10, A=confirm, B=cancel |
| 28 | B60E | Post-purchase delay (32 frames), then return to buy list |

**Key Routines:**

| Address | Description |
|---------|-------------|
| B466 | Shop menu initialization |
| B760 | Exit submenu, return to main shop menu |
| B792 | Handle BUY/SELL/EXIT choice via jump table at B79A |
| B7A3 | Initialize buy menu (calls B8A0, B8A9, B986, BCFD) |
| B7B3 | Return to buy list after purchase (redraws via B986, sets state 26) |
| B7BC | `JSR $B986` — draw all buy text (hooked for redraw trampoline) |
| B7E6 | Check GP and stock before entering order menu |
| B82F | Set buy limit: `$6A = 99 - owned_quantity` |
| B850 | Enter order menu (set state 27, draw "How many?") |
| B87D | Set exit delay: state→28, 32-frame timer |
| B986 | Draw all buy text; item list loop at B998-B9EC |
| B9AF | `LDA $C47AC0,X` — load shop item ID from ROM |
| BA0C | Define item price with shop type multiplier, store to $7E9F09 |
| BB53 | Get order value: price × quantity ($28) |
| BB81 | Hardware multiplication via SNES registers $4202/$4203/$4216 |
| BBAE | Draw order size and value |
| BBC0 | Draw order size (reads $28, displays 2 digits) |
| BC84 | Draw quantity owned |
| BC92 | Define $64 (quantity in stock) |
| BCA8 | Draw quantity worn |
| BCFD | Build sign list (E/^/v/= equip indicators) |
| BFC2 | Get selected buy item from `$7E9D89[$4B]` |
| BFD3 | Draw shop title, compute `$67 = shop_num × 9` |
| B5B7 | Execute purchase (find/create inventory slot, add qty) |
| B5EA | Reduce GP (3-byte subtraction from $1860-$1862) |

**Key RAM Variables:**

| Address | Description |
|---------|-------------|
| $0201 | Shop number (0-85) |
| $28 | Buy/sell quantity |
| $4B | Cursor slot (selected item index 0-7) |
| $4E | Cursor position (visual position in list) |
| $54 | Cursor limit (number of items in list) |
| $64/$65 | Qty in stock / qty worn |
| $67-$68 | Shop index (`shop_num × 9`, 16-bit byte offset into shop data) |
| $69/$6A | Total owned / buy limit |
| $E6 | List size counter |
| $F1-$F3 | Price/order value (also $F1 = current menu slot in load loop) |
| $1860-$1862 | Party gold (3 bytes, little-endian) |
| $1869+Y | Item inventory IDs (256 slots) |
| $1969+Y | Item inventory quantities |
| $7E9D89+X | Menu display list (item IDs) |
| $7E9F09+X | Menu display prices (16-bit per item) |

### Implementation Overview

**Files modified/created:**
- `args/shops.py` — `-sli` / `--shop-limited-inventory` flag
- `data/shops.py` — Pack size computation, Save RAM pointer assignment, ROM table writing, compact_init subroutine, redraw trampoline
- `menus/buy.py` — NEW: BuyMenu class with 4 ASM hooks
- `menus/menus.py` — BuyMenu instantiation
- `event/events.py` — Integration call in `ruination_mod()`

### Data Tables (ROM)

| Table | SNES Address | ROM Address | Size | Format |
|-------|-------------|-------------|------|--------|
| Pack sizes | $C47FA8 | $047FA8 | 688 bytes | 8 bytes/shop × 86 shops |
| Tracking pointers | $C48258 | $048258 | 172 bytes | 2 bytes/shop × 86 shops |

**Pack size table:** Each byte = pack size for that item slot (1-15, or 0 for empty slots).
**Tracking pointer table:** Each 16-bit word = Save RAM address for that shop's tracking byte, or $0000 for non-limited (normal) shops.

**Save RAM ranges** (`Shops.SRAM_REGIONS`; a shop's byte is the n-th byte of the regions, n its place among the limited shops by id; each byte tracks 8 item slots as bits; new games zero all of them):

| Range | Bytes | What the game has there |
|---|---|---|
| `$1CFA-$1D27` | 46 | SwdTech names (changeable only in the Japanese game; the English one writes the defaults at a new game, `C0/BDE4`, and never reads them) |
| `$1E1D-$1E3F` | 35 | Nothing: between the Veldt's formations met (`$1DDD-$1E1C`) and the chests (`$1E40-$1E6F`). The first range `-sli` used |
| `$1FF7-$1FFD` | 7 | Nothing: before the checksum (`$1FFE`) |

88 bytes for 86 shops. **Reserved, never to be a tracking byte** (`Shops.SRAM_RESERVED`, asserted): `$1CF8-$1CF9` (the esper menu's character, `data/espers_asm.py`) and `$1DC9-$1DDC` (the battle's event bytes). The comment above `SRAM_REGIONS` in `data/shops.py` has every byte of that block with what uses it and where; the section "`-sli` tracking bytes collided with SRAM in use" below has how it was found.

### Pack Size Rules

| Category | Size | Items |
|----------|------|-------|
| Weapons, Armor, Shields, Helmets | 1 | IDs 0-162 |
| Tools, Skeans | 1 | IDs 163-175 |
| Special Relics | 1 | Economizer, Offering, Hero Ring, etc. |
| Normal Relics | 1-4 | IDs 176-230 (not special) |
| Basic Healing | 3-10 | Tonic, Potion, Fenix Down, Antidote, etc. |
| High Healing | 1-3 | X-Potion, Tincture, Ether, Tent, Remedy, etc. |
| Elixirs | 1 | Elixir, Megalixir |
| Dried Meat | 5 | Fixed |
| Other consumables | 1-3 | Everything else |

### Custom Direct Page Variables

These addresses are verified unused during shop menu operations (Bank C3 B4xx-BAxx range). Many commonly-used DP addresses ($E0, $E1, $C0-$CF, $39-$3A, etc.) are actively used by the menu system for cursor/state/window positioning and **must not** be used.

| Address | Size | Purpose |
|---------|------|---------|
| $25 | 1 byte | Compact mode flag (0=normal shop, 1=limited shop with valid compact buffers) |
| $30 | 1 byte | Limited mode flag / pack size (0=unlimited, 1-15=pack size for order menu qty lock) |
| $36 | 1 byte | Temp: tracking byte during compact_init |
| $37 | 1 byte | Temp: item ID during compact_init |
| $38 | 1 byte | Temp: original slot index in hook_buy_setup |
| $40-$41 | 2 bytes | Temp: shop_num×8 in hook_buy_setup (16-bit) |
| $42 | 1 byte | SLOT_TEMP_DP: temp for slot index or pack size |
| $60-$61 | 2 bytes | UNIT_PRICE_SAVE_DP: saved unit price (for restore after pack-price inflation) |
| $62-$63 | 2 bytes | PACK_TEMP_DP: 16-bit scratch for pack table computation / multiply results |
| $66 | 1 byte | SUBMENU_FLAG_DP: non-zero while the order submenu is open; set by the BAAB label hook, cleared by the B98F label hook; read by the qty-value hook (BCAB) to suppress repainting the "Qty: N" indicator under the submenu's window dressing |
| $78-$7F | 8 bytes | compact_items buffer (available items packed to top, rest $FF) |
| $B8-$BF | 8 bytes | slot_map buffer (display position → original shop slot index) |

**Verified safe DP addresses (from in-game testing):** $25, $30, $36, $37, $38, $40, $41, $42, $60, $61, $62, $63, $66, $78-$7F, $B8-$BF.

**⚠️ DO NOT USE $49 or $4A as scratch:** Despite being in the previous "verified safe" list, these are actually the sell menu's persistent state — `$49` is the sell menu's "Top BG1 write row" (read at C3/83F7 → `$E6`) and `$4A` is its "List scroll position" (read at C3/83F7 and C3/BBF8). The shop init at C3/B47C only zeros `$4A` once on shop entry and never re-initializes either between submenu transitions. Clobbering them inside the buy hooks causes a desync on first Sell-menu open after Buy: items draw at wrong BG1 rows (cursor appears at visual row 0 while `$4B` points to a different inventory slot). Pressing L/R fixes it because the scroll handler at C3/1F64 recomputes both registers. Earlier versions of the `-sli` hooks used `$49-$4A` as PACK_TEMP_DP and hit this bug; the fix is to use `$62-$63` instead.

### Item Compaction System

When items are purchased in limited shops, they are removed from the display. Without compaction, this leaves blank rows (0xFF) in the middle of the item list, causing: unreachable items below gaps (cursor limit is correct but items aren't contiguous), and character animation glitches when selecting blank rows.

**compact_init subroutine** (written to Bank C3 by `data/shops.py` `_build_compact_init_asm()`):
1. Clears compact buffers ($78-$7F and $B8-$BF) to $FF
2. Checks tracking pointer table — if $0000, this is a normal shop → sets $25=0, returns
3. For limited shops: sets $25=1, loads tracking byte from SRAM
4. Scans original slots 0-7: for each non-empty, non-purchased item, writes item ID to compact_items[write_pos] and original slot index to slot_map[write_pos], increments write_pos
5. Result: available items are packed into $78-$7F[0..N-1], rest are $FF

**Redraw trampoline** (hooks `JSR $B986` at B7BC via Reserve 0x3B7BD-0x3B7BE):
- Runs on every buy list redraw (initial entry AND post-purchase returns)
- Calls compact_init to rebuild buffers with current tracking state
- Checks if all items purchased ($25=1 and $78=$FF): if so, pops JSR return address and `JMP $B760` to exit to main shop menu
- Otherwise falls through to `JMP $B986` (draw all text)

### ASM Hooks (menus/buy.py)

#### Hook 1: Load Item (hook_load_item)
- **Original:** `LDA $C47AC0,X` at C3/B9AF (4 bytes)
- **Replaced with:** `JSL <custom>` (4 bytes, exact fit)
- **Reserve:** 0x3B9AF-0x3B9B2
- **Purpose:** In compact mode, reads from compact_items buffer instead of ROM. Items are already packed with no gaps.
- **Logic:** If $25=0 (normal shop), load from ROM as usual. If $25≠0 (compact mode), load compact_items[$F1] via `LDA $78,X` where X=$F1.

#### Hook 2: Buy Setup (hook_buy_setup)
- **Original:** `JSR $B82F` at C3/B4DF
- **Replaced:** Address bytes at B4E0-B4E1 changed to point to custom routine
- **Reserve:** 0x3B4E0-0x3B4E1
- **Purpose:** After calling original set_buy_limit, looks up pack size using the original slot index (resolved via slot_map in compact mode) and sets quantity/limit to pack size.
- **Logic:** Call original B82F → look up tracking pointer → if 0 skip → resolve $4B to original slot via slot_map[$4B] if compact mode → compute pack table index (shop_num×8 + original_slot) → load pack size → store to $28 (qty), $6A (limit), $30 (flag)

#### Hook 3: Pre-Order (hook_pre_order)
- **Original:** `JSR $BB53` at C3/B50B
- **Replaced:** Address bytes at B50C-B50D changed to point to custom routine
- **Reserve:** 0x3B50C-0x3B50D
- **Purpose:** Every frame in order menu, forces quantity back to pack size if limited mode active. Prevents player from changing quantity via left/down.
- **Logic:** If $30≠0, store $30→$28 → tail-call JMP $BB53

#### Hook 4: Execute Buy (hook_execute_buy)
- **Original:** `JSR $B5B7` at C3/B5B3
- **Replaced:** Address bytes at B5B4-B5B5 changed to point to custom routine
- **Reserve:** 0x3B5B4-0x3B5B5
- **Purpose:** After purchase completes, sets the tracking bit so item disappears on next draw. Resets cursor position. Resolves display position to original slot via slot_map in compact mode.
- **Logic:** Call original B5B7 → look up tracking pointer → if 0 skip → resolve $4B to original slot via slot_map → build bitmask (1 << original_slot via ASL loop) → ORA into tracking byte → clear $30 → `STZ $4E` (reset cursor to top)

#### Register State Notes
- Entry at B9AF: A=8-bit (SEP #$20 at B9AD), X=16-bit, Y=16-bit
- `SEP #$20` does NOT modify the Z flag — BEQ after SEP tests Z from preceding instruction
- Hidden B register: 16-bit Y/X transfers include B register in high byte. When loading $4B for TAX/TAY, must use REP #$20 + AND #$00FF to get clean 16-bit value
- $67 is a 16-bit value (shop_num × 9); ROM index computation must use 16-bit ADC $67 (reads $67-$68)
- All hooks preserve and restore caller's register state

### Buy Menu Entry (disable_buy_if_empty)

In `data/shops.py` `disable_buy_if_empty()`, the buy menu entry hook (Reserve 0x3B79A-0x3B79B) handles two cases:

**Without `-sli`:** Checks if first ROM item is $FF (empty shop) → buzzer + return. Otherwise clears $30 and `JMP $B7A3`.

**With `-sli`:** Same empty-shop check, then:
1. Clears $30 (limited mode flag)
2. Calls compact_init to build compacted item list
3. If compact mode active ($25=1) and first compact item is $FF (all purchased) → buzzer + return to main shop menu
4. Otherwise `JMP $B7A3` (normal buy menu init)

### Integration Flow

1. `data/shops.py` `mod()` → `compute_pack_sizes()` (determines pack sizes for all shop items)
2. `data/shops.py` `disable_buy_if_empty()` → writes compact_init subroutine + redraw trampoline + buy menu entry hook if `-sli` active
3. `menus/menus.py` → `BuyMenu()` constructor → writes 4 ASM hooks if `-sli` active
4. `event/events.py` `ruination_mod()` → `shops.enable_limited_shops(accessible_shops)` (assigns Save RAM bytes)
5. `data/shops.py` `write()` → `write_limited_inventory_data()` (writes pack size + pointer tables to ROM)

---

## No Free Heals (`-nfh` / `--no-free-heals`)

Bundles every free-heal removal/restriction behind a single flag so they can be
enabled together (default in `-ruin`) or used standalone in any other mode.
Added to the `-ruin` defaults in `args/ruin_preprocessor.py` under
`RUIN_DEFAULT_FLAGS['other']`. Users can opt out with `-no nfh`. The two flags
are now fully orthogonal — `-ruin` just bundles `-nfh`; `-nfh` works without
`-ruin`; `-ruin` without `-nfh` leaves all heals vanilla.

### Argument Wiring

- **Flag definition:** `args/misc.py` — `misc.add_argument("-nfh", "--no-free-heals", action="store_true", ...)`. Also exposed via `flags()` and `options()` ("No Free Heals").
- **Default in `-ruin`:** `args/ruin_preprocessor.py` `RUIN_DEFAULT_FLAGS['other']` includes `'-nfh'`.
- **Top-level call site:** `event/events.py` `mod()` calls `self.no_free_heals_mod()` immediately after `create_party_interaction_scripts` whenever `args.no_free_heals` is true. This works in both ruination and standalone contexts.
- **Top-level method:** `event/events.py` `no_free_heals_mod()` invokes the group sweepers from `event/free_heals.py`:
  - `modify_inn_costs(maps, rom, dialogs, args)` — multiplies all paid inn costs by `INN_COST_MULTIPLIER` (`= 3`) and converts free inns at Returners Hideout and Figaro Castle into paid ones. Includes the Coliseum inn (Take-GP opcode at `CB/786F`, amount byte `0xb7870`, base 400 GP, dialog `$0973`), which was missed in the original sweep.
  - `modify_free_bed_heals(maps, dialogs, enemies, args)` — replaces the six free bed-heal tiles (Narshe Weapon Shop, Sabin's House x3, Gau's Father's House, Mobliz Relic Shop) with: 50% pincer ambush (`FREE_BED_AMBUSH_PACK = 416`, escape allowed), then per-character state-dependent heal via the `BedHealCharacter` (0xa4) field opcode (revive→cure→HP→MP, mutually exclusive). If the party flees the ambush no heal is applied. Uses `multipurpose_map(0)` to debounce per map load. Two random pincer-capable formations are written into the ambush pack.
  - `modify_recovery_springs(maps, rom, dialogs, args)` — randomises the spring effects in `SPRING_LOCATIONS` (Phantom Forest pool, Cave to South Figaro) into one of nine outcomes (`SpringEffect`): FULL_RECOVERY, RECOVER_HP, RECOVER_MP, RECOVER_STATUS, POISON, IMP, ZOMBIE, STONE, REDUCE_TO_1_HP. Flash colour is keyed by outcome; dialog ID base is `SPRING_DIALOG_BASE = 1480`.
  - `remove_coliseum_heal(args)` — removes the start-of-battle full heal applied to the selected Coliseum fighter. The battle setup at `C2/27A8` ("copy out-of-battle stats into battle stats") restores current HP/MP to max and clears Death/Petrify/Zombie/Clear for any character flagged in zero-page `$B8`. NOPs the `LDA #$01 / TSB $B8` at `C2/2F83` (file `0x22f83`–`0x22f86`) that flags the chosen fighter (always loaded as character 1). Special-event-installed characters are flagged separately at `C2/3023` and keep their heal; the rest of the Coliseum logic keys off `$3A97`, so it is untouched.
  - `modify_vector_inn(dialogs, args)` — reworks Vector's free inn (`N = 1000 * INN_COST_MULTIPLIER`). The innkeeper NPC event (`CC/945D`, file `0xc945d`–`0xc9467`) is redirected via `Branch` into a new entry-gate routine: `RemoveGP(N/4)` then refund — too poor → "No room for yeh!" and no stay option; otherwise the still-free "Have a snooze?" prompt (dialog `$0559`) is offered, with Yes branching into the original sleep event at `CC/9468`. The scripted theft (`Take 1000 GP` at `CC/94D4`, file `0xc94d4`–`0xc94e0`) is redirected to a scaled-theft routine that steals N, falling back to N/2 then N/4, reporting the actual amount, then returns to `CC/94E1`. The N/4 entry gate guarantees the final N/4 theft always succeeds, so the heal is never free.
- **Ruination-only sweepers** (still in `event/ruination.py`, called from `ruination_mod`, NOT `no_free_heals_mod`): `disable_chocobo_stables`, `fix_ferry_connections`.

### Per-Event Heal Modifications (gated locally)

Each event file checks `args.no_free_heals` directly so the changes apply with or without `-ruin`.

| Location | File / Function | Change |
|----------|-----------------|--------|
| Baren Falls free heal | `event/baren_falls.py` `remove_free_heal_mod()` | NOPs `Call $CACFBD` at `0xbc0b2-0xbc0b5`. |
| Collapsing House innkeeper | `event/collapsing_house.py` `no_free_heals_mod()` | NOPs the heal `Call` at `0xc5c9d-0xc5ca0` and the flash/SFX at `0xc5c95-0xc5c98`; rewrites dialog `0x08B3`. |
| Doma WoB Leader battle | `event/doma_wob.py` `end_mod()` | `Reserve(0xb9fd5, 0xb9fd8, ..., NOP())` removes `Call $CACFBD` (full heal). |
| Doma WoR post-Wrexsoul | `event/doma_wor.py` `doma_mod()` | NOPs the post-Wrexsoul heal at `0xb9802-0xb9805`. |
| Magitek 3 pre-crane | `event/magitek_factory.py` `crane_battle_mod()` | `Reserve(0xb40e1, 0xb40e4, ..., NOP())` removes the pre-crane full heal. |
| Vector heal hut NPC | `event/magitek_factory.py` `ruination_mod()` (called when `args.no_free_heals` alone — gate dropped from `args.ruination_mode` in commit 3acecb4) | NPC at `0xc9371` patched to branch into one-off heal subroutine that sets `event_bit.VECTOR_FULL_HEAL_USED` (`0x149`) on first use; subsequent talks dialog-only. `init_event_bits` clears the bit at start. |
| Phantom Train restaurant | `event/phantom_train.py` `restaurant_mod()` → `ruination_restaurant_mod()` | Replaces free meal with three priced choices (Cheap 10 GP / Filling 500 GP / Chef's Special 2000 GP) with random / risky / full-heal effects respectively. |
| Narshe school heal bucket | `event/narshe_wob.py` `limited_heals()` | Limits the bucket to `NUM_HEALS = 3` uses tracked via two new event bits `SCHOOL_LIMITED_HEALS_1` (`0x0ce`) / `SCHOOL_LIMITED_HEALS_2` (`0x0cf`) encoding 3/2/1/0 drinks. **No longer uses `NARSHE_CHECKPOINT` event word** (which conflicted with the "Complete Narshe Checkpoint" objective). Gated solely by `-nfh` (works without `-ruin`). |
| Thamasa inn pricing | `event/burning_house.py` `ruination_inn_mod()` | When `no_free_heals` is on, "strangers" path receives `1500 * INN_COST_MULTIPLIER` GP. The companion burning-house re-trigger patch (use `character_recruited(STRAGO)` instead of `MET_STRAGO_RELM`) stays unconditional inside `ruination_inn_mod` since it is part of ruination's hub architecture. |
| Returners / Figaro free inns | `modify_inn_costs()` (`event/free_heals.py`) | Replaces free sleep events with `RemoveGP` followed by branch into the original sleep code; included via `no_free_heals_mod`. |

### Notes / Caveats

- **Narshe school bucket bits**: encoded as `(SCHOOL_LIMITED_HEALS_1, SCHOOL_LIMITED_HEALS_2) = (1,1)=3, (1,0)=2, (0,1)=1, (0,0)=0`. Init in `init_event_bits` writes `(1,1)` whenever `args.no_free_heals` is set. Dialog IDs 1467-1470 (1471 reserved); 1462-1466 are reserved for ruination reform dialogs.
- **Vector heal hut**: The one-use restriction is gated by `no_free_heals` alone — the Vector heal hut exists in vanilla, so the patch is safe outside ruination. The container `magitek_factory.ruination_mod()` is still gated by `ruination_mode`; the heal-hut block inside it now checks `no_free_heals`.
- **Thamasa inn**: The `ruination_inn_mod()` call site in `event/burning_house.py` still requires `ruination_mode`; only the price-bump portion checks `no_free_heals` internally.
- **`BedHealCharacter` (opcode 0xa4)**: Defined in `instruction/field/custom.py`. Argument is `0x00..0x0F` for a specific actor or `0x31..0x34` for `PARTY0..PARTY3` (resolved via `$9DAD` in vanilla). Effects (mutually exclusive): dead → revive to 1 HP (no-op under `-permadeath`); alive + status → clear field status bytes `$1614`/`$1615`; alive + HP < max → +max/4 HP capped; alive + HP == max → +max/4 MP capped. Always emits A8 on exit and dispatches `JMP $9b5c`.
- **Recovery springs**: `phantom_forest auto recovery spring` reserve in `event/phantom_train.py` `add_gating_condition()` repurposes the spring tile for character-gating walking and is unrelated to `-nfh`.
- **Inn cost ordering**: `modify_inn_costs`/`modify_free_bed_heals`/`modify_recovery_springs` do not access door-map postprocessed data, so calling `no_free_heals_mod()` before the event mod loop (and before `postprocess_door_map`) is safe.
- **Coliseum fighter heal**: `remove_coliseum_heal` works by *not flagging* the fighter (NOP at `C2/2F83`), rather than editing the heal at `C2/27A8` itself — this keeps the heal for special-event installs (`C2/2F2F` → `C2/3023`). With the heal gone, sending a KO'd/petrified character into the Coliseum means they enter the match in that state.
- **Vector inn entry gate**: requires `N/4` GP (`= 250 * INN_COST_MULTIPLIER`) to rest at all; assumes `$1BE`/`NOT_ENOUGH_GP` is clear on NPC entry (same convention as the Returners/Figaro inn rewrites). Both redirects use trampoline `Branch`es from the original NPC/Take-GP sites, so the NPC pointer and the `CC/94E1` thief-leaving code are unchanged.

---

## entrance_door_patch must fall through (2026-04)

`entrance_door_patch` is the door-rando hook used by `event_exit_info.py` to inject a per-event check before the door's normal load logic. The returned event source is **prepended** to the caller's source by both consumption sites:

1. `shared_map_exit_event`: `wor_src = edp + [FadeLoadMap(...), Return()]`
2. `create_exit_event`: builds `src[:-1] + edp + src[-1:]` so the original terminal `Return()` still ends the script.

**The patch source must NOT end with `field.Return()`.** If it does, the trailing `Return()` short-circuits the caller's `LoadMap`/`FadeLoadMap`, leaving the underlying long exit to fire its vanilla `dest_map = 0x1ff` ("return to parent map"). The branch-taken path goes elsewhere via the `BranchIfAll`/`BranchIfEventBitClear` jump; the branch-missed path needs to fall through into the caller's load.

**Caught/fixed (2026-04)**:
- `event/mt_zozo.py` — Cyan's Cliff door 1204: missed branches sent the player back to the world map instead of Cyan's Cliff (commit `c23fb5e`).
- `event/doma_wob.py` and `event/mt_zozo.py`: trailing `field.Return()` removed from `entrance_door_patch` returns (commit `8a8cd0e`).

**Pattern (correct)**:
```python
@staticmethod
def entrance_door_patch(args):
    if args.character_gating:
        return [
            field.BranchIfAll([event_bit.FINISHED_X, False,
                               event_bit.character_recruited(CHAR), True], continue_addr),
            # NO Return() here — fall through to caller's LoadMap
        ]
    else:
        return [
            field.BranchIfEventBitClear(event_bit.FINISHED_X, continue_addr),
        ]
```

The `Local Character Gating` section above has been updated to reflect this; older copies in commit history still show the incorrect shape with trailing `Return()`s.

---

## Custom Opcodes Reference

Single source of truth for every opcode added by this codebase. Verified against source on 2026-04-25.

### Field opcodes (`instruction/field/custom.py`)

Vanilla field-event opcode table is at SNES `$C098C4`, 256 entries × 2 bytes. `_set_opcode_address(opcode, address)` patches one entry; the implicit Bank.C0 provides the high byte. Pattern: write ASM to Bank.C0, register via `_set_opcode_address`, set `_Instruction.__init__` to forward `opcode + args`.

| Opcode | Class | Purpose |
|--------|-------|---------|
| `0x66` | `MarkActivePartyAway` | Sets `PARTY_N_AWAY` bit, clears `character_available` for party members, decrements `CHARACTERS_AVAILABLE`. Idempotent. Fired by event tiles on branch door exits. |
| `0x67` | `RestoreActivePartyAvailable` | Clears `PARTY_N_AWAY` bit, restores `character_available`, increments `CHARACTERS_AVAILABLE`. Idempotent. Fired by hub entrance event when a party returns. |
| `0x68` | `RemapPartiesToFreeSlots` | Remaps `$1850` party assignments from SelectParties slots (always 1..count) to actual free slots. Uses `character_available` to distinguish new from away characters. |
| `0x69` | `UpdateWorldReturnToParentMap` | Map Shuffle / door rando: read parent map, update world bit (`$1E94` bit 4) to match, return to parent map. |
| `0x6d` | `SetParentWorld` | Map Shuffle / door rando: set the parent-world bit. |
| `0x6e` | `_InvokeBattleType` (internal — used by `field.InvokeBattleType`) | Invoke a battle with explicit type (e.g. `BattleType.PINCER`). |
| `0x6f` | `RemoveDeath` | Special command for events like Moogle Defense — clears the death status bit even with `-permadeath`. |
| `0x76` | `RecruitCharacter` | Recruit a single character (sets recruited + available bits). |
| `0x83` | `LoadEsperFound` | Load esper-found event word into A. |
| `0x8f` | `LongCall` | Bank-tagged subroutine call. **Overwrites the vanilla "learn all swdtech" opcode.** |
| `0x9e` | `SetYNPCGraphics` (in `instruction/field/y_npc/instructions.py`) | Set Y-NPC graphics for the `-y*` flags. |
| `0x9f` | `YNPCEffect` (in `instruction/field/y_npc/instructions.py`) | Trigger Y-NPC effect. |
| `0xa3` | `SetEquipmentAndCommands` | Copy equipment and commands from one character slot to another. |
| `0xa4` | `BedHealCharacter` | **`-nfh` only.** Per-character state-dependent heal. Argument: `0x00..0x0F` for a specific actor, or `0x31..0x34` for `PARTY0..PARTY3` (resolved via `$9DAD`). Effects (mutually exclusive): dead → revive to 1 HP (no-op under `-permadeath`); alive + status → clear `$1614`/`$1615`; alive + HP < max → +max/4 HP capped; alive + HP == max → +max/4 MP capped. Always emits A8, dispatches `JMP $9b5c`. |
| `0xa5` | `BranchChance` | Branch with given probability — field equivalent of `BranchProbability`. |
| `0xe5` | `LoadPartiesWithCharacters` | Load parties pre-populated with a list of characters (used by Branch Recruit setup). |
| `0xec` | `SetupBranchRecruit` (alias `SetupBranchPartySelect`) | Pre-recruitment hook for ruination branch recruits. Saves party_away_byte, restricts party-select pool to current party + new recruit. **First** (before reorganising party slots) JSRs a Bank.C0 subroutine that syncs every party's members to their visible leader's object position (render offsets `$02-$07` + tile/collision `$13-$14`), fixing the field party-swap "teleport" bug: when a party's leader is changed mid-field and the party walks away, a demoted member keeps a stale object position; re-promoting it (e.g. via the two-party swap menu) would redraw the party at the stale spot. No-op for already-synced members. See `_write_sync_party_member_positions`. |
| `0xed` | `FinalizeBranchRecruit` (alias `FinalizeBranchPartySelect`) | Post-recruitment hook. Restores party_away_byte saved by `SetupBranchRecruit`, recomputes `character_available` and `CHARACTERS_AVAILABLE`. |

**Other helpers in `instruction/field/custom.py`**:
- `_leader_finder_safe_store_mod()` (ruin-gated, called once at module load) — patches the two `STA $1850,Y` writes inside vanilla `C0/6F67` to range-check Y (`CPY #$000E / BCS .skip`). Avoids inventory corruption when a leader offset is a sentinel (`$07B0`/`$07D9`). See "SelectParties Inventory Corruption Bug & Fix".

### Vehicle-script opcodes (`instruction/vehicle.py`)

Vanilla vehicle-script opcode table is at SNES `$EE76FB`, 256 entries × 2 bytes. Opcodes E1-F2 are unused in vanilla (their entries dispatch to a no-op stub at `$EE74A4`). `_set_vehicle_opcode_address(opcode, snes_handler_addr)` patches one entry.

| Opcode | Class | Purpose |
|--------|-------|---------|
| `0xE1` | `BranchProbability` | Inline RNG roll → branch with given chance (0-255). Handler is lazily installed on first use; see the section below. |

### Battle-event opcodes (`instruction/battle_event.py`)

| Opcode | Class | Purpose |
|--------|-------|---------|
| `0x15` | `IncrementChecksComplete` | Increment the "checks complete" counter at end of battle. |

### Adding a new opcode

1. Pick an unused opcode. Field opcodes no event of the game uses: `0x4a`, `0x5b`, `0xe6`, `0xfc`. **Claimed since:** `0x4a` = `SaveAllFiles` (branch `final-boss`, 2026-12); `0xe6` and `0xfc` by the race branch; `0xa4` by `-nfh`. **`0xfd` is not free: it is `field.NOP`.** Left: `0x5b`. Vehicle: `0xE2-0xF2` unused.
2. Write the ASM body. Field opcodes typically end with `LDA #<size> / JMP $9b5c` (next command); vehicle opcodes end with `JMP $7093` (return to dispatcher).
3. Register: `_set_opcode_address(opcode, address)` (field/y_npc) or `_set_vehicle_opcode_address(...)` (vehicle).
4. Subclass `_Instruction` (or `_Branch`) and forward `opcode + args` via `super().__init__(opcode, *args)`.
5. **Update the table above.**

---

## BranchProbability vehicle-script opcode (0xE1) (2026-04)

Vanilla vehicle scripts (Bank EE, used by Lete River, Serpent Trench, ending sequence) have no random-branch primitive. Custom opcode `0xE1` (`BranchProbability(chance, destination)`, in `instruction/vehicle.py`) adds one.

**Format**: `E1 cc dd_lo dd_mid dd_hi` (5 bytes)
- `cc` — 1-byte chance 0-255. Branch is taken iff RNG byte `<` cc.
- `dd_lo/mid/hi` — 3-byte destination, encoded the same way as the existing `B0` conditional-branch destination (caller passes a ROM offset; handler adds `0xCA` to rebase to bank CA).

**Installation**: Lazy. The first `BranchProbability(...)` constructor in a build calls `_install_branch_probability_handler()` once, which:
1. Writes the handler ASM to Bank EE free space (memory/free.py declares 0x2eaf01-0x2eb1ff = SNES `$EEAF01-$EEB1FF`).
2. Patches the dispatch table entry at SNES `$EE76FB + 0xE1*2` to point at the new handler. Vehicle opcodes E1-F2 are all unused in vanilla (their pointer-table entries dispatch to a no-op stub at `$EE74A4`).

**Handler logic**:
1. `SEP #$20` to put A in 8-bit mode; fetch chance byte at script offset `$ED` into scratch DP `$58`.
2. Inline RNG (X-mode-safe variant of `c0.rng`): increment `$1F6D`, read `$C0FD00,X` after switching to X8.
3. `CMP $58 / BCC` to branch.
4. **Branch-taken**: rewrite script PC `$EA/$EB/$EC` from operand bytes (mirroring the tail of vanilla B0 at `$EE715F`), zero `$ED/$EE`, `JMP $7093`.
5. **Fall-through**: advance `$ED` past 4 operand bytes, `JMP $7093`.

**Use site**: `event/serpent_trench.py` `ruination_battles_mod` — first visit to a fixed battle is forced; subsequent visits use `BranchProbability(p, FIGHT)` so re-rides don't re-fight every encounter. Replaces an earlier field-mode pre-script + entry wrapper that had the same effect with much more code (commit `1c65837`).

---

## SET_PARTY_INTERACTION_POINTERS shared subroutine (2026-04)

`event/ruination.py` exports `SET_PARTY_INTERACTION_POINTERS` — the SNES address of a Bank.CA subroutine that re-binds every recruited character's NPC talk event to its corresponding party-interaction script. Populated by `create_party_interaction_scripts()` (which runs **before** the event mod loop, so it's available when individual events build their own scripts).

**Why it exists**: Field RAM NPC pointers (`ChangeNPCEventAddress`) are not preserved in saves. Whenever the player loads a saved game and enters a hub-adjacent map, every recruited character's NPC needs its talk-event pointer re-applied. The shared subroutine consolidates the per-character `ChangeNPCEventAddress` calls so callers don't inline them.

**Two consumers**:
1. `event/narshe_wob.py` Narshe school entrance event: `field.Call(SET_PARTY_INTERACTION_POINTERS)` after `RestoreActivePartyAvailable`.
2. `event/esper_world.py` `cleanup_esper_world()`: assigns `SET_PARTY_INTERACTION_POINTERS - EVENT_CODE_START` as the entrance event for the three repurposed esper-world maps (only in ruination mode; non-ruin uses a bare `Return` at `0x5eb3`).

**Pattern when adding new consumers**: Import lazily inside the method (not at module top) — `from event.ruination import SET_PARTY_INTERACTION_POINTERS`. Reads happen during event mod, after `create_party_interaction_scripts()` has populated it. If used as an `entrance_event_address`, subtract `EVENT_CODE_START`; if invoked from event source, use `field.Call(SET_PARTY_INTERACTION_POINTERS)`.

---

## Y-Party-Switch Disable Shared Subroutines (2026-06)

`event/ruination.py` exports `DISABLE_Y_PARTY_SWITCH` and `RESTORE_Y_PARTY_SWITCH` — the SNES addresses of a pair of Bank.CB subroutines that save-and-disable, and restore, the `ENABLE_Y_PARTY_SWITCHING` event bit. Both are populated by `create_y_party_switch_subroutines()`, which runs **before** the event mod loop (in `event/events.py` `mod()`, in the same `args.ruination_mode` block as `create_party_interaction_scripts()`), so the addresses are available when individual events build their scripts.

**Why it exists**: Several ruination-mode events make dynamic map edits that get reset — breaking or softlocking the event — if the player presses "y" to switch parties mid-scene. Each such event disables y-party switching when its scene begins and restores it at the end. `DISABLE_Y_PARTY_SWITCH` saves the current `ENABLE_Y_PARTY_SWITCHING` value into the `SAVED_Y_PARTY_SWITCHING` event bit (`0x0bb`) then clears `ENABLE`; `RESTORE_Y_PARTY_SWITCH` reads `SAVED` back into `ENABLE`. The protected scenes never overlap, so a single pair of subroutines and a single save bit serve all of them. Both subroutines end in `Return`, so they work either as a `field.Call` target or directly as a map-event tile script.

**Five consumers** (all ruination-only):
1. `event/doma_wob.py` `enter_exit_functions_mod()`: `field.Call(DISABLE_Y_PARTY_SWITCH)` at the start of `enter_event_function` (siege scene begins), `field.Call(RESTORE_Y_PARTY_SWITCH)` in `exit_function` (after the boss is defeated).
2. `event/fanatics_tower.py` `ruination_mod()`: assigns `DISABLE_Y_PARTY_SWITCH - EVENT_CODE_START` / `RESTORE_Y_PARTY_SWITCH - EVENT_CODE_START` as the `event_address` of two map-event tiles on maps `0x16a` / `0x16b` (entry/exit).
3. `event/floating_continent.py` `escape_mod()` and `map_shuffle_mod()`: `field.Call` the disable on landing and the restore on each of the three exit paths.
4. `event/narshe_moogle_defense.py` `event_start_mod()` / `after_battle_mod()`: `field.Call` the disable before the battle and the restore after victory.
5. `event/imperial_camp.py` `leo_and_chasing_kefka_mod()` / `restore_y_party_switch_src()`: `field.Call` the disable in the activation tile script (the "player jumps in front of kefka" scene that activates the camp, guarded by `BRIDGE_BLOCKED_IMPERIAL_CAMP` so it only fires once), and the restore in each of the three reward-finish blocks (`character_mod` / `esper_mod` / `item_mod`).

**History**: Originally each event wrote its own private copy of the two subroutines (and Moogle Defense used a raw magic bit `0x1ca` instead of the named `SAVED_Y_PARTY_SWITCHING`). Consolidated into the single shared write in 2026-06.

**Pattern when adding new consumers**: Import lazily inside the method (not at module top, to avoid circular imports) — `from event.ruination import DISABLE_Y_PARTY_SWITCH, RESTORE_Y_PARTY_SWITCH`. Reads happen during event mod, after `create_y_party_switch_subroutines()` has populated them. If used as an `event_address`/`entrance_event_address`, subtract `EVENT_CODE_START`; if invoked from event source, use `field.Call(...)`. Mirrors the `SET_PARTY_INTERACTION_POINTERS` convention above.

---

## Branch Area Detection for Narshe Clues (2026-04)

The Narshe school NPC clue scripts read `args.ruination_areas_used` (a `dict[area_name, branch_id]`) to tell the player which areas are on which branch. **Do not source this dict from `ruin_map.AreasUsed`** — use `ruin_map.compute_actual_areas_used()` instead.

**Why**: `AreasUsed` records which branch an area was *distributed* to, but two failure modes can cause the recorded branch to hold none of the area's rooms:
1. **Distribution skips already-claimed rooms**: When `forced_same_branch`, shared rooms, or `CHARACTER_AREAS['ALL']` placed an area's rooms in another branch first, the later distribution still tags itself as "the" branch for that area.
2. **Added but unreachable**: `finalize_map` only guarantees the hub has no dangling exits. Non-hub rooms can remain unconnected; counting `branch.all_rooms_added` would credit those.

**Implementation** (`event/ruination.py` `compute_actual_areas_used`):
- For each branch, find its hub node (id contains `'ruin_hub_'`); use the hub's compound id (joined by `_` via `compress_loop`) as a substring oracle.
- A room `R` is reachable iff `_R_` is a substring of the bracketed hub id. Underscore boundaries avoid false positives (e.g. 78 vs 278, 501 vs 1501) and handle ids that contain underscores (`share_east`, `ruin_hub_0`).
- For each area in `RUIN_ROOM_SETS`, count reachable rooms per branch; pick the branch holding the most.
- Skip areas with zero reachable rooms across all branches.

**Branch selection weighting** (`event/ruination.py` generation loop, commit `6fb1624`): To avoid one branch staying a stub while the other two grow long, viable branches are picked with weight `1 + total_rewards_found - branch_rewards_found[b]` (always `>= 1`). `branch_rewards_found` is incremented after each successful reward placement.

---

## Persistent Event State Across Reloads (2026-04)

Several ruination-mode events need post-defeat state to persist when the player saves and reloads. The pattern is: **clear or set the relevant event bit(s) on init, then update them in-event when the trigger fires**, so reloading doesn't replay the event.

### Burning House Fireballs (commit `54e05b4`)

Each of the 12 fireball NPCs in the burning house has its own visibility bit (`0x3a1-0x3ac`). On init, all 12 bits are **set** so the fireballs appear; the back half of each fireball event is replaced with a `Call` that **clears** that fireball's bit when defeated. Only 75% of fireballs clear per defeat (commit `df47838`/`0e4a363` — the original probability was inverted).

This adds 12 `SetEventBit` writes (24 bytes) to the shared `init_event_bits` buffer. The buffer was bumped from 400 → 450 bytes in ruination mode (`event/events.py`, commit `298736b`) to accommodate. **Add more init writes carefully** — overflow throws an allocator error.

### Kefka Tower Switches (commits `2604cc8`, `d62cda7`, `bb6e1ce`)

The KT left/right switch event bits (`KEFKA_TOWER_LEFT_SWITCH`/`KEFKA_TOWER_RIGHT_SWITCH`) are **cleared** on `init_event_bits` so the switches start unpressed regardless of vanilla pre-state. The clear-bit event tiles wrap their `ClearEventBit` call in the standard step-debounce pattern using multipurpose bit `0x1b5` (cleared every step):

```
ReturnIfEventBitSet(0x1b5)
ClearEventBit(<switch bit>)
SetEventBit(0x1b5)
Return
```

In-place patching of the existing scripts is preferred over rewriting them (commit `d62cda7`).

### Minecart (commit `5e85dbb`)

In dungeon-crawl/ruination modes the minecart event exit (CC/8022) can be revisited. A 4-byte hook at CC/80A8-CC/80AB routes through a check/set block: first pass replays the displaced PlaySong+SetEventBit bytes; subsequent passes branch over the ride to CC/80B9 (the LoadMap, which `Transition` has already patched to the new destination). `event_bit.DEFEATED_NUMBER128` (`0x06d`) is the gating bit. Hook footprint is disjoint from `number128_battle_mod`'s reserve at CC/80AD-CC/80B0. `MagitekFactory.minecart_mod` uses `Branch` (not `Call`) for the revisit hook (commit `ba450c3`); the post-ride event-bit block runs on revisit too (commit `5bccfe3`).

---

## Debug Output Routing (`-debug` vs `-debug-verbose`) (2026-04)

`log/verbose.py` `vprint()` is the canonical helper for debug logging in the door randomizer and ruination code. It routes based on flags:
- `-debug` (`args.debug`) — prints to stdout.
- `-debug-verbose` / `-dv` (`args.debug_verbose`) — appends to a temp file that joins the spoiler log.
- Neither — `vprint` is a no-op.

**Don't** wrap `vprint(...)` calls in `if self.verbose:` — the no-op handling is built in. **Don't** use raw `print()` for diagnostic output: it leaks to stdout whenever `-debug` is set, even without `-dv`. The fix in commit `85b1703` replaced `print()` with `vprint()` in `data/map_exits.py` `patch_exits()` and removed the redundant `Doors.verbose` instance attribute (replaced with a property that delegates to `verbose.is_enabled()`).

When introducing new debug output, prefer `vprint(...)` and let the user's flag choice decide where it goes.

---

## Ruination Mode — Dialog ID Reservations (2026-05)

Ruination mode repurposes a contiguous block of vanilla dialog IDs that belong to the Maduin/Madonna esper-world conversation (dialog 1424-1496, hex `$0590-$05D8`). 
That conversation is part of the WoB intro and **never plays in ruination mode**, so the IDs are safe to overwrite. 
Several systems claim slices of this block independently, and `dialogs.set_text(id, ...)` happily clobbers an ID written earlier — there was no allocator. 

**UPDATE 7/23/26:** an allocator was added to `data/dialogs/dialogs.py`. The method `allocate_dialog(text_str)` returns the next dialog_id from the range (1424-1496), including throwing an error if the list runs out.  To use it:
```
new_id = dialogs.allocate_dialog("This text will display in-game!<end>")
```

Here's the old reservation table in case you need to check it:

### Maduin/Madonna Block — Reservation Table

| Dialog IDs (hex) | Decimal | Owner | Variable / purpose | File | Gated on |
|---|---|---|---|---|---|
| `$0590` | 1424 | ruination start | `ruination_start_1` ("After Kefka broke the world…") | `event/ruination.py` `ruination_start_game_mod` | `-ruin` |
| `$0591` | 1425 | ruination start | `ruination_start_2` ("This new world is dark…") | `event/ruination.py` `ruination_start_game_mod` | `-ruin` |
| `$0592-$05B4` | 1426-1460 | warp points | `WARP_DIALOG_IDS` (35 IDs = 1 esper-world prompt + 2 per warp point × 17 points) | `data/warps.py` (`WarpPoints.mod`, called from `event/events.py`) | `-ruin` |
| `$05B5` | 1461 | -nfh Figaro inn | `FIGARO_DIALOG_ID` (paid Figaro Castle rest dialog) | `event/free_heals.py` `modify_inn_costs` | `-nfh` |
| `$05B6-$05BA` | 1462-1466 | school reform | `NARSHE_DIALOG_IDS` (reform / how-many-parties dialogs) | `event/narshe_wob.py` `ruination_mod` | `-ruin` |
| `$05BB-$05BE` | 1467-1470 | -nfh limited heals | `empty_id` / `one_id` / `two_id` / `three_id` (school bucket prompts) | `event/narshe_wob.py` `limited_heals` | `-nfh` |
| `$05BF-$05C1` | 1471-1473 | ferry flavor | `FERRY_FLAVOR_DIALOG['SouthFigaro' / 'Nikeah' / 'Albrook']` | `event/ruination.py` `_ferry_install_enabled` | `-ruin` |
| `$05C2-$05C4` | 1474-1476 | -nfh Vector inn | `VECTOR_NO_ROOM_DIALOG_ID` (1474, "No room for yeh!"), `VECTOR_STOLEN_HALF_DIALOG_ID` (1475, "<N/2> GP stolen!"), `VECTOR_STOLEN_QUARTER_DIALOG_ID` (1476, "<N/4> GP stolen!") | `event/free_heals.py` `modify_vector_inn` | `-nfh` |
| `$05C5-$05C7` | 1477-1479 | **free** | — | — | — |
| `$05C8-$05D7` | 1480-1495 | -nfh recovery springs | `SPRING_DIALOG_BASE` reservation (1 drink prompt + 1 result per spring area; currently uses 1480-1482, range reserved) | `event/free_heals.py` `modify_recovery_springs` | `-nfh` |
| `$05D8+` | 1496+ | **out of block** | Vanilla "What's happening in Narshe?" dialog runs here — do not claim. | — | — |

### Other Vanilla Dialogs Repurposed by Ruination Mode

These claims live outside the Maduin block. They overwrite vanilla dialogs whose original event paths are unreachable in ruination mode (e.g. the WoR airship console, the chocobo stables, the WoR ferry sailors), so collisions there are safer — but still worth knowing about.

| Dialog ID(s) | Owner | File | Notes |
|---|---|---|---|
| `0x0113` (275) | Jidoor chocobo | `event/ruination.py` `disable_chocobo_stables` | "The chocobos won't go outside anymore." |
| `0x0258` (600) | Narshe info NPC | `event/narshe_wob.py` `ruination_mod` (`info_id`) | Reform-school welcome / how-to text |
| `601` | Narshe water shortage | `event/narshe_wob.py` `ruination_mod` | Water-supply rep dialog |
| `602-610` | Narshe school clue NPCs (3 branches × 3 clues) | `event/narshe_wob.py` `ruination_mod` | Per-area clue text from `compute_actual_areas_used()` |
| `0x032A`, `0x032C`, `0x0785` (810, 812, 1925) | Ferry prompts | `event/ruination.py` `_ferry_install_enabled` (`FERRY_PROMPT_DIALOG`) | Vanilla SF / Nikeah / Albrook (Leo cargo) ferry NPC dialogs |
| `0x0507` (1287) | KT statues/entrance choice | `event/kefka_tower.py` `entrance_landing_mod` | "(Statues)/(Entrance)/(Not just yet)" |
| `0x050D` (1293) | "There's no returning…" | `event/airship.py` `controls_mod`, `event/sealed_gate.py` `ruination_mod`, `event/esper_mountain.py` `ruination_mod` | Shared text for all three KT terminuses |
| `0x050E` (1294) | "Three parties needed…" | same three sites as 1293 | Shared text |
| `0x0523` (1315) | `fly_wor_fc_cancel_dialog` | `event/airship.py` `controls_mod` | Falcon WoR-FC console rewritten for ruination |
| `0x0526` (1318) | `fly_wor_cancel_dialog` | `event/airship.py` `controls_mod` | Falcon WoR console rewritten for ruination |
| `0x0528` (1320) | `PARTY_INTERACT_CHOICE_DIALOG` | `event/ruination.py` `create_party_interaction_scripts` | Vanilla "Change party members?" repurposed for the join/swap/nothing menu |
| `0x055A` (1370) | -nfh Vector inn theft (`VECTOR_STOLEN_FULL_DIALOG_ID`) | `event/free_heals.py` `modify_vector_inn` | Vanilla "1000 GP stolen!" → "<N> GP stolen!" (full-amount case). Half/quarter cases use 1475/1476 in the Maduin block. Gated on `-nfh`. |
| `0x0666`, `0x0667` (1638, 1639) | KT entry prompts | `event/sealed_gate.py`, `event/esper_mountain.py` ruination_mods | "Enter Kefka's Tower? There's no going back." |
| `0x068B`, `0x068D`, `0x068F`, `0x0690` | Mog/Gau/Gogo/Umaro airship quotes | `event/ruination.py` `create_party_interaction_scripts` (`CHARACTER_AIRSHIP_DIALOG_IDS`) | Per-character party-interaction dialog |
| `0x08D0`, `0x08D2`, `0x08D8`, `0x08D9` (2256, 2258, 2264, 2265) | Mobliz "you're not gonna take…" | `event/mobliz_wor.py` (ruination branches) | Replaces character or esper item name |
| `0x0B8E` (2958) | SF / Nikeah chocobo | `event/ruination.py` `disable_chocobo_stables` | Shared dialog with Nikeah |
| `0x0B94-0x0B9D` (2964-2973) | Terra/Locke/Cyan/Shadow/Edgar/Sabin/Celes/Strago/Relm/Setzer airship quotes | `event/ruination.py` `create_party_interaction_scripts` (`CHARACTER_AIRSHIP_DIALOG_IDS`) | Per-character party-interaction dialog |
| `0x0BA6` (2982) | KT "need more allies" | `event/kefka_tower.py` `entrance_landing_mod` | — |
| `0x0BCF` (3023) | KT objectives-incomplete | `event/kefka_tower.py` `final_kefka_access_mod` | — |

### Lessons (after the Albrook ↔ KT-warp clobber, 2026-05)

- **Order matters when two systems write the same range.** `WarpPoints.mod()` runs early in `Events.mod()`; `fix_ferry_connections` runs later, so any ferry overlap silently overwrote the warp prompts. Symptoms surfaced as warp dialogs containing ferry text at runtime.
- **No allocator.** `dialogs.set_text(id, …)` is a raw write — there is no "is this ID already claimed?" check. Document the reservation here whenever you grab a new slot.
- **Pick from the documented free range.** `1471-1479` is the current free band inside the Maduin block. If you need a contiguous run larger than 9, expand into the trailing reservation deliberately and update this table.

---

## Floating Continent Tube-Maze Randomizer (2026-06)

Self-contained, **ruination-only** randomization of the Floating Continent (map `0x18A`) tube maze. All of it lives in `event/floating_continent.py` (module-level `_FC_*` data + `_fc_reachable`/`_fc_randomize_maze`, and the `FloatingContinent.ruination_tube_maze_mod()` method, called last in `mod()`). The player still enters at FC1 (falling in) and exits via FC8 (to the Atma/statues area), but the route is shuffled.

### Model

- **12 tube endpoints** paired into 6 bidirectional connections; **4 buttons** (FCa–d) assigned, as a bijection, to **4 locks** {Fixed1-2 wall FC2↔FC3, Fixed3-4 wall FC3↔FC7, Fixed5-6 wall FC3↔FC5, Tube9 reveal}. `_fc_randomize_maze` retries random matchings until a keys-and-locks fixed point (`_fc_reachable`) shows every room reachable from FC1 **and** FC8 reachable fresh from the Save Room's partner room (a save detour reloads the map and resets the locks). Constraints: no two tubes in the same room pair; never pair Tube9 with Tube12. 0 failures over 5000 seeds.
- Tube positions / open-close subroutine addresses / event-tile ranges are in `_FC_TUBES`; buttons in `_FC_BUTTONS`; locks (with reset-on-map-load bits + camera-pan targets) in `_FC_LOCKS`.

### Gotchas worth remembering (these caused real bugs)

1. **Scripted entity moves collide with terrain — never walk the party across the map.** The vanilla tube transit moves the hidden *party* along a clear vanilla corridor; on a randomized route that path crosses walls and the move jams (party stranded on the wrong tile) or hard-locks the event (`WaitForEntityAct` never completes — "camera freezes, exit never happens"). Fix: `HoldScreen`, pan the **CAMERA** (object `0x30`, which ignores terrain), then `SetPosition` the hidden party straight onto the destination tile, then `FreeScreen` + exit animation. See `tube_transition`.
2. **The exit animation belongs to the tube being EXITED.** Every tube emerges *down* (vanilla slide-out `CAD577`, hops in place at dst+2) **except Tube11**, which emerges *up* (jump up 3 to dst-1, reconstructed from its vanilla save-room return `C2 C6 DD 88`). Getting this backwards softlocks the party on an unwalkable tile. See `exit_sequence(dst)`. On the Save Room return, the LoadMap camera must centre on where the party *ends* (`dst-1` for Tube11, else `dst+2`).
3. **`$1B5` (`$1EB6` bit 5) is a universal "run once per map visit" scratch bit**, set+checked in hundreds of events and cleared on every map load. The Save Room round trip is rebuilt around it verbatim — only the FC-side LoadMap coords + tube graphics are substituted (`x_to_save`/`save_to_x`).
4. **`event_bit.multipurpose_map(i)` → `0x1f0+i` are "cleared on map load."** The four lock/reveal bits use these (the vanilla FC switch bits `$1F6–$1F9` already are), so the layer-2 walls — which also reset on reload — stay in sync with their bits. Don't use a permanent bit here or a reload desyncs wall vs. bit and softlocks.
5. **`MoveDiagonal` (opcodes A0–AB, 1:1 / 1:2 / 2:1) is already fully implemented** in `instruction/field/entity.py` as `MoveDiagonal(dir1, dist1, dir2, dist2)`. `pan_path(dx,dy)` uses it for a near-straight, symmetric camera pan (diagonal run split around a central linear/diagonal run), which also makes rides take `~max(dx,dy)` time instead of the L-shape's `dx+dy`.
6. **`save_point_hole_mod` overlaps Tube12's event** (`0xad951–0xad95c` ⊂ `0xad940–0xad979`); it early-returns under `args.ruination_mode`, and the light-deletion it did is folded into `save_to_x`.

### Reusing vanilla code space (best practice for limited free ROM)

`ruination_tube_maze_mod` reclaims the superseded vanilla tube/button **event bodies** rather than burning fresh free space:
1. After the `Read` snapshot block (tubes 9/10 inline graphics + Save Room bytes — all *inside* ranges about to be freed), `Free(...)` every `_FC_TUBES`/`_FC_BUTTONS` `"range"` (~832 bytes). The open/close, slide-in/out (`0xad566`/`0xad577`) and wall subroutines those events *called* live outside these ranges and are kept — the new code still calls them by address.
2. Write the new (more compact) animations with `Write(Bank.CA, …)`; the allocator packs them into the reclaimed space first and spills into ordinary free space only when it runs out. Net cost dropped from ~1050 bytes of free space to ~255.
3. **Re-point the event tile directly** instead of stamping a `Branch` over the vanilla entry: `event = self.maps.get_event(map_id, x, y); event.event_address = new_code.start_address - EVENT_CODE_START` (`EVENT_CODE_START = 0xA0000`; see `instruction.event`). Tube12's tile is on the Save Room map `0x166`, all others on `0x18A`. This is the same convention `event/switchyard.py` and `data/maps.py` use.

## Kefka's Tower Lane Randomizer (`-rkt`) (2026-06)

Self-contained, **ruination-only** randomization of the three lanes of Kefka's Tower (the `KT*` rooms in `data/rooms.py`). Flag `-rkt` / `--ruin-kefka-tower` (`args/doors.py`). All logic lives in `event/ruination.py`: the `ruination_map._randomize_kefka_tower()` method plus `KT_*` class constants. Wiring: `ruination_map.__init__` calls it once (`self.kt_lane_map = self._randomize_kefka_tower()` when the flag is set), and `generate_map_with_characters` injects the result into the global door/trap map near the end (`map[0].extend(kt_lane_map[0]); map[1].extend(kt_lane_map[1])`), right after the isolated-maze injection. Returns `[[door pairs], [trap→pit pairs]]`, or `None` to fall back to the vanilla KT layout.

### Why it drives the real network walk (not random matching, like Dream Maze)

KT's door graph is **deliberately sparse** — ~28 two-way door-edges across ~34 door-bearing rooms — so a lane **cannot be connected by doors alone**; connectivity also depends on the one-way conveyor/pipe **traps** and the two key-gated **platforms**. The first cut used the Dream-Maze approach (random door↔door / trap→pit matching + verify); it reliably produced *completable* layouts but connected *every* room only **~0.012%** of the time, orphaning bosses/switches onto islands. The fix drives the **same constructive solver the ruination branches use** — `data.walks.Network.connect_network` — once per lane.

### The coupling (why lanes can't be solved independently of keys)

Two switches couple the lanes: pressing `KTb8` sets key `KT1`, pressing `KTc10` sets key `KT2`. Each key unlocks a **forced crossing** in *another* lane: `KTa5a↔KTa5b` (switch platform `1565↔1566`, needs `KT1`) and `KTa8a↔KTa8b` (broken stairs `1567↔1568`, needs `KT2`). Once unlocked, both crossings are walkable in either direction (confirmed in game by Hans, 2026-09). Hand-set design constants: `KT_ENTRIES`, `KT_FINALS`, `KT_BOSSES`, `KT_MAX_SPLITS = 400`. Everything about the crossings is **derived from room data** by `derive_tower_tables()` (2026-09): `KT_CROSSINGS` (`(a, b, keys, two_way)`: the locked elements of tower rooms joined by a forced connection; two-way when the pair is door-range, one-way when trap->pit, decided by the walk's own `WorldModel._element_kind`), `KT_FORCED`, `KT_PLATFORM_IDS`, `KT_KEY_ROOM` (tower rooms' key slots) and `KT_KEYS`. Malformed data (an unpaired locked element, a forced partner outside the tower locks, a door paired with a pit, a key no room grants) raises `ValueError`. To change a crossing, edit `data/rooms.py` / `forced_connections` - never a table in `kefka_tower.py`.

### Three-phase design (propose → verify, in a retry loop, up to `KT_MAX_SPLITS`)

1. **`split_lanes()` — partition + cheap *necessary* filter.** Randomly assigns every KT room to one of three lanes (one entry + one ending each; the two `KT_CROSSINGS` pairs kept atomic so a crossing never spans lanes). Rejects (`None`) any partition where a lane has unequal traps≠pits, an odd door count, or >2 of the 4 bosses. Fast pre-filter only — *not* sufficient.
2. **`connect_lane(lane)` — drive the walk (optimistic).** `Network(list(lane))` → **apply every key in `KT_KEYS`** (`KT1`, `KT2`; see gotcha 2) → `ForceConnections(KT_FORCED)` → `attach_dead_ends()` → `active` = room with the most exits → `connect_network()`. Catches the walk's failure-raise and returns `None` (→ re-roll). **Strips `KT_PLATFORM_IDS` from the returned map** (gotcha 2). The walk is deliberately optimistic — it treats both platforms as open and ignores key timing.
3. **`verify()` — the ground truth (honest), via a joint state-space.** The three lanes are physically disjoint; their *only* coupling is the **global, monotonic keychain** (pressing `KTb8`/`KTc10` sets `KT1`/`KT2`, opening a gated crossing that may be in a different lane). The player drives all three parties asynchronously and switches between them freely, so verify models the true dynamics as a search over joint states **`(roomA, roomB, roomC, keychain)`**:
   - a move steps **one** party along a door (two-way), a trap (one-way), or a gated crossing (two-way, only if its key is already held);
   - a party standing on a switch room may add that key to the shared keychain (permanent — it never shrinks).

   Forward-BFS the reachable joint states from the three entries, then accept iff **(a)** every room is occupied by its lane's party in some reachable state (no orphans — all bosses/switches reachable) **and (b)** from EVERY reachable state the players can still herd all three parties onto their endings (reverse-BFS the all-at-endings goal over the forward edges; require it covers the forward set). The state space is tiny (product of lane sizes × 4 keychains ≈ a few thousand; verify ≈ 10 ms).

The soundness argument is the **optimistic-generator / pessimistic-verifier split**: the walk only proposes (treating both platforms as open); `verify` re-checks under the *true* asynchronous-party / key-timing semantics, so a layout ships only if no situation the player could reach is a dead end.

**Why the old single-flood check was wrong (the bug that prompted this, 2026-06).** verify originally did a key-collecting reachability *fixpoint* (flood from entries, add keys as rooms become reachable) plus a "no one-way strand" pass that assumed **both keys already held**. That pass is too optimistic: it cannot see a party that rides a one-way into a pocket whose only exit is a gated crossing whose key it can *no longer collect* (e.g. the key is in that party's own lane but now upstream of the one-way it just took). Measured on 150 fully-connected candidates, **11/29 layouts the old check accepted were actually softlockable** — the new joint check rejects exactly those and is strictly stronger (0 cases where it accepts something the old check rejected). The expensive joint BFS is affordable because it runs only on the rare candidate whose three lanes all connected; ~0 fallbacks remain within `KT_MAX_SPLITS = 400` (median ~0.6 s, max ~3.6 s per build).

### Gotchas worth remembering (these caused real bugs)

1. **`ForceConnections` must always be called**, even for a lane with no platform — it initialises `Network.protected` (which is `None` otherwise). Skipping it makes `connect_network` crash with `'NoneType' object is not iterable` when it filters against `self.protected`.
2. **The platform traps live in `room_data` *locks*, not in the door/trap slots**, so they are invisible to the walk until unlocked — hence the up-front `apply_key('KT1'/'KT2')`, which lets the walk *use* the platforms for connectivity. They must then be **stripped** from the output: `1565–1568` are vanilla map features, **not writable ROM exits**, and re-enter only as *gated* edges inside `verify`. (Also why `room_of` — built from slots `[0]/[1]/[2]` — does **not** contain them; don't filter `KT_FORCED` through `room_of`.)
3. **Suppress verbose during the search.** The walk is extremely chatty and far slower with logging on; the search toggles `log.verbose._to_stdout/_to_file` off around the loop and restores them in a `finally`, then logs the *chosen* layout. Under `-debug` an unsuppressed search would emit hundreds of pages.
4. **Latent walks.py bug fixed here:** `Network.connect_network`'s verbose "Invalid network state" branch did `vprint(k.id, …)` where `k` is already a string room-id (→ `AttributeError`). The KT search is the first caller to exercise that path heavily; fixed to `vprint(k, …)`.

### Validation

Integrated method across 40 seeds (joint-verifier): **0 fallbacks, 0 invalid-or-softlockable layouts** (checked by an independently-written joint dead-state detector — all rooms reachable AND 0 dead states), median 0.60s (p90 2.71s, max 3.64s). Full `-ruin -rkt` ROM compiles (several seeds): every KT room reachable, every door/trap/pit used exactly once, no self-loops, no platform-id leakage into written exits.

**Regression and fix (2026-09): walk and verify must agree on the crossings.**
Commit `9bd584c` (2026-07-08) moved the platform ids from the trap range
(2182-2185) into the door range (1565-1568), because the crossings behave as
doors. From then on the lane walk treated each crossing as a two-way forced
door pair, but `verify()` still modelled it as one-way `a -> b`, so every
layout that used a crossing backwards was rejected. Vanilla fallbacks went
from 0/200 (legacy, 2026-06-09) to 16/200 (legacy, just before cutover) and
18/200 (v2, through 2026-09); bisected on the legacy engine to `9bd584c`.
Fix: `verify()` adds the reverse gated edge (two-way once its key is held),
and a follow-up commit derives every crossing table from room data so the
walk and `verify()` read one definition.
Result 0/200 fallbacks and the 200-seed sweep drops from 191 s to 28 s;
`tests/doors/test_ruin_submaps.py` now asserts 0/20 fallbacks. Lesson: a
data edit that changes an element's KIND (trap vs door) changes the
planner's semantics; any separate verifier must change with it.

**Open caveat:** several KT "rooms" share one physical SNES map (e.g. `KTa5a`/`KTa5b`/`KTb8` on `0x124`; many outdoor rooms on `0x14E`). The model is purely logical (room graph); whether parties can *physically* walk between lane regions on a shared map is map geometry the randomizer doesn't capture — worth a playtest on a generated ROM.

## Narshe Battle Exclusion + Ruination Boss Budget (2026-07)

The "Narshe Battle" check (room 22, Kefka @ Narshe, listed UNGATED in
`ROOM_REWARD`) is **deliberately unclaimable** in ruination: room 22 appears
in no `RUIN_ROOM_SETS` area, so its check is never registered during map
generation and is always backfilled as a dead check by events.py. Two
reasons (HansGR, 2026-07):

1. **Mirrored-map avoidance.** The check plays on Narshe Snowfield **WoB**,
   which mirrors the Narshe Snowfield **WoR** map already used for both a
   warp point and a dragon. Ruination avoids mirrored maps. It *could* be
   mirrored unobtrusively the way Opera House is (the WoR dragon only
   available after the WoB check completes), but the entry doors and the
   warp point would then need special logic choosing which map (WoB/WoR) to
   send the player to based on check completion.

2. **The unique-boss budget is spent.** Ruination uses every unique boss,
   including three transpositions: Doom Gaze → KT airship entry;
   Ultros 4 → Sealed Gate; **Narshe Battle → Ferry Boss**. Including the
   Narshe Battle check would require duplicating a boss or removing a
   transposition — both rejected.

**Guidelines if inclusion is ever attempted:** (a) add room 22 to a
Narshe-area room set; (b) implement Opera-House-style WoB/WoR mirroring
with completion-dependent routing for the Snowfield entry doors and the
warp point; (c) find the check a boss — either a new duplicate or by
unwinding the Ferry Boss transposition (which then needs its own boss).

## Ruination Esper-Capacity Corner (High Esper Counts) (2026-07)

Found by the 2026-07 v2 exercise (`tools/ruin_stress.py`), shared verbatim
with legacy. At extreme requested-esper counts (≥18, especially 27), plans
fail at rates up to ~48% whole-plan (derived) with `no-checks-left` /
`stuck-no-reserve`. Root causes:

1. **Pre-plan capacity overcount**: `pre_plan_character_acquisition` counts
   esper-capable slots in planned areas WITHOUT the `REWARD_OWNERS` filter.
   Checks owned by never-planned characters are permanently unclaimable, so
   believed capacity exceeds true capacity; plans die at N−1 espers with
   every claimable check spent.
2. **No esper-forcing rule**: only the last character-capable slot is
   forced (`process_rewards`); an item/character draw near the esper
   boundary can waste a needed esper slot.
3. At 14 requested characters the reserve pool is empty by construction,
   so stuck branches have no rescue (`stuck-no-reserve`).

Empirically (27 espers): pre-plan extension pulls a mean of 10.1/14
characters into the game regardless of the requested count (min 8, max 12,
~34/47 checks claimed) — the esper demand, not the character request,
determines the roster. Defaults (≤9 espers) have ample slack and are
unaffected (0/1000 whole-plan failures).

**Status: accepted for now** (fringe config; it builds, retries recover
most seeds). **Sanctioned future fix** (HansGR, 2026-07), if the failure
rate ever matters:

- Force a CHARACTER when it is the last character-capable slot and we do
  not have enough characters, OR we do not have enough total slots left to
  deliver all required espers (character areas are what add slots).
- Force an ESPER (never an item) once the character count is satisfied and
  the number of claimable slots remaining equals the number of espers still
  required — from then on every remaining slot must be an esper.
- Additionally, pre-plan should count only owner-satisfiable slots
  (owners ⊆ party ∪ planned) and keep planning characters until TRUE
  capacity suffices.

Implementation sites: `doors/plan/ruination/growth.py` `_choose_kind` /
`process_rewards` (forcing) and `_pre_plan` (capacity count); legacy
equivalents in `event/ruination.py` if ever backported.

## Post-Rewrite Structural Review + Commentary Sweep (2026-07)

The review pass after V2 completion (HISTORY.md milestone 22; commits
`06b1c88`…`931596a` + the commentary sweep). This section records the
doctrine those commits put in force and the deliberate non-fixes, in the
detail I'll want when touching this code again.

### Doctrine now in force

1. **No shared-table mutation, anywhere.** Mode adjustments are per-plan
   views: `plan.shared_exits` (town split for -drdc/-ruin, from
   `split_shared_view()` / `RuinConfig._shared`) and `plan.forcing`
   (ruination exclusions, from `RuinConfig.forcing`). Realization
   (`postprocess_door_map` conflict sets) and the spoiler
   (`Doors.print`) read the plan, never `data/rooms.py`. Ruination patch
   suppressions are view builders next to their tables
   (`entrance_door_patch_view` / `require_event_bit_view` in
   `data/event_exit_patches.py`); realization stashes them on `maps`.
   The force-explicit list is `maps.force_explicit_ids`.
2. **Exactly two blessed scratch tables**, reset in `Doors.__init__`:
   `exit_data` (dc-override rewrites partner entries; a read-only view
   is impractical — consumers span events AND realization) and the
   `event_exit_info` runtime address column (`reset_event_exit_addresses`;
   the `is None` guard means a stale address would silently survive a
   second in-process build without the reset). Do not add a third.
3. **`shuffle_transform` ordering is a seed contract**: protected doors'
   30000+ stand-ins are APPENDED after the room's other doors. The walk
   offers doors in list order, so changing this reshuffles every
   map-shuffle+door-rando seed.
4. **Never draw RNG at import.** Found the hard way: map_exit_extra drew
   `random.random()` at module scope (Darill/Daryl spelling flip). An
   import-time draw's stream position depends on which module imports
   the file first, so ANY import reordering silently shifts every seed —
   my args-time import of the planner moved the draw before
   `random.seed` entirely, which is how it surfaced. The flip now draws
   at its consumption site (event/airship.py, partner == 53). All 15
   goldens re-anchored once at `06b1c88`.
5. **One flag registry**: `INDIVIDUAL_AREA_ATTRS` in `doors/plan/modes.py`
   (INDIVIDUAL_FLAGS + the upper-narshe trio) drives
   `args.door_randomize`. New areas register in modes.py only.
6. **Element id space**: `doors/ids.py` is the contract. Literals in
   established range arithmetic are blessed; named constants are for
   spots where the number alone says nothing (planner synthetics).

### Deliberate non-fixes (agreed with Hans, revisit conditions noted)

- `-dv` stays bundled in RUIN_DEFAULT_FLAGS while ROM failures are being
  debugged. Consequence: every -ruin spoiler carries planner
  diagnostics, and the golden -ruin spoiler hashes include them. Remove
  it later → shrinks spoilers, decouples goldens from diagnostics.
- Verbose double-gating in realize (`if maps.doors.verbose: vprint`) is
  intentional extra verbosity control for door rando (may export to WC
  broadly later). Don't "fix" it to bare vprint.
- In-process rebuilds: door rando's resets are necessary but NOT
  sufficient — memory/space heap state and import-time event allocations
  also persist. A reroll server needs WC-wide work, not just door rando.
- `Transitions` reads several tables as module globals despite receiving
  `event_data` as a parameter. Converting the runtime-address fills to a
  passed view requires ending that dual access first.

### Deleted as dead this cycle (don't resurrect from old branches)

`apply_mode_table_adjustments`, `reset_room_tables`, `multi_events`
(empty table + never-taken reads), `has_event_entrance` /
`exit_event_addr_to_call` (superseded by entrance_door_patch),
`Doors.force_vanilla` / `door_rooms` / `door_descr`, `find_room_for_door`
(door_map.py), RuinPlan's six mirrored planner attributes,
`generate_map_image`.

### Golden-sweep operational lessons

- After rebasing Hans's concurrent pushes, RECAPTURE the baseline before
  measuring your own change: his gameplay/flag commits legitimately move
  -ruin outputs (default-flag expansion feeds `random.seed(seed+flags)`).
- ROM-only mismatch = realization/event-code change; spoiler-only =
  presentation/section order; both = planning/RNG stream. Use the
  pattern to locate the layer before diffing bytes.
- The sweep prints per-config lines; failed builds emit tracebacks that
  can push earlier lines out of a tail. When triaging, rebuild single
  configs against a `git stash` baseline and `cmp -l` the ROMs (byte
  runs cluster: one contiguous run = one rewritten event block; scattered
  single bytes = shifted pointers).
- Room ids/names are display-only in non-ruin spoilers, but -ruin
  spoiler paths print room ids and `-dv` prints planner diagnostics —
  registry/naming changes need only -ruin re-records, never ROM changes.

---

## Keyless One-Way Softlock — Walk Rule + Keychain-Lattice Verifier (2026-08)

First mapping softlock in months (preset `Ruin_C13`): a trap chain `pit 3068
(PHT01-ruin) -> exit 469<->1079 (HUB52-ruin) -> trap 2065 -> pit 3070 (CDA03)`
landed the player in CDA03, whose only door (482<->618, ZOZr04) sat behind the
`zr1` lock — no key, no way out. The old "initially locked exits can't serve as
entrances" rule (2026-02, above) missed it because the *landing region's* free
egress had been consumed by the mapping order.

Two complementary fixes (both in `doors/plan/ruination/`):

1. **Walk-side rule** (`extend.py` `valid_door_targets`): when mapping a
   key-released exit (`door_exit in w.initially_locked_exits`) into a cluster
   outside hub-and-upstream, if the region (cluster + downstream) contains a
   pit or has upstream, require **>= 2 free (keyless) door/trap exits** in the
   region. Deliberately narrow after two refinement rounds with Hans: a
   single-door, pit-free room (e.g. the Opera House) may still sit behind a
   lock — there's no other way in, so no softlock.
2. **Endgame verifier** (`finalize.py` `verify_no_keyless_oneway_softlock`):
   explores the lattice of achievable keychains by single-key expansion with a
   memoized reach BFS; for every randomized one-way (vanilla-matched
   `d2 == d1+1000` pairs and terminal landings exempt) requires the landing to
   escape to the hub — collecting keys en route — under every achievable
   keychain. 4096-state cap. Measured: 1.7ms mean / 14.7ms max (default),
   17.8ms mean / 285.7ms max (14char/27esper) — Hans: worth "a few wall-clock
   seconds ... for the player". Runs after `verify_no_character_gated_softlock`
   in assemble. NOTE: `doors/` is argv-free — no `log.verbose` import there
   (importing `log` parses argv); the cap falls back silently.

Tests: `tests/doors/test_keyless_verifier.py` — 5 cases built from the real
incident rooms (PHT01-ruin trap 2065 -> CDA03 pit 3070; ZOZr04 `zr1:[618]`;
ZOZr01 grants zr1; DAR14; UMA02 free-landing control). Per Hans: do NOT use
DAR13's 2059/3060 in tests — forced exits that can never be remapped.

Related: the spoiler header now logs `Commit <shorthash>[+]` ("+" = dirty
checkout) via `version.git_commit()` — hub deployments drift from branch tip,
and seed+flags only reproduce a map on the same code version. The golden
hasher strips the `Commit` and `Generated` lines.

---

## Floating Continent Save-Room Return — LoadMap Entrance-Event Flag (2026-08)

**Symptoms** (ruination, fresh post-Atma re-entry to map `0x18A` via the
save-room tube): statue scene froze after Kefka throws the sparkles, and the
Three Statues showed a wrong palette. Battle returns to the same spot were
fine.

**Root cause — one byte.** `save_to_x` (tube-maze Save Room -> FC return)
rebuilt the vanilla save-exit LoadMap from raw bytes with flags `$00`; vanilla
uses **`$C0`** = run entrance event (bit `$80`) + no auto fade-in (bit `$40`).
Its comment claimed the bytes "match vanilla flags exactly" — they didn't.
Skipping the entrance event (CA/F30A) on that reload lost everything it does:

- `60 0F 10` — load ROM palette $10 into CGRAM slot $0F = **sprite palette 7**,
  the statues' palette (the palette swap);
- `78` pass-through for the light NPCs $1D–$21 (the scene freeze: the
  thrown-light moves collide with the cast and wedge
  `WaitForEntityAct($21)/($1F)`);
- the arrangement subroutines that re-apply opened maze walls from the lock
  bits.

Battle returns never showed it because **entrance events replay on battle
return** — that's what the `$1B6` check inside them is for (skip only the
ambient/animation setup, keep palette + pass-through + tiles).

**Workaround falsified and reverted.** An earlier fix added five
`DisableEntityCollision($1D..$21)` in `statues_scene_mod` after the scene's
CreateEntity block. Once the flags fix landed, a neutralization A/B (swap the
`78 xx` ops for inert `41 xx` in the built ROM) showed the scene completes on
both paths without it — the entrance-event grant survives the
delete-lights/recreate cycle. Full 2x2: flags $00 without workaround = FROZEN;
either fix alone = OK. The workaround was compensation, not an independent
defect, so it was removed and the real dependency documented at both sites.
*Lesson: when a workaround and a suspected root-cause fix coexist, falsify the
workaround before keeping it "as belt-and-braces."*

**Diagnostic method — offline savestate diffing** (standalone-Snes9x `.00N`
files, s9xsnp format): gzip wrapper; header line `#!s9xsnp:VVVV\n`; then
`TAG:NNNNNN:payload` sections — `RAM` = 128KB WRAM, `VRA` = 64KB VRAM, `PPU` =
2652 bytes with **CGDATA (512B CGRAM) at payload offset 0x40** (sum of the
SnapPPU fields before it), `SRA` = SRAM. Our libretro core (snes9x 1.54.1)
serializes v0009; standalone Snes9x 1.60+ writes v0011 — can't live-load those,
so diff the sections offline. WRAM/event-bit diffs found `$1B6`; the frozen
event PC (WRAM `$E5-$E7`) pinpointed the wedge; the CGRAM diff isolated sprite
palette 7 (words 241–255) and killed two wrong theories (ambient queues,
arrangement subs — all decoded arrangement subs are maze-region tile edits,
none near the statues). FF6 keeps a CGRAM shadow in WRAM: sprite palette 7 =
**$7E73E0** (32 bytes) — a clean harness assertion point.

Commits: `e41603d` (workaround, superseded), `7ab34a5` (flags fix),
`bc8abe2` (workaround revert). The Top 10 "LoadMap Must Opt Into Entrance
Events" entry in CLAUDE.md is this bug's distilled rule.

---

## Battle MP Zeroing & MP-Drain Criticals (2026-08)

Why Illumina/Ragnarok auto-crits "require the Magic command" in vanilla — and
how WC now decouples that (`battle/keep_battle_mp.py`, unconditional).

**The vanilla mechanism is indirect — three cooperating pieces:**

1. **MP-crit** (C2/3F22, weapon special effect $07: Illumina, Ragnarok, Rune
   Edge, Punisher; dispatched per strike via the C2/42E1 table): cost =
   12 + rand(0..7); if attacker battle MP (`$3C08,Y`) covers it, deduct and
   force the critical. **No command check anywhere in it.** Only other gates:
   targets exist, and the no-critical bit (`$B2` bit 1 — set by Offering).
2. **Battle-menu setup** (C2/532C, per character at battle start): after
   building the 4 command slots, `LSR $F8` — bit 0 was set by C2/5445 iff the
   character has **Lore**, or **Magic/X-Magic with >= 1 spell known or an esper
   equipped** (the Magic/X-Magic menu function C2/5429 tests `$F6` = spell
   count, `$F7` = equipped esper, $FF = none; both set by C2/568D immediately
   before, which also stores the count to `$3CF8,X`; Gogo's party-mirrored
   menu counts into $F6 too; Umaro/guests always $F6=0/$F7=$FF). If the flag
   is clear: **STZ `$3C08,X` and `$3C30,X`** — current AND max battle MP
   zeroed. That zero is the entire "requires Magic" behavior.
3. **Battle-end writeback** (C2/496E region): MP copies back to the field stat
   (`$160D`) **only if battle max MP is nonzero** — so zeroed characters don't
   get their field MP wiped. Any change here must preserve this pairing.

**The WC change** (motivated by `-comfr`/`-compr`: characters can lack Magic
yet have MP, equip espers, learn spells): `battle/keep_battle_mp.py` replaces
the 15-byte zeroing epilogue (ROM 0x253f9–0x25407) with a JSR to a C2-bank
helper: keep MP if vanilla carry set (Lore loophole preserved as the first
check, verbatim `LSR $F8`), **or $F6 != 0, or $F7 != $FF** — i.e. exactly "the
battle menu would show a Magic command", per-character. Falls through to the
vanilla `PLP/PLX/RTS` at C2/5408. Stack note: the character offset vanilla
read as `LDA $02,S` becomes `$04,S` inside the JSR. Umaro/guests stay zeroed;
qualifying characters get working crits, meaningful Rasp/Osmose/Elixir, and
persistent MP drain.

Deliberately NOT the main-menu MP-display rule: C3/0D2B shows menu MP if the
**party owns any esper at all** ($1A69–$1A6C bitfield) OR Gogo OR the character
knows a spell (WC's `Lores.show_mp_mod` adds Lore-command holders). That
party-wide esper test would make crits near-universal; Hans chose the
per-character rule.

Verified in the harness (field char blocks force-edited, Ragnarok equipped,
commands Fight/Item only): spell-known character keeps 50/50 battle MP, drains
12–19 per strike, field MP persists the drain; no-spells/no-esper character
stays zeroed, no drain, field MP untouched.

Commits: `3983c6c` on `door_rando_ruin_rewrite`; cherry-picked as `a0e7123`
onto `feature/command-fully-randomize` (that branch predates `-ruin` and has
no golden manifest — code files only travel in cherry-picks to it).

---

## DISABLE_B_DASH Event Bit (2026-08)

`event_bit.DISABLE_B_DASH = 0x0c1` (verified vanilla-unused). The `-move bd` /
`-move ssbd` speed subroutine (`settings/movement.py`, Bank F0, hooked at
0x04e21) checks `$1E98` bit 1 (= `$1E80 + byte(0x0c1)`); while set, dash falls
back to SPRINT. Use it whenever an event breaks at dash speed.

Users:
- **Imperial Camp Kefka chase** (`event/imperial_camp.py`): set at camp event
  activation, cleared at all three reward finishes; `init_event_bits` clears
  it (all gated on movement being a b-dash variant).
- **Owzer's Mansion switching-door room `OWZr04`** (door-timer glitch):
  `data/event_exit_patches.py` `room_require_event_bit['OWZr04'] =
  {DISABLE_B_DASH: True}` (auto-propagates to `require_event_bit` on its doors
  586/587); its exits clear the bit via `exit_door_patch`/`exit_event_patch`.
  The legacy whole-map-0xCF dash disable in `settings/movement.py` survives
  only when OwzerBasement doors aren't randomized and not ruination.

`room_require_event_bit` is the general tool here: per-ROOM event-bit
requirements on entry, with the exits responsible for clearing.

---

## Headless Playtest Harness Patterns (2026-08)

Recipes that took real debugging to establish (see also `tools/playtest/README`):

- **`tools/playtest/regressions.py` takes the vanilla ROM positionally**
  (`python3 tools/playtest/regressions.py $SP/vanilla.smc`), not `-i`.
- **`route.route_from_start(spoiler, target)` needs the spoiler's `Map:`
  section** — written only when `-sl` AND a door mode (`door_randomize` /
  `map_shuffle` / ruination) are on. A build without `-sl` still writes a
  short settings-only `.txt`; routing then silently finds nothing.
- **Battle detection**: the battle actor table `$3ED8+{0,2,4,6}` is $FF-filled
  on the field and holds actor ids in battle — poll it; don't trust leftover
  monster stats in battle RAM as an "in battle" signal. At battle end battle
  RAM refills with $FFFF — filter those when sampling (an MP read of 0xffff is
  the end-of-battle fill, not a value).
- **Winning battles from a script**: mash A; pin monster HP to 1 and party HP
  to max each iteration (HP words `$3BF4+2*slot`, chars 0-3 / monsters 4-9,
  max at `$3C1C`). `-debug` makes enemies one-strike, but boss-rando bosses
  with reviving parts (Number 128) can still be unwinnable by mashing — pin HP
  or pick another route. Battle MP/max-MP: `$3C08` / `$3C30` (+2*slot);
  right-hand item in battle menu data: `$2B86 + 5*(slot/2)` (left hand +20).
- **Field character blocks** (`$1600 + 37*n`, n = actor for 0-13): +0x00
  actor, +0x09/+0x0B cur/max HP, +0x0D/+0x0F cur/max MP, +0x16..0x19 the four
  commands, +0x1E esper ($FF = none), +0x1F..0x24 weapon/shield/helmet/armor/
  relic1/relic2. Known-spell lists: `$1A6E + 54*actor`, $FF = learned.
  Editing these pre-battle is a clean way to force loadouts for battle tests.
- **A one-byte A/B beats a rebuild** when the tree has drifted: patching the
  byte(s) under test directly into a known-good ROM keeps the arrival
  recipe/RNG identical (rebuilding from a changed tree shifts encounter RNG
  and can strand the script in an unwinnable boss). Same trick works in
  reverse to *neutralize* a suspected-redundant fix (replace ops with inert
  same-length ops) and re-test.
- FC-specific: arrival at the statues map needs paced single A presses
  (hold=6, wait=60); the save-room hole exit is guarded by `$1B5`, which only
  cycles via real steps — teleporting to it does nothing.

---

## Mt Zozo Arrival Hardlock (2026-08, quick post-mortem)

Uploaded-seed hardlock on arrival at Mt Zozo: `mt_zozo.entrance_event_mod`
lacked a terminal `field.Return()` on the ruination-without-character-gating
path, so execution ran off the end into whatever followed. Sibling gotcha to
"entrance_door_patch must fall through" (2026-04, above) — but in the
*opposite* direction: entrance **event mods** must terminate with `Return()`;
entrance **door patches** must NOT. Check which of the two you are writing.

---

## Out-of-Battle Magic Submenu by Spell Knowledge (2026-08, SHELVED)

Implemented, verified, shipped as `5d3b541` (main) / `1a616b0` (feature
branch), then **reverted by design decision**: Hans polled playtesters and
they prefer the vanilla rule — a character without the Magic battle command
should NOT cast magic from the menu outside battle, even when they know
spells (e.g. natural magic under `-comfr`/`-compr`). The MP-crit change
(battle/keep_battle_mp.py) is unaffected and stands: such characters still
auto-crit in battle; they just can't menu-cast.

Kept here in case it's revisited — the implementation worked and its
verification passed; the full code is in the reverted commits.

**Mechanism** (what gates the menu): the Skills submenu rows are enabled at
C3/4D3D — all seven row bytes ($79-$7F) start greyed ($24), then each of the
character's four command bytes is matched against the row table at C3/4D78
(`02 02 07 0A 0C 10 13`); a match writes $20. The row byte is both draw
color and the selection gate (C3/208B: `LDA $79,X / CMP #$20 / BNE deny`) —
one gate, nothing else consulted. Spell knowledge never enters into it.
X-Magic (0x17) is not in the table, so an X-Magic-only character is also
locked out. WC already rewrote this region once (`menus/skills.py`
`espers_row_mod`): Espers row by character id (< 0x0C), other rows vanilla.

**The shelved change**: shave the espers-id tail of the in-place rewrite to
a `JSR` into C3 free space; helper applies espers-by-id, then enables the
Magic row ($7A) additionally when the character knows >= 1 spell — a $FF in
the spell-mastery list at `$1A6E + 54*id`, computed via the hardware
multiplier exactly like the menu MP-display check (C3/0D45). Union rule:
command-based enabling kept (Magic-command char with 0 spells keeps the
empty submenu; Gogo's command-configured Magic untouched); Gogo/Umaro
excluded from the overrides (id >= 0x0C — they have no spell-mastery table
to scan). Verified in the harness: row bytes $79/$7A per character +
opening/casting from the submenu.

**Why reverted**: the buff surface is global — ANY character who ever
learns one spell gains permanent out-of-battle utility casting (cure/heal
economy), not just natural-magic characters; playtesters preferred keeping
menu casting a Magic-command privilege.

**If revisited**: cherry-pick `5d3b541` back (plus its feature-branch twin),
or gate the helper behind a flag if it should be opt-in. The knows-spells
notion ($FF = fully learned) matches both the battle engine's count
($3CF8 via C2/568D) and the menu MP display (C3/0D2B), so the union rule
stays consistent with battle/keep_battle_mp.py.

---

## Battle Command-Menu Cursor Engine & the All-Invalid Hardlock (2026-08)

Probability commands (-comfr/-compr) can produce a character whose four
commands are all illegal while Imped (imp-legal = the CF/FE00 info-table
bit: Fight, Item, Magic, Revert, Mimic, Row, Def, Jump, X-Magic, Health,
Shock).  C2/527D then grays all four menu slots and the C1 command window
hard-locks: menu drawn, hand never placed, ATB stalled.  Fix:
`battle/command_menu_guard.py` (gated on `commands_probability_mode`).

**C1 facts worth keeping** (all found via `claude_reference/bankC1.txt`):
- Row validity: C1/7A4E — cursor memory ($890F,X, masked `AND #$03`) times
  3 into the character's menu block ($202E/$203A/$2046/$2052), tests bit 7
  of the slot's SECOND byte; carry clear = selectable.  Menu slot layout:
  byte0 command id ($FF/bit7 = empty), byte1 bit7 = grayed, byte2 aiming.
- THREE unbounded skip-invalid cursor loops consume it: initial settle
  C1/7AEF (`INC $890F,X / JSR $7A4E / BCS back`), and the second window
  layout's up/down navigation C1/7BE9 (DEC) and C1/7BF3 (INC).  With zero
  valid rows they spin forever (music continues — SPC700 is independent).
  The d-pad handlers of the first layout (C1/7AFD-7B89) are try-and-REVERT
  instead — bounded, safe.
- **No confirm-time validity check exists**: both A-press sites (C1/7BAA,
  C1/7BFF: `INC $96 / INC $2F41 / JMP $7CC8`) dispatch whatever the cursor
  rests on (C1/7CC8 → per-command jump table at C1/7CE9).  Vanilla's
  invariant "cursor only ever rests on a valid row" is what makes that
  safe — anything that relaxes the cursor rules must add the check.
- The guard: bounded scans (one full lap of all four rows, exactly what
  vanilla's loop walks; nothing valid → restore the entry row so the hand
  rests motionless on the remembered row) + guarded confirms (re-check
  C1/7A4E, swallow invalid presses; $96/$2F41 advance only on real
  confirms).  Two earlier versions were rejected/revised: un-graying a
  slot (REJECTED by design — Imp must actually forbid imp-illegal
  commands), and a 3-try scan that parked on row 0 on failure (revised
  2026-08: when the cursor's own row was the only valid one, a press
  parked the hand on the wrong row for a frame and the next frame's
  settle walked it back — visible per-frame hopping, since the hand is
  drawn once per frame from the FINAL cursor memory at C1/7BB2/7C23; the
  full-lap scan restores vanilla-identical behavior whenever any row is
  valid).  The resting hand keeps the real options live: Row/Def, L+R
  run, Y next-character.
- Menu rebuild trigger: setting Imp via WRAM ($3EE4,X bit 5) alone does
  NOT rebuild the menu — the engine rebuilds when **$3204,X bit 3**
  ("imp/mute toggled") is set (consumed by the C2/088C ASL-walk loop).
  Harness tests must set both.

**Diagnosis technique (reusable)**: reproduce the hang in the headless
harness, then build a PC histogram — `h.save_state()`, parse the s9xsnp
`REG` section (PB byte 0, S bytes 8-9, PC bytes 14-15, big-endian), sample
every few frames, and diff healthy-vs-stuck histograms.  The stuck-unique
hot PCs (here C1/18B0 multiplier + C1/7A52/7A6E) named the spinning
routine directly after static reading had stalled.  Stack unwinding from
S works for the first JSR/JSL frames but degrades past data pushes.

---

## Bank C1 Annotation Project — Status & Resume Notes (2026-08)

`claude_reference/bankC1.txt` is being annotated in the style of the other
bank decompiles (`ff6_bank_c2.txt`, `ff6_bank_c3.txt`).  **Paused, not
finished** — the file is fully usable at every checkpoint, since each pass
only adds prose.

### Ground rules

The applier **never** touches an instruction's address, byte or mnemonic
fields; it only appends `(comment)` after the mnemonic column and inserts
routine-header prose blocks between routines.  That invariant is
machine-checked:

```sh
git show f2827ab:claude_reference/bankC1.txt > /tmp/bankC1_orig.txt
python3 tools/annotate_c1.py check /tmp/bankC1_orig.txt   # 30568 lines unchanged
```

`f2827ab` is the commit that added the pristine (upstream) copy — that is
the only place the un-annotated original survives, so always diff against
it rather than trusting a local backup.

### Workflow

Per region: read a few hundred lines → write a directive file → apply →
periodically `check` and commit.

```sh
python3 tools/annotate_c1.py apply <directives.txt>
```

Directive format (documented in the tool's docstring): `C <ADDR> <text>`
adds a comment but skips a line that already has one, `C! <ADDR> <text>`
overwrites (and merges any existing `(from ...)` caller note), and
`H <ADDR>` followed by tab-indented lines inserts a header block before
that address.  Headers are applied bottom-up so earlier insertions don't
shift later ones.  The directive files themselves are scratch — once
applied, `bankC1.txt` is the artifact, so they are not kept.

### Coverage so far

~1,640 lines of new prose across 30,568 instruction lines.  Depth by
region (the menu/UI half got the deep pass; the animation half has only
structural banners so far):

| Region | Subsystem | Depth |
|---|---|---|
| C1/0000-1808 | boot, NMI, frame driver, math/DMA helpers | medium |
| C1/1808-4504 | sprite/OAM builders, VRAM plumbing | light |
| C1/4504-5529 | window draw states, list-row builders | light |
| C1/5529-5D99 | menu program dispatcher, per-command programs | deep |
| C1/5D99-66B1 | battle dialog engine, glyph renderer | deep |
| C1/66B1-6B47 | window/list text interpreters | deep |
| C1/6B47-7A4E | targeting engine | deep |
| C1/7A4E-8D98 | command window, all list menus | deep |
| C1/8D98-9196 | equipment window, dynamics entry | medium |
| C1/9196-A000 | dynamics script engine, battle messages | medium |
| C1/A000-FFFF | animation interpreter | light (banners only) |

### Resume here

Next region is **C1/A1EF onward** — the animation tile loader and its
bit-depth expansion/transfer plumbing (through ~C1/A4B2), then the
animation interpreter proper.  Planned depth for C1/A000-FFFF is
structural banners plus entry-point headers, not line-by-line.

Two useful things fell out of the passes already done and are recorded in
their own sections: the command-menu cursor engine (see "Battle
Command-Menu Cursor Engine & the All-Invalid Hardlock"), and the
observation that the Magitek command layout at C1/7C5A/7C64 carries the
same unbounded skip-invalid loops that `battle/command_menu_guard.py`
bounds in the main window.

### Known disassembly defects found (annotated in place)

The upstream disassembler lost byte alignment in a few spots; each is
flagged with a header explaining the real instruction sequence rather
than being silently trusted:

- **C1/5CF7** — menu program X = 18; the real code mirrors C1/5C91.
- **C1/78A1** — two bytes shown as `BIT $AA7B,X` are `TDC / TAX`.
- **C1/957C**, **C1/9609** — split CPX/BNE pairs shown as `BRK #$D0`.
- **C1/5EF8**, **C1/8280**, **C1/A013** — data tables shown as code.
- **C1/969A** — `LDX #$5800` shown byte-swapped.

One genuine **vanilla bug** was also found and annotated: **C1/6B0F**
reads `E6/F675`, a misaligned address inside the spell-name table, where
the parallel list path at C1/65CC correctly uses the Esper name table
`E6/F6E1`.


---

## World-Map Navigation in the Harness (2026-08)

Everything learned driving a real WC ROM from the airship deck to a
check on the far side of the world (Figaro Castle WOB throne room),
end to end, with `tools/playtest` (`Harness`, `navigate`).  Verified in
play on `-open` builds; none of it is mode- or branch-specific.  All
ROM offsets are headerless file offsets.

### Open-world start and the airship (map 0x006)

- `-open` seeds start on the **Blackjack deck, map 0x006, at (16, 6)**.
- The flight console is the tile event at **(14, 6)** (event code
  CA/F532).  It is an **A-press interaction, not a step trigger**: take
  two steps LEFT from the start, face LEFT, press A.  Stepping on or
  across the tile does nothing, and interacting from any other tile
  does nothing — which looks exactly like an unresponsive console.
- The console menu's **first option is (Lift-off)**; selecting it plays
  a short animation and puts you in mode-7 flight (map id reads 0x000).
- The deck holds WC utility NPCs, and `-debug` builds add more: a
  **teleport NPC at (15, 4)** to the debug room (map 0x009, one recruit
  NPC per character at (1..14, 8)), and at least one NPC that starts a
  battle when spoken to.  Careless A-presses near the top of the deck
  can drop you into a fight.

### Flight, and why not to bother with it

- While flying, the party/field object is **stale** — `party_xy` keeps
  reporting the deck coordinates and `set_party_xy` does nothing.  The
  flight position lives elsewhere (not `$1F61-$1F64`; the bytes that
  move during flight, `$009B-$009E`, oscillate like rotation state, not
  coordinates — never conclusively found).
- Screenshots mid-flight are not trustworthy anyway (see the
  stale-scroll note below).
- **The productive pattern: press B immediately after lift-off.**  B
  lands on the spot (in the tested seeds, right outside Narshe); after
  the landing animation (`run(600)` + `wait_for_control`) the party is
  **on foot on the world map**, where everything below works.

### On-foot world map: the position words

- On a world map `set_party_xy` **does not work** (it writes the field
  object block, which the world map does not use).
- The party's world coordinates are plain WRAM words: **X at `$00E0`
  (u16 LE), Y at `$00E2` (u16 LE)** — poke these and the party is
  there.  (`$1FA1` and `$005F` track Y in parallel — save/warp copies;
  writing `$00E0/$00E2` alone is sufficient.)  Walking works normally
  after a poke.
- **The screen does not re-render on a poke.**  Terrain and minimap
  catch up only as the party walks, so a screenshot right after a
  teleport shows the OLD location — trust decoded map data, not the
  screen.  (This cost a whole detour: probe screenshots "showed" ocean
  where the decoded map correctly said desert.)
- Coordinates are top-left-origin tiles on a 256×256 map and match the
  exit/event tables exactly: verified by teleporting to (84, 34) and
  walking UP into Narshe's world entrance at **(84, 33) → map 0x014**.

### Reading the world map from the ROM

- The WoB tilemap is compressed at **0x2ED434** (WoR: 0x2F6A56), FF6's
  standard LZ: `u16 compressed-size` header, then flag bytes (LSB
  first; 1 = literal, 0 = two-byte back-reference
  `offset = b1 | (b2 & 0x07) << 8`, `length = (b2 >> 3) + 3`) over a
  0x800-byte ring buffer whose write pointer starts at **0x07DE**.
  Decompresses to exactly 65536 bytes = 256×256 tile ids, row-major.
- Town/dungeon entrances sit on distinctive rare tiles (a whole-map
  tile-frequency scan surfaces every structure; tile 0x43 marks several
  entrances, Narshe's among them).  An ASCII render of a region with
  the dozen most common tile ids as characters is enough to locate
  deserts, bridges, coastlines by eye.
- **Figaro Castle is NOT in the tilemap** — like the airship it is a
  sprite overlay (graphics under "Misc. World Graphics", EE/579A sprite
  pointers), so no rare-tile scan or exit-table entry reveals it.  Its
  entrance is code in the world program.  Found empirically: **walk
  DOWN at (64, 74) on WoB → map 0x037 (castle exterior), arriving at
  (28, 42)**.  The sweep that found it: teleport across a grid, take
  one step, check `map_id != 0`.

### Routing tables (verified against built ROMs)

| table | pointer table | record | fields |
|---|---|---|---|
| tile events | 0x40000 (u16/map) | 5 B | x, y, event addr (3 B; + 0xA0000 for the file offset) |
| short exits | 0x1FBB00 (u16/map) | 6 B | x, y, dest (2 B; `& 0x1FF` = map id), dest x, dest y |
| long exits | 0x2DF480 (u16/map) | 7 B | x, y, size\|vert flag, dest (2 B), dest x, dest y |
| NPCs | 0x41A10 (u16/map) | 9 B | x = d[4] & 0x7F, y = d[5] & 0x3F, sprite = d[6], palette = (d[2] & 0x1C) >> 2; NPC ids start at 0x10 |

Records live at `pointer_table_base + ptr[map]`.  These four tables
answer "where can I go from here and what will I find" for any map
without booting the emulator.

### Figaro Castle WOB: the full route

From the world map: DOWN at (64, 74) → **0x037** exterior (28, 42).
Then walk **UP the whole way**, taking each transition as it comes:

    0x037 (28,42) --UP--> 0x03B hall (12,49)
    0x03B          --UP--> 0x037 upper courtyard (28,31)
    0x037          --UP--> 0x03B (27,28)
    0x03B          --UP--> 0x03A throne room (102,55)

Throne room: the check NPC (id 0x10) sits at **(101, 42)**; talk to it
from (101, 41) facing DOWN.  A `walk_until_transition(button)` helper —
hold a direction 16 frames at a time until `map_id` changes, then
`run(60)` — chains the whole route without knowing tile-exact door
positions.

### Harness gotchas that cost real time

- **Teleport-then-walk can leave the party stuck.**  Several probes
  placed next to a door via `set_party_xy` could not move at all in any
  direction, while the identical approach on foot (arriving through a
  real transition, then holding a direction) sailed through the same
  door.  Prefer natural walking from a real arrival; teleport only
  across open ground, and verify the party actually moves afterwards.
- `navigate.step_through` raises unless the **map id changes** — it
  cannot operate tiles that open dialogs or menus (the airship
  console).  Drive those with explicit hold/press.
- When a tile seems dead, dump the map's tile-event table, then try
  both stepping on it and pressing A at it from each adjacent side.

### The party-select (Lineup) screen

Reached from recruit scenes (`REFRESH_CHARACTERS_AND_SELECT_PARTY`):

- A on a roster character adds them / picks them up; **A on a character
  already in the group opens their Status screen** (B backs out — easy
  to mistake for a softlock).
- **START confirms** once at least one member is placed, then the scene
  continues on the field.
- Blind A-mashing does form a group eventually, but the robust script
  is: A once or twice, B (in case Status opened), then START.

### Verifying outcomes in WRAM

- Recruited characters: bitfield at **$1EDC/$1EDD** (bit = character
  id); available bits at $1EDE.
- Espers owned: bitfield at **$1A69+** (bit = esper id).
- Inventory: item ids at **$1869-$1968**, counts at **$1969-$1A68**
  (0xFF = empty slot).
- These plus a screenshot of the receive dialog make a complete
  end-to-end check proof without trusting any menu.

---

## Race ROM Obfuscation — Pointers, Resource Claims & Lessons (2026-09)

The `-race` feature (public flags, secret seed, distributed ROMs) lives on
`feature/race-obfuscation`, forked from `34abad1`; it is not merged here
yet.  Its own documents are the authority — read them there:

- `RACE_OBFUSCATION_OVERVIEW.md` — admin-facing summary: what is protected,
  attacker tiers, player-visible differences, shared resources claimed,
  and (appendix) the **developer recipe for converting a check**.
- `RACE_OBFUSCATION_PLAN.md` — design history, phase by phase.
- `RACE_OBFUSCATION_REVIEW.md` — end-of-phase code review: what was
  consolidated, and the pending resource reductions.
- Code: `obfuscation/` (keying, claim, relocate, mask, rewards,
  veldt_battle), `instruction/field/race.py` (the reward command family),
  `tools/verify_race_build.py` (~1700 checks), `tools/race_slot_map.py`,
  `tools/race_redteam.py`.

**Design in one paragraph.**  Every spoiler-valuable table (chests,
shops, esper spells, steals/drops, coliseum, and one unified
`(kind, id)` check-reward table) is relocated into a 32 KB claim at
`0x340000`, XORed with a per-seed pad, and replaced at its vanilla
address by a decoy generated by the *same* randomizer under a
domain-separated RNG.  Readers are patched to JSL decode shims.  Check
scripts carry only an opaque slot: one grant opcode decodes and
dispatches by kind; one dialog opcode picks the wording; `<reward>`
renders names at draw time; an umbrella opcode (`$EC sub slot …`)
re-enters the vanilla entity handlers with the decoded character id so a
recruit scene (create/show/act/party/theme/name/hp…) runs without the id
in the script.  NPC records get a decoy sprite and are repainted at map
entrance.  Non-race builds are byte-identical to before the feature.

**Shared resources it claims (coordinate before merging here).**

| Resource | Race branch | Collision with this branch |
|---|---|---|
| Field opcodes | `$E6` grant, `$FC` umbrella (the reward dialog is vanilla `$4B` with operand bit 13 set — a bit `$4B` masks away and no WC dialog id reaches) | **None.**  Chosen as the two vanilla-unused bytes free on both branches (the feature originally used `$9E`/`$EC`/`$EE`; `$9E` is `SetYNPCGraphics`, `$EC`/`$ED` the ruination recruit hooks).  `$EE`/`$FF` remain free everywhere. |
| Bank C0 | 20 bytes: five 4-byte stubs (two opcode trampolines, the message-code entry, two `JSR/RTL` wrappers) | none — every handler runs in bank F0; the opcode table needs only C0 entry points. |
| Expanded ROM | claim at `0x340000`, sized from its tables (~20 KB) | Music randomizers / door rando use expanded space — the claim is `Reserve`d so overlaps fail loudly. |
| Dialog control codes | `$1C` `<reward>`, `$1D` `<reward2>` | none (vanilla-unused). |
| Battle text `$12` sub-codes | 4 and 5 | none; relocates the 8 data bytes at C1/5EF8 into F0. |
| Bank C1 | 16 bytes of JML/JSR stubs | none. |
| RAM / event bits | `$0584` (unused since FF6j); multipurpose event bit 0 | none known. |

**Sharp edges (each one cost a playtest bug).**

- *B high byte*: `slot*2` via `REP #$20 / AND #$00FF / ASL / TAX / SEP
  #$20` leaves the accumulator's high byte set for slots >= 0x80, and
  vanilla handlers' `TAX/TAY` with 8-bit A transfer it — indexed writes
  land 0x100 off.  Always `TDC` before re-entering vanilla code
  (`race._index_slot_src`, verifier-guarded).
- *Reward table entry order is `(kind, id)`*, kind first.
- *Create wipes repaint*: a scene that `$3D`-creates its reward NPC
  re-derives the look from the record; repaint after the create.
- *Entrance-event flag*: a scripted `LoadMap` with flags bit `$80` clear
  skips the entrance event, so entrance repaints never run (same root
  cause as this branch's "Floating Continent Save-Room Return").  Repaint
  inline after such loads.  Bit four times in playtest: Narshe Moogle
  Defense (chase/collapsed loads), Narshe Battle (CC/C673, flags
  `$40`, the reload that Kefka's arrival plays on; the second reload at
  CC/C850 has `$C0` and repaints, which is why the sprite "became"
  the character when the battle event started), Umaro's Cave
  (the carving room 0x11B has no exits into it - only the fall from
  0x119 at CC/D989, flags `$40`), and Imperial Camp (battle map 0x077,
  entered only by the "Cyan rushes in" load at CB/134C, flags `$40`).
  Object RAM: the sprite index of object n is at `$0867 + $29*n + $12`
  (and `+$19/+$1A` change with the palette) - dumping that byte across
  a scene shows exactly when a repaint lands.  Game loads DO run the
  entrance event (saved at the snowfield save point, reset the core
  with `lib.retro_reset()`, reloaded: the repainted npc was right), as
  do battle returns.  `tools/race_entrance_audit.py` on the race branch
  does the scan below for every repaint map and found three more sites
  (Mobliz Phunbaba reload, Kohlingen inn sleep, Esper Mountain crack
  landings); an unconditional `field.Branch` is 6 bytes (`C0` + an
  always-clear bit + address), a `Call` 4 - size reserves accordingly.
  Finding them: scan the event banks
  (file 0x0A0000-0x0EFFFF) for `6A/6B <map lo> <byte2 & 3 == map hi>`
  and read the flags byte; a map with no exits in the short/long exit
  tables is script-entered only.  Diagnosis trap: a debug-room warp
  with `entrance_event=True` hides this bug class - warp with the flag
  the real load uses.  Battle return does run the entrance event
  (observed: the post-battle npc showed the repaint without any
  scripted repaint).
- *Re-emit fades*: reserving over vanilla bytes that fade the screen back
  in (post-battle `96 5C`) leaves the screen black.
- *Guest character objects leak into the lineup*: `$3D` on a character
  object (`$00-$0F`) sets that character's `$1850+id` availability byte
  (observed `$C0` for the FC escape guest `$0F`).  WC's
  `REFRESH_CHARACTERS_AND_SELECT_PARTY` deletes and re-creates only the
  fourteen real characters, so a guest left alive shows in the party
  select as a nameless Shock-wielding copy of whatever sprite it was
  last painted with, until some later select deletes it.  Always
  `DeleteEntity(guest)` + refresh before the select (the FC esper arm
  did; the race character arm did not - fixed 2026-09).  Quick repro:
  a debug-room npc that creates `$0F`, refreshes and calls the select.
- *No kind-conditional slot registration*: `AddItem`/`AddEsper`/receive
  dialogs register a reward slot when constructed; one kind-conditional
  build path shifted every later slot between seeds (Lone Wolf's moogle
  room).  Verifier tripwire: equal slot counts across two seeds.
- *Slot numbers are seed-specific by contract* — never map slot → check
  across seeds; run `tools/race_slot_map.py` for the build in hand.

---

## Phantom Train Car Bits on One-Way Landings (2026-09)

**Symptom** (hub seed `mgw54jqqi32s`, `-ruin hard`): the planner's route to
the Falcon went Veldt Cave boss trap -> pit 3066 (Car 2 interior) -> "Car 2
Right Exit" (1524) -> Esper Mountain pit room; in-game the right exit put the
player in Thamasa (1516's partner, Car 1's right exit).

**Mechanism.** Cars 1/2/3 interiors are ONE map (0x91) with the exit tiles
at the same coordinates ((1,7)/(30,7)); the tile's vanilla dispatch reads
`$180` (car 3) then `$17E` (car 2), else car 1, and jumps to the
car-specific script (1514/1523/1515... at their own addresses). Entering a
car by door sets the bits through `require_event_bit` (keyed by the interior
exit ids 1515/1516, 1523/1524, 1514). A randomized one-way landing in a car
reuses the vanilla trapdoor script's LoadMap only (`Writing: 2075 --> 2066`
keeps `6b 91 ...` and the continuation call, not the `d2 7e db 06 da 07 ...`
prefix), so the bits stayed whatever they were - clear - and the exits acted
as Car 1's. With no other way into Car 2 in that seed, the branch's terminus
was unreachable by the intended route.

**Fix.** `require_event_bit` entries for the two landings. Note the key:
`Transition` builds a pit entrance as `EventExit(entr_id - 1000)`, so pit
entries are keyed by their TRAP id (2065 car 1, 2066 car 2), like the Lete
River entries 2035/2037 - a `3066:` key is silently ignored (found out the
hard way). Golden manifest re-recorded (transition bytes changed in every
door-rando config).

**Workaround on an existing ROM**: set `$17E` first by entering any Car 7
interior tile (all of 1539-1543 set it and never clear it) - in that seed
Car 2's left outside door led into the Car 7 cabin - then take the one-way.
Verified in-emulator on the player's ROM: direct -> Thamasa, detour -> Esper
Mountain; fixed ROM direct -> Esper Mountain.

**The class, audited.** `tools/oneway_bit_audit.py` decompiles the exit
half of every trap and event-tile door script and lists its event-bit
writes against `require_event_bit` coverage. 22 scripts write bits there;
after this review 11 remain uncovered and are judged fine: music-only
(`TEMP_SONG_OVERRIDE` etc.: Umaro jump, Cid's elevator, Daryl quick exit,
Serpent Trench jump), source-side or map-local (Zone Eater tract menu bit,
multipurpose-map bits, Lete raft clears re-applied by the cave entries), or
handled by WC's own event code (burning house avoids `$507`, minecart NPC
bits, Wrexsoul landing NPC bits, dream locomotive's multipurpose clears -
deliberately left). One more was fixed with the train: the Owzer
floating-chest drop (trap 2019) sets `BRIGHTEN_OWZER_BASEMENT`, read by the
basement entrance event (CB/4629), so pit 3019 now sets it on any arrival.
Run the audit after touching an exit script or the table.

**Also learned.** `-debug_dest` (and any non-graphics flag) is part of the
RNG seed (`args.seed_rng_flags`), so a route query rebuilds a DIFFERENT
map; `-debug` alone is safe and prints the branch terminus routes in the
spoiler. To identify an uploaded ROM's seed/flags, rebuild candidates and
compare the exit tables (0x1fbb00-0x1fda00, 0x2df480-0x2dfe00) and the
title hash; the school doors are (93,45)/(99,45)/(108,45) on map 104, and
the exit-table rows are rewritten, so read them by owner map + position, not
by atlas index.

## Albrook Dock Sailor Showed General Leo (2026-09)

**Symptom.** Some ruination seeds had a General Leo sprite on the Albrook
dock as the NPC who starts the custom boat event (aesthetic only).

**Mechanism.** The dock NPC (map 0x14C, NPC 0x22) is a vanilla General Leo
record (sprite 16, palette 0) whose visibility bit `$565` is set by
`event/albrook_wob.py init_event_bits` whenever `'Albrook' in
args.ruination_areas_used`. The sprite promotion to the sailor (54) lived in
`_ferry_install_enabled`, which only runs with two or more mapped ports, so
a lone mapped Albrook (e.g. `mgw54jqqi32s -ruin hard`) left Leo standing
there with the "disabled" message. The palette was never set either, and
sprite 54 wears palette 1 in every vanilla NPC record.

**Fix.** `fix_ferry_connections` now sets sprite and palette
(`FERRY_PORTS['Albrook']['sailor_palette']`) on the same condition as the
visibility bit, before the enabled/disabled split. Golden `ruinsep`
re-recorded (one byte: the record's palette bits).

## Walk Reachability Rules G/H + Short Restarts (2026-09)

Found while writing the map-construction retrospective: the door walk
(`doors/plan/walk.py`, every non-ruination mode) guaranteed consumption and
a DAG-clean cluster graph, but **never that the player can get out**. Rules
A-F are counting rules; a fully consumed cluster contributes nothing to
them, and `walk()` returned the moment everything was matched, before any
check. The structural validator checks consumption only.

**Serpent Trench (`plan_dre(seed=1001)`).** Forced currents: 01a->01b,
01b->01c, Nikeah->start. The walk sent start->01a->01b->Nikeah->start,
consuming the home loop's last pit while 01c (forced from 01b) and the caves
were still downstream, then closed 01c->03c->03a/03b->02->01c into a sealed
loop. Cave map 0x0AF has only the 529/530 exits, so no unmodelled escape.
Over 200 `-dre` seeds a model-level check flagged 164 pool layouts (Zozo WoR
108, Zozo 27, Serpent Trench 15, Cyan's Dream 6, Phantom Train 5, Magitek
Factory 2, Owzer 1). The Zozo ones escape in game through the clock passage
the pools leave out (2061/2063); the others were not playtested.

**Rules G/H (`plan/prune.py check_home_reachable`).** Home = rooms touching
the outside world (`walk.home_rooms`: 'root' + 'branch' rooms; -drdc 'root'
only; else the start cluster; KT lanes disabled). E = home + upstream (can
get home); R = home + downstream (reachable). While a cluster is outside E:
E keeps an entrance (G2) and the cluster + downstream keeps an exit (G1).
Mirror for R (H1/H2). Locked elements count. Both are necessary conditions,
so pruning is sound; with `final=True` any cluster outside E or R fails the
finished map. Rooms with no elements at all (`walk.inert_rooms`) are
ignored: under `-dre -maps` the map-shuffle transform drops Zone Eater's
ids (IGNORE_MAPS), leaving `MAPr-ZON` empty, and H would otherwise call
every state "sealed from home" (caught by the `dremaps` golden build). This is the walk-level form of ruination's "never consume the
hub region's last entrance".

**`-drx` failures and slowness.** Seed 1013 (planner seed, `plan_drx`)
failed after 5 x 50,000 connections (319 s); 6 of 14 seeds took 60-213 s.
Every failed attempt reached 1-3 unmatched elements at depth ~150, then
burned the budget backtracking the last ~12 levels. Closest state of the
first attempt: the start region had no elements left while four clusters
were cut off - one held Daryl's Tomb key `dt3` and forced pit 3060, whose
only feeder is the `dt3`-locked trap 2060 in a cluster reachable only from
the first (a circular key dependency). The mistake sat 10+ levels up, where
chronological backtracking never gets. A successful attempt needs ~180
connections, so the fix is **short restarts**: `run()` spends the same total
budget (attempts x budget_limit) in tries of `restart_budget=2000`
(attempts=1 callers - KT lanes - keep one full try). -drx: 14-34 s, 0/20
failures. Restarts also cure Zozo WoR, whose dead-end pre-pass (not
backtracked) is infeasible 64% of the time: with G/H and 5 fixed attempts it
failed 10% of plans; with restarts 0/400.

**Tried and dropped: Rule R**, an optimistic-completion reachability check
with a key fixpoint (catches the `dt3` cycle directly). Sound, but it made
each walk step ~1.6x slower on the 250-room pools, and short restarts alone
already recover from what it catches.

**Known limits.** Home detection is by room-name tags; an explicit per-pool
home list would be sturdier (and could name scripted exits such as Cyan's
room if wanted). The order-aware keychain verifier from ruination is not run
for door-rando modes (a naive port flags vanilla-matched pairs; it needs the
same exemptions). Every door-rando seed changed; goldens re-recorded.
Tests: `tests/doors/test_home_reachability.py`.

## Terminus Already-Used Events (2026-10)

Each KT terminus already locked itself after one party used it
(`SEALED_GATE_TERMINUS_USED` 0x14A, `AIRSHIP_TERMINUS_USED` 0x14B,
`ESPER_MTN_TERMINUS_USED` 0x14C). These events only tell a returning party
so, with one shared dialog "This path is closed. / Gotta find another way…"
(`data/ruin_constants.py` `TERMINUS_USED_TEXT`, allocated once through
`dialogs.allocate_shared_dialog(TERMINUS_USED_DIALOG_KEY, ...)` - a new
allocate-once-per-key wrapper around `allocate_dialog`).

| Terminus | Where | Behaviour |
|---|---|---|
| Esper Sanctuary (map 0x177) | the existing entrance music tile (16, 9) | after the song: hold screen, camera down 8 to show where the (gone) warp point stood at (17, 20), dialog, camera back. Once per entry: the tile already sets `multipurpose_map(1)` (cleared on map load). |
| Sealed Gate (map 0x187) | new tile at the foot of the stairs (8, 13) | hold screen, camera up 6 (centres the gate, rows 5-7), lightning (`self.lightning_strike`), dialog, camera back, party steps down to (8, 14). Fires every time. |
| Falcon (map 0x12d) | the existing bottom door tile (7, 25) | if used: dialog, then the party steps diagonally back up the stairs to (8, 24) (`MoveDiagonal(UP, 1, RIGHT, 1)`), so it repeats on every approach; else the usual load of the Falcon. |

**Why (8, 13) and not "four tiles above the entrance".** The approach widens
from the 1-wide entrance corridor (x=8, y=20-21) to a 13-tile landing
(row 17 is x=3..15, rows 15-16 x=1..15) before narrowing to the 1-wide
stairs (x=8, y=10-13). A single tile on the landing can be walked around;
the stairs are the only choke point. Measured by flood-filling real steps in
the emulator (teleporting with `set_party_xy` onto arbitrary tiles bypasses
collision and reports every tile walkable).

**Harness notes.** On the Daryl's Tomb staircase the last step is diagonal:
LEFT from (8, 24) lands on the door tile (7, 25). After `load_state`, start
a move with a short tap (`run(2); hold(btn, frames=4); run(24)`); a long
hold right after a restore can be dropped. Setting `SEALED_GATE_OPENED` by
hand skips the opening cutscene, which can leave gate sprites missing in
screenshots - not a bug in the event.

## Harness Recipes from the Race Project (2026-09)

Additions to "Headless Playtest Harness Patterns" that came out of the
race playtests (all with `tools/playtest`, `Harness`, `navigate`).

- **Transplanting a user's snes9x savestate.**  A `.000` savestate is
  gzip; inside, `#!s9xsnp` blocks with `NAM:len:` headers.  Copy ONLY
  the `RAM`, `SRA`, `VRA`, `REG`, `DMA`, `FIL` blocks into a fresh
  harness state at the matching offsets — transplanting the whole CPU/PPU
  state wedges the core.  That was enough to reproduce a hardlock from a
  player's save, instrument the ROM with a shim, and confirm the fix on
  the same save.
- **Reaching any scene fast: a temporary debug-room warp NPC.**  In
  `event/debug_room.py` add `_add_teleport_npc(self.DEBUG_ROOM, 6, 10,
  direction.DOWN, <map>, <x>, <y>)` (local only — never commit), build
  with `-debug`, then: deck (16,6) → `set_party_xy(15,5)`, face UP, A →
  debug room → `set_party_xy(6,11)`, face UP, A.  NPC talks sometimes
  need 2-3 attempts (re-poke position, `hold('UP',4)`, `press('A',
  hold=8)`).  Pass `entrance_event=True` to the LoadMap when the scene is
  triggered from the map's entrance event; loading straight onto a tile
  event fires it (Doma: map 0x78 tile (33,42)).  Find tile events by
  decoding the map's event table (`0x40000` + 2*map → 5-byte records
  `x, y, addr24`) instead of walking blind.
- **Event-engine state for a hardlock**: script pointer `$E5-$E7`; wait
  flags `$E1` (`$80` = waiting on an object, `$E2` = which); call stack
  `$0594+` (3-byte frames, index `$E8`, sentinel `CA0000`); last opcode
  `$EA`, operands `$EB-$EF`.  A stuck event with `$E1` set on entity 0
  meant a vanilla handler had been entered with the wrong B (see the
  B-high-byte edge above).
- **Field objects**: `$0867 + 0x29*n`, tile X/Y at `+0x13/+0x14`; n
  0x10+ are map NPCs.  Dumping them answers "is the NPC really there?"
  when a screenshot lies (camera does not follow `set_party_xy`).
- **Battle**: enemy HP words `$3BF4 + 2*i`, i = 4..9; pin to 1 and mash
  A.  "Enemy hp 1" *before* the battle starts is stale RAM, not a battle
  — wait for the field to actually go dark/return.
- **Byte-identity as the refactor oracle.**  For code motion or helper
  extraction, build the *race* ROM for two seeds before and after (not
  just the non-race build) and `cmp`; three differing bytes is a branch
  target, hundreds is an allocation shift.  Dump the differing ranges
  and disassemble both sides before deciding whether it matters.
- **Static verification of an injection**: follow the `Call`/`Branch`
  operand (`+0xA0000`) in the built ROM and read the block back; the
  `$EC 0C slot 02 / C0 A0 01 dest` prefix is the runtime kind branch,
  `9E slot` the grant, `EC 0A slot` the theme.
- **Lineup screen**: `A, A, B, B` (second A opens Status; B backs out;
  second B confirms when a group already exists).

## Starting Level Random (`-stlr`) (2026-10)

`-stlr MIN MAX` (`--start-level-random`): each character starts at its own
random level in MIN..MAX (3-99), mutually exclusive with `-stl`. Merged
upstream as ff6wc/dev `b4cff32` (PR #172), branch
`feature/starting-level-random`. Requested as `-slr`, which clashed with
`--start-lores-random`.

**Vanilla mechanism.** `C0/9F78` sets a joining character's level to the
average of the *available* characters' levels (`$1EDE` bits), or to a constant
when nobody is available (`C0/9FC5 LDA #$03`; `-stl` patches the immediate at
`0x09fc6`). `-sal` raises recruits to the roster average (the new recruit is not
part of the average), and is meant to override `-stl`/`-stlr` for characters
recruited in the field.

**Patch** (`data/characters_asm.set_random_starting_levels`): `Reserve
0x09fc3-0x09fc7` becomes RTS / NOP / JMP to a lookup in free C0 space:
`TDC; LDA $EB; CMP #16; BCS default; TAX; LDA table,X; RTS` with a 16-byte
per-character table. The rolled levels are listed in a "Starting Levels"
spoiler section. Uses only C0 free space and no event bits, so it composes
with door rando and ruination. Ruination injects `-stl 6` (easy too, since
the 2026-10 easy rework), so `args/ruin_preprocessor.py` groups `{'-stl', '-stlr'}`: a user
`-stlr` replaces the injected `-stl` instead of failing argparse's mutual
exclusion (merged into this branch 2026-10-12).

## Command Probability Modes (`-compr`/`-compru`) — Rolls, Unique Pool, Calculator (2026-10; superseded 2026-10-29, see "Command Randomization Overhaul")

Prompted by a player report that Shock showed up far more than its 10% in a
flagset with `-com 98989898989898989898989898 -compr ...`.

### How a character is rolled (`data/commands.py`)

1. `-com` explicit picks claim their slots first; 97 holds a slot empty;
   98/99 *reserve* slots for unique/random backfill **before any roll**.
2. `roll_probability_commands`: declarations (`-compr` plus `-comfr` folded
   in) are grouped by percent, highest first, shuffled within a group; each is
   rolled **at most once per character**, stopping when the free slots are
   full. Gau never rolls Fight, so with Fight/Magic/Item at 100% he has two
   skill slots and everyone else one (13 skill slots per seed).
3. Leftovers backfill from the pool: 21 randomizable skills minus `-rec`,
   minus Morph once declared or placed (only one character may hold Morph).

**The report explained:** the `-com 98` marks took every skill slot before
the rolls, so the 25%/10% declarations never applied; every pool command came
from the unique draft and landed in 13/19 ≈ 68% of seeds. **A roll percent is a
per-character chance, not a seed frequency**: a tier is only reached when
every higher tier missed, and a seed has 12 characters, so per-seed odds
compound. Players think in seed frequencies; see the parked tiered-mode idea
below.

### Unique means unique across the seed (PR #173, ff6wc/dev `283d9ef`)

Before the fix `-compru`/`-comfru` only kept the backfill draft unique among
its own slots: rolls were independent (a 100% skill went to all twelve) and the
draft restarted from the full pool. Now one `UniquePool` per seed counts every
skill dealt (explicit, rolled, random fill, draft) and only offers a character
the **least-dealt** legal skills it does not hold, so no skill repeats while
another has been dealt fewer times. In the unique modes the rolls use it too
(a dealt skill is skipped without a roll), characters roll in random order,
and 99 random fills run before the 98/unique draft (matching legacy `-com`).
Counting replaced the old draft refill, which could strand a skill the drafting
character already held (Runic dealt once while ten skills had three).
Consequence: with 13 slots every seed has 13 distinct skills, so seed
frequencies sum to 13. The player's tuned flag
(`100.100.100.12.10.10...` with Shock 2) gives common 61% / rare 26% / Shock 11%
under `-compr`, but 76% / 53% / 33% under the new `-compru`.

**Suplex A Train** (review follow-up, same PR): `guarantee_blitz` now runs
*before* backfill and sees explicit and rolled skills; if nobody holds Blitz
it is dealt into one open backfill slot (counted by the pool), else, with no
backfill slot left, a rolled skill (never explicit or Morph) gives way. It
previously overwrote a backfilled slot even when Blitz was already rolled or
picked, giving two holders. Tests: `tests/test_commands.py`
`test_suplex_train_blitz` (objective switched on).

### Measuring without a ROM

`mod_probability_random_commands` runs on stand-in characters: set
`sys.argv`, `import args`, stub `sys.modules["objectives"]` with
`suplex_train_condition_exists`, give `Commands` a list of 0x20 objects with
`.commands = [0, 0, 0, 0]`. 20,000 seeds take ~12 s and match 1000 real ROM
builds. This is the ground truth for any command-distribution question (the
same pattern as the invariant scripts in `tests/test_commands.py`).

### The calculator (`compr_calculator.xlsx`, delivered to Hans, not in the repo)

- **Flag Builder**: one row per command (percent, `-rec` x), outputs per
  non-Gau character and per seed for `-compr` and `-compru`, plus ready flag
  strings. `-compr` model: each command's keep chance = p × P(fewer than 4
  earlier successes), Poisson-binomial over higher tiers via elementary
  symmetric sums plus the within-tier shuffle. Backfill (rebuilt 2026-10-13):
  a character with b open slots after rolling r pool skills deals a given pool
  skill with chance b/(pool - r), multiplied out over the 12 characters.
  `-compru` model (rebuilt 2026-10-13; "Model Unique" plus hidden MU sheets):
  12 turns, Gau at a uniform position. Per turn, each tier's chance of K
  skills still unrolled (MU Counts) gives the availability; one character
  rolls tier by tier (MU Rolls), with a tier's surplus successes resolved by a
  random subset (hypergeometric, MU Const). The seed's rolled-skill total R
  comes from the tiers' own counts, since a skill is rolled at most once; the
  characters' joint (MU Joint) supplies only how F/M/I varies with R. The draft
  is then exact given (F, R): D = 48 - F - R open slots, U = pool - R unrolled
  skills (+1 if a declared Morph is among the R), each drafted with chance
  min(1, D/U). Accuracy on 104 random flag sets against the real code:
  typically 0.5 points, 9 in 10 within 1.3, worst 2.8 (in-a-seed, tier
  averaged). `-compr` on 48 sets: typically 0.5, worst 1.8. The previous
  mean-field version was off by up to 35 points on sparse declarations.
  Python twins: `compr_model_u4e.py` and `compr_twin.py` (variant `new2`) in
  the session scratchpad.
- **Calculator** tab: tier-based `-compr` only.

### Ruination default (2026-10)

`-ruin` (and easy/hard) injects `-compru` with Fight/Magic/Item 90%, every
skill 24% and Possess 12% (no `-com`, no `-rec`: a declared skill cannot be
excluded). Under seed-wide uniqueness the regular skills sit near 81% of seeds
whatever their percent (about 16-17 skill slots for 21 skills); the main
tier's percent sets how many slots are left for the unique draft, and so how
often the lower-tier Possess (and roll-only Morph) appear. Measured with the
real code (20,000 seeds): 12/11 gives Possess 67% vs 80%; 24/12 gives 40% vs
81% (Morph 73%). Since 2026-10-16 Shock shares Possess's 12% tier (players
asked for both at half the seeds of the rest): Possess 41.1%, Shock 42.0%,
others 82.7% (0.50x / 0.51x; Morph 75.7%).

Expensive checks (2026-10-15): Tzen's thief and both Auction House slots are
`BONUS_ESPER_CHECKS` (`data/ruin_constants.py`). They stay mapped and can hold
an esper or item, but the planner never counts an esper there toward the
required espers (`RewardsObtained[1]`), the available-esper count, or the
pre-plan's esper slots. Before this, 25% of standard seeds (28% hard, 16% easy)
met their required espers only through them. The planner also honours `-ame`
now: at `-ame 1` (the ruination default) the 10,000 GP slot ("Auction House_2")
is item-only, as in the event; it used to get an esper anyway.

Dead checks (accessible checks that could hold a character or esper but hold an
item), measured in-process on 400 standard / 200 easy / 200 hard seeds: about
2.2% of accessible checks in standard and hard (0.3 per seed, 74% of seeds have
none) and 4.7% in easy (0.5 per seed). The planner itself never places an item
where a character or esper fits; every dead check is a check the growth loop
never claimed, filled by the safety backfill in `Events.ruination_mod`.

Fixed: seed 10352 with plain `-ruin` crashed in finalize (`ValueError: 1162 is
not in list`, about 1 seed in 400). Step 5b's last-resort orphan-door pass looks
for a target door in every member cluster, the hub's own included, whose doors
are the `remaining_doors` being spent: it paired South Figaro WoR's door 1162
with itself. It now never picks the door being spent, and a remaining door
chosen as the target is spent too (two hub doors paired, as in step 5). The
2000-plan `tools/ruin_stress.py sweep` then completes every plan.

### Item reward chance: `-rirc` (2026-10-15)

Named `-rdcc` (`--ruination-dead-check-chance`) for its first day; renamed
2026-10-16, since "dead check" only means something when collecting characters
and espers for a Kefka's Tower unlock.

**Flagset default 1% (2026-10-17).** Playtests felt worse without getting all
the espers, so every `-ruin` flagset (standard, hard, easy) now injects
`-rirc 1`: an item on a character/esper check is a rare surprise, and items
come from the ruination-only boss rewards (Dadaluma, Sealed Gate, Phantom
Train smokestack) instead. The formula below remains the default when the
flag is absent (`-ruin custom`, `-no rirc`); a user `-rirc` overrides.

`-rirc PERCENT` (`--ruination-item-reward-chance`): when the planner claims a
check that can hold an item and a character or esper, it is made an item with
this chance. Default: vanilla WC's item share on the slots that can hold a
character or esper and an item,
`(50 - (14 - starting characters + 27 - starting espers)) / 44`
(`data/ruin_constants.standard_item_reward_chance`). A vanilla `-cg` build has 62
reward slots: 33 character/esper/item, 11 esper/item, 6 character/esper and 12
item-only. Item-only slots always hold items, so they stay out (2026-10-16; the
first version divided by all 62). The characters and espers fill the 50
character/esper-capable slots, the 6 character/esper-only ones always take one,
and the leftover items land on the 44 mixed slots. Starting espers are rolled
after planning, so the midpoint of `-stesp` stands in. The default is 22.7% for
vanilla's one-character start, 27.3% with three starting characters, 29.5% with
four. `-rirc 0` draws nothing and is the previous planner exactly (identical
plans on 300 fixed RNG streams).

An item roll happens only while the game keeps enough checks for every
character and esper still to place (`_item_reward_affordable`): the unclaimed
"usable" checks - in the plan's areas, able to hold a character or esper, not
a bonus check, reachable with the game's characters - must still cover the
characters left plus the espers still required (since 2026-10-16, espers or
items, the rolled item itself counting as one). Reserve areas pulled in later
add their usable checks. If the map still runs out of checks
(`_add_reserve_checks`, active only above 0), a reserve area is pulled onto the
branch with the fewest rewards. Measured at the default (full builds, 400
standard / 200 easy / 200 hard): every seed builds; 17.0 accessible checks per
standard seed (14.4 at `-rirc 0`), 3.7 of them items where a character or esper
could have been (25% of item-capable checks);
easy 13.6 and 3.4; hard 17.1 and 3.6. At the first default (38.7%) a standard
seed had 18.3 and 5.2.

**Items count toward `-rce`'s second number (2026-10-16).** `-rce C.E` asks
for C characters and E espers *or item rewards*: a non-bonus check the planner
claims as an item counts like an esper (`process_rewards`), the pre-plan's
slot count takes every non-bonus check (`slots_in`), and the affordability
rule counts the item being rolled (`second_left = E - obtained - 1`). Bonus
checks (Tzen, Auction House) count for neither. Before, item rolls made the
map grow to find E espers anyway. Planner-only measurement (150 plans,
`-rce 6.9`, three-character start, rooms / non-bonus checks per plan):

| `-rirc` | before | after |
|---|---|---|
| 0 | 141 / 12.3 | 141 / 12.3 (identical) |
| 27.3 (default) | 163 / 15.5 | 147 / 12.6 |
| 50 | 180 / 17.8 | 154 / 13.1 |
| 100 | 193 / 18.7 | 188 / 15.6 |

At very high chances maps still grow: once E is met, items keep rolling on
character-capable checks and delay the remaining characters (at 100%: 11.8
items + 0.8 espers for E = 9). Not changed; a possible rule is no item rolls
once E is met while characters are still owed.

The item rolls exposed planner reward types the events don't have: Floating
Continent 1/3 and the Veldt are character/esper slots in their events but were
listed with ITEM. Fixed in `ROOM_REWARD`; `tests/test_ruin_item_rewards.py`
compares every planner type with its event slot when `ff3.smc` is present.

Level cap by mode: standard `-ruin` injects a soft cap `-lc 48 10`, `-ruin hard`
a hard cap `-lc 48` (`RUIN_HARD_OVERRIDES`), and `-ruin easy` none
(`RUIN_EASY_OVERRIDES` drops it). Until 2026-10-16 these were `-lc 43 5` /
`-lc 43`; players found the 43 soft cap too sharp and too early for late-game
strategies. The injector reads a flag's values up to the
next flag token (`value_count`), so an override may give fewer values than the
`FLAGS_WITH_ARGS` maximum.

### Ruination boss item rewards (2026-10-16)

Two item-only rewards exist only in ruination. On a shuffled map, the bosses
that guard them are often optional:

- **Dadaluma** (Zozo, map 0xdd, object 0x1d at (30,14)).
  `Zozo.init_rewards` adds a second, ITEM slot, `dadaluma_reward`. After his
  battle, CA/96B5 now calls a routine that runs the original
  `42 1D B9 4B D7 4A 96` (hide him, update his bits, start the fade-in), then
  `WaitForFade`, `AddItem`, the item's "Received" dialog and `FinishCheck`.
  Without the wait, the dialog box opened while the screen was still dark. His
  show bit, NPC bit 0x34a, is already set at game start, so he is there
  without any setup.

  Walking route from the 12F door (615; the party lands at (35,16)): left to
  (30,16), down to (30,17), right up the flight to (34,14), up to (34,13),
  left along the walkway to (30,13), then face down and talk. Afterwards his
  tile is free: down to (30,14), right up the top flight to (34,11), up to
  (34,10), left to (33,10), and up into the 14F door (619).

  The 10F door (614) also connects: a staircase climbs from its ledge to 12F
  and Dadaluma, so `ZOZb08` is one room as defined (confirmed in play; an
  emulator walk on 2026-10-16 missed the staircase and wrongly called the
  ledge a dead end).
- **Sealed Gate terminus boss** (map 0x187, room `HUB52-ruin`). The gate's
  reward slot, formerly character/esper/item, is item-only in ruination. Its
  ruination script was never installed, but the backfill could still put a
  spare character or esper in it, where nobody could reach them. The reward is
  given after the post-battle `FadeInScreen` + `WaitForFade`, before the party
  turns to the gate and it opens.

- **Phantom Train smokestack boss** (added 2026-10-16). `PhantomTrain.init_rewards`
  adds an ITEM slot, `smokestack_reward`, in ruination. The first smokestack
  win runs the "ensure reward" script (`phantom_train_mod`, reached from
  CB/BA06). In classic WC that gives the Phantom Train reward if the caboose
  hasn't; in ruination it never does (the reward is the caboose's alone, where
  the planner puts it). Instead, if `DEFEATED_PHANTOM_TRAIN` is still clear:
  `FadeInScreen` + `WaitForFade`, the item, its dialog and `FinishCheck`, then
  the existing exit. Repeat
  fights (for the Suplex A Train objective) take the `door_rando_mod` branch
  at the smokestack, which fights the vanilla GhostTrain pack and goes
  straight to the exit, so the item comes once. Checked by the compiled
  bytes (bit 0x03B skip, `96 5C 80 xx`, dialog, FinishCheck, no main reward);
  play-test seed `-s 76 -ruin -debug -debug_dest PHT02-ruin PHT08 PHT12`
  (Sabin starts; all three rooms off the school's middle door). Note the
  smokestack event also needs map bits 0x1B0/0x1B4 (set in the locomotive)
  besides the `pt2` switches and Sabin.

- **Ferry sea boss** (added 2026-10-24). Ruination moves the Narshe Battle
  boss (Kefka at Narshe) to the ferry. The reward is its own ruination-only
  event, `event/ferry_boss.py` (`FerryBoss`, "Ferry Boss", one ITEM slot),
  so the Narshe Battle check keeps its own C|E|I slot in case it ever joins
  the ruination map (for now it is still a never-mapped backfill).
  `Events.ruination_mod` passes the Ferry Boss item to
  `fix_ferry_connections`. (The first version, the same day, made the Narshe
  Battle slot item-only instead.) The first voyage's battle runs on field map 0x009
  (the world map can't show dialogs); right after it, the shared routine
  `_ferry_build_boss_reward` hides NPC slots 0x10-0x2F (WC puts a character
  lineup on that map; `-debug` adds more) and the party, fades in on the map's
  black background, gives the item with its dialog and `FinishCheck`, fades
  out, and the voyage resumes to the destination. Later voyages skip the
  battle (`FINISHED_NARSHE_BATTLE`) and so the item. If fewer than two ports
  are mapped the ferry doesn't run and the item can't be had (still logged).
  Regression scenario `ruin_ferry_boss_item` (searches for a seed whose ferry
  runs from South Figaro under `-maptest SFIb30`).

None of these slots is in the planner (`ROOM_REWARD`). Both are filled by the
`Events.ruination_mod` backfill and stay out of the `-rirc` math, like every
item-only slot. The spoiler lists them as "Item (Dadaluma)",
"Item (terminus boss)", "Item (smokestack boss)", and a "Ferry Boss" event
line for the sea boss. In the emulator, the item arrives 45 frames after the
battle, with the map on screen, and at the gate the opening animation plays
once the dialog closes. The regression scenario `ruin_boss_items` walks both
for real on one seed, `-ruin -maptest ZOZb08@615/619 HUB52-ruin` (the
`ROOM@IN/OUT` syntax, `doors/plan/ruination/maptest.py`, picks the door each
`-maptest` room is entered by and the door it chains onward by). The
extra slots add RNG draws, so every ruination seed's rewards reshuffled, but
the maps did not: the ruination goldens were re-recorded and the non-ruination
ones are unchanged.

**Changing any -ruin default reshuffles every seed** (`seed.py`:
`random.seed(seed + flags)`), maps included: re-record the golden ruination
configs, and expect fixed-seed regression scenarios to lose their routes. The
Phoenix and lite-save scenarios now search for a routable seed
(`build_routable` in `tools/playtest/regressions.py`).

### Parked idea: tiered command mode (not implemented)

Seed-level targets instead of per-character percents: tiers Required /
Common 60 / Rare 25 / Very Rare 10 / Ultra Rare 5 / Removed (`-rec`), one flag
per tier listing ids. Back end: flip one coin per skill at its seed
percentage (redraw if more skills than slots, with a startup calibration so the
redraw doesn't bias), give each chosen skill one slot, fill leftovers with
tier-weighted duplicates (or uniquely from Common), shuffle onto characters.
Fight/Magic/Item tiers would act per character.

## Experience Table & Level Cap (`-lc`) (2026-10)

### The table (vanilla)

`ED/8220-ED/82E3`: 98 little-endian words; entry *i* = experience from level
*i*+1 to *i*+2, **divided by 8**. No totals are stored: every reader sums the
entries in 24 bits and shifts left 3 times.

| Reader | What it does |
|---|---|
| `C0/A235` (called from `C0/9F70`, `C0/A158`) | set a character's experience (`$1611-$1613`) to the total for their level (`$1608,Y`); used by `-stl`/`-stlr`/`-sal` |
| `C3/60CA` | menu: total for the next level (32-bit shift) |
| `C2/606D` | battle level-up: `ADC $ED821E,X` from level×2 down, compare with experience, `JSR C2/60C2` to gain a level, loop (multiple level-ups per battle), stop at 99 |

Level-up gains: HP `E6/F49E + new level` (table starts at `E6/F4A0`), MP
`E6/F500 + new level` (starts `E6/F502`: 4, 4, 5, 5, 6...). `C2/6235` adds
battle experience and caps it at **15,000,000** (constant at `C2/6276`). Level
99 needs 2,637,112; the last step (98→99) is a hand-set 11111 × 8 = 88,888. The
largest one step can cost is 65535 × 8 = 524,280 (≈ total for level 58).

### `-lc` (branch `feature/level-cap`; merged into `door_rando_ruin_rewrite` 2026-10-12 for playtesting, not yet upstream)

`-lc LEVEL` = hard cap: battle's experience cap at `C2/6276` (vanilla
15,000,000, read only by `C2/6235`, which clamps the total after every award,
Exp. Egg included) is set to the total for LEVEL, so LEVEL is reachable and
LEVEL+1 never is; the experience table stays vanilla. Verified in the emulator
(2026-10-13, `-lc 10`): party at L9 with 2,926 went to L10 with exactly 2,976
after one battle and did not move after a second. A character placed above
the cap keeps their level and never levels again. (The first version filled
the table with 65535 from LEVEL on, which grinding could still pass, up to
L58 for a cap of 30.) The status screen shows 0 "for level up" at or above
the cap: vanilla's level-99 check (`C3/60A6 CMP #$63 / BEQ`, in `C3/60A0`,
whose only caller is the status screen) becomes `CMP #LEVEL / BCS`
(`set_menu_level_cap`); checked in the emulator at, below and above the cap. `-lc MEAN WIDTH` = soft cap, table plus vanilla battle cap; when the
highest level reachable under the 15,000,000 battle cap is below 99, the same
status-menu patch is applied at that level (`level_cap.highest_level`), so
the screen shows 0 there instead of freezing on an unreachable remainder
(104,720 at L73 for `-lc 40 5`; emulator-checked: L73 at 15M shows 0, L72 at
14,156,160 shows 424,280, a placed L75 shows 0). Harness note: when poking
level/experience into WRAM for a menu check, keep the experience at or above
the level's own total; below it the menu shows a "for level up" larger than any
one step (an unreachable state, not a bug). Soft cap (LEVEL 2-98 and MEAN 1-99 whole numbers; WIDTH 0.1-99 with at most one
decimal place):
`step(L) = min(65535, round(default(L) × (1 + 10^((L - MEAN) / WIDTH))))`,
never below default, doubling from MEAN to MEAN+1; every WIDTH levels past
MEAN multiply the extra cost by 10. Base 10 replaced e after playtesting
(2026-10-12): width 1 in base e (×2, ×3.7, ×8.4, ×21...) turned on too
slowly; base 10 gives ×2, ×11, ×101, then the maximum. It is the old curve
with WIDTH / ln 10. Code:
`data/level_cap.py` (pure, ROM-free; tested in `tests/test_level_cap.py`),
applied by `Characters.mod_level_cap`, flag in `args/xpmpgp.py`, spoiler
section "Level Cap: Total Exp (Default)" (with the experience cap). The flags menu ("Exp, MP, GP")
always has a Level Cap row: the level for a hard cap, "Soft M/W", or "None"
(longest "Soft 99/98.5", 23 of the row's 26 characters).
That row lengthens the menu text and shifts later free-space allocations, so
adding it changed every golden ROM (re-recorded; verified byte-identical to
the pre-merge tree plus only that row).

**Two hazards the soft cap handles.** (1) Past the 15,000,000 battle cap no
level can be reached. (2) The 24-bit sum wraps once the
summed entries reach 2^21 (~16.8M experience); a character *placed* there by
`-stl`/`-stlr`/`-sal` would get garbage experience and level straight to 99 in
the next battle. `guard_wrap` sets every step past the 15M point to 1
(unreachable anyway), keeping the sum below the wrap for every cap. Rounding
note: rounding *up* turned 4 × 1.0004 into 5 (+25% at level 1); use nearest.

## Ruination Treasure Chests & `-rrtc` (2026-10-25)

### The chest table

`tools/ruin_chest_rooms.py VANILLA.smc [--write]` puts each vanilla chest
(MIAB included) in the ruination room(s) it can be opened from.
`--write` regenerates two files:

- `claude_reference/ruination_chests.csv`: one row per chest, with id,
  `area_chests` area, map, map name, x/y, type, rooms, and `how`, which is
  `flood`, `reviewed` or `kt`.
- `data/ruin_chests.py`: `ROOM_CHESTS`, the chest count per room;
  `KT_CHESTS`, Kefka's Tower's 16 chests, which are tallied apart because
  its lanes are not branch rooms; and `CHEST_GATES`.

`tests/test_ruin_treasure.py` checks the data file still matches the
generator.

Method: a flood fill over each map's BG1 layout and tile properties.

- **Decoding.** The tile-property set is **planar**: 256 first bytes, then
  256 second bytes.
- **Movement** follows C0/4E3D:
  - The second byte holds the exits the current tile allows: up 08,
    right 01, down 04, left 02.
  - A destination whose first byte has `&7 == 7` is a wall.
  - Z-levels are bits 0–1; bit 2 marks a bridge.
  - First-byte bits 6 and 7 mark up-right and up-left stairs. On stairs,
    horizontal steps go diagonal and **ignore the exit bits**.
- **Doors** are often wall tiles. Each room floods from its door tiles'
  neighbours, and an exit is taken from any tile next to it.
- **Room boundaries.** Exits that ruination does not shuffle carry the fill
  to their arrival point. Shuffled doors **and locked exits** stop it (the
  lock bug had leaked MTZ04 into ZOZr04).

What the fill cannot see was settled by Hans's review (`REVIEWED_*` in the
tool): event-driven areas (Magitek Factory, Zone Eater, Fanatic's Tower, the
Imperial Base basement, Phoenix Cave, Floating Continent), NPC-blocked splits
(the Phantom Train cars, Umaro's cave), replicas, unused maps, and WoB/WoR
copies.

- **South Figaro: 23.** 8 outside (WoR map 0x4a, ids 35–42) and 15 inside.
  The WoB outside chests 43–50 sit on the same tiles on 0x4b. The fill leaks
  onto 0x4b through the shared interiors, so they are excluded.
- **Thamasa: 6.** 5 outside and 1 in Strago's house. The outside five are
  the pre-Leo map 0x157's chests, which `data/chests.py` `copy_thamasa_chests`
  copies onto WoR 0x158 (they don't show in a map editor). `CHEST_COPIES`
  places them there.
- **Albrook: 6.** Outside: 203 (WoR) and 208 (docks). Inside: 204–207.
- **Tzen: 8**, all in the collapsing house. `CHEST_GATES` counts them only
  when the Collapsing House check can be done (SABIN in the game).

Totals: 227 room chests plus 16 in Kefka's Tower.

Per seed (census of 100 seeds per mode, verifier reachability, Kefka's Tower
excluded):

| Mode | Mean | Sd | p10 | Median | p90 | Range |
|---|---|---|---|---|---|---|
| Easy | 67 | 19 | 43 | 67 | 95 | 30–117 |
| Standard | 75 | 19 | 55 | 75 | 101 | 38–135 |
| Hard | 76 | 18 | 55 | 77 | 105 | 41–123 |

- About 3 per seed are MIAB.
- The census script (`ht_census.py`, scratchpad only) builds the seed
  in-process and takes reachable rooms from the softlock-verifier graph, keyed
  with the party plus the planned characters. About a third of branch member
  rooms are never wired in.
- High-tier (`-ir ruin`) items before Kefka's Tower, from the same census:
  easy 6.4, standard 4.4, hard 4.4, plus 3 in Kefka's Tower. The Opera House
  needs Celes, so a Dirt Drgn there is Celes-gated; the census ignores this,
  which hardly moves the means.

### `-rrtc MIN` (`--ruination-require-treasure-count`)

Default 0 (off). With 0, nothing draws differently and the goldens are
unchanged. It is not in any `-ruin` flagset. The code is in
`doors/plan/ruination/finalize.py`, section "Treasure rescue".

**Target.** Branches close in order. Branch i of n aims for a cumulative
share, `ceil(MIN*(i+1)/n)`, minus what the earlier branches already hold.
"Holds" means the rooms in the hub cluster plus downstream clusters,
counted with `_room_chests`, which applies the gates.

**Treasure rooms** (`_treasure_shape`) must have:

- 1 or 2 doors;
- no traps, pits, keys or locks;
- not be a terminus;
- no forced or protected exits;
- no unclaimed check that can't hold an esper or item.

**Where they come from.** The branch's own unwired rooms come first, then
rooms of unused reserve areas. Pulled rooms go through `_take_room`, which
is now shared with `_pull_town` and registers the area's shops.

**Unclaimed checks** in a treasure room go into `dead_check_restrictions` as
ESPER|ITEM, the same treatment Ebot's Rock gets, so the backfill never puts
an unplanned character there. `RuinMap.restore_restricted_types()` puts the
slots' original `possible_types` back after the safety pass. Without that,
`Events.validate` (the count of char/esper-only slots) fails. Ebot's Rock
had the same latent bug.

**The algorithm:**

1. **Before step 5.** While the hub has more doors than dead ends (step 5
   would pair the spare doors together) and the branch is short, single-door
   treasure rooms are added as dead ends. Each one saves a door from being
   paired.
2. **Just before step 6** (doors ≤ dead ends). While the branch is short,
   either:
   - add a single-door room with more chests than the poorest dead end step 6
     would pick (it displaces that one), or
   - wire a two-door room in line. It is door-neutral: its other door
     replaces the spent one.
3. **Step 6** sorts the dead ends terminus first, then richest first. The
   sort comes after the usual shuffle, so ties stay random.
4. **The pick** is weighted by chest count.
5. **`finalize_plan`** raises `RuinPlanError` if the total is short, and
   `plan.py` re-rolls (up to 10 attempts).

Measured (grow+finalize, 60 seeds, std-like config):

| MIN | Plans OK | Mean | Median | Mean attempts |
|---|---|---|---|---|
| 0 | 60/60 | 73 | 67 | 1.2 |
| 80 | 60/60 | 98 | 93 | 1.5 |
| 100 | 60/60 | 110 | 106 | 1.8 |
| 120 | 59/60 | 125 | 121 | 2.2 |
| 140 | 53/60 | 142 | 140 | 3.4 |

- An independent verifier census of `-ruin -rrtc 110` builds found 110–126
  chests, against 37–93 for the same seeds without the flag.
- Allowing esper/item check rooms (South Figaro's 23, Phoenix Cave's 9,
  Tzen's 8, Fanatic's Tower's 6) is what made 120 work. Without them,
  candidates ran out (49/60 plans at 120).
- **Default since 2026-10-28:** every `-ruin` flagset injects `-rrtc 55`
  (`RUIN_DEFAULT_FLAGS`, after `-rirc`; `-no rrtc` removes it). About a
  tenth of plain plans fall below 55 (p10 is 43–55 by mode), so the cost
  is small. Over 60 plans each: 1.25 attempts per plan at -rce 6.9 and
  1.38 at 6.6, against 1.22 without it; every plan built; means 86 and 78
  chests.
  - The flag-string change reshuffled every ruin seed; the six ruin goldens
    were re-recorded.
  - Two emulator scenarios lost their routes. `unequip_all_away` now uses
    `build_routable`.
  - `lite_save_markers`' new seed routes through Owzer's painting room,
    whose exit 581 sits at the foot of diagonal stairs.
    `tools/playtest/route.step_door` now also tries horizontal steps from
    one row above or below (`navigate.step_through(..., rise=±1)`).
    `navigate.jumped` counts a landing on the same map as a transition
    (581 itself leads to map 207 in the atlas).
- Possible refinements:
  - three-or-more-door rooms as in-line candidates;
  - a per-branch floor rather than a cumulative one;
  - counting only chests the walk passes (a dead end is a detour).

## In-game Flags menu blank on `-ruin easy` (2026-10-27)

**Symptom.** `-ruin easy` seeds showed an empty Flags page in the pregame
menu. Standard and hard seeds were fine.

**Cause.** The Flags menu (`menus/flags.py`) is one scroll area with a line
per option, a title per group and a blank line between groups. The scroll
area code (`menus/pregame_track_scroll_area.py`) works in 8-bit line
indices. The draw routine compares the line index against `len(self.lines)`
as an 8-bit immediate, so at 256 lines the compare value is 0 and every line
draws blank.

Line counts for seed 5:

| Mode | Lines |
|---|---|
| Standard | 252 |
| Hard | 253 |
| Easy | 256 |

Easy has extra flags (starting items, `-rrt`, ...) on top of the 24
per-command `-compru` chance lines and the ruination entries.

**Fix.**

- `MAX_LINES = 255`. `ScrollArea` now asserts it at build time, so an
  overflow fails the build instead of shipping a blank menu.
- `Flags.fit_lines()` only acts when the menu is over the limit. It drops
  just enough of the blank separators between groups, starting from the
  bottom (group titles stay blue). Easy loses one, the blank line before
  Doors, and lands at exactly 255; there are about 30 to spare. If the menu
  is still too long with every separator gone, it cuts the end and adds a
  "(more in the log)" line. Submenu line indices are shifted to match.
- Test: `tests/test_flags_menu.py`.
- Verified in the emulator: the old easy ROM shows an empty Flags page; the
  fixed one scrolls from Settings to the last Doors line.

**Follow-up (same day): command chances moved to a submenu.** The 24
per-command `-compr`/`-compru` lines are now one Flags line, "Chances 24 …".
It opens `menus/flags_command_chances.py` (`FlagsCommandChances`, menu
number 18), laid out in two columns like the Item Rewards submenu. The
spoiler log still lists every chance (`args/commands.options` is
unchanged; only `menu()` swaps the lines out).

Flags line counts for seed 5:

| Mode | Lines |
|---|---|
| Standard | 229 |
| Hard | 230 |
| Easy | 233 |

All three keep every separator. `fit_lines` stays as the safety net.

**Bank C3 was the real constraint.** A new scroll area costs C3 code, and
C3 had 96 bytes free with the new submenu on `-ruin hard`; `-rc` (the
Require Characters submenu) then failed with `RomSpaceError` in
`menus/buy.py`. Each scroll area's invoke routine (91 bytes, seven of
them) now lives in F0. It calls the C3 routines through
`c3.eggers_jump`, and leaves a 5-byte `JSL; RTS` stub in C3. That brings
C3 free to 698 bytes on `-ruin hard`.

Verified in the emulator:

- Pregame: Objectives, Flags, and the Chances, Item Rewards, Remove Spells
  and Require Chars submenus.
- In-game Track menu: Objectives, Checks, Progress and Flags.
- B from a submenu returns to the top of Flags, as before.

**Commands section trimmed (2026-10-27, menu only; the log keeps every
row).**

- Random Exclude shows one row per actual exclusion, and a single "None"
  row when there are none (it used to pad to six).
- In the probability modes, the blank row before Shuffle Commands is
  dropped unless a per-character `-com` list is shown above it.
- Shuffle Commands appears only when `-scc` is on. There, `-scc`
  (`shuffle_full_random_commands`) only swaps whole command sets between
  characters. The rolls are already per character, and in unique mode the
  roll order is shuffled, so `-scc` only matters for commands pinned with
  `-com`.
- Ruin menus now read: Random Mode / Chances 24 … / Random Exclude None.

Goldens were re-recorded: ROM bytes only, logs identical. Measure C3 use
with a wrapper on `memory.space.Allocate`; `Space.heaps[Bank.C3].available`
is a property.

## `-ruin fast` preset (2026-10-28)

Hans's spec: standard, plus these pieces of easy.

| Flag | Fast | Standard |
|---|---|---|
| `-rce` | `6.6` (6 characters + 6 espers/items) | `6.9` |
| `-oc` / `-od` | `58.1.1.4.3.3` / `58.1.1.4.6.6`: High Tier Item at 3 and 6 espers found | none |
| Starting party | four (`-sc4 random`) | three |
| `-esr` | `5 5` | `3 5` |
| `-ebr` | `100` | `88` |
| `-lc` | none (no level cap) | `48 10` |
| `-rrt` | on: a shop town on every branch | off |
| `-sj` | `12` junk items (easy's) | none |
| `-xpm` | `10`; fast's own | `8` |
| `-lsced` / `-hmced` / `-xgced` | `2.5` each; fast's own | `2` each |

Everything else is standard: 6000 gp, 1/4 sell
prices, `-chrm 7 0`, no potions, fenix downs or Warp Stones, `-rrtc 55`,
`-rirc 1`. Revised the same day: the first version had `-sws 3` and no
junk, with standard's `-xpm 8`; enemy scaling went to 2.5 (from 2) on
2026-10-29.

Implementation:

- `RUIN_FAST_OVERRIDES` and `RUIN_FAST_EXTRAS` in `args/ruin_preprocessor.py`.
- `fast` added to the `-ruin` choices and to the flag-string modes in
  `args/doors.py`, so a logged string re-expands as fast.
- Tests: `test_fast_is_standard_with_easy_map_size`, which checks that the
  only flags added beyond standard are `-oc -od -rrt -sc4 -sj`.
- Golden config `ruinfast` (`-ruin fast -s 1002`).
- The `-ruin` help's stale easy objective text ("2, 4 and 6") now reads
  "3 and 6".

Checks:

- Eight seeds built, with 3 plan re-rolls in total.
- Flags menu: 224 lines.
- Emulator (first version): four party members and three Warp Stones at the
  start, from a build without `-debug` (`-debug` adds 99 Warp Stones and 3
  Dried Meat).

Like easy, the 6-espers objective relies on the map's six esper/item
checks; a 1% `-rirc` item roll there leaves it to bonus or auction espers.

## Command Randomization Overhaul: `-comr`/`-comru`/`-comw` (2026-10-29)

Branch `feature/command-randomization-utility-update` (off `ff6wc/dev`
92c5c32, meant as the upstream PR that replaces `-compr`/`-compru`/
`-comfr`/`-comfru`/`-rec`, which were only on `dev`). Cherry-picked onto
`door_rando_ruin_rewrite`. `main` was fast-forwarded to `ff6wc/dev` first.

### Why the percent tiers were unintuitive (measured on the real code)

1. **Higher tiers took the slots first.** Each character rolled the highest
   tier first, so a skill set 1% above the rest won its slot by ordering.
   With Jump 26, Lore 25 and the rest at 24, Jump and Lore appeared in 98% of
   seeds against 81% for the others.
2. **The unique backfill floored every skill.** Unrolled slots were drafted
   from the least-dealt skills, so a 1% skill still landed in about 45% of
   seeds. Doubling every percent (52.51.50.25) put Jump and Lore at 100% and
   Shock at 16%.
3. **Fight/Magic/Item were in the same tier list.** Skills at 90% shared their
   tier, and every skill appeared in every seed.
4. **Shared mode (`-compr`) was worse.** Per character, 24/12 gave Shock 0.5%
   against 7.3% for the others.

### The constraint

With F/M/I at 90%, a seed has about 16.5 skill slots for 21 skills (13 at
100%). Under `-comru` the seed frequencies sum to about 16.5, and the slot
count swings with the F/M/I rolls. A seed with more slots than the heavy
skills can fill uniquely has to give the rest to lighter skills. Hans
accepted that distortion as the price of `u`.

### Design

- **`-comr F.M.I` / `-comru F.M.I`** randomize every slot. One percent covers
  all three. Gau never gets Fight.
- **`-comw GROUP:WEIGHT,...`**
  - Groups use names or ids joined by `.` (names ignore case and punctuation).
  - Unlisted skills weigh 1.
  - Tier names: `common` 1, `uncommon` 0.5, `rare` 0.25, `veryrare` 0.1,
    `legendary` 0.03, `never` 0.
  - `always[:W]` (Hans: default W 1) guarantees one holder, through the Blitz
    guarantee's slot logic (`deal_always`), and others draw at W.
  - `none` sets the empty-slot weight (replaces `-compr 97`).
  - Canonical output: always first, then heaviest; skills in id order.
- **`-comr` draw:** per-character `weighted_choice` among the skills it lacks.
  Morph has one holder.
- **`-comru` draw:** `unique_skills` takes the least-dealt legal skills first.
  Each round's skills are chosen together by `share_sample` (systematic
  sampling, inclusion `min(1, c*w)`) and matched to slots so no character
  gets a skill it holds (`place_skills`, augmenting paths). Drawing one at a
  time, "each pick 0.1x as likely", is less faithful because the commons run
  out mid-draw:

  | Setting | One at a time | Share draw |
  |---|---|---|
  | weight 0.5, F/M/I 90% | 0.72x | 0.51x |
  | weight 0.5, F/M/I 100% | 0.62x | 0.50x |
  | four skills at 0.1, F/M/I 100% | 0.16x | 0.10x |

- **Order of dealing:** explicit `-com` picks, then always, then repeat draws
  (99 slots and `-comr`), then unique draws (98 slots and `-comru`). A 98
  never repeats a 99's pick.
- **`-com` alone:** equal weights draw through `random.choice` exactly as
  before. Uneven weights use `weighted_choice` for 99 slots and `share_sample`
  for 98 slots.
  - Verified: `main` and feature builds of `-s 7` with no command flags,
    `-com 99…` and `-com 98… -scc` have identical spoilers except the flags
    summary rows. The ROM differs only through the menu text.
- **Retired flags** keep hidden argparse stubs that error with the new form.
  `-rec1`–`-rec6` (in `main`) become weight 0; using one together with a
  `-comw` weight on the same skill is an error.
- **Menu:** Random Mode (Unique/Repeats), Fight/Magic/Item, Shuffle Commands
  (hidden under `-comr`/`-comru` unless on), and a Skill Weights submenu
  (`FlagsCommandWeights`, menu number 18). The log lists every weight.
- **C3 on `dev`:** 996 bytes free with all four submenus (1200 before). The
  ruin branch also has the F0 invoke move.
- **Tests:** `tests/test_commands.py`, rewritten. A fake-character harness
  checks:
  - invariants: unique, repeat, composed with `-com`, cycling;
  - ratios within tolerance;
  - doubling every weight gives identical seeds;
  - the empty-slot rate and the Suplex Blitz guarantee.
- **`tools/command_odds.py`:** prints seed and character frequencies for any
  flags.
- **Ruin defaults:** `-comru 90 -comw shock.possess:0.5` gives 82.5% / 42%,
  as the tiers did. Same day, Hans moved Shock/Possess to `rare` (0.25,
  logged as `:0.25`): 23% of seeds against 84.5% for other skills (0.28x;
  the commons saturate slightly). Morph now behaves like any skill (about 81%; it was 75%
  when roll-only).
  - Exclusivity groups: `{-com, -comr, -comru}` and `{-comw, -rec1..6}`.
  - A user `-comw` comes after the injected one and argparse's last value
    wins.

### Harness fixes found by the reshuffled seeds

- **Random encounters** (Narshe WoR) stalled `step_through`.
  `navigate.step_through` now sets `$1EB9` bit 5 (encounters disabled) for
  the walk and restores it afterwards; `in_battle` (`$3ED8 != $FF`) and
  `clear_battle` remain as a fallback.
- **A teleport onto a door's step tile** (Narshe WoR school door 144) left
  the party unable to walk in. `step_door` now also tries straight walks from
  two tiles out.
- **The same-map jump check** measured from the door. A teleport off the map
  edge (South Figaro's long edge exits) looked like a jump; it now measures
  from where the party started, and off-map approaches are skipped.
- **`unequip_all_away`:** a 2-frame RIGHT tap right after the Y party switch
  could be dropped. It now holds RIGHT for 8 frames (the ghost blocks the
  step).

### Old flags kept for presets (ruin branch only, 2026-10-30)

Hans asked that `-compr`, `-compru`, `-comfr` and `-comfru` keep working on
`door_rando_ruin_rewrite`, because some presets use them. The PR branch
still retires them.

- **Legacy mode.** `args/commands.py` `_legacy_mode` turns on when a seed has
  only old flags (the percent families, `-rec`, `-recN`) and none of
  `-comr`/`-comru`/`-comw`. It then runs the pre-overhaul code verbatim:
  - `args/legacy_commands.py`: parsing, canonical flags, options, menu;
  - `data/commands_legacy.py` `LegacyCommands`: the tier rolls, `UniquePool`
    and backfill;
  - `menus/flags_command_chances.py`: menu number 18, shared with Weights,
    since a seed only ever uses one of them.
- **Errors and new mode.** Mixing old percent flags with new flags is an
  error. `-rec` alongside new flags is weight 0.
- **`-ruin` interplay.** The old percent flags also suppress the injected
  `-comw` (`EXTRA_SUPPRESSED` in the ruin preprocessor), and `-rec` joined
  the `-comw` exclusivity group.
- **Verified.** Six old presets built at `c6019a2` (pre-overhaul) and now give
  byte-identical ROMs:
  - `-ruin -compru <the old ruin lists>`;
  - `-ruin hard -comfru 90.90.90 -rec 28.27`;
  - `-com 99… -rec1 28 -rec2 27`;
  - `-comfr … -rec 16 -scc`;
  - `-compr …`;
  - `-com 05999898… -compru 28.27 50.25 -comfru 100.100.100`.
- **Pitfall.** The first version named the module `args/commands_legacy.py`.
  The `args` package copies every parsed attribute onto itself, so the
  `args.commands_legacy = True` flag shadowed the submodule. The module is
  now `args/legacy_commands.py`.

### `other` and `randomN` weight groups (2026-10-30)

- **`other:W`** weighs every skill no other `-comw` entry names (or `-recN`
  excludes), wherever it is listed; never the empty slot; not `always`; a group
  of its own. The canonical `-comw` is the shortest of the plain and `other`
  forms, so the long list and `dance:1,other:0` print and seed the same.
- **`randomN:W`** (`random` = `random1`) gives weight W to N skills drawn per
  seed from the unnamed ones. Draws happen after the rng is seeded
  (`args/arguments.py`, beside the `-rc` resolve; no rng use without groups), so
  the flag string keeps `randomN` and the seed decides the picks. Groups draw
  disjointly; `other` weighs what they leave; named skills stay listed in the
  canonical form (naming one keeps it out of the draws). The Flags menu and log
  show the resulting weights, and the log names each group's draw.
  - `random:1,other:0` with `-comru 75.0.100`: everyone has the same random skill.
  - `random3:1,other:0`: everyone draws from the same three.
  - Until the Morph change below, a draw that left Morph as the only dealable
    skill was redrawn (Morph had one holder).

## Morph for any number of characters (2026-10-30)

Upstream branch `feature/morph-multiple-characters`, cherry-picked here. Since
2026-10-31 it sits on top of PR #178's branch (`04add1e`), so its PR (to follow
#178) carries only `bd78d94` (battle) and `b286eca` (commands, reconciled with
#178's code). The first version, on `dev`, is kept locally as
`backup/morph-on-dev` (`4307f45`, `39e4ba4`).

**Why Morph had one holder.** Vanilla keeps one timer and one morphed entity:
`$3EE2` (morphed entity, `$FF` none), gauge `$3F30-31` (counts down from
`$FFFF`), drain `$3F32` (from the supply at morph start), supply `$1CF6`
(save data). Morph starting (C2/0B01) returns if `$3EE2` holds anyone, the
battle loop (C2/1141) ticks only `X == $3EE2`, and morph ending (C2/0AE7)
clears `$3EE2` and the gauge whoever ends it. A second user got Morph with no
timer, and the first revert stopped the other's timer: unlimited Morph. After
battle (C2/5E2F) one character id (Terra; `update_morph_character` patched in
the holder) added the battle's magic points to the supply.

**`battle/morph.py`.** `$3EE2` now means "timer running"; who is morphed is
each character's status bit (`$3EF9,X` bit 3). Hooks:
- C2/1143: every morphed party member drains the shared gauge each tick (two
  morphed use the supply twice as fast);
- C2/122C: the gauge running out queues Revert for every morphed member;
- C2/0AE8 (+ NOPs at C2/0AFA): a revert stops the timer and keeps the unused
  supply share only when nobody else is still morphed;
- C2/2461: the battle-start/phase flag marks every morphed character;
- C2/5E2F: after battle, every living party member with Morph among its four
  commands (`$1616-$1619` + `$3010,Y`) adds 2 x the battle's magic points (the
  `-mpm` divide at C2/5E3F still applies to each).
Morph starting is unchanged: the first starts the timer, later ones join it.

**When the supply grows.** The add needs only the Magic Points battle bit
(`$1DD1` bit 3, set from game start by `event/start.py`), the holder alive at
the end, and a formation with magic points; it does not need a Magic command or
anyone learning. The "Got N Magic Points" message (C2/5E77) shows when `$F0`
has that bit: set by a learner (C2/6068, characters with an esper equipped) or
by a holder's add (C2/5E3A).

**Verified** in the snes9x harness (scratch scripts: a battle started by
injecting an event script `4D 01 3F FE` at `$E5-$E7`): two morphed drain 2x;
one reverting early keeps the other on the running timer; the timeout reverts
everyone and empties the supply; the last manual revert keeps 116/200; one
holder matches unpatched `main` exactly (9.9/frame, 6048 frames); supply after a
3-MP battle from 10: 16 (one holder), 22 (two), 22 (two, `-mpm 2`).

**Commands on this branch.** The new system (`data/commands.py`) no longer
special-cases Morph (explicit picks, 99 draws, `repeat_skills`,
`unique_skills`, Moogle Defense), and `resolve_random_weights` dropped the
Morph-only redraw. The legacy engine (`data/commands_legacy.py`) keeps its
one-holder rules so old presets assign exactly as before; only its call to
the deleted holder patch is gone. Every ROM changes (the battle patch), and
seeds that deal Morph roll differently after the command draws, so all
goldens were re-recorded.

**Merging with PR #178** (`feature/command-randomization-utility-update`): done
on the Morph branch (2026-10-31) by rebasing it onto #178. If #178 is
squash-merged upstream, `git rebase --onto <dev after the merge> 04add1e
feature/morph-multiple-characters` moves the two Morph commits over. What the
reconciliation changed:
- `data/commands.py`: #178 rewrites the file the Morph PR edits. Resolve by
  taking #178's file and removing its Morph special cases, as done here:
  `mod_moogle_commands` exclusion, `mod_commands` (explicit-morph removal,
  `always` removal, `index != 0` clause, 99-draw removal), `repeat_skills` and
  `unique_skills` (`dealt[morph_id]` filters), and the explicit "morph only in
  terra's slot" clause in `mod_probability_random_commands`.
- `data/commands.py` `mod()`: drop #178's `characters_asm.update_morph_character`
  call (the function is gone).
- `args/commands.py` `resolve_random_weights`: drop the Morph-only redraw.
- `tests/test_commands.py`: #178's suite replaces dev's (where the Morph PR
  rewrote four tests); apply this branch's edits instead (no Morph-once
  assertion in `BASIC_CHECKS`, `random:1` may pick all 21, strict unique
  cycling, `test_morph_for_everyone`).

## Possess is single use in ruination (2026-10-31)

**Report.** Relm, Umaro and Mog went out a branch door; Mog possessed. Back at the
school, the ghost's Reform Parties did not list Mog, yet offered three parties, and
the three-party select could not be finished with two characters: a softlock.

**Vanilla Possess.** Command `$1C` (C2/17E5) sets special effect `$A0` (C2/3B98):
attacker and target both get Wound (`$3DD4` bit 7) and Hide (`$3DE9` bit 5), and the
attacker is flagged in `$3A88`. The target dies even if immune to death (Whelk's Head,
immunity `$FF`, died). At battle end (C2/494C) a `$3A88` party member goes through
C2/47E3, which zeroes its `$1850` party byte; status and HP are written back as for
any KO (HP 0, Wound), with no `-pd` dependence. The available (`$1EDE`) and recruited
(`$1EDC`) bits are untouched, so in standard mode the character can be picked again on
the airship (and revived normally unless `-pd`).

**Why ruination lost it.** `MarkActivePartyAway` (branch door) clears
`character_available` for the active party's members and `RestoreActivePartyAvailable`
(back at the school) sets it again, both finding members by their `$1850` party bits.
A possessor's party byte is zeroed mid-trip, so its bit was never restored; the select
screen lists only characters CA/C90B creates (available bit set) with `$1850` bit 6
(C3/7645). The party-count dialog read `CHARACTERS_AVAILABLE`, which counts recruited
characters (never decremented), so it offered a third party. A possession from a party
that was not away left the character available instead: the outcome depended on the
route. The count bug also exists without Possess (a party away holding most
characters).

**Fix (Hans chose "single use": the possessor is gone for good).**
- `battle/possess.py` (ruination only): C2/4954 calls a wrapper that runs C2/47E3 and,
  for a character id below 14 that is wounded and hidden, clears its available bit.
  `$3A88` is also set by BabaBreath (special effect `$66`, C2/3966), which blows a living
  character away, and the same C2/47E3 call removes the dead Phantom Train ghosts
  (`$10`/`$11`); neither is both wounded and hidden with an id below 14, so both keep
  vanilla behaviour. Recruited and `CHARACTERS_AVAILABLE` stay: objectives ("character
  X recruited", "N characters"), character gates (Mobliz, Kohlingen, Fanatics' Tower) and
  Kefka's Tower's "3 allies" read them.
- `event/narshe_wob.py`: at REFORM an F0 routine (`LongCall`) counts the available bits
  (characters 0-13) into `SCRATCH`; the "How many parties?" branches use it.
- The risk is accepted by design: possessing too many characters can leave too few for
  the three-party finish.

**Verified** (snes9x, scratch scripts; event scripts placed in a copy of the rom at
CA/0490 because a battle overwrites free bank `$7F` memory, and ending in a jump to the
idle address CA/0000 because a return with an empty event stack pops garbage):
away party + Mog possesses + return: Mog unavailable, still recruited, Terra and Locke
available, `CHARACTERS_AVAILABLE` 3, reform count 2 (dialog offers 1 or 2 parties); the
same without the away trip; standard mode keeps the possessor available. Ruin goldens
re-recorded (rom only; spoilers unchanged).

## Shock recoil (`-shr`, 2026-11-01)

Hans wanted Shock to cost its user 1/8 of max HP **in the same animation**, with no
extra action or title card, and able to kill. Flag `-shr` (Challenges group, off by
default; likely ruination-only later).

**How FF6 attacks work** (what made this a data + 20-byte change). An attack is a
14-byte record (C4/6AC0 + 14 x id: targets, element, flags x3, MP, power, flags,
accuracy, special effect, 4 status bytes) read by one shared routine (C2/317B). Shock
(command `$1B`, C2/171A) only sets the attack id `$82` and the animation type, loads the
record (C2/19C1), sets targets (C2/2951) and jumps there. The shared routine runs:
1. once per attack: base damage, then the attack's special effect from table C2/42E1
   (dispatched at C2/33A6 -> C2/3E7D, attacker in y);
2. per target: hit check (C2/220D), per-target effect (table C2/3DCD via C2/387E),
   damage roll (C2/0B83) into `$33D0,target` (16-bit, `$FFFF` = none; healing in
   `$33E4`);
3. the animation shows a number for every entity with a value; C2/62EF then applies
   every entity's value to HP (C2/12F5, KO included) and C2/6389 resets them all.
Drain already uses this: it records the attacker's healing in the same attack.

**Patch** (`battle/shock_recoil.py`): Shock's effect byte (`$FF`) becomes `$14`, an
effect that is a bare RTS in both tables and used by no attack (also `$46-$48`,
`$4E`, `$4F`). Its once-per-attack entry points at a routine that, for a party caster
(an enemy's Shock does not recoil), sets `$33D0,caster = max(1, max hp / 8)`. The
caster is not a target, so no damage roll touches the slot (a muddled caster targeting
itself would add the two); it skips the damage formula (exactly 1/8: no defense,
variance, Shell, Morph). No WC module rewrites attack `$82` (Spells covers `$00-$35`,
Magitek starts at `$83`; Rages only writes its own tables).

**Verified** (snes9x; battle started by an event script written into a copy of the
rom): 63 max HP -> 56 after one Shock, also when that Shock ends the battle; at 1 HP
the recoil KOs the caster; with max HP set to 2000 the screen shows 250 over Terra
together with the Guard's 415, no second title card. Without `-shr` nothing changes
except the new "Shock Recoil" options line, so every golden was re-recorded
(menu/spoiler text only).

Rejected first plan: queuing a "Recoil" action after Shock (as Retort/Interceptor do
via C2/4EB2) -- a separate action and title card, and dropped when Shock ends the
battle.

**Configurable fraction (same day).** `-shr [FRACTION]`: plain `-shr` is 1/8 (and
prints bare, so earlier flag strings are unchanged); `-shr 3/16`, `-shr 0.25`,
`-shr 1` (the whole max HP) are stored as `args.shock_recoil_256` (round(fraction x
256), 1..256; 0 < fraction <= 1, below 1/256 rejected) and printed as that N/256,
reduced -- the value the game uses -- so `-shr 0.1111`, `-shr 0.11` and `-shr 1/9` all
print (and seed) `-shr 7/64`. The routine computes max HP x N / 256 with `c2.multiply_a_e8` (C2/47B7,
keeps y; max HP <= 9999 cannot overflow), or takes max HP itself for 256; minimum 1.
Emulator, max HP 2000: 1/8 -> 250, 3/16 -> 375, 1/4 -> 500, 1 -> KO. Tests:
`tests/test_shock_recoil.py` (parsing, canonical form, rejections).

## Ruination flagsets: Shock recoil on, no Shock/Possess weighting (2026-11-01)

Hans: with Shock recoil and single-use Possess, both can be as likely as any other
skill. Every ruination flagset drops `-comw shock.possess:rare` (so `-comru 90` with
all weights 1) and gains Shock recoil: standard and fast `-shr 1/4`, easy `-shr 1/8`
(prints as bare `-shr`), hard `-shr 3/8` (`RUIN_EASY_OVERRIDES` / `RUIN_HARD_OVERRIDES`,
`FLAGS_WITH_ARGS['-shr'] = 1`). A user `-shr X` follows the injected one and wins;
`-no shr` removes it; `-no comw` (in the challenge spreadsheet strings) is now a no-op.
`EXTRA_SUPPRESSED` stays (legacy percent flags would still drop any default `-comw`).
Ruin goldens re-recorded (rom + spoiler: the flag string and the command draws change).

## Fanatic's Tower battle menus (2026-11-06)

Hans: with randomized commands, characters without a Magic command could cast in the
tower. Vanilla rewrites every battle menu in the tower when it is built (C2/5340, the
same pass converts magitek armor menus; `$3EBB` bit 0 = tower battle, loaded from the
battle bits at `$1DD0`): Fight -> Magic, Magic -> blank, everything but Item/Mimic ->
blank (Gau's Rage counts as Fight). WC used to NOP the Magic blank (`gau_magic_mod`), so
every non-Item slot became Magic -- three Magic entries for a Fight/Steal/Blitz/Item menu.

Now (`event/fanatics_tower.py` `battle_commands_mod`, also on `fix/fanatics-tower-commands`
for upstream): C2/534E skips the tower rewrite (magitek is unchanged), and the per-turn
menu check C2/527D grays every command but Magic, X Magic, Item and Mimic in the tower
(hook at C2/52C6, the same carry -> bit 7 of the slot's second byte that Mute uses for
Magic). Uncontrollable characters (C2/0420: muddle, charm, berserk) pick from the four
menu command ids plus Fight and ignore the gray bit, so their candidate copies
(`$F6/$F8/$FA/$FC`) are filtered the same way (they keep vanilla's Magic, Item or Fight).
Bank C2 is nearly full (the first version overflowed `ruinfast`): C2 holds only a 16-byte
stub; the checks are in F0 (`JSL`). A menu with nothing usable needs the probability
command modes, which install `battle/command_menu_guard.py`: checked with nobody holding
Fight/Magic/Item, the battle keeps running. Emulator checks: Locke (Fight Steal Blitz
Item) shows only Item usable; Terra casts; outside the tower menus are unchanged; muddled
characters use only Fight/Item/Magic in the tower. Spoilers unchanged, ROM goldens
re-recorded.

## Command-gated areas: Fanatic's Tower and the Veldt (2026-11-09)

Hans: with randomized commands a ruination seed could be uncompletable at two checks.
- **Fanatic's Tower**: battles there only allow Magic/X Magic/Item/Mimic (see "Fanatic's
  Tower battle menus"). A lone Strago start without Magic or Item, with the next character
  at the tower, was stuck; so was a map whose trapdoor key was the tower's character.
- **Veldt**: the check's reward appears after a Veldt battle and must be fed Dried Meat with
  the Item command (Dried Meat itself is already guaranteed by the non-Veldt-gated shop
  binding). Hans chose to keep the Dried Meat requirement (not waive it in battle).

Fix (planner, `doors/plan/ruination/growth.py`): `RC.AREA_REQUIREMENTS` maps an area to a
rule over a set of characters. An area that becomes due (its character's
`CHARACTER_AREAS` entry, or `CONDITIONAL_AREAS`) but whose rule fails goes onto
`pending_areas`; `_release_areas` re-checks them after every recruit **and every esper**
and maps those now completable (`method='shortest'`, like a recruit's areas). Rules:
- Fanatic's Tower: `can_cast_in_battle(recruited)` -- a Magic/X Magic user who learns
  natural magic, or any Magic/X Magic user once an esper exists to learn from (one found,
  or `-stesp` min >= 1) -- or Umaro (fights without a menu). Gogo needs no special case:
  his commands come from recruited characters.
- Veldt: an Item user recruited.
"Recruited" includes characters away on another branch: Hans, they can walk or warp back.
The spell rule is a floor, not a guarantee (healing/status magic only, or an element the
boss resists, still count) -- Hans: good enough.
Inputs come from `plan.py` (commands and natural-magic learners are settled in
`Characters.mod`, before `Maps.mod` plans doors; the command lists include guest ids past
13, filtered out). A planner built without them (`magic_characters`/`item_characters`
None, e.g. the existing growth tests) skips the rules entirely.
Also: `_pre_plan` counts a gated area's checks only if the party + planned characters
can complete it (an esper "can" be found when any are requested), and the reserve-area
rescue (`get_reserve_area_rooms`) skips gated areas not yet completable -- otherwise their
checks would open the moment their character is recruited, bypassing the rule.
Tests: `tests/doors/test_ruin_growth.py` `check_area_requirements` replays each plan's
reward log and asserts every tower/Veldt check was claimed with its rule already met
(fails with the rule disabled). Goldens: ruin1, ruinsep, ruinfast changed (in each the
tower waited for the first esper: Magic users without natural magic); the other 14 match.
A 24-seed sweep over all four flagsets built every seed (2 delayed an area).
Standard WC has the same issue only in the probability command modes; its fix is upstream
(`Event.character_slot_allowed`, -cg unlock order + open-world check).

## Chests per seed: the groundwork for treasure guarantees (2026-11-10)

Hans wants to be able to reason about the items a ruination seed offers (guarantee an
item somewhere, a GP threshold by sale price, minimum armor/weapons/healing, exclusions,
repeat limits). Nothing of that is built yet; this is the groundwork.

- **Per-room chest ids.** `tools/ruin_chest_rooms.py --write` now also emits
  `ROOM_CHEST_IDS` (room -> chest ids; `ROOM_CHESTS` is derived from it, unchanged for
  `-rrtc`), `UNREACHABLE_CHEST_IDS` (unused maps, WoB copies, replicas) and the tower
  below. A chest id indexes `data/chests.py` `all_chests`, so a seed's contents are
  `data.maps.chests.all_chests[id]` after `Chests.mod` (gold = contents x 100 GP; MIAB
  contents = monster pack). Thamasa's copies (`copy_thamasa_chests`) are listed under
  the source ids, which carry the contents the copies get.
- **Kefka's Tower per room.** The tower rooms (`tower_rooms()`) join the flood; its 16
  chests go to the tower room that reaches them (`KT_ROOM_CHEST_IDS`, how `kt`). 174/175
  also appear as 284/285 on the Inferno map 0x19a (`data/chests.py` duplicates: same
  contents and bit); no room reaches those tiles, so they stay in KTC3. The non-tower
  rows are unchanged. Chest 216 (0x14e, 29,29) is reached by no room's fill. Hans: it is
  in the tower's back half, past the lanes' meeting point (same room as the doors at
  27,22 and 30,11), which is not randomized; the only chest there and the last opened in
  the game, the "meme chest". It is `KT-back` (`KT_REVIEWED_IDS` in the tool; reported
  as `kefka_tower_back`). `KT_PENDING_CHEST_IDS` is now empty.
- **Per seed** (`doors/plan/ruination/chests.py`, pure planning code):
  - `reachable_rooms`: per branch, BFS from the hub over the final plan's pairs and
    one-ways, locked exits open when their keys are held; keychain = starting party +
    every character the plan grants + the named keys of reached rooms (fixpoint across
    branches). `room_chest_ids` applies `CHEST_GATES` (Tzen's collapsing house). On test
    plans the total equals finalize's `_plan_chests` (the `-rrtc` count).
  - `kefka_tower_lanes`: per entrance (A/B/C), the rooms reached on its own and those
    reached once the switches open `KT_CROSSINGS`. With `-rkt` from the plan's tower
    connections; otherwise the vanilla tower, rebuilt from `exit_data` (traps 208N ->
    pits 308N, KTB6's 1108 -> 7108): vanilla lane A needs both switches (A5b-A8b), B and
    C none.
  - `seed_chests(plan)` combines them. `tools/ruin_seed_chests.py -i ROM <flags> -s SEED
    [--json OUT]` builds the seed in-process (no ROM written) and prints each branch's
    and lane's chests with contents and totals (pass -sl if the seed had it: it shifts
    the RNG).
- Tests (`tests/test_ruin_treasure.py`): tables consistent (one room per chest, 16 tower
  chests, nothing unreachable listed), the vanilla lanes, and on planned seeds every
  reported chest belongs to its room, every tower chest is in a lane, and branch totals
  never exceed the `-rrtc` count.
- **Spoiler log** (Hans, 2026-11-10): ruination seeds with `-sl` get a "Ruination Chests"
  section after "Ruination Rewards" (`chests.spoiler_columns`, called from
  `Events.ruination_mod`): left, every chest reachable before Kefka's Tower; right, the
  whole tower (lanes, after-switch rooms and the meme chest). Each lists items by
  quantity (most first, then by name), then GP (total and gold chests), Monster-in-a-Box
  and empty chests. Only the seven ruination golden spoilers changed; no ROM did.

---

## Final bosses: what is current (index, 2026-12-18) — read this first

The sections below are a log, oldest first: later ones correct earlier ones. The state of the bosses themselves is `final_boss/README.md` on branch `final-boss` (kept exact; fact-checked against built ROMs 2026-12-07). This index says where the engine knowledge is and which older statements no longer hold.

**Roster** (`-fb`, drawn by `random`): Ultimaro, Uncle Ulty, Grampaluma, King Pug, CzarDragon, Juggernaut, Negarapa, Atmorpheus. **Extended catalog** (by name only): Dark Unicorn (`darkunicorn`), Star Eater (`stareater`). `bugfix/sal-starting-party` (off ff6wc `dev`, merged into `final-boss`; Hans opened the upstream PR) fixes `-sal` raising the starting party.

**Where things are, by topic**
- Reading a monster's script, bookmarks, blocks: "King Pug's walk: how a script moves a monster, and how a script is read". Conditions with a target argument retarget his next attacks: "Extended catalog and Dark Unicorn". A never-true condition after a command makes a block that does not cost the turn: "DeathAegis ... ends when he is healed".
- Hit determination, Image, Clear: "Physical or magic, Image and Clear". Element priority (absorb, nullify, half, weak; first match only): "Element priority". Fractional damage and death protection: "Fractional damage ..." and "README fact check".
- Statuses: a monster's data statuses are permanent; flags1 0x04 means "only the dead"; what bypasses immunity: "Extended catalog and Dark Unicorn". Regen/Seizure and Slow/Haste pairs: "Regen and Seizure are blocked together".
- Per-target and per-strike special effects, flat damage, recoil, healing the attacker, hardware multiply/divide (long addresses): "Atmorpheus: flat damage ...", "Openers review", "Atmorpheus's recoil and aftershock".
- Applying damage (C2/62EF), choosing after damage, reversal: "Ice Age freezes after its damage", "Extended catalog and Dark Unicorn".
- The final death: what breaks it (`enemy.float`; a cut death block; dying in his own counter): "Float on a monster ...", "Dark Unicorn, second pass", "Dying in his own counterattack". Quick check for any new boss: `uc_death.py`.
- Sprites: formats and `giant_sprite_mod` in "Final Bosses, Monster Sprites, Battle Animations & Palettes"; esper sprites are monster graphics 384 and up; battle palettes in RAM; the shake flag: "Dark Unicorn, second pass".
- Flags and ways to learn the boss: `-fbhm` in "Hard mode (`-fbhm`), half-turn charge"; the Fanatics' Tower hint in "The final boss hint in the Fanatics' Tower"; the objective result in "The Secret Book objective result" (rare items, their names and descriptions).
- Monster ATB and a half-length wait: "Hard mode (`-fbhm`), half-turn charge". Two turns that must follow each other across HP stages, and what a block that runs to its `FE` does to the lists below: "Atmorpheus: a charge that a stage change interrupted". A script condition of a boss's own (slot 0x0a, shared with CHANCE and DAMAGED): "Atmorpheus: no aftershock when the Quake spared no one".
- Field dialog (TEXT1, `<wait 60 frame>`) against battle text (TEXT3, `<wait 60 frames>`), and reading a dialog back from a ROM: "The final boss hint in the Fanatics' Tower".
- Hard modes (`-fbhm`): Atmorpheus, Juggernaut and King Pug each keep an earlier, harder form: "Hard mode (`-fbhm`), half-turn charge", "Juggernaut: easier on casters ...", "King Pug's hard mode". Ask whether to keep a hard mode before changing a boss for difficulty.
- "Hit by spell" (`FC 02`) keeps the last spell through hits that are not spells; test the command (`FC 01`) first. Counters run from the last monster to the first, so a helper's answer lands before the boss's: "Star Eater: FC 02 (hit by spell) is sticky ...".
- Change a boss's script, not the battle program, when the script can do it, and scope any hook to the boss: same section.
- Split damage (compare powers only after it), the water attacks, a weapon's element byte, a thrown item in a script and why it does 9999: "Uncle Ulty: Train out of his script, and the water attacks". `WEAKNESS` and `THROW` attack values: "King Pug: the Weakness spell for sure, less Train".
- A boss's own version of a shared attack: its own attack slot for the name (Confusion 170 and Clear 164 are the two nothing uses; King Pug has both), the shared special effect sent to a stub that asks who the target is, and a script condition of his own in slot 0x0a. What the battle keeps for each target of every hit (command `$3D48`, elements `$3D5D`; the spell `$3D49` only for spells). Weapon procs count by their element and come with the Fight command: "King Pug: no float, and Polar Ward ...".
- Condemned's count starts again whenever the status is set: "Negarapa: Last Rites restarted the Condemned counts".
- The final battle's four tiers (how they are chained, drawn and scored; the order screen; starting at tier 3 in test seeds): "Starting the final battle at its third tier".
- Driving real casts in the emulator (`se_counter.py`: `MAGICFIRST`, `REFLECT`, `WEAK`, `HPFROM`, `HOLDHP`): "Star Eater: FC 02 ...", "Juggernaut: easier on casters ...", "King Pug: the Weakness spell ...".
- Openers and the three rules for them: "Openers review". Design direction from playtests: "Final bosses, 2026-11-30 and 12-01".

**Superseded statements in the sections below**
- Atmorpheus's attacks were Pierce and Breach, with Pearl Wind, a Meteo + Blow Fish opener, Blow Fish counters, and fire absorbed: now Ravage and Despoil with recoil, no Pearl Wind, a Quake opener, and fire halved. Empower is charged up for a turn and takes 1/2 of maximum HP (1/4 was tried for a few hours on 2026-12-07; `EMPOWER_HALVINGS`).
- Atmorpheus's Empower is the third turn of his 53% list (not the first), its charge is half a turn, and its text is his own (140, "Vast cosmic energy focused!"), not 0x65: see "Hard mode (`-fbhm`), half-turn charge".
- Atmorpheus's charge and Empower are no longer two turns of one list ("Hard mode ..." describes them so): Empower is a block of its own above the stages, see "Atmorpheus: a charge that a stage change interrupted". His opening Blow Fish is not queued when the Quake spares no one.
- Dark Unicorn was reworked 2026-12-08 ("Dark Unicorn, third pass"): the Aegis is permanent and lets a third of the damage through, nothing lowers it, levels +0, blows 3x. Earlier sections describe invulnerability, the lowering animation (0x13, gone) and +5 levels.
- Dark Unicorn's "Doom Aegis" is DeathAegis; its sprite is the game's Unicorn esper at 2x, not a conversion of the picture (`sprite_tools/convert.py` is for pictures that are *not* a game sprite: compare with the ROM first).
- King Pug's Grudge Ray: fractional by level (2 x level / 100 of current HP), Stop and Slow by level rank (one stop and the rest slow since 2026-12-18; two stops in his hard mode); earlier notes describe a roll and Goner damage. Since 2026-12-17 it is not his opener: once, at 53% HP, after a turn of charging up (the opener is his hard mode's). His lists have the Weakness spell twice each. Since 2026-12-18 he does not float, and in the place of WallChange he has Polar Ward, an attack of his own, cast as his first turn (weak to fire, ice, poison or pearl; the other of the pair absorbed; half damage from the rest; cast again when his weakness or magic with no element damages him): "King Pug: no float, and Polar Ward in the place of WallChange". Earlier notes on his elements and on WallChange are his hard mode's.
- Train is out of Uncle Ulty's script (Water Edge, El Nino) and is rarer in King Pug's; Ultimaro's went earlier. Earlier lists with Train are out of date.
- Juggernaut no longer answers Dispel, and with Reflect answers a spell with Crush 1 time in 3 ("Juggernaut never answers magic" and later notes describe every time: that is his hard mode).
- Star Eater answers Ultima, Meteor and Flare only when cast as magic; Ultima and Meteor answers are on the whole party.
- Negarapa's Last Rites leaves a condemned character's count alone.
- Negarapa has no charge-up and never stops countering; her stages are 60% and 25%.
- Checks: the no-boss checksum for `-s fbtest` on `final-boss` is `c42108fa02b5` since the `-sal` merge (was `516faaaaf6e6`); `tests/rom_smoke.py` reports 156 since 2026-12-17 (was 153; with `-fb atmorpheus -fbhm` and a Secret Book objective).
- Damage figures quoted for a boss depend on his stats at the time: Crush and Terror were re-measured 2026-12-07; re-measure after any stat change.

**Playtest packs**: `claude_reference/final_boss_playtest/build_packs.sh TAG` builds every boss at levels 35, 40 and 45 and zips them as `final_boss_TAG_lvNN.zip` (roster) and `final_boss_extended_TAG_lvNN.zip`; TAG is `YYMMDD` plus a letter for the day's sequence (last sent: roster `261218c`, extended `261212f`). The roster zip also holds the hard modes (`-fbhm`): `..._atmorpheus_hard.smc`, `..._juggernaut_hard.smc`, `..._kingpug_hard.smc`; 39 ROMs in all. Every playtest ROM has two NPCs on the airship deck: the final boss alone, and the final battle from its third tier.

## Final Bosses, Monster Sprites, Battle Animations & Palettes (2026-11)

Learned building Ultimaro and Uncle Ulty. The code is not on this branch: `umaros-collide` (the meme spinoff) and `final-boss` (from upstream dev; `-fb VALUE`, package `final_boss/`, whose `README.md` describes the hooks and helpers). Everything below was read from the disassembly and confirmed in the emulator unless marked as a guess. Addresses are ROM offsets unless written `Cx/xxxx`.

### Rules that kept this safe

- **A flag-gated boss must change nothing when off.** No `Write`/`Allocate`, no `random` call, no import with side effects. Check by rolling the same seed on upstream and on the branch and comparing md5: the only difference a new option may make is its line in the flags menu (remove the `options()` entry temporarily to prove the rest is identical).
- **Check exclusivity before overwriting shared data.** Scan every user of an attack, animation, palette, tile or text before changing it. Final Kefka (enemy 298) alone uses HyperDrive (209), Goner (222) and Revenger (224); Tentacle (208) is shared with Cephaler, Guardian and every Ultros.
- **C2 battle code runs with 8-bit A, X and Y.** `CPX #imm16` assembled into it executes a `BRK`: black screen. C1 animation code is 8-bit A, 16-bit X/Y.
- **`EnemyScript.replace(old, new, count=2)` with `new` containing `old` replaces the first occurrence twice**: it searches again from the same index. Insert by index instead.

### Monster sprites

| What | Where |
|------|-------|
| Graphics spec, 5 bytes per enemy | `0x127000` (D2/7000): word pointer (bits 0-14 = offset / 8 from E9/7000 = `0x297000`, bit 15 = 3bpp), byte 2 (bit 7 = large mold, bits 0-1 = palette high), byte 3 palette low, byte 4 mold |
| Small molds (8x8 tiles, 8 bytes) | `0x12a824` |
| Large molds (16x16 tiles, 32 bytes) | `0x12ac24` |
| Palettes (8 colors = 16 bytes; a 16 color sprite takes two) | `0x127820` |
| Tiles | 4bpp 32 bytes (planes 0/1 interleaved by row, then 2/3), 3bpp 24 bytes (plane 2 a byte per row) |

- A mold is a bitmap of which tiles exist, row by row from the top left; the graphics are those tiles in order.
- The loader adds E9/7000 to the pointer at `0x1210b`-`0x1211d` (C1/210B). A sprite too big for its old place can live anywhere: give the spec a pointer no monster has (`0x7fff`) and hook the loader to substitute the real address.
- Doubling a small-mold sprite (up to 64x64) gives 128x128, exactly a large mold. Final Kefka's large mold is his alone, so it can be overwritten. A large-mold source would not fit doubled.
- `graphics/monster_sprite.py` (final-boss branch): `tile_pixels`/`tile_data` (3 and 4bpp), `sprite_pixels`/`sprite_data` (mold + graphics to pixels and back), `scale`, `without_shadow`.
- **Shadows** are a patch of the outline color (index 1). Remove the pixels of that color that touch no other color (8 neighbours) and are connected to the outside of the sprite; this keeps the outline and the dark inside. Limiting it to the last rows is only needed if the first rule is not enough.
- **A sprite can sit lower in its mold, if no tile row above it is empty.** The battle takes a monster's height to be the rows of its mold before the first empty one (C1/21BE), so a mold with an empty first row gives height 0 and hangs the battle. Keep one blank tile in each empty row above the sprite (`sprite_data(pixels, no_empty_rows = True)`, `giant_sprite_mod(..., lower = pixels)`). Moving the enemy in the formation also works (`0xf6200 + id * 15`, bytes 8-13: x high nibble, y low, steps of 8 pixels; the last tier is formation 0x202, final Kefka at (2, 2)), but it moves the death animation with it.
- Enemies used: Umaro 272 (64x64). Ultros 300 is the head in the river (54x32); 301, 302 and 360 share the tentacled sprite (64x47).

### Enemy data and names

- Enemy data `0xf0000 + id * 32`: speed 0, HP 8-9, MP 10-11, status immunities 20-22, absorb 23, nullify 24, weak 25 (elements: fire 01, ice 02, bolt 04, poison 08, wind 10, pearl 20, earth 40, water 80), special attack 31.
- Special attack byte: bit 7 can't be dodged, bit 6 no damage, low 6 bits: below 0x20 a status, 0x20-0x2f damage x (1.5 + n/2) (the value minus 0x20, plus one, is added to the damage incrementer: Kefka's 0x25 = x4), 0x30/0x31 drain HP/MP.
- Names `0xfc050` and special attack names `0xfd0d0`, 10 characters each.
- Special attack graphic `0xf37c0 + id`, a byte: index into 8-byte entries at EC/E6E8 (`0x2ce6e8`): swing animation (bytes 0, 1), its palette (2), hit animation (3; +0x200 if >= 0x60), its palette (4), sound (6). Copying another enemy's byte copies the look (Umaro's 0x0c = Tackle).
- In battle (enemy slot = 8 + 2 * index): enemy id `$33A8,X` (word), level `$3B18`, HP `$3BF4`, status `$3EE4`/`$3EE5` (dark 01 and imp 20 in the first, berserk 10 in the second), absorb `$3BCC`, magic block stored as 255 - 2 * MBlock + 1 at `$3B55`.
- Level is set when the battle loads the enemy (`battle/load_enemy_level.py`): add a bonus there, after scaling and objectives, rather than in the data.

### Enemy scripts

- Pointers `0xf8400` (word per enemy), scripts from `0xf8700`. Two sections, each ended by `FF`: the turn loop, then the counterattacks.
- **Read "How an enemy script is read" in the Grampaluma section below before editing one**: a script is a priority list of blocks, not a sequence.
- `F0 a b c` one of three attacks, `F1 t` target (36 self, 43 all characters, 47 default), `F3 lo hi` one-line text, `F4` one of three commands, `F7 n` battle event, `F9 op var bit` variable, `FA` monster animation (`FA 0A 01 00` before Goner is both the screen shaking as he charges and the laughing head: to lose the head, keep it and replace the head's picture with an empty one), `FC` condition (`FC 06 36 n` HP, a percentage in WC; `FC 15` bit clear; `FC 12` killed; `FC 05` damaged), `FD` wait a turn, `FE` end if, anything else an attack.
- Attack id to command is the table at C2/1DBF: 0x8b-0xed are "Lore" (0x0c), 0xee Battle and 0xef Special are Fight.
- **Jump for any enemy** (`data/enemy_script_custom_commands.py`, `JUMP = 0x63`, installed only when asked): a routine replacing `JSR $1DBF` at `0x21b25` returns the jump command (0x16) for that value, so `F0` can choose it. Dragon Horn is `LDA $3C44,X : BPL` at C2/1820; extra landings in `$3A70`, `$3A8E` = FF while continuous.
- Final Kefka: at or below 13% and 53% HP the Goner sequence (text, head, Goner); counters below 17% (Ultima) and 49% (HyperDrive).

### Attack data

`0x46ac0 + id * 14`: targets 0, elements 1, flags1 2 (01 physical), flags2 3 (02 not reflectable, 08 Runic can absorb), flags3 4 (04 lift status, 08 toggle status, 20 can't be dodged), MP 5, power 6, flags4 7, hit rate 8, effect 9, statuses 10-13. Targets: 01 cursor moves, 02 one side only, 04 all, 08 one side, 20 several, 40 starts on the enemy, 80 random.

- **Magic hit chance** (C2/22EC on): hit rate 255 always hits; otherwise the chance is `hit rate * (256 - 2 * MBlock) / 256` percent. Bserk's 150 never misses below MBlock 44; 75 hits 75% at 0 and 51% at 40. Status modifiers only apply to physical hits.
- "Spell on the whole party" (Enrager, Imp Sonata): copy the spell's 14 bytes over Revenger, keep Revenger's targets byte (0x6a), set not-reflectable, clear Runic, set the hit rate. The Imp spell toggles (flags3 08), so a second cast cures.
- Adding a status to a damaging attack is one bit in bytes 10-13 (blind = byte 10, 01).
- Names: spells `0x26f567` (7 characters), other attacks `0x26f7b9` from id 81 (**10 characters**: "Seafood Soup" does not fit). `-steveify` overwrites them all.

### How a strike is resolved and shown

- C2 resolves the **whole command first**: every strike picks its target, computes damage and takes the HP, in order. Then the queued animations play. A character killed by the first landing of a multi-jump is already dead when the second picks its target; the animation has no say.
- Damage numbers are their own queue entry and show about 12 frames after the attack's animation script ends. To show them sooner, end the script sooner.
- Outside an animation the monster layer is drawn over the characters and the numbers: a monster left standing on its target hides both.
- A monster special is the Fight command with attack 0xEF and `$3412` = 6 (C2/299F). The animation record is `$B4`-`$B7`, queued by `JSR $35AD` at C2/3414. Wrapping that call to queue `$B5` = 0x0c, `$B6` = attack id instead makes the special look and sound like that attack while its damage stays the special's.

### Battle animations

| What | Where |
|------|-------|
| Attack animation, 14 bytes x 406 | `0x107fb2` (D0/7FB2). Words 0, 2, 4: layer animations for sprites, BG1, BG3 (`ffff` none); bytes 6, 7, 8 their palettes; byte 9 sound. Index = attack id for attacks 0-255; others through the table at C2/B4BE (monster jump landing is 297, the laughing head 399) |
| Layer animation, 6 bytes x 650 | `0x14d000` (D4/D000). Byte 0: frames (low 6 bits), bit 6 adds 0x100 to the layout number, bit 7 another loader. Byte 1 tile layout. Word 2 first frame. Bytes 4, 5 width and height in 16 pixel tiles |
| Frame pointers | `0x14df3c`, into bank D1. A frame is pairs: position (x high nibble, y low) and 16x16 tile (low 6 bits, 8 to a row; bit 6 flipped) |
| Tile layouts | `0x120000` (D2/0000), layout n starts at n * 0x40. Rows of 16 8x8 tiles, a word each: tile number (14 bits), bit 14 flipped left-right, bit 15 upside down. Tile 0x15 is empty |
| 3bpp graphics | `0x130000` (D3/0000), 24 bytes a tile. The last is 0x1310; four more fit in the free space at `0x14c998` |
| Palettes, 8 colors | `0x126000` (D2/6000). 0x00-0xef are the game's; **0xf7-0xff (`0x126f70` on) are free space** |
| Script pointers | `0x11ead8` (D1/EAD8), word per layer animation, into bank D0. Free space in D0: `0x1095e6`-`0x1097ff`, `0x10cf4a`-`0x10cfff`, `0x10fc7a`-`0x10fcff` |

- An animation is mirrored when a monster is the attacker, and frames can flip their tiles: for the laughing head the two cancel, so a picture stored as drawn is seen as drawn.
- The laughing head: layer animation 0x281, one frame of four 16x16 tiles = 32x32 pixels, layout 0x11c rows 4-7 columns 0-3, tiles 0x1303-0x1310 (14 real tiles and 2 empty: a replacement that fills more than 14 of its 16 8x8 tiles takes the rest from the 4 free tiles, as the shrimp does). Its palette 0xef is shared with attack animation 50, so give a replacement its own.
- Layers drawn with additive color (HyperDrive's burst) only get dimmer with a dark palette; they cannot be made black by palette alone.

**Script commands** (main table C1/D9E3 for 0x80 and up; `80 xx` sub-commands at C1/C884):

| Bytes | Meaning |
|-------|---------|
| `0f` | wait a frame |
| `89 n` ... `8a` | repeat n + 1 times |
| `86 x` | move the thread: low 5 bits + 1 pixels; `c0` up, `20` down, `a0` up-right (`df` up 32, `c7` up 8, `27` down 8) |
| `d1 01` / `d1 00` | the monster moves with the thread / stops (`$62D2`) |
| `e1 80` / `e1 81` | hide / show the attacking monster (`$61AB`, bit per monster, masks at C1/1A01) |
| `80 0e` | thread position = the monster's (`$80C3`/`$80CF`), and zero how far it has been moved (`$80AB`/`$80B7`) |
| `e4` | work out the path from the attacker to the target (8-bit: distances over 127 pixels wrap) |
| `e2 s n` / `e3 s n` | move along it / back, s pixels a step, looping on themselves; when `e3` finishes it puts the monster at the thread's position. `e3 ff 00` returns at once |
| `c9 n` | sound |
| `80 7d n` | skip n bytes if another jump is coming (`$EC10`, set at C1/B9F7 from the continuous-jump flag) |
| `b6 p`, `b9 p`/`bc p` | color of the background, of the monsters: p = red 80, green 40, blue 20, more 10 (else less), amount in the low nibble |
| `ff` | end |

- The monster's place is "thread base + how far `e2` moved it", and only the script that moved it can take it back. Leaving it displaced for the next script breaks that script's path. To bounce, rise and hide inside the same script, then `e3 ff 00`.
- Recoloring Goner (layer 0x1a2, script D0/0083, used by nothing else): swap red and blue in its palette (0xae) and in the `b6`/`b9`/`bc` parameters. The white streak phase comes from `cd ff ab ff ba ff fc ff b0 ff`; setting those to 00 shows the normal background instead, not black.

### Battle text

- **One-line texts** (`F3`): about 32 characters fit the box, and the table is nearly full; a 39-character line overflowed it by 12 bytes. Room comes from emptying texts no script says any more: WC removes Vargas's four lines (0x12, 0x43, 0x0a, 0x42) from his script but leaves their text. Uncle Ulty says two one-line texts in a row (a second `F3` after the first), which is what Hans preferred to the box below.
- **Multi-line texts** live in another table with a pool of free slots (`data/dialogs/free.py`, `dialogs.allocate_multi_line_battle`). A **battle event** shows them: pointers at `0x109800` (33 events, no room for more), scripts in bank D0; `11` open the window, `01 id` show a text, `10` close, `ff` end. The box is at the bottom of the screen; use `<wait 60 frames>` rather than `<wait for key>`.
- (Built and tested for Uncle Ulty in `final-boss` commit `2f63c6a`, then reverted in `0cb3f87` by preference: the helper `goner_speech_mod` is in that commit if a later boss wants the big box.)
- Free battle events are those only a removed enemy called. 0x04 (Tritoch 276; 593 bytes of script) is the one used and tested. Candidates by the same reasoning, not yet checked for other uses of their script space: 0x12 (Tritoch 277), 0x17 (Kefka at Thamasa 371), 0x0e (Officer 373), 0x0f (Merchant 314). Write the new script at the event's existing address and call it with `F7`.
- Final Kefka's speech when he appears ("Life... Dreams... Hope...") is multi-line texts 245-247, shown by event 0x20. WC keeps it, and every final boss says it.

### Testing in the emulator

- Fight the last tier alone: point pack 0x165 (`0xf5000 + (0x165 - 256) * 4`) at formation 0x202 twice and call battle `4D 65 bg`. Backgrounds 0x33-0x37 are the final battle's; **0x36 is the last tier's light rays**. Add 0x40 for no battle sound.
- Force a script choice by patching all three slots of an `F0` in the built ROM; force a phase by writing the enemy's HP each frame (`$3BF4 + 8`); keep the party alive by writing theirs.
- There is no audio. A sound is confirmed by the request at `$1300`-`$1302` (`$1301` = id).
- Watch state rather than pictures first: coordinates `$80C3`/`$80CF`, shown `$61AB`, statuses, HP changes per frame. Then take contact sheets (every 4-24 frames) of the moment that matters.
- Screenshots are RGB565: a 5-bit channel c shows as `c << 3 | c >> 2`, green as `g << 3 | g >> 3`. Painting a palette over a captured frame with that conversion previews it exactly, which is how color variants were compared without rebuilding.
- A debug seed (an NPC on the airship deck, map 0x06, who heals and starts the fight with no game over) needs an event pack: WC fills the unused ones with random formations, so "unused" does not mean empty. 0x1ff is referenced by nothing.

### Pixel art

- Keep art as a grid of characters in a Python module (`graphics/green_cherry.py`, `graphics/shrimp.py`): hand-editable, no Pillow at build time.
- FF6's sprites are more muted than they look: mid-tones run 40-55% saturation. A first draft at 65% read as too bright next to the battle; an olive at about 70% of that sat right.

## Final Boss Helpers, Formation Molds, and How Enemy Scripts Are Read (2026-11)

Learned building Grampaluma (`-fb grampaluma` on `final-boss`: a 1.21x Dadaluma who calls in two ChromeFists), and balancing all three bosses with a playtester. `final_boss/README.md` on that branch has the current battle programs. Addresses are ROM offsets unless written `Cx/xxxx`.

### How an enemy script is read (I had this wrong for a while)

A script section is **blocks**, each ended by `FE` (EndIf) or the section's `FF`. Each turn the game reads from the top and runs **the first block whose `FC` conditions are all true**; a block with no condition is always true. The turn ends at the block's `FE`/`FF`, or at an `FD` (EndTurn) inside it.

- An `FD` leaves a bookmark: the next turn, when the reader reaches that block again (its conditions are tested again), it jumps to after the `FD`. So "a rotation" is one unconditional block full of `FD`s, and an HP phase is one conditional block above it. At 53% and below final Kefka therefore repeats his Goner block and never reaches the rotation under it.
- **Blocks above the bookmarked one are still tested every turn.** That is the place for "interrupts" (Dadaluma's call, a once-only heal).
- **A block that runs to its `FE` clears the bookmark**: the script below starts over (for final Kefka: Fallen One again). To do something and let the script go on where it was, end the block with a condition that is never true: the commands before it have run, the failed condition skips to the `FE`, and reading continues with the next blocks in the same turn. Grampaluma's call, heal, thrown Wing Edge and hit counter all end with `If(CHANCE, 0, 0)`.
- **Never put an `FE` in the middle of an unconditional rotation.** I inserted conditional blocks between final Kefka's turns: that split the rotation into several unconditional blocks, and the first of them wins every time its bookmark is not the current one. He did three turns and started over.
- Conditions are tested as the script is read; commands (`F8`/`F9` variable changes included) are queued and run when the turn is taken. A variable set in a block is not seen by a later condition in the same turn.
- The counterattack section is read the same way, with its own bookmark.
- Conditions used (`FC n a b`, table C2/1D55): 01 hit by command a or b, 05 damaged, 06 HP of target a below b (percent in WC), 08/09 target has / lacks status b, 0B own timer above a (in WC about 2 seconds a unit: 30 is a minute), 0C/0D variable a below / at least b, 12 enemies a (bit mask) dead or absent, 13 count of characters or monsters, 14/15 bit b of variable a set / clear. **0A is unused**: `chance_condition_mod` makes it "true a times in 256".
- Variables: below 0x24 they are the battle's (`$3EB0,X`), 0x24 and up are all the same one byte of the monster's own (`$3DAC,Y`). Final Kefka uses 0 (bits 0 and 1) and 0x24.
- `F8 var value`: top two bits 00/01 set, 10 add, 11 subtract. `F9 op var bit`: 0 toggle, 1 set, 2 clear. `FB 00 00` resets the monster's timer (at once, as it is read). `F5 anim 00 mask` brings enemies in, `F5 anim 01 mask` removes them. `F6 00|01 a b` uses or throws an item: a twice as likely as b. `FA 09 40 B8` is Dadaluma's whistle.
- A script can choose a command where it chooses attacks: `command_attacks_mod({value: (command, argument)})` (`JUMP` = 0x63 is (0x16, 0), `THROW` = 0x64 is (0x08, item)).
- **The enemy scripts have about 250 bytes free.** Test builds with heavy flags (`-ase 2 -sfb -be -dgne -wnz -mmnu -cmd -bbr`).

### Helpers in the final battle

- A formation (`0xf6200 + id * 15`) has six enemy slots: byte 0 high nibble is the mold, byte 1 which slots are present at the start, bytes 2-7 the enemies, 8-13 their positions, 14 the high bits of the ids. An enemy listed but not present is brought in by the script (`F5`), as Dadaluma's Iron Fists are.
- **A formation's monsters share 16x16 tiles of graphics** (128x128 pixels; buffer at `$7E:AE3F`, 0x20 bytes a tile). A mold (pointers at C2/D01A, 13 of them, data at C2/D034) gives each slot a rectangle: a word (row * 16 + column) * 0x20, then width and height in tiles. The final tier's mold 6 gives everything to one monster. There is no room for a 14th pointer.
- A second table by mold (C2/C4A4, six pointers each; lists at C2/C540 on, **read one after the other from the first pointer**) lists each slot's **32x32 sprites**: an x, y origin, then indexes into 4-byte entries at C2/B9E7 (x, y, first tile, 01). The first sprite's tile is also where the monster's tiles start when it is drawn on the background.
- **In the final battle the monsters are drawn as sprites, not on the background** (the tilemap at `$7E:A97F` is empty). A rectangle that is not a multiple of 32 pixels shows its neighbour's tiles. The code at C1/39AC and C1/39C0 gives every monster sprite the large size bit (`$A37F,X`; `$A57F,X` with the high x bit): `_small_sprites_mod` hooks both so that flagged sprites are 16x16 (the battle's sprite sizes are 16 and 32). A monster's list holds at most 16 sprites.
- `helpers_layout_mod` adds mold 13: the boss on top, the helpers in a row under him. It moves the molds, the sprite lists, both pointer tables and the sprite entries to bank F0 (bank C2 runs out with some flags) and patches the `LDA #$C2` and long addresses that read them (C1/20C6, C1/20D1, C1/2540, C1/254A, C1/3E97, C1/3E9D, C1/3EA3, C1/3EC6 on). The boss gets no sprite where his picture is empty.
- **Sprites per line are the limit.** A boss 125 pixels wide plus two helpers and the party made the screen flicker; 107 wide, with the last column as 16x16 sprites, is much better. Ask the playtester: screenshots do not show flicker.
- A new enemy for the helpers goes in an enemy no formation has (367, 372, 380, 382 are unused and unnamed): copy another's fields, write its script, and point its graphics spec at the same graphics with another palette. Monster palettes 603-767 are unused (`0x127820 + n * 16`, zeros). Final Kefka's script already removes every enemy when he dies (`F5 11 01 FF`), so helpers do not block the ending.
- Enemies with the Iron Fist's looks: Brawler 11 (level 9), Iron Fist 108 (15), Scrapper 197 (34). Dadaluma 263 is a large-mold sprite, 88x56: twice does not fit 128, 16/11 is the most.

### Attacks and statuses

- **A monster's "vigor" (enemy data byte 1) is the power of its blows**: it scales Battle, its special and Jump. An attack with its own power (a Lore-range attack like the new Sweep) is not changed by it.
- A monster has one special. A second "special-like" attack needs an attack slot: **only Confusion (170) and Clear (164) are used by nothing** (no script, Sketch, Control, Rage, Lore, Dance or scaling tier). "Reflect???" (151) and "L? Pearl" (152) are Lores, and `lores.write()` overwrites them after `data_mod`. Heart Burn (217) is in the ability scaling tiers. Ids of 0xF0 and up cannot be script attacks.
- To make such an attack look like an enemy's special (Dadaluma's Sweep), queue its animation as a Fight with attack 0xEF, graphic `$B7` = that enemy's byte at `0xf37c0`, and bit 0 of `$A0` set (`attack_special_animation_mod`, at the `JSR $35AD` at C2/3414).
- Tentacle (208) is the only enemy attack flagged physical; it is the base for a new blow. Its targets byte 0x6a hits the whole party: 0x41 is one target.
- **An enemy protected from Slow or Haste is protected from both** (C2/26C3), as Regen and Seizure are. Hasting a boss means clearing both immunities, so he can be slowed too.
- Special effects: the attack's effect byte (9) indexes two tables, once per target hit (C2/3DCD) and once per strike (C2/42E1). 0x45 is free in both. Status-to-set bytes (`$3DD4`, `$3DD5`, `$3DE8`, `$3DE9`,X) are applied to every entity after a strike, so a per-strike effect can haste the enemies (`party_statuses_mod`) and a per-target one can roll a second status with its own hit rate (`status_chance_mod`). Blocked statuses are `$331C`/`$3330`,X, stored inverted (1 = can get it).
- An X-Potion heals a monster 9999, a Potion 250.
- Final Kefka nullifies the poison element (enemy data byte 24): a weakness needs that bit cleared as well as the weak bit set.
- With `-fb`, HyperDrive and Goner are taken out of the ability scaling tiers (`final_boss.own_abilities()`), even when a random final boss is Kefka, so that other enemies' attacks do not give the boss away.

### Process

- **A failed check must stop the commit.** I chained build, tests and `git commit` with `;` and pushed a commit that did not build (the next one fixed it). Use `&&` or `set -e`.
- Keep reference ROMs and `cmp` them after every refactor: the default build and each other boss must stay byte-identical when one boss changes.
- Testing a script in the emulator with an idle party is slow (a turn is 600-900 frames). A scratch driver that imports `wc`, wraps the boss's `scripts_mod` and replaces his main block with the attacks to see, one a turn, shows each in a minute.
- When logging enemy state, enemies are entities 8, 10, 12 (`$3EF8 + 8 + 2 * n`), not 16 on.
- Testing seeds for a playtester: the debug driver (not in the repository) plus `-stl 45`, starting items by `-si id.min.max...`, and `equipable_characters |= 0x3fff` for the gear to compare.

## King Pug: Script Counters, Custom Conditions, Hand-Sized Sprites (2026-11)

The fourth custom final boss on branch `final-boss` (`-fb kingpug`, `final_boss/king_pug.py`): Pug at 3x with a crown, final Kefka's script with WallChange as an answer to elemental damage, Grudge Ray (Goner), Lullaby, Life Mine. His battle program is in `final_boss/README.md`. What follows adds to the two final boss sections above.

### What a monster does when it is hit (the script after `EndMainLoop`)

- The counter part of a script is read like the main part: blocks, top to bottom, the first whose conditions pass runs. A block that fails falls through to the next.
- **Final Kefka does nothing when hit above 49% HP.** His only answers are `If HP < 17%` (nothing / Battle / Ultima) and `If HP < 49%` (nothing / Battle / HyperDrive), each also needing `If(0x15, 0, 0)` (bit 0 of variable 0 clear: he sets it while charging Goner) and `If(0x05, 0, 0)`. A boss made from him that "does not counter" is most likely just above 49%. King Pug has a third block after those for any other HP; a block added after the last one needs the `EndIf` the vanilla script leaves out before `EndScript`.
- **FC 05 ("if damaged") is not "this hit damaged me".** It is true for every hit once anyone has ever damaged the monster (`$327C` is never reset). For "this hit did damage" use the custom condition below.
- FC 04 (hit by an element) with 0xFF is "the hit had any element": a weapon with an element counts.
- A block placed before Kefka's own answers that ends in `EndIf` swallows the hit when it passes: nothing below runs for that hit. That is why an elemental hit gives WallChange and no physical answer.

### A custom condition: DAMAGED (`damaged_condition_mod`)

- FC conditions are a pointer table at C2/1D55; 0x0A points at an `rts` and is free. One boss can have one use of it: `CHANCE` (Grampaluma) or `DAMAGED` (King Pug).
- DAMAGED is true when the monster has lost more HP (`$3C1C,Y - $3BF4,Y`, max minus current) than at the last test, and stores the new value. The first version stored current HP and compared with a variable that starts at 0, so it missed the first hit: comparing HP *lost* starts right.
- It keeps its value in `$3EB2` (script variables 2 and 3 of the battle), which final Kefka's script does not use. Because testing it stores the value, it can be true once per hit: a second block cannot test it again for the same hit.
- Absorbed or nullified hits lose no HP, so they do not pass. That is what makes "WallChange only when elemental damage > 0" work.

### Attacks

- `experience_damage_mod`: damage = the target's experience / the attack's power byte, ignoring defenses (per-target special effect; Step Mine's own effect 0x1E is replaced). Experience by level: L30 68,304; L45 234,808; L60 561,528; a character who joins at a level has that level's experience (C0/A235). With a divisor of 64 that is 1067 / 3668 / 8773 and 9999 from level 63.
- The free special effects (0x45, 0x46, 0x47) are one per use: Grudge Ray's stop chance (`status_chance_mod`) has 0x45, so Life Mine has 0x46.
- The unused attack slot (Confusion, 170) can be reused by every boss, since a seed has one final boss.
- WallChange (effect 0x26) on himself: weak to one random element, no damage from the other seven, absorbs one of them. A "weakness spell" command (`WEAKNESS = 0x65` in `data/enemy_script_custom_commands.py`) casts by his current weak element, with a fallback before the first WallChange.
- Slow 2 from a script hits the whole party; Stop one character.
- A boss at 0.8x final Kefka's speed was outrun by a level 45 party for the whole battle. Speed went back to 1.0x; slowness is better expressed by what he does than by the stat.

### The Goner picture and colours

- `goner_sprite_mod(pixels, palette, move)` replaces Kefka's laughing head (attack animation 399, on screen at about x 129..161, y 86..118) with any 32x32 picture, 7 colours. `move` shifts it only in **16-pixel steps** (frame tile positions). To put it exactly over something on the boss, move the boss instead (`giant_sprite_mod(..., lower, right)`) and, for the last few pixels, draw the picture off-centre inside its 32x32.
- A sprite cannot be lowered past the mold: height + `lower` must be at most 128. With the bottom pinned, a feature's screen height depends only on its distance from the sprite's bottom.
- `monster_sprite.bounds()` trims empty rows and columns after the last pixels only (right and bottom). Empty rows at the top of hand-made pixels stay and push the sprite down.
- `goner_colors_mod(goner, streak_color, script_changes)` recolours Goner: animation script commands b6 (background), b9/bc (monster); the byte is R 0x80 | G 0x40 | B 0x20, 0x10 = add more, low nibble the amount.

### Sprites drawn at an in-between size

- `giant_sprite_mod(enemy, pixels = rows, palette = colors, scale = (2, 1))` shows given pixels in the place of the enemy's sprite. King Pug's are Pug's at 1.5x (scale3x, then every 2x2 as one pixel, ties keeping the outline) in `graphics/king_pug.py`, shown at 2x: 3x in all, with the chunkiness of a 2x boss. Plain 3x nearest-neighbour looked too blocky and scale3x at full 3x too smooth; both were rejected.
- Anything added by hand (the crown) is drawn at the in-between size so its pixels match.
- A 4bpp monster sprite has 15 colours and Pug uses all of them. Two new colours cost two old ones (their pixels take the nearest remaining colour); reusing existing colours costs none. Show the cost when proposing new colours.
- The generator scripts for the art and the glow are scratch files, not in the repository: the `graphics/*.py` files are the source. Edit them by hand or rewrite a generator.

### Process

- **Previews before builds for art.** Colour and shape questions were settled fastest with a sheet of labelled options rendered from the pixel data (no ROM build), then one build of the choice. Several of my hand-drawn "improvements" (knife, lantern, thinner outline) were reverted in favour of the automatic upscale: offer them as previews, do not build them in unasked.
- A reverted look is kept by `git revert` (the original commit stays in history to revert back to), not by deleting history.
- To check a counter in the emulator: hold the boss at full HP and the party at full HP every step, mash Fight, and count how often a character's HP drops; compare with the build before the change (`uc_counter.py` in the scratch battletest directory).
- When a user reports "X never happens", read the built script first (`script.py` dump): the cause here was vanilla behaviour, not a bug in the new block.

## CzarDragon: Elements, Float, Drain, and a Sprite From a Picture (2026-11)

The fifth custom final boss on branch `final-boss` (`-fb czardragon`, `final_boss/czar_dragon.py`): the game's unused boss with the highest attack of each of the eight elements, Megiddo (Goner plus a random status), Terror (a party drain). His battle program is in `final_boss/README.md`. This adds to the final boss sections above.

### The unused enemy

- CzarDragon is enemy 311: level 83, 60001 HP, an empty script. Its graphics spec is the Blue Dragon's sprite (64x96, large mold 5) with a palette of its own (0x21e: black, red, gold). The boss here uses final Kefka's enemy as every final boss does; 311 only gives `giant_sprite_mod` a 4bpp large-mold spec to copy.
- The highest attack of each element an enemy can use on the party: Fire 3 (121), Ice 3 (122), Bolt 3 (120), Bio (53), Aero (125, whole party), Pearl (108), Quake (111), and for water El Nino (61, whole party, not dodged): there is no water spell. Stronger variants used at low HP: Merton (138, fire and wind), Giga Volt (110), N. Cross (freezes, no damage).
- Quake and Merton have targeting byte 0x04: **everyone on both sides**, the caster too. Magnitude8 (100) is earth on the party only. Quake, Magnitude8, Terrato and Slide have special effect 0x25: they miss a target with Float.

### Elemental properties

- A monster's data has three element bytes: absorb (0x17), no damage (0x18), weak (0x19). The battle has a fourth for every combatant, **half damage** (`$3BE1,Y`, the high byte of the weak word), which the damage routine (C2/0BF2-C2/0C1E) honours for anyone, but only equipment ever fills it (C2/2907). The order of the checks is absorb, no damage, half, weak: the first that matches wins, so an attack of two elements one of which is absorbed heals.
- `half_damage_mod(elements)` gives the final boss half-damage elements: where a monster's weak elements are loaded (C2/2DC9, 10 bytes, 8 bit A, X = monster * 32, Y = its place in the battle) it jumps to code in bank F0 that does the same and, for the final boss's enemy, also sets `$3BE1,Y`.
- Final Kefka takes no damage from poison (0x08 in byte 0x18). A boss meant to take it must clear that.

### Float on a monster: final Kefka already has it (I had this wrong)

- A monster's data has float twice: "Dance" in status byte 3 (bit 0), which the loader turns into Float **that is not taken away**, and bit 7 of the last status byte (`enemy.float`), a float that Dispel removes.
- **Final Kefka has "Dance" set: he, and so every final boss made from him, already flies for good** (`$3EF9` bit 7 in battle). Quake, Magnitude8 and the like (special effect 0x25) never hit a final boss, his own included. I did not check this before giving CzarDragon Quake: I first made him take no earth damage, then swapped Quake for Magnitude8, then "made him fly" by setting a status he had all along. None of it was needed. **Read the enemy's statuses and flags before working around what an attack would do to him.**
- **Setting `enemy.float` on the final boss broke the final death**: he vanished as an ordinary monster does, with no crumbling. That bit is also copied into `$3E4C,Y` (C2/2D7x: `AND #$82`), where bit 7 is evidently not float. Leave it alone.
- Found by bisecting in the emulator: the build before the change, then each of the two settings alone. `uc_death4.py` (scratch) kills the boss and takes frames; counting non-black pixels 192 frames later tells the two deaths apart.

### Drain (Terror)

- An attack drains by flag 0x02 of flags 3 (the Drain spell: flags 1 0x08, which turns it around on the undead; flags 3 0x02). Copying Drain's data into Revenger's slot with Revenger's targets (0x6a, all of the other side) gives a party drain with Revenger's animation; the caster gets the sum of what each target loses, target by target.
- It is ordinary magic damage: the caster's level and magic power and the attack's power, halved for more than one target, then the target's magic defense ((255 - mdef) / 256), Shell, and Morph. Defense, row, Safe and magic block (with the "not dodged" flag) do nothing.
- **Caps (C2/0DED): no more than the target's HP, and no more than the HP the drainer is missing.** At full HP a drain does nothing. Against an undead target (Relic Ring, Zombie) it is turned around: the target is healed and the caster loses.
- Measured on a 9999 HP test party (not level 45), per character: power 60 about 660, 80 about 850, 100 about 1100.

### A random status per target (Megiddo)

- `random_status_mod(data, attack, statuses)`: a per-target special effect (0x45) that picks one of 8 (status byte, bit) pairs with the game's RANDOM (C2/4B65) and ORs it into "status to set" (`$3DD4`, `$3DD5`, `$3DE8`), masked by what the target is not protected from (`$331C` + byte).
- Bank C2 has little room: the C2 part is only `LDA #8 / JSR RANDOM / JSL / RTS`, and the table and the rest are in bank F0 (the data bank is 7E there too, so `abs,Y` still reaches battle memory; the table is read with a long address).

### A sprite from a picture

- The sprite is the one a later release gave him, from a picture the user supplied: a lossy WebP at 2x. Steps (scratch `convert.py`): find the 2x grid by the offset with the least variation inside 2x2 blocks, average each block, keep pixels at alpha 128 and over, reduce to 15 colours, crop to its bounds, write `graphics/czar_dragon.py` (rows of hex digits and a 5 bit palette). 118x111: it fits a formation's 128 pixels at its own size.
- **Reduce colours with k-means seeded by the colours farthest apart**, not a median cut: on a lossy picture the median cut spent its colours on the noise in the dark greys and lost the reds and yellows.
- An uploaded file is untrusted: it was copied into a directory of its own and read with `python3 -I`.
- Unlike the other bosses, whose sprites are read from the ROM when a seed is built, this puts another release's art in the repository as pixel data. The user chose that; say so when it comes up.
- The picture shown before Goner (`goner_sprite_mod`) can also go up: `move = (1, -1)` is 16 left and 16 up. The battle draws a sprite's first row at screen y 16 + `lower` and its first column at x 16 + `right`, which gives where in the 32x32 picture a feature of the sprite is; check it in a zoomed screenshot with a grid before drawing.

### Battle text

- The line before Goner is one of the battle's one-line texts, which share a fixed space. A line of 32 letters (the most the box holds) overflowed it by 5 bytes: `goner_text_mod(..., room = True)` empties four unused lines of Vargas to make room.

### Process

- When the user pastes a list back to change part of it, other lines in the paste may be stale (an old quote was in one): change what was asked and say what was left alone.
- A stat asked for can have a consequence the user did not ask for (full earth damage with Quake in the script). Make the smallest change that keeps the request true, say what it was, and offer the alternative; here the user had a better one (make him fly).

## Juggernaut: Command Counters, MP Damage, and Checking an Attack Before Describing It (2026-11)

The sixth custom final boss on branch `final-boss` (`-fb juggernaut`, `final_boss/juggernaut.py`): a giant TunnelArmr with 1.8x defense and 0.75x magic defense who answers spells. His battle program is in `final_boss/README.md`.

- **Counter by command:** script condition FC 01 takes two command ids and is true when the monster was hit by either (Prometheus: `If 1 0 0` Fight, `If 1 2 2` Magic). Magic 0x02, X-Magic 0x17, Lore 0x0C, Summon 0x19: two blocks cover them. Blitz, SwdTech, Tools and Throw are other commands and are not counted.
- **Final Kefka is protected from every status**, the good ones too. For a boss to buff himself the immunity has to be cleared (`status_immunities.safe = 0`): the cast otherwise does nothing, silently. An ally spell from a script with no SetTarget, or after `SetTarget(0x47)`, lands on himself.
- **TekBarrier is Safe and Reflect, not Safe and Shell.** Its status byte is 0xC0 of byte 3: dance 01, regen 02, slow 04, haste 08, stop 10, shell 20, safe 40, reflect 80. I told the user "Safe and Shell" from the name and built a rationale on it before reading the data. **Read an attack's data bytes before describing what it does.**
- **MP damage along with HP damage** (`mp_damage_mod`): HP damage is dealt at C2/1323 (`JSR C213A7` returns healing minus damage; zero flag none, carry healing; 16 bit A, Y = target). The hook calls that, and when the current attack's special effect (`$11A9`, which holds the effect **times 2**: 0x47 is 0x8E there) is the marker, takes the same from `$3C08,Y`, not below 0. Periodic damage (Sap, Poison) loads its own command data, which clears `$11A9`, so it does not take MP: checked with Sap on a character between two casts.
- A marker special effect only needs the attack-data byte: 0x45 to 0x47 point at "do nothing" in both effect tables, so nothing has to be written there.
- **Fraction-of-HP attacks** (flags 3 0x80): Missile (power 4) took 2499 of 9999, 1/4 of current HP, and saps; Launcher (power 8, effect 0x2C, several strikes) took 7499 to 8749 of 9999 in all. Neither kills.
- Soul Burn at power 30 took 306 to 367 HP and MP from each of a 9999 HP test party.
- TunnelArmr's sprite is 95x63 with a shadow of outline colour under it (`without_shadow(pixels, 1, 12)`); 4/3 is the most that fits (127 wide).

### MirrorCast: an enemy summons the party's espers (2026-11)

- **An enemy script can use an esper's attack as it is** (0x36 to 0x50): C2/1DBF maps those attack values to the Summon command. A custom attack value (`MIRROR_CAST = 0x66`, chosen in the hook at C2/1B25 where a script attack gets its command) reads `$3344,Y`, a character's equipped esper (0xFF none), for a character who is alive and present (`$3018,Y` in `$3A74`).
- **The espers that attack have "abort on characters"** (flags 1 0x80): C2/5905 takes all characters out of the targets, whoever casts. Cast by a monster they named themselves and did nothing until that was skipped for the final boss's enemy (`$33A8,X`).
- **The name at the top** is three bytes queued at C2/3666: 1, the message type (`$3412`: 0 an attack's name, 2 an esper's attack, ...) and an id from a function per type (C2/36C4). For a summon by an enemy the hook at C2/368E answers type 0 and the id of an attack renamed "MirrorCast" (Revenger, which he no longer uses).
- **The espers' animations choose a side with one script command**, C1/D405: it returns how the battle began (`$201F`: 0 as usual, 1 from behind, 2 pincer, 3 side) and the script branches on it. Answering 1 when the caster is an enemy (`$6A38,X` bit 7) and the last attack chosen was MirrorCast puts the esper on the monster's side, facing the party. The party still steps out and the monster still flashes as the target: those are other commands of the scripts and are not changed.
- **A flag in battle memory:** bit 7 of `$3F2E` (its low 4 bits are the characters who have used their esper; only ever touched with character masks). Not a script variable: `$3EB0-$3EB3` are the scripts' VAR 0-3 and other monsters use them (Guardian uses VAR 3).
- **Palidor carried him off the screen for good.** Its animation moves the casters' side (monster coordinates: words at `$80C3` x and `$80CF` y, one per monster) and never moves a monster back; the landing of the jump returns a jumper to where it started. `carried_jump_mod` puts him back at the formation's (16, 16) when he lands, in the hook where the jump command reads the jumper's relic effects (C2/1820, shared with `jump_mod`: one or the other). Found by logging the two coordinates every frame.
- What the espers did from him to a 9999 HP test party: Ramuh about 560 each, Crusader 3850-4500 each and 3351 to himself, Starlet healed him 976, Odin killed 2 of 4, Shoat petrified 2 or 3 of 4, Palidor's landing 6576 on one. The ones that set a status on the caster's side did nothing (he is protected from every status). Ragnarok and Golem are not cast.
- I first reported the reversed look of the summon as something that "would mean reworking each esper's animation". The user pointed at the back attack, and it was one script command. **Before calling something a large job, look for where the game already does it.**
- **Bank C2 ran out, and I sent a stale seed.** With the testing seed's flags C2 had no room for Juggernaut's code; the build failed, the old file was still there, and I sent it as "updated" because I only counted error lines after the send was already queued in the same step. Two rules: **a new boss is built with the testing seed's flags (`uc_debug_seed.py` with `flags45.txt`) before it is committed**, since the plain build and the heavy-flag check both passed; and **a file is sent only after its build is seen to succeed**. The fix was the usual one: the C2 part is only what must be there (a near call to a C2 routine, or the hooked instruction), and the rest is in bank F0 behind a `JSL` (flags survive `JSL`/`RTL`, so a far routine can still answer in the carry or zero flag).

### Juggernaut: statuses, Golem for a monster, chrome (2026-11)

- **Esper numbers are their attack minus 0x36**: ..., 16 Ragnarok, 17 Kirin, 18 ZoneSeek, 19 Carbunkl, 20 Phantom, 21 Sraphim, 22 Golem, 23 Unicorn, 24 Fenrir, 25 Starlet, 26 Phoenix. I tested "Fenrir" as 23 and spent a long time looking in the status code for why Image did not take; it was Unicorn. Logging the attack and the status bytes it loaded (`$B6`, `$11AA-$11AD`) showed it at once. **When an effect does not happen, first log what attack actually ran.**
- Clearing a status in `status_immunities` is all it takes for it to be set on the final boss: Image, Clear, Reflect and Shell from the espers all took. Statuses are applied when the command runs, before its animation.
- **Clear on a boss needs the vanish/doom fix**: a target with Clear is hit by any spell before the check of its protection from instant death (C2/220D). `FinalBoss.FIX_VANISH_DOOM` turns `bug_fixes/vanish_doom.py` on for such a boss whatever the flags say.
- **The game's Golem is the party's whoever calls it**: its effect (C2/3F65) stores the target's HP in `$3A36`, and the wall only takes the blows of Fight on a single character (C2/2272: `CPY #$08`). `golem_mod(hp)` gives a monster caster a wall of its own, kept in script variables 2-3 (`$3EB2`; no script of the final battle uses them): where an attack's damage to a target is known and physical attacks are told apart (C2/0C2D: `LDA $11A2 / LSR`, damage in `$F0`, Y the target), a physical attack on him takes its damage from the wall and does 0, which is what is shown.
- A palette by ranges: TunnelArmr's colours 3-7 are his purple body, 8-11 and 14 his olive wheels and claws, 12 and 15 the red mark. Greys by brightness with a blue tint (x0.85 for dark chrome, x1.25 for bright) and the reds left alone.

### How a summon hides the party (2026-11)

- Four things take the party off the screen during a summon, and all four had to be left alone for his MirrorCast before the characters showed:
  - `$61BD + 0x20 * n`, a byte per character (0x30 as it is, 0x20 while fading, 0x00 behind everything): set for all four by animation command 0xA8 (C1/D45C, value after the command), by C1/E746 (value at the script's place), by C1/9673 (0x20) and by C1/92FB (0x00, in the summon's own routine).
  - `$62BF`: nonzero stops the characters' palettes from being set each frame, so a fade of their colours holds (command 0xA6, C1/D493; also the fade routines C1/91DC and C1/920C, which still run and are the dark flicker that is left).
  - **`$62BD`: nonzero and the characters are not drawn at all** (read at C1/29B1; command 0xA7, C1/D48B). This was the one that mattered.
- The animation script commands are bytes 0x80 and up, dispatched through the table at C1/C884 by (command - 0x80); `0x83 nn` dispatches through a second table (C1/D9E3).
- **How it was found:** snapshots of all of WRAM before, during and after the summon, keeping the addresses that were equal before and after and different during (378 of them), then the bankC1 listing for who writes each candidate. Two candidates looked right and were not; logging the candidates every frame against the frames where the party was gone picked `$62BD`.
- The bit that says "his summon" (`$3F2E` bit 7) is now also set or cleared where every summon is named as it is carried out (the hook at C2/368E), so a summon of the party's between his choice and his cast is not taken for his.
- Not done: the hit effects of an esper are still shown on the monster's side (his flash with Ramuh). They are written into each esper's script.

### Golem's hand is a character's dodge animation (2026-11, not solved)

- When Golem takes a blow for a character, the hit check (C2/2293) sets a "golem block" flag, C2/23BF picks the block animation and stores it in `$AA + character` (0-3): **one byte per character slot**, sent to the graphics code with the attack. A monster has no such slot, and C2/22BD sends a monster target straight to "miss", so the hand cannot be asked for on a monster through the game's own path.
- For Juggernaut's wall (`golem_mod`) a blocked physical attack shows as 0 damage and nothing else. Showing the hand on him needs the routine in bank C1 that draws a character's block animation, called for his position; I did not find it (the bankC1 listing has no comments there, and `$7B49,X`, which looked like it, is the damage numbers).
- A next attempt should start from the block animation itself: set the party's wall (`$3A36`) by hand, have a monster use Battle on a character, and diff WRAM/VRAM while the hand is up to find its graphics and the routine that places them.

### Golem's hand: what it is (2026-11; solved in the next section but one)

- Reproduced in the emulator: write the party's wall (`$3A36`) every frame and have the boss use Battle. The target character's dodge byte (`$AA + n`, sent to the graphics code as bytes 10-13 of the animation command and kept at `$62A5 + n`) is 6, and the hand is up for about 40 frames. The damage shown on the character is what the wall took.
- **The hand is an animation thread, not part of the character's sprite.** While it is up, one thread in the blocking character's own block of threads is active (thread offset 0x80 * character + 0x10: 0x190 for the fourth): its script pointer is in D0/79B5-79CF, which is **animation script 0x44** (pointer table D1/EAD8), used by **attack animation record 0x3F**; its sprite is frame 0x19 with attribute 0x36, and the OAM has two 16x16 sprites (tiles 0x48 and 0x4A) next to the character. Thread fields: `$6A2E+X` (state, script pointer at +3..+5, caster at +10, target at +11, x and y at +12..+15), `$64DE+X` (the sprite: x, y, frame, attribute).
- `$62A5 + n` is read in one place only (C1/3516, the character's pose). The per-target loops of the attack animation (C1/A84A, C1/AA1C, C1/ACFA; target index in `$890B`, 0-3 characters and 4-9 monsters) launch a thread with `JSR $B23E` (script pair in `$22`, animation record in `$24`): dodge type 3 gets (0x0101, record 0x48 or 0x63) and missed targets (0x0202, record 0x42). **Where type 6 gets record 0x3F is not found yet**: no `LDY #$003F` in bank C1.
- Next: find the launch (look for record 0x3F or script 0x44 reached through a table indexed by the dodge type, or from the spell's animation data at `$6273`/`$627D`), then launch the same thread for monster target 4 when his wall takes a hit, and see where a monster's thread puts the sprite.
- Method that worked: pickle snapshots of WRAM every 10 frames around the event, diff "before = after != during", and read the OAM mirror (`$0300`, high bits at `$0500`) for the new sprites; then the thread arrays for the slot of the character involved.

### Golem's hand on a monster: solved (2026-11, `golem_mod` on branch `final-boss`)

- **The launch is in the Fight animation, C1/C01F:** `LDA $12` (target); `BMI $C05C` (a monster: skipped); `ADC #$0A; TAY; LDA ($78),Y` (the character's dodge type from the animation command); `BEQ $C05C`; `DEC; JSR $BEB9` (loads the dodge graphics, tables C1/B752 and C1/B759); `LDA $C1B74B,X; STA $626E` (the script run as the hit thread on the target). Table C1/B74B by type - 1 is scripts 45, 46, 48, 47, 40, 44, 43: type 6 Golem is script 0x44, type 7 the dog is 0x43. So only the Fight animation does it, and only for a character.
- **Script 0x44** (D0/79B5, pointers at D1/EAD8): `00 20 9a 89 0e 1f 8a c9 00 80 88 83 70 83 27 89 10 83 60 19 83 80 19 8a c2 c0 ff`. Command 0x88 (C1/C9C9) sets the thread's sprite position from the target *character's* structure (`$61B7,Y` and so on): for a monster target that is garbage, and the hand is drawn off screen or in a wrong place.
- **Two hooks show it on the boss.** (1) C1/C01F-C02E is replaced by `JSL dodge; BCC $C05C; JSR $BEB9` + NOPs: the far routine returns the character's type - 1 as before, or 5 (Golem) when the target `$12` is `0x84` (the first monster) and a "blocked" bit is set. (2) C1/C9CC-C9F5 (command 0x88) goes to a far routine: target (`$6A39,X`) negative means a monster, and the position `$6A3A,X` / `$6A3C,X` is set to a given place; otherwise the original code. `(130, 88)` puts the hand just in front of a boss that fills the formation (the script then moves it 18 toward the party and 8 down).
- **The "blocked" bit** is bit 0x40 of `$3F2E`, set in the physical-damage hook (C2/0C2D) when the boss's wall takes the damage and cleared for every other attack on him, so the hand does not show once the wall is gone or for magic.
- Checked in the emulator: the hand comes up in front of him for each Fight the wall takes, and a party Golem block on a character is frame-for-frame the same with and without the hooks. Not checked: a physical attack that is not Fight (Blitz, Tools, Jump): those animations never go through C1/C01F, so they show 0 damage and no hand, the same as for a character.
- **How it was found:** log the thread arrays (`$6A2E+X` for X = 0x200-0x27f, the first monster's threads) every frame during a party block to see which script ran, search bank C1 for the write to `$626E`, and read back from there.

### Golem's wall shows its damage: mark the target in `$3A82` (2026-11)

- For a character the game shows the damage Golem took and deals none of it. All of that hangs on `$3A82` = the target Golem took this blow for (0xFF: none; nulled for every strike at C2/317B): C2/13A7 zeroes the damage dealt when it is set (the number shown still comes from `$33D0,Y`), C2/0CD4 works the damage out with a defense of 192, and C2/630B takes `$33D0,Y` from the party's wall `$3A36` when `Y == $3A82`.
- So for a monster's wall (`golem_mod`): in the physical-damage hook (C2/0C2D) `STY $3A82` when his wall has HP, and hook C2/6316-6322 to take the damage from his wall and not `$3A36` when Y is a monster. The first version zeroed `$F0` there, which showed 0.
- Soul Flare (`mp_damage_mod(mp_cap = True)`): damage capped to the target's MP by lowering `$33D0,Y` just before C2/13A7 in the deal-HP-damage hook (C2/1323), so the number shown is the capped one.

### Negarapa, and Condemned counters in the final death (2026-11, branch `final-boss`)

- **What she is** (`final_boss/negarapa.py`, `-fb negarapa`; the full battle program is in `final_boss/README.md`): the eighth final boss, filling the "death and percentage damage" niche: Nerapa at 1.75x (2x puts her head behind the attack-name box), 16 px lower, 20 px right. Final Kefka's stats; absorbs fire, weak to ice and pearl. First turn: Condemned on each of the party (four casts in the once-only first-turn block). Above 53% HP six turns of Fire 3, S. Cross, Demi, Doom, Roulette, Battle and Demon Whip (no Fallen One). At 53% and below, Kefka's charge-up cycle with Last Rites (Goner + Condemned), then Quartr, X-Zone, Doom, Merton, Flare. Below 13% Kefka's Last Rites / Meteor, and his Ultima counter below 17%; at any other HP she answers a hit with Shimsham / Battle / nothing (Demi / Shimsham / nothing was too much, per Hans's playtest).
- **Design intent (Hans):** four Safety Bits would trivialize it and that is accepted: in a randomized run the party has two relic slots each and must be ready for anything. Expected play is one true support character (Safety Bit or Memento Ring + Ribbon, Life spells, healing) raising the rest. The count of 20 was kept on purpose.
- **Her sprite** (`graphics/negarapa.py`) is not the game's Nerapa scaled up (hard to make out at 1.75x): Hans supplied Nerapa's picture from a later release (a smooth upscale, 360x608 with alpha), brought down with a box filter on premultiplied alpha to 66x112 and mapped to the 15 colors of Nerapa's own palette (nearest color), which kept the detail and still looks like this game's art. Tried and not kept: 15 colors picked from the picture itself (smoother, pinker), the palettes of the monsters sharing her sprite (Woolly green, L.60 Magic blue: same graphics pointer, palette index swap), and her greens turned grey. The generator scripts were scratch (`convert.py IN OUTDIR HEIGHT [PALETTE_JSON]`, k-means from farthest colors when no palette is given, as for CzarDragon).
- Gotcha: regenerating a graphics module and rebuilding within the same second can leave a stale `.pyc` in use (the build came out identical to the previous variant); wait a second or compare md5s.
- **Her line** before Last Rites is Nerapa's only line in the game ("Mwa-ha-ha... You think I'm going to let you escape?"). The one-line battle text box holds about 32 letters and a longer text wraps over itself, so it is two texts: the Goner text (140) and one of Vargas's freed ones (0x12), with a second `Message` inserted after each `Message(140)`.
- **The skull** (`graphics/skull.py`) is Kefka's laughing head recoloured, not redrawn (Hans rejected a newly drawn front-facing skull): lighter four palette entries bone, darkest two skin, the trail under the head all skin; an empty eye socket, a hollow nose cut back halfway (the tip is cartilage), an empty mouth behind his existing teeth, and lower teeth up to the chin. `goner_sprite_mod(..., move = (1, 0))` puts it by her knee (16 px steps only).
- **Demon Whip** is the special (Havoc Wing renamed) with special-graphic entry 29 rewritten: line, red palette, Flail sound (not verified by ear in the emulator).
- **Vanilla bug:** if any character's Condemned counter is shown when final Kefka's death animation runs, dark vertical bars cover the whole background for the length of the dissolve. Zeroing the counters (`$3B05 + 2*slot`, and their displayed copies `$202A + slot`, copied at C2/5C54) removes them. Fix (`no_counters_in_final_death_mod`): hook the enemy script's animation command handler (0xFA, C2/642D; `$B6` = its first byte) and zero both when the animation is 0x0D, the final death.
- **Condemned's count** (C2/09B4) is 81 - (caster level + random(caster level)), at least 20: a level 71 caster always gives 20, about 40 seconds. It is only started when the status is newly set (bit 5 of `$3204,X`), so casting it again on someone still condemned does not restart it. A status in an attack's data (Goner's byte 11 |= 0x01) sets it along with the damage.
- **Monster special attack looks:** `CF/37C0 + enemy` is an index into a table of 8-byte entries at EC/E6E8 (weapons use the same format at EC/E400): byte 3 = the picture of the hit (0 diagonal line, 2-4 arcs, 5 horizontal line, 7 three claw lines, 9 a spark), byte 4 = its palette (0x35 red, 0x39 orange-red, 0x34 orange, 0x30/0x31 green, 0x33 blue, 0x32 white-blue, 0x38/0x3C yellow), byte 6 = its sound (0x5B the Flail's). Entry 29 is used by no vanilla monster.
- **Final Kefka's laughing head** (animation 399) is a decapitated head in profile, looking up and to the right: nose = the point at the upper right, one eye left of it, open mouth under it showing a row of teeth, chin = the point at the right middle, and blood trailing under the neck at the lower left. `$SP`-side reader: decode the 4x4 8x8 tiles of its layout (3bpp at D3/0000) with the palette at D2/6000 + 16 * palette byte.
- An enemy script's first-turn block (`If 21 36 0 ... EndIf`, a once-only bit) can hold attacks and an `EndTurn`: Negarapa's four Condemned casts are there.

### The final battle's tiers are battle backgrounds: the Christmas patch (2026-11, scratch tool, not in the repo)

- **How the final battle is drawn.** Tiers 1-3 are battle backgrounds 0x33, 0x34, 0x35 and tier 4 is 0x36, with final Kefka (enemy 298, formation 0x202) as an ordinary sprite. The nine tier enemies (343-351; formations 0x1D7, 0x200, 0x201) all share one sprite spec (`a715804206`: a beast, also used by enemies 38, 132, 336) and it IS drawn: the "tigers" of the statue are that sprite. The real battle is pack 0x165 with background 0x33 (`event/kefka_tower.py`).
- **Battle background format.** Properties at E7/0000, 6 bytes each: 3 tile-set indices (0xFF none), 2 tilemap indices, palette index (bit 7 a flag). Tile sets: 3-byte pointers at E7/1650, LZ-compressed when the bank is >= E7, 0x1000 bytes (128 4bpp tiles) each, loaded to VRAM words 0x1000, 0x1800 and 0x4800 (tile numbers 0x000, 0x080, 0x380). **The set index is multiplied by 3 in an 8-bit register, so only indices <= 0x55 work** (0x4B-0x55 are free); higher ones read garbage. Tilemaps: 2-byte pointers at E7/1848, bank E7 only (C1/1C85-1C96), compressed, 0x800 bytes = 32x32 words, 19 rows seen (256x152), word = tile | palette (5-7) << 10 | 0x4000 h-flip | 0x8000 v-flip; blank tile 0x37F. Palettes: E7/0150 + index * 0x60 (3 x 16 colors, color 0 of each not shown).
- **The scroll between tiers limits a tier to 2 sets (256 tiles, numbers < 0x100) and 2 palettes (5 and 6).** While tier N scrolls into N+1, the incoming one is shown with its tile numbers + 0x200 and palettes - 2 (C1/1CA5: high byte + 2 - 8), and only 0x40 palette bytes are copied. A third set or palette shows as garbage in the incoming picture and over the menu windows. The scroll into tier 4 is the same.
- **To put tilemaps outside bank E7:** replace C1/1C85-1C96 with a JSL to a routine that reads a 3-byte pointer table for indices >= 0x40 (the tool does this; its code and data go to an empty bank: F1 and F3-FF are all 0xFF in a rolled WC rom).
- **`utils.compression.compress` can emit a stream the game hangs on.** When the last group of 8 items is full, it still appends a flag byte with nothing after it. The battle-background loader (C2/FF6D) only checks "all bytes read" after an item, never after a flag byte, so it reads past the end and never stops: the battle screen stays black. About 1 blob in 8. The tool's builder strips that byte and fixes the size header. Not fixed in the repo (it would change existing output); other users of `compress` (title graphics, maps) have not shown the problem, but they would be exposed to it if their decompressor behaves the same.
- **Hiding a tier enemy's sprite:** give it a spec with a small mold that has only its first tile (small mold 71, 87 or 109 are exactly that; a mold with an empty first row hangs the battle) and a graphics pointer to 32 zero bytes somewhere in the monster graphics. Its formation position (x, y nibbles, 8 px steps, 15 max) is then just where the cursor and hits go.
- **Final Kefka's sprite in place:** his graphics pointer, large mold 0x20 and palette 0x20C are used by no other enemy, and he has room for 149 tiles (his mold's count); a sprite with fewer tiles can be written over his with a new mold and palette, no free space or loader hook needed (unlike `giant_sprite_mod`). His sprite's top-left on screen is 8 * formation position + 1.
- **The tool** (`christmas_final_battle.py IN OUT`, plus `christmas_data.json` built by `build_data.py` from the picture): a stand-alone patcher for a rolled rom with the default final boss; it refuses a rom with `-fb`. Hans wanted it as a one-off patch tool, not a flag; stats and scripts are untouched. Converter notes: tiles grouped into palettes by k-means, then the two nearest tiles merged (flips allowed) until 256 remain, with non-sky tiles costing 4x and the sky blurred first so the sky absorbs the loss.

### Regen and Seizure are blocked together (2026-11)

- For Kirin's Regen to take on the final boss, both `regen` and `seizure` have to be cleared in `status_immunities`: C2/2675 makes a monster that blocks one of the pair block the other. So a boss with Regen can also be sapped. His Regen heals about 230-250 a tick at 30000 of 62000 HP.

### Christmas patch, later rounds: costumes, a formation mold, a script text (2026-11, branch `christmas_boss_special`)

The tool is now in the repo: `tools/christmas_final_battle/` on branch `christmas_boss_special` (off main), with its README.

- **The four tiers are one tall picture.** The scroll stacks the next tier right on top of the current one, so cutting one picture into 4 screens removes the seam. The reindeer rows are not a screen apart in the art, so the builder maps source rows to output rows through a list of anchors (`ROWS`), not one scale.
- **The hand cursor can go further right than a position allows.** A position is a nibble of 8 px steps (max 120 px). An invisible enemy's one tile can sit N columns into its mold: the hand moves 8N px with it. The tool writes one small mold per shift over unused small molds.
- **The real final battle takes its party from the final lineup.** Starting pack 0x165 from an NPC without `field.InvokeFinalLineup()` gives four copies of the lead character.
- **Goner's colours** are in its animation script at D0/0083: colour byte 0x80 red, 0x40 green, 0x20 blue. The streaks use animation palettes; D2/6000 palettes 0xFA-0xFE are free.
- **A monster's graphics from any bank:** C1/210B (19 bytes) adds E9/7000 to pointer * 8. Replace with a JSL that, for pointers 0x7FF0-0x7FFF (no monster has them; test `< 0x8000` too, bit 15 is the 3bpp flag), reads a 3-byte address from a table. Mold and palette can stay in place when no other enemy shares them (Ultros 2-4: enemies 301, 302, 360; Chupon: 64 and 303).
- **How a formation's monsters share graphics.** 16x16 tiles in all. The formation mold (C2/D01A pointers, 4 bytes a monster: tile offset `(row * 16 + column) * 0x20`, width, height) gives each a rectangle. **Only the tiles a sprite's own mold has are loaded** (C1/22A5 skips the rest), so two rectangles may overlap where one sprite is empty. Widths and heights clamp the sprite.
- **Each mold also has sprite lists** (C2/C4A4: 6 pointers a mold; lists at C2/C540-C688): per monster `x, y, pieces..., FF`, a piece being one of 16 blocks of 4x4 tiles (`row * 4 + column`). They are used in ordinary battles too (the first piece's tile is where the monster's tiles start), and **the six lists are read one after the other from the first pointer**: pointing slot 1 at another mold's list does nothing. A new mold needs its six lists written consecutively.
- **Adding a 14th mold** (index 13; the mold is the top nibble of formation byte 0): the pointer tables have no room. Copy mold data and sprite lists to another bank, recompute the 16-bit pointers, and patch the readers: `LDA $C2D01A,X` at C1/20D1 and C1/254A, `LDA #$C2` at C1/20C6 and C1/2540, `LDA $C2C4A4,X` / `$C2C4A5,X` at C1/3E97 and C1/3E9D, `LDA #$C2` at C1/3EA3. Same recipe as `helpers_layout_mod`.
- **Ultros 2 (formation 0x1DA, the opera) loads four copies of him** in mold 0 (four 8x8 rectangles), so Ultros cannot be wider than 64 px. Formation 0x1DD is Chupon (slot 0, absent at first) and Ultros 4 (slot 1). Pack 0x16B is that fight; the game uses background 48 for it.
- **Ultros has no ordinary map sprite.** NPC sprites 94/95 with split/const set are pieces of a special object; one of them alone on the airship deck draws a stray bar.
- **A reference picture that is enlarged pixel art** can be brought back exactly: find the pitch (here 1184/240 and 912/184) from where neighbouring pixels differ, then take the median of the middle of each cell. Check the subject's size against the game's sprite before assuming it must be redrawn: this one matched pixel for pixel in the body.
- **Free room the script pointers reach:** CF/CF50-D0CF (in `memory/free.py`, still all 0xFF in rolled roms) is inside CF/8700 + 16 bits, and also inside the battle text pointers' reach (base CF/0000). Battle text ids 142-255 all point at the last text: they are free ids. Bank C2's vanilla free room at C2/6469-67FF still has FF runs in a rolled rom (take from the end).
- **Text before one of three random attacks:** a script cannot attach a text to one outcome of `F0 a b c`. Split into blocks under the same conditions: `[chance 85/256] text, attack` / `[chance 128/256] second` / third, which keeps 1/3 each.

### Atmorpheus: flat damage, a self-heal inside an attack, targets (2026-11, branch `final-boss`)

- **Check ARCHIVE.md before building a boss.** I did not, and re-learned two things already written here: final Kefka floats for good (Quake never hits a boss made from him), and he is protected from every status (a status in `status_effects` he is protected from is silently not set: natural Reflect needed `status_immunities.reflect = 0`). I also reported "statuses 0080" as Reflect when 0x80 of `$3EF9` is Float; Reflect is 0x80 of `$3EF8`.
- **Clearing "dance" in a monster's `status_effects` removes the lasting float and leaves the final death intact** (unlike setting `enemy.float`, which breaks it). With it cleared, his own Quake hits him.
- **In a per-target special effect, X is not the attacker.** C2/387E does `PHX PHY PHP`, `LDX $11A9`, `JSR (C23DCD,X)`: X is the effect * 2. The attacker is at `5,S` (8-bit registers). I wrote to `$3DE8,X` / `$33E4,X` with X = 0x8A before noticing.
- **Healing the attacker from inside his attack:** set `$33E4,attacker` (healing to show and apply) in the per-target effect; the game applies and shows it as a green number even though he is not a target. Regen: OR 0x02 into `$3DE8,attacker`. Healing does not mark him as his own attacker (C2/12F5 only records an attacker when damage exceeds healing).
- **Flat damage:** in the per-target effect, `STZ $3414` and store the amount in `$11B0` (as Blow Fish's per-strike effect does with 1000); set flags1 0x60 in the attack's data. One free effect serves several attacks if it tells them apart by the power byte (`$11A6`), which is otherwise unused. Half of the target's full HP is `$3C1C,Y >> 1`.
- **Name the target before every turn in a conditional block**, as final Kefka's own blocks do (`SetTarget(0x47)` = the attack's own targeting). A turn after an `FD` with no `F1` took the boss himself as target: Goner with no `F1` hit him, and HyperDrive in the turn after Empower hit him. The unconditional rotation got away with one `F1` at its start in my tests, but name it every turn anyway.
- **HyperDrive sets Seizure** (status byte 2, 0x40), which removes Regen.
- The emulator party of seed `uc4` is level 1: tests set `$3C1C` (max HP) and `$3BF4` for the living each frame. `uc_boss.py HOME ROM SHOTS HP% FRAMES EVERY [idle]` (scratch) starts the boss at a share of his HP and logs HP and status changes.
- **Status protection is not four bytes in a row** (2026-11-30). "Not protected from" is `$331C,X` for status bytes 1-2 and `$3330,X` for bytes 3-4. I had `0x331c + status_byte` in `status_chance_mod`, `random_status_mod` and Ice Age's freeze: for byte 3 or 4 that reads another entity's bytes (for the 4th character, the first monster's). It showed as "one character is never frozen", which I reported as "protected" without asking by what; Hans asked, since nothing in the game protects from Frozen. Fixed with `VULNERABLE = (0x331c, 0x331d, 0x3330, 0x3331)`. **An unexplained immunity is a bug until the item or flag that gives it is named.**
- Ice Age (Ultimaro, in Fallen One's place, attack slot Confusion): a per-strike effect picks from `$A4` (the characters about to be hit) with C2/522A (random set bit; uses `$EE`, clobbers X) and C2/51F9 (bit to target index in Y): one frozen always, a second 1/2, a third 1/4. `JSR C24B5A` returns with the flags of its `PLX`, not of A: compare A before branching.
- An animation's colour commands only take colour away from the background or give it back: over the final battle's gold, "less green" is a red violet, and "more blue" does nothing. `attack_colors_mod(attack, color)` recolours an attack's layer palettes (Yeti Blast in white).
- **Seize / Entwine / Discard work for any monster** (Uncle Ulty, 2026-11-30). Seize is special effect 0x2E: it records who holds whom (`$3358,X` / `$3359,Y`), sets bit 7 of the monster's own variable (script variable 36), and the engine then drains the held character at the monster's ticks (command 0x2D) until Discard. The held character is gone from the party's line. On the giant final boss the tentacle "reach" stretches the whole sprite to the target.
- **What a script block does is done after the whole turn is read**: `FB 00 00` (timer reset) in a block that "continues" (ends on a never-true condition) has NOT happened for the blocks read after it in the same turn. My per-character Seize blocks all passed in one turn (a second Seize missed, then Entwine). Make such blocks exclusive with conditions that are true at read time (FC 09 "lacks status" for the characters before). FC 08 / 09 take a target and a status number (18 = slow); the attack's target is the one the last condition is true of.
- **An attack animation's colours may be loaded by its script**: `80 2c nn` loads animation palette nn (Alexandr's flames: 0x76); the palette bytes of the 14-byte entry did nothing for that layer. Entry byte 9 is the sound and `c9 00` in a script plays it (assumed from CleanSweep's script; I cannot hear the emulator).
- **A layer animation of one's own**: id 0x173 is used only by the animation of Clear (attack 164, used by nothing). Its 6-byte record (D4/D000) and script pointer (D1/EAD8) can be rewritten. The 120 ids that no attack animation names are NOT free: weapons and others use them.
- `new_attack_mod` writes the attack's animation entry in `data_mod`, which lands after `battle_mod`'s writes: pass `animation = False` when `battle_mod` writes the entry.
- **Where a seized character is drawn** (2026-11-30). Seize's script (layer 0x23d, D0/0DE9) is `80 76 n` (stretch the monster towards the target, C2/B38C), `80 72 n` (skip n bytes unless the attack hit, C2/AFF8), `80 77` (C2/B331: save the character's place in `$6256`/`$625E`, then x = `$6F7E,X`, y = `$6F80,X` - 0x30, the animation's place: the middle of the monster); Discard's `80 78` (C2/B361) puts them back. A character's place on screen is `$61B7`/`$61B9` + 0x20 per slot (16 bit, top left). For a 128 px boss the middle is behind him: `seized_position_mod` replaces C2/B34A-B35C with a call that uses fixed coordinates when the formation's first enemy (`$2001`) is the final boss. The C2 listing in `claude_reference` ends at C2/6468: the animation helpers above it have to be read from the bytes.
- **Grampaluma revisited** (2026-11-30). A character's wait to act is `$3218,Y` (16 bit, counts up; high byte 0 = the bar is full and they are choosing or queued). "Reset the ATB" for one who is still waiting: high byte 1, low 0; leave a full one alone (their menu or queued command would be out of step). The game has specials named Gouge (Gold Bear, blow graphic 12) and Throat Jab (Gigantos, 8). `attack_special_animation_mod` now takes `{attack: enemy}` for several attacks. Final Kefka's entrance block can end on a never-true condition so that his first turn is one of his own. A final boss that does not use HyperDrive can have another attack in its slot (it is his alone); with Confusion and Clear that is three attack slots.
- **Interrupting a character** (2026-11-30, Grampaluma's Sweep). `JSR C20783` with X = the entity is the game's own "start over": it sets bit 6 of `$3AA1,X` (reset the ATB) and bit 6 of `$3204,X` (leave the queues), and clears bit 7 of `$3AA0,X`. The battle loop then runs C2/0A0F (drops the queued records and the wait-queue entry) and C2/0977 (ATB high byte = 1, clears the "ready" bits, and for a character sends message 3 to the menu code through C2/6411: the open menu closes and goes to the next ready character; message 2 is "this character is ready"). Used by the game when Control ends. Setting the ATB and the bits by hand without message 3 leaves the menu open on a character whose bar is filling. From a per-target effect: `PHX / TYX / JSR $0783 / PLX`.

### Physical or magic, Image and Clear (hit determination, C2/220D)

What decides whether an attack hits, from its data bytes (`data/ability_data.py`):
- **Clear (vanished)**: a physical attack (flags1 `0x01`) always misses; anything else always hits, and Clear is then removed.
- **Reflect**: skipped when flags2 has `0x02`.
- **flags3 `0x20` (can not be dodged)**: always hits, and the Image and evasion rolls are never reached.
- Otherwise a hit rate (byte 8) of 255 always hits; for a physical attack an **Image** takes the blow (always a miss, and 1 time in 4 the Image is removed), then evasion (magic: magic block) is rolled against the hit rate.
- Tentacle (the source of several bosses' blows) is physical with flags3 `0x20` and a hit rate of 0: clear `0x20` *and* set a hit rate (100 is a monster's own), or every blow misses.
- Making a physical attack magic changes its damage a lot: Grampaluma's Sweep needed 3.05x the power to do the same (0.44x → 1.34x Tentacle's, about 3500 to a defense of 100), and it is then lowered by magic defense and Shell.
- Emulator check: `uc_image.py HOME ROM FRAMES DEF MDEF id=name...` with `WANT=icbn` (per slot: image, clear, both, neither; set again each frame). `$3EE4` bit `0x10` is Clear, `$3EE5` bit `0x04` Image; `$B6` is the attack being done.

### King Pug's walk: how a script moves a monster, and how a script is read (2026-11)

- **The Pugs' fight is the reference** (enemy 255; Hans pointed at it after I had spent a long time on animation scripts). A script's `FA kind mask 00` asks for an animation: **04 is a step forward (8 pixels toward the party), 03 a step back (8), 07 a fixed 64 back** (the Pugs stab at exactly 8 steps), 0A the laughing head, 0D the final death. Kinds 00-0D exist (pointers at C2/E5D3); the handler is C2/E63D, called from C1/91CC.
- The Pugs: each turn `FA 04`, Battle, variable +1; hit three times, `FA 03` and variable -1; at 8, the special, variable 0, hidden (`F5 0A 04`), `FA 07`, shown (`F5 0A 02`). `F5 nn 02` shows without healing (00 heals to full), 04 hides without the end-of-battle check.
- **A way back of any length**: `FA` is carried out at C2/642D with the kind in `$B6`. A hook there (all of it in bank F0: the 7 replaced bytes become a `JSL`, and for a kind of its own the routine drops its return address and `JML`s to an `RTS` of bank C2, so C2 needs no room) moves `$80C3` by 8 x the count and zeroes the count. It runs in its turn of the queue: after the animation of the attack before it. A second kind of its own counts a step and goes on as kind 04, which saves 3 script bytes a turn.
- **How a script is read** (C2/1A91-1AD0): **every turn starts at the top.** A failed `FC` skips to after the next `FE`. `FD` ends the turn and bookmarks its place *and its block* (blocks are counted by `FE`s passed): next turn, the first non-`FC` command reached in that same block jumps to the bookmark. So a block's leading conditions are tested again every turn, a list inside a block goes on where it was only while its conditions still hold, and a block reached for the first time starts at its first turn. `FE` and `FF` clear the bookmark. Variables (`F8`) and bits (`F9`) change when read; attacks and `FA`/`F5` are queued and carried out later, in order.
- Script variables are `$3EB0 + n`; `FC 0D var n` is "at least n", `FC 15 var bit` "bit clear".
- **The scripts have little room**: 185 bytes were free before this, 66 after. A target named before each attack is 2 bytes; the default (last) block does not need them, as final Kefka's own has none.
- **Bank C2 was full again with the testing seed's flags** (`flags45.txt`): the failure showed up in another routine's allocation (`status_chance_mod`), not in the new code. Same fix as always: C2 gets a `JSL` and an `RTS`, the rest goes to F0.
- Monster x is `$80C3` (word): his home is 16, and after 6 steps (64) his lantern is beside the party. `uc_walk.py HOME ROM SHOTS HP% FRAMES EVERY [drop=FRAME:PERCENT]` logs x, the count, the attack and who is dead.

### Fractional damage, and CzarDragon's Royal Claw (2026-11)

- **An attack that takes a fraction of the target's HP** has flags3 `0x80`, and its power byte is the sixteenths (Demi 8, Quartr and Lode Stone 12, W Wind and Cyclonic 15). The game's own all also have flags1 `0x02`, a miss on anyone protected from instant death: that is a separate bit, cleared for Royal Claw (Lode Stone's data, power 14: 8749 of 9999 measured).
- **Flare Star is by the target's level**: 80 x level, shared among those it hits, whatever the defenses (60 each on a level 1 test party of four; 900 each at level 45). Test damage of level-based attacks with a levelled party in mind.
- Enemy-usable attacks by element at their strongest, for filling a magic boss's lists: poison Bio Blast (60, party, poisons and saps; Bio is 53), water El Nino 61 / Aqua Rake 71 (wind and water) / CleanSweep 50, earth Quake 111 / Magnitude8 100, pearl only Pearl 108, wind Aero 125, ice Absolute 0 110 / Storm 100 / Surge 55, bolt Giga Volt and WaveCannon 110, fire S. Cross 120 / Merton 138; no element Flare 60 (no defense), Shrapnel 120.

### Script targets, self-buffs in a random choice, and a container reset (2026-12)

- **Target 0x47 in a script is "the attack's own target"**, in turns and in the answers to being hit alike: with it, Rflect and a thrown Shadow Edge go to the monster itself and a blow or a thrown knife to the party. So one `SetTarget(0x47)` serves a `RandomAttack` that mixes self-buffs and attacks; `0x44` (a random character) before it sent Rflect and the Shadow Edge to a character. (Earlier notes and comments call 0x47 "who hit him last": it is not.)
- **Shadow Edge thrown is a buff** (Image on the thrower), not damage. A second thrown item for a script is one more entry in `command_attacks_mod` with an attack value of its own (0x67 here).
- For Rflect or Image to take on a final boss, clear `status_immunities.reflect` / `.image`.
- **`$B6` also holds battle text ids**: a text with id 0x12 logged as X-Zone (attack 18). Confirm an attack by its effect, not the label alone.
- A counter is hard to see when the test party's Fight goes to a boss's helpers (Grampaluma): force the choice by patching the three slots of the `F0` in a copy of the built ROM, and the target byte before it.
- A boss's HP stages are `If(0x06, 0x36, percent)` in WC (a percentage of the most HP, not final Kefka's raw values): Negarapa's are 60 and 25.
- **The cloud container was reset mid-session and the scratchpad with it**: the vanilla ROM, the worktrees and every scratch script. Git was untouched. The tooling is now in `claude_reference/final_boss_playtest/`; the ROM has to be uploaded again; `git worktree add` brings the branches back. The emulator core then needed a shim (see that folder's README).

### Final bosses, 2026-11-30 and 12-01: what was learned

**Design direction (Hans, from playtests).** Playtesters like the bosses distinct and themed: an opener of the boss's own in the place of Fallen One, no turn that is "nothing", and final Kefka's Meteor and Ultima kept by CzarDragon alone. Openers that should land before the party acts go in the first-turn block (the entrance: `If 21 36 0 / Event / Bits / EndIf`), before its `EndIf`; the boss's wait then starts over as after any turn and each of the party gets a turn. Physical attacks should roll against Image and miss Clear "like normal hits"; fractional attacks should miss those protected from instant death, as all the game's do. A boss's own Goner is not what sketching him gives. Numbers to keep in mind: at the end of a typical run characters have 2000-4000 HP, often with several levels of an HP+% esper on the main party.

**Sketch.** Two outcomes for an enemy at `0xf4300 + enemy * 2` (rare 1 in 4, common), `data/sketches.py`. `FinalBoss.SKETCH` (an attack name) sets both; `sketch_mod` is called from `Data.write` after `data_mod`. Vanilla Sketch does the attack with the monster's level and stats, so "what does it do to him" is measured by having him use it on himself (`uc_self.py`): a special (4x Battle) is 9999 to every boss but Juggernaut; attacks of an element he absorbs heal him; fractional ones miss him; Atmorpheus's Reflect bounces Flare and Meteo; Quake hits a boss only if he does not float (Atmorpheus). `-scis` does it with the sketcher's stats instead: not measured.

**Damage numbers measured (level 71 boss, test party at the defense given).** Battle about 2900 at defense 150 and a special 9999 there; defense takes `(255 - def) / 256`, so a defense-ignoring blow of half Battle's power equals Battle against defense 127 (Juggernaut's Drill: 3300-3650). A blow's damage goes with `4 x power + vigor`, and the enemy field WC calls `vigor` is the power of his Battle (a monster's vigor is 56-63, rolled as the battle starts). HyperDrive about 3300-3600; Goner's power 220 gives about 1900 at magic defense 100; a thrown MithrilKnife 6200-6900. Making a physical attack magic took 3.05x the power for the same damage.

**Experience-based damage.** Life Mine is experience / its power byte (a real division, any divisor): 85 now. Total experience at level L is the sum of the first L - 2 entries of the table at `0x2d8220` (words, x 8): the sum of L - 1 entries is one level too high, which the measured values (1067, 3668, 8773 at / 64) settled. HP without bonuses is the base (35-60) plus the first L - 1 entries of `0x26f4a0`: about 3100 at level 45.

**Flags have limits the seed builder goes around.** `-si` takes 30 kinds of items and `-stesp` 21 espers; the playtest builder appends to `args.start_items_list` and sets `args.starting_espers_min/max` after the flags are read, and puts the list back before the menus are built (the pregame menu that lists the flags asserts on too many lines). `-oa 31.54.54.0.0` is an objective with no condition: its result (learn 54 spells) is given as the game starts. Modules write to the ROM as they are imported, so a wrapper must import `event.events` only after `Memory()` exists.

**Ways I lost time.** (1) Animation scripts for King Pug's walk before looking at the Pugs' own script, which had it. (2) Reading "13%" and "53%" as raw HP when WC stores percentages. (3) Calling 0x47 "who hit him last". (4) Not having the tooling in git when the container was reset. (5) Taking "Merton" for a slip for "Meteor": both were meant, in turn; ask or do the literal thing and say so.

### Juggernaut "never answers magic" (2026-12-01)

- The answer to magic (`FC 01 02 17`, hit by the Magic or X-Magic command) works: with a real Ice and a real Bolt from a playtest party he answered both times. The command he was last hit with is `$3D48 + his index` (attacker in `$3290`), saved at C2/35E3 for every target of every attack.
- What made it look dead was the `If(0x15, 0, 0)` beside it ("not while he charges up", copied from final Kefka's answers): bit 0 of variable 0 is set at the charge and cleared only in the turn *after* the Goner, which at 53% HP and below is 2 of every 4 turns and below 13% 2 of 3. A strong party is past the first stage quickly, so most of the fight he did not answer. Removed for his magic answer.
- **A condition copied from final Kefka's script is worth questioning for an answer that is the boss's theme.**
- To test a counter without driving menus: write the command into `$3D48 + 8` each frame (`FAKECMD=2` in `uc_image.py`) and let the party's Fights trigger it. To drive real magic, `uc_magic.py` presses a key sequence each time (a playtest seed: Down, Down, A opens Magic; five Downs reach the attack spells); it is hit and miss, and enough for a yes or no.

### An attack shown as a monster's special: the blow was never drawn (2026-12-01)

- `attack_special_animation_mod` (an attack of a boss's own shown with the blow of some enemy's special) drew **nothing** on the target for every boss that used it (Juggernaut's Drill and Crush, Grampaluma's Sweep, Eye Gouge and Throat Jab, King Pug's Cleaver, Royal Claw, Pierce): he flashed, a pause, the damage. Nobody had looked: the names and the damage were right.
- **Cause.** A special is the Fight command with `$A0` bit 0 set and the blow's index in `$B7` (C2/32EC). C1 reads that bit to choose the table the index is for: specials' blows at EC/E6E8 (8 bytes each), weapons' at EC/E400. The hook set the bit, queued the animation record (`$B4`-`$B7`) and **put `$A0` back**: the strike's flags are read after that, so the index was looked up among the weapons' and a monster has no weapon swing. Fix: leave the bit set, as a real special does.
- The blow's index for an enemy is CF/37C0 + enemy (copied to `$3C81,Y` when the battle loads). 0x1f is TunnelArmr's and Prometheus's Drill (a streak from the monster to the target), 0x0c the white burst of 44 enemies (Umaro's, Io's, Brawler's Punch...), 0x0d the Pugs' Cleaver, 0x00 the plain hit of 78.
- `$B6` for Fight is the attack halved by `ROR` at C2/29C7 (0xEE and 0xEF both give 0x77; bit 7 is the left hand), not 0xEF.
- **How it was found:** screenshots every 6 frames from the attack's resolution, and a pixel diff of the party's side against the first (`pngdiff.py`: Pillow was broken in the container, so it reads PNGs itself). A true special (`uc_special.py`: his script replaced by his special, with a chosen blow index) showed changes about 30 frames after his flash; the hooked attack showed none until the damage number.
- **A visual has to be looked at.** "Looks like X" in a README written from the data was wrong for weeks. For anything on screen: capture frames and see it, or say it was not seen.

### Balance pass from playtesters (2026-12-01)

- **Playtesters' ranking, hardest first (before this pass):** Grampaluma (his throws one-shot, the ChromeFists throw too and dodge, he heals), Negarapa (easiest if prepared, very hard to recover from if not), Uncle Ulty (seize and slow) a little above Atmorpheus, King Pug, CzarDragon (low on damage), Juggernaut (too easy until his speed, magic and counters were raised), Ultimaro (about final Kefka, and weak to fire which a party always has).
- **Condemned's count** (C2/09B4, x = the one condemned): 81 - (attacker level + rand(level)), 20 at the least, stored one more than shown in `$3B05,X`. Any attacker of level 61 or more always gives 20. In Negarapa's battle (first monster's enemy id at `$33A8 + 8`) it is 15 + rand(11) + stamina / 16 (`$3B40,X`). The routine calls C2's random function, so its place keeps a `JSL` before and after that call and all the rest is in F0.
- **A cap on how many targets a status takes** (King Pug's Grudge Ray: two stopped, the others slow): a special effect has an entry "for each strike" (C2/42E1) and one "for each target" (C2/3DCD); the first zeroes a count, the second rolls and counts. The count is script variable 3 (`$3EB3`), which his script does not use.
- A test that ORs statuses over a whole run must skip the first frames: before a battle is set up the status bytes hold leftovers (all four read "stopped").
- Enemy data: bytes 0x17, 0x18, 0x19 of the 32 are absorbed, nullified and weak elements (`absorb_elements`, `immune_elements`, `weak_elements`), byte 7 magic power (`magic`), byte 6 magic defense.

### Correction: whose stats Sketch uses (2026-12-01)

- An earlier note here says vanilla Sketch does the attack "with the monster's level and stats". **Wrong for the level.** C2/2C21 puts the *sketcher's* level in `$11AF` when there is a sketcher (`$3417`); the vigor or magic power stays the monster's. WC's `-scis` (`enable_sketch_casters_stats`, a hook at C2/2C25) also swaps in the sketcher's magic power, or vigor x 2 for a physical attack.
- So the "damage to him" numbers from `uc_self.py` (the boss casting on himself, at level 71 with his stats) rank a boss's attacks against each other, and are not what a player's Sketch does. They were taken out of the README. Attacks that do not depend on stats (King Pug's Cleaver) are the same either way.
- Hans suspected this from play; I had stated the opposite from memory of how Sketch "is known" to work. **Read the code for a mechanic before building a table on it.**

### King Pug's Grudge Ray by level (2026-12-03)

Grudge Ray's per-target special effect (0x45) no longer rolls: it ranks the living characters (`$3018,X` AND `$3A74`) by battle level (`$3B18,X`, ties to the earlier slot) and stops ranks below `min(2, living - 1)`, slows the rank equal to it, and leaves the rest. The per-strike effect and the hit-rate constant are gone; the code is all in F0 behind a 4-byte C2 stub. Test: `uc_grudge.py` with `LEVELS=40,50,45,30` and `GONE=1,2` (slots written dead before the opener); needs the plain emulator seed (`-s uc4 ... -fb kingpug`, without the playtest flags, or the boot script times out).

### Negarapa's Calmness (2026-12-03)

"Calmness" is not an attack id: it is the special of Sleep (enemy 351, special byte `0x47` = no damage + status 7, Death; graphic 21, a column of white lines). A monster's special byte (`$322D,X`, read at C2/3302): bit 6 zeroes the power and sets `$11A7` bit 0, bit 7 sets "can't be dodged", and the low six bits are a status number below 0x20, damage steps 0x20–0x2F, drain 0x30/0x31. Negarapa has her own copy in the Confusion slot: Tentacle's data, one target, power 0, flags4 |= 0x01, status byte 1 = 0x80, dodgeable at hit rate 100, miss-if-death-protected, shown through `attack_special_animation_mod` with Sleep's graphic. Verified in the emulator: kills, spares the death-protected, blow seen.

### Negarapa without a charge-up (2026-12-03)

Final Kefka's Goner blocks are: texts, `F9 01 00 00` (set "charging", bit 0 of variable 0; the 53% block also bit 1), `FA 0A` (head), `FD` (the charge turn), Goner, `FD`, …, `F9 02 00 0x` (clear). The counter blocks test `FC 15 00 00`, so counters were off from the head until the clear: in the last phase (charge / Goner / attack, cleared only after the attack) two turns of three. Negarapa's script deletes the six `F9 .. 00 ..` instructions and the `FD` after each head: text, skull and Last Rites happen in one turn and the counters are never off. `uc_image.py` got `NOATTACK=1` (the party does nothing, so her own turns are not buried under counters); in its logs `b6` 0xbb is a Demon Whip / Battle blow and text ids (140, 18) and the head (10) can be given to `SHOTAT` to capture what precedes an attack.

### Last Rites and death protection (2026-12-03)

Last Rites (Negarapa's Goner) used to carry Condemned in its attack data, which also condemned characters protected from instant death (`$3AA1,Y` bit 0x04); their count ended in a Doom that missed. Condemned now comes from a per-target special effect (0x46): skip if protected, otherwise OR `0x01 AND $331D,Y` into `$3DD5,Y` (second status byte: not-immune, to-set). The Condemned attack itself (139) already has miss-if-death-protected. Test: `uc_lastrites.py` (slots 0 and 1 protected → only 2 and 3 condemned).

### -sal and the starting party (2026-12-04)

`-sal` averaged every recruit, the starting party included (each start character is recruited in turn by `RecruitCharacter`, whose C0 routine calls the average-level routine first). With `-stlr` the second and third starting characters were pulled up to the first's level whenever theirs was lower. Fix (`bugfix/sal-starting-party`, branched from ff6wc `dev` 92c5c32, merged into `final-boss`): `field.RecruitStartingCharacter(c)` passes `c | 0x80` (`c0.STARTING_CHARACTER`), and `c0.recruit_character` skips the averaging on that bit and masks it off. Later recruits are averaged as before. The change moves C0 allocations, so the default-flag checksum for `-s fbtest` on `final-boss` is now `c42108fa02b5`. Test: `claude_reference/final_boss_playtest/uc_levels.py` (levels at game start, then after recruiting Terra by opcode). Upstream is public and can be fetched read-only: `git fetch https://github.com/ff6wc/WorldsCollide dev:refs/remotes/upstream/dev`.

### Ultimaro's poison (2026-12-04)

Ultimaro is no longer protected from Poison (`status_immunities.poison = 0`), and each U'ghaaaa is followed in his script by `FB 0C 02`: the script's misc command 0x0C takes a status off the monster itself (0x0B sets one), status number 2 = Poison. Seen in the emulator (`uc_poison.py`): poison written on him stays until the first U'ghaaaa and is gone after it.

### Ice Age freezes after its damage (2026-12-05)

Race bug: Ice Age's freeze was a per-strike special effect, run before any damage, choosing among `$A4` (those about to be hit). Characters it then killed counted towards "never all four", so all survivors could be frozen and a lone survivor always was (1 frozen guaranteed). Now the choice is made right after the strike's damage is applied: the `JSR $62EF` at **C2/3470** (end of the per-target loop of C2/343C; 16-bit A, 8-bit X/Y; statuses to set are applied later by C2/4391, so OR-ing into `$3DE9,Y` there still works) is redirected to a stub that calls it and then an F0 routine, active when `$11A9` (the attack's special effect, stored doubled) is Ice Age's. Candidates: `$3018,Y AND $3A74` with HP (`$3BF4,Y`) nonzero — `$3A74` still includes those just killed, hence the HP test. Random order (RNG inline: `INC $BE; LDX $BE; LDA $C0FD00,X`): first spared, second 85/256, third 171/256 (1/3 and 2/3; first set to 1/4 and 1/2, changed the same day), fourth always. Flag trap met on the way: `LDA m; LDX #0; BEQ` tests X, not A. Test: `uc_iceage.py HOME ROM [dead slots]` with `WAIT=n` (varies the rolls) and `KILLBY=slots` (1 HP, so Ice Age kills them): 32 runs, never all living frozen, lone survivors never frozen.

### Openers review (2026-12-06)

Rule from Hans: the party arrives from three fights, so every boss's opening move must be one of (1) cannot kill (fractional or status only), (2) weak damage, (3) lands after the party has had a turn. Kefka, CzarDragon (Fallen One), Juggernaut (Launcher), Negarapa (Condemned) are (1); Ultimaro (Ice Age), Uncle Ulty (Tsunami), Grampaluma have no opener and attack after a full wait (3). Two failed and were changed:
- **King Pug**: Grudge Ray's damage is now `current HP x level / 100`, set in its per-target effect (`$11B0`, with `$3414` zeroed so nothing modifies it, as the Cleaver's). Computed with the console's multiplier/divider (`$4202/3 -> $4216`, `$4204/5 / $4206 -> $4214` rem `$4216`): `q, r = hp divmod 100; q*level + r*level/100`. **These registers must be addressed long (`$00420x`) from battle code: the data bank is `$7E`, where `$4216` is RAM** (absolute addressing read garbage and the damage was 65534).
- **Atmorpheus**: Meteo + two Blow Fish moved out of the first-turn block into a block of its own right after it, guarded by bit 1 of his own variable 0x24 (`FC 15 24 01`, `F9 01 24 01`): once, one wait after he appears.
Also learned: `[asm.NOP()] * 8` reuses one instruction object; build such lists with a comprehension. `uc_grudge.py` takes `HP=a,b,c,d` and prints HP after the ray against the expected loss.

Grudge Ray's fraction was doubled the next day (2026-12-07): `min(HP - 1, HP x min(2 x level, 100) / 100)`. Levels above 50 are rare in real runs, so level/100 was at most about half; now a level 50 character is left with exactly 1 HP.

### README fact check (2026-12-07)

`final_boss/README.md` was checked line by line against clean builds (`-s fc1 -fb X`, default flags, so no scaling flags distort stats) with `claude_reference/final_boss_playtest/rom_dump.py` (run from the `final-boss` checkout; expects the ROMs in `../fact/<boss>.smc`; prints the enemy record, the script with attack names, and each attack's data). Programs, stats, elements and immunities all matched. Wrong or stale: W Wind listed as hitting Atmorpheus (it is fractional with miss-if-death-protected, and every boss is immune to Death, which is what sets the protection); Crush's damage (from before Juggernaut's 2x magic power: measured 6307 now); Terror's (before CzarDragon's 1.15x: measured 1306 to 1486); ChromeFists (they take the boss's immunities minus Death, and start with Haste). **Lesson: a damage figure in the README depends on the boss's stats; when a stat multiplier changes, re-measure every figure in that section.** Useful data facts: enemy record bytes 0x14-0x16 blocked statuses, 0x1B-0x1D statuses at start; status byte 4 is rage 01, frozen 02, Life 3 04, morph 08, chant 10, hidden 20, dog block 40, float 80; script `F6 kind a b` picks a 2/3, b 1/3 (kind 0 use, 1 throw). Not re-measured this pass: Ultimaro's Regen tick (240), Uncle Ulty's drain (370) and hold time, the thrown MithrilKnife (6200 to 6900), Drill (3300 to 3650), Soul Flare's "about 900 MP".

### Extended catalog and Dark Unicorn (2026-12-07)

`final_boss._EXTENDED_BOSSES`: bosses asked for by name (`-fb darkunicorn`), never `-fb random` (`NAMES` is still the random pool; `ALL_NAMES` the flag's choices). Dark Unicorn (`final_boss/dark_unicorn.py`) is a community design; its README section lists where it departs from the spec. Engine facts learned building it:
- **A script condition with a target argument retargets.** `FC 06 36 n` (own HP) or `FC 08 36 s` leaves *himself* as the target of the attacks that follow in that block, on every turn of it. This is why Kefka's script has `F1 47` after each `FD` in his HP blocks. Without it his X-Zone, Stone, Disaster and Impale hit him. Blocks conditioned only on a variable (`FC 0D`) do not retarget.
- **A monster's data statuses are permanent.** C2/2675: Mute, Berserk, Muddle, Seizure, Regen, Slow, Haste, Shell, Safe, Reflect (and Float as "dance") set in enemy data become immunities to their own removal, and block the opposite of a pair (Slow/Haste, Seizure/Regen). Removable starting statuses must be set by script (`FB 0B n` before the entrance event `F7 20`: Clear set there hides him during the descent).
- **Flags1 0x04 means the attack hits only the dead** (ChokeSmoke), not "also the dead". To raise the dead from an attack on the living, OR Zombie into `$3DD4,X` for each dead character from the per-target effect; statuses to set are processed for every entity after the strike.
- **Statuses to set bypass nothing but Death.** Writing Petrify/Zombie into `$3DD4` of an immune monster is filtered by `$331C` (bit set = vulnerable); Death is applied regardless (HP deaths need it). Runtime loss of immunity: OR bits into `$331C/D,Y`, clear `$3AA1,Y` bit 2 (instant-death protection), clear `$3C80,Y` bit 7 (can't control).
- **Damage reversal:** hook `STZ $F0 / STZ $F2` at C2/62F1 (inside C2/62EF, which both the normal and the reflected-spell paths call; 16-bit A, X = attacker): move `$33D0+8` to `$33D0,X`.
- 4x damage for an attack of its own: power = the monster's battle power, and `$BC += 6` in the per-target effect (the monster special's own steps).
- Script budget: Kefka's script is 184 bytes and about 210 more are free with default flags (less with others); Dark Unicorn's is 324. Turns with alternatives are blocks keyed on a turn variable (`FC 0D var n`, highest first), the rest ordinary `FD` lists.
- Sprite from a picture: `claude_reference/final_boss_playtest/sprite_tools/` (`png.py` reader, `convert.py PNG OUT.py PREVIEW.png px_x phase_x px_y phase_y`: samples the upscaled picture's cells, 15-colour k-means, writes PIXELS/PALETTE). The cell size came from a Fourier fit of edge positions (12.21 x 12.41 px for the 1254 px upload).
- Tests: `uc_aegis.py HOME ROM aegis|early` with `BIT=0x40` etc.

**Dark Unicorn, second pass (2026-12-07).**
- **The picture was the game's own sprite.** Esper summon sprites are in the monster graphics table after the 384 monsters (Unicorn = 407, 64x64, 4bpp, all 15 colors used). The upload was that sprite enlarged 1.6x and repainted, then 12.25x: my Fourier fit found the 102-px grid of the *repaint*, and resampling it gave a plausible but wrong sprite with holes (black taken for transparent). **Before converting a picture said to be "a recolor of X", dump X from the ROM and compare.** Now: the ROM's pixels at 2x with a palette chosen from the picture's colors; the eye (one pixel of the mane's gold) gets an index of its own, freed by drawing the horn's lightest color with a body color.
- **The battlefield shake of Kefka's charge-up is `$7E6285` = 1**, and it stays until something clears it. Found by diffing RAM before/during the charge and poking candidates.
- **Battle palettes in RAM: `$7E7C00` (shown) and `$7E7E00` (the copy fades return to)**, 16 colors x 2 bytes per palette; the first monster's is palette 8 (`$7D00`). Zeroing one color in both turns the eye black for good; the final death animation recolors anyway.
- **Bug:** `instructions[1:1] = ...` after measuring `main_end`/`death_end` cut the death block (`FC 12 / FA 0D / F5`) short, so he vanished as an ordinary monster. Symptom looked like a size threshold while bisecting (1 inserted command worked by luck). Measure positions after every insertion, and assert the death block is whole.
- **A status kill needs an attack to show the final death**: the death block is a counter, run for the target of an attack. Writing Death into `$3DD4` from the emulator with no attack in progress removes him plainly; writing it while a party member's blow is in progress (`$B6` = 191) plays the final death. Tools: `uc_aegis_end.py` (status kill during the Aegis, frames after); `uc_death.py` (ordinary kill at 1 HP, frames after) is the quick check that a new boss still gets the final death.

**DeathAegis (renamed from Doom Aegis) ends when he is healed (2026-12-07).** A block after the two last-stage blocks, `FC 0D aegis 1 / FA 13 / FC 0A 00 00 (never true) / FE`, is reached only with the aegis up and HP at 13% or more; the never-true condition after the animation sends the script on, so lowering does not cost the turn (Grampaluma's trick). The handler undoes everything. **Do not clear bit 7 of `$331C` (Death "vulnerable")**: a death-immune monster still has it set (C2/2650 moves the immunity into `$3AA1` bit 2), and clearing it would block Death from HP loss. Test: `uc_aegis_heal.py`. Playtest packs at other levels: `sed 's/-stl 45/-stl N/' flags_playtest.txt`.

### Atmorpheus's recoil and aftershock (2026-12-07)

Playtesters: he was both self-destructive and well healed; lean into self-destruction. Ravage (was Pierce) and Despoil (was Breach) set `$33D0,attacker` to the damage they deal (the attacker is at `8,S` in an F0 routine called from a C2 stub of a per-target effect: 3 for the JSL, 2 for the JSR, then P, Y, X). **Recoil can kill him and the battle still ends with the final death** (HP 0 at frame 6842, battle over at 10716; same delay as dying to his own Quake), although he is not the attack's target. Opener: Quake, then an attack of his own named Blow Fish (the Clear slot) aimed at the whole party whose *strike* effect takes out of `$A4` every character Quake harmed (no Float in `$3EF9,X` bit 7, earth neither in `$3BCC,X` absorbed nor `$3BCD,X` nullified): removing targets there shows no misses. Test: `uc_recoil.py` (`FLOAT=1`, `ATTACK=1`, `HPPCT`, `HOLD=hp`). His effect code moved from C2 to F0.

Playtest packs are named `final_boss_YYMMDDc_lvNN.zip` (c = a, b, ... through the day), extended bosses in `final_boss_extended_YYMMDDc_lvNN.zip`; levels 35, 40 and 45 by default.

**Element priority (C2/0BD3), 2026-12-07.** For an attack's elements against a target the game takes the first that applies and stops: absorbed (`$3BCC`), nullified (`$3BCD`), halved (`$3BE1`), weak (`$3BE0`). They never combine or cancel: fire-halved plus wind-weak takes half from Merton (measured on Atmorpheus: about 950 to him, about 2000 to each of the party). Atmorpheus now halves fire (`half_damage_mod`) and has 0.9x speed (65).

### Dying in his own counterattack (2026-12-07)

Atmorpheus killed by Ravage/Despoil recoil got the final death on his own turn but not when the attack was a counter: the battle ended in about 300 frames, not 3800. Cause (C2/4BF4): `$33FC` holds "has not run its counter script this batch"; `TRB $33FC / BEQ exit` skips a second run. The catch-all for a dead monster (`$3A56`, queued at C2/4C86) is therefore wasted when he dies *during* his own counter. Fix (`FinalBoss.death_in_own_counter_mod`, used by Atmorpheus): at C2/4BFA, for the final boss's enemy id, a set `$3A56` bit lets the run happen again; the game's own code then clears `$3A56` and restricts the script to FC 12. Quake as a counter was never affected (he is one of its targets, so the death is handled within that attack's own counter pass). Test: `uc_selfkill.py HOME ROM OUT quake|recoil|ravage` (`ATTACK=1` for counters; mode ravage holds him at 1500 HP and makes his Quake heal him so a counter Ravage is what kills). `$B6` shows an attack's id only at the instant it is resolved: HP must be set *before* the attack, not when `$B6` is seen.

### AtmaWeapon's charge-up, and Atmorpheus's charged Empower (2026-12-07)

What Hans remembered as AtmaWeapon's "Full Power" is not an attack: it is the charge-up in his script before Flare Star. Text 0x65 ("Vast energy focused"), Shell, Safe and Haste on himself (`FB 0B 15/16/13`), `FA 0C` (he glows white, and stays so), two turns of nothing with the glow renewed, then `FA 0B` (the glow is let go) and Flare Star; his counter tests a bit so that he does not answer while charging. Atma (381) uses the same two animations before Ultima. Both animation kinds work on a giant custom sprite.

Atmorpheus's Empower now does the same for one turn: text 0x65, Kefka's charging bit (variable 0, bit 0, which his counters already test), `FA 0C`, `FD`, then `FA 0B`, Empower, and the bit cleared. The bit is cleared only once Empower's animation has been shown (commands are carried out in order), so counters stay off through it. The list above 53% starts by clearing the bit, because his Regen can lift him out of a stage between the charge and the strike; the glow would stay in that case until his next Empower (not handled). Test: `uc_charge.py` (4 hits while charging: no answer; 4 after: 4 answers).

Hans had meant Mind Blast, not a charge-up: AtmaWeapon's Mind Blast (196; no damage, four strikes at random party members, each setting one random status of its list; special effect 0x28) is the attack right before his charge-up begins. Empower keeps the charge-up and its effects, and is shown with Mind Blast's animation: the 14-byte attack animation record (D0/7FB2 + id x 14) copied over Goner's. It plays and the scene is whole afterwards (looked at in the emulator).

### Hard mode (`-fbhm`), half-turn charge (2026-12-07)

**`-fbhm` / `--final-boss-hard-mode`** (`args/bosses.py`): requested so that "superboss" versions of the bosses can be kept when a fight is made easier. `FinalBoss.__init__` reads it into `self.hard_mode`; a boss with a hard mode branches on it in his own mods, one without ignores it. The flag is in the flag string whatever the boss, so the same seed with and without it differs. Only Atmorpheus has one: his fight as of pack `261207c` (Empower the first turn of both lower lists, not charged up, counters never off) with the later looks (text, glow, Mind Blast animation) done in one turn. In that one-turn form the text must come first: showing a text ends the `FA 0C` glow, so glow, text, release showed him unlit. Checked in the emulator: at 11% HP he uses Empower twice running (10180, then 17537 HP).

**Why the double Empower happened**: below 13% Empower heals 6666, which takes him above 13%, into the 53% list, and a list starts at its first entry: that was Empower again. Normal mode now has it as that list's third turn (Meteo / Quake / Despoil, Merton / Quake / Quartr, charge, Empower, Ravage / Despoil / Quake). Checked: after a below-13% Empower his next action was Despoil.

**Monster ATB and the half-turn charge**: a monster's gauge `$3218,X` (16 bit) counts up from 0 by `$3AC8,X` each tick and he acts at overflow; it stands at 0 while he acts and counts on from whatever it holds afterwards. The reset at C2/0977 to 0981 (top byte 1) is not on the path of a monster's ordinary turn: a hook there did nothing (glow to release stayed about 608 frames). What works is writing the gauge during his turn: `half_wait_mod(kind)` adds a script animation kind (hook at C2/642D, as King Pug's and Dark Unicorn's) that shows nothing and sets `$3219+8` to 0x80. With `FA 14` in the charge turn the gap from glow to release is 360 frames. Counters stay off through the charge (4 hits, no answers).

**Text**: the charge text is Goner's slot (140) by `goner_text_mod`, 27 characters, no extra room needed; AtmaWeapon keeps 0x65.

### The final boss hint in the Fanatics' Tower (2026-12-07)

The man on the first floor of the Fanatics' Tower (event `CC/51FF`; offer is dialog 2248, the hint 2249; the game takes 60000 then 40000 GP and refunds the first if the second fails) sells who the final boss is when the seed has `-fb`: `FanaticsTower.final_boss_hint_mod()` in `event/fanatics_tower.py` rewrites dialog 2249, and the offer (2248) to "For 100000 GP I'll tell ya a big secret!". The name is the boss's `HINT_NAME` (or `NAME`; Dark Unicorn's enemy name is cut to 10 letters) and `HINT_PRONOUN` (Negarapa is "her"). A random boss that is Kefka (`type(boss) is FinalBoss`) gets Hans's own line. Without `-fb` the dialog is the game's, so the `fbtest` checksum is unchanged. Field dialog text uses `<wait 60 frame>` (TEXT1); battle text uses `<wait 60 frames>` (TEXT3). To read a field dialog back out of a built ROM: pointers at 0xce602 (2 bytes each), relative to 0xd0000 below the index stored at 0xce600 and to 0xe0000 from it on; decode with `data.text.get_string(values, TEXT1)`.

### Atmorpheus: no aftershock when the Quake spared no one (2026-12-07)

An attack whose strike routine removes every target is still named and animated (Hans saw a Blow Fish "on all targets" for no damage after an opening Quake that hit everyone). The fix is in the script, not the engine: `spared_condition_mod()` puts a condition of his own in the unused condition 0x0a (the slot `chance_condition_mod` and `damaged_condition_mod` use for other bosses, so a boss has only one of the three): true when a living character (`$3A74`) floats or absorbs or nullifies earth. A condition failing mid-block skips to the next block in the same turn, so "Quake, then If(SPARED), Blow Fish" would let him act again; the opening move is two whole blocks instead (not opened and spared: Quake + Blow Fish; not opened: Quake). Checked: no float, Quake only; slots 0 and 2 floating, Quake on the others then Blow Fish on those two.

### Atmorpheus: a charge that a stage change interrupted (2026-12-08)

Playtest bug: "if you do enough damage during the first Empower, it will charge Empower again". The charge and Empower were two turns (`FD` between) of one HP block. A block's conditions are tested every turn, bookmark or not: taken below 13% while charging in the 53% list, the last list's block was true first and started at its first entry, another charge. (The old guard, clearing the charging bit at the top of the above-53% list, was the same problem seen from the other side.)

Now (normal mode only; hard mode has no charge): `If(charging)`: release, Empower, clear, `FE` is a block of its own above the stages. A block that runs to `FE` clears the bookmark, so a list cannot simply "go on" after it: each stage is two blocks, the continuation first. Two bits of his own variable (0x24), set by the charge: bit 2 "has charged" (the last stage's continuation, Despoil/Quasar/Flare then Meteo/Raid/Quasar, tests it: after any Empower he does not charge twice running below 13%), bit 3 "charged in the second stage" (its continuation, Ravage/Despoil/Quake). The fresh 53% block clears bit 2, the above-53% list clears both. **The continuation clears its bits at its end, not its start**: cleared at the start, the block's own condition failed on its second turn and the list restarted (seen: Despoil, then a charge instead of Meteo/Raid/Quasar).

Checked with `uc_recoil.py` (`DROP=pct` sets his HP at the glow): 45% dropped to 10% at the glow: Empower, then Ravage, list from the top. Dropped to 1%: Empower (still below 13%), Despoil, Quasar, then charge. 11%: charge, Empower, 53% list from its first entry. Hits during the charge: no counters.

### The Secret Book objective result (2026-12-08)

A second way to learn the final boss: objective result 76 "Secret Book" (`objectives/results/secret_book.py`, category Item; 75 was the last id on upstream dev `92c5c32`, `final-boss` and this branch). Rare items are event bits 0x1d0 + index, in the Rare menu's order; names at 0xefba0 (20 x 13 bytes, padded 0xff, TEXT2), description pointers at 0xefb60 relative to 0xefcb0. Item 9 "Books" (a locked chest on Mt. Zozo in the game; never given here) is renamed and its description rewritten in place: 49 bytes of room, and "Atop Kefka's Tower waits…<line>Kefka! Whad'ya expect?" is exactly 49 with its end byte (an assert guards it; a longer boss name than 22 letters would need the text moved). The text is written when the result's code is written, not when the result object is made: `import objectives` builds the objectives before the ROM data, and the final boss is chosen later. `NOT_RANDOM` in `constants/objectives/results.py` keeps it out of random results, so no existing seed changes (`fbtest` checksum and a pack ROM are byte-identical). The Pendant (item 19) is in the Rare menu from the start in this randomizer. `uc_rare_menu.py HOME ROM OUTDIR BATTLETEST_DIR` opens the Rare menu and takes screenshots (dismiss the objective text, X, A, B, Right, Right, A). Test flag: `-oa 76.1.1.2.1.1` (one character recruited: complete at the start).

**Secret Book, quotes (2026-12-08, later):** the description is now a quoted line (`<dotted line>` 0xd3 is the game's opening quote glyph in TEXT2, `"` 0xc2 the closing one, as the game's own "Books" text uses them). That overflows the 49 bytes of item 9's own description for Kefka's line, so the paragraph above about writing in place and the 22-letter limit is superseded: the text is written where the descriptions of rare items 12 to 18 are (Autograph, Manicure, Opera Record, Magn.Glass, Eerie Stone, Odd Picture, Dull Picture: no event in the game sets their bits; 148 bytes), item 9's pointer is set there, and the seven unused pointers go to its end byte. The table has only one spare byte after it (0xefedf; 0xefee0 on is the allocator's), so growing it in place was not an option. Seen in the emulator for Dark Unicorn and for Kefka.

Kefka's line in the book is now "Kefka! Who did ya expect?" (Hans's wording; 26 letters with its quote, which fits the line beside the item count). The Fanatics' Tower hint keeps "Whad'ya expect me to say?".

### Enrager at 50, and playtest seeds with everyone recruited (2026-12-08)

**Hit rate**: an attack's accuracy byte (offset 8 of its 14 bytes at 0x46ac0) is a percentage before magic block: chance = rate x (256 - 2 x MBlock) / 256, i.e. rate% x (1 - MBlock/128), rolled per target. Ultimaro's Enrager went from 75 to 50 after playtests (it hit too often). Gear that raises MBlock: +50 Illumina, Force Shld; +40 Aegis Shld, Paladin Shld; +30 Ragnarok, Magus Rod, TortoiseShld, Force Armor; +20 Enhancer, Genji Shld; +10 ThiefKnife, Man Eater, the three elemental shields, Bard's Hat, Mystery Veil, Cat Hood, Mirage Vest, Tao Robe, Minerva, Snow Muffler, White Cape, Zephyr Cape (item data 0x185000, 30 bytes each, byte 0x1a high nibble: 1 to 5 are +10 to +50). Base MBlock by character (0x2d7ca0, 22 bytes each, byte 14; scaled by `-csrp`): Gau 18, Mog 12, Celes/Shadow/Relm 9, Terra/Strago 7, Gogo 6, Umaro 5, Sabin 4, Locke 2, Cyan/Edgar/Setzer 1.

**Playtest seeds recruit everyone** (Hans's request; outside any flag string): `uc_playtest_seed.py` wraps `Start.start_party_mod` so the start script, after the flags' party, runs `RecruitCharacter(c)` for every other character. That is the real recruit opcode, not flipped bits, so with `-sal` they arrive at the party's average level with their spells. Checked with `uc_roster.py HOME ROM BATTLETEST_DIR SHOT`: recruited word `$1EDC` = 0x3fff, levels all 45. Their own events still offer them again: nobody plays these seeds through.

### Dark Unicorn: the designer's playtest notes, and the "hard to hit" report (2026-12-08)

Plan under discussion with Hans (not implemented when this was written; see `final_boss/README.md` for what is in). Facts gathered for it:

- **Reflectable among its attacks** (flags2 0x02 clear): Ice 3, Doom, Mute, and the spell Muddle. Everything else it casts goes through Reflect (L.3 Muddle, L.5 Doom, Roulette, Stone, X-Zone, Quartr, Meteor, Meteo, Dischord, R.Polarity, Rippler, Delta Hit, ChokeSmoke, Disaster, Quasar, Ultima, Lifeshaver).
- **Reflect from an attack wears off on the game's timer** (vanilla; Hans: leave it, and have the script cast reflectable spells on itself only while it has Reflect).
- **It never gets Image from its own script**: starting statuses are Clear, Seizure, Slow, Reflect; Dk.Marvels sets Clear, Regen, Haste, Shell, Safe, Reflect, Float. Image only by Rippler from a character who has it.
- **Evade**: final Kefka's evade is 45, MBlock 0. With `-fe` a blow's chance is hit rate x (256 - 2 x 45) / 256: 97% for hit-rate-150 weapons (most swords, spears, katanas), 87% for rods and brushes (135), 100% for 180 and up. Without `-fe` the game uses MBlock (0) for blows: never dodged. `du_evade.py` with `EVADE=255` dealt no damage and with 45 and 0 dealt the same: evade is applied and 45 is nearly nothing.
- **Trap in the harness**: when the test battle ends every entity's status bytes read 0xff, which looks like "Clear + Image" on him and "blind" on the party. The uc4 test party is level 3 with about 70 HP: raise max HP in RAM (as `uc_recoil.py` does) or the fight is over in 3000 frames.
- The aegis is raised on its turn, so queued attacks can kill it first. Hans: that is fine (overkill is a legitimate win); no HP floor.

**Ultimaro**: his last Train (above 53%, turn 5) is a Battle.

### Dark Unicorn, third pass: the designer's playtest (2026-12-08)

Implemented from the plan above. What is in is in `final_boss/README.md`; what was learned:

- **Where the script reader queues an attack: C2/1B2C** (`LDA $FC / STA $B8`, 4 bytes: a `JSL` fits). `$FC` is the target word a condition left (`$FE` the default it is reset to when a condition fails); `$B8` the attack's targets. X = the caster (8 bit), A is 16 bit, and the word just pushed is command (low, `4,S` from inside the `JSL`) and attack (high, `5,S`). Plain attacks and `F0` random choices both come through here, in his turns and his counters. `casting_mod()` uses it to retarget by attack: this costs no script bytes, where doing the same with conditions would have needed a block per case (the script space could not hold it).
- **To queue nothing from there**: pull the 3 return bytes and the pushed word, `JML $C21AB4` (where the reader goes on after an attack; it sets its own flags). **Do not substitute attack 0xFE**: "Nothing" in a script is skipped by the reader (C2/1A8A compares with 0xFE) and never queued; queued, attack 254 is a real one that healed him about 90.
- **Spell to command** (C2/1DBF, tables C2/1DD8 and C2/1DE3): below 0x36 Magic (02), 0x8B and up Lore (0C), 0xEE and 0xEF Fight (00), 0xF0 and up 02.
- **Script target codes** (C2/1F25): below 0x30 is a character by *actor* id, 0x30 to 0x35 a monster slot, 0x36 and up a table. There is no "character slot n".
- **A condition's handler** gets the condition in `$3A2D`, arguments in `$3A2E` and `$3A2F`, returns carry set for true, and may leave targets in `$FC` (FC 08 keeps those with the status, alive ones only for statuses 0x10 and up, then picks one at random with C2/522A).
- **An attack aimed at several targets by its caster still hits one** unless the attack's own data says all: setting `$B8` to every character did not spread Stone (0x63). Stone on the whole party needs an attack of its own, and there is no slot: only Goner, Revenger and HyperDrive are in final Kefka's script alone (Train is also tier 3's "Sleep"), and it uses those and both unused ones. Left on one character; said so in the README.
- **A muddled monster does not read its script**: it does one of the 4 attacks of its enemy in the game's table at CF/3D00 (the randomizer's Control uses a copy of that table elsewhere; muddle still reads the original). Final Kefka's are Battle and Special, which is why the designer saw Impale. Now four Delta Hits.
- **Monster data statuses**: C2/2DC1 puts data byte 0x1B in the statuses to set and ORs bytes 0x1C and 0x1D into `$3C6C`, the ones that cannot be taken off. So **byte 1 statuses (Clear among them) are not permanent** when in a monster's data, and a monster Clear in its data is hidden from the moment it loads, as Intangir is. That fixed "comes down visible, then disappears" (seen in the harness from the first frame; the real four-tier descent was not run).
- **Reflect and death protection**: a reflectable spell he casts on himself with Reflect goes to one of the party even if they have Reflect (Ice 3, Mute, Muddle: seen). **Doom does not**: on a death-protected caster it misses before Reflect is asked. The earlier README claim that he bounced Doom off himself was wrong; Doom is now always cast at the party.
- His own spell sent back by the party's Reflect triggers his "hit by magic" counter.
- **Recoloring a spell** for one use is not possible without a slot: `attack_colors_mod` changes the animation record of the attack id, so Dispel is dark red for the party too in his seeds.
- Division by 3 in the damage hook uses the console's divider by long addresses (`$004204`, `$004206`, 8 NOPs, `$004214`), as King Pug's code does.
- Tools: `du_test.py` (the fight logged with statuses by name; env to set his HP, kill a character, haste one, muddle him, force or strip Reflect and Clear, screenshots) and `du_debug_seed.py` (a seed whose first turn casts the reflectable spells in a row).

Later the same day Hans had the dark red Dispel taken out (he does not want the party's Dispel recolored): the Aegis is marked by the black eye and the shaking only, and its Reflect is removed by `FB 0C`. On Stone: no enemy of the game casts it on the whole party (four use it in a random choice with no target named, Ultros with "random character"); the party-wide Stone people remember is Strago's Lore, which a player can spread.

### Dark Unicorn: the Aegis as a counter (2026-12-09)

The designer still saw it die from 5000 to 7000 hits before the Aegis. The same raise block (`below(18%)`, set the AEGIS variable, the two texts, `FA 12`, statuses) is now also in its "when hit" section, after the block for "Aegis up: nothing". A counter is carried out right after the hit and before the party's next queued action: in the emulator the hit landed at frame 2620 and the first text showed at 2708. The variable is set by the script as the block is read (`F8`), not only by the animation when it is carried out, so the turn block and the counter block cannot both raise it. The turn block stays for damage that is not a hit (poison, sap). An action that takes it from above 18% to 0 still kills it: Hans wants overkill to stay a win. Threshold 18% (Hans; the designer and he discussed 25%). Impale 1.5x and zombie 85/256, Frenzy 2.5x (`IMPALE_STEPS`, `FRENZY_STEPS`: half steps of `$BC`); Frenzy still misses Clear (Hans).

### Star Eater (2026-12-09, branch `final-boss`)

Second boss of the extended catalog, from a community design after FlameEater: `final_boss/star_eater.py`, `graphics/star_eater.py`. What is in is in the README; what was learned building it:

**FlameEater's own script** (enemy 278, formation 449): hidden Bombs, Grenades and Balloons in his formation; `F5 01 00 mask` brings a group in when he is the only monster left (`FC 13 01 01`), the group chosen by a counter (variable 3) that a timer raises (`FC 0B`); Safe and Rflect when the counter is high; `FC 12 00 00 ; F5 0C 01 FF` kills them all when he dies.

**Script conditions, corrected** (the table at C2/1D55 is indexed by the condition, two bytes each):
- `FC 0B n`: the monster's timer (`$3DC0,Y`, 16 bit) / 2 is at least n. The timer counts about 1.7 a second (8.5 per 300 frames), so n = 30 is about 35 seconds. `FB 00 00` resets it.
- `FC 0C var n`: variable below n. `FC 0D var n`: at least n. `FC 14 var bit` / `FC 15 var bit`: bit set / clear. Variables below 0x24 are the battle's (`$3EB0 + n`: every monster reads them: the Spirits read Star Eater's "last stage" bit), from 0x24 the monster's own (`$3DAC,Y`).
- `FC 13 0 n`: n or more characters alive (`$3A76`). `FC 13 1 n`: n or fewer monsters alive (`$3A77`).
- `FC 12 mask`: the monsters of the mask are dead (0: the caster).
- `FC 01 a b` / `FC 02 a b` / `FC 03 a b`: last hit by command / spell / item a or b (`$3D48,Y`, `$3D49,Y`...), and only if the attacker is recorded (`$3290,Y`, `$3291,Y`: not negative). They leave the attacker as the target. Faking these in RAM does not survive a real hit, which rewrites them: the answers to Ultima, Meteor and Flare are **not tested in the emulator**.
- `FC 06 target n` is a percentage of the target's most HP in this randomizer for every enemy (`hp_check_command_mod`), not n x 128.

**`F5 anim type mask`** (bring monsters in): handled at C2/1B57, which reads the mask from `$3A2F` (0: the caster). `call_mod()` hooks there: when Star Eater asks for all four Spirits, the mask becomes as many as the wave's number of those not in the battle (`$3A75`: monsters alive, a bit each). One script block for all the waves, where conditions would have needed a block per case.

**A formation's positions are nibbles**: 0 to 15, in steps of 8 pixels. (19, 5) wrote bytes above 255 into the formation and the ROM could not be saved; `/tmp`-style check: find the bad bytes in `rom.data` before `write`.

**Order of the mods**: `battle_mod` runs before `data_mod` (the battle package is imported first). An attack whose animation is copied in `data_mod` (`new_attack_mod`) and recolored in `battle_mod` loses the recolor: Star Eater copies its animation records in `battle_mod` (`Space.rom.set_bytes`, not `Reserve`: `attack_colors_mod` reserves the palette bytes inside the record) and calls `new_attack_mod(animation = False)`.

**Animation palettes**: 8 are free (`FREE_PALETTES`), and the blank laughing head takes one. Flare Star has 3 layers with 3 palettes, Star Prism 2 layers with one, BabaBreath 2, Demi 1: `_attack_colors` shares one new palette between layers that had the same, which makes it fit exactly. Demi's spheres are black: a recolor that keeps brightness leaves them black, so "cream" lifts the dark colors.

**Battle text**: a longer text for Goner's line needs `goner_text_mod(room = True)`; the failure is `DataList write(): Not enough space (-3 bytes)`, which looks like the scripts' but is the texts'.

**A tool's attack from a monster**: attacks 0x7D to 0x81 go through the Tools command (C2/1DBF), which does not do them for a monster. `command_attacks_mod({value: (0x0C, attack)})` casts attack 126 ("Flash?") as a monster's own. Tools' attacks have "abort on characters" (flags1 0x80): the hook at C2/2905 (`flash_mod`, as mirror cast's) exempts Star Eater. Then it blinds and damages the whole party.

**Sprites from pictures**: `sprite_tools/convert2.py SRC OUT_PY OUT_PNG CELLS black|white COLORS` (cell medians, background flood filled from the edges, k-means to 15 colors). The Star Eater picture was 64 cells wide with 46x50 of art; the Spirit 32 cells, 32x32. Helpers with a sprite of their own: `helper_sprite_mod` (small mold 27 is a full 4x4; graphics under pointer 0x7FFE, which the graphics loader is taught as it is 0x7FFF). Layout: boss 12x14 tiles at 2x, Spirits 4x4 each in a column at the right of the 16x16 (`helper_rectangles`).

**Pearl Wind from a Spirit heals every monster** by the Spirit's HP: 4500 to Star Eater, 1 turn in 12 per Spirit. In tests this alone kept moving him between stages.

**Battle pace**: with five monsters acting, his turns were about 30 seconds apart in the emulator (the gauges wait while an attack is shown).

**Not tested**: the three spell answers; Sketch and Control on a Spirit; his death with Spirits alive (the party's cursor starts on a Spirit, and the test party could not be aimed); Starburst sent back by Reflect, and that it takes statuses off.
Tool: `se_test.py` (as `du_test.py`, with the helpers' HP and state, `MKILL`, `MHP`, `TIMER`, `FAKESPELL`).

### Star Eater: dim background, death without Spirits (2026-12-09, later)

- **The battle's palettes**: `$7E7C00` (shown) and `$7E7E00` (what fades go back to), 16 rows of 16 colors. In the final battle row 5 is the background, row 8 the first monster, row 9 the helpers; rows 0 to 4 are the menus and text. Halving row 5 in both dims the background for the rest of the battle (it lasted through Supernova and Ultima). `dim_mod()` does it from a script animation kind of its own (0x15, the C2/642D hook). `se_dim.py` dumps the rows and tries a halving.
- **The formation's graphics are a buffer at `$7E:AE3F`**: 16x16 tiles, 32 bytes each, in the mold's layout. The final death crumbles it and shows all of it on a background layer placed where the boss is. Helpers whose tiles are beside the boss's (Star Eater's column at the right) were therefore drawn at the boss's right during his death, whether in the battle or not, and crumbled with his rows: the "absent Spirits disintegrating" Hans saw. `_helpers_death_mod(..., emptied)` zeroes their tiles in the buffer as the death starts. Living Spirits then simply vanish. For them to crumble in place their screen positions would have to be the boss's position plus their tile position (a column at his right, touching): offered to Hans, not done.
- A monster's death can be forced in a test by setting its death bit (`$3EE4 + index |= 0x80`) and HP 0: its script's death block then runs (`BKILL`, `MKILL` in `se_test.py`).
- **A counter script runs for the hit that kills**: the Spirit's "hit below 78%: Imploder" fired at 0 HP. `FC 12 00 00 / FE` first in its counters stops that.
- The party's cursor starts on a helper, not the boss, when helpers are in the formation: an unaimed test party attacks a Spirit.

### Star Eater, first playtest feedback (2026-12-09, later still)

- **Starburst** on one character (target byte 0x41); it was written for the whole party by my reading of the design.
- **A monster's "vigor" in this codebase is the power of its Battle** (data byte 1). The design's "Str 10" as that gave 130 damage through good armor; 80 (final Kefka's) gives about 3.7 times that.
- **Formation as FlameEater's**: Star Eater at 1x (`scale = (1, 1)`, `lower = 40` in a 6x12 tile rectangle) with the Spirits' 4x4 tile blocks at (row, column) (0, 7), (4, 11), (8, 11), (12, 7), and each Spirit on the screen at the boss's position plus its block's. The final death draws the whole tile area at the boss's position, so sprites and that picture now agree: living Spirits crumble where they stand. `_helpers_death_mod` empties only the blocks of helpers whose bit in `$3A75` is clear. This replaces the "blank them all" of the note above.
- **The Spirits' weights are as designed** (1/2, 1/4, 1/6, 1/12): the playtester thought them equal. Counted over 332 Spirit actions with `se_debug_seed.py` (Star Eater does nothing): Battle 43%, Scar Beam 23%, Pearl 20%, Pearl Wind 14%, by damage seen, which misses the Battles and Pearls that missed. Counting by the attack shown (`$B6`) undercounts repeats: the logger prints only changes.

### Christmas patch: Phunbaba and Madam costumes from pictures (2026-12, branch `christmas_boss_special`)

Hans supplied two pictures (upscaled pixel art); `build_costumes.py` reads them back and adds two entries to `data["costumes"]`.

- **Reading a picture back**: find the pitch first. Phunbaba's is 4.5 picture pixels per sprite pixel (80x80, the game's size); Madam's is 19.35 with phase (8, 15.25), giving 50x67. Colors are brought to 15 by k-means (`in_colors`).
- **Phunbaba** (enemies 362-365) keeps the game's large mold 1: only 7 stray pixels fell outside it. A new large mold is not an option, large molds 34 and up are in use (espers). Steroidite (enemy 22) shares his graphics but not his palette (0x251), and only the Phunbabas get the new graphics pointer, so Steroidite is untouched.
- **Madam** (106), Dahling (9), Barb-e (190), L.80 Magic (355) are one 48x56 sprite with three palettes (0xbe, 0x10, 0x151); all three are overwritten with hers (`"every_palette"`), so the four look alike. First attempt read Hans's 50x67 picture back and squeezed it to 64 rows: Hans found it janky. Second attempt (kept): the game's sprite edited by hand in `madam()`. Palette slots: 9/10/11/13 the dress's purples (now greens), 12/14/15 the flame (now yellow, dark red, red), 8 a brown one step from 7 (merged into 7; now the fur's cool grey, since the sprite's white is also the skin highlight). Wand is row 9 with her hand at columns 36-39. No raise. Lesson: for a costume, edit the game's sprite and reuse its palette slots; a redrawn picture at a slightly different size never sits right.
- New costume fields in the json: `"specs"` (one per enemy, where the enemies' data differ, checked by the patcher) and `"every_palette"`.
- Checked in the emulator on a patched rolled rom: formations 420 (Phunbaba), 205, 288, 317, 480 (the four Madam enemies), 430 (Steroidite, unchanged). `formation_shot.py HOME ROM OUT.png FORMATION` in the playtest tools takes such a shot.
- The session's system Pillow was broken: `python3 -m pip install --target DIR pillow numpy` and `PYTHONPATH=DIR`.

### Star Eater: FC 02 (hit by spell) is sticky, and a helper's counter can replace it (2026-12)

Playtest report: after one Flare he answered Flare to every hit; and an Ultima that left Spirits hurt got no Ultima back. Both come from C2/35E3, which records for each target of each attack the command (`$3D48,Y`, always) but the spell (`$3D49,Y`) and its attacker (`$3291,Y`) **only when the attack has a spell number** (`$3410` not FF).

- **Sticky**: a Fight, tool or skill leaves the last spell and caster in place, and any hit runs the counter script, so `FC 02 spell` stays true until another spell lands. This is the vanilla engine; any script using FC 02 has it.
- **Replaced**: counter records run from the highest monster index down (loop at C2/4C5D), each to completion. A Spirit's Imploder (a spell, cast on Star Eater as a counter) lands before Star Eater's own counter script is read, and overwrites `$3D49`.
- **First fix, taken out**: a hook over C2/35F3-3600 (no spell → forget the last one; a monster's counter on a monster not recorded), then scoped to Star Eater as the target by enemy id (`$33A8,Y`). It worked, but Hans: do not change the battle program for a boss when the script can do it, even at the cost of a behaviour (weapon procs are no longer answered).
- **Final fix, script only**:
  - Answers are `FC 01 02 17` (hit by the Magic or X-Magic command) and then `FC 02 spell`. `$3D48` is rewritten on every hit, so a Fight after a Flare fails the first condition. Ragnarok's Flare comes with command 00 and is not answered. Both conditions leave the caster as the target, so no `F1` is needed.
  - The Spirits' counter script starts `FC 01 02 17, FC 02 ultima meteor, F8 var=1, FC 02 meteor meteor, F8 var=2, FC 12 (dead), FE`: statements between conditions are carried out as they are read, so one block records which spell without a never-true condition per case (23 bytes where two blocks were 34). Star Eater's counter starts with `FC 0D var 2 → var=0, F1 43, Meteor` and the same for 1 and Ultima.
  - Hans: Ultima and Meteor always target the whole party (their animation says so, and the player cannot aim them at one), so every answer with them has `F1 43`; only Flare goes to the caster. A real Flare cast was tested: answered at the caster.
  - That deferred answer is on all the party (`F1 43`). `F1 44` (one character at random) with Ultima played the animation and damaged nobody; with Meteor it hit one. Not looked into.
  - Script room: 56 bytes were free with default flags before this; the first draft (two flag bits, a clearing block each turn) needed 91. The final one builds with default, heavy and testing flags, margin not measured.
- **Testing real casts** (`se_counter.py`): the emulator party knows no magic. Each frame write Magic (02) into command slot 3 (`$202E + c*12 + 6`) and fill the menu spell list (`$208E + c*0x13C`, 4 bytes an entry from the second: spell, 0, aiming byte, MP cost) with one spell; keys DOWN, DOWN, A, A, A, A cast it. `HELPERHP=3000` keeps Spirits under their Imploder threshold; `FAKEONCE=frame` sets "last hit with SPELL, by Magic, by the first character" once, for the sticky case; `KILLHELPERS=frame` so Fights land on him. The keys get stuck in a list after two or three casts (the battle then waits): enough for one answer. Adding B presses stopped the party acting at all.
- **The log is ahead of the screen**: damage and the "shown" attack change when an action is resolved, some 300 frames before its animation plays. Screenshots at a logged frame show the action before.

### Starting the final battle at its third tier (playtest seeds, 2026-12)

Testers wanted to reach the final boss as in the real thing: weakened by tier 3 (Girl and Sleep), with replacements from the order. The playtest seeds have a second airship NPC for it (`uc_playtest_seed.py`).

- **The tiers are chained by the battle program, not by scripts.** `$3EE0` = 0 means "in the four tiers"; it is zeroed only when a battle starts with formation 0x1D7 (C2/2428: `LDA $11E0 / CMP #$01D7 / SEP #$30 / BNE / STZ $3EE0`). When a tier's monsters are dead, C2/4A76 looks the formation up in a table (0x1D7 → 0x200 → 0x201 → 0x202), sets `$3EE1` (the scroll) and restarts the battle. Starting a battle at 0x201 without that flag ends as an ordinary win. The seeds hook the check to accept 0x201 as well (the only engine change, test seeds only).
- **The party comes from the order** (`$0205`, 12 roster slots, FF = none) for every battle slot whose character is not set: at the first battle of the tiers that is all four, so the first four of the order fight; at a transition the dead, petrified and zombied are taken out (C2/4A22) and filled from the rest. Used entries are set to FF.
- **The order screen** (event command `9D`, menu C3/A9F8) lists actors with `$1850,X` bit 6 (has an object) and a party number, twelve at the most; it auto-fills what the player did not choose (Start, or "End"). On the airship only the party qualifies, so the NPC's script gives up to eight others an object (`3D`) and party 2 or 3 (`3F`), and takes both away after the battle (`3F c 0`, `3E`): their bytes are 00 before and after. Counting to eight in an event script: one event bit per place, set by a shared subroutine (a block per character was 2.5 KB and did not fit in bank CC).
- **After `9D` the map stays faded out** through the battle: fade in (`96`) at the end of the script.
- Checked in the emulator (`t3_test.py`): the screen with twelve names; an order with two picked first; tier 3 with that party; two killed as the tier ends → scroll up, Star Eater, the next two of the order in their places; a wipe in tier 3 and a win over the boss both return to the deck with the party bytes as before.
- **What is drawn asks the formation too** (C1/1333: `LDX $11E0 / CPX #$01D7`): for the first tier it sets `$6282` = 1 and `$E9E6` = 0 (no monster sprite shown: the statue is the background), and clears `$201E` (nothing can be aimed at until the opening has played). Without it, a start at tier 3 showed parts of the tier monsters' shared beast sprite on the statue, and a square of garbage where the boss's sprite would be, before the boss came down. The seeds' second hook does the first two for 0x201 and NOT the `$201E` part (with it the party could not attack). In the real fight these stay 01/00 through all tiers.
- **The tiers' music is one song (0x3B), not one per tier**: the first tier's formation starts it and it goes through its three movements by itself; the game sends nothing to the sound program between tiers (checked by logging `$1300`-`$1302` through a real run: only `81 80` as tier 3 ends and song 0x52 as the last tier scrolls in). The other tiers' formations keep the current song, so the NPC's script starts 0x3B before the battle and the airship's (0x35) after. A start at tier 3 therefore hears the first movement, as nothing can start the song at its third. `tiers_music.py` is the logger.
- Killing a tier's monsters by writing HP 0 and the dead bit skips the hand-over (it ends as a win): set HP to 1 and let the party hit them.

### Uncle Ulty: Train out of his script, and the water attacks (2026-12-14)

Hans is taking Train out of the bosses' scripts as off-theme. Uncle Ulty has none left:

- At 53% HP and below, turn 4: `Water Edge / Tentacle / Imp Sonata` (was Train first).
- Above 53%: `Fire 3 / El Nino / Tentacle` and `Ice 3 / Water Edge / Tentacle` (were Train second; a thrown Trident was tried there, see below). Aqua Rake and Flash Rain were there first; Hans replaced them once the split damage was pointed out (Flash Rain "too weak for a final boss").
- **A thrown item in a script** is `F6 01 a b` (`RandomItem(1, item, item)`; 00 uses the item). It is a command, so it cannot be one of the three of an `F0` choice. The turn became three blocks above the default one (`FC 0D var 1` + chance 85 → throw; + chance 128 → Ice 3; else Tentacle, each setting var = 2), the two turns after it a block on var ≥ 2 that ends with var = 0, and the default block (turns 1 to 4) ends with var = 1. Variable 2. About 45 script bytes; builds with default, testing and heavy flags.
- **A monster's throw does 9999.** Throw damage grows with the square of the thrower's level and ignores defense: at boss levels any weapon is a kill on one character. Seen in the emulator (forced by setting the chance byte to FF in a copy of the rom). The playtesters turned it down ("too spicy"): taken out the same day (commit after it on `final-boss` has the blocks, if a throw is wanted elsewhere). The turn is `Ice 3 / Water Edge / Tentacle`.
- Seen in the emulator, cast from his script with the default target, on the party: Water Edge about 900 each, Aqua Rake about 650, El Nino about 1100. Flash Rain did not come up before the emulator party was wiped.

**Water-elemental attacks (vanilla data), and what power means.** An attack's flags byte 1 (record byte 2; attacks are 14 bytes at `0x46ac0`: targets, elements, flags 1-3, MP, power, flags 4, hit rate, special effect, 4 status bytes) has 0x40 "damage is not split": without it, damage is halved when the attack has more than one target. Compare powers only after that.

| Attack (id) | Elements | Power | Split | On a party |
|---|---|---|---|---|
| El Nino (111) | water | 61 | no | 61 |
| CleanSweep (141) | water | 50 | no | 50 |
| Water Edge (82) | water | 100 | yes | ~50 |
| Aqua Rake (142) | water, wind | 71 | yes | ~35 |
| Flash Rain (190) | water, ice | 60 | yes | ~30 |
| Sea Song / Bismark (61) | water | 58 | yes | ~29 |
| Acid Rain (169) | water, poison | 25 | no | 25, and Seizure |

Trident (item 30, power 93) is the only water weapon. **A weapon's elements are byte 15 of its item record** (30 bytes at `0x185000`; byte 20 power, 21 hit rate), not byte 4: the first scan read byte 4 and found nothing, and Hans caught it. Check a known case (Trident, Flame Sabre) before trusting a scan of item data.

### Negarapa: Last Rites restarted the Condemned counts (2026-12-14)

Playtest report: Last Rites refreshed a low Condemned count to a higher one. The game starts the count whenever Condemned is in an attack's "status to set" for a target (`$3DD5,Y`; side effect C2/463F sets bit 5 of `$3204`, and C2/09B4 then writes the count to `$3B05,X`), whether or not the target has the status already. An ordinary status-only attack never gets that far on such a target (it misses when it changes no status, C2 near the calls at 8884/8987), but Last Rites does damage and sets Condemned in its own special effect, so it always got there. Fix in `last_rites_mod`: the effect passes over a target whose status byte (`$3EE5,Y`) has Condemned. Her own code only, no engine change. `ne_recount.py` shows it: before, counts (1, 7, 5, 11) became (18, 23, 23, 18) at Last Rites; after, they go on down. The README already said "anyone who is not condemned": the code did not do it.

### Juggernaut: easier on casters, the earlier fight as his hard mode (2026-12-14)

Playtesters: he was hardened against magic too far. Hans had the version as it was kept as `-fbhm` and changed the standard one:

- **Dispel is not answered at all**, not with TekBarrier either, so "Dispel, then cast" is a strategy. Dispel (44) is unreflectable (flags 2, 0x02), so it takes his Reflect off through Reflect. The block is `FC 01 02 17, FC 02 2C 2C, FE` at the top of his counters: the command first, because FC 02 alone is sticky (see Star Eater) and every hit after a Dispel would have gone unanswered.
- **With Reflect, a spell is answered with Crush 1 time in 3**: `F0 Crush Nothing Nothing` where it was Crush.
- Hard mode (`self.hard_mode`): no Dispel block, Crush every time. Its script dump is identical to the standard one's before the change.
- Emulator, real casts with Reflect kept on him: standard 10 Crush for 37 Ultima hits, hard 32 for 32; Dispel never answered, with or without Reflect, and his Reflect went off at each.
- **Harness, casting reliably**: `MAGICFIRST=1 KEYS=A` in `se_counter.py` puts Magic in the place of Fight for every character, so A alone casts, over and over (the DOWN, DOWN route landed on Item when a character's second command was disabled, and stalled after a few casts). `REFLECT=1` / `NOREFLECT=1` hold the boss's Reflect; `CLEAN=1` clears the party's statuses.
- Packs now have `juggernaut_hard` beside `atmorpheus_hard` (35 ROMs), and the smoke test builds `-fb juggernaut -fbhm` (155 cases).

### King Pug: the Weakness spell for sure, less Train (2026-12-17)

A playtester and Hans: the script implied his WallChange weakness could be read and used, but the Weakness spell was one choice of three in one turn of one list. Hans's lists (in the README): the Weakness spell alone as a turn, twice in each of the three lists (above 53%: turns 2 and 5; at 53% and below: first action of turns 2 and 4; below 13%: first action of turns 1 and 3), Train once in the lower two lists and gone from the first, "nothing" where the second list had a second Battle. Bolt's spell is Aero (143): Master Pug's W Wind is not wind-elemental.

- `WEAKNESS` (0x65, `data/enemy_script_custom_commands.py`) works alone as an attack as well as in an `F0` choice. A script dump shows it as "Wind Slash".
- The same file has `THROW` (0x64), an attack value that throws an item, usable inside an `F0`: the three-block construction made for Uncle Ulty's Trident was not needed. Look there first next time.
- Emulator (`se_counter.py` with `WEAK=04` etc., which holds `$3BE0 + 8`, his weak elements; `HOLDHP=percent`): weak to bolt → Aero twice a cycle; weak to fire at 40% HP → Ice 3 in turns 2 and 4; no weakness at 10% → Battle in turns 1 and 3.
- **Grudge Ray is no longer his opener** (the playtester: stop and slow before the party can act, no chance to get Haste 2 up). Hans chose: once, the first time his HP is at 53% or below, with the charge back so the party has a turn without counters. The block is first in his turns (above the Cleaver, which would otherwise run between the two turns and clear the block's place): `HP <= 53%, FC 15 flags 1 (not done) → set bit 0 (charging), "......", lantern, FD, Grudge Ray, clear bit 0, set bit 1, FE`. The "done" bit is set last because the block's conditions are read again for its second turn. Variable 0 bit 0 is final Kefka's own charging bit, which his when-hit blocks already ask about (`FC 15 00 00`); the WallChange answer got the same condition. Emulator (`HPFROM=frame:percent`): charge on his next turn, three hits in it unanswered, Grudge Ray, then answers again; one Grudge Ray in the fight; nothing on his first turn.

### King Pug's hard mode (2026-12-17)

Hans, after the two changes above: keep King Pug as he was before them as his `-fbhm` form. Done with `self.hard_mode` in `scripts_mod` (the old turn lists, Grudge Ray as his first turn, no charging-up condition on WallChange). The hard mode's script dump is identical to the one of the commit before the changes (`4bf04f7`). The bolt spell is Aero in both modes: it is a table outside the script, and W Wind was a mistake, not difficulty. Three bosses have a hard mode now (Atmorpheus, Juggernaut, King Pug); packs have 37 ROMs and the smoke test 156 cases.

**Ask about a hard mode before changing a boss for difficulty.** Hans wanted the earlier form kept both times this week; the second time he had to ask after the fact.

### King Pug: no float, and Polar Ward in the place of WallChange (2026-12-18)

Hans: he was still a puzzle boss. Two changes.

- **Not floating**, in both modes: `status_effects.dance = 0` (final Kefka's permanent float), as Atmorpheus and Dark Unicorn. Earth damage lands (Quake seen damaging him).
- **His own WallChange** (standard mode; hard mode keeps the game's and the any-element trigger). Weak to fire, ice, poison or pearl; he absorbs the other of the pair (fire/ice, poison/pearl: the element of his Weakness spell, so a reflected one heals him); half damage from the six others (`$3BE1`, the "half" byte a monster also has); nullifies nothing. Never the weakness he has. Bolt/wind was the third pair for an hour: Hans replaced it, few parties have wind or want to rely on it.
  - It is WallChange's own special effect (0x26, per-target table `0x23dcd`, vanilla routine C2/3989), sent to a stub that runs his routine when the target is King Pug (enemy id at `$33A8,Y`) and the game's otherwise: MagiMaster's is untouched. Random numbers outside bank C2: `INC $BE / LDX $BE / LDA $C0FD00,X` is what C2/4B5A does.
  - He casts it in his first-turn block, so he has a weakness from the start. Without that he would have none until someone cast non-elemental magic. This was my addition; told Hans.
  - **Trigger**: his own script condition in slot 0x0a (in the place of DAMAGED, which only his WallChange block used): damaged, and the hit's elements (`$3D5D,Y`, written for every target of every hit, like the command at `$3D48,Y`) include one he is weak to, or are none and the command is Magic or X-Magic. One condition in the script where the alternative was about 90 bytes of blocks.
- **Emulator**: the four states all come up; a weak-element spell and Ultima change him; a halved element (Bio, Quake), an absorbed one and plain Fights do not. Weapons (`WEAPON=id` in `se_counter.py` writes every character's right hand, `$1600 + 37n + 0x1F`, before the battle; `HITS=1` logs each hit's command and elements and each WallChange): Illumina's Pearl changes him when he is weak to pearl (2 of 3 procs seen) and not when he is weak to fire (11 procs); Ragnarok's hits and Flare procs never do (25 hits: element 0, command Fight).
- Holding his weak byte with `WEAK=` while WallChange runs gives confusing logs: use it only where the state must be forced.
- **The game's other WallChange users are as they were** (Hans asked). A scan of every script finds three: MagiMaster (enemy 358, formation 354), Number 024 (266, formation 441; not Number 128) and Master Pug (312, formation 483). No Sketch, Control or Rage has it. Fought in a standard King Pug ROM (`wallchange_others.py HOME ROM FORMATION FRAMES`): each still gets one weakness of the eight, one absorbed, the other seven nullified and nothing halved. Hans accepted WallChange as King Pug's first action.
- **It is named Polar Ward** (Hans: it is a new mechanic, so not "WallChange"). An attack of his own in the unused slot Clear (164): `new_attack_mod` copies WallChange's data and animation, so it still has special effect 0x26 and the stub that asks who the target is. Standard mode only; his hard mode casts the game's WallChange. Name and rainbow animation seen in the emulator. With Confusion (Life Mine) he now uses both free attack slots.
- **Grudge Ray stops one** (later the same day, Hans: nerf it further). Standard mode: the highest level is stopped, all the others slowed, one alone slowed. Hard mode keeps two stops, one slow, the fourth untouched (`GRUDGE_RAY_STOPS`, `GRUDGE_RAY_STOPS_HARD`; I kept hard mode as it was without being asked, and said so). Emulator (`LEVELS=40,50,45,30`, `DEAD=slots`, `HPFROM=900:50` in `se_counter.py`; read the "party stop/slow" line at the frame Goner is shown, later lines are after other things have happened): four alive → slow, stop, slow, slow; equal levels → the first stopped; one alive → slow; hard mode → slow, stop, stop, none.

### Four more extended bosses: the brief, and what there is room for (2026-12-20)

Hans pasted a playtester's design document for Kijin, Number 060, Reactor EX and CTRL / ALT / DELETE (the session cannot reach docs.google.com). It is kept verbatim in `claude_reference/final_boss_playtest/extended_bosses_spec_261220.md`, the sprites in `sprite_tools/extended_261220/`. Read the spec file, not this summary, before building one.

- **Sprites**: `number060.jpg` (130x160), `reactor_ex.png` (184x124) and `ctrl/alt/delete.png` (110x96) are the game's MagiMaster (65x80), Guardian (92x62) and Veteran (enemy 251, 55x48) recoloured and enlarged exactly 2x: take every second pixel. `kijin.png` is a soft 1254-pixel redraw of KatanaSoul (enemy 292, 56x63): recolour the game's sprite from it, do not convert it.
- **Script space is the limit.** The script area is `0xf8700`-`0xfc04f` (14672 bytes); with King Pug's 331-byte script 89 are free, so a boss has about 420 bytes with final Kefka's 184. Script pointers also reach CF/CF50-D0CF (384 bytes, free in rolled roms). The designs ask for 9- and 11-way choices and 13 to 17 turns.
- **Plan: choice tables.** The script reader chooses the command for an attack at C2/1B25 (`JSR C21DBF`), before it copies the targets (`LDA $FC / STA $B8` at C2/1B28): the hook `command_attacks_mod` already sits there. For the boss's own script (ask who is running it), attack values that he never uses (the espers, 0x36 up) can mean "one of table n": a table in bank F0 of (attack, target), repeated entries for weights, which also sets `$FC`. A 9-way choice is then one script byte. An entry of "nothing" must leave without queueing (`PLA PLA / JMP $1AB4`).
- **Attack slots**: each needs four new attacks; a final boss ROM can take Goner, Revenger, HyperDrive (where he does not use it as itself), Confusion (170) and Clear (164). Special effects with nothing: 0x45, 0x46, 0x47 only; beyond that, share one and ask which attack it is.
- **Order**: Reactor EX, Kijin, Number 060, CTRL / ALT / DELETE (three monsters and scripts: the framework has one helper enemy type).
- **Asked Hans**: whether Kijin's Dirk / Ashura / Imperial / Murasame / Ragnarok are throws (9999 each at his level); whether Death Pact really takes a character out for good; how CTRL / ALT / DELETE is named as a boss.

### Reactor EX built (2026-12-20)

`-fb reactorex`, `final_boss/reactor_ex.py`, commit on `final-boss`; in extended pack `261220a`. README has its battle program and departures.

- **`choices_mod(choices, counted)`** (`final_boss.py`): attack values from `CHOICE` (0x36) stand for lists in bank F0, `[count, (attack, target)*]`. The hook replaces `JSR $1DBF` at C2/1B25 with a stub that asks whose script it is (`$33A8,Y` = the boss's enemy id), picks evenly (`INC $BE / LDA $C0FD00,X`, modulo by subtraction), sets the targets through C2/1F25 when the entry names one, and leaves with `PLA PLA / JMP $1AB4` for "nothing". `counted = (list, variable, least, other, kept)` swaps a list for another once a script variable has reached `least`, keeping the count in `kept` and zeroing it (Core Flare / the Ultima on itself).
- **Script variables 4, 5, 6** (`$3EB4-6`) hold the damage count, the count kept for Core Flare's effect, and what is armed. The damage count is a counter block `If(DAMAGED), var += 1, never` ahead of the answers.
- **Special effects 0x45-0x47**: Core Flare's damage from a table of 7000 // (1 + n); Power Tap (two thirds of the target's MP as the damage of an Osmose copy, and three times that added to its own HP **directly**: `healed,X` did nothing, because what an MP attack heals its caster goes to MP); 0x47 is shared by Redline and Feedback and sets a bit by `$B6`.
- **Armed hits** are in the damage hook at C2/62F1, only for damage to monster slot 0 with a bit set: Redline makes it 9999; Feedback gives the attacker the same (9999 at most).
- **Haste needs Slow open**: an enemy protected from Slow is protected from Haste. Reactor EX can therefore be slowed (in the README's departures; told Hans).
- **A shake without Kefka's head**: script animation 0x0a is final Kefka's charge, with his laughing head. `shake_mod` adds two animation kinds of its own (0x15, 0x16) at C2/642D which only set and clear `$6285`. Seen: whole-background frame differences from the message until the turn after Redline.
- Emulator: opener and both messages; every list; Core Flare 7000 on an idle party; Ultima on itself after six; Feedback; Redline then a 9999 hit; Power Tap 600 → 200 MP and +1200 HP; the final death starts. With four characters attacking the count passes 6 between Core Flares nearly every time, so it is nearly always the Ultima on itself (told Hans).
- **Kijin's turn lists, as I read them**: slashes separate options and "A, then B" is one option of two attacks (so "Battle, then Battle / Battle / Shrapnel (All), then Battle / ..." is five options). To be confirmed with Hans.

### Kijin built (2026-12-20)

`-fb kijin`, `final_boss/kijin.py`, on `final-boss`; in extended pack `261220b`. README has its battle program and departures.

- **Script variables 4 and up are not the battle's own**: `$3EB4-$3EC7` are loaded from `$1DC9-$1DDC` as a battle starts (C2/2436) and saved back after it (C2/49D5). A boss that uses them must set them first (Kijin and Reactor EX do, in their openers; Reactor EX was fixed for this the same day). Variables 0 to 3 are the battle's.
- **`choices_mod` grew** (records are now three bytes: attack, target, command): `own_targets = {value: code}` (bank F0 code that leaves the targets in `$B8`, or the carry set for "no action"; the C2 stub then copies `$B8` to `$FC` without C2/1F25); a command byte (0x08 with the item as the "attack" is a throw: the stub returns a = command, b = item in place of `JMP $1DBF`); `paired = (variable, lists)` for "A, then B": the pick's number is kept and the paired list gives its entry of the same number. Both hooks (`command_attacks_mod` and this) sit at C2/1B25: a boss uses one of them.
- **Who is marked** is script variable 4 (slot index + 1; 0 nobody). It is chosen when the choice is read, not when Targeting+ is shown, so the attacks queued after it in the same turn aim at the new one. A `Spell(mark)` is at the start of every turn and of the answers: it is "no action" while the marked one lives. Variable 5 is the dead one whose most HP it gains (`healed` of monster 8, `$33EC`, written in the damage hook when Targeting+ is the attack: seen as a green number).
- **The damage hook** (C2/62F1, only when the attacker is monster 8, by the attack in `$B6`): Ianuki adds up `damage_taken` of the four characters into variables 6-7 (9999 at most); the next Shock Wave (a flag in variable 0) writes that sum as the marked one's damage, hit or miss; Faultline clears `$3AA1` bit 0x20 of who it damaged.
- **Row**: the Row command is C2/194C (`EOR #$20` on `$3AA1,X`, then `JSR $298A / JMP $3167` for its animation). Clearing the bit alone changes the reckoning, not where the sprite stands; I did not find a safe way to play the step from inside another attack. In the README's departures.
- **Script conditions**: `FC 03` is "hit by item", **`FC 04 elements 00` is "hit by an element"** (`$3D5D,Y & a`, with a recorded attacker); my first try with 03 never fired.
- **Attack data used**: Demi is "half the HP they have, not if protected from death" (flags1 0x42, flags3 0x90, power 8/16): Ianuki is that with Raid's animation, not dodged. Magnitude8/Quake's special effect 0x25 is the miss on floaters. Targeting byte 0x63 (Shrapnel's) takes whatever targets the script gives; a script target of one character keeps a 0x6b attack (Blaster) on that one.
- **Sprite**: `recolor_palette.py` cannot fit the soft redraw (it settles on black). The picture has the game sprite's framing, so resize it to 56x63 (BOX) and take the median per palette index. The blade shares indices 5 and 7 with the robe: in the blade's corner they are remapped to 14 and 15 (which the sprite gives up to 10), passed as `pixels` to `giant_sprite_mod` with `scale = (11, 10)`.
- **Tools**: `kj_test.py` (a general log harness: HP, TOPUP, BACK, FLOAT, KILL, SAFE, HISHP, PATCH=find:replace in the ROM to force a choice list, SHOTEVERY) and `sheet.py` in `$SP/battletest` (kj_test.py is copied to `claude_reference/final_boss_playtest/`).
- **Told Hans, to confirm**: the reading of the turn lists; the throws are 9999; the row step is not shown; it can be slowed; the sprite at 1.1x is small for a final boss.
- **Still to build**: Number 060 and CTRL / ALT / DELETE.

### Reactor EX and Kijin after Hans's first look; Number 060 groundwork (2026-12-20)

- **Hans's answers**: both sprites at full size like the other bosses (`giant_sprite_mod` with no `scale`; Reactor EX also `lower = 40` so its body is level with the party and the empty room is above it). Turn lists: **"A, then B / C / D, then E" is A, then one of (B, C, D), then E** (not three choices). Kijin was rebuilt that way; paired lists remain only for Ianuki's second part and for the magic answer's "Shrapnel (All, then again on the marked one)". Death Pact: yes, unrevivable for the rest of the fight. CTRL/ALT/DELETE: name it "CTRL/ALT/DEL" if that fits the Secret Book line, else "Unholy Trio". Extended pack `261220d`.
- **Not yet built: Number 060 and CTRL/ALT/DEL.** What I found for Number 060 before stopping:
  - MP cost is paid at C2/32B1: `LDA $3A4C / BEQ / SEC / LDA $3C08,X / SBC $3A4C / STZ $3A4C / BCS enough`; not enough and a monster (`CPX #$08`) makes the command 0x12. The seven bytes from the `SEC` (C2/32B6) are where to charge him twice and remember the cost for the number.
  - MP damage is applied at C2/1350 (`JSR $13A7`, then MP in `$3C08,Y`; at zero `LDA $3C95,Y / LSR` tests "dies at 0 MP", which is `enemy.die_at_zero_mp`, data byte 18 bit 0). HP damage at C2/1323 (the hook `mp_damage_mod` uses).
  - Attack data: Rasp `41 00 08 a8 ...` and Osmose have flags2 0x80 (on MP). Condemned (139) misses the death-protected (flags1 0x02); its count is Negarapa's `condemned_count_mod`.
  - Statuses to set for a target are `$3DD4,Y / $3DD5,Y / $3DE8,Y / $3DE9,Y` (`random_status_mod`, King Pug's Grudge Ray).
  - Its palette from the picture (enemy 358, MagiMaster) is in the earlier note of this date.

### Number 060 built (2026-12-20)

`-fb number060`, `final_boss/number_060.py`, on `final-boss`; in extended pack `261220e`. Hans: full size, like the others. README has its program and departures.

- **A script's variable and bit commands are queued, not done as read.** A choice (`choices_mod`) is made as the script is read, so code in a choice that writes a variable runs *before* an `F8`/bit command earlier in the same read. Number 060's start-up block zeroed "who is in the pact" after the choice had set it, when Death Pact came on its very first turn. Do not initialise in the script what a choice writes; gate its use on a flag instead. (Kijin's opener has the same shape; there a cleared mark is simply marked again on the next turn.)
- **Final Kefka's entrance block uses bits 0 and 1 of script variable 0.** Number 060's flags are bits 2 and 3.
- **Paying twice** (`cost_mod`): the seven bytes at C2/32B6 call a stub that, for monster 8 with his enemy id, keeps `$3A4C` in script variables 6-7. Not enough MP: MP 0 and death in `$3DD4,X` (the game then shows "Need MP" and he dies with the final death; seen). The second payment is taken in the damage hook (C2/62F1) when the attacker is him, and written as `damage_taken` of monster 8 when he has none, with a flag; `JSR $13A7` at both C2/1323 (HP) and C2/1350 (MP) goes through a stub that returns "nothing" for monster 8 while the flag is set, so the number is only shown. Death at 0 MP there is `$3DD4 |= 0x80` as the game's own (C2/0E32). Seen: 62 for Meteor, 100 for PhaseShift, 150 for Death Pact.
- **Stages**: script condition 0x0a (the game's unused one) is "stage at least n", worked out from HP and MP in bank F0. The stage its turns are in is script variable 5, set at each list's start; the damage hook takes 1/4 or 1/2 off `damage_taken` of monster 8 unless the attack is on MP (`$11A3` bit 7), and sets his evasion byte (`$3B5C` = 256 - 2 x evasion; read 156 for 50 and 148 for 54).
- **Death Pact**: the choice picks a living character (variable 4 = slot + 1); as it is shown the hook sets `$3C95,Y` bit 7 (undead, as a Relic Ring), and on every strike of the battle sets Seizure (`$3EE5` bit 0x40) again while they live. Roulette's animation shows its reaper over the chosen one.
- **PhaseShift** is special effect 0x45 per target, writing statuses to set (`$3DE8,Y` / `$3DE9,Y`). Slow 2's data byte 7 (0x01) had to go: with no status of its own every target showed "Miss".
- **Transience** is two attacks under one name (Revenger: Haste on itself; Clear: Condemned on the party); the 250 MP is the hook's. Condemned's count is Negarapa's `condemned_count_mod` called with his constants (15, 21, no stamina).
- **Emulator**: costs twice and the numbers; PhaseShift on a hasted and a slowed character; stage 2 and 3 (damage 20 → 10; evasion byte); Death Pact first turn and later; Transience (+250 MP, counts 21 to 26 seen); Oblivion (his MP -150 -150 -143, his HP too); death at 0 MP, at "Need MP" and by an ordinary kill, each with the final death.
- **Not done / to tell Hans**: no Quick is cast (two spells in that turn instead); stage 2 turns 4 and 7 are five casts under his reading of the lists; no blue tints; Transience's MP is not shown as numbers.
- **Still to build**: CTRL/ALT/DEL (three monsters, three scripts).

### CTRL/ALT/DEL built: all six extended bosses are in (2026-12-20)

`-fb ctrlaltdel`, `final_boss/ctrl_alt_del.py`, on `final-boss`; extended pack `261220f` (Dark Unicorn, Star Eater, Reactor EX, Kijin, Number 060, CTRL/ALT/DEL). Hans: Number 060's five-cast turns are as intended; the red one at the top in the middle, blue bottom left, gold bottom right; name "CTRL/ALT/DEL" for the book and hint (`HINT_NAME`, `HINT_PRONOUN = "them"`; both fonts have "/").

- **Three monsters**: CTRL is final Kefka's enemy; ALT and DELETE are helper enemies 382 and 380 (`SECOND_HELPER_ENEMY`: blank name, in no formation), made from Kefka's stats with `helper_enemy_mod(..., enemy)`, looking like Veteran through `helper_palette_mod(source, palette, enemy)`. In the battle from its start: `formation.enemy_slots |= HELPERS`. Tiles 8x6 each (boss at (0,0), helpers at (0,8) and (6,4)); **screen positions need not mirror the tiles** here, since no helper lives when the final death crumbles them.
- **The revive** is in the dead one's own script, as the last thing it does: `If(DEAD self)`, a choice that is "no action" but sets its bit in script variable 1 when another of the three lives, `If(BIT_SET)`, `ChangeEnemies(1, 0x00, its mask)` (**back with all its HP**), then Regenerate on itself, whose strike (damage hook) lowers its HP to the others' average. Tried and wrong: writing its HP while it is still dead (the game zeroes a dead entity's HP again), and `ChangeEnemies(..., 0x02, ...)` with HP set before (it comes back at 0 and dies again). CTRL's final-death block follows its revive block, so it runs only when nobody else lives; counters run from the highest monster down, so CTRL's is last.
- **Do not use `$F8` as scratch in a choice's code**: the script reader needs it (the revive stopped working). `$EE`/`$EF` are fine (`$EF` is the entry's command, which the wrapper saves).
- **Wait to act**: `$3219,X` counts up to 255 and then 0 = ready, for monsters as for characters. OverClock writes 0xFFFF to the others' `$3218`; seen: DELETE acts right after it. Desync is Grampaluma's `sweep_wait_mod` (C2/0783) as special effect 0x45 on each of the party; seen: all four waits start again from 0 after its animation.
- **Execute**: the damage hook writes 9999 or none for each character by `most HP >> 3` against HP. Seen: 1000 and 1249 of 9999 killed, 1250 spared.
- **`half_damage_mod(elements, others = {enemy: elements})`** and **`choices_mod(..., enemies = [...])`** (the helpers' scripts use the choice values too).
- Emulator: the look and layout; each of the three dying alone, two together, all three (final death: the helpers vanish, CTRL crumbles where it stands); revived HP 26027 for CTRL (the others' average), 31000 and 22000 capped for ALT and DELETE; OverClock, Desync, Execute. Not seen: Control and Muddle lists, Life 3 on one of them, the Secret Book text in a seed with that objective.
- **Departures told to Hans**: the dead one revives itself (not a partner's answer); Desync's "two at 25%" is not done; sprites at Veteran's own size (three at twice the size do not fit the formation's sheet); half speed makes each act rarely.

### The designer's turn notation, settled (2026-12-21)

Hans asked the designer: **"A, then B / C, then D" is two choices, (A, then B) and (C, then D)**: a slash separates choices and "then" binds tighter. (Hans had first read it as A, then one of B and C, then D; that is withdrawn.) Applied to everything in the document: Kijin's turns 1, 2, 5 and 9, and Number 060's second-stage turns 2 (unchanged in effect), 4, 6 (Transience / (Rasp, then Quartr) / Slow 2 / Osmose) and 7. Reactor EX and CTRL/ALT/DEL have no such lines. In our README keep our notation (slashes between choices) and put a two-attack choice in parentheses; do not adopt his. In the code a pair is a list and its "+" list (`paired`). Extended pack `261221a`.

### The four choice bosses were broken in every playtest seed: ability scaling (2026-12-21)

Playtesters: Reactor EX, Kijin, Number 060 and CTRL/ALT/DEL "do not attack, counter or use any abilities"; blank popups, "Genji Armor", random spells. Two bugs, both mine, both invisible in my emulator builds because **I tested with plain flags and the packs are built with the playtest flags**.

- **Ability scaling owns attack values 0x36-0x50 and 0x55-0x60.** With `-ase`/`-asr`, `random_tiered_ability_mod` (`data/enemy_script_custom_commands.py`) hooks C2/1B22, just before the choice hook at C2/1B25: in any script those values are "a spell of this tier" and become one. My choice lists were under 0x36 up. They are now `choice_value(n)`: 0x67-0x87 (dances, slots, magitek attacks), less `CHOICE_AVOID` (the ones the boss uses as real attacks: CTRL/ALT/DEL's Harvester, Surge, Whump, Shock); a table in bank F0 maps value to list. Free for this: only 0x61, 0x62 and 0x67 up (0x63-0x66 are JUMP, THROW, WEAKNESS, MIRROR_CAST).
- **Build-time scaling goes through every script after the boss's is written** (`scale_abilities_mod`, after `final_boss.scripts_mod`): the helpers' scripts always, the boss's with `-sfb`. `FinalBoss.is_choice(attack, enemy)` (asked in `_scale_ability`) keeps the choice values of the boss and of `CHOICE_ENEMIES`. Attacks inside the lists are bank F0 data and are never scaled.
- **The command byte.** Since thrown items were added, the C2 stub read `$EF` (the entry's command) for every script attack of every monster; only a choice sets it. Garbage there made a plain attack another command (0x08 with ForceField's id threw item 154 at himself). Now a choice with no target is marked 0xFE in its record and the stub looks at the command only after a choice (target byte not 0).
- **How to test from now on**: the harness cannot boot a pack ROM or the full playtest flag string, but it boots `-s uc4 -sc1 terra -sc2 locke -sc3 edgar -sc4 sabin` plus the battle flags `-stl 40 -lsced 2 -hmced 2 -xgced 2 -ase 2 -msl 40 -sed -bbs -be -bnu -res -fer 0 -escr 100 -dgne -wnz -mmnu -cmd` (and `-sfb`). **Run every new boss that way too**, and with `POKE=ef:08` in `kj_test.py` (forces the stray byte). `tests/rom_smoke.py` now builds the four with `-ase`/`-asr`, two with `-sfb`.
- Seen after the fix, under those flags: each of the four uses its own lists (Reactor EX: ForceField, Feedback, Missile, Blaster, Power Tap, Net, Core Flare, WaveCannon, X-fer; Kijin; Number 060; the three of CTRL/ALT/DEL). Extended pack `261221b`.
- Not looked at: the older custom values 0x63-0x66 (Ultimaro's jump, the throws, King Pug's weakness, Atmorpheus's mirror) under `-sfb`, where build-time scaling also reads the boss's script.

### Attack values in enemy scripts: the review (2026-12-21)

Hans asked for a full review after the choice bosses broke: every part of WC that touches these values, the other bosses, what random flags can do, and what would break it again. The map, the rules and the "when this would break again" list are in `final_boss/README.md`, "Technical notes" at the end: keep that current, this is the history. Commits on `final-boss`; packs `261221c` (roster and extended).

**What reads a script's attack value** (all of it): `EnemyScripts.mod` (per-enemy changes, before the boss's script); `final_boss.scripts_mod`; then `EnemyScriptAbilities.scale_abilities_mod` (build-time scaling: every `Spell`/`RandomAttack`, attacks in `SPELL_CATEGORY` become tier values; after the boss's script; skips final-battle enemies unless `-sfb`); in battle C2/1B22 (`random_tiered_ability_mod`: 0x36-0x50 and 0x55-0x60 become a spell of the tier, any script), C2/1B25 (jump / command attacks / choices), C2/1DBF. Sketch, Control and Rage tables are not randomized. No other flag rewrites scripts generically.

**Found and fixed, beyond the two bugs of the note above**
- **The older bosses' values were not scoped.** `jump_attack_mod` and `command_attacks_mod` applied to every monster of the seed. The game's own scripts use Wind Slash (0x65 = `WEAKNESS`) in 4 scripts and Sun Bath (0x66 = `MIRROR_CAST`) in 2, Harvester (0x68 = Star Eater's Flash) in 1: in a King Pug seed those monsters cast his weakness attack, in a Juggernaut seed they mirror cast, **with or without scaling**. With scaling a tier pick can also be 0x65/0x66 (both are in tiers), for any monster. Now `_own_script_value`: the script must be the boss's or a helper's, and the value must be written in the script command (`$3A2C`, or `$3A2D-F` of an 0xF0). The same "written in the script" rule for choices (a tier pick can be 0x67-0x87: fifteen of those ids are in tiers; matters for the boss's own script with `-sfb`).
- **`-sfb` scaled King Pug's WEAKNESS and Juggernaut's MIRROR_CAST away** at build (Wind Slash and Sun Bath are in `SPELL_CATEGORY`). `FinalBoss.keeps_value` covers `command_values` (set by the two mods) and the choices; `EnemyScripts.mod` asserts `own_script_values` unchanged after scaling.
- **Helpers were scaled in every seed with scaling** (they are not in `final_battle_enemy_name`): the Spirits' Scar Beam and Pearl became tier picks. `HELPER_ENEMIES` (Grampaluma, Star Eater, CTRL/ALT/DEL) are now skipped unless `-sfb`.
- **Star Eater + scaling did not build** with light flags: scripts' room 14672 bytes, Star Eater leaves 1; scaling costs 5, `-cmd` 6, `-be` 2, `-rechu` 2 (other script flags free room). Free room per boss at default flags: Star Eater 1, Uncle Ulty 46, King Pug 65, Grampaluma 66, Dark Unicorn 94, Atmorpheus 100, the rest 145 to 264. `EnemyScripts.write` now moves the final boss's script to CF/CF50 (384 bytes) when the scripts do not fit.
- **Bank C2 is nearly full with the playtest flags**: my first version of the scope test (40 bytes in C2) made King Pug hard mode fail in `build_packs.sh` ("Unable to allocate block of size 65"). The test is in bank F0 now (6 bytes in C2). The random sweep did not catch it: **light flags do not fill C2; always run `build_packs.sh` too.**
- Asserts added: `is_tier_value` for every boss value; no remade slot (`FREE_SLOTS`: Revenger, Confusion, Clear) in a tier; a choice value is never an attack in the same boss's lists; a choice is never inside an 0xF0.

**Every boss remakes only these attack slots**: Goner, HyperDrive (out of the tiers with any `-fb`), Revenger, Confusion, Clear (in no tier, no `SPELL_CATEGORY`). Checked by recording `new_attack_mod`/`rename_abilities` calls in a build of each.

**Verified**: 169 smoke builds; 96 random-flag builds (`flag_sweep.py ROM MIXES`, in `claude_reference/final_boss_playtest/`); 39 pack ROMs with the full playtest flags; emulator under the playtest battle flags with `-sfb` for the four choice bosses, Star Eater (script at CF/CF50, Spirits unscaled), Grampaluma (jump, throws), King Pug; Ultimaro and Juggernaut identical action counts before and after the scoping. Reference checksums: `fbtest` still `c42108fa02b5`; **Grampaluma `gramp1` is now `49b7af32ba64`** (was `7323a825a52e`: its hook changed).

**Not verified**: a monster with Wind Slash / Sun Bath in a King Pug / Juggernaut seed in the emulator (the harness starts at the final battle); the pack ROMs themselves in the emulator (it cannot boot them).

### A tutorial for Hans (2026-12-21)

`final_boss/TUTORIAL.md` on `final-boss`: Hans asked for the battle program explained for someone about to read `final_boss/` (vanilla behaviour, WC's hooks, the constraints on new content, what we changed). It is a tutorial and points to the README for reference; keep its budget table (section 7) and hook table (section 8) current when a boss adds a resource or a hook site. Writing it showed one wrong statement in the README: Number 060's stages change **on its next turn**, not at the end of a list (a script is read from the top every turn; its own first test log shows Death Pact on the turn after its HP was set). Corrected there.


## Final bosses: shown heals, rows, names, colours, and the Throw freeze (2026-12-21)

Hans's four concerns about Reactor EX, Kijin, Number 060 and CTRL/ALT/DEL, and a freeze found while testing them. Branch `final-boss`.

- **A heal is shown only if `$33E4` (healed) of the entity is written where damage is applied (C2/62F1).** Reactor EX's POWER TAP: the amount is kept by its special effect in a script variable (two bytes), and the damage hook writes it to `$33E4 + 8`. The attack's own "drains" flag is off (it would send the heal to MP).
- **Rows are kept twice.** C2: `$3AA1` bit 0x20. Graphics: `$2EC5 + slot * 0x20` bit 0. Only animation script commands `80 53` / `80 54` (C1/CDC4, C1/CDDF; R.Polarity's layer script 0x19b) change the graphics' one, and they toggle. Kijin's Faultline has that script as its third layer, and a hook at both commands makes them do nothing when the shown row already matches the data.
- **An attack's shown name:** C2/3687 (`LDA $B6 / RTS`) for type 0. Kijin's hook there names his Shock Wave after Ianuki by Ianuki's id.
- **Recolouring.** Palettes of a remade slot: `attack_colors_mod(attack, tint(r, g, b))`, in `data_mod` after `new_attack_mod` (attack data is written after `battle_mod`). An attack with no slot of its own: `battle_attack_colors_mod` (C1/9CD8, after the animation record is copied to `$6273`; palettes at `$6279+layer`), in his battle only: any Shock Wave in Kijin's battle is red. Background flashes are animation script bytes (`b6 xx`); only a script that is the slot's alone (Revenger's 0x218, Goner's 0x1a2/0x1a3) may be edited.
- **The Throw freeze.** In `choices_mod`, a loop variable named `command` replaced the scratch address `command = 0xef`; the hook then kept a choice's command at `$00`, which bank C1 uses as zero (`LDY $00`). Harmless for attacks (command 0); Kijin's Throw (8) froze the game at the next window. Fixed by renaming, with an assert. **Rule: never reuse an address's name in the Python of a hook; `$00`/`$01` must stay zero.**
- **Finding a freeze without a debugger:** `claude_reference/final_boss_playtest/beacons.py ROM OUT site:size ...` puts markers (a `JSL` to a stub that writes `$7E1E00+n` and runs the replaced instructions) at sites of 4+ whole bytes with no branch or `JSR` in them; `BEACON=1` in `kj_test.py` prints them. `STATE=frames` dumps the action's working memory. The log's `dp00` line shows `$00-$03`.
- **Test every turn of a new boss in the emulator, not the first few**: force late turns if needed (PATCH a choice list). The earlier runs of Kijin stopped before turn 6.
- **`-sfb`:** HP and MP are scaled (0.11x in the test seed, which is NOT "at level 40": see the correction under 2026-12-23, "`-sfb` and Number 060"). Script thresholds are percentages (fine). Number 060's numeric stage thresholds are, with `-sfb` only, parts in 256 of `$3C1C`/`$3C30` computed in the condition (`self.scaled`); unscaled builds unchanged. Hans decided MP costs do NOT scale: scaled Number 060 dies of his own costs early in stage 2. Rarely used flag.
- Packs `261221d`.

## Serving `final-boss` from a website (2026-12-21)

Hans's test site: Ultima (frontend, `HansGR/Ultima` `main`, on Vercel) calls narshe (backend, `HansGR/narshe`, on Google Cloud Run), which runs WorldsCollide. The frontend never chooses the WC branch: narshe's Dockerfile clones it at image build (`ARG WC_REPO`, `ARG WC_BRANCH`, defaults `HansGR/WorldsCollide` at `final-boss`). **A new commit on `final-boss` reaches the site only when narshe's image is rebuilt** (re-run its Cloud Build trigger). `<narshe>/api/wc` reports the commit it runs.

- Ultima: "Final Boss" `FlagSelect` (`-fb`) in `card-components/Bosses.tsx`; the flagstring is built only from flags in the schema (narshe's `/api/metadata/flag`, fallback `public/metadata-fallback/flag.json`), so a new flag must be in both, and in `USED_FLAGS` of `HiddenFlagsCard.tsx`. Argparse help text is shown as is: no `%(choices)s`.
- narshe needs: `PATCH_BUCKET`, `PUBLIC_URL`, `ENV`, `FF3_INPUT_ROM` (the ROM in a bucket mounted as a volume: never in git), secret `RECAPTCHA_SECRET` (own v3 pair; site key in Vercel `NEXT_PUBLIC_RECAPTCHA_KEY`), the site's origin in CORS (`CORS_EXTRA_ORIGINS`), a `(default)` Firestore/Datastore database, and a record `api_key<ENV>/ff6wc` with `name` for the Seed Details page.
- Service account roles: Secret Accessor on the secret, Cloud Datastore User, and on the patch bucket a role with `storage.buckets.get` (Storage Admin on the bucket, or Object Admin + Legacy Bucket Reader: Object Admin alone is not enough).
- Failures are in Cloud Run's logs (not Vercel's): "Seed generation pipeline encountered an unhandled exception" has the traceback.

## CTRL/ALT/DEL: playtest fixes (2026-12-22)

- **Slow and Haste immunity are tied** (C2/26BA: immune to one → immune to both). To let a boss be slowed, clear both in `status_immunities`.
- **A monster with 65535 MP cannot be controlled usefully**: the control menu compares costs with MP + 1 (C2/373B), which is 0, so every entry is greyed and the player is stuck in the menu. Use 65534.
- **Control lists live in two tables.** `data.controls` is a copy in bank F0 that the game reads only with `-scia`; the game's own (CF/3D00) is read without it and always for the muddled. A boss sets both.
- **Mirrored monsters** (muddled/controlled): C1/3F3D places each sprite at width − 32 − x with the width of the monster's own graphics. For the helpers' mold `_flipped_sprites_mod` uses the rectangle's width and each piece's size (16 or 32).
- **A sketched attack is aimed by its data's targeting byte** from the sketcher's side, and the attacker in the damage hook (C2/62F1) is the sketcher. OverClock uses Big Guard's byte (0x2e).
- WallChange's animation shows on the caster only, whatever the targets; Haste2's is screen-wide clocks plus each target.
- Harness: `CMD=0e CMDSLOT=0` (a command in the first menu slot: 0d Sketch, 0e Control), `KEYSUNTIL=frame`, `DUMP=addr:len:frames`; a character's control menu is at `$202E + slot*12 + 0x30` (spell, bit 7 = cannot pay, targeting). Level 99 with `-scis` makes Sketch and Control land.
- **The eye poke** (Hans's design, built): once each, a member hit at a quarter HP or less casts Eye Poke (the Clear slot: Muddle by data, not dodged) on another. Immunity cannot be overridden by attack data, and "blocked" masks both setting and clearing a status, so the choice's own-target code sets the victim's susceptible bit (`$331D` 0x20) at script time and the damage hook (every strike) takes it back once the muddle is over. Flags in script variables 2 and 3 (poked-already, flailed, victim, landed). The game does the rest: a muddled monster uses its four control-table attacks on the wrong side, and any physical hit ends muddle, so "Reboot" is Battle plus a battle text (id 140).
- A conditional block at the top of the main script runs every turn before the bookmarked turn (the reboot check); with no `EndTurn` inside, the turn's own action follows.
- The tester's balance list was applied as written. No hard mode was kept (the changes make it harder, not easier).
- `CHOICE_VALUES` can be overridden per boss (CTRL/ALT/DEL: 0x67-0x8E); none may be a tier value or an attack the boss uses plainly.

## The Fanatics' Tower hint sells the Secret Book and saves (2026-12-22, branch `final-boss`)

Hans: the 100000 GP hint could be had for nothing by saving outside, paying, reading and resetting. Now `final_boss_hint_mod` (event/fanatics_tower.py) replaces the man's event (CC/51FF, map 0x16a, npc at 2,4): with the Secret Book's bit (rare item 9, event bit 0x1d9) he repeats the hint; otherwise offer → take 60000 + 40000 (bit 0x1be = not enough, refund the first) → set the book's bit → `SaveAllFiles` (unless `-nosaves`) → hint dialog. Dialogs 2248/2249 plus one from `dialogs.allocate_dialog`. The offer warns that all three files are written.

- The texts (Hans approved them, 2026-12-22; all in `final_boss_hint_mod`). Offer: "For 100000 GP ya get my Secret Book, and the big secret in it!" / "No take-backs: I write the deal into all three of yer save files." (not with `-nosaves`) / "Whad'ya say?" with the two choices. Paid: the game's "Hooey!!!! Right, here's the scoop:", the hint, then "It's all in the book. It's yers!" / "Received “Secret Book”!" (no line about the save: Hans had it removed, the save sound says it). With the book: "Ya got my book, don't ya? Fine, I'll tell ya one more time:" and the hint.
- Confirmed by Hans in a seed rolled from the website.
- Loading a file saved this way puts the party where it stood (verified in the tower: map 0x16a, then talking to him gives the repeat dialog).
- `SaveAllFiles` plays the menu's save sound: `LDA #$23 / STA $002140` (C3/0EB9; a command to the sound chip, not a sound effect id, so `field.PlaySoundEffect` cannot do it). Checked without ears: `hint_audio.py HOME ROM OUT` records the audio (replace the core's batch callback with `retro_set_audio_sample_batch`); against a ROM with the six bytes NOPed, the streams differ for about a second from the moment of payment.
- `import objectives.results.secret_book` fails inside events (`objectives.results` is rebound): use `importlib.import_module`.
- Harness: `hint_test.py HOME ROM SHOTDIR` with `TOWER=1` (loads the tower first), `RESET=1` (`h.core.lib.retro_reset()`, then the load menu), `TALK=1`, `GP=0`; it prints gold, the book's bit, and each file's gold/bit/checksum/map/position read from SRAM (`RETRO_MEMORY_SAVE_RAM`).

## Extended bosses: the playtester's balance notes, and two script-reader facts (2026-12-23, branch `final-boss`)

Hans's playtester sent notes on Reactor EX, Kijin, Number 060 and CTRL/ALT/DEL (`Extended_Bosses.docx`: bugs, balance, then the original design sheets). I proposed a list, Hans approved it with five answers: DELETE speed 0.7x; **no hard mode for any of this**; Kijin's Ianuki follows GrandTrain/Ultima at once; Kijin heals at the death; a mutual kill by FEEDBACK is the players' ruling, not development ("the game shows the death animation, then Annihilated: I count it as a loss, some call it a win").

**Two facts about the script reader that explain most of the reported bugs** (written up in `final_boss/README.md`, technical notes, and TUTORIAL pitfalls 22 to 24):

- **`$FC`, the script's target, stays for the rest of the turn.** It is copied to the action's targets for every attack queued (`C2/1B28`) and is reset only when a block starts (`C2/1A9B`, from `$FE`, the copy `C2/1A2F` makes as the script starts). `choices_mod` sets `$FC` for an entry with a target (script target or `own_targets` code). So an untargeted attack after a targeted one in the same turn inherits its target. Kijin: Targeting+ (when it re-marks) is first in every turn, so Fallen One, Meteor, GrandTrain, Ultima, Flare Star, and the Cold Dust / Bserk answers were on the new marked one alone. Number 060: third-stage attacks after Haste-on-self hit only itself (seen as "Oblivion/Merton sometimes miss the party": only when it lacked Haste on entering the stage), after Death Pact only the pact's character. Fix is script-only: `Target(0x47)` or `(attack, 0x47)` clears the targets so the game aims the attack; `0x45` is who hit the monster last (`C2/1FFB`, `$32E0`). Do NOT "fix" this in the hook by resetting `$FC` for untargeted choices: `Target(x), Spell(choice)` (Reactor EX and others) relies on the target staying.
- **A turn is read at once and carried out after.** Conditions, a choice's pick and a choice's `own_targets` code run as the script is read; attacks, `F8` and `F9` are queued (commands 2E and 2F of the game's command table) and carried out in order. Kijin's opener `F8 marked 0` ran after Targeting+'s code had set the mark: marked twice, every battle. The second attack of a turn is aimed before the first lands: Ianuki after GrandTrain/Ultima was aimed at a mark who then died (its Shock Wave part was retargeted by the game to a random survivor at its natural damage, about 100).

**What was done, per boss** (all in the boss's own file; `final_boss.py` untouched; Grampaluma's reference build `-s gramp1 -fb grampaluma` is `badbe711a46a` before and after: it changed from `ca8b78fae71b` with the hint seller, which is in every `-fb` seed):

- **Kijin.** `BEGUN` bit (variable 0, bit 2) set by the MARK target code, which zeroes its variables then. Turns 11 and 12 are two script turns each (`mark, T47, GrandTrain, EndTurn` / `mark, Ianuki, Shock Wave, EndTurn`); as GrandTrain's or Ultima's damage is applied (attacker Kijin, `LAST_TURNS` set) its wait `$3218/$3219` is set to `$FFFF`: when the turn ends the game does `INC $3219` and, finding 0, puts it back to 255 (`C2/01B7`), so the next tick overflows and the next turn starts at once (seen: no refill, Ianuki's name is up 14 frames after GrandTrain's animation ends; a refill takes about 400). Same trick as CTRL/ALT/DEL's hurry. The damage hook now runs for every strike of its battle (scoped by the first monster's id): when the marked one's damage this strike is their HP or more, they are not gone, have no Life 3 (`$3EF9` bit 0x04), are not healed in the same strike, and the attack is not on MP, Kijin's `$33E4` gets their most HP (green number with the blow) and `HEALED` (0x80) is set in the mark variable, which makes every "who is marked" routine see nobody (so Targeting+ re-marks without a second heal). Deaths without a blow keep the old path (heal as Targeting+ is cast). Ianuki's second part: the name hook (`C2/3687`, called from `C2/31E9` before hit determination) sets `$11A4` bit 0x20 (cannot be dodged) on the loaded attack: Shock Wave's own data is untouched. Answers: R.Polarity, Cold Dust, Bserk with target `0x45`; Battle in the place of Blaster and HyperDrive.
- **Kijin's throws.** "A monster's throw is 9999" was not the whole truth: measured, Ashura, Imperial and Murasame come out 9999, a Dirk about 5800 to 6300 (not capped), and Ragnarok 5500 to 6000 (the damage wraps past 65535). So the game's number cannot be scaled; the hook sets it: `round(9999 * power / 255)` less 0 to 63 (Dirk 1020, Ashura 2235, Imperial 3215, Murasame 4313, Ragnarok 9999 flat). `$B5` is 8 for a throw and `$B6` the item: the hook looks at the command first (item ids overlap attack ids).
- **Reactor EX.** FEEDBACK slot gets flags2 `0x02` (unreflectable): it was armed all the same (the effect arms whatever the target), but the glow was shown on a party member. `half_damage_mod(ICE | PEARL)`. `F8 count 0` in the REDLINE block. 8500 / 7. Blaster and Confuser with target 0x44, Bio Blast with 0x43 for Shock Wave. Bio Blast as cast by a monster is command 0x1D (Magitek range), does about 1200 to 1470 to each at the test party and sets Poison and Seizure. **ForceField at its entrance nullifies one element for everyone**: a test of an elemental attack that shows 0 damage may just be that roll (it was poison in the fixed-seed runs; `RNG=940:990:77` in `kj_test.py` rerolls it).
- **Number 060.** Numbers as in the README. Transience's MP gift removed (the reported "MP shown but spells greyed": MP written to `$3C08` directly never sets `$3204` bit 0x80, which is what `C2/138A` sets so the menus are rebuilt; Oblivion's burn now sets it). Transience slot unreflectable; the game's Haste (third stage) gets `$11A3 |= 0x02` in the MP-payment hook (`C2/32B6`, reached because Haste costs 10; it runs before hit determination) when the caster is Number 060. Third-stage entries have target `0x47`.
- **CTRL/ALT/DEL.** DELETE speed 0.7x. Everything else in the document's list was already in (it is the 2026-12-22 list; that message said 1.0x).

**Measured (playtest battle flags, level 40 party, HP poked to 9999 where needed):** CORE FLARE 8500 / 4250 / 2125 / 1214 at counts 0 / 1 / 3 / 6, Ultima on itself at 7; count reset seen at REDLINE; FEEDBACK armed and shown on Reactor EX under Reflect. Ice 3 on Reactor EX 834 against Fire 3's 1655. Number 060: Ice 3 1951, Fire 3 1934, Bolt 3 3838; Death Pact 4500 → 4050; Oblivion 613 MP for it; from stage 1 straight to stage 3 the first Oblivion hit all four and itself; with Reflect poked on it, Haste and Transience still landed on it; an idle party outlasts it in 21 of its turns (about 17500 frames). Kijin: one Targeting+ at the start; heal +2542 with the GrandTrain that killed the mark, Targeting+ and Ianuki right after; Fallen One and Meteor on everyone alive; Life 3 on the mark: no heal, stays marked; throws 962 to 1006, 2177 to 2221, 3157 to 3201, 4255 to 4299, 9999. All four ran 6000 to 9000 frames idle and fighting, with and without `-sfb`, without a freeze.

**Not tested:** the mark killed by one of the party (the heal path is the same code); two deaths of marked characters in one strike cannot happen (one mark). The menus' greying after Oblivion's burn was not looked at on screen.

**`-sfb` and Number 060 (corrected the same day, after Hans asked why so little MP):** costs are not scaled (Hans, 2026-12-21). The "about 500 MP at level 40" I first reported was the test seed, not a real run. HP/MP scaling (`battle/scaling.py`, `scaling_functions.py`) is `stat // original level * scaling level`, the scaling level being the HP/MP flag's count times its factor, clamped to [3, `-msl`]; `-stl` (party start level) does not feed it unless the flag is `-hma`/`-hmh`. The playtest flags are `-hmced 2 -msl 40`: twice (characters + espers + dragons), 40 at most. The test seed (`-sc1..4`, no espers, no dragons) gives 8: 65535 // 71 * 8 = 7384 HP and 4500 // 71 * 8 = 504 MP, as seen. A real endgame player (20 or more of them) is at the cap: 36920 HP, 2520 MP, 56% (from the formula; not run in the emulator). So scaled Number 060 is the same fight with a little over half the pool, and only degenerate for a player with very little collected (count 10: 1260 MP). **Every earlier "with `-sfb` ... at level 40" figure in these notes is at scaling level 8.** To test `-sfb` at a realistic level, poke the counts or use `-hma`/`-hmh` with `-stl`.

**Tooling:** `kj_test.py` gained `PHPS=from-to:h0,h1,h2,h3;...` (party HP held, raising most HP when larger) and a `party st` log line (four status bytes a character). Passing a spell name with a space through `xargs` loses it: call the harness directly for `SPELL="Ice 3"`.

## Kijin and CTRL/ALT/DEL: the designer's second pass (2026-12-24, branch `final-boss`)

The designer was happy with the 2026-12-23 pass (Reactor EX and Number 060 "right on the nose") and asked for more early pressure from Kijin and less safety in CTRL/ALT/DEL. All script and data; no new hooks.

- **Kijin.** Turns 1 to 3 as in the README (turn 3 is a `third` list of three Bloodlusts with a paired `third+` of nothing / thrown Ashura / Battle: Bloodlust's own target code returns "no action" when nobody is in the back row, and the paired entry still follows, because the pick is kept before the target code runs). Battle power 1.1x. One "nothing" of the blow answers became Battle. **Slow counter:** `FC 01 02 17, FC 02 Slow Slow2, F1 45, Faultline, FE` as the first block after the mark check: the command first because FC 02 is sticky; it fires whether or not Slow takes (seen: he was already slowed and still answered), and only for the Magic and X-Magic commands. Seen: Faultline on each caster in turn (about 2100), for both spells.
- **CTRL/ALT/DEL.** CTRL's Haste2 is on all three (`allies`): Haste2 is a whole-side spell, as his controlled one is; ALT is immune, so CTRL and DELETE get it (seen). Told Hans, since the designer wrote only "change Haste to Haste2". DELETE: `STATS` battle 1.0, `CONTROLLED` Whump for Quartr (both control tables), Meteo (223: power 60, ignores defense, dodgeable, about 1400 to 1500 at the test party) for Shock Wave, answers `[nothing, battle]` and `[battle]*3 + [execute]*2 + [Fallen One on 0x44] + [nothing]*2`.
- **Testing notes.** DELETE's first turn can come before frame 700 of the harness's run: do not filter the log's start away (I lost twenty minutes to a Meteo that had been cast at frame 670). The party's default target is ALT, so DELETE's answers were not seen as such: the list was checked in the ROM, and Fallen One on one character was seen by patching it into ALT's list (9999 to 1 for one of the party each time). `waits` in `kj_test.py` is the four characters then the three monsters (CTRL, ALT, DELETE = entities 8, 10, 12).
- Packs `261224a`.

## `-fb randomx` (2026-12-28)

Hans's playtesters wanted a random final boss with the extended catalog in the draw. `final_boss.RANDOM_EXTENDED = "randomx"`; `RANDOM_NAMES = {random: NAMES, randomx: ALL_NAMES}` is what each draws from (Kefka is in both, as before), used by `get()`, the argument's choices and the spoiler log's "Final Boss" section. `-fb random` seeds are byte-identical. Adding a boss to either dict now changes old `randomx` seeds from that position on. Website (Ultima branch `claude/final-boss-randomx`): the list is Kefka, Random, then what Random draws from; "Random" is `random` or `randomx` by the "Include Extended Bosses" switch, which turns one into the other, and a flagstring with `randomx` turns the switch on (`random` turns it off). `randomx` is in the bundled flag list; the live list comes from narshe, which needs its Cloud Build trigger run for the new value (and to roll it). Browser test of a headless-ui Listbox: its buttons' text includes a `<style>` block (the marquee), so match with `startsWith`, and tabs re-render the page (re-find the button after a tab change).

## CTRL/ALT/DEL: third pass (2026-12-28)

From the designer: the fight was a time challenge with little risk. `STATS` speeds 0.7 / 0.8 / 1.2 (enemy speed bytes 50, 58, 86 for final Kefka's 72), DELETE magic 1.4x (11 for 8) and battle power 1.2x (96 for 80). Ran 9000 idle, 12000 fighting, 6000 with `-sfb`: no freeze. Packs `261228a`.

## Bigfried, first version (2026-12-29, branch `final-boss`)

Hans's own design ("incomplete description, go from there"): `final_boss/bigfried.py`, `-fb bigfried`, in `_EXTENDED_BOSSES` (last: only `randomx` seeds that would have drawn the last entry change).

- **What the design gave:** absolute stats (level 77 = `LEVELS` 6; HP 64000, MP 6000, attack 53, defense 160, evasion 25, magic 25, magic defense 150, magic evasion 25, speed 90), steal Tack Star, no elements, humanoid, Slow-vulnerable, special Knuckles 500%, sketch Attack, and the script (two stages at 32000 HP; counter below 24000).
- **What I decided, told Hans:** the palette is Siegfried's with red and blue swapped (read from the ROM by his graphics spec; no hand palette yet); the sprite at 2x fills all 128 rows, so his head is behind the attack-name box; Knuckles is special effect 0x27 (0x20 + n gives 1 + (n + 1) / 2 times: C2/3339) and keeps Havoc Wing's looks; the laugh is battle text 140 (`goner_text_mod`), a turn of its own, and the sixteen Battles are sixteen `Spell(Battle)` in the next turn (the queue takes them: seen, about 95 frames a blow); the cycle below half HP is six turns and starts with the laugh each time; thresholds are percents (50, 38 = 24320); answers are on who hit him (`0x45`); the Tack Star's damage is set as Kijin's throws are (7450 less up to 63).
- **Battle text waits:** a battle line (`text3`) has `<wait 60 frames>` and `<wait 146 frames>` only. `<wait 30 frames>` is not a token there and the text came out with no waits at all. With 60s the line builds up word by word ("Ha", "Ha Ha", "Ha Ha Ha"): seen.
- **Thrown skeans work from a choice list** (`(item, 0, THROW)`): Fire Skean, Bolt Edge and Water Edge each hit the whole party (3000 to 3600 at his magic 25).
- **Measured** (playtest battle flags, party HP held at 9999): Battle 3400 to 4000, Knuckles 9999, Shrapnel 3800 to 4450 each, Tack Star 7389 to 7417. A level 40 party has about 2500 HP: everything he has is a kill. Told Hans.
- `build_packs.sh` builds him with the extended packs from now on. Not yet on the website's list.

## Bigfried, second version (2026-12-29)

Hans: halve his physical attack, give damage numbers for typical armor, add SuckrPunch (a physical attack that muddles), and a thrown Shadow Edge in his low-HP phase.

- Battle power 27. A blow's damage is not halved by that (it goes with `4 x power + vigor`): about 60% of before. Told Hans.
- **SuckrPunch**: Confusion's slot, Battle's data with power = his battle power, hit rate 100, status byte 1 = 0x20; Pummel's animation record (it shows nothing on the target when a monster uses it). A physical attack that sets Muddle does keep it set (seen: 1463 to 1580 and the status). In turns 1 and 3 above half HP, in the place of one Battle: my placement, the design did not say.
- **Shadow Edge** in the throw list (four choices), aimed with `0x47`: it lands on him as Image (seen, status byte 2 bit 0x04). His Image immunity had to go for it.
- **Damage by armor** is in the README table. Harness: `DEF=n MDEF=n` in `kj_test.py` pokes the party's defense and magic defense (`$3BB8`/`$3BB9`) every frame; a `party def/mdef` log line. Tiers used: 100/70, 150/100, 210/150. HyperDrive is a kill at every tier (his magic 25, level 77); TekMissile about 5000 whatever the magic defense; Missile a quarter of current HP.
- A parser pitfall: the party's HP at frame 0 (before `PHPS` sets it) looks like a 7450 hit when damage is taken as 9999 minus HP.

## Bigfried is Ziegfried (2026-12-29)

Hans renamed him (the mistranslated impostor): `-fb ziegfried`, `final_boss/ziegfried.py`, class `Ziegfried`; `build_packs.sh` follows. SuckrPunch was to do a third of a Battle: at power 1, the least, it does about 2/5 (850 to 910, 570 to 620, 250 to 260 at defense 100, 150, 210, for Battle's 2050 to 2330, 1390 to 1580, 490 to 680): a blow's damage goes with about `4 x power + 48`, and the 48 is not the attack's. Told Hans. First-stage turns per his list; turn 4's thrown Shadow Edge is a choice entry `(item, 0x47, THROW)` and lands on him as Image (seen).

## Ziegfried's blows (2026-12-29)

There are two Siegfrieds: enemy 55 (level 53, 32760 HP, the strong one whose stats Hans's design copies; script `Battle/Battle/Special`, special 0x27, special graphic 0x0c, attack animation 0xff) and enemy 305 (Phantom Train, 100 HP: text 0x5d, eight Battles, text 0x5e; attack animation 0x2d). `get_enemy("Siegfried")` returns 55. A monster's Battle looks and sounds by enemy data byte 26 (`attack_animation`): final Kefka's is 0xff, 305's 0x2d is a slash on the target. Ziegfried takes 0x2d from 305 and the special graphic (`0xF37C0 + enemy`) from 55. Seen: the slash on the target; Knuckles's name box, not its hit (the capture ended early). Sound not checked (no ears).

## Ziegfried: eight blows, 1.5x blows, magic 18 (2026-12-29)

From the designer, with Hans's "keep Knuckles at 5x for now". Battle power 47 gives 1.49 times the damage of 27 (measured; `4 x power + 48`). Magic 18: Shrapnel and skeans about 0.73 of before, HyperDrive 7470 where it was a kill, TekMissile 3700 to 3780. Knuckles is now a kill at defense 150 as well as 100 (5030 at 210). Table in the README. Hans liked the Knuckles graphic taken on my own initiative.

## Ziegfried: magic 15, Knuckles 4x, 0.9x blows, Inviz Edge (2026-12-29)

Battle power 41 (0.90 of 47, measured), magic 15, special effect 0x25 (4 times). Low-HP turn 4 is the three skeans; turn 6 is SuckrPunch / Inviz Edge / Shadow Edge. A thrown Inviz Edge with target 0x47 sets Clear on him (status byte 0 bit 0x10, seen), so his Clear immunity went and `FIX_VANISH_DOOM = True` (as Dark Unicorn and Juggernaut). Measured: Knuckles kill / 8480 / 3640 at defense 100 / 150 / 210; HyperDrive 6380; TekMissile 3290. Ran 12000 fighting from 49% HP, 9000 with the party casting Flare, 6000 with `-sfb`: no freeze.

## Ziegfried is in the extended roster (2026-12-30)

Hans: "let's add him to the extended boss roster". He was in `_EXTENDED_BOSSES` from his first version; what was left was the website (Ultima branch `claude/final-boss-ziegfried`: the extended list and the bundled flag values) and the packs (`261230a`: the extended zips now have seven ROMs). narshe needs its trigger run.

## More attack slots for final bosses: research, not built (2026-12-30)

Hans asked whether enemy attacks that are mechanical replicas could be merged to free slots for custom final boss attacks. Answer: no, but there is another way. Nothing was implemented; this is the plan if he decides to go ahead.

**What the vanilla tables say** (script `attacks.py`-style scan of every enemy script incl. `F0` triples, the Rage table `0xF4600`, Sketch `0xF4300`, Control `0xF3D00`, and the 14-byte attack data at `0x46AC0`):

- **Specials cost nothing.** Every monster's special is attack 239 with a per-monster effect byte (enemy data byte 31: `0x20 + n` is `1 + (n + 1) / 2` times), name (`0xFD0D0 + enemy * 10`) and graphic (`0xF37C0 + enemy`). 1.5x / 3x / 5x specials are not in the attack table and cannot be merged.
- **No two of the lore and enemy attacks (139 to 237) have the same data**, even ignoring MP cost and hit rate. The only identical records in the whole table are Battle = Special (238, 239) and three pairs of desperation attacks (242 = 245, 244 = 246, 247 = 248: Back Blade / TigerBreak, RoyalShock / Spin Edge, SabreSoul / Star Prism), which are picked by character number.
- **Heart Burn (217) is used by nothing in vanilla**: no script, Rage, Sketch or Control, and no `D9` byte anywhere in the script area (`0xF8700` to `0xFC050`). Hans remembered Crawly using it: that is Crawly's *special*, which is named "Heart Burn" (the text is in the ROM twice: `0xFD4A4`, Crawly's special name, and `0x26FD09`, attack 217's name). WC's ability scaling lists 217 in a tier (`data/enemy_script_abilities.py`, `NON_ELEMENTAL0`): taking it out gives a sixth slot with no engine work, and changes `-ase`/`-asr` seeds.
- **Enemy attacks (163 to 237) that no Rage, Sketch or Control has: 33.** Of them, by how many scripts use them: none: Clear 164, Confusion 170, Heart Burn 217. One: Mute (All) 172 (Naughty), 50 Gs 195 (Dirt Drgn), Mind Blast 196 (AtmaWeapon), Targeting 202 (Doom), Engulf 213 (Zone Eater), Bomblet 216 (FlameEater), Zinger 218 (Wrexsoul), Overcast 220 (Goddess), Goner 222, Revenger 224, Phantasm 225 (Chadarnook), Soul Out 229 (PowerDemon), Scar Beam 233 (GhostTrain), BabaBreath 234 (Phunbaba). Two: Train 210 (Kefka, Sleep), Evil Toot 211 (GhostTrain, Pan Dora). Three: WallChange 193. Then Imp Song, ChokeSmoke, Seize, Discard, Gale Cut (4), Delta Hit, Entwine, WaveCannon, TekBarrier, R.Polarity (5), Diffuser (7), Missile (10), Escape (14).

**The plan: substitute by battle, do not merge.** An attack id is a byte and keys three fixed 256-entry tables; all are assigned, so the tables cannot grow. In the final boss's fight only, read the boss's record where the game would read the borrowed attack's:

| Table | Where it is read | Hook |
|---|---|---|
| Data, 14 bytes at `C4/6AC0 + id * 14` | `C2/2966` "Load spell data": the one routine that copies a record to `$11A0` (called from `C2/2754`, `C2/474F` and others) | in it: bank C2 bytes needed |
| Animation and sound, 14 bytes at `D0/7FB2 + id * 14` | `C1/9CCA`, copied to `$6273` | `C1/9CD8`, right after the copy: `battle_attack_colors_mod` already hooks this spot to swap palettes |
| Name, 10 letters at `E6/F7B9` (ids from `0x51`) | `C1/5FDD` | there |
| Targeting byte and MP cost, read straight from the table before the full load | `C2` `LDA $C46AC0,X` / `$C46AC5,X` (disassembly lines near 9454, 13684, 15150: the last two are the party's menus) | the monster-side one must be traced and given the same treatment, or a borrowed attack is aimed by the original's targeting |

- Build time: a sibling of `new_attack_mod` (say `borrowed_attack_mod(data, attack, source, name, animation_source)`) that writes the three records to bank F0 and adds the id to a per-boss list, where `new_attack_mod` overwrites the ROM's. Run time: one shared method from `battle_mod` installs the hooks; each lets the game's read happen, tests "the battle's first monster is the final boss" (`$33A8 + 8`; `$7E33B0` from bank C1), and copies the boss's record over what was loaded when the id is in the list. Scripts do not change.
- **The test is true at tier 4 only**, so the tier 3 monsters' Targeting and Overcast are borrowable too. What must be left out is whatever the party can produce in that fight.
- **Yield:** roughly nine to twelve slots on top of today's five (Goner, HyperDrive, Revenger, Confusion, Clear).
- **To check first:** which targeting/MP reads a monster's attack goes through; whether any WC flag can put these attacks in a Rage, a Sketch result or a weapon's spell cast (the party would get the boss's version in that fight); the bank C2 cost with heavy flag sets.
- It is engine work, against Hans's "just modify the script if at all possible", but one shared mechanism scoped to the boss's fight.

## The container was replaced (2026-12-30)

The scratchpad is now `/tmp/claude-0/s/503300293126/scratchpad` and everything unpushed was lost: the vanilla ROM (ask Hans to upload it again: never committed), the emulator shim and its home, the Pillow install, the Ultima and narshe clones, the old packs. `build_packs.sh` takes `SP` from the environment now, and builds a `kefka` ROM (`-fb kefka`, for reference) into both zips of each level, at Hans's request.

## `-sli` tracking bytes collided with SRAM in use (2027-01-01)

Hans found shops 59-64 on `$1DD6-$1DDB`, the boss and dragon defeated bits (`data/battle_bit.py`: 40 + 8 bits from `$1DD6`). Confirmed from a built seed's tracking table (`TRACK_PTR_TABLE_START`, which includes `OFFSET`: read it from the module, not the literal). The fix drops the ranges from `SRAM_REGIONS` and asserts against `SRAM_RESERVED`. The fix is on branch `claude/sli-tracking-bytes` (off `main`, for a pull request to upstream `dev`: two commits, the fix and the comment) and cherry-picked here. Saves of `-sli` games in progress forget what was bought (shops read other bytes). `final-boss` and `claude_ruination` do not have it yet.

What is and is not used in `$1DC9-$1DDC` (20 bytes, copied to `$3EB4-$3EC7` as every battle starts, `C2/2437`, and back as it ends, `C2/49D7`; they are enemy script variables 4-23 and the event scripts' "battle bits" `B7`/`B8`/`B9`):

| Bytes | Vanilla use | WC |
|---|---|---|
| `$1DC9-$1DCD` (variables 4-8) | none: no engine reference, script or event bit | the custom final bosses' variables (`final-boss`) |
| `$1DCE-$1DCF` | `$3EB9`, 16 bit: enabled formation interchanges (`C2/30E8`); M-TekArmor's script (variable 9), one script on variable 10 | |
| `$1DD0-$1DD5` | event bits `$38-$4D`, party annihilated, Doom Gaze and his HP, the Cursed Shield's count | same |
| `$1DD6-$1DDB` | none | boss and dragon defeated bits |
| `$1DDC` | none | none |

So Hans was right that being in the copied block is not being used: `$1DC9-$1DCD` and `$1DDC` are free in vanilla and on `main`. All twenty are reserved all the same.

**A third collision, found while checking the ranges that were kept:** `data/espers_asm.py` `equipable_mod` (in every seed) stores the character the skills menu shows at `$1CF8` (8 bit) and reads it 16 bit, so `$1CF9` is its high byte. Shops 5 and 6 were on those two: opening the esper list overwrote shop 5's bits, and anything bought in shop 6 made the esper equip check index garbage. The SwdTech range now starts at `$1CFA`. The other two ranges (`$1E1D-$1E3F`, `$1FF7-$1FFD`) have no reference in the C0 to C3 disassemblies or in WC (the `$1FF9,X` hits in bank C2 are battle RAM, X from 8).

What the broken seeds did, by shop (ids as in a build's tracking table; 76 shops are limited): shops 5 and 6 on `$1CF8`/`$1CF9` (esper menu); 53-57 on `$1DC9-$1DCD` (harmless today); 58 on `$1DCE` (formation interchanges); 59-64 on `$1DD6-$1DDB` (bosses and dragons: a purchase set a defeated bit, so `battle/check_dragon_boss.py` did not count that boss when it fell, and an objective on it was met by shopping; a defeat marked a slot sold); 65 on `$1DDC` (harmless). After the fix the table runs `$1CFA` to `$1E3A` with no byte in a reserved range, in `-sli`, `-ruin` and `-drdc -sli` builds; a seed without `-sli` is byte-identical.
