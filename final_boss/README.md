# Final bosses

`-fb VALUE` (`--final-boss`) chooses who the last tier of the final battle is.

| Value | Final boss |
|-------|------------|
| `kefka` | Final Kefka, the default choice. If `-fb kefka` is declared, it is dropped from the flag string |
| `ultimaro` | Ultimaro: a giant Umaro, fast and aggressive |
| `uncleulty` | Uncle Ulty: a giant Ultros, lots of status effects |
| `grampaluma` | Grampaluma: a giant Dadaluma, fast and supported by ChromeFists |
| `kingpug` | King Pug: a giant Pug who walks up to the party and stabs, with WallChange and slow/stop/sleep magic |
| `czardragon` | CzarDragon: the game's unused boss, omnimage with all eight elements |
| `juggernaut` | Juggernaut: a giant TunnelArmr, high defense, counters magic, and zaps your MP |
| `negarapa` | Negarapa: a giant Nerapa, specializing in condemn, death, and fractional HP reduction |
| `atmorpheus` | Atmorpheus: big brother of AtmaWeapon and Atma, high defenses, heals himself, many weaknesses |
| `random` | One of the above, chosen randomly. Choice is named in the spoiler log |

## Battle programs

Each bosses **battle program** is listed first (the turn order and odds, using the names the attacks have in the battle), followed by a description of their unique attacks. **Keep the programs up to date when a script changes**: this record should always match what is in the game. Write amounts as decimals or fractions (1.2x speed, 1/3), and every turn as its three choices (A / B / C), not as odds in words.

How to read them:

- Each turn the boss does the first thing, from the top, whose condition is true. "Every turn" entries are extra: they are done and the turn goes on with what follows.
- A numbered list is one turn per entry, in order, then again from its first entry.
- "A / B / C" is one of the three, 1/3 each: a name written twice is 2/3 ("Tentacle / nothing / nothing" is Tentacle 1/3, nothing 2/3). "Then" is a second action in the same turn.
- HP conditions are percentages of his full HP. He changes list as soon as his HP crosses one (also upward, if he is healed), and the new list starts at its first entry.
- Battle is his plain attack. With `-sfb` and ability scaling (`-ase`, `-asr`), the spells in a program (Ice 3, Train, Fallen One, Meteor, Ultima...) are scaled as final Kefka's are; the boss's own attacks are not.

## Sketching a final boss

Sketch has two outcomes for an enemy (one 1 time in 4, the other 3 in 4). Final Kefka's are his special and Ultima. For each of the others both are the same attack: the most powerful of his own that damages him (`SKETCH` in his class). They were measured by having each boss use his attacks on himself, which is what Sketch does with the game's own rules: the attack is done with the monster's level and stats.

| Boss | Sketched | To him | The next best |
|------|----------|--------|---------------|
| Ultimaro | Yeti Punch (his special) | 9999 | Yeti Blast 3400, U'ghaaaa 3150. Ice Age and Storm heal him |
| Uncle Ulty | Tentacle (his special) | 9999 | the Tentacle attack 7050, Ink Blast 3500, Gumbo 3100. Tsunami and CleanSweep heal him |
| Grampaluma | Tiger Claw (his special) | 9999 | Chi Shock 3000, Eye Gouge 2600, Throat Jab 2450, Sweep 1300 |
| King Pug | Cleaver | 9999 | Stab (his special) 9999 too, Grudge Ray 2900, Life Mine 2450 |
| CzarDragon | Ultima | 4100 | Flare Star 2850, Megiddo 2200, Flare 1700. Royal Claw misses him, Aqua Rake heals him |
| Juggernaut | Flare Star | 5680 | WaveCannon 3850, Giga Volt 3700, Crush 3600, Drill 3500, Diffuser 2250 |
| Negarapa | Demon Whip (her special) | 9999 | Last Rites 2900, Flare 1750. Flare Star heals her; Demi and Shimsham miss her |
| Atmorpheus | Quake | 6050 | Breach 3000, GrandTrain 2250, Pierce 2000. Flare and Meteo bounce off him. He is weak to earth and does not float; the Quake hits everyone on both sides who does not float, the party too |

