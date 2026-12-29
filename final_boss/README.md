# Final bosses

`-fb VALUE` (`--final-boss`) chooses who the last tier of the final battle is.

| Value | Final boss |
|-------|------------|
| `kefka` | Final Kefka, the default. `-fb kefka` is dropped from the flag string |
| `ultimaro` | [Ultimaro](#ultimaro): a giant Umaro, fast and aggressive |
| `uncleulty` | [Uncle Ulty](#uncle-ulty): a giant Ultros who seizes characters and piles on statuses |
| `grampaluma` | [Grampaluma](#grampaluma): a giant Dadaluma, fast, with thrown weapons and two ChromeFists |
| `kingpug` | [King Pug](#king-pug): a giant Pug who walks up to the party and cleaves |
| `czardragon` | [CzarDragon](#czardragon): the game's unused boss, a mage with all eight elements |
| `juggernaut` | [Juggernaut](#juggernaut): a giant TunnelArmr, armored, who punishes magic and burns MP |
| `negarapa` | [Negarapa](#negarapa): a giant Nerapa: Condemned, instant death and HP fractions |
| `atmorpheus` | [Atmorpheus](#atmorpheus): big brother of AtmaWeapon, high defenses, many weaknesses, and attacks that hurt him too |
| `random` | One of the above, at random. The spoiler log names it |
| `randomx` | One of all of them at random, those of the extended catalog below too. The spoiler log names it |
| `darkunicorn` | [Dark Unicorn](#dark-unicorn), from the [extended catalog](#extended-catalog): never `random`'s, only `randomx`'s |
| `stareater` | [Star Eater](#star-eater), from the extended catalog too: it calls Spirits that heal it |
| `reactorex` | [Reactor EX](#reactor-ex), from the extended catalog too: it has to be kept under attack |
| `kijin` | [Kijin](#kijin), from the extended catalog too: it marks one of the party and its attacks are on that one |
| `number060` | [Number 060](#number-060), from the extended catalog too: it dies without MP, and what it casts costs it twice |
| `ctrlaltdel` | [CTRL/ALT/DEL](#ctrlaltdel), from the extended catalog too: three monsters that have to die of the same action |
| `ziegfried` | [Ziegfried](#ziegfried), from the extended catalog too: a giant Siegfried, all blows, with eight in one turn |

`-fbhm` (`--final-boss-hard-mode`) gives the boss his hard mode, a harder version of the fight kept for those who want it. [Atmorpheus](#hard-mode--fbhm), [Juggernaut](#hard-mode--fbhm-juggernaut) and [King Pug](#hard-mode--fbhm-king-pug) have one; for the others, and without `-fb`, the flag changes nothing in the fight (it is still part of the flag string, so the seed differs).

## Learning who the final boss is

Two ways for a seed to let the player find out before the fight. Both work with `-fb random` and `-fb randomx`.

**The hint.** With `-fb`, the man on the first floor of the Fanatics' Tower sells his Secret Book for 100000 GP: he tells who the final boss is ("Atop Kefka's Tower waits someone who ain't Kefka… …they call him Kijin."; for Kefka, including a random boss that came out as Kefka, he says so) and hands over the Secret Book, the rare item that says the same. **As he is paid the game is saved to all three files**, where the party stands, with the menu's save sound, so the price cannot be had back by loading a file; he says so before the choice. With `-nosaves` nothing is saved. Whoever has the Secret Book, bought from him or from an objective, is told again for nothing.

**The Secret Book.** An objective result, `Secret Book` (result 76; for example `-oa 76.1.1.2.1.1` gives it for recruiting one character), puts the rare item "Secret Book" in the Rare items menu. Its description is a line from the book, in quotes, that names the final boss: “Atop Kefka's Tower waits… / Atmorpheus”, or “Atop Kefka's Tower waits… / Kefka! Who did ya expect?” when it is Kefka (with or without `-fb`). A random result is never the Secret Book. It is the game's "Books" item, which the randomizer never gives (`objectives/results/secret_book.py`).

## What every boss shares

Every boss is final Kefka's enemy made over: his HP (62000), level (71), stats and elements (he nullifies poison) unless a section says otherwise. Like him, every boss is protected from instant death, so fractional attacks miss him too. Only CzarDragon keeps Kefka's Fallen One, Meteor and Ultima.

## Reading a battle program

- Each turn the boss does the first thing, from the top, whose condition is true.
- A numbered list is one turn per entry, in order, then again from the first.
- `A / B / C` is one of the three, 1/3 each (a name written twice is 2/3). "Then" is a second action in the same turn.
- HP conditions are percentages of full HP. The boss changes list as soon as his HP crosses one, in either direction, and the new list starts at its first entry.
- **First turn** entries happen as the boss appears, before the party can act. His wait then starts over, so the party has time to act before his next (how many characters do depends on their speed against his).
- **When hit** entries are counters. Unless a section says otherwise they are skipped while the boss charges up and in the turn after the charged attack.
- **Train** is final Kefka's: it blinds and mutes the whole party and does no damage. **HyperDrive**, under whatever name a boss gives it, also saps. "nothing" is a turn or a choice with no action.
- Battle is the boss's plain attack. His *special* is a blow at 4x Battle, lowered by defense like any blow.
- When a boss dies he gets the final death animation and every other enemy goes with him.
- **Sketch** lines name what sketching the boss does (both of the two outcomes): his strongest attack that damages him. How hard it hits depends on the sketcher: the game uses the sketcher's level, and with `-scis` their vigor or magic power too.
- With `-sfb` and ability scaling (`-ase`, `-asr`), the game's own spells in a program are scaled as final Kefka's are. Attacks made for a boss are not.

**Keep the programs current.** When a script changes, change it here: this file should always match the game. Write amounts as decimals or fractions (1.2x, 1/3) and every turn as its three choices.

---

## Ultimaro

Umaro at 2x size.

- **Stats:** +5 levels, 1.2x speed.
- **Elements:** absorbs ice and fire, nullifies bolt, weak to poison (Poison and Bio do double damage).
- **Statuses:** Safe, Shell, Haste, Regen, Slow, Seizure and Poison can be set on him, so the party can slow, sap or poison him and Dispel removes his cherry buffs. Each U'ghaaaa cures his poison.
- **Sketch:** Yeti Punch.

### Battle program

**Below 13% HP:**
1. "Yeti used a Green Cherry!": he gains Safe, Shell, Haste and Regen, and charges up
2. U'ghaaaa
3. N. Cross / Jump / Jump

**At 53% HP and below:**
1. "Yeti used a Green Cherry!": he gains Safe, Shell, Haste and Regen, and charges up
2. U'ghaaaa
3. Yeti Punch / Ice 3 / Enrager, then Yeti Punch / Battle / Battle
4. Enrager / Yeti Punch / Jump, then Yeti Punch / Jump / Battle

**Above 53% HP:**
1. Ice Age
2. Battle / Battle / Yeti Punch
3. Storm / Enrager / Yeti Punch
4. Battle / Battle / Yeti Punch
5. Ice 3 / Battle / Yeti Punch
6. Battle / Battle / Yeti Punch
7. Surge / Battle / Yeti Punch

**When hit:**
- Below 17% HP, when damaged: nothing / Battle / Ice Age
- Below 49% HP, when damaged: nothing / Battle / Yeti Blast

### Attacks

- **Ice Age** (new): ice on the whole party at Ice 3's power, with Absolute 0's animation. After its damage, the characters still alive are taken in a random order: the first is never frozen, the second is frozen 1/3 of the time, the third 2/3 of the time and the fourth always. So a lone survivor is never frozen and there is always one who is not. Protection from Freeze still prevents it.
- **Yeti Punch**: his special, shown as Umaro's.
- **Yeti Blast**: HyperDrive, in white.
- **U'ghaaaa**: Goner, in blue. A green cherry appears as he charges up. It takes Poison off him.
- **Enrager**: Bserk on the whole party; not stopped by Reflect or Runic. Its hit rate is 50 (a third of the Bserk spell's 150): each character is rolled for separately, a coin flip to be berserked, reduced by a factor of `MBlock/128`. That is 50% x (1 - MBlock/128): about 42% at MBlock 20, 30% at MBlock 50, 11% at MBlock 100. It is a magic attack, so Image and the back row do not help, and a character protected from Berserk is never affected.
- **Jump**: he lands 2 to 4 times, as with a Dragon Horn.
- **N. Cross**: the game's; freezes, no damage.
- The cherry's buffs stay until dispelled, and each new cherry sets them again. His Regen heals about 240 a tick.

---

## Uncle Ulty

Ultros at 2x size.

- **Stats:** +5 levels, 0.9x magic defense (122), 65535 HP.
- **Elements:** absorbs water.
- **Sketch:** Tentacle, his special.

### Battle program

**Every turn, before the turn's own entry** (on a timer of his own; a unit is about 2 seconds):
- Holding a character, timer past 10: Discard.
- Holding no one, timer past 8: Seize a character who is slow, or Entwine if none is.

**Below 13% HP:**
1. "Gwee-hee-hee...", "It's my special recipe!", and he charges up as a shrimp appears
2. Gumbo
3. Tsunami

**At 53% HP and below:**
1. "Gwee-hee-hee...", "It's my special recipe!", and he charges up as a shrimp appears
2. Gumbo
3. Tentacle / CleanSweep / Imp Sonata, then Tentacle / nothing / nothing
4. Water Edge / Tentacle / Imp Sonata, then Tentacle / Tentacle / nothing

**Above 53% HP:**
1. Tsunami
2. Battle / nothing / Tentacle
3. Fire 3 / El Nino / Tentacle
4. Battle / nothing / Tentacle
5. Ice 3 / Water Edge / Tentacle
6. Battle / nothing / Tentacle
7. CleanSweep / nothing / Tentacle

**When hit:**
- Below 17% HP, when damaged: Ink Blast, then Ink Blast
- Below 49% HP, when damaged: nothing / Battle / Ink Blast

### Attacks

- **Tsunami** (new): water on the whole party at 2x CleanSweep's power. Each target becomes an imp or slow, 1/2 each; one protected from the status rolled gets the other.
- **Entwine**: slows the whole party.
- **Seize**: takes a slowed character out of the battle, held on his raised tentacle. They cannot act or be targeted, and are drained for about 370 HP a tick (6x the Tentacles' drain), which heals him, until he Discards them. He holds for 20 to 27 seconds and keeps taking his turns meanwhile.
- **Tentacle**: his special, shown as the Tentacle attack.
- **Ink Blast**: HyperDrive in black; it blinds as well as sapping.
- **Gumbo**: Goner in blue and black. It blinds everyone it hits and may muddle each (hit rate 65 against magic block).
- **Imp Sonata**: Imp on the whole party at a hit rate of 110; not stopped by Reflect or Runic. It turns an imp back.

---

## Grampaluma

Dadaluma at 1.21x size, in purple, with two ChromeFists he calls in.

- **Stats:** 1.2x speed, 0.8x battle power.
- **Elements:** weak to fire and poison (he cannot be poisoned).
- **Statuses:** Slow, Haste, Image and Reflect can be set on him.
- **Sketch:** Tiger Claw, his special.

### Battle program

**Every turn, in addition to the lists below:**
- Timer above 30 (about a minute) and both ChromeFists dead or gone: he whistles and calls in two. They are not there at the start.
- Once, below 25% HP: X-Potion / X-Potion / Potion, 3 times, then Safe on himself. This usually takes him back above 53% HP, and his list changes with it.
- Once, after 4 hits by Fight: he throws a Wing Edge at a random character.
- Once, after 4 hits by Magic or X-Magic: he throws a MithrilKnife at a random character and jumps. This one uses his turn.

He has no opening attack: his first turn is the first entry of his list.

**Below 13% HP:**
1. "Friends! Lovely to see you.", and he charges up
2. Chi Shock
3. MithrilKnife, then Jump / MithrilKnife / Shadow Edge

**At 53% HP and below:**
1. "Friends! Lovely to see you.", and he charges up
2. Chi Shock
3. Tiger Claw / MithrilKnife / Time Warp, then Sweep / Eye Gouge / Throat Jab
4. Battle / Tiger Claw / Jump, then MithrilKnife / Sweep / Battle

**Above 53% HP:**
1. Battle / Eye Gouge / Sweep
2. MithrilKnife / Throat Jab / Tiger Claw
3. Battle / Sweep / Tiger Claw
4. Eye Gouge / Throat Jab / Sweep
5. Battle / Eye Gouge / Tiger Claw
6. Sweep / Throat Jab / Tiger Claw

**When hit:**
- By Fight, or by Magic or X-Magic: the hit is counted for the throws above (always, and the entries below still apply).
- Below 17% HP, when damaged: Shadow Edge / Time Warp / Rflect
- Below 49% HP, when damaged: nothing / Battle / Time Warp

**ChromeFist, each turn:** throws a Dirk at a random character (1/2), or Battle twice (1/2).

### Attacks

- **Tiger Claw**: his special.
- **Eye Gouge** and **Throat Jab**: weak physical blows on one character (0.33x Tentacle's power) that blind and mute. They roll like any blow: dodgeable, taken by Image, and they miss a character with Clear.
- **Sweep** (new): non-elemental magic on one character (about 1750 at magic defense 100) that saps. It cannot be dodged or reflected, goes through Image and removes Clear. It also **interrupts** its target: their queued action is dropped, their wait starts over, and an open menu closes.
- **Chi Shock**: Goner; also saps.
- **Time Warp**: Slow 2 on the whole party (hit rate 150; not stopped by Reflect or Runic) and Haste on every enemy.
- **MithrilKnife**, thrown: about 6200 to 6900 to a defense of 150.
- **Shadow Edge**, thrown: gives *him* Image, as it does in the party's hands.
- **Rflect**: on himself.
- **Jump**: 2 to 4 landings, as Ultimaro's.

### ChromeFists

The Scrapper's stats with the Iron Fist's looks in dark chrome, at 3500 HP, level 38 and evade 60; an enemy of its own (382), so Scrappers elsewhere are unchanged. Speed 37, defense 125, magic defense 145, absorbs poison. They start with Haste. Death, Image, Slow, Haste, Reflect and Regen can be set on them; they are protected from every other status.

---

## King Pug

Pug at 3x size, crowned, drawn from a later release's sprite.

- **Stats:** 1.15x speed, 1.2x battle power, 65535 HP.
- **Elements:** set by his Polar Ward, which is his first turn: weak to one of fire, ice, poison and pearl, he absorbs the other of its pair (fire and ice, poison and pearl) and takes half damage from the six others. Damage with no element is whole.
- **Not floating:** earth attacks hit him (final Kefka floats for good).
- **Sketch:** Cleaver.

### Battle program

He walks up to the party as the Pugs do: every turn in the lists below ends with a step forward (8 pixels).

**Each turn, first:** if he has taken **6 steps** (4 at 53% HP and below, 3 below 13%), or more, his whole turn is **Cleaver** and he returns to his starting place with no steps. If his HP drops while he is further along than the new limit, his next turn is the Cleaver.

**First turn:** Polar Ward, as he appears: he has a weakness from the start.

**Grudge Ray, once:** the first turn in which his HP is at 53% or below he charges up ("......", and his lantern lights up), and his next turn is Grudge Ray. While he charges up he answers no hit, Polar Ward included, and does not step. This comes before the Cleaver.

**Below 13% HP** (3 steps):
1. Weakness spell, then Stab / Slow 2 / Stop
2. Stab, then Stab / Train / Stop
3. Weakness spell, then Stab / Slow 2 / Stop

**At 53% HP and below** (4 steps):
1. Stab / Life Mine / Lullaby, then Stab / Battle / nothing
2. Weakness spell, then Stab / Battle / nothing
3. Stab / Train / Slow 2, then Stab / Battle / nothing
4. Weakness spell, then Stab / Battle / nothing

**Above 53% HP** (6 steps):
1. Battle / Slow 2 / Stab
2. Weakness spell
3. Battle / Stop / Stab
4. Battle / Life Mine / Stab
5. Weakness spell
6. Battle / Lullaby / Stab

Every list has the Weakness spell twice, for sure: it is how he gives his weakness away, and a party that reads it can hit it with magic.

After a Cleaver his list starts again at its first turn. When his HP crosses into another list he keeps his steps.

**When hit** (not while he charges up for Grudge Ray):
- Damaged by an attack of the element he is weak to, or by a spell with no element cast with Magic or X-Magic (Flare, Ultima): Polar Ward, and nothing else below. An attack he halves or absorbs does not change him, nor does a blow with no element. A weapon's spell counts by its element: Illumina's Pearl changes him when he is weak to pearl; Ragnarok's Flare, which has no element and is not cast as magic, does not.
- Below 17% HP, when damaged: Life Mine, then nothing / Life Mine / Lullaby
- Below 49% HP, when damaged: nothing / Battle / Life Mine
- At 49% HP and above, when damaged: nothing / Battle / Battle

### Attacks

- **Cleaver** (new): 9999 to one character, whatever the defenses. It cannot be dodged and goes through Image; as a blow it misses a character with Clear.
- **Stab**: his special.
- **Grudge Ray**: Goner in green and gold, and a grudge by level. Each character loses (2 x level / 100) of their current HP, whatever their defenses, and is always left with at least 1 HP (so from level 50 it leaves exactly 1). Of the living characters, the one of the highest level is stopped and all the others are slowed; a character alone is slowed, not stopped. Ties go to the earlier party slot. No roll; only protection from the status prevents it.
- **Life Mine** (new): the target's experience / 85 to one character, whatever the defenses: 803 at level 30, 1931 at 40, 2762 at 45, 3802 at 50, 6606 at 60, 9999 from 69. It passes a character's unboosted HP at about level 50.
- **Polar Ward** (new): shown as WallChange is. He becomes weak to fire, ice, poison or pearl (never the one he is weak to already), absorbs the other of its pair and takes half damage from the six others. The game's WallChange, which MagiMaster, Number 024 and Master Pug cast, is as it was.
- **Weakness spell**: the spell of the element he absorbs, which gives his weakness away: Ice 3 when he is weak to fire, Fire 3 for ice, Pearl for poison, Bio for pearl. Reflected, it heals him.
- **Lullaby**: Sleep on the whole party at a hit rate of 90; not stopped by Reflect or Runic.
- **Stop** (one character) and **Slow 2** (whole party): the spells.

### Hard mode (`-fbhm`): King Pug

As he was before playtesters asked for a way to use magic against him and for time before Grudge Ray. He does not float here either. What differs from the above, besides his turns:

- He never charges up, so he answers every hit.
- Grudge Ray stops the two highest levels and slows the next; a fourth is left alone. The lowest is never stopped (two characters: stop and slow; one: slow).
- He absorbs water until his first WallChange, and has no weakness until then (the Weakness spell is Battle).
- WallChange is the game's: weak to one of the eight elements, he absorbs another and takes nothing from the other six. He casts it when damaged by an attack with any element.
- The Weakness spell is Master Pug's for each element (fire: Ice 3, ice: Fire 3, bolt: Aero, poison: Pearl, wind: Bolt 3, pearl: Bio, earth: CleanSweep, water: Quake).

**First turn:** "......", his lantern lights up, and Grudge Ray, before the party can act. It does not come again.

**Below 13% HP** (3 steps):
1. Stab, then Stab / Train / Stop
2. Stab, then Stab / Train / Stop
3. Stab, then Stab / Train / Stop

**At 53% HP and below** (4 steps):
1. Stab / Life Mine / Lullaby, then Stab / Battle / Battle
2. Train / Stab / Stop, then Stab / Stab / Battle
3. Stab / Life Mine / Slow 2, then Stab / Battle / Battle
4. Train / Stab / Lullaby, then Stab / Stab / Battle

**Above 53% HP** (6 steps):
1. Battle / Slow 2 / Stab
2. Weakness spell / Train / Stab
3. Battle / Stop / Stab
4. Life Mine / Train / Stab
5. Battle / Slow 2 / Stab
6. Stop / Lullaby / Stab

---

## CzarDragon

The game's unused boss, with the sprite a later release gave him.

- **Stats:** 1.2x speed, 0.9x defense (105), 1.2x magic defense (162), 1.15x magic power (9).
- **Elements:** half damage from fire, ice and bolt; absorbs wind. Unlike Kefka he takes poison damage.
- **Sketch:** Ultima.

### Battle program

**First turn:** Fallen One. It does not come again.

**Below 13% HP:**
1. "Mwa ha ha... Prepare yourselves!", and he charges up as his eye flashes and fire leaves his nostrils
2. Megiddo
3. Meteor

**At 53% HP and below:**
1. "Mwa ha ha... Prepare yourselves!", and he charges up as his eye flashes and fire leaves his nostrils
2. Megiddo
3. Merton / N. Cross / Terror, then Giga Volt / Bio Blast / Flare
4. Aero / Quake / Terror, then Pearl / El Nino / Royal Claw

**Above 53% HP:**
1. Fire 3 / Ice 3 / Bolt 3
2. Battle / Flare / Royal Claw
3. Bio / Aero / Quake
4. Battle / Train / Flare Star
5. Pearl / El Nino / Train
6. Battle / Aqua Rake / Royal Claw

**When hit:**
- Below 17% HP, when damaged: nothing / Battle / Ultima
- Below 49% HP, when damaged: nothing / Battle / HyperDrive

### Attacks

- **Royal Claw** (new): takes 7/8 of one character's current HP. A physical blow: dodgeable, taken by Image, misses Clear. Like every fractional attack it misses a character protected from instant death, and never kills on its own.
- **Megiddo**: Goner; it also sets one random status on each target: Dark, Poison, Imp, Mute, Muddle, Sleep, Slow or Stop.
- **Terror**: Drain on the whole party at a power of 150 (about 1400 from each of four at magic defense 100). Not dodged, not stopped by Reflect or Runic. He gains what they lose.
- **His elements**: Fire 3, Ice 3, Bolt 3, Bio and Pearl (one character); Aero, El Nino, Aqua Rake and Bio Blast (whole party; Bio Blast poisons and saps); Quake and Merton (both sides: Quake misses him, since he floats, and Merton heals him); N. Cross (freezes); Giga Volt.
- **Flare**: one character, ignores magic defense. **Flare Star**: fire on the whole party for 80 x the target's level, shared among those hit.

---

## Juggernaut

TunnelArmr at 1.33x size, in chrome.

- **Stats:** 1.75x speed (126), 2x magic power (16), 1.8x defense (211), 0.75x magic defense (101).
- **Elements:** weak to bolt and water.
- **Statuses:** Image, Clear, Reflect, Safe, Shell, Regen and Seizure can be set on him, by the party or by his own TekBarrier and MirrorCast. Because he can be made Clear, the vanish/doom fix is on for his seeds whether `-fvd` is set or not.
- **Sketch:** Flare Star.

### Battle program

**First turn:** Launcher.

**Below 13% HP:**
1. "MagiTek engine going critical!", and he charges up
2. Soul Flare, and he gains Shell
3. Crush, then Crush

**At 53% HP and below:**
1. "MagiTek engine going critical!", and he charges up
2. Soul Flare, and he gains Shell
3. Drill / Flare Star / MirrorCast, then Drill / WaveCannon / Giga Volt
4. Shrapnel / Drill / MirrorCast, then Drill / Launcher / Grav Bomb

**Above 53% HP:**
1. Battle / Schiller / Drill
2. Atomic Ray / Launcher / Drill
3. Shrapnel / Grav Bomb / Drill
4. Shrapnel / Launcher / Drill
5. Battle / Giga Volt / Drill
6. Diffuser / WaveCannon / Drill
7. Launcher

**When hit:**
- By Dispel: nothing at all, and no TekBarrier after it. Dispel is not reflected, so it takes his Reflect off and a spell can follow.
- By any other Magic or X-Magic, a Lore or an Esper, even while he charges up: TekBarrier if he has no Reflect, otherwise Crush / nothing / nothing. Nothing else below.
- Below 17% HP, when damaged: nothing / Battle / Blaster
- Below 49% HP, when damaged: nothing / Battle / Crush

### Attacks

- **Drill** (new): a blow on one character at half his Battle's power that ignores defense (3300 to 3650). Dodgeable, taken by Image, misses Clear; the back row and Safe halve it. Shown as TunnelArmr's Drill.
- **Crush**: HyperDrive (about 5900 to 6700 at his doubled magic power, ignores defense, saps), shown with the white burst of Yeti Punch.
- **Soul Flare**: Goner at a power of 180. It takes HP equal to twice the MP it burns, and no more than twice the MP the target has: 300 MP means 600 HP and 300 MP lost, 0 MP means nothing. The limit matters up to about 900 MP.
- **TekBarrier**: Safe and Reflect on himself. While he has Reflect, reflectable spells bounce to the party and a bounced spell does not trigger his counter.
- **MirrorCast**: he casts the esper a random character has equipped, with his own stats and from his side. Buffing espers buff him; Golem gives him a 9999 HP wall against physical attacks; with Palidor he jumps. With no esper to cast it is Diffuser; Ragnarok is never cast.
- **Launcher**: several strikes, each taking half the current HP of whoever it hits. Never kills; misses those protected from instant death.
- **Grav Bomb**: half of one character's current HP; misses those protected from instant death.
- **Blaster**: instant death for each character it hits (hit rate 70 against magic block); misses those protected.
- **Schiller**: blinds the party.
- **Spells**, at magic defense 100: Shrapnel 3700 to 4100 and Giga Volt 3400 on one character; WaveCannon 1850 and Diffuser 1000 on each of four. Atomic Ray is fire on the whole party; Flare Star as CzarDragon's.

### Hard mode (`-fbhm`): Juggernaut

As he was before playtesters found him too hard on spell casters. The only difference is what he does when hit by a spell:

- By Magic, X-Magic, a Lore or an Esper, always, even while he charges up: TekBarrier if he has no Reflect, otherwise Crush, every time. Dispel is answered as any other spell: he puts his Reflect back with TekBarrier at once.

---

## Negarapa

Nerapa at 1.75x size, drawn from a later release's sprite. Death on a clock: her attacks kill outright or take a fraction of HP.

- **Elements:** absorbs fire; weak to ice and pearl.
- **Stages:** at 60% and 25% HP, where the others' are 53% and 13%.
- **Sketch:** Demon Whip, her special.

### Battle program

**First turn:** Condemned on each of the party.

**Below 25% HP:**
1. "Mwa-ha-ha... You think...", "...I'm going to let you escape?", the skull, and Last Rites
2. Flare Star

**At 60% HP and below:**
1. "Mwa-ha-ha... You think...", "...I'm going to let you escape?", the skull, and Last Rites
2. Quartr / Fire 3 / X-Zone, then Demon Whip / Doom / nothing
3. Merton / Quartr / Battle, then Flare / nothing / nothing

**Above 60% HP:**
1. Fire 3 / S. Cross / Demon Whip
2. Battle / Demi / nothing
3. Fire 3 / Doom / Demon Whip
4. Battle / Roulette / nothing
5. S. Cross / Demi / Demon Whip
6. Battle / Doom / nothing

**When hit** (always: she never charges up):
- Below 17% HP, when damaged: Doom / Calmness / Demon Whip, then Doom / Demon Whip / Battle
- At any other HP: Demon Whip / Battle / nothing

### Attacks

- **Condemned**: a count over the character's head; Doom is cast on them when it reaches 0. In her battle it starts at **8 + (0 to 10) + stamina / 4**: 20 on average, 12 to 22 for Strago (stamina 19) and 19 to 29 for Umaro (46). A count is about 2 seconds, and Haste and Slow change its pace. A character who dies and is raised is no longer condemned.
- **Last Rites**: Goner; it also sets Condemned on anyone it hits who is not condemned and not protected from instant death. The count of one who is condemned already goes on as it was. A skull appears just before it; there is no turn of charging up.
- **Demon Whip**: her special, shown as a red lash.
- **Calmness**: the blow of Sleep (Kefka's last tier): no damage, it kills. Physical: it rolls against evasion and Image and misses Clear; protection from instant death stops it.
- **Demi** takes 1/2 of the target's current HP; **Quartr** takes 3/4 from the whole party. Neither kills.
- **Doom**, **X-Zone** (whole party) and **Roulette** (whoever its cursor stops on; she is protected) kill anyone not protected from instant death.
- **S. Cross**: fire on the whole party. **Merton**: fire and wind on both sides; it heals her. **Flare Star**: as CzarDragon's. **Flare**: one character, ignores magic defense.
- **How she is fought:** a Safety Bit or Memento Ring stops Doom, Calmness, X-Zone, Roulette, the fractional attacks and the Doom that Condemned ends in. With two relics each a party cannot protect everyone and keep everything else, so one protected character with Life spells keeps raising the rest.

---

## Atmorpheus

AtmaWeapon's sprite in midnight blue, silver and amber.

- **Stats:** 1.5x defense (176), 1.5x magic defense (202), 0.9x speed (65).
- **Elements:** absorbs bolt; nullifies pearl; half damage from fire; weak to earth, water, wind and poison. For an attack with more than one element the game uses the first that applies of absorbed, nullified, halved, weak: fire and wind together (Merton) do him half damage, not normal.
- **Statuses:** permanent Reflect; Seizure can be set on him. He does not float, so Quake hits him, his own included.
- **Sketch:** Quake, which he is weak to. It hits the party as well.

### Battle program

**Opening move** (once, on his first turn after he appears, so the party acts first): Quake, which hits him too, then Blow Fish on each character the Quake did not harm (one who floats, or who absorbs or nullifies earth). If the Quake harms everyone there is no Blow Fish at all.

**Below 13% HP:**
1. "Vast cosmic energy focused!", and he charges up, glowing white. The wait after this turn is half his usual one
2. Empower
3. Despoil / Quasar / Flare
4. Meteo / Raid / Quasar

**At 53% HP and below:**
1. Meteo / Quake / Despoil
2. Merton / Quake / Quartr
3. "Vast cosmic energy focused!", and he charges up, glowing white. The wait after this turn is half his usual one
4. Empower
5. Ravage / Despoil / Quake

**Above 53% HP:**
1. Bolt 3 / Revenger / Ravage
2. Ravage / Despoil / Merton
3. Ravage / Revenger / Water Edge
4. Despoil / W Wind / Flare
5. Bolt Edge / Revenger / Ravage

Once he has charged up, his next turn is Empower whatever his HP are by then: damage (or his Regen) that takes him across 13% or 53% between the two does not start the new list first. After Empower he goes on from the entry after it if he is still in the list he charged in. If the charge was in the 53% list and he is below 13% after Empower, he goes on with the last list's two attack turns before charging again. Healed from below 13% into the 53% list, he starts it at its first entry.

**When hit** (not while he charges up for Empower, nor until Empower has been shown):
- Below 13% HP: Ravage / Quake / Battle
- At 53% HP and below: Ravage / Despoil / Battle
- Above 53% HP: nothing / nothing / Ravage

### Hard mode (`-fbhm`)

As he was before he was made easier, except that Empower keeps its text, glow and Mind Blast animation:

- Empower is not charged up: the text, the glow and Empower are one turn, and he answers hits all the while.
- Both lower lists start with Empower. Below 13% HP: Empower, then Despoil / Quasar / Flare, then Meteo / Raid / Quasar. At 53% HP and below: Empower, then Meteo / Quake / Despoil, Merton / Quake / Quartr, Ravage / Despoil / Quake.
- So an Empower below 13% HP, which takes him back above it, is followed by another on his next turn.

Everything else (stats, counters, opening move, the list above 53%) is the same.

### Attacks

- **Ravage** (new): 2000 to one character, whatever the defenses, and 2000 to himself.
- **Despoil**: HyperDrive at a flat 3000, whatever the defenses, and 3000 to himself; it saps its target.
- The recoil of Ravage and Despoil is real damage: he can die of it, on his own turn or in a counterattack, and gets the final death either way. So do his own Quakes and Merton.
- **Empower**: Goner's place in his script, shown as Mind Blast. Charged up as AtmaWeapon charges up: a text ("Vast cosmic energy focused!"), and he glows white until he strikes. The charge is half a turn: the wait between it and Empower is half his usual one. Each of the party loses 1/2 of their *maximum* HP and is poisoned; he gains 6666 HP and Regen. Below 13% HP one Empower takes him back above it, into the list for 53% and below, whose Empower is its third turn: he does not use two in a row by his own healing. (He still can by his own recoil: healed to just above 13%, a Despoil or Ravage of his can take him back below it, where the list starts with the charge.)
- **Blow Fish**: 1000, in his opening move only.
- **Quake** and **Merton** hit everyone on both sides, him too. His own Quake takes about 3200 from him and about 1600 from each of a test party; his own Merton about 950 from him (halved for fire) and about 2000 from each of the party.
- **W Wind** takes 15/16 of current HP from everyone on both sides who is not protected from instant death. It is not a wind attack and it misses him.
- **Revenger**: final Kefka's. It takes Clear, Image, Regen, Haste, Shell, Safe, Reflect, Float and Life 3 off the whole party.

---

# Extended catalog

Final bosses that can be asked for by name and are never chosen by `-fb random`; `-fb randomx` draws from them and the roster alike. They are designs from the community, built to their authors' specifications; the rules of thumb the main roster follows (openers, who keeps Meteor and Ultima) are theirs to keep or not.

## Dark Unicorn

`-fb darkunicorn`. The Unicorn esper's own sprite at 2x size, recolored: silver, with a violet mane and tail, strands of gold and a red eye. Little raw damage: chaos through statuses, row and level changes, and the party's own attacks turned on it. Shown in battle as "Dk Unicorn" (an enemy's name is 10 letters).

- **Stats:** final Kefka's, at 0.8x speed (58): it is hasted most of the time.
- **Elements:** none: no weakness, and unlike Kefka it takes poison damage.
- **Statuses:** Poison, Seizure, Slow, Regen, Haste, Safe, Shell, Reflect, Image, Clear and Float can be set on it. It does not float until Dk.Marvels, and nothing of its own gives it Image. The vanish/doom fix is on for its seeds whether `-fvd` is set or not.
- **Sketch:** Delta Hit.

### Battle program

**First turn:** it is Clear from the moment the battle loads it, so it is not seen coming down; then sapped, slow and with Reflect. Rippler on a hasted character if there is one (otherwise a random one), Revenger on the whole party, and Dischord on a random character. Rippler trades statuses: that character takes its four and it takes theirs, so after the opener it usually has none of them.

**Its reflectable spells.** Ice 3, Mute and Muddle are sent back by Reflect. While it has Reflect and is not Clear it casts them on itself, and they bounce to one of the party whatever Reflect that character has. Otherwise it casts them straight at one character, whose own Reflect sends them back at it (Stampede gives the party Reflect). Its Reflect wears off as the game's does; Dk.Marvels gives it back. **Doom is always cast straight at the party**: cast on itself it would miss, as it is protected from death, before its Reflect is asked.

**Above 53% HP:**
1. R.Polarity, then Impale / nothing / nothing
2. Dk.Marvels, then Meteor / nothing / Muddle
3. Doom, then Dischord / R.Polarity / nothing
4. Delta Hit, then Dk.Marvels / Impale / Lifeshaver

**At 53% HP and below:**
1. Stampede
2. L.3 Muddle, then Ice 3 / Meteor / Quartr
3. Dk.Marvels, then ChokeSmoke
4. Stampede / Ice 3 / (R.Polarity, then L.5 Doom)
5. Roulette, then Delta Hit

Turns 4 and 5 of this list, once begun, are finished even if its HP has left that stage.

**ChokeSmoke**, wherever it is in a list, is cast on a dead character. With no one dead it is left out: the rest of the turn is done without it.

**Below 18% HP, once: DeathAegis.** It is its answer to the hit that takes it below 18%: it goes up at once, before the party's next action. (Taken there by something that is not a hit, such as its poison or sap, it raises it on its next turn.) An action that takes it from above 18% to nothing still kills it outright. "The body defies destruction," "yet the soul lies bare..." It loses Reflect and gains Safe and Shell. Its eye turns black, and the battlefield starts to shake as it does while Kefka charges up for Goner. The Aegis stays up for the rest of the battle: healing it back above 18% does not lower it. From then on:
- the attacker takes what the attack would have dealt to it (after its Safe, Shell and defenses; added to anything the attacker was already taking, 9999 at most), and it takes a third of that. Its own sap or poison does it a third as well;
- it is no longer protected from Zombie, Petrify, Death (so anything that kills outright works) or Muddle, and it can be controlled;
- muddled, it uses Delta Hit on itself, which petrifies it: the battle is won.

So it is killed before the Aegis by taking it from above 18% HP to nothing in one action, or under the Aegis by death, petrify, zombie, Muddle, or by outlasting it at a third of the damage.

**With DeathAegis up:**
1. ChokeSmoke, then Impale / Quasar / Frenzy
2. ChokeSmoke, then Frenzy / Delta Hit / Stone
3. Disaster, then Frenzy
4. X-Zone
5. Ultima

**When hit:**
- With DeathAegis up: nothing.
- By the hit that takes it below 18% HP: DeathAegis.
- At 53% HP and below: by Magic, X-Magic, a Lore or an Esper, Mute / Doom / Dischord; by anything else, Revenger / Impale / Dischord.
- Above 53% HP: by Magic, X-Magic, a Lore or an Esper, Dischord / Doom / nothing; by anything else, Impale / nothing / Frenzy.

A spell of its own that the party's Reflect sends back counts as a hit by magic: it answers it.

### Attacks

- **Impale** (new): a blow on one character at 1.5x Battle. Dodgeable, taken by Image, misses Clear. 1/3 of the time it makes a zombie of its target, unless protected.
- **Frenzy** (new): a blow on one character at 2.5x Battle that is not dodged and goes through Image (as a blow it still misses Clear). It berserks.
- **Dk.Marvels** (new, "Dark Marvels"; an attack's name is 10 letters): Regen, Haste, Safe, Shell, Float, Reflect and Clear on itself. Regen and Haste end its Sap and Slow, and its Poison is cured. Its own Reflect does not bounce it.
- **Stampede**: Goner's animation with no charge-up. 666 to each character whatever their defenses, with Reflect, Clear, Slow and Sap. Every dead character rises as a zombie, unless protected.
- **Rippler**, **Revenger**, **Dischord** (halves a character's level), **R.Polarity** (swaps the party's rows), **Delta Hit** (petrifies), **Muddle**, **L.3 Muddle**, **L.5 Doom**, **Roulette**, **ChokeSmoke** (a dead character rises as a zombie), **Stone**, **Disaster**, **Lifeshaver**, **Quasar**, **Ice 3**, **Meteor**, **Quartr**, **Mute**, **Doom**, **X-Zone** and **Ultima** are the game's own.

### Where it departs from its design

- The design asks for the ATB to pause during DeathAegis. It does not: the two lines are shown and the Aegis goes up.
- "Physical" and "magical" counters are told apart by the command it was hit with: Magic, X-Magic, Lore and espers are magical, everything else is physical.
- Sap, Slow and Reflect at the start are set by its script as it appears, not in its data: those in a monster's data are permanent in this game, and Dk.Marvels could not have taken them off. (Clear is in its data: a monster's Clear is not permanent.)
- Stone is on one character, not the whole party as the designer's notes ask. The game aims a monster's attack at everyone only if the attack's own data says so (no enemy of the game casts Stone on the party; Strago can, as a Lore); Stone is also five other enemies' attack, and no attack slot is free for a copy (it uses all three that only final Kefka has, and both unused ones).
- DeathAegis has no animation of its own (the notes suggest a dark red Dispel): with no free attack slot, recoloring Dispel would recolor the party's too. The black eye and the shaking mark it.
- Doom is not bounced off its own Reflect (see above).

## Star Eater

`-fb stareater`. A design from the community, after FlameEater: it calls Spirits, which heal it when they are hurt and not finished off. Its sprite and the Spirits' were drawn for it. Few counters; a last stage that does not end.

- **Stats:** 55000 HP; 1.1x defense (129), 0.9x magic defense (122), 1.1x speed (79). Final Kefka's level.
- **Elements:** nullifies pearl; half damage from fire; weak to water. Unlike Kefka it takes poison damage.
- **Statuses:** Safe can be set on it (its own). It floats, as final Kefka does.
- **Steal:** Ice Shld. **Sketch:** Ultima.

### Spirits

Up to four, in an arc in front of it (FlameEater's formation: it is shown at its sprite's own size, 46x50). 4500 HP, level 39 (not scaled), defense 60, magic defense 130, and final Kefka's power in their Battle. Half damage from pearl, weak to water. They can be petrified, killed outright, muddled, slowed, put to sleep and controlled.

- **Each turn:** Battle 1/2, Scar Beam 1/4, Pearl 1/6, Pearl Wind 1/12. Pearl Wind heals every monster by the Spirit's HP: up to 4500 to Star Eater.
- **Hit while below 3510 HP (78%), and not killed by the hit:** Imploder on Star Eater.
- **Once Star Eater is in its last stage:** Imploder on it, on their next turn.
- **Sketch:** Imploder. **Control:** Pearl Wind, Pearl, Battle, Supernova.

**Calling them.** As it appears, before the party can act, it calls four. After that it calls when one or none is left and about 35 seconds have passed since its last call: 2, then 3, 2, 3, 4, and again from the 2. A call brings in Spirits that are not in the battle, so with one left a call for 4 brings 3. Calling does not cost it its turn. It calls none in its last stage.

### Battle program

**First turn:** it calls four Spirits.

**Below 16% HP (8800), for good: the last stage.** It does not leave it, whatever its HP after.
1. "The light cedes to darkness...": the background dims, and stays dim for the rest of the battle. It charges up (the battlefield shakes), then Flash: the tool's attack, which blinds and damages the whole party
2. Supernova
3. Ultima

Then Supernova and Ultima in turn.

**Below 36% HP (19800), once:** Safe on itself, before its turn's own action.

**At 51% HP and below (28050):**
1. Supernova
2. Pearl / L? Pearl / Starburst
3. Judgment
4. L.4 Flare / Flare / Starburst
5. Meteor / Battle / Grav Bomb
6. (Quasar, then Judgment) / (Judgment, then Battle), one as likely as the other
7. Starburst

Turns 6 and 7, once begun, are finished even if its HP has left that stage.

**Above 51% HP:**
1. Solar Wind, once in the battle, and only if four characters are alive
2. Starburst / Quasar / Battle
3. Judgment / Battle, one as likely as the other
4. Starburst / Pearl / Flare
5. Starburst / Judgment / Flare
6. Starburst / Meteor / Battle

Then again from 2.

**When hit:**
- By Ultima, Meteor or Flare cast as magic (the Magic or X-Magic command), in any stage: the
  same spell. Ultima and Meteor on all the party, Flare at the one who cast it.
  - A weapon's spell (Ragnarok's Flare) is not answered: it comes with the Fight command.
    The command is in the condition because the game remembers the last spell a monster was
    hit with through every later hit that is not a spell, and the last command through none:
    with the spell alone, one Flare had it answer Flare to every hit after.
  - Ultima and Meteor hit the Spirits too, and a Spirit left hurt answers before Star Eater
    does, with Imploder on it: then Imploder is what it was last hit with, and by a Spirit.
    So a Spirit hit by either spell says which in a script variable (`SPIRITS_HIT_BY`), and
    Star Eater answers that first.
  - This is all script: nothing of the battle program is changed for it.
- In the last stage: 1 time in 4 Battle.
- At 51% HP and below: nothing / nothing / Starburst.
- Above 51% HP: nothing / nothing / Battle.

### Attacks

- **Supernova**: Flare Star in white, gold and purple, of the pearl element. As Flare Star, its damage is by its targets' level, shared between them.
- **Starburst** (new): Star Prism's stars in white. 1200 to 3200 to one character, whatever their defenses. It takes off what Dispel takes off, and sets Sleep and Slow 1 time in 3 each. Not dodged; a character's Reflect sends it back.
- **Judgment**: Demi's spheres in cream, on the whole party: each loses a third to two thirds of their current HP, chosen for each. Not dodged, and it hits those protected from instant death too.
- **Solar Wind** (new): BabaBreath in white. It takes one character, chosen at random, out of the battle.
- **Imploder** (the Spirits'): Exploder that heals. The caster's HP to an ally, and the caster dies.
- **Flash**: the tool's attack, cast as a monster's own (for Star Eater it is not barred from hitting characters).
- **Pearl**, **L? Pearl**, **Flare**, **L.4 Flare**, **Meteor**, **Quasar**, **Grav Bomb**, **Ultima**, **Safe**, **Scar Beam** and **Pearl Wind** are the game's own.

**When it dies** the Spirits still in the battle crumble with it, where they are. Those that are not in the battle are not seen.

### Where it departs from its design

- The stages are percentages of its HP, as a script's conditions are: 28050, 19800 and 8800, for the design's 28000, 20000 and 9000. The Spirits implode below 3510, for 3499.
- Starburst is an attack of its own, not its special ("Havoc Wing"): a special is a blow, which could not be sent back by Reflect.
- "35 seconds" is its script timer, which runs at about 1.7 a second and is tested on its turns: a call comes on its first turn after the time.
- After the fifth call the design does not say: here the calls start again from the first (2 Spirits).
- With every Spirit acting, everyone's turns are further apart than against a boss alone: the battle waits while an attack is shown.

## Reactor EX

`-fb reactorex`. A design from the community: Guardian in blue and gold. It has to be kept under attack, whatever the damage: every third turn is CORE FLARE, which is weaker the more often it was damaged since the last one, and after 7 times is an Ultima on itself.

- **Stats:** 65535 HP; 1.2x defense, 1.2x magic defense. Final Kefka's level.
- **Elements:** half damage from ice and pearl; nothing nullified. Unlike Kefka it takes poison damage.
- **Statuses:** Haste, Safe and Reflect can be set on it (its own, from REDLINE), and so can Slow (see the departures). It does not float.
- **Steal:** Megalixir. **Sketch:** Ultima.

### Battle program

**Entrance:** "REACTOR CORE HEATING UP", then ForceField.

**Above 56% HP (36700)**

1. Battle / Megazerk (one character) / Blaster (one character) / Bio Blast (whole party) / Confuser (one character) / Bolt 3 / WaveCannon
2. Net / Battle / Cold Dust / Dischord / X-fer / TekMissile / Shrapnel
3. CORE FLARE

- **Hit:** Tek Laser / Missile / POWER TAP / Battle / FEEDBACK, 1/9 each; nothing 4/9. On who hit it (FEEDBACK on itself).

**At 56% HP or below**

On its first turn there: "REACTOR CORE HAS LOST STABILITY" and the battlefield shakes, until the turn after REDLINE.

1. REDLINE. Skipped when it still has Haste. The count for CORE FLARE starts again with it.
2. POWER TAP, then FEEDBACK
3. CORE FLARE
4. Launcher / FEEDBACK / Shrapnel (whole party) / Entwine / Train
5. POWER TAP / TekMissile / Shrapnel / Bio Blast (whole party) / Blaster (one character) / X-fer / Megazerk (one character) / WaveCannon
6. CORE FLARE

- **Hit:** Schiller / FEEDBACK / Battle / Shrapnel, 1/8 each; nothing 1/2.

### Attacks

- **CORE FLARE** (L.4 Flare's looks): 8500 / (1 + the actions that damaged it since the last CORE FLARE) to each of the party: 8500, 4250, 2833, 2125, 1700, 1416, 1214. Not elemental, not dodged, whatever the magic defense, not split. After 7 actions or more it is Ultima on itself instead. The count starts again either way, and when it casts REDLINE.
- **POWER TAP** (Osmose's looks): takes two thirds of the MP the target has, and Reactor EX gains 3 times that in HP. Not dodged, not for Runic.
- **REDLINE** (TekBarrier's looks): Safe, Reflect and Haste on itself. The next hit that damages it is for 9999, whatever it was.
- **FEEDBACK** (Shell's glow): the next character to damage it takes as much (9999 at most). Not reflected: it is on itself whatever Reflect REDLINE gave it.

### Where it departs from its design

- The second stage is a percentage of its HP, as a script's conditions are: 36700, for the design's 37000.
- The shake stops on its turn after REDLINE, not 3 seconds after it: a script has no such timer between turns.
- An enemy that is protected from Slow is protected from Haste, so for REDLINE's Haste it had to lose both: Slow can be cast on it.
- What counts toward CORE FLARE is each time its script is told it was damaged: once for an action, however many blows it has.

## Kijin

`-fb kijin`. A design from the community: KatanaSoul in black with a red blade. One stage: thirteen turns in order whatever its HP, the last three again and again. It marks one of the party with Targeting+, and its attacks are on that one.

- **Stats:** 65535 HP; 1.2x speed, 1.1x battle power, 0.8x magic defense. Final Kefka's level.
- **Elements:** absorbs poison. No weakness.
- **Statuses:** Haste can be set on it (its own), and so can Slow (see the departures). It does not float.
- **Steal:** Megalixir. **Sketch:** GrandTrain.

### Battle program

A slash separates the choices of a turn, each as likely as the others; a choice in parentheses is two attacks, one after the other. Unless it says otherwise an attack is on the marked character.

**Entrance:** Targeting+.

**Before every turn and every answer:** if the marked character is dead, stone or a zombie, Targeting+ on another (any of those who are not), and then the turn or the answer.

1. Faultline / (Haste on itself, then Battle) / (Battle, then Battle)
2. (Battle, then Battle) / (Shrapnel on the whole party, then Battle) / (Shrapnel, then Battle)
3. Bloodlust / (Bloodlust, then throws an Ashura) / (Bloodlust, then Battle)
4. Ianuki
5. (Shrapnel on the whole party, then Battle) / Faultline / Ianuki / HyperDrive / nothing
6. Throws a Dirk / an Ashura / an Imperial / a Murasame / a Ragnarok
7. Flare Star (as the game aims it) / Ianuki
8. Haste (itself), then Bloodlust
9. (Battle, then Battle) / HyperDrive / throws a Ragnarok
10. Stop, then Blaster
11. GrandTrain (whole party); then Ianuki, with no wait
12. Ultima (whole party); then Ianuki, with no wait
13. Fallen One (whole party), then Meteor (whole party)

After 13 it goes on from 11. In 11 and 12 Ianuki is a turn of its own, which it has as soon as GrandTrain or Ultima is over: when that killed the marked character it marks another first, and Ianuki is for all but the new one.

**Slow or Slow 2 cast on it** (the Magic or X-Magic command; whether or not it takes): Faultline on the caster, and no other answer.

**Hit, and damaged by it** (nothing for a hit that does no damage):

- **By an element** (a spell's or a weapon's): ForceField.
- **By the Magic, X-Magic, Lore or esper command, with no element:** Shrapnel (whole party) / Shrapnel / both, one after the other, 1/6 each; nothing 1/2.
- **By anything else:** Battle 4/11; R.Polarity (who hit it) / Shrapnel / Cold Dust (who hit it) / Bserk (who hit it), 1/11 each; nothing 3/11.

### Attacks

- **Targeting+** (Targeting's looks): marks one of the party. When the marked one dies of a blow (anyone's), it gains that one's most HP with the blow, shown in green on it, and they are no longer marked even if brought back. Not for one with Life 3, who stays marked. One who dies some other way (a countdown, say), or is stone or a zombie, gives it their most HP as it marks another.
- **Faultline** (Magnitude8's looks): earth, power 75, whatever the magic defense. Not for those who float. Its target is in the front row from then on, and is seen to step there.
- **Ianuki**: first, with Raid's looks, everyone but the marked character loses half the HP they have (not those protected from instant death; not dodged). Then Shock Wave on the marked character for all that was lost together, 9999 at most; it cannot miss or be blocked.
- **Bloodlust** (Revenger's looks, in red): Berserk for everyone in the back row, not dodged. Nothing if nobody is.
- **The throws** do damage by the weapon, whatever the defense: Dirk 1020, Ashura 2235, Imperial 3215, Murasame 4313 (up to 63 less, by chance), Ragnarok 9999.

### Where it departs from its design

- The sprite is the game's KatanaSoul at twice its size, as the other final bosses are (the design's 1.1 times was small on the screen), in colors taken from the picture that came with the design. The blade shares two colors with the robe in the game's sprite; it was given two of its own.
- The second part of Ianuki is the game's Shock Wave, shown under Ianuki's name and in red. Any Shock Wave in Kijin's battle is red (a Rage's, say): the color is the battle's, there being no attack slot left for a copy.
- An enemy that is protected from Slow is protected from Haste, so for its own Haste it had to lose both: Slow can be cast on it.
- "Damaged by magic" is by command (Magic, X-Magic, Lore, an esper); every other command's damage is answered as a physical attack's. Damage of an element is answered with ForceField whatever the command.
- A monster's throw at its level kills whatever the weapon. Its throws' damage is set: the part of 9999 that the weapon's battle power (26, 57, 82, 110) is of Ragnarok's 255.
- What it gains from the marked one's death is shown with the blow only when a blow kills them. Otherwise it is shown at its next Targeting+.

## Number 060

`-fb number060`. A design from the community: MagiMaster's sprite, recoloured. It has 4500 MP and dies at 0 MP. Three ways to beat it: damage, burning its MP, or outlasting it while it burns its own.

- **Stats:** 65535 HP, 4500 MP; 1.1x speed, 1.1x magic power, 1.1x battle power, 1.2x defense, 1.1x magic defense, 1.1x evasion (50; 54 in its third stage). Final Kefka's level.
- **Elements:** weak to bolt; nothing nullified or halved.
- **Statuses:** Haste, Slow and Reflect can be set on it.
- **Steal:** Thunder Shld. **Sketch:** Rasp.

### Its MP

- Everything it casts costs it twice: the game's cost, and the same again, shown as a white number on it (not when the attack already shows a number on it, as Oblivion does: it is still taken).
- When it has not the MP for what its script asks, "Need MP" is shown and it dies.
- At 0 MP it dies, whatever took it there: Rasp, Osmose, its own costs, its own Oblivion.

### Stages

By its HP, and its MP for the second; looked at before every turn (as final Kefka's are), so it can go back a stage when healed. A stage's list starts from its first turn when the stage begins.

- **First:** above 55000 HP and above 3500 MP.
- **Second:** 55000 HP or less, or 3500 MP or less. It takes 3/4 of all HP damage (MP damage is as it is).
- **Third:** 35000 HP or less. It takes 1/2 of all HP damage, and its evasion is 54.

**Death Pact**, once in the battle, before its first turn that is not in the first stage. Not a turn.

### Battle program

A slash separates the choices of a turn, each as likely as the others; a choice in parentheses is two casts, one after the other.

**First stage**

1. Fire 3 / Ice 3 / Bolt 3 / Rasp / Flare / Pearl / Meteor / Bio / CleanSweep
2. W Wind / Quake / Quartr / Quasar / Meteor / Aero / Doom / Demi / L.4 Flare / Sour Mouth
3. PhaseShift
4. Fire 3 / Ice 3 / Bolt 3 / Rasp / Flare / Pearl / Meteor / Bio / CleanSweep
5. Oblivion / Merton

- **Hit:** Battle 1/3.

**Second stage**

1. Transience
2. (Rasp, then Rflect on itself) / (Rasp, then Bio) / (Rasp, then Slow) / (Rasp, then Fire 3)
3. Oblivion / Merton
4. (Rasp, then Meteor) / (Fire 3, then Meteor) / (Bolt 3, then Meteor) / (Ice 3, then Meteor)
5. PhaseShift / Merton / Oblivion / Aero / W Wind / Meteor
6. Transience / (Rasp, then Quartr) / Slow 2 / Osmose
7. Quake / Oblivion / Flare

- **Hit:** Battle 1/2.

**Third stage.** Every turn starts with Haste on itself when it has none (10 MP, twice; not reflected), then:

1. Oblivion
2. GrandTrain / Oblivion
3. Sour Mouth / Oblivion
4. Ultima / Oblivion

- **Hit:** Battle 3/4.

### Attacks

- **Oblivion** (254 MP; Merton's looks): water and wind, power 110, on everyone, itself too. Each of the party and it lose 75 to 125 MP as well, a number of their own each. With the cost twice it loses 583 to 633 MP a cast.
- **Transience** (75 MP): Haste on itself (not reflected); then Condemned on each of the party who is not protected from instant death, counting from 15 to 35.
- **Death Pact** (225 MP; Roulette's looks): one of the party, at random. They are undead as with a Relic Ring (not brought back once dead; healing hurts) and have Seizure, which is set again whenever it is taken off, for the rest of the battle. It cannot miss.
- **PhaseShift** (200 MP; Slow 2's looks): on the whole party. One with Haste is stopped or frozen, one chance in two each; one with Slow gets Haste in its place; anyone else nothing. Not dodged; protection from the status itself still holds.

### Where it departs from its design

- The sprite is at the other final bosses' size, not 1.25 times MagiMaster's.
- No Quick is cast in the second stage's second turn: the two spells that would follow it are cast in that turn. A monster under the game's Quick is not something its battle code is made for, and there is no attack slot left for a Quick of its own (so that turn does not cost it Quick's 99 MP twice).
- Transience is shown as Haste's animation, then Condemned's: not Haste and Ether at once. It gives the party no MP (the design's 250 was taken out after playtesting).
- Death Pact has Roulette's animation alone, without Havoc Wing.
- The stages change on its next turn, not at the hit that crosses the line; the lesser damage and the answers go with the stage its turns are in.

## CTRL/ALT/DEL

`-fb ctrlaltdel`. A design from the community: three Veterans, each in colors of its own (DELETE, red, at the top in the middle; CTRL, blue, under it on the left; ALT, pale gold, on the right), each with a script of its own. The Secret Book and the hint name them "CTRL/ALT/DEL".

**They have to die of the same action.** One that dies while another lives is brought back at once by Regenerate, with the HP the living have on average (no more than its own most). When all three die of one action the battle is won.

| | CTRL | ALT | DELETE |
|---|---|---|---|
| HP | 42000 | 31000 | 22000 |
| Magic power | 0.8x | 1.0x | 1.4x |
| Battle power | 0.7x | 0.6x | 1.2x |
| Speed | 0.7x | 0.8x | 1.2x |
| Defense | 1.0x | 1.0x | 1.2x |
| Magic defense | 0.8x | 1.0x | 1.0x |
| Half damage from | ice | bolt | pearl |
| Can be given | Clear, Slow, Haste; and it can be controlled | Muddle, Stop, Clear, instant death | instant death, Slow, Haste |
| Steal | Ice Shld | Thunder Shld | Flame Shld |
| Sketch | OverClock | Slow 2 | Ultima |

Of final Kefka's stats, at his level. All three float. They do not run out of MP (65534).

### Battle programs

A slash separates the choices of a turn, each as likely as the others. No opener. By their speeds CTRL acts about 0.7 times as often as final Kefka, ALT 0.8 times, DELETE 1.2 times.

**CTRL** (its spells for itself or another of the three are on one of the three at random; Haste2, Sun Bath, Harvester and Kitty are on all three)

1. Battle / Haste2 / Safe / Shell
2. Battle / OverClock / Sun Bath / Raid
3. Battle / Harvester / Safe / Vanish
4. Battle / OverClock / Haste2 / Shell
5. Battle / Cure 3 / Shell / Vanish
6. Battle / TekBarrier / Big Guard / Life 3
7. Battle / Kitty / OverClock / Harvester

- **Hit, above half its HP:** Battle 1/4. **At half or below:** Battle 1/6, OverClock 1/6.
- **Controlled:** Battle, OverClock, Haste2, Big Guard.

**ALT**

1. Slow / Rflect (on one of the party)
2. Virite / Muddle
3. Desync / Net
4. Slow 2 / L.3 Muddle
5. Schiller / Desync
6. R.Polarity / Mute
7. Desync / Love Token
8. Megazerk / Demi

- **Hit, above half its HP:** Battle 1/4. **At half or below:** Battle 1/6, Desync 1/6.
- **Muddled:** Desync, Battle, Battle, Slow 2.

**DELETE**

1. S. Cross / WaveCannon / Shock / Battle
2. Meteor / Quasar / Quartr / Battle
3. Execute / Quake / Whump / Battle
4. Flare Star / Meteor / Shock / Battle
5. Execute / Cyclonic / Exploder / Battle
6. Calmness / Meteo / Blow Fish / Battle
7. Rage / Quake / Roulette / Battle

- **Hit, above half its HP:** Battle 1/2. **At half or below:** Battle 3/8, Execute 2/8, Fallen One (one character) 1/8; nothing 2/8.
- **Muddled:** S. Cross, Meteor, Whump, Battle. (Whump misses those who float, as the three do.)

**The eye poke** (each of the three, once)

- **Hit with a quarter of its HP or less, the first time:** Eye Poke, on one of the other two (either, by chance; not one that is dead or muddled already).
- The poked one is muddled, immune or not, and acts at once: one of its four "muddled" attacks (CTRL's are its "controlled" ones), aimed as the muddled aim, at the wrong side.
- When it has acted, the first of the other two to have a turn says "Reboot!" and hits it with Battle before its own turn's action, which ends the muddle as any blow does. Both are given their turns at once for it.
- A blow from the party ends the muddle as well, and then nobody reboots. A muddle the party gave ALT is not theirs to end.

### Attacks

- **Regenerate** (Life 2's looks): the one that died is back, and casts it on itself. It comes back with all its HP, which Regenerate then lowers to the average HP of the others who live, when that is less.
- **OverClock** (CTRL; Haste2's looks, on the other two): the other two can act at once. Nothing for what they have already started. Sketched, it is the party's: the others of the party can act at once.
- **Desync** (ALT; Sand Storm's looks): what each of the party was about to do is dropped, their menus are closed, and their waits to act start over from none.
- **Execute** (DELETE; L.5 Doom's looks): 9999 to each of the party who has an eighth of their most HP or less. Nothing to the others.
- **Eye Poke** (Muddle's looks): Muddle, not dodged, on one of the three. Its target is made able to take it until the muddle is over.
- **Calmness** is DELETE's special attack: Sleep's, from the tier before.

### Where they depart from their design

- The one that died brings itself back, as the last thing it does: not one of the others, as an answer. On the screen it is the same: Regenerate, at once, whenever another of the three lives.
- Regenerate does not look for Life 3 first: one with Life 3 is brought back by it as the game does.
- Desync starts all four waits over from none: the design's two at a quarter are not done (the game starts a wait over from none when it drops what someone was about to do).
- Execute shows nothing on those it spares, not "miss".
- Desync is Sand Storm in white: the sand is a few specks of the screen, so "static" is faint.
- Slow and Haste go together in the game: CTRL and DELETE can be given both (ALT neither). CTRL's own Haste now takes on them.
- Controlled, CTRL's OverClock, Haste2 and Big Guard are for its own side: the other two.
- The sprites are the game's Veteran at its own size, not twice it: a formation's monsters share one sheet of graphics, and three at twice the size do not fit it.
- CTRL is the final boss's enemy: the final death (the three crumble, the battle ends) is its, and is shown where it stands.

## Ziegfried

`-fb ziegfried`. Hans's design (the name is the one the game's impostor Siegfried is known by, from its translation): Siegfried, as large as the screen allows, with the red and blue of his colors the other way round. A fighter with no magic of his own to speak of: blows, his special, thrown skeans, and below half his HP a turn of eight blows.

- **Stats** (the design's own numbers, not parts of final Kefka's): level 77; 64000 HP, 6000 MP; battle power 41 (the design's 53, tuned in playtesting), defense 160, evasion 25, magic power 15 (the design's 25), magic defense 150, magic evasion 25, speed 90.
- **Elements:** none nullified, absorbed or a weakness.
- **Statuses:** Slow can be set on him, and with it Haste (the game ties the two), and Image and Clear (his own, from a Shadow Edge and an Inviz Edge; a spell that kills still misses him when he is clear). He is immune to the rest, as final Kefka is. He is human (a Man Eater's double damage), and does not float.
- **Steal:** Tack Star. **Sketch:** Battle.

### Battle program

A slash separates the choices of a turn, each as likely as the others. No opener.

**At half his HP (32000) or above**

1. Battle / Shrapnel / Battle
2. Battle / SuckrPunch / Shrapnel
3. Battle / SuckrPunch / Knuckles
4. Battle / throws a Shadow Edge / Missile

**Below half his HP**

1. "Ha Ha Ha": he laughs, and does nothing else that turn.
2. Eight Battles in a row, each on one of the party as the game aims it.
3. Knuckles / HyperDrive / Shrapnel
4. Throws a Fire Skean / a Bolt Edge / a Water Edge
5. Knuckles / Missile / TekMissile
6. SuckrPunch / throws an Inviz Edge / throws a Shadow Edge

After 6 he laughs again.

- **Hit, below 38% of his HP (24320):** throws a Tack Star / Knuckles / Battle, on who hit him. Nothing above that.

### Attacks

- **Battle** looks and sounds as the blows of the Phantom Train's Siegfried do (the one who laughs and then has eight at once): a slash.
- **Knuckles** is his special: a blow of 4 times Battle's damage, with the looks of the other Siegfried's special.
- **SuckrPunch**: a weak blow (about 2/5 of his Battle's damage: its power is the least there is; it can be dodged) that muddles.
- **A thrown Shadow Edge** gives him Image: the next blow at him misses. **A thrown Inviz Edge** makes him clear: blows miss him until magic hits him, which cannot miss then.
- **The thrown Tack Star** does 7387 to 7450, whatever the defense: a monster's throw at his level is a kill whatever the weapon, so its damage is set (the part of 9999 that its battle power, 190, is of the strongest weapon's 255, as Kijin's throws are).
- **HyperDrive** is the game's.

### Measured

With the playtest's battle flags, a party whose HP was held at 9999, and its defense and magic defense set to three sets of armor:

| | Light (100 / 70) | Middle (150 / 100) | Top (210 / 150) |
|---|---|---|---|
| Battle | 2770 to 3130 | 1880 to 2130 | 810 to 910 |
| Battle, critical | about 5800 | 4130 | 1770 |
| SuckrPunch | 880 to 910 | 600 to 610 | 260 |
| Knuckles | a kill (over 9999) | 8480 | 3640 |
| The eight blows, together | about 23000 | about 16000 | about 6900 |
| Shrapnel, to each of four | about 2160 to 2350 | about 1810 to 1980 | about 1230 to 1340 |
| A thrown skean, to each | 1800 to 2050 | 1520 to 1720 | 1030 to 1160 |
| TekMissile | 3290 | the same | the same |
| Missile | a quarter of the HP they have | the same | the same |
| HyperDrive | 6380 | the same | the same |
| A thrown Tack Star | 7387 to 7450 | the same | the same |

A blow is halved in the back row and by Safe; the magic by Shell.

### Open

- SuckrPunch shows its name and his flash, and nothing on its target.
- The top of his head is behind the box of an attack's name: the sprite is as high as a monster can be.

---

# For developers

New to the battle program? Start with [`TUTORIAL.md`](TUTORIAL.md): how the engine and monster scripts work, what Worlds Collide already changes, and what a new boss can use. What follows is the reference.

## How a final boss is made

Every final boss is final Kefka's enemy (298), in his formation, running his battle script, made over. A boss is a subclass of `FinalBoss` (`final_boss/final_boss.py`) whose methods are called as the seed is built:

| Method | Called from | For |
|--------|-------------|-----|
| `enemies_mod(enemies)` | `data/enemies.py` | Name, stats, elements: `self.enemy(enemies)` is his `Enemy` |
| `scripts_mod(scripts)` | `data/enemy_scripts.py`, before abilities are scaled | His battle script: `scripts.get_script(self.ENEMY)` |
| `data_mod(data)` | `data/data.py`, as the data is written | Attack names, attack data, battle text |
| `sketch_mod(sketches)` | `data/data.py`, after `data_mod` | Both Sketch outcomes, from the class's `SKETCH` |
| `battle_mod()` | `battle/final_boss.py` | Code and graphics of the battle |

`FinalBoss` itself is Kefka and changes nothing. `LEVELS` is how many levels a boss is above final Kefka; `battle/load_enemy_level.py` adds them when the battle loads him, so they follow level scaling and the objectives' levels.

**To add a boss:**

1. Write its class in a module of its own. `czar_dragon.py` is the shortest example.
2. Add its name and class to `_FINAL_BOSSES` in `final_boss/__init__.py`, at the end. The name is the `-fb` value. A boss for the extended catalog goes in `_EXTENDED_BOSSES` instead: it is never `-fb random`'s, so adding it changes no existing seed but `-fb randomx`'s.
3. Add `-fb <name>` to `EXTRA_FLAGS` in `tests/rom_smoke.py`.
4. Write its section above.
5. His name is told by the Fanatics' Tower hint and the Secret Book: set `HINT_NAME` if it is not `NAME` (an enemy's name is 10 letters; the Secret Book has room for a long one, but its line shows about 28 letters) and `HINT_PRONOUN` if he is not "him".

**Rules:**

- Change nothing unless the boss is chosen. With `-fb kefka` a seed must be byte-for-byte what it was: no space allocated, no random number drawn.
- `-fb random` chooses by the order of `_FINAL_BOSSES`: adding anywhere but the end changes old random seeds. `-fb randomx` chooses by the order of `_FINAL_BOSSES` and then `_EXTENDED_BOSSES`: a boss added to either changes old `randomx` seeds from there on.
- Anything shared (an attack another enemy uses, an animation, a palette) changes for the whole seed. Check before reusing.
- Bank C2 and the enemy script space are nearly full with common flag sets. Keep C2 code to a `JSL` into bank F0, and build with the testing flags before committing (see the tooling below).
- A new attack needs a slot nothing uses: **Confusion (170)** and **Clear (164)**, plus **HyperDrive (209)**, which only the final boss has. A seed has one final boss, so every boss can reuse them.
- Look at anything visual in the emulator. A description written from the data was wrong for weeks (see the history).

## Shared helpers

Sprites and looks:

- `giant_sprite_mod(enemy, shadow_color, shadow_rows, scale, lower, right, pixels, palette)`: the boss gets an enemy's sprite, enlarged (2x if it fits the formation's 128x128 pixels, otherwise as large as fits, or at `scale`). `pixels` and `palette` show a sprite drawn for him instead; `lower` and `right` place it.
- `goner_sprite_mod(pixels, palette, move)`: a 32x32 picture where Kefka's laughing head appears before Goner. `goner_text_mod(data, text)`: what is said (a line holds about 32 letters). `goner_colors_mod(...)`: Goner's colors.
- `attack_special_animation_mod(attack, enemy)` or `({attack: enemy})`: an attack is shown and sounds as that enemy's special does. `special_attack_animation_mod(attack)` is the reverse: his special looks like an attack.
- `attack_colors_mod(attack, color)`, `add_palette(colors)`: recolor an attack; add an animation palette (room for 8). `tint(r, g, b)` makes the color function for a hue. Call it in `data_mod` after `new_attack_mod` for a remade slot. It changes palettes: what an animation's *script* does to the background's colors (Revenger's, Goner's, Merton's flashes) is bytes of the script (`b6 xx`: Kijin's `data_mod` and `goner_colors_mod` rewrite one that is the slot's alone). `battle_attack_colors_mod(attack, color)`: the same for an attack with no slot of its own, in his battle only.

Attacks:

- `new_attack_mod(data, attack, source, name, animation_source)`: an unused slot becomes a copy of `source`, renamed.
- `party_status_attack_mod(data, spell, hit_rate)`: Revenger becomes a spell cast on the whole party.
- `status_chance_mod(...)`, `random_status_mod(...)`: an attack also sets a status with its own hit rate, or one of 8 at random.
- `experience_damage_mod(...)`, `mp_damage_mod(...)`: damage by the target's experience; MP damage alongside HP damage.
- `party_statuses_mod(...)`: an attack also sets statuses on every enemy.
- `half_damage_mod(elements)`: half damage from elements, which enemy data has no field for.
- `choices_mod(choices, counted)`: a script picks one of three attacks at most; this gives a boss attack values (`choice_value(n)`: the dances', slots' and magitek attacks' own, 0x67 to 0x87, less the ones in `CHOICE_AVOID` that he uses as attacks) that each stand for a list of any length, of attacks or (attack, target) pairs, picked from evenly when its script uses the value. Only for the boss's own enemy id. `counted` swaps one list for another when a script variable has reached a number (Reactor EX's overload). An entry (item, target, 0x08) is a throw. `own_targets` gives target values code of the boss's own (Kijin: the marked one, a new one to mark, all but the marked one, the back row), which can also say "no action". `paired` names lists that do not pick but give the entry of the same number as the last pick: the second attack of "A, then B / C / D, then E".
- `jump_mod()`, `jump_animation_mod()`, `carried_jump_mod()`: the Dragon Horn jump, its landings, and the landing after Palidor.
- `golem_mod(hp)`: Golem's wall for a monster.
- `half_wait_mod(kind)`: a script animation (`FA kind`) of the boss's own that shows nothing and makes the wait after the turn it is in half his usual one (a charge-up that costs half a turn).
- `death_in_own_counter_mod()`: for a boss whose own attack can kill him when he is not its target (a recoil): the final death still plays when that happens in his counterattack.

Hard mode: `self.hard_mode` is true with `-fbhm`. A boss with a hard mode reads it in his own mods; one without ignores it.

Scripts:

- A block's conditions are tested every turn, and a block that runs to its end makes the script below it start over. Two turns that must follow each other whatever his HP (a charge and its attack) cannot be two turns of an HP list: see Atmorpheus's `scripts_mod`.
- `chance_condition_mod()`: `If(CHANCE, n, 0)` is true n times in 256. `damaged_condition_mod()`: `If(DAMAGED, 0, 0)` is true when this hit took HP. They share one unused condition slot, so a boss has one or the other. Atmorpheus's own `spared_condition_mod()` (someone living whom his Quake will not harm) takes the same slot.
- `JUMP`, `THROW`, `WEAKNESS` and `MIRROR_CAST` (`data/enemy_script_custom_commands.py`, `command_attacks_mod`) are attack values a script can choose like any attack.

Helpers in the formation (Grampaluma, Star Eater): `helpers_mod`, `helpers_layout_mod`, `helper_enemy_mod`, `helper_palette_mod`. They add a formation mold with the boss at the top left and the helpers in a row beneath (or wherever `helper_rectangles` puts them), and teach the battle 16x16 sprites for it. `helper_sprite_mod(pixels, palette)` gives the helpers a 32x32 sprite of their own; `death_without_helpers` empties the tiles of the helpers that are not in the battle as the final death starts (needed when they are beside the boss: put each helper on the screen at the boss's position plus its tiles', and the living ones crumble where they are); `half_damage_mod` takes `helper_elements` for them. A formation's positions are 0 to 15, in steps of 8 pixels. `no_counters_in_final_death_mod()` hides Condemned counters during the final death, which otherwise draws dark bars over the background.

## Ability scaling

`final_boss.OWN_ABILITIES` (HyperDrive and Goner) are attacks only final Kefka has, which the bosses remake. With any `-fb` value but the default, ability scaling (`-ase`, `-asr`) gives them to no other enemy, and with `-sfb` the boss's own are not scaled into other attacks. This holds for `-fb random` even when Kefka is drawn, so scaled attacks elsewhere do not give the boss away. The other slots the bosses remake (`final_boss.FREE_SLOTS`: Revenger, Confusion, Clear) are in no ability tier; the build checks it.

The boss and his helpers (`HELPER_ENEMIES`) are scaled only with `-sfb`. Then the spells written in their scripts become spells of their tier, as any monster's do; the attacks inside a choice list (`choices_mod`) and King Pug's weakness spells are not in a script and stay as they are. What ability scaling does to the attack values a script can hold, and how the bosses' own values live with it, is in the technical notes at the end.

## Tooling and notes

On branch `door_rando_ruin_rewrite`:

- `claude_reference/final_boss_playtest/`: the playtest seed builder (an airship NPC who starts the fight; a party with every esper, spell and relic), `build_packs.sh` (every boss at levels 35, 40 and 45, zipped as `final_boss_YYMMDDc_lvNN.zip`, the extended catalog apart), the testing flags, the pre-commit checks, and emulator scripts that log a fight or test one mechanic.
- `ARCHIVE.md`: engine notes behind all of this: how a script is read each turn and what its conditions do to targets, hit determination, element priority, statuses a monster starts with, moving a monster, special-attack animations, Sketch, Condemned, recoil, and the final death. It starts its final boss notes with an index of what is current.

---

# Change history

**2026-12-29**

- Ziegfried, more from playtesting: magic power 15 (18), Knuckles 4 times a blow (5), blows of 0.9 times the damage (battle power 41). Below half his HP turn 4 is the three skeans alone and turn 6 is SuckrPunch / a thrown Inviz Edge / a thrown Shadow Edge.
- Ziegfried, from playtesting: eight blows in his big turn (sixteen), each blow of his 1.5 times the damage (battle power 47), magic power 18 (25). Knuckles stays 5 times a blow. The damage table in his section is measured again.
- Ziegfried's Battle has the animation and sound of the Phantom Train's Siegfried's blows, and Knuckles the looks of the other Siegfried's special (it had final Kefka's Havoc Wing's).
- Bigfried is **Ziegfried** (`-fb ziegfried`). SuckrPunch does about 2/5 of a Battle's damage (it did the same). Above half his HP his four turns are Battle / Shrapnel / Battle; Battle / SuckrPunch / Shrapnel; Battle / SuckrPunch / Knuckles; Battle / a thrown Shadow Edge / Missile.
- Ziegfried, after his first test: battle power 27 (53); SuckrPunch, a blow that muddles, is one of the choices of turns 1 and 3 above half his HP; he can throw a Shadow Edge below it (Image on him). Damage against three sets of armor is in his section.
- **Ziegfried**, a first version, in the extended catalog (`-fb ziegfried`; `-fb randomx` can draw him, which changes those of its seeds that would have drawn the last of the list). See his section.

**2026-12-28 (2)**

- **CTRL/ALT/DEL, from playtesting:** more speed for all three (CTRL 0.7x from 0.5x, ALT 0.8x from 0.5x, DELETE 1.2x from 0.7x), and DELETE has 1.4x magic power (0.9x) and 1.2x battle power (1.0x).

**2026-12-28**

- **`-fb randomx`:** a random final boss from the roster and the extended catalog together (Kefka among them, as with `-fb random`). `-fb random` is as it was, and its seeds are unchanged.

**2026-12-24**

A second pass on Kijin and CTRL/ALT/DEL, from the designer's playtesting (Reactor EX and Number 060 stay as they are).

- **Kijin: more pressure in its first three turns.** Turn 1 is Faultline / (Haste, then Battle) / (Battle, then Battle); turn 2 always ends with Battle; turn 3 is Bloodlust, alone or followed by a thrown Ashura or Battle. Battle power 1.1x (0.9x). Hit by a blow: Battle 4/11 (3/11), nothing 3/11.
- **Kijin answers Slow and Slow 2 with Faultline on the caster**, and nothing else for that cast.
- **CTRL/ALT/DEL.** CTRL: Haste2 on all three in the place of Haste (turns 1 and 4). DELETE: battle power 1.0x (0.9x); muddled it has Whump for Quartr (which did 9999 to its own side, twice a turn); turn 6 has Meteo for Shock Wave; hit, it answers with Battle 1/2 above half its HP, and at half or below with Battle 3/8, Execute 2/8, Fallen One on one character 1/8.

**2026-12-23**

Balance and fixes for the four newest of the extended catalog, from playtesting. No hard mode keeps the earlier versions.

- **Fix, Kijin and Number 060: an attack aimed at the target of the one before it.** In a script, a target named for one attack is the target of every attack after it in that turn, until another is named. Kijin's Fallen One and Meteor (and GrandTrain, Ultima, Flare Star, and its Cold Dust and Bserk when hit) were on one character whenever Targeting+ had just marked a new one; Number 060's third-stage attacks were on itself alone in a turn that began with its Haste, and on the pact's character alone after Death Pact. Each now names its own target. See the technical notes at the end.
- **Fix, Kijin: Targeting+ twice as the battle starts.** Its opener set "nobody is marked" in the turn itself, after the first Targeting+ had already chosen.
- **Fix, Kijin: Ianuki after GrandTrain or Ultima** (turns 11 and 12) was aimed before they landed: when they killed the marked character, its second part went to someone else as a plain Shock Wave. Ianuki is now a turn of its own, which it has with no wait, and it marks another first.
- **Kijin gains the marked one's HP with the blow that kills them**, shown on it then, not at its next Targeting+ (still then for a death that is not a blow's).
- **Fix, Kijin:** the second part of Ianuki could be shown as blocked and do its damage all the same. It cannot be dodged or blocked.
- **Kijin, balance.** Hit by a blow: Battle in the place of Blaster and HyperDrive (3/11), R.Polarity on who hit it. Its throws do damage by the weapon (about 1000, 2200, 3200, 4300; Ragnarok 9999), where every one was a kill.
- **Reactor EX.** FEEDBACK is not reflected (it follows REDLINE, which gives it Reflect). Blaster and Confuser are on one character. Half damage from ice and pearl (it took none). CORE FLARE is 8500 over the count (7000) and Ultima on itself from 7 (6); the count starts again when it casts REDLINE. Bio Blast on the whole party in the place of Shock Wave, twice.
- **Number 060.** 4500 MP (2500), second stage at 3500 MP or less (2000); 1.1x speed; ice and fire are as any element (it took no ice damage, half of fire). Oblivion costs 254 MP (150) and burns 75 to 125 (100 to 150); Death Pact 225 (150); PhaseShift 200 (100). Second stage: turn 3 is Oblivion / Merton; turn 4's four choices all end with Meteor; turn 7 is Quake / Oblivion / Flare. Third stage: four turns, the first Oblivion alone.
- **Number 060: Transience gives the party no MP.** (What it gave was shown but could not be spent: MP given outside the game's own way does not make the menus look again at what can be afforded. Oblivion's burn now does.) Its Haste, and the third stage's, are not reflected when it has Reflect.
- **CTRL/ALT/DEL:** DELETE's speed is 0.7x (1.0x).
- With scaled final battles (`-sfb`) Number 060's MP is scaled and its costs are not, by decision. How much it has goes by the seed's HP/MP scaling: with the playtest's `-hmced 2 -msl 40`, 2520 MP and 36920 HP for a player with 20 or more characters, espers and dragons together (the cap), which is the same fight with a little over half of each. Only a player who comes with very little is in trouble: with 4 of them it has 504 MP, and Death Pact (450 with its second payment) all but ends it. See "`-sfb` and the bosses' own numbers" in the technical notes.

**2026-12-22**

- **The Fanatics' Tower hint is a purchase that cannot be undone.** The man sells the Secret Book with the hint; paying him saves the game to all three files (not with `-nosaves`); with the book he repeats the hint for nothing. New field command `SaveAllFiles` (opcode 0x4a, `instruction/field/custom.py`): the menu's save, for all three files, where the party stands.
- **CTRL/ALT/DEL: the eye poke.** Each of the three, the first time it is hit with a quarter of its HP or less, pokes another in the eye: that one is muddled (immune or not), acts at once on the wrong side, and is then hit by one of the others ("Reboot!"), which ends it. A cue for counting damage, and some chaos. See its section.
- **CTRL/ALT/DEL: balance, from playtesting.** CTRL: Harvester on all three; Sun Bath (all three) for Cure 2; Kitty (all three) for R.Polarity. ALT: R.Polarity for Rippler; can be given instant death. DELETE: Shock for Fire 3, Blow Fish for Fire Ball, Quake for Surge, Meteor for turn 4's S. Cross, Rage for Demi; speed 0.6x to 1.0x, battle power 0.8x to 0.9x; muddled it has S. Cross, Meteor, Quartr, Battle.
- A boss can have more choice values than the 33 (`CHOICE_VALUES` of its class): CTRL/ALT/DEL has 40.

- **Fixes to CTRL/ALT/DEL, from playtesting:**
  - Slow did not take on CTRL and DELETE. The game makes anyone immune to Haste immune to Slow as well (C2/26BA): they can now be given both.
  - Muddled or controlled, they were drawn split and out of place. A monster that faces the other way has its sprites mirrored as 32 pixel pieces in the width of its own graphics (C1/3F3D); these are partly 16 pixel pieces in a rectangle of a shared sheet. Mirrored now within the rectangle, by each piece's size (`_flipped_sprites_mod`, for every boss with helpers).
  - Controlled, CTRL's menu was "Battle, Special", greyed out, and the game could not go on. Two causes: its list was written only to the copy of the table that `-scia` reads (the game's own is read without it, and for the muddled), and with 65535 MP nothing can be paid for in that menu (it adds 1, C2/373B). Its MP is 65534 and the list is in both tables: Battle, OverClock, Haste2, Big Guard, all of which can be chosen.
  - Sketched, OverClock was shown on CTRL and did nothing. It is aimed at the side of whoever uses it (Big Guard's targeting) and gives the rest of the party their turns at once.
  - OverClock was shown on CTRL alone (WallChange's looks). It is shown on the two it hurries, with Haste2's looks.

**2026-12-21**

- With `-sfb`, Number 060's stage thresholds scale with his HP and MP (they were numbers: he started in his third stage). MP costs do not scale, by decision.
- **Fix: Kijin's Throw turns froze the game** (turn 6, and one choice of turn 9; in every pack so far). `choices_mod` kept a choice's command in the wrong byte of memory: `$00`, which the battle's graphics rely on being zero, where it meant `$EF` (a Python loop variable had the name of the address). An attack's command is 0, so nothing showed until a choice named one: Throw is 8. No other boss has a choice with a command. See "The Throw freeze" at the end.
- **Fix:** Kijin's Faultline put its target in the front row without showing it: the character stood in the back until their row next changed. The target now steps forward as R.Polarity's targets do (that part of its animation), and only when they were in the back row.
- Reactor EX: what POWER TAP heals it is shown on it, in green.
- Kijin: the second part of Ianuki is shown under Ianuki's name, and is red; Bloodlust is red.
- Number 060: Oblivion and PhaseShift are blue. CTRL/ALT/DEL: Desync is white.
- `tint(red, green, blue)` for `attack_colors_mod`; `battle_attack_colors_mod(attack, color)` recolors an attack that has no slot of its own, in his battle only. **Recolor a remade slot in `data_mod`, after `new_attack_mod`**: the attacks' data is written after `battle_mod`, and a recolor done there is overwritten.
- `TUTORIAL.md`: the battle program for someone about to read this directory (the engine, scripts, WC's hooks, the budget a new boss has, the bosses as examples).
- Number 060's notes said its stages change when a list of turns ends. They change on its next turn (seen in its first tests: Death Pact came on the turn after its HP was set).
- **Fix (review of attack values, see the technical notes at the end):** the values King Pug, Juggernaut, Ultimaro, Grampaluma and Star Eater give a meaning in their scripts (the weakness attack, the mirror cast, the jump, the throws, Flash) were read that way in every monster's script of the seed, and with scaled final battles (`-sfb`) King Pug's and Juggernaut's were scaled away. They now count only in the boss's and his helpers' scripts, only when written in the script, and scaling leaves them.
- **Fix:** Star Eater did not build with ability scaling, `-cmd`, `-be` or `-rechu` unless other flags made room: its script left 1 byte of the scripts' room. A final boss's script now goes to other room when the scripts do not fit.
- A final boss's helpers (ChromeFists, Spirits, ALT and DELETE) are of the final battle for ability scaling: scaled only with `-sfb`, as he is. (The Spirits' Scar Beam and Pearl were scaled in every seed with scaling.)
- **Fix:** Reactor EX, Kijin, Number 060 and CTRL/ALT/DEL did not use their attacks in seeds with ability scaling (`-ase`, `-asr`): the attack values their choice lists were under (the espers') are, with scaling, "a spell of this tier" in any script. The lists are now under values scaling leaves alone, and scaling leaves them in the bosses' and their helpers' scripts. And in every seed with one of these four, an ordinary script attack of any monster could come out as another command (an item, a message): the hook looked at a byte only a choice sets.
- Kijin and Number 060: the designer's "A, then B / C, then D" is two choices of two attacks each, (A, then B) and (C, then D). Kijin's turns 1, 2, 5 and 9 and Number 060's second-stage turns 4, 6 and 7 are that again (Number 060's 4 and 7 were five casts).

**2026-12-20**

- Reactor EX, the third boss of the extended catalog: Guardian in blue and gold, with CORE FLARE, POWER TAP, REDLINE and FEEDBACK. `choices_mod` gives a boss turns that pick one of more than three attacks.
- CTRL/ALT/DEL, the sixth boss of the extended catalog: three Veterans with a script each, which come back unless all three die of the same action. A second helper enemy (380), `helper_enemy_mod` and `helper_palette_mod` for either, half-damage elements for any enemy, and `choices_mod` for the helpers' scripts too.
- Number 060, the fifth boss of the extended catalog: MagiMaster's sprite, 2500 MP and death without it, costs paid twice, three stages, Oblivion, Transience, Death Pact and PhaseShift.
- Kijin, the fourth boss of the extended catalog: KatanaSoul in black, which marks a character with Targeting+ and has Faultline, Ianuki and Bloodlust. `choices_mod` takes targets of a boss's own, thrown items, and pairs of lists for "A, then B" choices.
- Reactor EX sets its three script variables to none as it appears: variables 4 and up are kept from battle to battle.
- Reactor EX and Kijin are shown as large as the other final bosses; Reactor EX sits lower, level with the party, with the empty room above it. Kijin's turns are read as Hans reads them: "A, then B / C / D, then E" is A, then one of B, C and D, then E.

**2026-12-18**

- King Pug: Grudge Ray stops one character, the highest level, and slows the others (it stopped two and slowed one); one alone is slowed. His hard mode keeps the two stops.
- King Pug does not float (in his hard mode either): earth attacks hit him.
- King Pug: Polar Ward in the place of WallChange. He is weak to fire, ice, poison or pearl, absorbs the other of its pair and takes half damage from the rest; he has one from his first turn. He changes when damaged by his weakness or by a spell with no element cast as magic (it was any attack with an element). His hard mode keeps the game's WallChange.

**2026-12-17**

- King Pug: the Weakness spell is a turn of its own twice in each of his three lists (it was one choice of three in one turn), so his weakness can be read and used; Train is in two turns (was seven). The spell for a weakness to bolt is Aero (was W Wind, which is not of the wind element).
- King Pug: Grudge Ray is no longer his first turn. It comes once, the first time his HP is at 53% or below, after a turn of charging up in which he answers no hit.
- King Pug has a hard mode (`-fbhm`): his fight as it was before these two changes.

**2026-12-14**

- Juggernaut: Dispel is not answered at all (it takes his Reflect off, and a spell can follow), and with Reflect he answers a spell with Crush 1 time in 3 (was every time). His fight as it was is his hard mode (`-fbhm`).
- **Fix:** Negarapa's Last Rites started the count of a character who was condemned already again, so a low count became a new, higher one. It now leaves that count alone.
- Uncle Ulty: no Train left. Below 53% HP it is Water Edge; above, El Nino (with Fire 3) and Water Edge (with Ice 3). (Aqua Rake and Flash Rain were tried: their damage is split between targets. A thrown Trident was tried: it does 9999.)

**2026-12-12**

- **Fix:** Star Eater, once hit by Flare, answered Flare to every hit after; and an Ultima that left Spirits hurt got no Ultima back. Its answers to Ultima, Meteor and Flare are now for spells cast as magic only (a weapon's spell is not answered), a Spirit tells it which spell they were hit by, and its Ultima and Meteor are on the whole party.

**2026-12-09**

- Star Eater, the second boss of the extended catalog: it calls up to four Spirits, with sprites drawn for both.
- Star Eater: a Spirit killed by a hit does not implode; the background dims for good as the last stage starts; absent Spirits are not seen in its death.
- Star Eater, from its first playtest: Starburst is on one character (was the whole party); the Spirits' Battle has 8 times the power (80, was 10: about 4 times the damage); it is shown at its sprite's size with the Spirits in an arc in front of it, and the living ones crumble with it.
- Dark Unicorn: DeathAegis at 18% HP (was 13%), raised in answer to the hit that takes it there and not on its next turn. Impale 1.5x with a zombie 1 time in 3 (was 3x, 1 in 4); Frenzy 2.5x (was 3x).

**2026-12-08**

- Dark Unicorn, after its designer's playtest: no extra levels, 0.8x speed; Impale and Frenzy at 3x (were 4x); no Battle in its lists or counters; Meteo is Ice 3, and one Dischord is Muddle; Roulette in place of Doom before Delta Hit. It is hidden from the moment it loads. Ice 3, Mute and Muddle are bounced off its own Reflect when it has it; ChokeSmoke is cast only on a dead character; Rippler prefers a hasted one. DeathAegis is permanent, takes its Reflect away, and lets a third of the damage through; muddled, it petrifies itself.
- Ultimaro: Enrager's hit rate is 50 (was 75): it hit too often.
- Ultimaro: his last Train is a Battle (Train is not his kind of attack).
- The objective result `Secret Book` (76): a rare item whose description names the final boss, as a quoted line from the book.
- **Fix:** Atmorpheus taken below 13% HP while he charged up in the 53% list charged up again instead of using Empower. Empower now always follows the charge, and after it he does not charge up twice running.

**2026-12-07**

- Atmorpheus: when his opening Quake harms the whole party, the Blow Fish after it is not used (it was named and shown, on no one).
- With `-fb`, the 100000 GP hint in the Fanatics' Tower names the final boss (`event/fanatics_tower.py`; a boss's `HINT_NAME` and `HINT_PRONOUN`).
- `-fbhm`, the final boss's hard mode. Atmorpheus's is his earlier fight: Empower first in both lower lists, not charged up, counters never off. Juggernaut's is his earlier fight too: every spell answered, Dispel included, and Crush every time he has Reflect. King Pug's as well: Grudge Ray as his first turn, the Weakness spell in one turn only, more Train.
- Atmorpheus: Empower is the third turn of the list for 53% and below (was the first), the charge is half a turn, and its text is "Vast cosmic energy focused!".
- Atmorpheus: Empower is charged up for a turn (AtmaWeapon's text and glow), during which he does not counter, and is shown with Mind Blast's animation. Its damage is back to 1/2 of maximum HP.
- Atmorpheus: Empower takes 1/4 of maximum HP (was 1/2): his last stage was too hard.
- **Fix:** Atmorpheus killed by the recoil of his own counterattack was taken away with no final death. The game runs a monster's "when hit" script once per batch of counters, and his death is part of it; for the final boss, having died is now reason to run it again (`death_in_own_counter_mod`).
- Atmorpheus: half damage from fire (was absorbed), so his own Merton hurts him; 0.9x speed. Pearl Wind is gone from his last list too (Bolt Edge in its place): his only healing is Empower.
- Atmorpheus leans into hurting himself. Pierce and Breach are Ravage and Despoil, and deal him what they deal their target. He opens with Quake (then Blow Fish for anyone it did not harm) in place of Meteo and two Blow Fish. Counters are Ravage / Quake / Battle, Ravage / Despoil / Battle and nothing / nothing / Ravage. Pearl Wind left the middle list for Ravage / Despoil / Quake.
- Extended catalog added (bosses asked for by name, never `-fb random`), with its first boss: Dark Unicorn. Its Aegis is DeathAegis, and healing it out of the last stage ends it.
- README fact check against the built ROMs. Corrected: W Wind does not hit Atmorpheus (fractional, and he is protected); Crush's damage (written before Juggernaut's magic power doubled); Terror's (before CzarDragon's 1.15x); the ChromeFists' statuses; Ink Blast also saps. Added: Kefka's poison immunity as the default, Train, Revenger, Atmorpheus's Seizure.
- King Pug: Grudge Ray takes (2 x level / 100) of current HP, never the last HP.

**2026-12-06**

- Openers reviewed so a party arriving from the three earlier fights is not killed before it can act. King Pug: Grudge Ray's damage is (level / 100) of current HP. Atmorpheus: his Meteo and Blow Fish opener comes after a full wait, not as he appears.

**2026-12-05**

- Ultimaro: Ice Age chooses whom to freeze after its damage, among the survivors, and always leaves one unfrozen: by place in a random order, the chances are 0, 1/3, 2/3 and 1 (it used to choose before the damage, so characters it killed counted and every survivor could be frozen).

**2026-12-04**

- Ultimaro can be poisoned; each U'ghaaaa cures him.
- `-sal` no longer raises the starting party's levels (merged from `bugfix/sal-starting-party`).

**2026-12-03**

- Negarapa: Last Rites no longer condemns a character protected from instant death (the count ended in a Doom that missed).
- Negarapa: Last Rites leaves the count of a character who is condemned already as it is (it started the count again, so a low count became a new, higher one).
- Negarapa: no charge-up turn before Last Rites (the skull, then Last Rites at once), and her counters are never switched off.
- Negarapa: stronger counters. Below 17% HP: Doom / Calmness / Demon Whip, then Doom / Demon Whip / Battle (was nothing / Battle / X-Zone, which missed too often). Otherwise Demon Whip in place of Shimsham.
- King Pug: Grudge Ray's Stop and Slow go by the party's levels (two highest stopped, the next slowed) in place of a roll.

**2026-12-01**

- Balance pass from playtesters. Negarapa: Condemned starts at 8 + (0 to 10) + stamina / 4 (the game's formula gave 20 to everyone, so the whole party died within a second). King Pug: Grudge Ray stops at most two and slows the rest. Grampaluma: weak to fire as well as poison. Uncle Ulty: 0.9x magic defense. Atmorpheus: ice does normal damage (was nullified). Ultimaro: absorbs fire and nullifies bolt (was weak to fire). CzarDragon: Terror's power 100 to 150, and 1.15x magic power.
- Juggernaut, raised in steps because he was too easy: speed 1.0x to 1.75x; magic power 8 to 16; Soul Flare's power 120 to 180, HP loss twice the MP loss, and Shell with it; magic counter from Missile / Diffuser / Atomic Ray to TekBarrier-or-Crush, and no longer skipped while he charges up; Launcher in place of Missile; Shrapnel in place of a Battle.
- **Fix:** attacks shown as a monster's special (Drill, Crush, Sweep, Eye Gouge, Throat Jab, Cleaver, Royal Claw, Pierce) drew no hit animation at all. `attack_special_animation_mod` cleared the special flag before the strike's flags were read.
- Sketch outcomes set for every boss: his strongest attack that damages him, never his Goner.
- Meteor and Ultima left to CzarDragon alone. Replaced by: Ultimaro, Ice Age (counter); Uncle Ulty, Tsunami and Ink Blast twice; Grampaluma, the knife turn and Shadow Edge / Time Warp / Rflect; King Pug, Stab turns and the Life Mine counter; Juggernaut, Crush twice and Blaster; Negarapa, Flare Star and X-Zone.
- King Pug: Life Mine from experience / 64 to / 85. Negarapa: stages moved from 53% and 13% to 60% and 25%.

**2026-11-30**

- Themed pass: each boss opens with an attack of his own in place of Fallen One, and "nothing" turns were filled for most. Ultimaro: Ice Age, the cherry's buffs, more Enrager. Uncle Ulty: Tsunami and the Seize / Entwine / Discard cycle. Grampaluma: no opener, Eye Gouge, Throat Jab, Sweep's interrupt, the magic counter. King Pug: the walk and Cleaver, Grudge Ray as an opener only. CzarDragon: Fallen One as an opener only, Royal Claw, more spells. Juggernaut: Launcher opener, Drill as his own attack, the armors' attacks. Negarapa: Flare Star, Merton, X-Zone.
- Atmorpheus added.

**Earlier in 2026-11**

- Ultimaro, Uncle Ulty, Grampaluma, King Pug, CzarDragon, Juggernaut and Negarapa added, each from final Kefka's script.

---

# Technical notes

## Attack values in enemy scripts: who owns which, and what can collide

A script's attack is one byte. Most values are the attack with that id; some have been given another meaning, by the randomizer or by a final boss. In 2026-12 two bosses' meanings collided with ability scaling and four bosses did not attack at all in playtest seeds. This is the whole map, as reviewed then.

### Where a script's attack value is read

| Where | What | When it is there |
|---|---|---|
| Build: `EnemyScripts.mod` | Per-enemy script changes (all before the final boss's script is written, all for enemies named in them) | by flag |
| Build: `final_boss.get().scripts_mod` | The final boss's script, and his helpers' | `-fb` |
| Build: `EnemyScriptAbilities.scale_abilities_mod` | Every `Spell` and `RandomAttack` of every script: an attack in `SPELL_CATEGORY` becomes its tier's value. **Runs after the boss's script is written.** Skips the final battle's enemies and the boss's helpers unless `-sfb` | `-ase`, `-asr` |
| Battle: C2/1B22 (`random_tiered_ability_mod`) | A value 0x36-0x50 or 0x55-0x60 becomes a spell picked from its tier, **in any script** | `-ase`, `-asr` |
| Battle: C2/1B25 | `jump_attack_mod`, `command_attacks_mod` or `choices_mod` (one of them: they take the same three bytes) | by boss |
| Battle: C2/1DBF | The game: the command to use the attack with | always |

### Who owns which values

| Values | Owner | Meaning |
|---|---|---|
| 0x00-0x35 | the game | spells |
| 0x36-0x50 (the espers' attacks) | ability scaling | an element and a tier (`is_tier_value`) |
| 0x51-0x54 | the game | the scrolls, Storm (some scripts use them) |
| 0x55-0x60 | ability scaling | cure, tek, damage and special tiers |
| 0x61, 0x62 | nobody | free |
| 0x63-0x66 | `JUMP`, `THROW`, `WEAKNESS`, `MIRROR_CAST` | Ultimaro, Grampaluma; Grampaluma; King Pug; Juggernaut. Also Wind Slash (0x65) and Sun Bath (0x66), which 4 and 2 of the game's scripts use, and both are in ability tiers |
| 0x67-0x87 (dances, slots, magitek) | `choices_mod` (`CHOICE_VALUES`), less a boss's `CHOICE_AVOID`; Star Eater's Flash (0x68); Grampaluma's Shadow Edge | Reactor EX, Kijin, Number 060, CTRL/ALT/DEL. About twenty of the game's scripts use some of these as attacks, and fifteen are in ability tiers |
| 0x88 up | the game | monsters' attacks |

### The rules that keep them apart

1. **A boss's value counts only in his own script.** The hooks at C2/1B25 ask whose script is being read (`$33A8,Y`): the boss's enemy or one of `HELPER_ENEMIES`. For anyone else every value is the attack it is. (Before: King Pug's seed made the four monsters with Wind Slash cast his weakness attack; Juggernaut's made the two with Sun Bath mirror cast.)
2. **And only when it is written in the script.** The value must be the script command itself (`$3A2C`), or one of the three of an 0xF0 (`$3A2D-F`) for the command attacks; a choice must be the command itself. A spell that ability scaling picked for a tier can have any of these ids, in the boss's own script too with `-sfb`: it is then the attack.
3. **A boss's values are none of ability scaling's.** `is_tier_value` is asserted for `CHOICE_VALUES` and for every value given to `command_attacks_mod`.
4. **Build-time scaling leaves them.** `FinalBoss.keeps_value(attack, enemy)` is asked in `_scale_ability`. After all scripts are done, `EnemyScripts.mod` asserts that the boss's own values (`own_script_values`) are what they were when his script was written.
5. **A choice's value is not an attack of the same boss.** `choices_mod` asserts that no attack in his lists has the id of a value he uses for a choice; `CHOICE_AVOID` names the ones to leave out.
6. **The hook reads nothing a choice did not set.** A choice's record marks "no target" (0xFE) so that the entry's command byte (`$EF`) is looked at only after a choice; for a plain attack it is whatever was there.
7. **The remade attack slots are in no tier.** Goner and HyperDrive are taken out of the tiers with any `-fb`; Revenger, Confusion and Clear are asserted to be in none.
8. **The scripts' room.** 14672 bytes for all scripts; a boss's script nearly fills what is free (Star Eater left 1 byte). Ability scaling adds 5 bytes to other scripts, `-cmd` 6, `-be` 2, `-rechu` 2. When they do not fit, `EnemyScripts.write` puts the final boss's script in free room after the enemy names (bank CF, 384 bytes, in reach of the 16 bit script pointers).

### What was verified

- Every boss, with `-ase`, `-asr` and `-sfb`: his own values are in his script as written (the build asserts it), and builds are in `tests/rom_smoke.py`.
- All 39 playtest ROMs (every boss and hard mode, three levels) build with the full playtest flags.
- 96 builds of all bosses and `-fb random` with random mixes of the flags that touch scripts or attack values (`-ase`/`-asr` at several factors, `-sfb`, `-sed`, `-msl`, `-be`, `-cmd`, `-dgne`, `-wnz`, `-mmnu`, `-pd`, `-rechu`, `-bbs`/`-bbr`, `-stl`, `-fbhm`): none failed.
- In the emulator, with the playtest's battle flags (and with `-sfb`): Reactor EX, Kijin, Number 060, CTRL/ALT/DEL and Star Eater use their own attacks; Grampaluma jumps and throws; Ultimaro and Juggernaut act the same before and after rule 1, action for action.
- Not seen in the emulator: another monster with Wind Slash or Sun Bath in a King Pug or Juggernaut seed (the rule is the same code as the choices').

### When this would break again

- **Ability scaling claims more values** (a new tier category): `is_tier_value` must say so; the asserts of rule 3 then fail the build until the bosses' values move.
- **A boss uses, as an attack, an id that is one of his choice values** (a dance, a slot or a magitek attack: 0x67-0x87): the build fails (rule 5); name it in `CHOICE_AVOID`. A boss has 33 values less those, so at most that many lists.
- **Something new rewrites scripts after the final boss's is written** (as build-time scaling does) without asking `keeps_value`: the build fails (rule 4).
- **Something new hooks C2/1B22-1B27**, or changes what `$3A2C-$3A2F` hold when an attack is chosen: rules 1 and 2 read them. A second hook at C2/1B25 fails the build (the bytes are reserved once); a boss cannot use both `command_attacks_mod` and `choices_mod` (a choice entry can throw: `(item, target, 0x08)`).
- **A choice inside an 0xF0** (one of three): not supported, and asserted.
- **A helper with a script of its own that uses these values** must be in `HELPER_ENEMIES`.
- **A boss's script over 384 bytes that does not fit**, or more flags that add script bytes: the build fails with "Not enough space", as before.
- **Bank C2 runs out of room.** The hooks' code there is kept to a few bytes each (the tests are in bank F0), because with many flags bank C2 is nearly full: King Pug's hard mode with the playtest flags failed to build when 40 bytes were added there. A build that fails with "Unable to allocate block" in a boss's code is this; `build_packs.sh` (every boss with the full playtest flags) is the check.
- **With `-sfb`**, the spells written in a boss's script are scaled, by design: his themed turns change. The attacks in choice lists do not.

## Targets and timing in a script's turn (2026-12-23)

Two things about how the game reads a monster's script, behind most of the bugs of the 2026-12-23 pass.

**A target named for one attack stays.** The reader keeps the script's target in `$FC` and copies it to the action's targets for every attack it queues (`C2/1B28`). It is set again only when the reader starts a block (`C2/1A9B`, from the copy made as the script starts: none in a turn, so the game aims the attack itself). So in `Target(x), A, B` both are on x, and that is how the game's own scripts use it. A choice with a target of its own (`choices_mod`: a script target, or `own_targets` code) sets `$FC` the same way: whatever follows it in the same turn, and names no target, inherits it. Kijin's Targeting+ comes before every turn's attacks, and Number 060's Haste and Death Pact before a third-stage turn's.

- After an attack with a target, give the next one its own: `Target(0x47)` in the script or `(attack, 0x47)` in a choice list clears the targets, and the game then aims the attack as it would have (`AS_AIMED`). `0x45` is who hit the monster last (Kijin's answers).
- A choice entry with no target keeps the script's on purpose: `Target(x), Spell(choice)` is how Reactor EX and others aim a whole list.

**A turn is read at once, and carried out after.** The reader runs through the turn's commands up to `EndTurn` and queues what they ask for; the queue is then carried out in order. What is decided as the script is read: conditions, a choice's pick, and a choice's target (`own_targets` code runs then). What is carried out in its place in the queue: the attacks, and also `Arithmetic` and `Bits`.

- A variable set by `Arithmetic` is set after every choice of that turn was read. Kijin's opener set "nobody is marked" that way, after Targeting+'s code had marked someone: it marked again on the next turn. A variable the choices' code depends on is set by that code (a bit of variable 0 for "has begun": 0 to 3 start from none every battle).
- The second attack of a turn is aimed before the first has landed. When the first can kill who the second is for, make the second a turn of its own (`EndTurn`), and if it should follow with no wait, set the monster's wait to `$FFFF` (`$3218`) as the first one's damage is applied: the game leaves it there when the turn ends, and the next turn starts at once. Kijin's GrandTrain and Ultima do that for Ianuki.

**A monster's throw.** The game's damage for a thrown weapon at a final boss's level is more than a damage can be: most weapons come out as 9999, and the strongest wrap around to a few thousand. Neither says anything about the weapon. Kijin's throws have their damage set where it is applied.

## The Throw freeze (2026-12-21)

Kijin's choices that throw (`(item, target, THROW)` entries of `choices_mod`) froze the game as the item's name was shown.

- **Cause.** `choices_mod` names its scratch bytes `count, number, target, command = 0xee, 0xef, 0xee, 0xef`. A loop that validates the lists, a few lines on, assigned `attack, command = ...` for each entry: from there `command` was the last entry's command (0, for an attack), and every `STA command` / `LDA command` of the hook was of `$00`. `$00` and `$01` are the graphics code's zero (bank C1 loads its counters with `LDY $00`): with 8 there, the loop that reads a window's four numbers (C1/53AC) does not end, and writes over memory.
- **Why it was not seen.** A plain attack's command is 0, so the hook wrote the 0 that was there. Kijin is the only boss with a command in a choice, and his throws are on turn 6 at the earliest: the earlier emulator runs of the four bosses did not go that far.
- **The fix** is the loop's variable names, and an assert after it that the four scratch bytes are what they were.
- **How it was found**, for the next freeze: markers. A stub in free ROM that writes a byte to unused memory (`$7E1E00+n`) and runs the instructions it replaces, called by `JSL` from a site of four or more whole bytes; the harness prints which markers were written each frame (`BEACON=1` in `kj_test.py`; `beacons.py ROM OUT site:size ...` on the notes branch). Halving the path from "the name is prepared" (C2/3666) to "the animation starts" (C1/B766) took five builds. The game's own monsters throw weapons (script command `F6 01`): the Throw command itself was never at fault.
- **`-sfb` and the bosses' own numbers.** With `-sfb` the boss's HP and MP are scaled by the seed's HP/MP scaling flag (`-hma`, `-hmh`, `-hmce`, `-hmced`, ...), not by the party's level as such: the stat, divided by the monster's own level (71), times a scaling level, which is the flag's count times its factor, between 3 and `-msl`. With the playtest's `-hmced 2 -msl 40` the scaling level is twice the characters, espers and dragons the player has, 40 at the most: Number 060's 65535 HP and 4500 MP are 36920 and 2520 there (56%), and 7384 and 504 for a test seed's four starting characters and nothing else (scaling level 8), which is where the small numbers in earlier notes came from. Thresholds scale with them: the scripts' are percentages of his most HP, and Number 060's stage thresholds (the only ones written as numbers, in `stage_condition_mod`) are with `-sfb` the same parts of his most HP and MP, worked out in the battle. Without `-sfb` the build is what it was, byte for byte. **MP costs do not scale** (Hans, 2026-12-21): at the cap it pays full costs from 56% of its MP; at a low scaling level (504 MP, say) it dies of 0 MP within a cast or two of its second stage. The playtest packs are without `-sfb`.
