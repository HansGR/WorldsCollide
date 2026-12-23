from memory.space import Bank, Reserve, Write, Read
import instruction.asm as asm

from final_boss.final_boss import FinalBoss, DAMAGED, ABILITY_DATA_START

class ReactorEX(FinalBoss):
    # reactor ex, of the extended catalog (asked for by name: never the random final boss). a
    # design from the community: guardian in blue and gold. it has to be kept under attack:
    # every third turn is core flare, which is weaker the more often it was damaged since the
    # last one, and after seven times or more is an ultima on itself. two stages by its hp; in
    # the second it redlines: haste and a barrier, and the next hit on it is for 9999
    #
    #   Goner       CORE FLARE: l.4 flare's looks. 8500 / (1 + the times it was damaged) to each of the party
    #   Revenger    POWER TAP: osmose's looks. two thirds of the target's mp, and it gains three times that in hp
    #   HyperDrive  REDLINE: tekbarrier (safe and reflect) and haste; the next hit on it is for 9999
    #   new         FEEDBACK: the next one to damage it takes as much
    NAME = "Reactor EX"
    SKETCH = "Ultima"
    HP = 2 ** 16 - 1                        # the most an enemy can have
    DEFENSE, MAGIC_DEFENSE = 1.2, 1.2       # of final kefka's
    STEAL = "Megalixir"
    ICE, PEARL = 0x02, 0x20                 # elements
    SOURCE = "Guardian"                     # its sprite, in the palette below
    LOWER = 40                              # pixels lower in its mold (the sprite is wide, not high): level with the party, the room above it
    # (from the picture of it that came with the design: the game's sprite recoloured, twice the size)
    PALETTE = [(0, 0, 0), (0, 0, 0), (18, 21, 26), (13, 16, 22), (10, 12, 18), (7, 10, 15), (6, 8, 13), (4, 6, 10),
               (3, 5, 8), (2, 3, 6), (2, 2, 3), (1, 1, 2), (28, 22, 8), (17, 11, 3), (9, 6, 1), (20, 13, 3)]

    CORE_FLARE, CORE_FLARE_NAME, CORE_FLARE_SOURCE = "Goner", "CORE FLARE", "L.4 Flare"
    POWER_TAP, POWER_TAP_NAME, POWER_TAP_SOURCE = "Revenger", "POWER TAP", "Osmose"
    REDLINE, REDLINE_NAME, REDLINE_SOURCE = "HyperDrive", "REDLINE", "TekBarrier"
    FEEDBACK, FEEDBACK_NAME, FEEDBACK_LOOKS = "Confusion", "FEEDBACK", "Shell"
    CORE_FLARE_DAMAGE, CORE_FLARE_OVERLOAD = 8500, 7    # divided by 1 + the times it was damaged; this many: ultima on itself
    POWER_TAP_HEALS = 3                     # times the mp it takes (two thirds of what the target has)
    REDLINE_DAMAGE = 9999

    GONER_TEXT = "REACTOR CORE HEATING UP<wait 60 frames><end>"
    GONER_TEXT_ID = 140
    SECOND_TEXT = 0x12                      # a line of vargas which goner_text_mod empties
    SECOND_STAGE_TEXT = "REACTOR CORE HAS LOST STABILITY<wait 60 frames><end>"

    # attack data
    TARGETS_BYTE, ELEMENT_BYTE, FLAGS1_BYTE, FLAGS2_BYTE, FLAGS3_BYTE = 0, 1, 2, 3, 4
    MP_BYTE, POWER_BYTE, FLAGS4_BYTE, HIT_RATE_BYTE, EFFECT_BYTE, STATUS_BYTE = 5, 6, 7, 8, 9, 10
    ALL_OF_THE_PARTY = 0x6e
    NO_DEFENSE_NO_SPLIT = 0x60              # of flags 1
    RUNIC, NOT_REFLECTED = 0x08, 0x02       # of flags 2
    NOT_DODGED, DRAINS = 0x20, 0x02         # of flags 3
    HASTE = 0x08                            # of the third status byte
    CORE_FLARE_EFFECT, POWER_TAP_EFFECT, ARMED_EFFECT = 0x45, 0x46, 0x47       # special effects that do nothing in the game

    # script
    HP_BELOW, BIT_SET, BIT_CLEAR, HIT, LACKS_STATUS = 0x06, 0x14, 0x15, 0x05, 0x09      # conditions
    SELF, DEFAULT, ATTACKER, ALL_CHARACTERS, ONE_CHARACTER = 0x36, 0x47, 0x47, 0x43, 0x44    # targets (when it is hit, the default is who hit it)
    SET_BIT, CLEAR_BIT = 0x01, 0x02
    ADD = 0x80                              # of a script's arithmetic
    HASTE_STATUS = 19                       # the status's number, for a condition
    SECOND_STAGE = 56                       # percent of its hp: 36700 of 65535
    # the battle's script variables (2 and 3 are the damaged condition's), and FLAGS's bits
    FLAGS, DAMAGED_TIMES, DAMAGED_TIMES_KEPT, ARMED = 0, 4, 5, 6
    TAPPED = 7                              # (two bytes) the hp power tap gave it, to show
    SAID, LIST_START = 0, 1                 # it has said that it lost stability; its second stage's turns start again
    REDLINE_ARMED, FEEDBACK_ARMED = 0x01, 0x02          # ARMED's bits
    SHAKE, NO_SHAKE = 0x15, 0x16            # a script's animations of its own (shake_mod): the battlefield shakes, and no longer does

    def enemies_mod(self, enemies):
        from data.item_names import name_id as item_id

        self.source = enemies.get_enemy(self.SOURCE)
        reactor = self.enemy(enemies)
        reactor.name = self.NAME
        reactor.hp = self.HP
        reactor.defense = min(round(reactor.defense * self.DEFENSE), 255)
        reactor.magic_defense = min(round(reactor.magic_defense * self.MAGIC_DEFENSE), 255)
        reactor.absorb_elements = reactor.weak_elements = 0
        reactor.immune_elements = 0                     # (half the damage of ice and pearl: battle_mod)
        reactor.steal_rare = reactor.steal_common = item_id[self.STEAL]
        reactor.status_immunities.haste = 0             # (its own, from redline)
        reactor.status_immunities.slow = 0              # (an enemy protected from slow is protected from haste)
        reactor.status_immunities.safe = reactor.status_immunities.reflect = 0
        reactor.status_effects.dance = 0                # final kefka floats for good ("dance" in a monster's data): a machine on the ground does not

    def scripts_mod(self, scripts):
        # (its battle program is written out in final_boss/README.md: keep it up to date with this)
        import data.enemy_script_commands as ai_instr
        from data.spell_names import name_id
        If, Spell, Target = ai_instr.If, ai_instr.Spell, ai_instr.SetTarget
        EndTurn, EndIf, Message, Bits = ai_instr.EndTurn, ai_instr.EndIf, ai_instr.Message, ai_instr.Bits

        def attacks(*names):
            return [name_id[name] for name in names]
        core_flare, power_tap, redline, feedback = attacks(self.CORE_FLARE, self.POWER_TAP, self.REDLINE, self.FEEDBACK)
        nothing, ultima, forcefield, shrapnel, megazerk = attacks("Nothing", "Ultima", "ForceField", "Shrapnel", "Megazerk")
        feedback = (feedback, self.SELF)

        # its choices (choices_mod: an attack value for each list). megazerk is on one of the party
        megazerk = (megazerk, self.ONE_CHARACTER)
        blaster, confuser = ((name_id[name], self.ONE_CHARACTER) for name in ("Blaster", "Confuser"))
        bio_blast = (name_id["Bio Blast"], self.ALL_CHARACTERS)
        choices = [
            # first stage, first and second turn
            attacks("Battle") + [megazerk, blaster, bio_blast, confuser] + attacks("Bolt 3", "WaveCannon"),
            attacks("Net", "Battle", "Cold Dust", "Dischord", "X-fer", "TekMissile", "Shrapnel"),
            # core flare, and what it is when it was damaged seven times or more since the last
            [core_flare],
            [(ultima, self.SELF)],
            # hit in the first stage
            attacks("Tek Laser", "Missile") + [power_tap] + attacks("Battle") + [feedback] + [nothing] * 4,
            # second stage, fourth and fifth turn
            attacks("Launcher") + [feedback, (shrapnel, self.ALL_CHARACTERS)] + attacks("Entwine", "Train"),
            [power_tap] + attacks("TekMissile", "Shrapnel") + [bio_blast, blaster] + attacks("X-fer") + [megazerk] + attacks("WaveCannon"),
            # hit in the second stage
            attacks("Schiller") + [feedback] + attacks("Battle", "Shrapnel") + [nothing] * 4,
        ]
        first, second, core, overload, hit_first, fourth, fifth, hit_second = (self.choice_value(index) for index in range(len(choices)))
        self.choices = choices
        self.counted = (2, self.DAMAGED_TIMES, self.CORE_FLARE_OVERLOAD, 3, self.DAMAGED_TIMES_KEPT)   # (core and overload: which of the lists)

        script = scripts.get_script(self.ENEMY)
        instructions = script.instructions
        first_turn = instructions.index(EndIf())        # its first turn, as it appears (the entrance, and that it was made)
        main_end = instructions.index(ai_instr.EndMainLoop())
        death_end = instructions.index(EndIf(), main_end)       # what it does when it is hit starts with its death
        death = instructions[main_end + 1 : death_end + 1]
        assert len(death) == 4 and isinstance(death[1], ai_instr.Animate)

        second_stage = If(self.HP_BELOW, self.SELF, self.SECOND_STAGE)
        never = If(0x13, 0x00, 0x05)            # (five characters or more are alive)
        default = Target(self.DEFAULT)          # (a condition on its own hp leaves it as the target of what follows)
        def flag(bit):
            return If(self.BIT_SET, self.FLAGS, bit)
        def no_flag(bit):
            return If(self.BIT_CLEAR, self.FLAGS, bit)
        def set_flag(bit):
            return Bits(self.SET_BIT, self.FLAGS, bit)
        def clear_flag(bit):
            return Bits(self.CLEAR_BIT, self.FLAGS, bit)

        # a script is blocks which end with EndIf: each turn, from the top, the first block whose
        # conditions are all true is the turn (up to an EndTurn in it, from where it goes on the
        # next time it is reached). a block that ends with a condition which is never true is done
        # and the turn goes on with the blocks after it
        turns = [
            # the second stage, once: it says so, and the battlefield shakes (until the turn after
            # its redline). not a turn
            second_stage, no_flag(self.SAID), set_flag(self.SAID),
            Message(self.SECOND_TEXT), ai_instr.Animate(self.SHAKE, 0x01, 0x00), never, EndIf(),
            # redline, when its turns start (again) and it has no haste. the count for core flare
            # starts again with it
            second_stage, flag(self.LIST_START), If(self.LACKS_STATUS, self.SELF, self.HASTE_STATUS),
            clear_flag(self.LIST_START), ai_instr.Arithmetic(self.DAMAGED_TIMES, 0), Target(self.SELF), Spell(redline), EndIf(),
            # and its turns: five, with core flare as the second and the last
            second_stage, clear_flag(self.LIST_START), ai_instr.Animate(self.NO_SHAKE, 0x01, 0x00),
            default, Spell(power_tap), Target(self.SELF), Spell(feedback[0]), EndTurn(),
            default, Spell(core), EndTurn(),
            default, Spell(fourth), EndTurn(),
            default, Spell(fifth), EndTurn(),
            default, Spell(core), set_flag(self.LIST_START), EndIf(),

            # the first stage: three turns
            Spell(first), EndTurn(),
            Spell(second), EndTurn(),
            Spell(core),
        ]

        # hit: each time it is damaged counts for core flare. then one of its answers
        hit = [
            If(DAMAGED, 0x00, 0x00), ai_instr.Arithmetic(self.DAMAGED_TIMES, self.ADD | 1), never, EndIf(),
            second_stage, If(self.HIT, 0x00, 0x00), Target(self.ATTACKER), Spell(hit_second), EndIf(),
            If(self.HIT, 0x00, 0x00), Target(self.ATTACKER), Spell(hit_first),
        ]

        # its opener, as it appears: it says that it heats up, and forcefield. its second stage's
        # turns start with redline
        # (script variables 4 and up are kept from battle to battle: its own start from none)
        opener = ([ai_instr.Arithmetic(variable, 0) for variable in (self.DAMAGED_TIMES, self.DAMAGED_TIMES_KEPT, self.ARMED)]
                  + [Message(self.GONER_TEXT_ID), set_flag(self.LIST_START), Spell(forcefield), EndIf()])
        instructions[:] = (instructions[:first_turn] + opener + turns
                           + [instructions[main_end]] + death + hit + instructions[-1:])
        assert isinstance(instructions[-1], ai_instr.EndScript)
        # (what it does when it dies is whole: the final death's animation, and the end of the battle)
        died = instructions.index(ai_instr.EndMainLoop()) + 1
        assert instructions[died : died + len(death)] == death

    def data_mod(self, data):
        from data.spell_names import name_id

        self.goner_text_mod(data, self.GONER_TEXT, room = True)
        data.dialogs.set_single_line_battle_text(self.SECOND_TEXT, self.SECOND_STAGE_TEXT)

        def get(attack, byte):
            return data.rom.get_bytes(attack + byte, 1)[0]
        def put(attack, byte, *values):
            data.rom.set_bytes(attack + byte, list(values))
        def change(attack, byte, on = 0, off = 0):
            put(attack, byte, (get(attack, byte) | on) & ~off & 0xff)

        # core flare: l.4 flare's looks, on the whole party, not dodged and whatever the
        # defenses. its damage is its special effect's (effects_mod)
        core_flare = self.new_attack_mod(data, name_id[self.CORE_FLARE], name_id[self.CORE_FLARE_SOURCE], self.CORE_FLARE_NAME)
        put(core_flare, self.TARGETS_BYTE, self.ALL_OF_THE_PARTY)
        put(core_flare, self.ELEMENT_BYTE, 0x00)
        put(core_flare, self.FLAGS1_BYTE, self.NO_DEFENSE_NO_SPLIT)
        change(core_flare, self.FLAGS3_BYTE, on = self.NOT_DODGED)
        put(core_flare, self.MP_BYTE, 0)
        put(core_flare, self.FLAGS4_BYTE, 0x00)         # (l.4 flare's: only those of a level that 4 divides)
        put(core_flare, self.HIT_RATE_BYTE, 0)
        put(core_flare, self.EFFECT_BYTE, self.CORE_FLARE_EFFECT)

        # power tap: osmose (the target's mp to the caster's), not dodged and not for runic. how
        # much, and its hp, are its special effect's
        power_tap = self.new_attack_mod(data, name_id[self.POWER_TAP], name_id[self.POWER_TAP_SOURCE], self.POWER_TAP_NAME)
        change(power_tap, self.FLAGS2_BYTE, off = self.RUNIC)
        change(power_tap, self.FLAGS3_BYTE, off = self.DRAINS)      # (the mp is not given to it: hp is, by its effect)
        change(power_tap, self.FLAGS3_BYTE, on = self.NOT_DODGED)
        put(power_tap, self.MP_BYTE, 0)
        put(power_tap, self.HIT_RATE_BYTE, 0)
        put(power_tap, self.EFFECT_BYTE, self.POWER_TAP_EFFECT)

        # redline: tekbarrier with haste. its special effect arms it: the next hit is for 9999
        redline = self.new_attack_mod(data, name_id[self.REDLINE], name_id[self.REDLINE_SOURCE], self.REDLINE_NAME)
        change(redline, self.STATUS_BYTE + 2, on = self.HASTE)
        put(redline, self.MP_BYTE, 0)
        put(redline, self.EFFECT_BYTE, self.ARMED_EFFECT)

        # feedback: nothing but its special effect, which arms it: the next to damage it takes as much
        feedback = self.new_attack_mod(data, name_id[self.FEEDBACK], name_id[self.REDLINE_SOURCE], self.FEEDBACK_NAME,
                                       animation_source = name_id[self.FEEDBACK_LOOKS])
        put(feedback, self.STATUS_BYTE, 0x00, 0x00, 0x00, 0x00)
        change(feedback, self.FLAGS2_BYTE, on = self.NOT_REFLECTED)     # (redline gives it reflect, and feedback follows it)
        put(feedback, self.MP_BYTE, 0)
        put(feedback, self.EFFECT_BYTE, self.ARMED_EFFECT)

    def battle_mod(self):
        self.giant_sprite_mod(self.source, palette = self.PALETTE, lower = self.LOWER)
        self.half_damage_mod(self.ICE | self.PEARL)
        self.damaged_condition_mod()
        self.choices_mod(self.choices, self.counted)
        self.effects_mod()
        self.armed_mod()
        self.shake_mod()

    def effects_mod(self):
        # the special effects of its own attacks, for each target
        # y = the target, and the attacker is on the stack (C2/387E pushes x, y and the flags and
        # calls bank c2's part of this, which calls this). 8 bit a, x and y
        # (bank c2 has little room: the code is in bank f0)
        from data.spell_names import name_id
        ATTACKER = 8
        TARGET_EFFECTS, NOTHING = 0x23dcd, 0x388c
        damage_modifiers, damage = 0x3414, 0x11b0
        variables = 0x3eb0
        mp, hp, most_hp = 0x3c08, 0x3bf4, 0x3c1c
        attack = 0xb6
        DIVIDEND, DIVISOR, QUOTIENT = 0x4204, 0x4206, 0x4214
        def wait():                             # 16 cycles for a division
            return [asm.NOP() for _ in range(8)]

        def effect(number, src, name):
            pointer = TARGET_EFFECTS + number * 2
            assert Read(pointer, pointer + 1) == list(NOTHING.to_bytes(2, "little")), "the effect is in use"
            routine = Write(Bank.F0, src, f"reactor ex: {name}")
            space = Write(Bank.C2, [
                asm.JSL(routine.start_address_snes),
                asm.RTS(),
            ], f"reactor ex: {name} call")
            Reserve(pointer, pointer + 1, f"reactor ex: {name} effect pointer").write(
                list((space.start_address & 0xffff).to_bytes(2, "little")))

        # core flare: 8500 / (1 + the times it was damaged since the last one, as the choice of
        # core flare kept them), whatever the defenses
        damages = Write(Bank.F0, [byte for times in range(self.CORE_FLARE_OVERLOAD)
                                  for byte in (self.CORE_FLARE_DAMAGE // (1 + times)).to_bytes(2, "little")],
                        "reactor ex: core flare's damage")
        effect(self.CORE_FLARE_EFFECT, [
            asm.PHX(),
            asm.LDA(variables + self.DAMAGED_TIMES_KEPT, asm.ABS),
            asm.CMP(self.CORE_FLARE_OVERLOAD, asm.IMM8),
            asm.BLT("TIMES"),
            asm.LDA(self.CORE_FLARE_OVERLOAD - 1, asm.IMM8),
            "TIMES",
            asm.ASL(),
            asm.TAX(),
            asm.A16(),
            asm.LDA(damages.start_address_snes, asm.LNG_X),
            asm.STA(damage, asm.ABS),
            asm.A8(),
            asm.STZ(damage_modifiers, asm.ABS),
            asm.PLX(),
            asm.RTL(),
        ], "core flare")

        # power tap: two thirds of the mp the target has (what it has, less a third of it), and
        # it gains three times that in hp, its most at the most. (set as its hp is: what an
        # attack heals its caster is given to mp when the attack is on mp, as osmose is)
        # (the console's divider, by long addresses: the battle's data bank is 7e)
        effect(self.POWER_TAP_EFFECT, [
            asm.LDA(ATTACKER, asm.S),
            asm.TAX(),
            asm.A16(),
            asm.LDA(mp, asm.ABS_Y),
            asm.STA(DIVIDEND, asm.LNG),
            asm.A8(),
            asm.LDA(3, asm.IMM8),
            asm.STA(DIVISOR, asm.LNG),
        ] + wait() + [
            asm.A16(),
            asm.LDA(mp, asm.ABS_Y),
            asm.SEC(),
            asm.SBC(QUOTIENT, asm.LNG),
            asm.STA(damage, asm.ABS),
        ] + [
            asm.CLC(), asm.ADC(damage, asm.ABS),
        ] * (self.POWER_TAP_HEALS - 1) + [
            asm.STA(variables + self.TAPPED, asm.ABS),      # (shown on it as healing: armed_mod)
            asm.CLC(),
            asm.ADC(hp, asm.ABS_X),
            asm.BCS("MOST"),
            asm.CMP(most_hp, asm.ABS_X),
            asm.BLT("GAINED"),
            "MOST",
            asm.LDA(most_hp, asm.ABS_X),
            "GAINED",
            asm.STA(hp, asm.ABS_X),
            asm.A8(),
            asm.STZ(damage_modifiers, asm.ABS),
            asm.RTL(),
        ], "power tap")

        # redline and feedback arm it (armed_mod): which of the two, by the attack
        effect(self.ARMED_EFFECT, [
            asm.LDA(attack, asm.DIR),
            asm.CMP(name_id[self.REDLINE], asm.IMM8),
            asm.BNE("FEEDBACK"),
            asm.LDA(self.REDLINE_ARMED, asm.IMM8),
            asm.BRA("ARM"),
            "FEEDBACK",
            asm.LDA(self.FEEDBACK_ARMED, asm.IMM8),
            "ARM",
            asm.TSB(variables + self.ARMED, asm.ABS),
            asm.RTL(),
        ], "redline and feedback arm it")

    def armed_mod(self):
        # redline: the next hit that damages it is for 9999, whatever it was. feedback: the next
        # one of the party to damage it takes as much (after redline: 9999 then).
        # where a strike's damage is applied (C2/62EF, for every entity that has some: a word
        # each, 0xffff for none), before it is. it is the first monster of its battle
        # x = the attacker. 16 bit a, 8 bit x and y
        APPLY_START, APPLY_END = 0x262f1, 0x262f4           # stz $f0 / stz $f2
        assert Read(APPLY_START, APPLY_END) == [0x64, 0xf0, 0x64, 0xf2]
        from data.spell_names import name_id
        damage_taken, healed, NONE, MOST = 0x33d0, 0x33e4, 0xffff, 9999
        attack, tapped = 0xb6, 0x3eb0 + self.TAPPED
        monster = 8                             # the first monster, among the battle's ten
        armed = 0x3eb0 + self.ARMED             # the script's variables

        src = [
            Read(APPLY_START, APPLY_END),
            # power tap, its own: what it gained is shown on it as healing (the hp is its
            # already: an attack on mp gives what it heals to mp)
            asm.CPX(monster, asm.IMM8),
            asm.BNE("NOT_TAP"),
            asm.A8(),
            asm.LDA(attack, asm.DIR),
            asm.CMP(name_id[self.POWER_TAP], asm.IMM8),
            asm.A16(),                          # (keeps the zero flag)
            asm.BNE("NOT_TAP"),
            asm.LDA(tapped, asm.ABS),
            asm.STA(healed + monster, asm.ABS),
            "NOT_TAP",
            asm.LDA(damage_taken + monster, asm.ABS),
            asm.BEQ("DONE"),
            asm.CMP(NONE, asm.IMM16),
            asm.BEQ("DONE"),
            asm.A8(),
            asm.LDA(self.REDLINE_ARMED, asm.IMM8),
            asm.TRB(armed, asm.ABS),            # (the zero flag: it was not armed)
            asm.A16(),
            asm.BEQ("FEEDBACK"),
            asm.LDA(self.REDLINE_DAMAGE, asm.IMM16),
            asm.STA(damage_taken + monster, asm.ABS),
            "FEEDBACK",
            asm.CPX(monster, asm.IMM8),
            asm.BGE("DONE"),                    # (not one of the party: it stays armed)
            asm.A8(),
            asm.LDA(self.FEEDBACK_ARMED, asm.IMM8),
            asm.TRB(armed, asm.ABS),
            asm.A16(),
            asm.BEQ("DONE"),
            asm.LDA(damage_taken, asm.ABS_X),
            asm.CMP(NONE, asm.IMM16),
            asm.BNE("MORE"),
            asm.LDA(0x0000, asm.IMM16),
            "MORE",
            asm.CLC(),
            asm.ADC(damage_taken + monster, asm.ABS),
            asm.CMP(MOST + 1, asm.IMM16),
            asm.BLT("TAKEN"),
            asm.LDA(MOST, asm.IMM16),
            "TAKEN",
            asm.STA(damage_taken, asm.ABS_X),
            "DONE",
            asm.RTL(),
        ]
        armed_hook = Write(Bank.F0, src, "reactor ex: redline and feedback, when it is damaged")
        Reserve(APPLY_START, APPLY_END, "reactor ex: damage is applied", asm.NOP()).write(
            asm.JSL(armed_hook.start_address_snes))

    def shake_mod(self):
        # two animations its script asks for (as king pug's steps are: carried out in its turn,
        # after what was said has been shown), which show nothing: the battlefield shakes, as it
        # does while final kefka charges up for goner (a flag of the battle's animations), and
        # no longer does
        ANIMATE_START, ANIMATE_END = 0x2642d, 0x26433       # rep #$20 / lda $b8 / sta $3a2a
        RETURN = 0xc262c6                       # an rts of bank c2
        assert Read(RETURN & 0x3fffff, RETURN & 0x3fffff) == [0x60]
        kind, shaking = 0xb6, 0x6285

        src = [
            asm.LDA(kind, asm.DIR),
            asm.CMP(self.SHAKE, asm.IMM8),
            asm.BEQ("SHAKE"),
            asm.CMP(self.NO_SHAKE, asm.IMM8),
            asm.BEQ("NO_SHAKE"),
            Read(ANIMATE_START, ANIMATE_END),
            asm.RTL(),

            "SHAKE",
            asm.LDA(0x01, asm.IMM8),
            asm.STA(shaking, asm.ABS),
            asm.BRA("DONE"),
            "NO_SHAKE",
            asm.STZ(shaking, asm.ABS),
            "DONE",
            asm.PLA(),                          # nothing more of this animation: back to who asked for
            asm.PLA(),                          # it, not to where this was called from
            asm.PLA(),
            asm.JMP(RETURN, asm.LNG),
        ]
        shake = Write(Bank.F0, src, "reactor ex: the battlefield shakes")
        Reserve(ANIMATE_START, ANIMATE_END, "script animation: the kind", asm.NOP()).write(
            asm.JSL(shake.start_address_snes))
