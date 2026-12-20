# Extended bosses: the playtester's design document (pasted by Hans, 2026-12-20)

Kept as it was pasted (a Google Doc the session could not reach). Four bosses for the extended
catalog: Kijin, Number 060, Reactor EX, and CTRL / ALT / DELETE. The sprites Hans sent with it are
in `sprite_tools/extended_261220/`.

---

## Kijin

Name: Kijin
Sprite: KatanaSoul in black, with red blade at 1.1x scale
HP: 65535
Lvl: 71
Speed: 1.2x
Battle Power: 0.9x
MagDef 0.8x
Absorb: Poison
Sketch: GrandTrain
Steal: Megaelixir

Themes:
- Single phase, progressive script regardless of damage
- More predictable turns, less predictable counters
- Focused, telegraphed, & predictable single target abilities
- Very weak to Magic, but can Forcefield
- Soft enrage timer

Counters:

When, After taking Elemental Damage, Kijin counters with Forcefield

When, after the death of a character last affected by Targeting+, then use Targeting+ on a new
character (at random, from all living targets). Targeting+ will always take priority to precede
any turn or counter if there is no current target identified.

When, Damaged by Magic that doesn't trigger Forcefield (non-elemental), then:

Nothing / Nothing / Nothing / Shrapnel (All) / Shrapnel (Targeted character only) / Shrapnel (All, then again on Targeted character only)

When, Damaged by physical attacks:

R. Polarity / Blaster (Target only) / Shrapnel (Target only) / Cold Dust (on attacker only) / Bzerk (on attacker only) / Hyperdrive (Target only) / Battle (Target only) / Nothing / Nothing / Nothing / Nothing

- Targeting+
All abilities and counters (unless otherwise specified) will target the selected character, if
able. If a character last selected by Targeting+ dies, Kijin gains health equal to that
character's max HP. Targeting+ is cleared upon death, zombie, or petrify. (Death with Life3 should
neither grant him health nor clear Targeting+)

Animation & Sound: Targeting

- Faultline:
Always Targets last Character selected by Targeting+: Earth elemental. Ignores Mag Defense.
Power: 75. Brings target to front row if in back. Misses targets with flying.

Animation & Sound: Magnitude 8

- Ianuki
Raid animation simultaneously on all characters EXCEPT the one affected by Targeting+: deals
damage equal to 1/2 current HP, then sends a shockwave animation to Targeting+ character
inflicting the sum of total damage previously dealt

(Part 1, Raid: always hits unless protected from instant death)
(Part 2, red/pink tinted Shockwave: always hits)

Bloodlust:
Inflicts Bezerk on all characters in the back row

Revenger animation & sound, in red hue

Script (Single phase):

True Opener: Targeting+

