import graphics.dark_unicorn as dark_unicorn_sprite

from memory.space import Bank, Reserve, Write, Read
import instruction.asm as asm

from final_boss.final_boss import FinalBoss, CHANCE, ABILITY_DATA_START

class DarkUnicorn(FinalBoss):
    # the dark unicorn, of the extended catalog (asked for by name: never the random final boss).
    # a design from the community: little raw damage, and chaos through statuses, the party's own
    # attacks turned on it, and the rows and levels changing under it. final kefka's stats and 5
    # levels more, no elements. it starts clear, sapped, slow and with reflect.
    #
    # three stages, by its hp as final kefka's are (above 53%, 53% and below, below 13%). in the
    # last, after deathaegis, it takes no damage from anything (what would have been dealt to it
    # is dealt to the attacker) and is no longer protected from zombie, petrify, death and muddle,
    # nor from control: it is killed by one of those, or by taking it from above 13% to nothing
    #
    #   Havoc Wing  Impale: a blow of 4x battle, dodged as blows are, that makes a zombie 1 time in 4
    #   HyperDrive  (it does not have it: impale is where it was)
    #   Goner       Stampede: 666 to each of the party, with reflect, clear, slow and sap; the dead rise as zombies
    #   new         Frenzy: a blow of 4x battle that is not dodged, and berserks
    #   new         Dk.Marvels: regen, haste, safe, shell, float, reflect and clear on itself
    NAME = "Dk Unicorn"                     # (an enemy's name is 10 letters)
    HINT_NAME = "Dark Unicorn"
    SKETCH = "Delta Hit"
    LEVELS = 5
    FIX_VANISH_DOOM = True                  # (clear, without the fix: a spell that kills would not miss it)

    ABILITY_NAMES = {
        "Goner"         : "Stampede",
    }
    IMPALE, IMPALE_NAME = "HyperDrive", "Impale"
    FRENZY, FRENZY_NAME = "Clear", "Frenzy"                 # attacks no script, sketch, control or rage uses
    DARK_MARVELS, DARK_MARVELS_NAME = "Confusion", "Dk.Marvels"     # (an attack's name is 10 letters)
    BLOW_SOURCE, DARK_MARVELS_SOURCE = "Tentacle", "TekBarrier"
    FRENZY_LOOKS = "Umaro"                  # the special attack frenzy is shown as (impale: as final kefka's own)

    # what is said before deathaegis: two texts (a line holds some 32 letters), the second in the
    # place of one of vargas's that the randomizer never shows
    AEGIS_TEXT = "The body defies destruction,<wait 60 frames><end>"
    AEGIS_TEXT_2, AEGIS_TEXT_ID, AEGIS_TEXT_2_ID = "yet the soul lies bare...<wait 60 frames><end>", 140, 0x12

    # script
    HP_BELOW, HAS_STATUS, AT_LEAST, HIT_BY, HIT = 0x06, 0x08, 0x0d, 0x01, 0x05      # conditions
    SELF, ALL_CHARACTERS, RANDOM_CHARACTER, DEFAULT, ATTACKER = 0x36, 0x43, 0x44, 0x47, 0x47    # targets
    SECOND_STAGE, LAST_STAGE = 53, 13       # percentages of its hp, as final kefka's
    MAGIC, X_MAGIC, LORE, SUMMON = 0x02, 0x17, 0x0c, 0x19   # commands
    REMOVE_STATUS, SET_STATUS = 0x0c, 0x0b                  # a script's misc commands, on itself
    POISON_STATUS, SHELL_STATUS, SAFE_STATUS, REFLECT_STATUS = 2, 21, 22, 23       # a status's number
    STARTING_STATUSES = [4, 14, 18, 23]     # clear, seizure, slow, reflect
    # script variables (0 and 0x24 are final kefka's): which turn of a stage comes next, for the
    # turns that are blocks of their own (those with more than one way to go); deathaegis is up
    SECOND_STAGE_TURN, FIRST_STAGE_TURN, AEGIS = 1, 2, 3
    AEGIS_ANIMATION, AEGIS_DOWN_ANIMATION = 0x12, 0x13      # a script's animations: none of the game's (king pug's are 0x10 and 0x11)
    ONE_IN_THREE, ONE_IN_TWO = 85, 128      # of 256

    # attack data
    FLAGS1_BYTE, FLAGS3_BYTE, POWER_BYTE, HIT_RATE_BYTE, EFFECT_BYTE, STATUS_BYTE = 2, 4, 6, 8, 9, 10
    ONE_TARGET = 0x41
    NOT_DODGED = 0x20                       # of flags 3
    FLAGS2_BYTE, NOT_REFLECTED = 3, 0x02
    BLOW_HIT_RATE = 100                     # the hit rate of the enemies' own blows
    IMPALE_EFFECT, FRENZY_EFFECT, STAMPEDE_EFFECT = 0x45, 0x46, 0x47       # special effects that do nothing in the game
    BLOW_STEPS = 6                          # of damage, a half more each: 4x, as a monster's special attack
    ZOMBIE, DEATH, PETRIFY, CLEAR = 0x02, 0x80, 0x40, 0x10      # the first status byte
    BERSERK, MUDDLE, SEIZURE = 0x10, 0x20, 0x40                 # the second
    REGEN, SLOW, HASTE, SHELL, SAFE, REFLECT = 0x02, 0x04, 0x08, 0x20, 0x40, 0x80   # the third
    FLOAT = 0x80                                                # the fourth
    IMPALE_ZOMBIE = 64                      # of 256
    STAMPEDE_DAMAGE = 666

    def enemies_mod(self, enemies):
        self.impale_looks, self.frenzy_looks = self.enemy_id, enemies.get_enemy(self.FRENZY_LOOKS)
        unicorn = self.enemy(enemies)
        unicorn.name = self.NAME
        unicorn.special_name = self.IMPALE_NAME
        self.battle_power = unicorn.vigor       # (a monster's "vigor" is the power of its battle)
        unicorn.absorb_elements = unicorn.immune_elements = unicorn.weak_elements = 0

        # final kefka is protected from every status: it is not from these (float is one nothing
        # is protected from)
        for status in ["poison", "seizure", "slow", "regen", "haste", "safe", "shell", "reflect", "image", "clear"]:
            setattr(unicorn.status_immunities, status, 0)
        # (the statuses it starts with are its script's: those a monster has in its data are for good)
        unicorn.status_effects.dance = 0        # final kefka floats for good ("dance" in a monster's data): its float is dark marvels'

    def scripts_mod(self, scripts):
        # (its battle program is written out in final_boss/README.md: keep it up to date with this)
        import data.enemy_script_commands as ai_instr
        from data.spell_names import name_id
        If, Spell, Rand, Target = ai_instr.If, ai_instr.Spell, ai_instr.RandomAttack, ai_instr.SetTarget
        EndTurn, EndIf, Misc, Message = ai_instr.EndTurn, ai_instr.EndIf, ai_instr.Misc, ai_instr.Message

        (battle, nothing, rippler, revenger, dischord, polarity, meteor, meteo, doom, delta_hit, lifeshaver,
         muddle, doom5, quartr, choke_smoke, quasar, stone, disaster, x_zone, ultima, mute, stampede) = (
            name_id[name] for name in [
                "Battle", "Nothing", "Rippler", "Revenger", "Dischord", "R.Polarity", "Meteor", "Meteo", "Doom",
                "Delta Hit", "Lifeshaver", "L.3 Muddle", "L.5 Doom", "Quartr", "ChokeSmoke", "Quasar", "Stone",
                "Disaster", "X-Zone", "Ultima", "Mute", "Goner"])
        impale, frenzy, marvels = (name_id[name] for name in (self.IMPALE, self.FRENZY, self.DARK_MARVELS))

        def below(percent):
            return If(self.HP_BELOW, self.SELF, percent)
        def turn(variable, number):
            return If(self.AT_LEAST, variable, number)
        def next_turn(variable, number):
            return ai_instr.Arithmetic(variable, number)
        def dark_marvels():
            # (regen and haste end sap and slow themselves)
            return [Spell(marvels), Misc(self.REMOVE_STATUS, self.POISON_STATUS)]

        script = scripts.get_script(self.ENEMY)
        instructions = script.instructions
        # before the entrance it is clear, sapped and slow, with reflect: set by its script, as
        # the statuses in a monster's data cannot be taken off it (and dark marvels takes sap and
        # slow off, with regen and haste)
        instructions[1:1] = [Misc(self.SET_STATUS, status) for status in self.STARTING_STATUSES]
        first_turn = instructions.index(EndIf())        # its first turn, as it appears (the entrance, and that it was made)
        main_end = instructions.index(ai_instr.EndMainLoop())
        death_end = instructions.index(EndIf(), main_end)       # what it does when it is hit starts with its death

        # a condition on its own hp (or on a status of its own) leaves it as the target of what
        # follows, as the game's conditions do: in such a block each turn starts by aiming at
        # the party again (the target the attack would have had)
        party = Target(self.DEFAULT)

        # a script is blocks which end with EndIf: each turn, from the top, the first block whose
        # conditions are all true is the turn (up to an EndTurn in it, from where it goes on the
        # next time it is reached). a turn with more than one way to go is blocks of its own, by
        # the number of the turn that comes next in its stage
        turns = [
            # deathaegis is up: the last stage's turns
            below(self.LAST_STAGE), turn(self.AEGIS, 1),
            party, Spell(choke_smoke), Rand(impale, quasar, frenzy), EndTurn(),
            party, Spell(choke_smoke), Rand(frenzy, delta_hit, stone), EndTurn(),
            party, Spell(disaster), Spell(frenzy), EndTurn(),
            party, Spell(x_zone), EndTurn(),
            party, Spell(ultima), EndIf(),

            # deathaegis, once (the animation is what raises it: battle_mod)
            below(self.LAST_STAGE),
            Message(self.AEGIS_TEXT_ID), Message(self.AEGIS_TEXT_2_ID),
            ai_instr.Animate(self.AEGIS_ANIMATION, 0x01, 0x00),
            Misc(self.SET_STATUS, self.SAFE_STATUS), Misc(self.SET_STATUS, self.SHELL_STATUS),
            Misc(self.SET_STATUS, self.REFLECT_STATUS), EndIf(),

            # the aegis is up and its hp are not in the last stage (the two blocks above are not
            # its turn): it was healed out of it, and the aegis is lowered. this is not its turn:
            # a condition that is never true sends the script on to the blocks below
            turn(self.AEGIS, 1), ai_instr.Animate(self.AEGIS_DOWN_ANIMATION, 0x01, 0x00), If(CHANCE, 0, 0), EndIf(),

            # the second stage's fifth turn, and its fourth: one of three
            turn(self.SECOND_STAGE_TURN, 2), next_turn(self.SECOND_STAGE_TURN, 0),
            Spell(doom), Spell(delta_hit), EndIf(),
            turn(self.SECOND_STAGE_TURN, 1), If(CHANCE, self.ONE_IN_THREE, 0), next_turn(self.SECOND_STAGE_TURN, 2),
            Spell(stampede), EndIf(),
            turn(self.SECOND_STAGE_TURN, 1), If(CHANCE, self.ONE_IN_TWO, 0), next_turn(self.SECOND_STAGE_TURN, 2),
            Spell(meteo), EndIf(),
            turn(self.SECOND_STAGE_TURN, 1), next_turn(self.SECOND_STAGE_TURN, 2),
            Spell(polarity), Spell(doom5), EndIf(),
            # and its first three
            below(self.SECOND_STAGE),
            party, Spell(stampede), EndTurn(),
            party, Spell(muddle), Rand(meteo, meteor, quartr), EndTurn(),
            *dark_marvels(), party, Spell(choke_smoke), next_turn(self.SECOND_STAGE_TURN, 1), EndIf(),

            # the first stage's fourth turn, and its third: doom on itself when it has reflect
            turn(self.FIRST_STAGE_TURN, 2), next_turn(self.FIRST_STAGE_TURN, 0),
            Spell(delta_hit), Rand(marvels, impale, lifeshaver), EndIf(),
            turn(self.FIRST_STAGE_TURN, 1), If(self.HAS_STATUS, self.SELF, self.REFLECT_STATUS),
            next_turn(self.FIRST_STAGE_TURN, 2),
            Target(self.SELF), Spell(doom), Target(self.DEFAULT), Rand(dischord, polarity, battle), EndIf(),
            turn(self.FIRST_STAGE_TURN, 1), next_turn(self.FIRST_STAGE_TURN, 2),
            Spell(doom), Rand(dischord, polarity, battle), EndIf(),
            # and its first two
            Spell(polarity), Rand(impale, battle, nothing), EndTurn(),
            *dark_marvels(), Rand(meteor, battle, dischord), next_turn(self.FIRST_STAGE_TURN, 1),
        ]

        # hit: nothing in the last stage (deathaegis is its answer). before it, one of three by
        # what it was hit with: magic (a spell, a lore or an esper), or anything else
        def counters(magical, physical, stage = None):
            hit = [below(stage)] if stage else []
            return [instruction for conditions, attacks in (
                        ([If(self.HIT_BY, self.MAGIC, self.X_MAGIC)], magical),
                        ([If(self.HIT_BY, self.LORE, self.SUMMON)], magical),
                        ([If(self.HIT, 0x00, 0x00)], physical))
                    for instruction in hit + conditions + [Target(self.ATTACKER), Rand(*attacks), EndIf()]]
        hit = (
            [below(self.LAST_STAGE), EndIf()]
            + counters((mute, doom, dischord), (revenger, impale, dischord), self.SECOND_STAGE)
            + counters((dischord, doom, nothing), (impale, battle, frenzy))
        )
        assert isinstance(hit[-1], ai_instr.EndIf)

        # its opener, as it appears and before the party can act: rippler on one of them (they get
        # its clear, sap, slow and reflect, and it what they had), revenger on them all, and dischord on one
        opener = [
            Target(self.RANDOM_CHARACTER), Spell(rippler),
            Target(self.ALL_CHARACTERS), Spell(revenger),
            Target(self.RANDOM_CHARACTER), Spell(dischord),
        ]
        death = instructions[main_end + 1 : death_end + 1]
        assert len(death) == 4 and isinstance(death[1], ai_instr.Animate)
        instructions[:] = (instructions[:first_turn] + opener + [EndIf()] + turns
                           + [instructions[main_end]] + death + hit[:-1] + instructions[-1:])
        assert isinstance(instructions[-1], ai_instr.EndScript)
        # (what it does when it dies is whole: the final death's animation, and the end of the battle)
        died = instructions.index(ai_instr.EndMainLoop()) + 1
        assert instructions[died : died + len(death)] == death

    def data_mod(self, data):
        from data.spell_names import name_id
        from data.ability_data import AbilityData

        self.rename_abilities(data, self.ABILITY_NAMES)
        self.goner_text_mod(data, self.AEGIS_TEXT, room = True)
        data.dialogs.set_single_line_battle_text(self.AEGIS_TEXT_2_ID, self.AEGIS_TEXT_2)

        def change(attack, byte, on = 0, off = 0):
            data.rom.set_bytes(attack + byte, [(data.rom.get_bytes(attack + byte, 1)[0] | on) & ~off & 0xff])

        # impale and frenzy: blows on one of the party with the power of its battle, which their
        # special effects make 4 times as much (blows_mod). impale is dodged as its battle is
        impale = self.new_attack_mod(data, name_id[self.IMPALE], name_id[self.BLOW_SOURCE], self.IMPALE_NAME)
        frenzy = self.new_attack_mod(data, name_id[self.FRENZY], name_id[self.BLOW_SOURCE], self.FRENZY_NAME)
        for blow, effect in ((impale, self.IMPALE_EFFECT), (frenzy, self.FRENZY_EFFECT)):
            data.rom.set_bytes(blow, [self.ONE_TARGET])
            data.rom.set_bytes(blow + self.POWER_BYTE, [self.battle_power])
            data.rom.set_bytes(blow + self.EFFECT_BYTE, [effect])
            data.rom.set_bytes(blow + self.STATUS_BYTE, [0x00] * 4)
        change(impale, self.FLAGS3_BYTE, off = self.NOT_DODGED)
        data.rom.set_bytes(impale + self.HIT_RATE_BYTE, [self.BLOW_HIT_RATE])
        change(frenzy, self.FLAGS3_BYTE, on = self.NOT_DODGED)
        data.rom.set_bytes(frenzy + self.STATUS_BYTE + 1, [self.BERSERK])

        # dark marvels: on itself, and its own reflect does not send it to the party
        marvels = self.new_attack_mod(data, name_id[self.DARK_MARVELS], name_id[self.DARK_MARVELS_SOURCE], self.DARK_MARVELS_NAME)
        data.rom.set_bytes(marvels + self.STATUS_BYTE, [
            self.CLEAR, 0x00, self.REGEN | self.HASTE | self.SHELL | self.SAFE | self.REFLECT, self.FLOAT])
        change(marvels, self.FLAGS2_BYTE, on = self.NOT_REFLECTED)

        # stampede: goner with these statuses (and stampede_mod)
        stampede = ABILITY_DATA_START + name_id["Goner"] * AbilityData.DATA_SIZE
        assert data.rom.get_bytes(stampede + self.EFFECT_BYTE, 1)[0] == 0xff, "the attack has a special effect"
        data.rom.set_bytes(stampede + self.EFFECT_BYTE, [self.STAMPEDE_EFFECT])
        data.rom.set_bytes(stampede + self.STATUS_BYTE, [self.CLEAR, self.SEIZURE, self.SLOW | self.REFLECT, 0x00])

    def battle_mod(self):
        from data.spell_names import name_id
        # the unicorn esper's sprite at twice its size, which fills the mold, in its own colors
        sprite, spec = self.enemy_sprite(dark_unicorn_sprite.UNICORN_GRAPHICS)
        assert (len(sprite[0]), len(sprite)) == (64, 64)
        self.giant_sprite_mod(dark_unicorn_sprite.UNICORN_GRAPHICS, pixels = dark_unicorn_sprite.pixels(sprite),
                              palette = dark_unicorn_sprite.palette())
        self.chance_condition_mod()
        self.blows_mod()
        self.stampede_mod()
        self.death_aegis_mod()
        self.attack_special_animation_mod({
            name_id[self.IMPALE]    : self.impale_looks,
            name_id[self.FRENZY]    : self.frenzy_looks,
        })

    def _target_effect(self, effect, src, name):
        # a special effect for each target an attack hits: y = the target. 8 bit a, x and y
        # (bank c2 has little room: the code is in bank f0)
        TARGET_EFFECTS = 0x23dcd
        NOTHING = 0x388c
        pointer = TARGET_EFFECTS + effect * 2
        assert Read(pointer, pointer + 1) == list(NOTHING.to_bytes(2, "little")), "the effect is in use"
        code = Write(Bank.F0, src + [asm.RTL()], f"dark unicorn: {name}")
        space = Write(Bank.C2, [
            asm.JSL(code.start_address_snes),
            asm.RTS(),
        ], f"dark unicorn: {name} call")
        Reserve(pointer, pointer + 1, f"dark unicorn: {name} pointer").write(
            list((space.start_address & 0xffff).to_bytes(2, "little")))

    def blows_mod(self):
        # impale and frenzy: 4 times the damage (steps of a half more, as a monster's special
        # attack has), and impale makes a zombie of its target 1 time in 4 unless it is protected
        RANDOM_TABLE, random_index = 0xc0fd00, 0xbe     # the battle's random numbers, and its index in them
        damage_steps = 0xbc
        vulnerable, status_to_set = 0x331c, 0x3dd4      # the first status byte: not protected from, to set

        stronger = [
            asm.LDA(damage_steps, asm.DIR),
            asm.CLC(),
            asm.ADC(self.BLOW_STEPS, asm.IMM8),
            asm.STA(damage_steps, asm.DIR),
        ]
        self._target_effect(self.FRENZY_EFFECT, stronger, "frenzy")
        self._target_effect(self.IMPALE_EFFECT, stronger + [
            asm.INC(random_index, asm.DIR),
            asm.LDX(random_index, asm.DIR),
            asm.LDA(RANDOM_TABLE, asm.LNG_X),
            asm.CMP(self.IMPALE_ZOMBIE, asm.IMM8),
            asm.BGE("NOT_A_ZOMBIE"),
            asm.LDA(self.ZOMBIE, asm.IMM8),
            asm.AND(vulnerable, asm.ABS_Y),
            asm.ORA(status_to_set, asm.ABS_Y),
            asm.STA(status_to_set, asm.ABS_Y),
            "NOT_A_ZOMBIE",
        ], "impale")

    def stampede_mod(self):
        # stampede: 666 to each one it hits, whatever their defenses (the damage is set, and
        # nothing changes it, as blow fish's 1000). and the dead of the party rise as zombies, as
        # with chokesmoke, unless protected from it: an attack reaches the living or the dead and
        # not both, so with each one it hits zombie is a status to set for every dead character
        # (set once the strike is over, as the statuses of the attack are)
        character, NO_ONE, LAST_CHARACTER = 0x3ed8, 0xff, 6
        status, vulnerable, status_to_set = 0x3ee4, 0x331c, 0x3dd4      # the first status byte
        damage_modifiers, damage = 0x3414, 0x11b0

        self._target_effect(self.STAMPEDE_EFFECT, [
            asm.STZ(damage_modifiers, asm.ABS),
            asm.A16(),
            asm.LDA(self.STAMPEDE_DAMAGE, asm.IMM16),
            asm.STA(damage, asm.ABS),
            asm.A8(),
            asm.LDX(LAST_CHARACTER, asm.IMM8),
            "CHARACTER",
            asm.LDA(character, asm.ABS_X),
            asm.CMP(NO_ONE, asm.IMM8),
            asm.BEQ("NEXT"),
            asm.LDA(status, asm.ABS_X),
            asm.BPL("NEXT"),
            asm.LDA(self.ZOMBIE, asm.IMM8),
            asm.AND(vulnerable, asm.ABS_X),
            asm.ORA(status_to_set, asm.ABS_X),
            asm.STA(status_to_set, asm.ABS_X),
            "NEXT",
            asm.DEX(),
            asm.DEX(),
            asm.BPL("CHARACTER"),
        ], "stampede")

    def death_aegis_mod(self):
        # deathaegis. it is raised by an animation its script asks for (as king pug's steps are:
        # carried out in its turn, after what was said has been shown), which shows nothing:
        #   - the script's variable AEGIS is 1 (its turns are the last stage's, and see below)
        #   - it is no longer protected from zombie, petrify, death and muddle (nor from what
        #     kills outright, which protection from death is) nor from control
        # it is the first monster of its battle
        ANIMATE_START, ANIMATE_END = 0x2642d, 0x26433       # rep #$20 / lda $b8 / sta $3a2a
        RETURN = 0xc262c6                       # an rts of bank c2
        assert Read(RETURN & 0x3fffff, RETURN & 0x3fffff) == [0x60]
        kind = 0xb6
        aegis = 0x3eb0 + self.AEGIS             # the script's variables
        monster = 8                             # the first monster, among the battle's ten
        vulnerable_1, vulnerable_2 = 0x331c + monster, 0x331d + monster     # status bytes 1 and 2: not protected from
        relic_effects, death_protection = 0x3aa1 + monster, 0x04
        monster_flags, no_control = 0x3c80 + monster, 0x80

        # and from then on the battlefield shakes, as it does while final kefka charges up for
        # goner (a flag of the battle's animations, which nothing of its last stage clears), and
        # its eye is black: the color of its eye in the battle's palettes (the one shown and the
        # one the battle's fades go back to; the first monster's is the ninth palette). both are
        # done again with each strike of the battle (below), in case an animation undid them
        shaking = 0x6285
        PALETTES, PALETTES_KEPT, MONSTER_PALETTE = 0x7c00, 0x7e00, 8
        eye = (MONSTER_PALETTE * 16 + dark_unicorn_sprite.EYE_COLOR) * 2
        eye_colors = [PALETTES + eye, PALETTES_KEPT + eye]

        # it is lowered by another animation, which its script asks for when the aegis is up and
        # its hp are no longer in the last stage (it was healed): all of the above is undone
        red, green, blue = dark_unicorn_sprite.palette()[dark_unicorn_sprite.EYE_COLOR]
        eye_color = red | (green << 5) | (blue << 10)

        def protection(lowered):
            # (the bits of what it is not protected from are set with the aegis up)
            change = (lambda bits: asm.AND(~bits & 0xff, asm.IMM8)) if lowered else (lambda bits: asm.ORA(bits, asm.IMM8))
            undo = (lambda bits: asm.ORA(bits, asm.IMM8)) if lowered else (lambda bits: asm.AND(~bits & 0xff, asm.IMM8))
            return [
                asm.LDA(vulnerable_1, asm.ABS),
                change(self.ZOMBIE | self.PETRIFY),     # (death itself is never blocked: its protection is the relic effect below)
                asm.STA(vulnerable_1, asm.ABS),
                asm.LDA(vulnerable_2, asm.ABS),
                change(self.MUDDLE),
                asm.STA(vulnerable_2, asm.ABS),
                asm.LDA(relic_effects, asm.ABS),
                undo(death_protection),
                asm.STA(relic_effects, asm.ABS),
                asm.LDA(monster_flags, asm.ABS),
                undo(no_control),
                asm.STA(monster_flags, asm.ABS),
            ]

        src = [
            asm.LDA(kind, asm.DIR),
            asm.CMP(self.AEGIS_ANIMATION, asm.IMM8),
            asm.BEQ("RAISE"),
            asm.CMP(self.AEGIS_DOWN_ANIMATION, asm.IMM8),
            asm.BEQ("LOWER"),
            Read(ANIMATE_START, ANIMATE_END),
            asm.RTL(),

            "RAISE",
            asm.LDA(0x01, asm.IMM8),
            asm.STA(aegis, asm.ABS),
            asm.STA(shaking, asm.ABS),
        ] + [asm.STZ(address + byte, asm.ABS) for address in eye_colors for byte in range(2)] + protection(False) + [
            asm.BRA("DONE"),

            "LOWER",
            asm.STZ(aegis, asm.ABS),
            asm.STZ(shaking, asm.ABS),
            asm.A16(),
            asm.LDA(eye_color, asm.IMM16),
        ] + [asm.STA(address, asm.ABS) for address in eye_colors] + [
            asm.A8(),
        ] + protection(True) + [

            "DONE",
            asm.PLA(),                          # nothing more of this animation: back to who asked for
            asm.PLA(),                          # it, not to where this was called from
            asm.PLA(),
            asm.JMP(RETURN, asm.LNG),
        ]
        raise_aegis = Write(Bank.F0, src, "dark unicorn: deathaegis is raised")
        hook = Reserve(ANIMATE_START, ANIMATE_END, "script animation: the kind", asm.NOP())
        hook.write(
            asm.JSL(raise_aegis.start_address_snes),
        )

        # with deathaegis up, the damage of an attack is not dealt to it but to the attacker:
        # where a strike's damage is applied (C2/62EF, for every entity that has some: a word each,
        # 0xffff for none), before it is. the damage it would have taken is added to the
        # attacker's, 9999 at the most, and its own is 0 (which is shown). when it is the
        # attacker (its own quake, the sap it has) it takes none.
        # x = the attacker. 16 bit a, 8 bit x and y
        APPLY_START, APPLY_END = 0x262f1, 0x262f4           # stz $f0 / stz $f2
        assert Read(APPLY_START, APPLY_END) == [0x64, 0xf0, 0x64, 0xf2]
        damage_taken, NONE, MOST = 0x33d0, 0xffff, 9999

        src = [
            Read(APPLY_START, APPLY_END),
            asm.LDA(aegis, asm.ABS),
            asm.AND(0x00ff, asm.IMM16),
            asm.BEQ("DONE"),
        ] + [asm.STZ(address, asm.ABS) for address in eye_colors] + [
            asm.A8(),
            asm.LDA(0x01, asm.IMM8),
            asm.STA(shaking, asm.ABS),
            asm.A16(),
            asm.LDA(damage_taken + monster, asm.ABS),
            asm.CMP(NONE, asm.IMM16),
            asm.BEQ("DONE"),
            asm.STZ(damage_taken + monster, asm.ABS),
            asm.CPX(monster, asm.IMM8),
            asm.BGE("DONE"),                    # (a monster's attack: not a character's)
            asm.PHA(),
            asm.LDA(damage_taken, asm.ABS_X),
            asm.CMP(NONE, asm.IMM16),
            asm.BEQ("ONLY_THIS"),
            asm.PLA(),
            asm.CLC(),
            asm.ADC(damage_taken, asm.ABS_X),
            asm.BRA("AT_MOST"),
            "ONLY_THIS",
            asm.PLA(),
            "AT_MOST",
            asm.CMP(MOST + 1, asm.IMM16),
            asm.BLT("TAKEN"),
            asm.LDA(MOST, asm.IMM16),
            "TAKEN",
            asm.STA(damage_taken, asm.ABS_X),
            "DONE",
            asm.RTL(),
        ]
        reverse = Write(Bank.F0, src, "dark unicorn: deathaegis turns damage on the attacker")
        Reserve(APPLY_START, APPLY_END, "dark unicorn: deathaegis hook").write(
            asm.JSL(reverse.start_address_snes))
