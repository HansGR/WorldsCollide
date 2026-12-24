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
    SPEED, BATTLE_POWER, MAGIC_DEFENSE = 1.2, 1.1, 0.8      # of final kefka's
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
    ROWS_ANIMATION = 0x19b                  # r.polarity's first layer: its targets step to their rows
    RED = (31, 6, 8)                        # the hue of bloodlust and of ianuki's second part
    IANUKI_SIXTEENTHS = 8                   # of the hp its targets have
    MOST = 9999
    THROWN = ["Dirk", "Ashura", "Imperial", "Murasame", "Ragnarok"]
    # a monster's throw at its level is a kill whatever the weapon (9999, or what is left of
    # more than a damage can be): its throws do the part of 9999 that the weapon's battle power
    # is of the strongest's (255, ragnarok's)
    THROWN_POWERS = {"Dirk" : 26, "Ashura" : 57, "Imperial" : 82, "Murasame" : 110, "Ragnarok" : 255}

    # attack data
    TARGETS_BYTE, ELEMENT_BYTE, FLAGS1_BYTE, FLAGS2_BYTE, FLAGS3_BYTE = 0, 1, 2, 3, 4
    MP_BYTE, POWER_BYTE, FLAGS4_BYTE, HIT_RATE_BYTE, EFFECT_BYTE, STATUS_BYTE = 5, 6, 7, 8, 9, 10
    ONE_TARGET, SOME_TARGETS = 0x43, 0x63   # shock wave's, shrapnel's (the script says who)
    NO_DEFENSE, NO_SPLIT, NOT_IF_DEATH_PROTECTED = 0x20, 0x40, 0x02     # of flags 1
    NOT_DODGED, FRACTION = 0x20, 0x80       # of flags 3
    NO_EFFECT, FAULTLINE_EFFECT = 0xff, 0x45        # (0x45: a special effect that does nothing in the game)

    # script
    HIT_BY_COMMAND, HIT_BY_SPELL, HIT_BY_ELEMENT, BIT_SET, BIT_CLEAR = 0x01, 0x02, 0x04, 0x14, 0x15      # conditions
    MAGIC, X_MAGIC, LORE, SUMMON = 0x02, 0x17, 0x0c, 0x19       # commands
    THROW = 0x08
    SELF, ALL_CHARACTERS = 0x36, 0x43       # targets
    # (a target named in a turn is the target of what follows in that turn as well, until
    # another is: targeting+ comes before everything, so whatever is not on the marked one
    # names its target. the game's own aim for the attack; who hit it last)
    AS_AIMED, ATTACKER = 0x47, 0x45
    MARKED, MARK, UNMARKED, BACK_ROW = 0xf0, 0xf1, 0xf2, 0xf3   # targets of its own (choices_mod)
    SET_BIT = 0x01
    # the battle's script variables (2 and 3 are the damaged condition's; 4 and up are kept from
    # battle to battle, so it starts by setting its own), and FLAGS's bits
    FLAGS, PICK, MARKED_ONE, HEALS_FROM, SUM = 0, 1, 4, 5, 6    # (the sum is two bytes)
    LAST_TURNS, SUM_WAITS, BEGUN = 0, 1, 2
    HEALED = 0x80                           # of MARKED_ONE: it has gained that one's hp already (they died of a blow)
    LIFE3 = 0x04                            # of the fourth status byte
    CHARACTERS = 4

    def enemies_mod(self, enemies):
        from data.item_names import name_id as item_id

        self.source = enemies.get_enemy(self.SOURCE)
        kijin = self.enemy(enemies)
        kijin.name = self.NAME
        kijin.hp = self.HP
        kijin.speed = min(round(kijin.speed * self.SPEED), 255)
        kijin.vigor = min(round(kijin.vigor * self.BATTLE_POWER), 255)    # (a monster's "vigor" is the power of its battle)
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

        # its choices (choices_mod: an attack value for each list). in the design, "a, then b /
        # c / d, then e" is three choices: (a, then b), c, and (d, then e). a list named with a +
        # gives what follows the pick of the list before it
        choices = {
            "mark"      : [(targeting, self.MARK)],
            "first"     : [faultline, haste, battle],
            "first+"    : [nothing, battle, battle],
            "second"    : [battle, shrapnel_all, shrapnel],
            "second+"   : [battle, battle, battle],
            "third"     : [(bloodlust, self.BACK_ROW)] * 3,
            "third+"    : [nothing, thrown("Ashura"), battle],
            "bloodlust" : [(bloodlust, self.BACK_ROW)],
            "ianuki"    : [ianuki],
            "ianuki+"   : [shock],
            "fifth"     : [shrapnel_all, faultline, ianuki, hyperdrive, nothing],
            "fifth+"    : [battle, nothing, shock, nothing, nothing],
            "sixth"     : [thrown(item) for item in self.THROWN],
            "seventh"   : [(name_id["Flare Star"], self.AS_AIMED), ianuki],
            "seventh+"  : [nothing, shock],
            "haste"     : [haste],
            "ninth"     : [battle, hyperdrive, thrown(self.THROWN[-1])],
            "ninth+"    : [battle, nothing, nothing],
            "stop"      : [marked(name_id["Stop"])],
            "blaster"   : [marked(name_id["Blaster"])],
            # damaged by magic with no element, and by anything else
            "magic"     : [nothing] * 3 + [shrapnel_all, shrapnel, shrapnel_all],
            "magic+"    : [nothing] * 5 + [shrapnel],
            "blow"      : [(name_id["R.Polarity"], self.ATTACKER), battle, shrapnel,
                           (name_id["Cold Dust"], self.ATTACKER), (name_id["Bserk"], self.ATTACKER), battle, battle, battle]
                          + [nothing] * 3,
        }
        names = list(choices)
        self.choices = list(choices.values())
        self.paired = (self.PICK, [index for index, name in enumerate(names) if name.endswith("+")])
        for name in names:
            if name.endswith("+"):
                assert len(choices[name]) == len(choices[name[:-1]])
        def choice(name):
            return [Spell(self.choice_value(names.index(name)))]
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
        as_aimed = Target(self.AS_AIMED)
        self.followed = [grand_train, ultima]           # (in its last turns: ianuki at once after them)
        turns = (
            # ten turns, once
            [If(self.BIT_CLEAR, self.FLAGS, self.LAST_TURNS)]
            + turn("first") + [EndTurn()]
            + turn("second") + [EndTurn()]
            + turn("third") + [EndTurn()]
            + turn("ianuki") + [EndTurn()]
            + turn("fifth") + [EndTurn()]
            + turn("sixth") + [EndTurn()]
            + turn("seventh") + [EndTurn()]
            + turn("haste") + choice("bloodlust") + [EndTurn()]
            + turn("ninth") + [EndTurn()]
            + turn("stop") + choice("blaster") + [Bits(self.SET_BIT, self.FLAGS, self.LAST_TURNS), EndIf()]
            # and three, for good
            # (grandtrain and ultima can kill the marked one, and a turn's attacks are all aimed
            # as the turn starts: ianuki is a turn of its own, which it has at once (attacks_mod))
            + choice("mark") + [as_aimed, Spell(grand_train), EndTurn()]
            + turn("ianuki") + [EndTurn()]
            + choice("mark") + [as_aimed, Spell(ultima), EndTurn()]
            + turn("ianuki") + [EndTurn()]
            + choice("mark") + [as_aimed, Spell(fallen_one), Spell(meteor)]
        )

        # hit: forcefield for damage of an element; for other damage, an answer by whether it was magic
        damaged = If(DAMAGED, 0x00, 0x00)
        hit = (
            choice("mark")
            # slow or slow 2 cast on it: faultline on the caster, and no other answer. (the
            # command first: the last spell it was hit with stays through hits that are not spells)
            + [If(self.HIT_BY_COMMAND, self.MAGIC, self.X_MAGIC), If(self.HIT_BY_SPELL, name_id["Slow"], name_id["Slow 2"]),
               Target(self.ATTACKER), Spell(name_id[self.FAULTLINE]), EndIf()]
            + [If(self.HIT_BY_ELEMENT, 0xff, 0x00), damaged, Target(self.SELF), Spell(forcefield), EndIf()]
            + [If(self.HIT_BY_COMMAND, self.MAGIC, self.X_MAGIC), damaged] + choice("magic") + choice("magic+") + [EndIf()]
            + [If(self.HIT_BY_COMMAND, self.LORE, self.SUMMON), damaged] + choice("magic") + choice("magic+") + [EndIf()]
            + [damaged] + choice("blow")
        )

        # its opener, as it appears: targeting+ (nobody is marked yet: the choice's own code
        # starts its variables, as it is read. a script's arithmetic is carried out in its
        # turn, after the choice was read: it would unmark the one just marked)
        opener = choice("mark") + [EndIf()]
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
        put(faultline, self.EFFECT_BYTE, self.FAULTLINE_EFFECT)    # (faultline_mod: magnitude8's own and the row)
        # and the target is seen to step to the row it is in: the part of r.polarity's animation
        # that moves its targets to their rows (the only animation script with those commands),
        # as the layer of the animation that magnitude8 does not use
        ANIMATIONS, ANIMATION_SIZE, THIRD_LAYER, NO_LAYER = 0x107fb2, 14, 4, [0xff, 0xff]
        animation = ANIMATIONS + name_id[self.FAULTLINE] * ANIMATION_SIZE
        assert data.rom.get_bytes(animation + THIRD_LAYER, 2) == NO_LAYER
        data.rom.set_bytes(animation + THIRD_LAYER, list(self.ROWS_ANIMATION.to_bytes(2, "little")))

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
        # it is red (here, once its animation is in place: the attacks' data is written after
        # battle_mod). its palettes, and what its animation script does to the background: the
        # script is revenger's alone (asserted), a run of the background's colors going one way
        # and back (b6: 0x80 red, 0x40 green, 0x20 blue, 0x10 less). red in their place: green
        # and blue out, and back in
        self.attack_colors_mod(name_id[self.BLOODLUST], self.tint(*self.RED))
        ANIMATIONS, ANIMATION_SIZE, SCRIPT_POINTERS, SCRIPTS = 0x107fb2, 14, 0x11ead8, 0x100000
        rom = data.rom
        layer = int.from_bytes(rom.get_bytes(ANIMATIONS + name_id[self.BLOODLUST] * ANIMATION_SIZE, 2), "little") & 0x7fff
        for attack in range(256):
            if attack != name_id[self.BLOODLUST]:
                layers = rom.get_bytes(ANIMATIONS + attack * ANIMATION_SIZE, 6)
                assert layer not in [int.from_bytes(layers[index : index + 2], "little") & 0x7fff for index in (0, 2, 4)]
        script = SCRIPTS + int.from_bytes(rom.get_bytes(SCRIPT_POINTERS + layer * 2, 2), "little")
        COLORS = [(11, 0x81), (17, 0x41), (23, 0x91), (29, 0x21), (35, 0x51), (41, 0x81), (43, 0x31), (49, 0x91)]   # (where, what)
        LESS_GREEN_AND_BLUE, BACK = 0x61, 0x71
        for index, (offset, old) in enumerate(COLORS):
            assert rom.get_bytes(script + offset - 1, 2) == [0xb6, old]
            rom.set_bytes(script + offset, [BACK if index % 2 else LESS_GREEN_AND_BLUE])

    def battle_mod(self):
        pixels, _ = self.enemy_sprite(self.source)
        pixels = [[self.GIVEN_UP.get(color, color) for color in row] for row in pixels]
        for row in pixels[:self.BLADE_ROWS]:
            row[:self.BLADE_COLUMNS] = [self.BLADE_COLORS.get(color, color) for color in row[:self.BLADE_COLUMNS]]
        self.giant_sprite_mod(self.source, palette = self.PALETTE, pixels = pixels)
        self.damaged_condition_mod()
        self.choices_mod(self.choices, own_targets = self.targets(), paired = self.paired)
        self.attacks_mod()
        self.faultline_mod()
        self.faultline_rows_mod()
        self.ianuki_name_mod()
        # ianuki's second part is red (bloodlust: data_mod)
        from data.spell_names import name_id
        self.battle_attack_colors_mod(name_id[self.IANUKI_SECOND], self.tint(*self.RED))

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
                asm.LDA(1 << self.BEGUN, asm.IMM8),
                asm.TSB(flags, asm.ABS),
                asm.BNE("MARK_BEGUN"),
                asm.STZ(marked, asm.ABS),               # (kept from battle to battle)
                asm.STZ(heals_from, asm.ABS),
                "MARK_BEGUN",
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

    def thrown_damage(self):
        return {item : round(self.MOST * item_power / max(self.THROWN_POWERS.values())) for item, item_power in self.THROWN_POWERS.items()}

    def attacks_mod(self):
        # what its battle adds where a strike's damage is applied (C2/62EF, for every entity that
        # has some: a word each, 0xffff for none), before it is. when the strike is its own (it
        # is the first monster of its battle):
        #   targeting+  it gains the most hp of the one who was marked and is gone (when it has not yet)
        #   ianuki      what the party loses is added up
        #   shock wave  after ianuki: the marked one loses that sum
        #   a throw     the weapon's damage (thrown_damage), whatever the game worked out
        #   grandtrain and ultima, in its last turns: its next turn (ianuki) is at once
        # and at every strike, whoever's: when the marked one is about to die of it (the damage
        # is their hp or more, and they have no life 3), it gains their most hp, shown on it
        # with the blow. (one who dies otherwise, or is stone or a zombie: as targeting+ is cast)
        # x = the attacker. 16 bit a, 8 bit x and y
        from data.spell_names import name_id
        from data.item_names import name_id as item_id
        APPLY_START, APPLY_END = 0x262f1, 0x262f4           # stz $f0 / stz $f2
        assert Read(APPLY_START, APPLY_END) == [0x64, 0xf0, 0x64, 0xf2]
        damage_taken, healed, NONE = 0x33d0, 0x33e4, 0xffff
        monster = 8                             # the first monster, among the battle's ten
        variables = 0x3eb0
        marked, heals_from, flags, total = (variables + variable for variable in (self.MARKED_ONE, self.HEALS_FROM, self.FLAGS, self.SUM))
        enemy_ids, statuses, statuses4, hp, most_hp, wait = 0x33a8, 0x3ee4, 0x3ef9, 0x3bf4, 0x3c1c, 0x3218
        command, attack, attack_flags2 = 0xb5, 0xb6, 0x11a3
        GONE = 0xc2
        part = 0xf0                             # scratch (the game's own is about to use it from zero)
        random_index, RANDOM_NUMBERS = 0xbe, 0xc0fd00
        LAST = (self.CHARACTERS - 1) * 2

        # a throw: the weapon's damage, less up to 63, on whoever it hit (the strongest's is
        # the most a blow does, as it is). 8 bit a; x and y are lost
        throw = Write(Bank.F0, [
            asm.LDA(attack, asm.DIR),
        ] + [instruction for item, thrown_damage in self.thrown_damage().items()
             for instruction in (asm.CMP(item_id[item], asm.IMM8), asm.BNE(f"NOT_{item}"),
                                 asm.A16(), asm.LDA(thrown_damage, asm.IMM16), asm.BRA("WEAPON"), f"NOT_{item}")] + [
            asm.RTS(),
            "WEAPON",
            asm.STA(part, asm.DIR),
            asm.LDY(LAST, asm.IMM8),
            "THROWN_AT",
            asm.LDA(damage_taken, asm.ABS_Y),
            asm.CMP(NONE, asm.IMM16),
            asm.BEQ("NOT_THROWN_AT"),
            asm.LDA(part, asm.DIR),
            asm.CMP(self.MOST, asm.IMM16),
            asm.BGE("THROWN_DAMAGE"),
            asm.A8(),
            asm.INC(random_index, asm.DIR),
            asm.LDX(random_index, asm.DIR),
            asm.LDA(RANDOM_NUMBERS, asm.LNG_X),
            asm.A16(),
            asm.AND(0x003f, asm.IMM16),
            asm.EOR(0xffff, asm.IMM16),
            asm.SEC(),
            asm.ADC(part, asm.DIR),             # (the damage less the number)
            "THROWN_DAMAGE",
            asm.STA(damage_taken, asm.ABS_Y),
            "NOT_THROWN_AT",
            asm.DEY(),
            asm.DEY(),
            asm.BPL("THROWN_AT"),
            asm.STZ(part, asm.DIR),
            asm.A8(),
            asm.RTS(),
        ], "kijin: a throw's damage").start_address & 0xffff

        src = [
            Read(APPLY_START, APPLY_END),
            asm.LDA(enemy_ids + monster, asm.ABS),
            asm.CMP(self.enemy_id, asm.IMM16),
            asm.BEQ("ITS_BATTLE"),
            asm.RTL(),
            "ITS_BATTLE",
            asm.PHX(),
            asm.PHY(),
            asm.A8(),
            asm.CPX(monster, asm.IMM8),
            asm.BNE("ANY_NEAR"),
            asm.LDA(command, asm.DIR),
            asm.CMP(self.THROW, asm.IMM8),
            asm.BEQ("THROWN"),
            asm.LDA(attack, asm.DIR),
            asm.CMP(name_id[self.TARGETING], asm.IMM8),
            asm.BEQ("TARGETING"),
            asm.CMP(name_id[self.IANUKI], asm.IMM8),
            asm.BEQ("IANUKI"),
            asm.CMP(name_id[self.IANUKI_SECOND], asm.IMM8),
            asm.BEQ("SECOND"),
        ] + [instruction for followed in self.followed
             for instruction in (asm.CMP(followed, asm.IMM8), asm.BEQ("FOLLOWED"))] + [
            "ANY_NEAR",
            asm.BRA("ANY_FAR"),
            "THROWN",
            asm.JSR(throw, asm.ABS),
            asm.BRA("ANY_FAR"),

            # its next turn is at once (its wait is over as this turn ends)
            "FOLLOWED",
            asm.LDA(flags, asm.ABS),
            asm.AND(1 << self.LAST_TURNS, asm.IMM8),
            asm.BEQ("ANY_FAR"),
            asm.LDA(0xff, asm.IMM8),
            asm.STA(wait + monster, asm.ABS),
            asm.STA(wait + monster + 1, asm.ABS),
            asm.BRA("ANY_FAR"),

            "TARGETING",
            asm.LDA(heals_from, asm.ABS),
            asm.BEQ("ANY_FAR"),
            asm.STZ(heals_from, asm.ABS),
            asm.DEC(),
            asm.BIT(0xff ^ LAST, asm.IMM8),
            asm.BNE("ANY_FAR"),
            asm.TAX(),
            asm.A16(),
            asm.LDA(most_hp, asm.ABS_X),
            asm.STA(healed + monster, asm.ABS),
            asm.A8(),
            "ANY_FAR",
            asm.BRA("ANY_FAR2"),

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
            asm.BLT("SUMMED"),
            asm.LDA(self.MOST, asm.IMM16),
            asm.STA(total, asm.ABS),
            "SUMMED",
            asm.A8(),
            "ANY_FAR2",
            asm.BRA("ANY"),

            "SECOND",
            asm.LDA(1 << self.SUM_WAITS, asm.IMM8),
            asm.TRB(flags, asm.ABS),
            asm.BEQ("ANY"),
            asm.LDA(marked, asm.ABS),
            asm.BEQ("ANY"),
            asm.DEC(),
            asm.BIT(0xff ^ LAST, asm.IMM8),
            asm.BNE("ANY"),
            asm.TAX(),
            asm.LDA(statuses, asm.ABS_X),
            asm.AND(GONE, asm.IMM8),
            asm.BNE("ANY"),
            asm.A16(),
            asm.LDA(total, asm.ABS),
            asm.STA(damage_taken, asm.ABS_X),
            asm.A8(),
            asm.BRA("ANY"),

            # any strike: is the marked one about to die of it?
            "ANY",
            asm.LDA(attack_flags2, asm.ABS),
            asm.BMI("END"),                     # (the damage is to mp)
            asm.LDA(marked, asm.ABS),
            asm.BEQ("END"),
            asm.BMI("END"),                     # (it has gained their hp)
            asm.DEC(),
            asm.BIT(0xff ^ LAST, asm.IMM8),
            asm.BNE("END"),
            asm.TAX(),
            asm.LDA(statuses, asm.ABS_X),
            asm.AND(GONE, asm.IMM8),
            asm.BNE("END"),
            asm.LDA(statuses4, asm.ABS_X),
            asm.AND(self.LIFE3, asm.IMM8),
            asm.BNE("END"),
            asm.A16(),
            asm.LDA(healed, asm.ABS_X),
            asm.CMP(NONE, asm.IMM16),
            asm.BNE("END"),                     # (healed in the same strike: as targeting+ is cast, if they die)
            asm.LDA(damage_taken, asm.ABS_X),
            asm.CMP(NONE, asm.IMM16),
            asm.BEQ("END"),
            asm.CMP(hp, asm.ABS_X),
            asm.BLT("END"),
            asm.LDA(healed + monster, asm.ABS),
            asm.CMP(NONE, asm.IMM16),
            asm.BNE("MORE"),
            asm.LDA(0x0000, asm.IMM16),
            "MORE",
            asm.CLC(),
            asm.ADC(most_hp, asm.ABS_X),
            asm.STA(healed + monster, asm.ABS),
            asm.A8(),
            asm.LDA(self.HEALED, asm.IMM8),
            asm.TSB(marked, asm.ABS),
            "END",
            asm.A16(),
            asm.PLY(),
            asm.PLX(),
            asm.RTL(),
        ]
        hook = Write(Bank.F0, src, "kijin: what its battle adds as damage is applied")
        Reserve(APPLY_START, APPLY_END, "kijin: damage is applied", asm.NOP()).write(
            asm.JSL(hook.start_address_snes))

    def faultline_mod(self):
        # faultline's special effect, for each target: not for one who floats (magnitude8's own
        # effect, which jumps to the game's "it misses"), and the target is in the front row.
        # in the effect, as r.polarity changes rows (before the attack is shown: the battle then
        # shows them where they are. a row changed as the damage is applied is not shown)
        # y = the target. 8 bit a, x and y. in bank c2: it jumps there
        TARGET_EFFECTS, NOTHING, MISSES = 0x23dcd, 0x388c, 0x3b1b
        MAGNITUDE8_EFFECT = 0x3b6b              # lda $3ef9,y / bmi (misses) / rts
        assert Read(0x20000 + MAGNITUDE8_EFFECT, 0x20000 + MAGNITUDE8_EFFECT + 5) == [0xb9, 0xf9, 0x3e, 0x30, 0xab, 0x60]
        statuses4, row, BACK = 0x3ef9, 0x3aa1, 0x20

        pointer = TARGET_EFFECTS + self.FAULTLINE_EFFECT * 2
        assert Read(pointer, pointer + 1) == list(NOTHING.to_bytes(2, "little")), "the effect is in use"
        space = Write(Bank.C2, [
            asm.LDA(statuses4, asm.ABS_Y),
            asm.BPL("STANDS"),
            asm.JMP(MISSES, asm.ABS),
            "STANDS",
            asm.LDA(row, asm.ABS_Y),
            asm.AND(0xff ^ BACK, asm.IMM8),
            asm.STA(row, asm.ABS_Y),
            asm.RTS(),
        ], "kijin: faultline")
        Reserve(pointer, pointer + 1, "kijin: faultline effect pointer").write(
            list((space.start_address & 0xffff).to_bytes(2, "little")))

    def ianuki_name_mod(self):
        # ianuki's second part is the game's shock wave: it is shown under ianuki's name. where
        # an attack's name is its own number (C2/3687, for the name shown at the top), its
        # shock wave after ianuki has ianuki's
        # y = the attacker. 8 bit a
        from data.spell_names import name_id
        NAME_START, NAME_END = 0x23687, 0x23689         # lda $b6 / rts
        assert Read(NAME_START, NAME_END) == [0xa5, 0xb6, 0x60]
        attack, enemy_ids, monster, attack_flags3 = 0xb6, 0x33a8, 8, 0x11a4
        flags = 0x3eb0 + self.FLAGS

        name = Write(Bank.F0, [
            asm.LDA(attack, asm.DIR),
            asm.CMP(name_id[self.IANUKI_SECOND], asm.IMM8),
            asm.BNE("ITS_OWN"),
            asm.CPY(monster, asm.IMM8),
            asm.BNE("ITS_OWN"),
            asm.LDA(enemy_ids + monster, asm.ABS),
            asm.CMP(self.enemy_id & 0xff, asm.IMM8),
            asm.BNE("AS_IT_IS"),
            asm.LDA(enemy_ids + monster + 1, asm.ABS),
            asm.CMP(self.enemy_id >> 8, asm.IMM8),
            asm.BNE("AS_IT_IS"),
            asm.LDA(flags, asm.ABS),
            asm.AND(1 << self.SUM_WAITS, asm.IMM8),
            asm.BEQ("AS_IT_IS"),
            asm.LDA(self.NOT_DODGED, asm.IMM8),         # (and it is not dodged: the attack's data, as loaded for this strike)
            asm.TSB(attack_flags3, asm.ABS),
            asm.LDA(name_id[self.IANUKI], asm.IMM8),
            asm.RTL(),
            "AS_IT_IS",
            asm.LDA(attack, asm.DIR),
            "ITS_OWN",
            asm.RTL(),
        ], "kijin: ianuki's name for its second part")
        space = Write(Bank.C2, [
            asm.JSL(name.start_address_snes),
            asm.RTS(),
        ], "kijin: ianuki's name, call")
        Reserve(NAME_START, NAME_END, "kijin: an attack's name").write(
            asm.JMP(space.start_address, asm.ABS))

    def faultline_rows_mod(self):
        # faultline's animation has r.polarity's layer, in which the targets step to the other
        # row: the battle's graphics keep each character's row themselves ($2ec5, 32 bytes a
        # character: 1 is the back row), and the two animation commands of that layer (80 53: a
        # step; 80 54: the row kept is the other one) change it whatever the battle's data
        # says. for faultline, in its battle, they do nothing when the row shown is already
        # the row the target is in ($3aa1): it steps forward only from the back row.
        # (the battle carries out an action and shows it before the next: the data is as
        # faultline left it while its animation is shown)
        # where each command takes its target (C1/CDC4, C1/CDDF): negative is "not a character",
        # and the command then does nothing
        # 8 bit a, 16 bit x and y. returns a = the target, x = the animation
        from data.spell_names import name_id
        animation, target, shown_attack, first_enemy = 0x7af6, 0x6a39, 0x626a, 0x33b0
        row, row_shown, BACK, BACK_SHOWN = 0x3aa1, 0x2ec5, 0x20, 0x01

        rows = Write(Bank.F0, [
            asm.LDX(animation, asm.ABS),
            asm.LDA(shown_attack, asm.ABS),
            asm.CMP(name_id[self.FAULTLINE], asm.IMM8),
            asm.BNE("AS_IT_IS"),
            asm.LDA(first_enemy, asm.ABS),
            asm.CMP(self.enemy_id & 0xff, asm.IMM8),
            asm.BNE("AS_IT_IS"),
            asm.LDA(first_enemy + 1, asm.ABS),
            asm.CMP(self.enemy_id >> 8, asm.IMM8),
            asm.BNE("AS_IT_IS"),
            asm.LDA(target, asm.ABS_X),
            asm.BMI("AS_IT_IS"),
            asm.PHY(),
            asm.A16(),
            asm.AND(0x0003, asm.IMM16),
            asm.ASL(),
            asm.TAX(),                          # the character, in the battle's data
            asm.ASL(), asm.ASL(), asm.ASL(), asm.ASL(),
            asm.TAY(),                          # and in the graphics'
            asm.A8(),
            asm.LDA(row, asm.ABS_X),
            asm.AND(BACK, asm.IMM8),
            asm.BEQ("IN_FRONT"),
            asm.LDA(row_shown, asm.ABS_Y),
            asm.AND(BACK_SHOWN, asm.IMM8),
            asm.BNE("AS_SHOWN"),
            asm.BRA("TO_STEP"),
            "IN_FRONT",
            asm.LDA(row_shown, asm.ABS_Y),
            asm.AND(BACK_SHOWN, asm.IMM8),
            asm.BEQ("AS_SHOWN"),
            "TO_STEP",
            asm.PLY(),
            asm.LDX(animation, asm.ABS),
            "AS_IT_IS",
            asm.LDA(target, asm.ABS_X),
            asm.RTL(),
            "AS_SHOWN",
            asm.PLY(),
            asm.LDX(animation, asm.ABS),
            asm.LDA(0x80, asm.IMM8),            # (nobody: the command does nothing)
            asm.RTL(),
        ], "kijin: faultline's row step, only from the back row")
        for start in (0x1cdc4, 0x1cddf):
            assert Read(start, start + 5) == [0xae, animation & 0xff, animation >> 8, 0xbd, target & 0xff, target >> 8]
            Reserve(start, start + 5, "kijin: an animation's row command", asm.NOP()).write(
                asm.JSL(rows.start_address_snes))