- A special is 4x his Battle, which the boss's own defense lowers: it is 9999 to every boss but Juggernaut (and CzarDragon, who no longer has his in his turns).
- No boss's Goner (U'ghaaaa, Gumbo, Chi Shock, Grudge Ray, Megiddo, Soul Flare, Last Rites, Empower) is what sketching him does: those are his own. (Empower would be 9999 to Atmorpheus: half of its target's most HP.)
- With `-scis` (Sketch and Control with the sketcher's stats) the attack is done with the sketcher's level and magic power or vigor, and these numbers change. Cleaver does not depend on stats; Flare Star is 80 x the level used.

## Ultimaro

Umaro at 2x the size of his sprite (with the shadow under his feet removed).

**Stats:** final Kefka's, with +5 levels (after scaling and objectives) and 1.2x speed. Absorbs ice, as Umaro does, and as with a Rage Ring on he absorbs fire and takes no damage from bolt: poison is his one weakness (Umaro's are fire and poison; final Kefka nullifies poison and has none). He can not be poisoned: Poison and Bio do their damage, doubled, and do not set the status. Final Kefka is protected from every status; Ultimaro is not from Safe, Shell, Haste and Regen (the green cherry's), nor from Slow and Seizure, which the game blocks or allows together with Haste and Regen. So the party can slow or sap him, and Dispel takes the cherry's statuses off.

### Battle program

**Below 13% HP** (if he is charging up from the list below when his HP gets here, he does that one first):
1. "Yeti used a Green Cherry!", he gets Safe, Shell, Haste and Regen, and he charges up as a green cherry appears
2. U'ghaaaa
3. N. Cross / Jump / Jump

**At 53% HP and below:**
1. "Yeti used a Green Cherry!", he gets Safe, Shell, Haste and Regen, and he charges up as a green cherry appears
2. U'ghaaaa
3. Yeti Punch / Ice 3 / Enrager, then Yeti Punch / Battle / Battle
4. Enrager / Yeti Punch / Jump, then Yeti Punch / Jump / Battle

**Above 53% HP:**
1. Ice Age
2. Battle / Battle / Yeti Punch
3. Storm / Enrager / Yeti Punch
4. Battle / Battle / Yeti Punch
5. Ice 3 / Train / Yeti Punch
6. Battle / Battle / Yeti Punch
7. Surge / Battle / Yeti Punch

**When he is hit** (not while he charges up or in the turns after U'ghaaaa):
- Below 17% HP, when damaged: nothing / Battle / Ice Age
- Below 49% HP, when damaged: nothing / Battle / Yeti Blast

**When he dies:** the final death, and every enemy goes with him.

### Attacks

- **Ice Age** is where final Kefka has Fallen One: ice damage on the whole party with the power of Ice 3 (122) and the animation of Absolute 0, and it freezes some of those it is cast on, picked at random among those not protected from it: always one, a second 1/2 of the time, and a third 1/4 of the time (1/2 of the times there is a second). Never a fourth. It is a new attack (in the place of Confusion, which nothing uses), so it is not scaled.
- **N. Cross** is the game's: no damage, and it freezes.
- **Yeti Punch** is Havoc Wing (his special: a blow at 4x damage), with the animation of Umaro's Tackle.
- **Yeti Blast** is HyperDrive, renamed, in white.
- **U'ghaaaa** is Goner, renamed, in blue: the background turns a red violet, then purple, then blue and stays blue, he turns blue, and the streaks are blue and white. (The animation's color commands only take colors away from the background: the final battle's is gold, which without its green is a red violet, not purple.)
- **Enrager** overwrites Revenger: casts the Bserk spell on the whole party at 0.5x its hit rate (75), not blocked by Reflect or Runic.
- **Jump**: as Umaro jumps. Ultimaro lands 2 to 4 times (as with a Dragon Horn).
- A green cherry replaces Kefka's laughing severed head. Its art is `graphics/green_cherry.py`.
- **The green cherry** does for him what it does for Umaro in his cave, whose text says "Power 100 times up! Defense up, Mag Def up, Speed up, Recovery up": his script sets Safe, Shell, Haste and Regen on him (nothing for power, beyond the attacks he then has). Ultimaro gets the four with the text, each time he eats one: they stay unless dispelled, and the next cherry sets them again. His Regen heals about 240 a tick.

## Uncle Ulty

Ultros at 2x the size of his sprite, without his shadow, and low enough on the screen to be clear of the textboxes at the top.

**Stats:** final Kefka's, with +5 levels (after scaling and objectives), 1.0x speed, 0.9x magic defense (122), and 65535 HP (1.1x Kefka's 62000 would be 68200: 65535 is the most an enemy can have, 1.057x). Absorbs water.

### Battle program

**Every turn, before the turn's own entry** (his timer is his own: it starts again each time he does one of these, and a unit of it is about 2 seconds):
- While he holds one of the party, once the timer is past 10: Discard (he lets them go).
- While he holds no one, once the timer is past 8: Seize on one of the party who is slow (the first of them in the party's order), or Entwine if none is.

**Below 13% HP** (if he is charging up from the list below when his HP gets here, he does that one first):
1. "Gwee-hee-hee...", "It's my special recipe!", and he charges up as a shrimp appears
2. Gumbo
3. Tsunami

**At 53% HP and below:**
1. "Gwee-hee-hee...", "It's my special recipe!", and he charges up as a shrimp appears
2. Gumbo
3. Tentacle / CleanSweep / Imp Sonata, then Tentacle / nothing / nothing
4. Train / Tentacle / Imp Sonata, then Tentacle / Tentacle / nothing

**Above 53% HP:**
1. Tsunami
2. Battle / nothing / Tentacle
3. Fire 3 / Train / Tentacle
4. Battle / nothing / Tentacle
5. Ice 3 / Train / Tentacle
6. Battle / nothing / Tentacle
7. CleanSweep / nothing / Tentacle

**When he is hit** (not while he charges up or in the turns after Gumbo):
- Below 17% HP, when damaged: Ink Blast, then Ink Blast (each on one of the party)
- Below 49% HP, when damaged: nothing / Battle / Ink Blast

**When he dies:** the final death, and every enemy goes with him.

### Attacks

- **Tsunami** is where final Kefka has Fallen One: water damage on the whole party (CleanSweep with a power of 100 for its 50, and CleanSweep's animation and sound), and each one it hits is an imp or slow, one of the two at 1/2 each. One who is protected from the one chosen gets the other: with RunningShoes (which protect from Slow) it is always Imp, and only one protected from both (a Ribbon) gets neither. It is a new attack (in the place of Confusion, which nothing uses), so it is not scaled.
- **Seize, Entwine and Discard** are the game's, as the Tentacles of Figaro Castle use them. Entwine slows the whole party. Seize takes one who is slow out of the battle: he stretches out to them, they are held on the tentacle he holds up (the game puts the one a monster holds at the middle of the monster, which for him is behind his body: `seized_position_mod` puts them at (112, 38) on the screen when the holder is the final boss) and can not act or be targeted, and they are drained at each of his ticks, at 6x the game's amount (about 370 HP for a test party, where a Tentacle's is about 60; it heals him) until he discards them. In the test he held one for 20 to 27 seconds, and seized again about 23 seconds after a discard. Unlike the Tentacles, who do nothing else while they hold someone, his turns go on.
- **Tentacle** is Havoc Wing (his special: a blow at 4x damage), with the looks and sound of the Tentacle attack.
- **Ink Blast** is HyperDrive with its palettes in ink, and it blinds.
- **Gumbo** is Goner, in blue and black where Goner was red. It blinds everyone it hits, and may muddle each of them, as his Lv.3 Muddle did: a hit rate of 65 against magic block, rolled for each target (`status_chance_mod`, a special effect for the attack, since its own statuses always take).
- **Imp Sonata** is Revenger remade: the Imp spell on the whole party with a hit rate of 110, which Reflect and Runic do not stop. As the spell does, it turns an imp back.
- The shrimp is in the place of Kefka's laughing head (`graphics/shrimp.py`).
- Seize, Entwine and Discard are blocks at the top of his script that end on a condition which is never true (`chance_condition_mod`), so the turn goes on. What a block does is done after the whole turn is read, so only one of them is true in a turn: each seize asks that the characters before its own are not slow, and Entwine that none is.
- From final Kefka's script: the CleanSweep above 53% was Bolt 3, and the one at 53% and below was Train. Fire 3 and Ice 3 stay.

## Grampaluma

Dadaluma, in purple pants (the strong reds, oranges and yellows of his palette in purple: his ornaments too), at 1.21x his size (107x68 pixels; he is 88 wide, so the most that fits a formation's 128 pixels is 1.43x, which crowded the screen and its sprites). He calls in two ChromeFists, as Dadaluma does his Iron Fists.

**Stats:** final Kefka's, with +0 levels, 1.2x speed and 0.8x vigor (the power of his blows: Battle, Tiger Claw and the jump). Weak to poison, as Dadaluma is, and to fire (final Kefka takes no damage from poison and has no weakness; he is still protected from the poison status). He can be slowed and hasted.

### Battle program

**Every turn** (extra actions: his turn goes on with the lists below):
- When his timer is above 30 (about a minute; it then starts over) and both ChromeFists are dead or gone: he whistles and calls in two. They are not in the battle at its start.
- Once, below 25% HP: X-Potion / X-Potion / Potion, 3 times, then Safe on himself.
- Once, when he has been hit by Fight 4 times: he throws a Wing Edge at a random character.
- Once, when he has been hit by Magic or X-Magic 4 times: he throws a MithrilKnife at a random character and jumps. This one is his turn: his list then starts at its first entry.

**His first turn** is the first entry of his list: he has no opening attack, and final Kefka's entrance does not use up a turn.

**Below 13% HP** (if he is charging up from the list below when his HP gets here, he does that one first):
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

**When he is hit:**
- By Fight: one more hit counted for the Wing Edge (and then what follows)
- By Magic or X-Magic: one more hit counted for the MithrilKnife and the jump (and then what follows)
- Below 17% HP, when damaged (not while he charges up or in the turns after Chi Shock): Shadow Edge / Time Warp / Rflect
- Below 49% HP, when damaged (the same): nothing / Battle / Time Warp

**When he dies:** the final death, and every enemy goes with him.

**ChromeFist, each turn:** a thrown Dirk at a random character (1/2), or Battle 2 times (1/2).

The heal usually takes him back above 53% HP (an X-Potion is 9999 HP to him): he then leaves the list he was in, Chi Shock or not, and starts the one above 53%.

### Attacks

- **Tiger Claw** is Havoc Wing (his special: a blow at 4x damage), renamed.
- **Eye Gouge** and **Throat Jab** are blows on one character with 0.33x Tentacle's power: Eye Gouge blinds and Throat Jab mutes. They are physical and hit as a monster's own blow does (hit rate 100): they can be dodged, an Image takes them (the blow misses, and 1 time in 4 the Image is gone), and they miss a vanished character (Clear), who stays vanished. They look and sound like the specials of the game's that have those names: Gold Bear's Gouge and Gigantos's Throat Jab. Eye Gouge is in HyperDrive's place (only the final boss has it, and he no longer does), Throat Jab in the place of Clear, which nothing uses.
- **Chi Shock** is Goner, and also saps everyone it hits. He charges up before it as final Kefka does, without the laughing head (it is replaced by an empty picture).
- **Time Warp** is Revenger remade: Slow 2 on the whole party (hit rate 150, which Reflect and Runic do not stop), and Haste for every enemy in the battle, whether it hits or not. An enemy protected from Slow or Haste is protected from both, so he and the ChromeFists are protected from neither.
- **Sweep**, Dadaluma's special, is an attack of its own (in the place of Confusion, which nothing in the game uses): an attack on one character, which saps. It is magic with no element, which is not reflected and can not be dodged: it goes through an Image (which stays), hits a vanished character (who is then no longer vanished, as with any magic), and is lowered by magic defense and Shell where the others are by defense and Safe. Its power is 0.67x Tentacle's: about 1750 to a magic defense of 100 (measured), a little under 2/3 of an Eye Gouge or Throat Jab at that defense. It is there to interrupt, not for its damage. It looks and sounds like Dadaluma's own Sweep: the blow his special attack is shown with (`attack_special_animation_mod`). It also interrupts the character it hits: what they had chosen to do and not yet done is dropped, their wait to act starts over (the bar goes back to empty and fills again), and if they were choosing what to do their menu closes and goes to the next one who is ready. They are not otherwise hindered. It is what the game does to a character when Control over them ends (C2/0783).
- **MithrilKnife** is thrown at a character. **Shadow Edge** is thrown too, and as in the party's hands it is for the thrower: it gives him an Image (a blow misses him, and 1 time in 4 the Image is gone). **Rflect** is the spell, on himself: spells bounce off him for a while. Final Kefka is protected from both statuses; he is not. **Jump** is Ultimaro's (2 to 4 landings).
- He has no Train, HyperDrive or Fallen One, and no turn of his lists is nothing. Above 53% HP the six turns have Battle 3 times, Eye Gouge 3, Throat Jab 3, Sweep 4, Tiger Claw 4 and the MithrilKnife once.

### ChromeFists

A ChromeFist is a Scrapper (the highest of the enemies with the Iron Fist's looks: speed 37, defense 125, magic defense 145, absorbs poison) with 3500 HP, level 38 (the Scrapper's is 34), vigor 14 (10) and evade 60 (120), in a dark chrome palette (the Iron Fist's colors by their brightness, as greys). It is an enemy of its own in the place of one no formation has (382), so the others are as they were. It is protected from all statuses but death, slow and haste. When Grampaluma dies they go with him.

### How his script is made

A script is blocks: each turn, from the top, the first block whose conditions are all true is the monster's turn. What Dadaluma does (the call, the heal, the Wing Edge) is blocks before final Kefka's, so they are tested every turn. A block that ends a turn also has the script start over, which for final Kefka's is Fallen One, so each of them ends with a condition that is never true: what is before it is done, and the turn goes on with final Kefka's script where it was. The hits are counted the same way where his script answers being hit, before what final Kefka's does there.

## King Pug

Pug (the green one) at 3x the size of his sprite in this game, crowned (96x97 pixels). The sprite is not the game's own scaled up: it is Pug as a later release of the game drew him, brought down to these pixels in the colors of Pug's palette (`graphics/king_pug.py`), so the folds of his robe, his knife and the flame in his lantern can be made out. The crown is drawn at the same size of pixel: two golds that take the place of two colors of Pug's palette (the brighter for the three near points and the band, the darker for the two far points between them). The glow of his lantern before Grudge Ray (`graphics/lantern_glow.py`) is the glass of this sprite's lantern, lit.

**Stats:** final Kefka's, with +0 levels, 1.15x speed, 1.2x vigor (the power of his blows: Battle and Stab) and 65535 HP (1.057x). Absorbs water, as the pugs do, until his first WallChange.

### Battle program

He walks up to the party as the Pugs do. Every turn of the lists below ends with a step forward (8 pixels), and his steps are counted. Each turn he first looks at the count:

- **Cleaver**, and he is back where he started with no steps taken, when he has taken **6 steps**, or **4** at 53% HP and below, or **3** below 13% HP. The Cleaver is the whole turn. He cleaves as soon as he has that many steps *or more*: if his HP falls to 53% when he has taken 5, his next turn is the Cleaver.

**His first turn** (as he appears, before the party has a turn):
- "......", his lantern lights up and shines, and Grudge Ray at once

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

After a Cleaver the list of his HP starts again at its first turn. When his HP crosses into another list he keeps the steps he has, and that list starts at its first turn.

**When he is hit:**
- When an attack with an element (a spell, or a weapon with one) damages him: WallChange. Nothing else below is done for that hit. An attack with no element, or one that does him no damage (he takes none from 7 of the 8 elements after a WallChange, and absorbs one), does not.
- Below 17% HP, when damaged: Life Mine, then nothing / Life Mine / Lullaby
- Below 49% HP, when damaged: nothing / Battle / Life Mine
- At 49% HP and above, when damaged: nothing / Battle / Battle. Final Kefka does nothing when hit there.

**When he dies:** the final death, and every enemy goes with him.

### Attacks

- **Cleaver** is where HyperDrive was (only the final boss has it, and he no longer does): a blow on one of the party for 9999, whatever the defenses. It can not be dodged and an Image does not take it; as a blow it misses a vanished character (Clear). It looks and sounds like the Pugs' own blow.
- **The walk** uses the Pugs' own step (a script's animation 04). The way back is his own (`walk_mod`): the Pugs' is 8 steps whatever was taken. At 6 steps his lantern is beside the party.
- **Stab** is Havoc Wing (his special: a blow at 4x damage), renamed. (The pugs' own Cleaver is 8x.)
- **WallChange**, on himself: he is weak to one element (chosen at random each time), takes no damage from the other seven, and absorbs one of those. Attacks with no element are as they were.
- **Weakness spell** is the spell Master Pug casts for the element he is weak to: fire Ice 3, ice Fire 3, bolt W Wind, poison Pearl, wind Bolt 3, pearl Bio, earth CleanSweep, water Quake. Before his first WallChange it is Battle. (`WEAKNESS` in `data/enemy_script_custom_commands.py`: an attack value a script can choose as it does attacks.)
- **Life Mine** is an attack of its own (in the place of Confusion, which nothing in the game uses, as Grampaluma's Sweep is: a seed has one final boss): Step Mine's looks, on one character, for that character's experience / 85, whatever the defenses (3/4 of the first version's / 64). 803 at level 30, 1931 at level 40, 2762 at level 45, 3802 at level 50, 6606 at level 60, and 9999 from level 69 on: more than a character's HP without bonuses from about level 50 (`experience_damage_mod`). A character who joins at a level has that level's experience.
- **Lullaby** is Revenger remade: the Sleep spell on the whole party with a hit rate of 90 (the spell's is 111), which Reflect and Runic do not stop.
- **Stop** is the spell, on one character.
- **Slow 2** is the spell, on the whole party.
- **Grudge Ray** is Goner, renamed, in green and gold where Goner was red: the background and he turn green, then gold, then green again, and its streaks are gold (`goner_colors_mod`). It may also stop each one it hits: a hit rate of 65 against magic block, rolled for each target, as Uncle Ulty's Gumbo may muddle. It stops no more than two: the others it hits are slow, as is one who is protected from Stop (`grudge_ray_statuses_mod`). Before it his lantern lights up and shines: a picture of its glass lit, with rays (`graphics/lantern_glow.py`), is shown over it in the place of Kefka's laughing head and taken away. The picture can only be put in steps of 16 pixels (`goner_sprite_mod(..., move)`), so he is where in his mold puts the glass under it (`giant_sprite_mod(..., lower, right)`), and the lit glass is 4 pixels below the middle of the picture.
- He has no Fallen One, and Grudge Ray only at the start: its lantern glow is placed for where he starts. No turn of his lists is nothing. When he is hit below 49% HP, Life Mine is where final Kefka has HyperDrive.

## CzarDragon

CzarDragon, a boss the game has an enemy for and never uses. His sprite is the one a later release of the game gave him, with wings and a tail (`graphics/czar_dragon.py`: from a picture of it, 118x111 pixels in 15 colors), shown at its own size, which nearly fills a formation's 128 pixels, and low enough to be clear of the boxes at the top. The enemy's own looks in this game are the Blue Dragon's sprite in a black, red and gold palette (64x96 pixels).

**Stats:** final Kefka's, with +0 levels, 1.2x speed, 0.9x defense (105), 1.2x magic defense (162) and 1.15x magic power (9 for 8: his spells do about 1.1x). He takes half the damage of fire, ice and bolt, absorbs wind (his own Merton, fire and wind, hits both sides and heals him) and takes the full damage of poison (final Kefka takes none), pearl, earth and water. He flies, as final Kefka and every final boss does (Float, which is not taken away), so what misses those who float misses him: his own Quake, which hits both sides, and the party's.

### Battle program

**His first turn** (as he appears, before the party has a turn):
- Fallen One. His wait to act then starts over as after any turn: each of the party has a turn before his next. It does not come again.

**Below 13% HP** (if he is charging up from the list below when his HP gets here, he does that one first):
1. "Mwa ha ha... Prepare yourselves!", and he charges up as his eye flashes and fire comes out of his nostrils
2. Megiddo
3. Meteor

**At 53% HP and below:**
1. "Mwa ha ha... Prepare yourselves!", and he charges up as his eye flashes and fire comes out of his nostrils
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

**When he is hit** (as final Kefka):
- Below 17% HP, when damaged (not while he charges up or in the turns after Megiddo): nothing / Battle / Ultima
- Below 49% HP, when damaged (the same): nothing / Battle / HyperDrive

**When he dies:** the final death, and every enemy goes with him.

### Attacks

- **His eight elements**, the highest attack of each that an enemy can use on the party: Fire 3, Ice 3, Bolt 3 and Bio (one character), Pearl (one character), Aero (wind, the whole party), Quake (earth, everyone on both sides who does not float: he does) and El Nino (water, the whole party, not dodged). With ability scaling at random (`-sfb -asr`) these are scaled as final Kefka's spells are and may not keep their elements.
- **At 53% HP and below** three of them are stronger: Merton (fire and wind, everyone on both sides, not dodged: he absorbs it), N. Cross (ice: it freezes whom it hits, at random among the party, with no damage) and Giga Volt (bolt).
- **Royal Claw** is where final Kefka has Havoc Wing, in 3 turns of the lists above where Kefka has it in 9: it takes 7/8 of the HP one character has (8749 of 9999, measured), whatever the defenses. It is an attack of its own (in the place of Confusion, which nothing uses: Lode Stone's data with 14/16 for its 12/16), with the looks and sound of his special. It is a blow, and hits as his Battle does (hit rate 100): it can be dodged, an Image takes it (the blow misses, and 1 time in 4 the Image is gone), and it misses a vanished character (Clear). As all the game's attacks of this kind (Demi, Quartr, Launcher, Lode Stone) it misses one who is protected from instant death (a Safety Bit or Memento Ring). Alone it never kills.
- **Where final Kefka does nothing** he casts: Flare (no element, one character, whatever the magic defense), Flare Star (fire, the whole party: 80 x the target's level, shared among those it hits, whatever the defenses: 900 each to four at level 45), Aqua Rake (wind and water, the whole party) and Bio Blast (poison, the whole party, and it poisons and saps: at 53% HP and below, where Bio was). No turn of his lists is nothing.
- **Megiddo** is Goner, renamed, and it sets one status on each one it hits, chosen for each: Dark, Poison, Imp, Mute, Muddle, Sleep, Slow or Stop, 1/8 each (`random_status_mod`). One who is protected from the status chosen gets none. As he charges up before it his eye flashes and fire comes out of his nostrils: a picture of them (`graphics/czar_fire.py`) is shown over his head in the place of Kefka's laughing head and taken away, as King Pug's lantern lights up.
- **Terror** is Revenger remade: the Drain spell on the whole party with a power of 150 (the spell's is 38; about 1350 from each of four at a magic defense of 100, measured, where it was 840 with a power of 100 and his magic as it was), with Revenger's looks, which Reflect and Runic do not stop and which is not dodged. He gets the HP each one loses.

## Juggernaut

TunnelArmr at 1.33x the size of his sprite (127x79 pixels, the most that fits a formation's 128 pixels wide), without his shadow, low on the screen, and in chrome: his purple body in a dark cerulean chrome, his wheels and claws in bright chrome, and the red mark on his nose as it was.

**Stats:** final Kefka's, with +0 levels, 1.75x speed, 2x magic power (16: his spells do about 1.8x, measured: to a magic defense of 100, Shrapnel 3700-4100 and Giga Volt 3400 on one character, WaveCannon 1850 and Diffuser 1000 on each of four), 1.8x defense (211: a blow does 0.32x what it does to final Kefka) and 0.75x magic defense (101: a spell does 1.28x). Weak to bolt and water, as TunnelArmr is. Image, Clear, Reflect, Safe, Shell and Regen can be set on him, by the party or by his own MirrorCast (Fenrir, Phantom, Carbunkl, ZoneSeek, Kirin), where final Kefka is protected from every status. He can be sapped too: the game blocks Regen and Seizure together or not at all. Since he can be made clear, the seed has the vanish/doom fix whether `-fvd` is set or not: a spell that kills does not get past his protection.

### Battle program

**His first turn** (as he appears, before the party has a turn):
- Launcher. His wait to act then starts over as after any turn.

**Below 13% HP** (if he is charging up from the list below when his HP gets here, he does that one first):
1. "MagiTek engine going critical!", and he charges up
2. Soul Flare, and he gets Shell
3. Crush, then Crush (each on one of the party at random)

**At 53% HP and below:**
1. "MagiTek engine going critical!", and he charges up
2. Soul Flare, and he gets Shell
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

**When he is hit:**
- By Magic, X-Magic, a Lore or an Esper, at any HP and also while he charges up: TekBarrier if he does not have Reflect, or else Crush. Every time. Nothing else below is done for that hit. (It was not given while he charged up or in the turn after Soul Flare, as final Kefka's answers are not: at 53% HP and below that was half of the time, and below 13% two thirds.)
- Below 17% HP, when damaged (not while he charges up or in the turns after Soul Flare): nothing / Battle / Blaster
- Below 49% HP, when damaged (the same): nothing / Battle / Crush

**When he dies:** the final death, and every enemy goes with him.

### Attacks

- **Drill** is where final Kefka has Havoc Wing (his special, 4x his Battle, which defense lowers: 9999 to a defense of 150). It is an attack of its own (in the place of Confusion, which nothing uses): a blow on one character with half the power of his Battle, whatever the defense: 3300 to 3650, measured the same at a defense of 0 and of 150 (his Battle does about 2900 to a defense of 150). As a blow it is dodged, an Image takes it, it misses the vanished, and the back row and Safe halve it. It is shown and sounds as TunnelArmr's Drill is: a streak from him to its target (`attack_special_animation_mod`).
- **Soul Flare** is Goner with a power of 180 (18x Rasp's; Goner's is 220), and it takes from each one's MP half of what it takes from their HP, which is no more than twice the MP they have: one with 300 MP loses 600 HP and 300 MP, and one with 0 MP loses nothing (`mp_damage_mod` with `mp_cap` and `hp_twice`). With his magic power doubled, what it would do without that limit is more than 1800 to a magic defense of 100: one with 900 MP lost 1800 HP and all of the MP. He charges up before it, and in the place of Kefka's laughing head the red logo on his nose glows and gives off rays up and to the right (`graphics/juggernaut_logo.py`).
- **MirrorCast**, in the place of Revenger: he casts the esper that one of the party has equipped. A character of the party is chosen at random, and the next ones are tried if that one is dead or gone, has no esper, or has Ragnarok (which changes its target into an item). With none to cast it is Diffuser. It is named MirrorCast at the top of the screen (as the Magicite item names itself and not its esper), and the esper is shown as it is to a party attacked from behind: on his side. The party stays where it is while his esper is there (a summon hides the party; its colors still flicker dark as the esper comes and goes). It is his: it hits the party with his level and magic power, and one that heals or protects does so for him: Fenrir's Image, Phantom's Clear, Carbunkl's Reflect, ZoneSeek's Shell and Kirin's Regen take. With Golem he has a wall of his own: it has 9999 HP, and while it has any a physical attack takes its damage from the wall and not from his HP, the damage the wall took is shown on him (as for a character, it is worked out with a defense of 192 in place of his own), and Golem's hand comes up in front of him to take a Fight (`golem_mod`; the game's wall is the party's, whoever calls it). Odin and Raiden kill and Shoat turns to stone whoever is not protected. With Palidor he is carried off, and he lands on one of the party in a later turn (`carried_jump_mod`). (`MIRROR_CAST` in `data/enemy_script_custom_commands.py`. The espers that attack are kept from hitting characters by a flag of their data, which does not hold for him.)
- **Launcher**, where final Kefka has Fallen One: several strikes on the party that each take half of what HP the one hit has left (one hit twice has 1/4 left, three times 1/8). It does not kill, and it misses one protected from instant death.
- In the turns above 53% HP where final Kefka has Train he has the Launcher. (Missile, 1/4 of the HP its target has left and sap, is no longer his.)
- **Atomic Ray** (fire, the whole party), **Shrapnel** (no element) and **Diffuser** (bolt, the whole party) are the armors' attacks, where final Kefka has Fire 3, Ice 3 and Bolt 3. At 53% HP and below, **Flare Star** (Io's: fire, the whole party, 80 x the target's level shared among those it hits) and Shrapnel are where he has Train.
- **Where final Kefka does nothing** he has more of the armors' attacks: Schiller (blinds the whole party), Grav Bomb (half of the HP one character has; it misses one protected from instant death), Giga Volt and WaveCannon (bolt, the whole party: Giga Volt can be for one or for all, and as he casts it it is for all). No turn of his lists is nothing.
- **Blaster** (Io's), where final Kefka has Ultima when he is hit below 17% HP: death for each of the party it hits, with a hit rate of 70 against magic block, rolled for each. It misses one protected from instant death. It killed 2 of 4, then 1 of the 2 left, in a test.
- **TekBarrier** (the armors'), when he is hit by magic without Reflect: Safe and Reflect on himself. (It can be reflected itself: cast with Reflect it bounced to one of the party, so with Reflect he does Crush.) While he has Reflect the party's spells bounce back at the party (those that can be reflected), and a spell that bounces does not hit him, so he does not answer it. Both wear off. **Shell** after each Soul Flare is set by his script (`Misc(0x0b, 21)`), with nothing shown.
- **Crush** is HyperDrive, renamed, shown and sounding as Ultimaro's Yeti Punch is: a white burst on its target (the blow of Umaro's special, which is also that of Io's Crush). Below 13% HP he does it twice in a turn, where final Kefka has Meteor.


## Negarapa

Nerapa at 1.75x the size of her sprite in this game (66x112 pixels: taller, her head would be behind the boxes at the top of the screen), 16 pixels lower and 20 to the right. The sprite is not the game's own scaled up, which is hard to make out at this size: it is Nerapa as a later release of the game drew her, brought down to these pixels in the 15 colors of Nerapa's palette (`graphics/negarapa.py`). Death on a clock: she starts as Nerapa does, with Condemned on each of the party, and her attacks kill outright or take a part of the HP there is, with Nerapa's fire.

**Stats:** final Kefka's, with +0 levels. She absorbs fire, as Nerapa does, and is weak to ice and pearl.

### Battle program

**Her first turn:** Condemned on each of the party.

**Below 25% HP** (final Kefka's last stage is below 13%: hers is longer, for more turns of Flare Star; if she is charging up from the list below when her HP gets here, she does that one first):
1. "Mwa-ha-ha... You think...", then "...I'm going to let you escape?", and she charges up
2. Last Rites
3. Flare Star

**At 60% HP and below** (final Kefka's: 53%):
1. "Mwa-ha-ha... You think...", then "...I'm going to let you escape?", and she charges up
2. Last Rites
3. Quartr / Fire 3 / X-Zone, then Demon Whip / Doom / nothing
4. Merton / Quartr / Battle, then Flare / nothing / nothing

**Above 60% HP:**
1. Fire 3 / S. Cross / Demon Whip
2. Battle / Demi / nothing
3. Fire 3 / Doom / Demon Whip
4. Battle / Roulette / nothing
5. S. Cross / Demi / Demon Whip
6. Battle / Doom / nothing

**When she is hit:**
- Below 17% HP, when damaged (not while she charges up or in the turns after Last Rites): nothing / Battle / X-Zone
- At any other HP (not while she charges up): Shimsham / Battle / nothing, on who hit her

**When she dies:** the final death, and every enemy goes with her.

### Attacks

- **Condemned** counts down over each one's head, and Doom is cast on them when it gets to 0. In her battle the count starts at 8 + (0 to 10) + the target's stamina / 4, a number of its own for each one and each time (`condemned_count_mod`). That is 20 on average: the 14 characters start with a stamina of 19 (Strago) to 46 (Umaro), 30.5 on average, which gives 12 to 22 for Strago, 15 to 25 for Terra and 19 to 29 for Umaro. Every 4 points of stamina from espers are one more count. A count is about 2 seconds; Haste and Slow change how fast it runs. The game's own is 81 - (the attacker's level + a number below that level), and 20 at the least: at her level of 71 that was 20 for everyone, every time, and the whole party's counts ran out within a second. One who dies and is raised is no longer condemned.
- What she says before Last Rites is Nerapa's one line in the game. The box at the top holds 32 letters, so it is said in two texts, one after the other.
- **Last Rites** is Goner, renamed, and it sets Condemned on those it hits: on those who are no longer condemned. One who still is keeps the count they have.
- **Demon Whip** is final Kefka's Havoc Wing (her special: a blow at 4x damage), renamed, and shown as a red line across its target with the sound of a flail (a blow of its own in the table of the blows that specials are shown with, which no monster used).
- **Demi** takes 1/2 of the HP its target has, **Quartr** 3/4 from the whole party, and **Shimsham** 1/2. **Doom** and **X-Zone** (the whole party) kill those who are not protected from death. **Roulette** kills the one its cursor stops on, of everyone in the battle: she is protected. Reflect sends Demi, Quartr, Doom and X-Zone back at her, and they do nothing to her.
- **S. Cross** is fire on the whole party, and **Merton** is fire and wind on everyone on both sides, not dodged: she absorbs it. **Flare Star**, below 25% HP where final Kefka has Meteor, is fire on the whole party by level: 80 x the target's level, shared among those it hits, whatever the defenses. **X-Zone** is also what she may answer with when she is hit below 17% HP, where final Kefka has Ultima.
- **How she is fought:** what she does is survived by not dying to it more than by HP. Protection from death (a Safety Bit or a Memento Ring) stops Doom, X-Zone, Roulette and the Doom that Condemned ends in; Demi, Quartr and Shimsham never kill on their own, and leave the party low for her fire and her blows. A party can not all be protected and still have what else it needs, with two relics each: one who is (and has a Ribbon), with Life spells and healing, keeps raising the others, and one who is raised is no longer condemned until Last Rites.
- **When she dies** the counters over the condemned are stopped and taken away (`no_counters_in_final_death_mod`). It is the game's own bug that with any of them shown, dark bars are over the whole background while the final boss crumbles.
- Before Last Rites final Kefka's laughing head is shown as a skull with skin hanging off it: his head as it is in the game, in other colors (its four lighter colors are bone, its two darkest the skin, and what trails under the head is all skin), and a few details changed. His head is in profile, looking up and to the right: the eye is an empty socket, the nose is hollow and without its tip (the bone of a nose goes about halfway), the open mouth is empty behind the row of teeth he shows, and the lower jaw has a row of teeth too (`graphics/skull.py`).

## How a final boss is made

Every final boss is final Kefka's enemy (298), in his formation and running his battle script, made over. A final boss is a subclass of `FinalBoss` (`final_boss/final_boss.py`), whose methods are called as the seed is built:

| Method | Called from | For |
|--------|-------------|-----|
| `enemies_mod(enemies)` | `data/enemies.py`, with the other enemies | Name, stats, elements: `self.enemy(enemies)` is his `Enemy` |
| `scripts_mod(scripts)` | `data/enemy_scripts.py`, before abilities are scaled | His battle script: `scripts.get_script(self.ENEMY)` |
| `data_mod(data)` | `data/data.py`, as the data is written | Attack names, spell data, battle text |
| `battle_mod()` | `battle/final_boss.py` | Code and graphics of the battle |

`final_boss.OWN_ABILITIES` are the attacks only final Kefka has, which the other final bosses change (HyperDrive and Goner). With `-fb` (a named boss or `random`, even when the random one is Kefka, so that the scaled attacks of other enemies do not tell which it is) ability scaling (`-ase`, `-asr`) gives them to no other enemy, as they are taken out of its tiers, and with `-sfb` the final boss's own are not scaled into other attacks. Without `-fb` (or with `-fb kefka`, the default, which is not in the flags) scaling is as it was. No other enemy's script has them. In the vanilla data HyperDrive is also one of Siegfried's (enemy 55) attacks under Control, which is left as it is.

`LEVELS` is how many levels he is above final Kefka (`battle/load_enemy_level.py` adds them when the battle loads him, so they follow level scaling and the objectives' levels).

`FinalBoss` itself is Kefka: it changes nothing. It also has what the others share:

- `giant_sprite_mod(enemy, shadow_color, shadow_rows)` gives him the sprite of an enemy, giant and in that enemy's palette: at twice its size if that fits the 128x128 pixels of a large mold (a monster with a small mold, up to 64x64 pixels, does), or else as large as fits (Dadaluma, 88 pixels wide, is 1.45 times his size), or at `scale = (factor, divisor)`. The enemy needs 4bpp graphics. A shadow under its feet can be removed.
- `giant_sprite_mod(..., pixels = rows, palette = colors)` shows a sprite drawn for him (rows of palette indices) in the place of the enemy's, and 16 colors in the place of the enemy's palette.
- `giant_sprite_mod(..., lower = pixels)` puts a sprite less high than the mold lower in it, to be clear of the boxes at the top of the screen. His place in the formation is Kefka's, so the death animation is too.
- `golem_mod(hp, hand = (130, 88))` gives him Golem's wall when he calls it: physical attacks do him no damage until they have done it this much (the damage is shown, and taken from the wall). Golem's hand is shown at `hand` on the screen when the wall takes a Fight (the game only shows it for a character: the Fight animation is given Golem's block for him too, and the hand's place, which the game reads from the character, is given).
- `no_counters_in_final_death_mod()` stops the Condemned counters and takes them off the screen when the final death starts: with any of them shown, the game draws dark bars over the whole background while the final boss crumbles (its own bug).
- `SKETCH = "attack name"` in the class is what sketching him does (both outcomes); `None` keeps final Kefka's.
- `mp_damage_mod(data, attack)` has an attack take from its targets' MP what it takes from their HP.
- `half_damage_mod(elements)` has him take half the damage of elements, which an enemy's data has no place for.
- `random_status_mod(data, attack, statuses)` has an attack also set one of 8 statuses, chosen for each target it hits.
- `goner_sprite_mod(pixels, palette)` shows a 32x32 picture where Kefka's laughing head appears before Goner.
- `goner_text_mod(data, text)` is what is said before Goner. A line holds some 32 letters.
- `special_attack_animation_mod(attack)` gives his special attack (Havoc Wing) the looks and sound of another attack.
- `party_status_attack_mod(data, spell, hit_rate)` makes Revenger a spell cast on the whole party.
- `add_palette(colors)` adds a battle animation palette (there is room for 8).

To add a final boss:

1. Write its class in a module of its own here. `ultimaro.py` is the example.
2. Add its name and class to `_FINAL_BOSSES` in `final_boss/__init__.py`. The name is the `-fb` value.
3. Add `-fb <name>` to `EXTRA_FLAGS` in `tests/rom_smoke.py`.

Rules to keep:

- Change nothing unless the final boss is chosen. With `-fb kefka` a seed must be what it was before the final boss existed: no space allocated, no random number drawn.
- The order of final bosses in `_FINAL_BOSSES` is what `-fb random` chooses from. Add new ones at the end, or old random seeds change.
- A final boss that changes something shared (an attack another enemy uses, an animation, a palette) changes it for the whole seed. Ultimaro only changes what final Kefka alone uses: check before reusing.
- `helpers_mod(enemies, helper, positions, boss_position)` puts helpers in his formation, and `helpers_layout_mod(boss_tiles, helper_tiles)` makes the room for their graphics. A formation's monsters share 16x16 tiles of graphics (128x128 pixels) which its mold divides between them, and the final formation's mold gives all of it to one monster: this adds a mold (13) where the boss has the top and the helpers a row under him. The molds, the sprite lists of each mold's monsters, the pointers to both and the sprites themselves are all moved to bank F0 to make room for it (bank C2 has little). In the final battle the monsters are drawn as sprites of 32x32 pixels, which do not divide such a mold, so the code that writes them is taught 16x16 sprites for what is left at the right and bottom of each monster (`_small_sprites_mod`). Not handled: a monster of this mold flipped (the flipped lists assume 32x32 sprites), which the final battle does not do.
- `helper_enemy_mod(enemies, source, name)` makes the helpers an enemy of their own from another (`HELPER_ENEMY`), and `helper_palette_mod(source, palette)` gives them that enemy's looks in another palette (`monster_palette(enemy)` reads one).
- `chance_condition_mod()` adds a script condition the game does not have, in the place of one it does not use: `If(CHANCE, n, 0)` is true n times in 256. Conditions are tested as the script is read and variables are set when the turn is taken, so a choice between two blocks is made by a variable set from the chance the turn before (the ChromeFists' script).
- `party_statuses_mod(data, attack, statuses_byte, statuses)` makes an attack also set statuses on every enemy in the battle. `new_attack_mod(data, attack, source, name, animation_source)` makes an attack nothing uses into a new one. `jump_mod()` and `jump_animation_mod()` are the Dragon Horn jump and its landings. In a script, `JUMP` and `THROW` (`data/enemy_script_custom_commands.py`, `command_attacks_mod`) can be chosen as attacks are.
- The final boss's death (he crumbles from his feet up as he sinks) is made for final Kefka: it crumbles the formation's 16x16 tiles of graphics from the last row up, and puts the falling sand on a layer at (16, 16), where Kefka is. With the helpers' mold `_helpers_death_mod` puts the sand's layer where the boss is and starts the crumbling at his last row (the rows under his are the helpers', which crumble at once). A boss alone in the formation at Kefka's place, as Ultimaro and Uncle Ulty are, needs neither.
- `damaged_condition_mod()` adds another script condition in that same place (a final boss has one or the other): `If(DAMAGED, 0, 0)` is true when the monster has lost more HP than at its last test, for a block of the answers to being hit ("this hit damaged him": put it first in the block). The game's own "if damaged" (0x05) is true for every hit once anyone has ever damaged the monster.


## Atmorpheus

AtmaWeapon's sprite as it is (128x128 pixels) in colors of his own (`graphics/atmorpheus.py`): midnight blue where AtmaWeapon is stone, silver where it is gold, amber where it is blue. High defenses and healing of his own, with many weaknesses.

**Stats:** final Kefka's, with +0 levels, 1.5x defense and 1.5x magic defense. Absorbs bolt and fire; nullifies pearl; weak to earth, water, wind and poison. Ice (and no element) is taken as it is. He has Reflect from the start (it does not wear off with time). Unlike final Kefka and the other final bosses he does not float, so Quake hits him, his own included.

### Battle program

**His first turn:** Meteo, then Blow Fish twice, each on one of the party at random (it can be the same one twice).

**Below 13% HP:**
1. Empower
2. Breach / Quasar / Flare
3. Meteo / Raid / Quasar

**At 53% HP and below:**
1. Empower
2. Meteo / Quake / Breach
3. Merton / Quake / Quartr
4. Empower / Pearl Wind / Quake

**Above 53% HP:**
1. Bolt 3 / Revenger / Pierce
2. Pierce / Breach / Merton
3. Pierce / Revenger / Water Edge
4. Breach / W Wind / Flare
5. Pearl Wind / Revenger / Pierce

**When he is hit**, on who hit him:
- Below 13% HP: Breach / GrandTrain / Blow Fish
- At 53% HP and below: Blow Fish / Pierce / Raid
- Above 53% HP: Blow Fish / Bolt Edge / nothing

**When he dies:** the final death, and every enemy goes with him.

### Attacks

- **Pierce** is 2000 damage to one of the party, whatever the defenses. It is a new attack (in the place of Confusion, which nothing uses) that looks and sounds like final Kefka's Havoc Wing.
- **Breach** is HyperDrive, renamed, with 3000 damage whatever the defenses. It still sets Seizure, as HyperDrive does.
- **Empower** is Goner, renamed, with no text and no turn to charge up. Each of the party takes 1/2 of their full HP (not of the HP they have, as Demi takes) and is poisoned, and he gains 6666 HP, shown as healing is, and Regen.
- **Pearl Wind** heals him by the HP he has, up to 9999.
- **Blow Fish** is the game's: 1000 damage.
- **Quake**, **Merton** and **W Wind** are the game's: they hit everyone on both sides, him too. Quake is earth, which he is weak to (his own took 3306 from him where it took about 1770 from each of a test party); Merton is fire and wind.
- Empower is 6666 of his 62000 HP (about 11%), so one below 13% HP takes him back above it, into the list for 53% and below, which starts with another.

## Open decisions

- None. (Meteor and Ultima, 2026-12-01: only CzarDragon keeps final Kefka's Meteor below 13% HP and Ultima when hit below 17%. In their places: Ultimaro N. Cross / Jump / Jump and Ice Age; Uncle Ulty Tsunami and Ink Blast twice; Grampaluma a MithrilKnife then Jump / MithrilKnife / Shadow Edge, and Shadow Edge / Time Warp / Rflect; King Pug Stab then Stab / Train / Stop, and Life Mine then nothing / Life Mine / Lullaby; Juggernaut Crush twice and Blaster; Negarapa Flare Star and X-Zone. Atmorpheus never had them.)
