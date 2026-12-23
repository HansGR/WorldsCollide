from memory.space import Bank, Reserve, Write, Read
import instruction.asm as asm

from final_boss.final_boss import FinalBoss, ABILITY_DATA_START

class Number060(FinalBoss):
    # number 060, of the extended catalog (asked for by name: never the random final boss). a
    # design from the community: magimaster, with 4500 mp, which dies without mp. what it casts
    # costs it twice (the second time shown as a number on it), and its own oblivion burns its
    # mp too. three stages by its hp (the second also by its mp), which it can go back through
    # when healed: it takes 3/4 of hp damage in the second and 1/2 in the third
    #
    #   Goner       Oblivion: merton's looks. water and wind on everyone, itself too, and 75 to 125 mp from each
    #   Revenger    Transience: haste on itself; then (Clear) condemned for each of the party
    #   HyperDrive  Death Pact: roulette's looks. one of the party is undead (not brought back) and has seizure, for the battle
    #   Confusion   PhaseShift: slow 2's looks. those with haste are stopped or frozen, those with slow get haste
    NAME = "Number 060"
    SKETCH = "Rasp"
    HP, MP = 2 ** 16 - 1, 4500
    MAGIC, BATTLE_POWER, DEFENSE, MAGIC_DEFENSE, EVASION, SPEED = 1.1, 1.1, 1.2, 1.1, 1.1, 1.1     # of final kefka's
    THIRD_STAGE_EVASION = 1.2
    STEAL = "Thunder Shld"
    BOLT, WIND, WATER = 0x04, 0x10, 0x80    # elements
    SOURCE = "MagiMaster"                   # its sprite, in the palette below
    # (from the picture of it that came with the design: the game's sprite recoloured, twice the size)
    PALETTE = [(0, 0, 0), (0, 0, 0), (24, 23, 26), (31, 29, 28), (11, 12, 16), (19, 20, 25), (12, 9, 7), (9, 16, 6),
               (20, 18, 14), (17, 14, 11), (15, 16, 20), (9, 7, 5), (6, 5, 5), (8, 8, 14), (4, 5, 8), (2, 3, 6)]

    OBLIVION, OBLIVION_NAME, OBLIVION_SOURCE = "Goner", "Oblivion", "Merton"
    TRANSIENCE, TRANSIENCE_NAME, TRANSIENCE_SOURCE = "Revenger", "Transience", "Haste"
    TRANSIENCE_SECOND, TRANSIENCE_SECOND_SOURCE = "Clear", "Condemned"
    DEATH_PACT, DEATH_PACT_NAME, DEATH_PACT_SOURCE, DEATH_PACT_LOOKS = "HyperDrive", "Death Pact", "Targeting", "Roulette"
    PHASESHIFT, PHASESHIFT_NAME, PHASESHIFT_SOURCE = "Confusion", "PhaseShift", "Slow 2"
    OBLIVION_POWER, OBLIVION_MP, OBLIVION_BURNS, OBLIVION_BURNS_MORE = 110, 254, 75, 51     # mp from each: 75 to 125
    TRANSIENCE_MP = 75
    DEATH_PACT_MP, PHASESHIFT_MP = 225, 200
    BLUE = (8, 14, 31)                      # the hue of oblivion and phaseshift
    # where condemned counts from, in its battle: 15 to 35 (negarapa's condemned_count_mod, with no stamina)
    CONDEMNED_COUNT, CONDEMNED_COUNT_RANGE, CONDEMNED_STAMINA_SHIFT = 15, 21, 8
    SECOND_STAGE_HP, THIRD_STAGE_HP, SECOND_STAGE_MP = 55000, 35000, 3500      # at these or below

    # attack data
    TARGETS_BYTE, ELEMENT_BYTE, FLAGS1_BYTE, FLAGS2_BYTE, FLAGS3_BYTE = 0, 1, 2, 3, 4
    MP_BYTE, POWER_BYTE, FLAGS4_BYTE, HIT_RATE_BYTE, EFFECT_BYTE, STATUS_BYTE = 5, 6, 7, 8, 9, 10
    ONE_TARGET, SOME_TARGETS = 0x43, 0x63   # shock wave's, shrapnel's (the script says who)
    NOT_REFLECTED = 0x02                    # of flags 2
    NOT_DODGED = 0x20                       # of flags 3
    NO_EFFECT, PHASESHIFT_EFFECT = 0xff, 0x45       # (0x45: a special effect that does nothing in the game)

    # script
    STAGE_AT_LEAST = 0x0a                   # a condition of its own (stage_condition_mod), in the place of one the game does not use
    HIT, VARIABLE_AT_LEAST, BIT_CLEAR = 0x05, 0x0d, 0x15
    SELF, ALL_CHARACTERS = 0x36, 0x43       # targets
    AS_AIMED = 0x47                         # the game's own aim for the attack (a target named in a turn is the target of what follows in it, until another is)
    ONE_FOR_THE_PACT, SELF_WITHOUT_HASTE = 0xf0, 0xf1       # targets of its own (choices_mod)
    SET_BIT = 0x01
    # the battle's script variables (4 and up are kept from battle to battle: it sets its own
    # as it starts, and what it adds to the battle waits for that), and their bits
    FLAGS, OWN, PICK, IN_PACT, STAGE, COST = 0, 1, 2, 4, 5, 6       # (the cost is two bytes)
    STARTED, PACT_DONE = 2, 3               # of FLAGS (final kefka's entrance has the first two)
    NUMBER_ONLY = 0x01                      # of OWN: the damage on it is its cost, to show (not hp)
    CHARACTERS = 4

    def enemies_mod(self, enemies):
        from data.item_names import name_id as item_id

        self.source = enemies.get_enemy(self.SOURCE)
        number = self.enemy(enemies)
        number.name = self.NAME
        number.hp, number.mp = self.HP, self.MP
        number.magic = min(round(number.magic * self.MAGIC), 255)
        number.vigor = min(round(number.vigor * self.BATTLE_POWER), 255)    # (a monster's "vigor" is the power of its battle)
        number.defense = min(round(number.defense * self.DEFENSE), 255)
        number.magic_defense = min(round(number.magic_defense * self.MAGIC_DEFENSE), 255)
        number.speed = min(round(number.speed * self.SPEED), 255)
        self.third_stage_evasion = min(round(number.evasion * self.THIRD_STAGE_EVASION), 127)
        number.evasion = min(round(number.evasion * self.EVASION), 127)
        self.evasion = number.evasion
        number.absorb_elements = 0
        number.immune_elements = 0
        number.weak_elements = self.BOLT
        number.steal_rare = number.steal_common = item_id[self.STEAL]
        number.die_at_zero_mp = 1
        number.status_immunities.haste = number.status_immunities.slow = number.status_immunities.reflect = 0

    def scripts_mod(self, scripts):
        # (its battle program is written out in final_boss/README.md: keep it up to date with this)
        import data.enemy_script_commands as ai_instr
        from data.spell_names import name_id
        If, Spell = ai_instr.If, ai_instr.Spell
        EndTurn, EndIf, Bits, Set = ai_instr.EndTurn, ai_instr.EndIf, ai_instr.Bits, ai_instr.Arithmetic

        def attacks(*names):
            return [name_id[name] for name in names]
        oblivion, death_pact, phaseshift, nothing = attacks(self.OBLIVION, self.DEATH_PACT, self.PHASESHIFT, "Nothing")
        merton, battle, rasp = attacks("Merton", "Battle", "Rasp")
        transience = (name_id[self.TRANSIENCE], self.SELF)
        transience_second = (name_id[self.TRANSIENCE_SECOND], self.ALL_CHARACTERS)
        spells = attacks("Fire 3", "Ice 3", "Bolt 3", "Rasp", "Flare", "Pearl", "Meteor", "Bio", "CleanSweep")
        def aimed(attack):
            return (attack, self.AS_AIMED)

        # its choices (choices_mod: an attack value for each list). a list named with a + gives
        # what follows the pick of the list before it: transience's second part, and the second
        # spell of a pair (in the design, "a, then b / c, then d" is two choices of two spells)
        choices = {
            "spells"        : spells,
            "more"          : attacks("W Wind", "Quake", "Quartr", "Quasar", "Meteor", "Aero", "Doom", "Demi", "L.4 Flare", "Sour Mouth"),
            "phaseshift"    : [(phaseshift, self.ALL_CHARACTERS)],
            "oblivion/merton" : [oblivion, merton],
            "pact"          : [(death_pact, self.ONE_FOR_THE_PACT)],
            "transience"    : [transience],
            "transience+"   : [transience_second],
            "rasp"          : [rasp],
            "after rasp"    : [(name_id["Rflect"], self.SELF)] + attacks("Bio", "Slow", "Fire 3"),
            "fourth"        : attacks("Rasp", "Fire 3", "Bolt 3", "Ice 3"),
            "fourth+"       : attacks("Meteor", "Meteor", "Meteor", "Meteor"),
            "fifth"         : [(phaseshift, self.ALL_CHARACTERS), merton, oblivion] + attacks("Aero", "W Wind", "Meteor"),
            "sixth"         : [transience, rasp] + attacks("Slow 2", "Osmose"),
            "sixth+"        : [transience_second] + attacks("Quartr") + [nothing, nothing],
            "seventh"       : attacks("Quake") + [oblivion] + attacks("Flare"),
            # (the third stage: after haste on itself, and the pact on one of the party, in the
            # same turn, each is aimed as the game aims it)
            "haste"         : [(name_id["Haste"], self.SELF_WITHOUT_HASTE)],
            "last 1"        : [aimed(oblivion)],
            "last 2"        : [aimed(name_id["GrandTrain"]), aimed(oblivion)],
            "last 3"        : [aimed(name_id["Sour Mouth"]), aimed(oblivion)],
            "last 4"        : [aimed(name_id["Ultima"]), aimed(oblivion)],
            "hit 1"         : [battle, nothing, nothing],
            "hit 2"         : [battle, nothing],
            "hit 3"         : [battle, battle, battle, nothing],
        }
        names = list(choices)
        self.choices = list(choices.values())
        self.paired = (self.PICK, [index for index, name in enumerate(names) if name.endswith("+")])
        for name in names:
            if name.endswith("+"):
                assert len(choices[name]) == len(choices[name[:-1]])
        def choice(*which):
            return [Spell(self.choice_value(names.index(name))) for name in which]

        script = scripts.get_script(self.ENEMY)
        instructions = script.instructions
        first_turn = instructions.index(EndIf())        # its first turn, as it appears (the entrance, and that it was made)
        main_end = instructions.index(ai_instr.EndMainLoop())
        death_end = instructions.index(EndIf(), main_end)       # what it does when it is hit starts with its death
        death = instructions[main_end + 1 : death_end + 1]
        assert len(death) == 4 and isinstance(death[1], ai_instr.Animate)

        never = If(0x13, 0x00, 0x05)            # (five characters or more are alive)
        def stage(least):
            return If(self.STAGE_AT_LEAST, least, 0x00)
        def in_stage(least):                    # (the stage its turns are in: what it is hit in, and the damage it takes)
            return If(self.VARIABLE_AT_LEAST, self.STAGE, least)
        hit = If(self.HIT, 0x00, 0x00)

        turns = (
            # as the battle starts: its variables
            # (not who is in the pact: that is set as its choice is read, which can be before
            # these are carried out. it counts once the pact is done)
            [If(self.BIT_CLEAR, self.FLAGS, self.STARTED), Set(self.STAGE, 1),
             Set(self.COST, 0), Set(self.COST + 1, 0), Bits(self.SET_BIT, self.FLAGS, self.STARTED), never, EndIf()]
            # death pact, once, when its turns are first past the first stage. not a turn
            + [stage(2), If(self.BIT_CLEAR, self.FLAGS, self.PACT_DONE), Bits(self.SET_BIT, self.FLAGS, self.PACT_DONE)]
            + choice("pact") + [never, EndIf()]
            # the third stage: haste first whenever it has none
            + [stage(3), Set(self.STAGE, 3)]
            + choice("haste", "last 1") + [EndTurn()]
            + choice("haste", "last 2") + [EndTurn()]
            + choice("haste", "last 3") + [EndTurn()]
            + choice("haste", "last 4") + [EndIf()]
            # the second stage
            + [stage(2), Set(self.STAGE, 2)]
            + choice("transience", "transience+") + [EndTurn()]
            + choice("rasp", "after rasp") + [EndTurn()]
            + choice("oblivion/merton") + [EndTurn()]
            + choice("fourth", "fourth+") + [EndTurn()]
            + choice("fifth") + [EndTurn()]
            + choice("sixth", "sixth+") + [EndTurn()]
            + choice("seventh") + [EndIf()]
            # the first stage
            + [Set(self.STAGE, 1)]
            + choice("spells") + [EndTurn()]
            + choice("more") + [EndTurn()]
            + choice("phaseshift") + [EndTurn()]
            + choice("spells") + [EndTurn()]
            + choice("oblivion/merton")
        )

        answers = (
            [in_stage(3), hit] + choice("hit 3") + [EndIf()]
            + [in_stage(2), hit] + choice("hit 2") + [EndIf()]
            + [hit] + choice("hit 1")
        )

        instructions[:] = (instructions[:first_turn + 1] + turns
                           + [instructions[main_end]] + death + answers + instructions[-1:])
        assert isinstance(instructions[-1], ai_instr.EndScript)
        # (what it does when it dies is whole: the final death's animation, and the end of the battle)
        died = instructions.index(ai_instr.EndMainLoop()) + 1
        assert instructions[died : died + len(death)] == death

    def data_mod(self, data):
        from data.spell_names import name_id

        def get(attack, byte):
            return data.rom.get_bytes(attack + byte, 1)[0]
        def put(attack, byte, *values):
            data.rom.set_bytes(attack + byte, list(values))
        def change(attack, byte, on = 0, off = 0):
            put(attack, byte, (get(attack, byte) | on) & ~off & 0xff)

        # oblivion: merton (on everyone, the caster too), of water and wind. the mp it burns is attacks_mod's
        oblivion = self.new_attack_mod(data, name_id[self.OBLIVION], name_id[self.OBLIVION_SOURCE], self.OBLIVION_NAME)
        put(oblivion, self.ELEMENT_BYTE, self.WATER | self.WIND)
        put(oblivion, self.MP_BYTE, self.OBLIVION_MP)
        put(oblivion, self.POWER_BYTE, self.OBLIVION_POWER)

        # transience: haste (on itself, whatever reflect it has); then condemned on the party
        # (not on those protected from death), not dodged, under the same name
        transience = self.new_attack_mod(data, name_id[self.TRANSIENCE], name_id[self.TRANSIENCE_SOURCE], self.TRANSIENCE_NAME)
        put(transience, self.MP_BYTE, self.TRANSIENCE_MP)
        change(transience, self.FLAGS2_BYTE, on = self.NOT_REFLECTED)
        second = self.new_attack_mod(data, name_id[self.TRANSIENCE_SECOND], name_id[self.TRANSIENCE_SECOND_SOURCE], self.TRANSIENCE_NAME)
        put(second, self.TARGETS_BYTE, self.SOME_TARGETS)
        change(second, self.FLAGS3_BYTE, on = self.NOT_DODGED)
        put(second, self.MP_BYTE, 0)
        put(second, self.HIT_RATE_BYTE, 0)

        # death pact: targeting's data (it shows who and does no more), with roulette's looks.
        # who, and what it does to them, are the choice's and attacks_mod's
        death_pact = self.new_attack_mod(data, name_id[self.DEATH_PACT], name_id[self.DEATH_PACT_SOURCE], self.DEATH_PACT_NAME,
                                         animation_source = name_id[self.DEATH_PACT_LOOKS])
        put(death_pact, self.TARGETS_BYTE, self.ONE_TARGET)
        put(death_pact, self.MP_BYTE, self.DEATH_PACT_MP)
        put(death_pact, self.EFFECT_BYTE, self.NO_EFFECT)

        # phaseshift: slow 2 with no status of its own, not dodged: its special effect sets them
        phaseshift = self.new_attack_mod(data, name_id[self.PHASESHIFT], name_id[self.PHASESHIFT_SOURCE], self.PHASESHIFT_NAME)
        put(phaseshift, self.TARGETS_BYTE, self.SOME_TARGETS)
        change(phaseshift, self.FLAGS3_BYTE, on = self.NOT_DODGED)
        put(phaseshift, self.MP_BYTE, self.PHASESHIFT_MP)
        put(phaseshift, self.HIT_RATE_BYTE, 0)
        put(phaseshift, self.EFFECT_BYTE, self.PHASESHIFT_EFFECT)
        put(phaseshift, self.STATUS_BYTE, 0x00, 0x00, 0x00, 0x00)
        put(phaseshift, self.FLAGS4_BYTE, 0x00)         # (slow 2's: a miss where its status is not set)

        # oblivion and phaseshift are blue (here, once their animations are in place: the
        # attacks' data is written after battle_mod)
        for attack in (self.OBLIVION, self.PHASESHIFT):
            self.attack_colors_mod(name_id[attack], self.tint(*self.BLUE))

    def battle_mod(self):
        from final_boss.negarapa import Negarapa

        self.giant_sprite_mod(self.source, palette = self.PALETTE)
        self.choices_mod(self.choices, own_targets = self.targets(), paired = self.paired)
        self.stage_condition_mod()
        self.phaseshift_mod()
        self.cost_mod()
        self.attacks_mod()
        Negarapa.condemned_count_mod(self)
        self.death_in_own_counter_mod()

    def targets(self):
        # the targets of its own, for its choices: code that leaves them in $b8, or the carry
        # set for no action (8 bit a, x and y, in bank f0)
        variables = 0x3eb0
        in_pact = variables + self.IN_PACT
        statuses, statuses3, masks, present, targets = 0x3ee4, 0x3ef8, 0x3018, 0x3a74, 0xb8
        GONE, HASTE = 0xc2, 0x08                # dead, stone or a zombie
        random_index, RANDOM_NUMBERS = 0xbe, 0xc0fd00
        some = 0xee                             # scratch byte of the script reader
        monster = 8
        LAST = (self.CHARACTERS - 1) * 2

        return {
            # one of the party who is there and not gone, for the pact: kept (one more than which)
            self.ONE_FOR_THE_PACT : [
                asm.STZ(some, asm.DIR),
                asm.LDX(LAST, asm.IMM8),
                "PACT_CHARACTER",
                asm.LDA(statuses, asm.ABS_X),
                asm.AND(GONE, asm.IMM8),
                asm.BNE("PACT_NEXT"),
                asm.LDA(masks, asm.ABS_X),
                asm.BIT(present, asm.ABS),
                asm.BEQ("PACT_NEXT"),
                asm.TSB(some, asm.DIR),
                "PACT_NEXT",
                asm.DEX(),
                asm.DEX(),
                asm.BPL("PACT_CHARACTER"),
                asm.LDA(some, asm.DIR),
                asm.SEC(),
                asm.BEQ("PACT_END"),
                "PACT_ANOTHER",
                asm.INC(random_index, asm.DIR),
                asm.LDX(random_index, asm.DIR),
                asm.LDA(RANDOM_NUMBERS, asm.LNG_X),
                asm.AND(self.CHARACTERS - 1, asm.IMM8),
                asm.ASL(),
                asm.TAX(),
                asm.LDA(masks, asm.ABS_X),
                asm.BIT(some, asm.DIR),
                asm.BEQ("PACT_ANOTHER"),
                asm.STA(targets, asm.DIR),
                asm.STZ(targets + 1, asm.DIR),
                asm.TXA(),
                asm.INC(),
                asm.STA(in_pact, asm.ABS),
                asm.CLC(),
                "PACT_END",
            ],
            # itself, when it has no haste
            self.SELF_WITHOUT_HASTE : [
                asm.LDA(statuses3 + monster, asm.ABS),
                asm.AND(HASTE, asm.IMM8),
                asm.SEC(),
                asm.BNE("HASTE_END"),
                asm.STZ(targets, asm.DIR),
                asm.LDA(0x01, asm.IMM8),        # the first monster
                asm.STA(targets + 1, asm.DIR),
                asm.CLC(),
                "HASTE_END",
            ],
        }

    def stage_condition_mod(self):
        # its script's condition for its stages: If(STAGE_AT_LEAST, n, 0). the third is with this
        # hp or less; the second with that hp or less, or this mp or less; else the first.
        # in the place of condition 0x0a, which the game does not use
        # y = the monster. 8 bit a, x and y
        CONDITIONS = 0x21d55                # pointers
        UNUSED_CONDITION = 0x1d2c           # rts
        hp, mp, argument = 0x3bf4, 0x3c08, 0x3a2e

        pointer = CONDITIONS + self.STAGE_AT_LEAST * 2
        assert Read(pointer, pointer + 1) == list(UNUSED_CONDITION.to_bytes(2, "little"))
        if not self.scaled:
            stages = [
                asm.A16(),
                asm.LDA(hp, asm.ABS_Y),
                asm.CMP(self.THIRD_STAGE_HP + 1, asm.IMM16),
                asm.BLT("THIRD"),
                asm.CMP(self.SECOND_STAGE_HP + 1, asm.IMM16),
                asm.BLT("SECOND"),
                asm.LDA(mp, asm.ABS_Y),
                asm.CMP(self.SECOND_STAGE_MP + 1, asm.IMM16),
                asm.BLT("SECOND"),
            ]
        else:
            # with -sfb its hp and mp are scaled as the battle starts (by the seed's hp/mp scaling flag): the
            # thresholds are the same parts of what it then has at most (in 256ths)
            most_hp, most_mp = 0x3c1c, 0x3c30
            part, PARTS = 0xee, 256             # (a scratch word of the script reader)
            def threshold(value, of, most, label):
                # a = most * parts / 256: for each bit of the parts, from the lowest, half of
                # (a + most if it is set)
                return [
                    asm.LDA(round(value * PARTS / of), asm.IMM16),
                    asm.STA(part, asm.DIR),
                    asm.LDA(0x0000, asm.IMM16),
                    asm.LDX(8, asm.IMM8),
                    f"BIT_{label}",
                    asm.LSR(part, asm.DIR),
                    asm.BCC(f"HALF_{label}"),
                    asm.CLC(),
                    asm.ADC(most, asm.ABS_Y),
                    f"HALF_{label}",
                    asm.ROR(),
                    asm.DEX(),
                    asm.BNE(f"BIT_{label}"),
                ]
            stages = (
                [asm.PHX(), asm.A16()]
                + threshold(self.THIRD_STAGE_HP, self.HP, most_hp, "THIRD")
                + [asm.CMP(hp, asm.ABS_Y), asm.BGE("THIRD_SCALED")]
                + threshold(self.SECOND_STAGE_HP, self.HP, most_hp, "SECOND")
                + [asm.CMP(hp, asm.ABS_Y), asm.BGE("SECOND_SCALED")]
                + threshold(self.SECOND_STAGE_MP, self.MP, most_mp, "MP")
                + [asm.CMP(mp, asm.ABS_Y), asm.BGE("SECOND_SCALED")]
                + [asm.PLX(), asm.BRA("FIRST"),
                   "THIRD_SCALED", asm.PLX(), asm.BRA("THIRD"),
                   "SECOND_SCALED", asm.PLX(), asm.BRA("SECOND"),
                   "FIRST"]
            )
        condition = Write(Bank.F0, stages + [
            asm.A8(),
            asm.LDA(1, asm.IMM8),
            asm.BRA("STAGE"),
            "THIRD",
            asm.A8(),
            asm.LDA(3, asm.IMM8),
            asm.BRA("STAGE"),
            "SECOND",
            asm.A8(),
            asm.LDA(2, asm.IMM8),
            "STAGE",
            asm.CMP(argument, asm.ABS),     # (carry set: at least that)
            asm.RTL(),
        ], "number 060: its stage, for its script")
        space = Write(Bank.C2, [
            asm.JSL(condition.start_address_snes),
            asm.RTS(),
        ], "number 060: stage script condition")
        Reserve(pointer, pointer + 1, "number 060: stage script condition pointer").write(
            list((space.start_address & 0xffff).to_bytes(2, "little")))

    def phaseshift_mod(self):
        # phaseshift's special effect, for each target: one with haste is stopped or frozen (one
        # chance in two each), one with slow gets haste, anyone else nothing
        # y = the target. 8 bit a, x and y
        TARGET_EFFECTS, NOTHING = 0x23dcd, 0x388c
        statuses3, set3, set4 = 0x3ef8, 0x3de8, 0x3de9      # the third status byte; the third and fourth to set
        SLOW, HASTE, STOP, FROZEN = 0x04, 0x08, 0x10, 0x02
        random_index, RANDOM_NUMBERS = 0xbe, 0xc0fd00

        pointer = TARGET_EFFECTS + self.PHASESHIFT_EFFECT * 2
        assert Read(pointer, pointer + 1) == list(NOTHING.to_bytes(2, "little")), "the effect is in use"
        routine = Write(Bank.F0, [
            asm.LDA(statuses3, asm.ABS_Y),
            asm.BIT(HASTE, asm.IMM8),
            asm.BNE("HASTE"),
            asm.BIT(SLOW, asm.IMM8),
            asm.BEQ("DONE"),
            asm.LDA(HASTE, asm.IMM8),
            "THIRD",
            asm.ORA(set3, asm.ABS_Y),
            asm.STA(set3, asm.ABS_Y),
            "DONE",
            asm.RTL(),
            "HASTE",
            asm.PHX(),
            asm.INC(random_index, asm.DIR),
            asm.LDX(random_index, asm.DIR),
            asm.LDA(RANDOM_NUMBERS, asm.LNG_X),
            asm.PLX(),
            asm.LSR(),
            asm.LDA(STOP, asm.IMM8),
            asm.BLT("THIRD"),
            asm.LDA(FROZEN, asm.IMM8),
            asm.ORA(set4, asm.ABS_Y),
            asm.STA(set4, asm.ABS_Y),
            asm.RTL(),
        ], "number 060: phaseshift")
        space = Write(Bank.C2, [
            asm.JSL(routine.start_address_snes),
            asm.RTS(),
        ], "number 060: phaseshift call")
        Reserve(pointer, pointer + 1, "number 060: phaseshift effect pointer").write(
            list((space.start_address & 0xffff).to_bytes(2, "little")))

    def cost_mod(self):
        # what it casts costs it twice. where an action's mp is paid (C2/32B1: from the mp of
        # the one who acts, or the action becomes "not enough mp"), its cost is kept, to be taken
        # again and shown as the action's damage is applied (attacks_mod). and without the mp
        # for it, it dies, as it does at no mp
        # x = the one who acts. 16 bit a, 8 bit x and y. returns as the game's own: a = the mp
        # left, carry clear for not enough
        PAY_START, PAY_END = 0x232b6, 0x232bc           # sec / lda $3c08,x / sbc $3a4c
        assert Read(PAY_START, PAY_END) == [0x38, 0xbd, 0x08, 0x3c, 0xed, 0x4c, 0x3a]
        enemy_ids, mp, hp, action_cost, set1 = 0x33a8, 0x3c08, 0x3bf4, 0x3a4c, 0x3dd4
        from data.spell_names import name_id
        attack, attack_flags2, haste = 0xb6, 0x11a3, name_id["Haste"]
        cost = 0x3eb0 + self.COST
        monster, DEATH = 8, 0x0080

        pay = Write(Bank.F0, [
            asm.CPX(monster, asm.IMM8),
            asm.BNE("PAY"),
            asm.LDA(enemy_ids, asm.ABS_X),
            asm.CMP(self.enemy_id, asm.IMM16),
            asm.BNE("PAY"),
            asm.LDA(action_cost, asm.ABS),
            asm.STA(cost, asm.ABS),
            # (the haste it casts on itself in its third stage is the game's: for it, in its
            # hands, reflect is not looked at. the attack's data, as loaded for this strike)
            asm.LDA(attack, asm.DIR),
            asm.AND(0x00ff, asm.IMM16),
            asm.CMP(haste, asm.IMM16),
            asm.BNE("NOT_HASTE"),
            asm.LDA(self.NOT_REFLECTED, asm.IMM16),
            asm.TSB(attack_flags2, asm.ABS),
            "NOT_HASTE",
            asm.SEC(),
            asm.LDA(mp, asm.ABS_X),
            asm.SBC(action_cost, asm.ABS),
            asm.BGE("PAID"),
            asm.STZ(cost, asm.ABS),
            asm.STZ(mp, asm.ABS_X),
            asm.LDA(set1, asm.ABS_X),
            asm.ORA(DEATH, asm.IMM16),
            asm.STA(set1, asm.ABS_X),
            asm.CLC(),
            "PAID",
            asm.RTL(),
            "PAY",
            asm.SEC(),
            asm.LDA(mp, asm.ABS_X),
            asm.SBC(action_cost, asm.ABS),
            asm.RTL(),
        ], "number 060: its mp is paid")
        space = Write(Bank.C2, [
            asm.JSL(pay.start_address_snes),
            asm.RTS(),
        ], "number 060: its mp is paid, call")
        Reserve(PAY_START, PAY_END, "number 060: an action's mp is paid", asm.NOP()).write(
            asm.JSR(space.start_address, asm.ABS))

        # the number shown on it for the second payment is not hp or mp damage: where what an
        # entity was healed less what it was damaged is worked out, for its hp (C2/1323) and
        # for its mp (C2/1350), that is nothing when the number on it is only to show
        # y = the entity. 16 bit a. returns a and the flags as the game's own
        HEALED_MINUS_DAMAGE = 0x13a7            # a = healing - damage (zero flag: none, carry: healing)
        own = 0x3eb0 + self.OWN
        number = Write(Bank.F0, [
            asm.PHP(),
            asm.PHA(),
            asm.CPY(monster, asm.IMM8),
            asm.BNE("AS_IT_IS"),
            asm.LDA(self.NUMBER_ONLY, asm.IMM16),
            asm.TRB(own, asm.ABS),
            asm.BEQ("AS_IT_IS"),
            asm.PLA(),
            asm.PLP(),
            asm.LDA(0x0000, asm.IMM16),         # (zero flag set: none)
            asm.RTL(),
            "AS_IT_IS",
            asm.PLA(),
            asm.PLP(),
            asm.RTL(),
        ], "number 060: a number only to show")
        space = Write(Bank.C2, [
            asm.JSR(HEALED_MINUS_DAMAGE, asm.ABS),
            asm.JSL(number.start_address_snes),
            asm.RTS(),
        ], "number 060: a number only to show, call")
        for start in (0x21323, 0x21350):
            assert Read(start, start + 2) == [0x20, HEALED_MINUS_DAMAGE & 0xff, HEALED_MINUS_DAMAGE >> 8]
            Reserve(start, start + 2, "number 060: healed less damaged").write(
                asm.JSR(space.start_address, asm.ABS))

    def attacks_mod(self):
        # where a strike's damage is applied (C2/62EF, for every entity that has some: a word
        # each, 0xffff for none), before it is, in its battle and once it has started:
        #   - the one in the pact has seizure for as long as they live
        #   - it takes 3/4 of the hp damage in its second stage, 1/2 in its third, where it also evades more
        #   and when the strike is its own (it is the first monster of its battle):
        #   - oblivion: 75 to 125 mp from each of the party and from itself
        #   - death pact: the one chosen is undead (as with a relic ring: not brought back)
        #   - the action's cost is taken from its mp a second time, and shown on it as damage
        #     when it has none of its own
        # x = the attacker. 16 bit a, 8 bit x and y
        from data.spell_names import name_id
        APPLY_START, APPLY_END = 0x262f1, 0x262f4           # stz $f0 / stz $f2
        assert Read(APPLY_START, APPLY_END) == [0x64, 0xf0, 0x64, 0xf2]
        damage_taken, NONE = 0x33d0, 0xffff
        monster = 8                             # the first monster, among the battle's ten
        variables = 0x3eb0
        flags, own, in_pact, stage, cost = (variables + variable for variable in (self.FLAGS, self.OWN, self.IN_PACT, self.STAGE, self.COST))
        enemy_ids, statuses, statuses2, traits, present, masks = 0x33a8, 0x3ee4, 0x3ee5, 0x3c95, 0x3a74, 0x3018
        mp, set1, attack, attack_flags2, evasion = 0x3c08, 0x3dd4, 0xb6, 0x11a3, 0x3b54
        SEIZURE, UNDEAD, DEATH, ON_MP = 0x40, 0x80, 0x0080, 0x80
        changed, MENUS = 0x3204, 0x0080
        random_index, RANDOM_NUMBERS = 0xbe, 0xc0fd00
        amount = 0xf0                           # scratch (the game's own is about to use it from zero)
        LAST = (self.CHARACTERS - 1) * 2

        def burn_own():
            # the amount from its mp (16 bit a): at none, it dies
            return [
                asm.LDA(mp + monster, asm.ABS),
                asm.SEC(),
                asm.SBC(amount, asm.DIR),
                asm.BEQ("NO_MP"),
                asm.BGE("SOME_MP"),
                "NO_MP",
                asm.LDA(set1 + monster, asm.ABS),
                asm.ORA(DEATH, asm.IMM16),
                asm.STA(set1 + monster, asm.ABS),
                asm.LDA(0x0000, asm.IMM16),
                "SOME_MP",
                asm.STA(mp + monster, asm.ABS),
                asm.RTS(),
            ]
        burn = Write(Bank.F0, burn_own(), "number 060: mp from itself").start_address & 0xffff

        # 75 to 125, in the amount (8 bit a; x is lost)
        some = Write(Bank.F0, [
            asm.INC(random_index, asm.DIR),
            asm.LDX(random_index, asm.DIR),
            asm.LDA(RANDOM_NUMBERS, asm.LNG_X),
            asm.AND(0x3f, asm.IMM8),
            asm.CMP(self.OBLIVION_BURNS_MORE, asm.IMM8),
            asm.BLT("BELOW"),
            asm.SBC(64 - self.OBLIVION_BURNS_MORE, asm.IMM8),
            "BELOW",
            asm.CLC(),
            asm.ADC(self.OBLIVION_BURNS, asm.IMM8),
            asm.STA(amount, asm.DIR),
            asm.STZ(amount + 1, asm.DIR),
            asm.RTS(),
        ], "number 060: oblivion, how much mp").start_address & 0xffff

        src = [
            Read(APPLY_START, APPLY_END),
            asm.PHX(),
            asm.PHY(),
            asm.LDA(enemy_ids + monster, asm.ABS),
            asm.CMP(self.enemy_id, asm.IMM16),
            asm.BNE("LEAVE"),
            asm.LDA(flags, asm.ABS),
            asm.BIT(1 << self.STARTED, asm.IMM16),
            asm.BNE("ITS_BATTLE"),
            "LEAVE",
            asm.BRA("DONE_NEAR"),
            "ITS_BATTLE",
            asm.A8(),

            # its evasion, by its stage (the battle keeps 256 - twice the evasion)
            asm.LDA(stage, asm.ABS),
            asm.CMP(3, asm.IMM8),
            asm.LDA((256 - 2 * self.evasion) & 0xff, asm.IMM8),
            asm.BLT("EVASION"),
            asm.LDA((256 - 2 * self.third_stage_evasion) & 0xff, asm.IMM8),
            "EVASION",
            asm.STA(evasion + monster, asm.ABS),

            # the pact
            asm.LDA(flags, asm.ABS),
            asm.BIT(1 << self.PACT_DONE, asm.IMM8),
            asm.BEQ("NO_PACT"),
            asm.LDA(in_pact, asm.ABS),
            asm.BEQ("NO_PACT"),
            asm.DEC(),
            asm.BIT(0xff ^ LAST, asm.IMM8),
            asm.BNE("NO_PACT"),
            asm.TAY(),
            asm.LDA(statuses, asm.ABS_Y),
            asm.BMI("NO_PACT"),                 # (dead)
            asm.LDA(statuses2, asm.ABS_Y),
            asm.ORA(SEIZURE, asm.IMM8),
            asm.STA(statuses2, asm.ABS_Y),
            "NO_PACT",

            # the damage it takes
            asm.LDA(attack_flags2, asm.ABS),
            asm.BMI("NOT_LESS"),                # (on mp)
            asm.LDA(stage, asm.ABS),
            asm.CMP(2, asm.IMM8),
            asm.BLT("NOT_LESS"),
            asm.A16(),
            asm.LDA(damage_taken + monster, asm.ABS),
            asm.CMP(NONE, asm.IMM16),
            asm.BEQ("LESS_DONE"),
            asm.LSR(),
            asm.STA(amount, asm.DIR),           # half
            asm.A8(),
            asm.LDA(stage, asm.ABS),
            asm.CMP(3, asm.IMM8),
            asm.A16(),                          # (keeps the flags)
            asm.BGE("HALF"),
            asm.LSR(amount, asm.DIR),           # a quarter less
            asm.LDA(damage_taken + monster, asm.ABS),
            asm.SEC(),
            asm.SBC(amount, asm.DIR),
            asm.STA(amount, asm.DIR),
            "HALF",
            asm.LDA(amount, asm.DIR),
            asm.STA(damage_taken + monster, asm.ABS),
            asm.STZ(amount, asm.DIR),
            "LESS_DONE",
            asm.A8(),
            "NOT_LESS",
            asm.BRA("OWN"),
            "DONE_NEAR",
            asm.BRA("DONE_FAR"),

            # its own strikes
            "OWN",
            asm.LDA(2, asm.S),                  # the attacker
            asm.CMP(monster, asm.IMM8),
            asm.BNE("DONE_FAR8"),
            asm.LDA(attack, asm.DIR),
            asm.CMP(name_id[self.OBLIVION], asm.IMM8),
            asm.BEQ("OBLIVION"),
            asm.CMP(name_id[self.DEATH_PACT], asm.IMM8),
            asm.BNE("COST"),
            asm.LDA(in_pact, asm.ABS),
            asm.BEQ("COST"),
            asm.DEC(),
            asm.BIT(0xff ^ LAST, asm.IMM8),
            asm.BNE("COST"),
            asm.TAY(),
            asm.LDA(traits, asm.ABS_Y),
            asm.ORA(UNDEAD, asm.IMM8),
            asm.STA(traits, asm.ABS_Y),
            asm.BRA("COST"),
            "DONE_FAR8",
            asm.A16(),
            "DONE_FAR",
            asm.BRA("DONE"),

            "OBLIVION",
            asm.LDY(LAST, asm.IMM8),
            "BURNT",
            asm.LDA(masks, asm.ABS_Y),
            asm.BIT(present, asm.ABS),
            asm.BEQ("NOT_BURNT"),
            asm.JSR(some, asm.ABS),
            asm.A16(),
            asm.LDA(mp, asm.ABS_Y),
            asm.SEC(),
            asm.SBC(amount, asm.DIR),
            asm.BGE("LEFT"),
            asm.LDA(0x0000, asm.IMM16),
            "LEFT",
            asm.STA(mp, asm.ABS_Y),
            asm.LDA(MENUS, asm.IMM16),          # (what they can now afford in their menus is looked at
            asm.ORA(changed, asm.ABS_Y),        # again, as when the game itself takes mp: C2/138A)
            asm.STA(changed, asm.ABS_Y),
            asm.A8(),
            "NOT_BURNT",
            asm.DEY(),
            asm.DEY(),
            asm.BPL("BURNT"),
            asm.JSR(some, asm.ABS),
            asm.A16(),
            asm.JSR(burn, asm.ABS),
            asm.A8(),
            asm.BRA("COST"),

            "COST",
            asm.A16(),
            asm.LDA(cost, asm.ABS),
            asm.BEQ("COST_DONE"),
            asm.STA(amount, asm.DIR),
            asm.STZ(cost, asm.ABS),
            asm.JSR(burn, asm.ABS),
            asm.LDA(damage_taken + monster, asm.ABS),
            asm.CMP(NONE, asm.IMM16),
            asm.BNE("COST_DONE"),
            asm.LDA(amount, asm.DIR),
            asm.STA(damage_taken + monster, asm.ABS),
            asm.LDA(self.NUMBER_ONLY, asm.IMM16),
            asm.TSB(own, asm.ABS),
            "COST_DONE",
            asm.STZ(amount, asm.DIR),
            "DONE",
            asm.PLY(),
            asm.PLX(),
            asm.RTL(),
        ]
        hook = Write(Bank.F0, src, "number 060: what its battle adds as damage is applied")
        Reserve(APPLY_START, APPLY_END, "number 060: damage is applied", asm.NOP()).write(
            asm.JSL(hook.start_address_snes))
