from memory.space import Bank, Reserve, Write, Read
import instruction.asm as asm

from final_boss.final_boss import FinalBoss, DAMAGED, ABILITY_DATA_START

class Kijin(FinalBoss):
    # kijin, of the extended catalog (asked for by name: never the random final boss). a design
    # from the community: katanasoul in black with a red blade. one stage, thirteen turns in
    # order whatever its hp, and the last three again and again. it marks one of the party
    # (targeting+): its attacks are on that one, and when that one dies it gains their hp
    #
    #   Clear       TARGETING+: targeting's looks. the one it marks
    #   Goner       FAULTLINE: magnitude8's looks. earth, whatever the defense, on the marked one, who is put in the front row
    #   Confusion   IANUKI: raid's looks. half the hp of all but the marked one; then shock wave on the marked one for all of it together
    #   Revenger    BLOODLUST: its own looks. berserk for those in the back row
    NAME = "Kijin"
    SKETCH = "GrandTrain"
    HP = 2 ** 16 - 1                        # the most an enemy can have
    SPEED, BATTLE_POWER, MAGIC_DEFENSE = 1.2, 0.9, 0.8      # of final kefka's
    STEAL = "Megalixir"
    POISON = 0x08                           # element
    SOURCE = "KatanaSoul"                   # its sprite, in the palette below, as large as the other final bosses (the design's 1.1 times was small)
    # (from the picture of it that came with the design, a redraw of the game's sprite: each of
    # the sprite's colors is the picture's where the sprite has that color)
    PALETTE = [(0, 0, 0), (4, 3, 4), (28, 8, 10), (24, 14, 7), (18, 7, 5), (4, 3, 5), (17, 6, 7), (5, 5, 7),
               (15, 7, 7), (26, 20, 10), (10, 5, 6), (6, 4, 6), (2, 2, 3), (3, 3, 4), (22, 4, 6), (12, 0, 2)]
    # the blade shares two colors with the robe: where the blade is (left of this column, above
    # this row) they are two colors of its own, which the sprite hardly uses (and gives up)
    BLADE_COLUMNS, BLADE_ROWS = 14, 30
    BLADE_COLORS, GIVEN_UP = {7 : 14, 5 : 15}, {14 : 10, 15 : 10}

    TARGETING, TARGETING_NAME, TARGETING_SOURCE = "Clear", "Targeting+", "Targeting"
    FAULTLINE, FAULTLINE_NAME, FAULTLINE_SOURCE = "Goner", "Faultline", "Magnitude8"
    IANUKI, IANUKI_NAME, IANUKI_SOURCE, IANUKI_LOOKS = "Confusion", "Ianuki", "Demi", "Raid"
    BLOODLUST, BLOODLUST_NAME, BLOODLUST_SOURCE = "Revenger", "Bloodlust", "Bserk"
    IANUKI_SECOND = "Shock Wave"            # the game's own, for the damage of ianuki's first part
    FAULTLINE_POWER = 75
    IANUKI_SIXTEENTHS = 8                   # of the hp its targets have
    MOST = 9999
    THROWN = ["Dirk", "Ashura", "Imperial", "Murasame", "Ragnarok"]

    # attack data
    TARGETS_BYTE, ELEMENT_BYTE, FLAGS1_BYTE, FLAGS2_BYTE, FLAGS3_BYTE = 0, 1, 2, 3, 4
    MP_BYTE, POWER_BYTE, FLAGS4_BYTE, HIT_RATE_BYTE, EFFECT_BYTE, STATUS_BYTE = 5, 6, 7, 8, 9, 10
    ONE_TARGET, SOME_TARGETS = 0x43, 0x63   # shock wave's, shrapnel's (the script says who)
    NO_DEFENSE, NO_SPLIT, NOT_IF_DEATH_PROTECTED = 0x20, 0x40, 0x02     # of flags 1
    NOT_DODGED, FRACTION = 0x20, 0x80       # of flags 3
    NO_EFFECT = 0xff

    # script
    HIT_BY_COMMAND, HIT_BY_ELEMENT, BIT_SET, BIT_CLEAR = 0x01, 0x04, 0x14, 0x15     # conditions
    MAGIC, X_MAGIC, LORE, SUMMON = 0x02, 0x17, 0x0c, 0x19       # commands
    THROW = 0x08
    SELF, ALL_CHARACTERS = 0x36, 0x43       # targets
    MARKED, MARK, UNMARKED, BACK_ROW = 0xf0, 0xf1, 0xf2, 0xf3   # targets of its own (choices_mod)
    SET_BIT = 0x01
    # the battle's script variables (2 and 3 are the damaged condition's; 4 and up are kept from
    # battle to battle, so it starts by setting its own), and FLAGS's bits
    FLAGS, PICK, MARKED_ONE, HEALS_FROM, SUM = 0, 1, 4, 5, 6    # (the sum is two bytes)
    LAST_TURNS, SUM_WAITS = 0, 1
    CHARACTERS = 4

    def enemies_mod(self, enemies):
        from data.item_names import name_id as item_id

        self.source = enemies.get_enemy(self.SOURCE)
        kijin = self.enemy(enemies)
        kijin.name = self.NAME
        kijin.hp = self.HP
        kijin.speed = min(round(kijin.speed * self.SPEED), 255)
        kijin.vigor = max(1, round(kijin.vigor * self.BATTLE_POWER))    # (a monster's "vigor" is the power of its battle)
        kijin.magic_defense = max(1, round(kijin.magic_defense * self.MAGIC_DEFENSE))
        kijin.immune_elements = kijin.weak_elements = 0
        kijin.absorb_elements = self.POISON
        kijin.steal_rare = kijin.steal_common = item_id[self.STEAL]
        kijin.status_immunities.haste = 0               # (its own)
        kijin.status_immunities.slow = 0                # (an enemy protected from slow is protected from haste)
        kijin.status_effects.dance = 0                  # final kefka floats for good ("dance" in a monster's data): it stands

    def scripts_mod(self, scripts):
        # (its battle program is written out in final_boss/README.md: keep it up to date with this)
        import data.enemy_script_commands as ai_instr
        from data.spell_names import name_id
        from data.item_names import name_id as item_id
        If, Spell, Target = ai_instr.If, ai_instr.Spell, ai_instr.SetTarget
        EndTurn, EndIf, Bits = ai_instr.EndTurn, ai_instr.EndIf, ai_instr.Bits

        def attacks(*names):
            return [name_id[name] for name in names]
        targeting, faultline, ianuki, bloodlust, shock = attacks(self.TARGETING, self.FAULTLINE, self.IANUKI, self.BLOODLUST, self.IANUKI_SECOND)
        nothing, battle, shrapnel, hyperdrive, haste = attacks("Nothing", "Battle", "Shrapnel", "HyperDrive", "Haste")
        def marked(attack):
            return (attack, self.MARKED)
        def thrown(item):
            return (item_id[item], self.MARKED, self.THROW)
        faultline, battle, hyperdrive, shock = marked(faultline), marked(battle), marked(hyperdrive), marked(shock)
        shrapnel_all, shrapnel = (shrapnel, self.ALL_CHARACTERS), marked(shrapnel)
        ianuki, haste = (ianuki, self.UNMARKED), (haste, self.SELF)

        # its choices (choices_mod: an attack value for each list). "a, then b / c / d, then e"
        # is a, then one of b, c and d, then e. a list named with a + gives what follows the
        # pick of the list before it (ianuki's second part)
        choices = {
            "mark"      : [(targeting, self.MARK)],
            "first"     : [faultline, haste, battle, battle],
            "battle"    : [battle],
            "second"    : [battle, battle, shrapnel_all],
            "second, last" : [battle, shrapnel, nothing],
            "bloodlust" : [(bloodlust, self.BACK_ROW)],
            "ianuki"    : [ianuki],
            "ianuki+"   : [shock],
            "shrapnel"  : [shrapnel_all],
            "fifth"     : [battle, faultline, ianuki, hyperdrive, nothing],
            "fifth+"    : [nothing, nothing, shock, nothing, nothing],
            "sixth"     : [thrown(item) for item in self.THROWN],
            "seventh"   : attacks("Flare Star") + [ianuki],
            "seventh+"  : [nothing, shock],
            "haste"     : [haste],
            "ninth"     : [battle, hyperdrive, thrown(self.THROWN[-1])],
            "stop"      : [marked(name_id["Stop"])],
            "blaster"   : [marked(name_id["Blaster"])],
            # damaged by magic with no element, and by anything else
            "magic"     : [nothing] * 3 + [shrapnel_all, shrapnel, shrapnel_all],
            "magic+"    : [nothing] * 5 + [shrapnel],
            "blow"      : [marked(name_id["R.Polarity"]), marked(name_id["Blaster"]), shrapnel]
                          + attacks("Cold Dust", "Bserk") + [hyperdrive, battle] + [nothing] * 4,
        }
        names = list(choices)
        self.choices = list(choices.values())
        self.paired = (self.PICK, [index for index, name in enumerate(names) if name.endswith("+")])
        for name in names:
            if name.endswith("+"):
                assert len(choices[name]) == len(choices[name[:-1]])
        def choice(name):
            return [Spell(self.CHOICE + names.index(name))]
        def turn(name):
            # (who it has marked is looked at before each turn: targeting+ again if they are gone)
            return choice("mark") + choice(name) + (choice(name + "+") if name + "+" in names else [])

        script = scripts.get_script(self.ENEMY)
        instructions = script.instructions
        first_turn = instructions.index(EndIf())        # its first turn, as it appears (the entrance, and that it was made)
        main_end = instructions.index(ai_instr.EndMainLoop())
        death_end = instructions.index(EndIf(), main_end)       # what it does when it is hit starts with its death
        death = instructions[main_end + 1 : death_end + 1]
        assert len(death) == 4 and isinstance(death[1], ai_instr.Animate)

        grand_train, ultima, fallen_one, meteor, forcefield = attacks("GrandTrain", "Ultima", "Fallen One", "Meteor", "ForceField")
        turns = (
            # ten turns, once
            [If(self.BIT_CLEAR, self.FLAGS, self.LAST_TURNS)]
            + turn("first") + choice("battle") + [EndTurn()]
            + turn("battle") + choice("second") + choice("second, last") + [EndTurn()]
            + turn("bloodlust") + [EndTurn()]
            + turn("ianuki") + [EndTurn()]
            + turn("shrapnel") + choice("fifth") + choice("fifth+") + [EndTurn()]
            + turn("sixth") + [EndTurn()]
            + turn("seventh") + [EndTurn()]
            + turn("haste") + choice("bloodlust") + [EndTurn()]
            + turn("battle") + choice("ninth") + [EndTurn()]
            + turn("stop") + choice("blaster") + [Bits(self.SET_BIT, self.FLAGS, self.LAST_TURNS), EndIf()]
            # and three, for good
            + choice("mark") + [Spell(grand_train)] + choice("ianuki") + choice("ianuki+") + [EndTurn()]
            + choice("mark") + [Spell(ultima)] + choice("ianuki") + choice("ianuki+") + [EndTurn()]
            + choice("mark") + [Spell(fallen_one), Spell(meteor)]
        )

        # hit: forcefield for damage of an element; for other damage, an answer by whether it was magic
        damaged = If(DAMAGED, 0x00, 0x00)
        hit = (
            choice("mark")
            + [If(self.HIT_BY_ELEMENT, 0xff, 0x00), damaged, Target(self.SELF), Spell(forcefield), EndIf()]
            + [If(self.HIT_BY_COMMAND, self.MAGIC, self.X_MAGIC), damaged] + choice("magic") + choice("magic+") + [EndIf()]
            + [If(self.HIT_BY_COMMAND, self.LORE, self.SUMMON), damaged] + choice("magic") + choice("magic+") + [EndIf()]
            + [damaged] + choice("blow")
        )

        # its opener, as it appears: targeting+ (nobody is marked yet)
        opener = [ai_instr.Arithmetic(self.MARKED_ONE, 0), ai_instr.Arithmetic(self.HEALS_FROM, 0)] + choice("mark") + [EndIf()]
        instructions[:] = (instructions[:first_turn] + opener + turns
                           + [instructions[main_end]] + death + hit + instructions[-1:])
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

        # targeting+: targeting, which shows who and does no more. who is marked is the choice's (own_targets)
        targeting = self.new_attack_mod(data, name_id[self.TARGETING], name_id[self.TARGETING_SOURCE], self.TARGETING_NAME)
        put(targeting, self.TARGETS_BYTE, self.ONE_TARGET)
        put(targeting, self.EFFECT_BYTE, self.NO_EFFECT)

        # faultline: magnitude8 (earth, and not for those who float: its special effect) on one,
        # whatever their magic defense
        faultline = self.new_attack_mod(data, name_id[self.FAULTLINE], name_id[self.FAULTLINE_SOURCE], self.FAULTLINE_NAME)
        put(faultline, self.TARGETS_BYTE, self.ONE_TARGET)
        change(faultline, self.FLAGS1_BYTE, on = self.NO_DEFENSE | self.NO_SPLIT)
        put(faultline, self.MP_BYTE, 0)
        put(faultline, self.POWER_BYTE, self.FAULTLINE_POWER)

        # ianuki: half the hp its targets have, as demi takes it (not from those protected from
        # death), not dodged. raid's looks
        ianuki = self.new_attack_mod(data, name_id[self.IANUKI], name_id[self.IANUKI_SOURCE], self.IANUKI_NAME,
                                     animation_source = name_id[self.IANUKI_LOOKS])
        put(ianuki, self.TARGETS_BYTE, self.SOME_TARGETS)
        put(ianuki, self.FLAGS1_BYTE, self.NO_SPLIT | self.NOT_IF_DEATH_PROTECTED)
        put(ianuki, self.FLAGS3_BYTE, self.FRACTION | self.NOT_DODGED)
        put(ianuki, self.MP_BYTE, 0)
        put(ianuki, self.POWER_BYTE, self.IANUKI_SIXTEENTHS)
        put(ianuki, self.HIT_RATE_BYTE, 0)

        # bloodlust: berserk, not dodged, with its own looks (revenger's). on whom is the choice's
        bloodlust = self.new_attack_mod(data, name_id[self.BLOODLUST], name_id[self.BLOODLUST_SOURCE], self.BLOODLUST_NAME,
                                        animation_source = name_id[self.BLOODLUST])
        put(bloodlust, self.TARGETS_BYTE, self.SOME_TARGETS)
        change(bloodlust, self.FLAGS3_BYTE, on = self.NOT_DODGED)
        put(bloodlust, self.MP_BYTE, 0)
        put(bloodlust, self.HIT_RATE_BYTE, 0)

    def battle_mod(self):
        pixels, _ = self.enemy_sprite(self.source)
        pixels = [[self.GIVEN_UP.get(color, color) for color in row] for row in pixels]
        for row in pixels[:self.BLADE_ROWS]:
            row[:self.BLADE_COLUMNS] = [self.BLADE_COLORS.get(color, color) for color in row[:self.BLADE_COLUMNS]]
        self.giant_sprite_mod(self.source, palette = self.PALETTE, pixels = pixels)
        self.damaged_condition_mod()
        self.choices_mod(self.choices, own_targets = self.targets(), paired = self.paired)
        self.attacks_mod()

    def targets(self):
        # the targets of its own, for its choices: code that leaves them in $b8, or the carry
        # set for no action (8 bit a, x and y, in bank f0)
        variables = 0x3eb0
        marked, heals_from, flags, total = (variables + variable for variable in (self.MARKED_ONE, self.HEALS_FROM, self.FLAGS, self.SUM))
        statuses, masks, row, present, targets = 0x3ee4, 0x3018, 0x3aa1, 0x3a74, 0xb8
        GONE, BACK = 0xc2, 0x20                 # dead, stone or a zombie; the back row
        random_index, RANDOM_NUMBERS = 0xbe, 0xc0fd00
        some = 0xee                             # scratch byte of the script reader
        LAST = (self.CHARACTERS - 1) * 2

        def routine(src, name):
            return Write(Bank.F0, src + [asm.RTS()], f"kijin: {name}").start_address & 0xffff

        # those of the party who are there and not gone: their bits, in a and in "some"
        there = routine([
            asm.STZ(some, asm.DIR),
            asm.LDX(LAST, asm.IMM8),
            "CHARACTER",
            asm.LDA(statuses, asm.ABS_X),
            asm.AND(GONE, asm.IMM8),
            asm.BNE("NEXT"),
            asm.LDA(masks, asm.ABS_X),
            asm.BIT(present, asm.ABS),
            asm.BEQ("NEXT"),
            asm.TSB(some, asm.DIR),
            "NEXT",
            asm.DEX(),
            asm.DEX(),
            asm.BPL("CHARACTER"),
            asm.LDA(some, asm.DIR),
        ], "who is there")

        # one of them: its bit in a, which one in x. carry set: there is nobody
        one = routine([
            asm.JSR(there, asm.ABS),
            asm.BNE("ANOTHER"),
            asm.SEC(),
            asm.RTS(),
            "ANOTHER",
            asm.INC(random_index, asm.DIR),
            asm.LDX(random_index, asm.DIR),
            asm.LDA(RANDOM_NUMBERS, asm.LNG_X),
            asm.AND(self.CHARACTERS - 1, asm.IMM8),
            asm.ASL(),
            asm.TAX(),
            asm.LDA(masks, asm.ABS_X),
            asm.BIT(some, asm.DIR),
            asm.BEQ("ANOTHER"),
            asm.CLC(),
        ], "one of the party")

        # the marked one in x (the variable is one more than that: none is nobody). carry set: nobody
        which = routine([
            asm.LDA(marked, asm.ABS),
            asm.BEQ("NOBODY"),
            asm.DEC(),
            asm.BIT(0xff ^ LAST, asm.IMM8),
            asm.BNE("NOBODY"),
            asm.TAX(),
            asm.CLC(),
            asm.RTS(),
            "NOBODY",
            asm.SEC(),
        ], "the marked one")

        # the marked one, if there and not gone: its bit in a, x. carry set: not
        alive = routine([
            asm.JSR(which, asm.ABS),
            asm.BCS("NOT"),
            asm.LDA(statuses, asm.ABS_X),
            asm.AND(GONE, asm.IMM8),
            asm.BNE("NOT"),
            asm.LDA(masks, asm.ABS_X),
            asm.BIT(present, asm.ABS),
            asm.BEQ("NOT"),
            asm.CLC(),
            asm.RTS(),
            "NOT",
            asm.SEC(),
        ], "the marked one, if alive")

        return {
            # the marked one (or any one, when that one is gone and not yet replaced)
            self.MARKED : [
                asm.JSR(alive, asm.ABS),
                asm.BCC("MARKED_IS"),
                asm.JSR(one, asm.ABS),
                asm.BCS("MARKED_END"),
                "MARKED_IS",
                asm.STA(targets, asm.DIR),
                asm.STZ(targets + 1, asm.DIR),
                asm.CLC(),
                "MARKED_END",
            ],
            # a new one to mark, when nobody is or that one is gone (then it gains their hp as
            # targeting+ is shown). no action while the marked one lives
            self.MARK : [
                asm.JSR(which, asm.ABS),
                asm.BCS("MARK_ONE"),
                asm.LDA(statuses, asm.ABS_X),
                asm.AND(GONE, asm.IMM8),
                asm.BNE("MARK_GONE"),
                asm.SEC(),
                asm.BRA("MARK_END"),
                "MARK_GONE",
                asm.LDA(marked, asm.ABS),
                asm.STA(heals_from, asm.ABS),
                "MARK_ONE",
                asm.STZ(marked, asm.ABS),
                asm.JSR(one, asm.ABS),
                asm.BCS("MARK_END"),
                asm.STA(targets, asm.DIR),
                asm.STZ(targets + 1, asm.DIR),
                asm.TXA(),
                asm.INC(),
                asm.STA(marked, asm.ABS),
                asm.CLC(),
                "MARK_END",
            ],
            # all but the marked one (ianuki: what they lose is added up from none)
            self.UNMARKED : [
                asm.STZ(total, asm.ABS),
                asm.STZ(total + 1, asm.ABS),
                asm.LDA(1 << self.SUM_WAITS, asm.IMM8),
                asm.TSB(flags, asm.ABS),
                asm.JSR(there, asm.ABS),
                asm.JSR(which, asm.ABS),
                asm.BCS("UNMARKED_ALL"),
                asm.LDA(masks, asm.ABS_X),
                asm.TRB(some, asm.DIR),
                "UNMARKED_ALL",
                asm.LDA(some, asm.DIR),
                asm.SEC(),
                asm.BEQ("UNMARKED_END"),
                asm.STA(targets, asm.DIR),
                asm.STZ(targets + 1, asm.DIR),
                asm.CLC(),
                "UNMARKED_END",
            ],
            # those in the back row
            self.BACK_ROW : [
                asm.JSR(there, asm.ABS),
                asm.LDX(LAST, asm.IMM8),
                "BACK_CHARACTER",
                asm.LDA(row, asm.ABS_X),
                asm.AND(BACK, asm.IMM8),
                asm.BNE("BACK_NEXT"),
                asm.LDA(masks, asm.ABS_X),
                asm.TRB(some, asm.DIR),
                "BACK_NEXT",
                asm.DEX(),
                asm.DEX(),
                asm.BPL("BACK_CHARACTER"),
                asm.LDA(some, asm.DIR),
                asm.SEC(),
                asm.BEQ("BACK_END"),
                asm.STA(targets, asm.DIR),
                asm.STZ(targets + 1, asm.DIR),
                asm.CLC(),
                "BACK_END",
            ],
        }

    def attacks_mod(self):
        # what its own attacks do beyond their data, where a strike's damage is applied (C2/62EF,
        # for every entity that has some: a word each, 0xffff for none), before it is, when the
        # strike is its own (it is the first monster of its battle):
        #   targeting+  it gains the most hp of the one who was marked and is gone
        #   ianuki      what the party loses is added up
        #   shock wave  after ianuki: the marked one loses that sum
        #   faultline   who it damages is put in the front row
        # x = the attacker. 16 bit a, 8 bit x and y
        from data.spell_names import name_id
        APPLY_START, APPLY_END = 0x262f1, 0x262f4           # stz $f0 / stz $f2
        assert Read(APPLY_START, APPLY_END) == [0x64, 0xf0, 0x64, 0xf2]
        damage_taken, healed, NONE = 0x33d0, 0x33e4, 0xffff
        monster = 8                             # the first monster, among the battle's ten
        variables = 0x3eb0
        marked, heals_from, flags, total = (variables + variable for variable in (self.MARKED_ONE, self.HEALS_FROM, self.FLAGS, self.SUM))
        statuses, row, most_hp, attack = 0x3ee4, 0x3aa1, 0x3c1c, 0xb6
        GONE, BACK = 0xc2, 0x20
        LAST = (self.CHARACTERS - 1) * 2

        src = [
            Read(APPLY_START, APPLY_END),
            asm.CPX(monster, asm.IMM8),
            asm.BNE("DONE"),
            asm.A8(),
            asm.LDA(attack, asm.DIR),
            asm.CMP(name_id[self.TARGETING], asm.IMM8),
            asm.BEQ("TARGETING"),
            asm.CMP(name_id[self.IANUKI], asm.IMM8),
            asm.BEQ("IANUKI"),
            asm.CMP(name_id[self.IANUKI_SECOND], asm.IMM8),
            asm.BEQ("SECOND"),
            asm.CMP(name_id[self.FAULTLINE], asm.IMM8),
            asm.BEQ("FAULTLINE"),
            "OURS",
            asm.A16(),
            asm.LDX(monster, asm.IMM8),
            "DONE",
            asm.RTL(),

            "TARGETING",
            asm.LDA(heals_from, asm.ABS),
            asm.BEQ("OURS"),
            asm.STZ(heals_from, asm.ABS),
            asm.DEC(),
            asm.BIT(0xff ^ LAST, asm.IMM8),
            asm.BNE("OURS"),
            asm.TAX(),
            asm.A16(),
            asm.LDA(most_hp, asm.ABS_X),
            asm.STA(healed + monster, asm.ABS),
            asm.BRA("OURS"),

            "IANUKI",
            asm.A16(),
            asm.LDX(LAST, asm.IMM8),
            "LOST",
            asm.LDA(damage_taken, asm.ABS_X),
            asm.CMP(NONE, asm.IMM16),
            asm.BEQ("NOT_LOST"),
            asm.CLC(),
            asm.ADC(total, asm.ABS),
            asm.STA(total, asm.ABS),
            "NOT_LOST",
            asm.DEX(),
            asm.DEX(),
            asm.BPL("LOST"),
            asm.LDA(total, asm.ABS),
            asm.CMP(self.MOST + 1, asm.IMM16),
            asm.BLT("OURS"),
            asm.LDA(self.MOST, asm.IMM16),
            asm.STA(total, asm.ABS),
            asm.BRA("OURS"),

            "SECOND",
            asm.LDA(1 << self.SUM_WAITS, asm.IMM8),
            asm.TRB(flags, asm.ABS),
            asm.BEQ("OURS_TOO"),
            asm.LDA(marked, asm.ABS),
            asm.BEQ("OURS_TOO"),
            asm.DEC(),
            asm.BIT(0xff ^ LAST, asm.IMM8),
            asm.BNE("OURS_TOO"),
            asm.TAX(),
            asm.LDA(statuses, asm.ABS_X),
            asm.AND(GONE, asm.IMM8),
            asm.BNE("OURS_TOO"),
            asm.A16(),
            asm.LDA(total, asm.ABS),
            asm.STA(damage_taken, asm.ABS_X),
            asm.BRA("OURS_TOO"),

            "FAULTLINE",
            asm.LDX(LAST, asm.IMM8),
            "SHAKEN",
            asm.A16(),
            asm.LDA(damage_taken, asm.ABS_X),
            asm.CMP(NONE, asm.IMM16),
            asm.A8(),                           # (keeps the zero flag)
            asm.BEQ("NOT_SHAKEN"),
            asm.LDA(row, asm.ABS_X),
            asm.AND(0xff ^ BACK, asm.IMM8),
            asm.STA(row, asm.ABS_X),
            "NOT_SHAKEN",
            asm.DEX(),
            asm.DEX(),
            asm.BPL("SHAKEN"),
            "OURS_TOO",
            asm.A16(),
            asm.LDX(monster, asm.IMM8),
            asm.RTL(),
        ]
        hook = Write(Bank.F0, src, "kijin: its own attacks, when their damage is applied")
        Reserve(APPLY_START, APPLY_END, "kijin: damage is applied", asm.NOP()).write(
            asm.JSL(hook.start_address_snes))