1. Faultline / Haste / Battle / Battle, then Battle
2. Battle, then Battle / Battle / Shrapnel (All), then Battle / Shrapnel (Target only) / Nothing
3. Bloodlust
4. Ianuki
5. Shrapnel (All), then Battle / Faultline / Ianuki / Hyperdrive / Nothing
6. Dirk / Ashura / Imperial / Murasame / Ragnarok
7. Flare Star / Ianuki
8. Haste, then Bloodlust
9. Battle, then Battle / Hyperdrive / Ragnarok
10. Stop, then Blaster
11. Grand Train, then Ianuki
12. Ultima, then Ianuki
13. Fallen One, then Meteor
(Return to #11, if necessary)

---

## Number 060

Lvl: 71
MagPwr: 1.1x
Battle Pwr: 1.1x
Phys Defense: 1.2x
Mag Def: 1.1x
Phys Evade 1.1x
HP: 65535
MP: 2500
Sprite: Magimaster at 1.25x scale
Sketch: Rasp
Steal: Thunder Shield

Immune: Ice
Half: Fire
Weak: Bolt

Vulnerable to: 0 MP, Slow, Haste, Reflect

- Vulnerable to death at 0 MP, doubles all MP used as additional MP damage
- Modulate his self-inflicted MP use by advancing his script, or with Haste/Slow.
- More difficult, but not impossible, to kill with damage (effective health: 107K)
- Highly varied script, many choices per turn, some similarity to Magimaster
- 3 ways to win: high offense, mana burn, defensive turtle

Oblivion: Burn 100 to 150 mana from all targets, calculated individually at random, including
himself. Deals Water + Wind damage, at 110 Spell Power, to all targets, including himself.

Animation: Merton in Blue
MP Cost: 150
Sound: Merton

Transience: Grants Haste to himself & restores 250 MP to all characters. Inflicts condemned at
random interval, between 15 and 35 on any character not protected from instant death.

Animation: Haste + Ether, Simultaneously
MP Cost: 75 MP
Sound: Ether

Death Pact: Targets like Roulette, but only on player characters. Sets Undead status on member, &
Seizure. Always hits. Cannot be removed. Persists thru death. (They cannot be revived, as if they
had Relic Ring equipped).

Animation & Sound: Roulette + Havoc Wing
MP Cost: 150

PhaseShift: Targets all members, always hits. If they have haste, either Freeze or Stop is
applied, chosen at random. Targets affected by Slow are instead granted Haste. Does nothing to
characters with neither haste or slow.

MP Cost: 100
Animation: Slow2 in blue hue
Sound: Slow 2

All Phases:
In addition to the mana cost of every casted spell or ability, Number 060 suffers an equal amount
lost at the time of casting, shown as a white damage number (1. Helps reach his 0 MP death
condition and 2. Provides visual to player; essentially doubles cost of every ability)

If at any time his script calls for an ability that that would return "Not enough MP," still
inflict the bonus damage as if it were successfully cast (thus killing him)

Ph1 65535 to 55000 HP

1. Fire3 / Ice3 / Bolt3 / Rasp / Flare / Pearl / Meteor / Bio / CleanSweep
2. W Wind / Quake / Quartr / Quasar / Meteor / Aero / Doom / Demi / Lvl 4 Flare / Sour Mouth
3. PhaseShift
4. Fire3 / Ice3 / Bolt3 / Rasp / Flare / Pearl / Meteor / Bio / CleanSweep
5. Oblivion / Merton

Ph1 Counters: Battle / Nothing / Nothing

Ph2 55000 to 35000 OR 2000 MP or less
- Reduces all HP damage received by 1/4, after other calculations (MP damage exempt)
- Upon entering Ph2, Cast Death Pact. Does not consume a normal turn & cannot be casted again
  this battle

1. Transience
2. Quick: Then, Rasp + Rflect / Rasp + Bio / Rasp + Slow / Rasp + Fire3
3. Oblivion / Merton / Transience
4. Rasp, then Meteor / Fire3, then Ice3 / Bolt3, then Fire3 / Ice3, then Bolt3
5. PhaseShift / Merton / Oblivion / Aero / W Wind / Meteor
6. Transience / Rasp, then Quartr / Slow2 / Osmose
7. Rasp, then Rasp / Fire3, then Ice3 / Bolt3, then Fire3 / Ice3, then Bolt3

Ph2 Counters: Battle / Nothing

Ph3 35000 or Less
- Reduces all damage HP received by 1/2, after other calculations (MP damage exempt)
- Phys Evade increase to 1.2x
- at the beginning of every phase 3 turn, cast haste if haste is not already set. Then perform
  the next action.

1. Merton / Oblivion
2. Transience / Oblivion
3. GrandTrain / Oblivion
4. Sour Mouth / Oblivion
5. Ultima / Oblivion

Ph3 Counters: Battle / Battle / Battle / Nothing

(Phases may be reversed by healing him, similar to Kefka)

---

## REACTOR EX

Lvl: 71
MagPwr: 1.0x
Battle Pwr: 1.0x
Phys Defense: 1.2x
Mag Def: 1.2x
HP: 65535
Nullify: Ice, Pearl
Sprite: Guardian in Blue & Gold
Sketch: Ultima
Steal: Megaelixir

Requires constant pressure, regardless of damage size.
Inaction strengthens his overload CORE FLARE, while persistent action can reverse damage back to him.

Signature abilities:

POWER TAP: Drains 66% of a target's current MP, restores health equal to 3x amount drained

Animation & Sound: Osmose

REDLINE: Tek Barrier + Haste. The next attack against REACTOR EX will hit for 9999 regardless of
source.

Animation & Sound: Tek Barrier

FEEDBACK: The next damaging attack or ability against Reactor EX deals equal damage to the attacker

Animation & Sound: Glow effect only

CORE FLARE: Deals [7000 / [1 + Number of damaging actions (that reduce HP by 1 or more) against
REACTOR EX since last CORE FLARE]] to all members. Non-elemental magic damage, not reduced by
magic defense. At 6 or more actions, REACTOR EX casts Ultima targeting only himself and then CORE
FLARE counter resets.

(X-Fight, Quadra Slice, etc are considered one action; X-Magic, or multiple actions under Quick,
can be counted individually)

Animation & Sound: Lvl 4 Flare

Opening:

"REACTOR CORE HEATING UP"

True Opener: Forcefield

Ph1:

1. Battle / Megazerk (1 target) / Blaster / Shock Wave / Confuser / Bolt 3 / WaveCannon
2. Net / Battle / Cold Dust / Dischord / X-Fer / TekMissile / Shrapnel
3. CORE FLARE
(Return to #1)

Ph1 Counters: Tek Laser / Missile / POWER TAP / Battle / FEEDBACK / Nothing / Nothing / Nothing / Nothing

Ph2: (37000 Health or less):

"REACTOR CORE HAS LOST STABILITY"

1. REDLINE. (Goner screen shake, cancel screen shake 3 sec after REDLINE animation ends).
2. POWER TAP, then FEEDBACK
3. CORE FLARE
4. Launcher / FEEDBACK / Shrapnel (All) / Entwine / Train
5. POWER TAP / Tek Missile / Shrapnel / Shock Wave / Blaster / X-Fer / Megazerk / Wavecannon
6. CORE FLARE
(Return to #1 if REACTOR EX is no longer affected by Haste, otherwise Return to #2)

Ph2 Counters: Schiller / FEEDBACK / Battle / Shrapnel / Nothing / Nothing / Nothing / Nothing

---

## CTRL, ALT, DELETE

### CTRL
Lvl: 71
MagPwr: 0.8x
Battle Pwr: 0.7x
Speed: 0.5x
Phys Defense: 1.0x
Mag Def: 0.8x
HP: 42000
Half Damage: Ice
Vulnerable: Control, Clear, Slow
Flying
Sprite: Veteran, Mechanical Blue and Gold
Sketch: Overclock
Steal: Ice Shield

### ALT
Lvl: 71
MagPwr: 1.0x
Battle Pwr: 0.6x
Speed 0.5x
Phys Defense: 1.0x
Mag Def: 1.0x
HP: 31000
Half Damage: Bolt
Vulnerable: Muddle, Stop, Clear
Flying
Sprite: Veteran, Pale gray and green
Sketch: Slow2
Steal: Thunder Shield

### DELETE
Lvl: 71
MagPwr: 0.9x
Battle Pwr: 0.8x
Speed: 0.6x
Phys Defense: 1.2x
Mag Def: 1.0
HP: 22000
Half Damage: Pearl
Vulnerable: Instant Death, Slow
Flying
Sprite: Veteran, brown and fiery red
Sketch: Ultima
Steal: Flame Shield

- Must be killed together, will regenerate otherwise
- Have numerous status vulnerabilities
- CTRL: Specializes in protection & buffs
- ALT: Specializes in disruption & debuffs
- DELETE: Specializes in damage output

Signature abilities:

(All) Regenerate: Target dead enemy is returned to life, with life equal to the average of
remaining living enemies, not to exceed original max HP. (All status effects are cleared, normal
revive rules apply)

Animation & Sound: Life2

(CTRL) OverClock: Advances all allied ATB to 100% (excluding the caster). Has no effect on
abilities already queued.

Animation: Wallchange, Sound: Heart Burn

(ALT) Desync: Sets 2 ATBs at random to 25%, and the remaining to 0%. Interrupts queued actions.

Animation & Sound: Sandstorm, in static-like black and white

(DELETE) Execute: Deals 9999 damage to all characters at 1/8 health or below.

Animation & Sound: Lvl5 Doom (on successful hits, "miss" otherwise)

All:
If any entity is dealt fatal damage, any remaining entity will immediately counter with
Regenerate. This will occur prior to, and in addition to, any other counters. Regenerate will
always trigger, restoring all to life, unless all three are defeated in the same action. (Check
for Life3 first, Before regenerate)

Openers: None

CTRL:
When controlled: Battle / Overclock / Haste2 / Big Guard

(Defensive buffs target self or random ally, unless otherwise specified)

1. Battle / Haste / Safe / Shell
2. Battle / Overclock / Cure2 / Raid
3. Battle / Harvester / Safe / Vanish
4. Battle / Overclock / Haste / Shell
5. Battle / Cure3 / Shell / Vanish
6. Battle / TekBarrier / Big Guard / Life3
7. Battle / R. Polarity / Overclock / Harvester

Counters:
Above 50% HP: Nothing / Nothing / Nothing / Battle
Below 50% HP: Nothing / Nothing / Nothing / Nothing / Battle / Overclock

ALT:
If muddled: Desync / Battle / Battle / Slow2

1. Slow / Rflect (on opponent)
2. Virite / Muddle
3. Desync / Net
4. Slow 2 / Lvl 3 Muddle
5. Schiller / Desync
6. Rippler / Mute
7. Desync / Love Token
8. Megazerk / Demi

Counters:
Above 50% HP: Nothing / Nothing / Nothing / Battle
Below 50% HP: Nothing / Nothing / Nothing / Nothing / Battle / Desync

DELETE:

1. S. Cross / WaveCannon / Shock / Battle
2. Meteor / Quasar / Quartr / Battle
3. Execute / Quake / Whump / Battle
4. Flare Star / S. Cross / Fire3 / Battle
5. Execute / Cyclonic / Exploder / Battle
6. Calmness / Shock Wave / Fire Ball / Battle
7. Demi / Surge / Roulette / Battle

Counters:

Above 50% HP: Nothing / Nothing / Battle
Below 50% HP: Nothing / Nothing / Execute / Battle
