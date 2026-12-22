from memory.space import Bank, Reserve, Write, Read
import instruction.asm as asm

from final_boss.final_boss import FinalBoss, HELPER_ENEMY, SECOND_HELPER_ENEMY, HELPERS, ABILITY_DATA_START

class CtrlAltDel(FinalBoss):
    # ctrl, alt and delete, of the extended catalog (asked for by name: never the random final
    # boss). a design from the community: three veterans, each in colors of its own, with a
    # script of its own. one that dies while another lives comes back at once (regenerate), with
    # the hp the living have on average: they are beaten when all three die of the same action.
    # ctrl is the final boss's enemy (the final death is its), alt and delete are its helpers
    #
    #   Goner       Regenerate: life 2's looks. the one that died is back
    #   Revenger    OverClock: haste2's looks, on the others. their waits to act are over
    #   Confusion   Desync: sand storm's looks. what each of the party was about to do is dropped, and their waits start over
    #   HyperDrive  Execute: l.5 doom's looks. 9999 to each of the party with an eighth of their hp or less
    NAME = "CTRL"
    HINT_NAME, HINT_PRONOUN = "CTRL/ALT/DEL", "them"
    HELPER_NAMES = ["ALT", "DELETE"]
    HELPER_ENEMIES = [HELPER_ENEMY, SECOND_HELPER_ENEMY]
    SKETCH = "Revenger"                     # overclock
    CHOICE_AVOID = ("Harvester", "Surge", "Whump", "Shock")   # attacks of theirs among the values of choices
    HELPER_SKETCHES = ["Slow 2", "Ultima"]
    # hp, and their stats as final kefka's times these: magic power, battle power, speed, defense, magic defense
    HP = [42000, 31000, 22000]
    # (not 65535: the control menu adds 1 to a monster's mp to see what it can pay for, C2/373B,
    # and with 65535 that is none: nothing of what ctrl has when controlled could be chosen)
    MP = 2 ** 16 - 2
    STATS = [(0.8, 0.7, 0.5, 1.0, 0.8), (1.0, 0.6, 0.5, 1.0, 1.0), (0.9, 0.8, 0.6, 1.2, 1.0)]
    ICE, BOLT, PEARL = 0x02, 0x04, 0x20     # elements
    HALF = [ICE, BOLT, PEARL]
    STEALS = ["Ice Shld", "Thunder Shld", "Flame Shld"]
    # statuses (and ctrl can be controlled). slow and haste go together: one immune to either
    # is made immune to both as the battle starts (C2/26BA)
    VULNERABLE = [["clear", "slow", "haste"], ["muddle", "stop", "clear"], ["death", "slow", "haste"]]
    CONTROLLED = [["Battle", "Revenger", "Haste2", "Big Guard"], ["Confusion", "Battle", "Battle", "Slow 2"], ["Battle"] * 4]
    DELETE_SPECIAL = "Sleep"                # delete's special attack is this enemy's ("calmness")

    SOURCE = "Veteran"                      # their sprite, each in a palette below
    # (from the pictures that came with the design: the game's sprite recoloured, twice the size)
    PALETTES = [
        [(0, 0, 0), (1, 2, 3), (25, 27, 27), (17, 21, 23), (12, 15, 18), (8, 11, 14), (6, 8, 11), (4, 6, 8),
         (17, 21, 19), (12, 15, 18), (6, 8, 11), (11, 27, 25), (4, 17, 18), (23, 18, 8), (12, 8, 4), (2, 4, 5)],
        [(0, 0, 0), (2, 3, 3), (27, 27, 15), (27, 26, 22), (23, 22, 18), (18, 18, 14), (12, 13, 10), (7, 9, 7),
         (27, 26, 19), (23, 21, 16), (12, 13, 10), (27, 27, 14), (10, 17, 6), (22, 9, 4), (9, 3, 3), (3, 5, 5)],
        [(0, 0, 0), (2, 1, 2), (28, 22, 5), (24, 17, 12), (19, 12, 5), (14, 8, 7), (10, 5, 6), (6, 4, 4),
         (24, 21, 19), (18, 16, 15), (9, 8, 9), (31, 27, 13), (28, 9, 3), (11, 3, 4), (11, 3, 4), (4, 2, 3)],
    ]
    # the monsters of the formation share 16x16 tiles of graphics: 8x6 each
    TILES, HELPER_TILES = (8, 6), (8, 6)
    HELPER_RECTANGLES = [(0, 8), (6, 4)]    # (row, column) of the tiles
    # on the screen (not as in the tiles: no helper lives when the final death crumbles them):
    # delete at the top in the middle, ctrl under it on the left, alt on the right
    POSITION = (1, 9)                       # (x, y), in steps of 8 pixels
    HELPER_POSITIONS = [(9, 9), (5, 3)]

    REGENERATE, REGENERATE_NAME, REGENERATE_LOOKS = "Goner", "Regenerate", "Life 2"
    OVERCLOCK, OVERCLOCK_NAME, OVERCLOCK_LOOKS = "Revenger", "OverClock", "Haste2"
    DESYNC, DESYNC_NAME, DESYNC_LOOKS = "Confusion", "Desync", "Sand Storm"
    EXECUTE, EXECUTE_NAME, EXECUTE_LOOKS, EXECUTE_SOURCE = "HyperDrive", "Execute", "L.5 Doom", "Shrapnel"
    NO_DAMAGE_SOURCE = "Targeting"          # an attack that shows who and does no more
    EXECUTE_DAMAGE, EXECUTE_HP_SHIFT = 9999, 3      # to those with their most hp / 8, or less

    # attack data
    TARGETS_BYTE, ELEMENT_BYTE, FLAGS1_BYTE, FLAGS2_BYTE, FLAGS3_BYTE = 0, 1, 2, 3, 4
    MP_BYTE, POWER_BYTE, FLAGS4_BYTE, HIT_RATE_BYTE, EFFECT_BYTE, STATUS_BYTE = 5, 6, 7, 8, 9, 10
    ONE_TARGET, SOME_TARGETS = 0x43, 0x63   # shock wave's, shrapnel's (the script says who)
    OWN_SIDE = 0x2e                         # big guard's: all of the side of the one who uses it
    NO_DEFENSE, NO_SPLIT = 0x20, 0x40       # of flags 1
    NOT_DODGED = 0x20                       # of flags 3
    NO_EFFECT = 0xff
    SWEEP_EFFECT = 0x45                     # desync's special effect (grampaluma's sweep_wait_mod: one that does nothing in the game)

    # script
    DEAD, HP_BELOW, HIT, BIT_SET = 0x12, 0x06, 0x05, 0x14      # conditions
    SELF, OTHER_MONSTERS, ONE_MONSTER, ALL_CHARACTERS, ONE_CHARACTER = 0x36, 0x37, 0x3a, 0x43, 0x44      # targets
    ITSELF_BACK = 0xf0                      # a target of their own (choices_mod)
    CLEAR_BIT = 0x02
    BACK_ANIMATION, WITH_ALL_HP = 1, 0x00   # of the script's command that changes who is in the battle
    HALF_HP = 50                            # percent
    COMING_BACK = 1                         # a script variable of the battle: a bit for each that is coming back
    MONSTERS = [8, 10, 12]                  # the battle's entities

    def enemies_mod(self, enemies):
        import copy
        from data.item_names import name_id as item_id

        self.source = enemies.get_enemy(self.SOURCE)
        ctrl = self.enemy(enemies)
        helpers = [self.helper_enemy_mod(enemies, self.enemy_id, name, enemy)
                   for name, enemy in zip(self.HELPER_NAMES, self.HELPER_ENEMIES)]
        ctrl.name = self.NAME
        final = copy.deepcopy(ctrl.status_immunities)
        special = enemies.enemies[enemies.get_enemy(self.DELETE_SPECIAL)]
        for index, monster in enumerate([ctrl] + helpers):
            magic, battle_power, speed, defense, magic_defense = self.STATS[index]
            monster.hp, monster.mp = self.HP[index], self.MP
            monster.magic = max(1, min(round(monster.magic * magic), 255))
            monster.vigor = max(1, min(round(monster.vigor * battle_power), 255))   # (a monster's "vigor" is the power of its battle)
            monster.speed = max(1, min(round(monster.speed * speed), 255))
            monster.defense = max(1, min(round(monster.defense * defense), 255))
            monster.magic_defense = max(1, min(round(monster.magic_defense * magic_defense), 255))
            monster.absorb_elements = monster.immune_elements = monster.weak_elements = 0
            monster.steal_rare = monster.steal_common = item_id[self.STEALS[index]]
            monster.status_immunities = copy.deepcopy(final)
            for status in self.VULNERABLE[index]:
                setattr(monster.status_immunities, status, 0)
            monster.no_control = int(index != 0)
        delete = helpers[1]
        delete.special_name = special.special_name
        delete.special_effect, delete.special_no_damage, delete.special_no_dodge = (
            special.special_effect, special.special_no_damage, special.special_no_dodge)

        # alt and delete are in the battle from its start
        self.helpers_mod(enemies, HELPER_ENEMY, self.HELPER_POSITIONS, self.POSITION)
        formation = enemies.formations.formations[0x202]
        formation.enemy_ids[2] = SECOND_HELPER_ENEMY
        formation.enemy_slots |= HELPERS

    def sketch_mod(self, sketches):
        from data.spell_names import name_id
        super().sketch_mod(sketches)
        for enemy, sketched in zip(self.HELPER_ENEMIES, self.HELPER_SKETCHES):
            sketches.sketches[enemy].rare = sketches.sketches[enemy].common = name_id[sketched]

    def scripts_mod(self, scripts):
        # (their battle programs are written out in final_boss/README.md: keep it up to date with this)
        import data.enemy_script_commands as ai_instr
        from data.spell_names import name_id
        If, Spell = ai_instr.If, ai_instr.Spell
        EndTurn, EndIf, Bits = ai_instr.EndTurn, ai_instr.EndIf, ai_instr.Bits

        def attacks(*names):
            return [name_id[name] for name in names]
        regenerate, nothing, battle = attacks(self.REGENERATE, "Nothing", "Battle")
        overclock = (name_id[self.OVERCLOCK], self.OTHER_MONSTERS)    # (shown on those it hurries)
        desync = (name_id[self.DESYNC], self.ALL_CHARACTERS)
        execute = (name_id[self.EXECUTE], self.ALL_CHARACTERS)
        def ally(name):                         # on one of the three, itself too
            return (name_id[name], self.ONE_MONSTER)
        def opponent(name):
            return (name_id[name], self.ONE_CHARACTER)

        turns = [
            # ctrl
            [[battle, ally("Haste"), ally("Safe"), ally("Shell")],
             [battle, overclock, ally("Cure 2"), opponent("Raid")],
             [battle, ally("Harvester"), ally("Safe"), ally("Vanish")],
             [battle, overclock, ally("Haste"), ally("Shell")],
             [battle, ally("Cure 3"), ally("Shell"), ally("Vanish")],
             [battle, ally("TekBarrier"), ally("Big Guard"), ally("Life 3")],
             [battle] + attacks("R.Polarity") + [overclock, ally("Harvester")]],
            # alt
            [[opponent("Slow"), opponent("Rflect")],
             attacks("Virite", "Muddle"),
             [desync] + attacks("Net"),
             attacks("Slow 2", "L.3 Muddle"),
             attacks("Schiller") + [desync],
             attacks("Rippler", "Mute"),
             [desync] + attacks("Love Token"),
             attacks("Megazerk", "Demi")],
            # delete
            [attacks("S. Cross", "WaveCannon", "Shock", "Battle"),
             attacks("Meteor", "Quasar", "Quartr", "Battle"),
             [execute] + attacks("Quake", "Whump", "Battle"),
             attacks("Flare Star", "S. Cross", "Fire 3", "Battle"),
             [execute] + attacks("Cyclonic", "Exploder", "Battle"),
             attacks("Special", "Shock Wave", "Fire Ball", "Battle"),
             attacks("Demi", "Surge", "Roulette", "Battle")],
        ]
        # hit, with more than half their hp and with half or less
        answers = [
            ([nothing] * 3 + [battle], [nothing] * 4 + [battle, overclock]),
            ([nothing] * 3 + [battle], [nothing] * 4 + [battle, desync]),
            ([nothing] * 2 + [battle], [nothing] * 2 + [execute, battle]),
        ]

        self.choices = [[(regenerate, self.ITSELF_BACK)]]
        def choice(entries):
            self.choices.append(entries)
            return Spell(self.choice_value(len(self.choices) - 1))
        back = Spell(self.choice_value(0))

        script = scripts.get_script(self.ENEMY)
        instructions = script.instructions
        first_turn = instructions.index(EndIf())        # its first turn, as it appears (the entrance, and that it was made)
        main_end = instructions.index(ai_instr.EndMainLoop())
        death_end = instructions.index(EndIf(), main_end)       # what it does when it is hit starts with its death
        death = instructions[main_end + 1 : death_end + 1]
        assert len(death) == 4 and isinstance(death[1], ai_instr.Animate)
        entrance, end_main, end = instructions[:first_turn + 1], instructions[main_end], instructions[-1]
        assert isinstance(end, ai_instr.EndScript)

        for index in range(len(self.MONSTERS)):
            main = []
            for turn in turns[index]:
                main += [choice(turn), EndTurn()]
            main = main[:-1]                    # (the last turn ends with the list)
            more, less = answers[index]
            hit = [
                # it has died: back at once, when another of them lives (a bit says so as the
                # choice is read, which is no action). it is brought back with all its hp, and
                # its regenerate then gives it the hp it is to have (attacks_mod)
                If(self.DEAD, 0x00, 0x00), back, If(self.BIT_SET, self.COMING_BACK, index),
                Bits(self.CLEAR_BIT, self.COMING_BACK, index),
                ai_instr.ChangeEnemies(self.BACK_ANIMATION, self.WITH_ALL_HP, 1 << index),
                ai_instr.SetTarget(self.SELF), Spell(regenerate), EndIf(),
            ] + (death if index == 0 else [If(self.DEAD, 0x00, 0x00), EndIf()]) + [
                If(self.HP_BELOW, self.SELF, self.HALF_HP), If(self.HIT, 0x00, 0x00), choice(less), EndIf(),
                If(self.HIT, 0x00, 0x00), choice(more),
            ]
            if index == 0:
                instructions[:] = entrance + main + [end_main] + hit + [end]
                # (what it does when all three have died is whole: the final death's animation, and the end of the battle)
                assert instructions.count(death[1]) == 1
            else:
                scripts.scripts[self.HELPER_ENEMIES[index - 1]].instructions = main + [end_main] + hit + [end]

    def data_mod(self, data):
        from data.spell_names import name_id

        def put(attack, byte, *values):
            data.rom.set_bytes(attack + byte, list(values))

        # regenerate, overclock: no more than their looks and name (attacks_mod does them).
        # regenerate on the one who casts it; overclock on all of its side, which is the party
        # for one who sketched it (a sketched attack is aimed by its data) or controls ctrl
        for attack, name, looks, targets in (
                (self.REGENERATE, self.REGENERATE_NAME, self.REGENERATE_LOOKS, self.ONE_TARGET),
                (self.OVERCLOCK, self.OVERCLOCK_NAME, self.OVERCLOCK_LOOKS, self.OWN_SIDE)):
            address = self.new_attack_mod(data, name_id[attack], name_id[self.NO_DAMAGE_SOURCE], name,
                                          animation_source = name_id[looks])
            put(address, self.TARGETS_BYTE, targets)
            put(address, self.MP_BYTE, 0)
            put(address, self.EFFECT_BYTE, self.NO_EFFECT)

        # desync: the same, on the party, with a special effect for each of them (grampaluma's sweep)
        desync = self.new_attack_mod(data, name_id[self.DESYNC], name_id[self.NO_DAMAGE_SOURCE], self.DESYNC_NAME,
                                     animation_source = name_id[self.DESYNC_LOOKS])
        put(desync, self.TARGETS_BYTE, self.SOME_TARGETS)
        put(desync, self.MP_BYTE, 0)
        put(desync, self.EFFECT_BYTE, self.SWEEP_EFFECT)
        # it is black and white (here, once its animation is in place)
        self.attack_colors_mod(name_id[self.DESYNC], self.tint(31, 31, 31))

        # execute: an attack that damages the party, not dodged: how much, and whom, are attacks_mod's
        execute = self.new_attack_mod(data, name_id[self.EXECUTE], name_id[self.EXECUTE_SOURCE], self.EXECUTE_NAME,
                                      animation_source = name_id[self.EXECUTE_LOOKS])
        put(execute, self.TARGETS_BYTE, self.SOME_TARGETS)
        put(execute, self.FLAGS1_BYTE, self.NO_DEFENSE | self.NO_SPLIT)
        put(execute, self.FLAGS3_BYTE, self.NOT_DODGED)
        put(execute, self.MP_BYTE, 0)
        put(execute, self.HIT_RATE_BYTE, 0)

        # controlled (and muddled), they have these. in both of the tables: the game's own, which
        # it reads for one that is muddled (and for one that is controlled, without -scia), and
        # the copy that -scia has it read for one that is controlled (data/controls.py)
        from data.controls import Controls
        for enemy, controlled in zip([self.enemy_id] + self.HELPER_ENEMIES, self.CONTROLLED):
            attacks = [name_id[name] for name in controlled]
            data.controls.controls[enemy].attack_data_array = attacks
            data.rom.set_bytes(Controls.ATTACKS_DATA_START + enemy * Controls.ATTACKS_DATA_SIZE, attacks)

    def battle_mod(self):
        from final_boss.grampaluma import Grampaluma

        for enemy, palette in zip(self.HELPER_ENEMIES, self.PALETTES[1:]):
            self.helper_palette_mod(self.source, palette, enemy)
        self.giant_sprite_mod(self.source, scale = (1, 1), palette = self.PALETTES[0])
        self.helpers_layout_mod(self.TILES, self.HELPER_TILES, len(self.HELPER_ENEMIES), self.HELPER_RECTANGLES,
                                death_without_helpers = True)
        self.half_damage_mod(self.HALF[0], others = dict(zip(self.HELPER_ENEMIES, self.HALF[1:])))
        self.choices_mod(self.choices, own_targets = self.targets(), enemies = self.HELPER_ENEMIES)
        Grampaluma.sweep_wait_mod(self)
        self.attacks_mod()

    def targets(self):
        # the target of their own, for their choices: code that leaves it in $b8, or the carry
        # set for no action (8 bit a, x and y, in bank f0. y = the monster whose script it is)
        statuses, masks, present, targets = 0x3ee4, 0x3018, 0x3a74, 0xb8
        coming_back = 0x3eb0 + self.COMING_BACK
        living = 0xee                           # scratch byte of the script reader

        return {
            # itself, to come back: when another of the three lives. its bit says that it comes back
            # no action: only whether it comes back, which is when another of the three lives
            # (it is dead itself: the living are the others). its bit says so
            self.ITSELF_BACK : [
                asm.STZ(living, asm.DIR),
                asm.LDX(self.MONSTERS[-1], asm.IMM8),
                "OTHER",
                asm.LDA(statuses, asm.ABS_X),
                asm.BMI("NEXT"),                # (dead)
                asm.LDA(masks + 1, asm.ABS_X),
                asm.BIT(present + 1, asm.ABS),
                asm.BEQ("NEXT"),
                asm.INC(living, asm.DIR),
                "NEXT",
                asm.DEX(),
                asm.DEX(),
                asm.CPX(self.MONSTERS[0], asm.IMM8),
                asm.BGE("OTHER"),
                asm.LDA(living, asm.DIR),
                asm.BEQ("BACK_END"),
                asm.LDA(masks + 1, asm.ABS_Y),
                asm.TSB(coming_back, asm.ABS),
                "BACK_END",
                asm.SEC(),
            ],
        }

    def attacks_mod(self):
        # what their own attacks do, where a strike's damage is applied (C2/62EF, for every
        # entity that has some: a word each, 0xffff for none), before it is, in their battle:
        #   regenerate  the one who casts it (it is back, with all its hp) has the hp of the
        #               others who live, on average, when that is less
        #   overclock   the waits to act of the other two are over
        #   execute     9999 to each of the party with an eighth of their most hp or less, none to the others
        # x = the attacker. 16 bit a, 8 bit x and y
        from data.spell_names import name_id
        APPLY_START, APPLY_END = 0x262f1, 0x262f4           # stz $f0 / stz $f2
        assert Read(APPLY_START, APPLY_END) == [0x64, 0xf0, 0x64, 0xf2]
        damage_taken, NONE = 0x33d0, 0xffff
        enemy_ids, statuses, masks, present = 0x33a8, 0x3ee4, 0x3018, 0x3a74
        hp, most_hp, wait, attack = 0x3bf4, 0x3c1c, 0x3218, 0xb6
        FIRST, LAST = self.MONSTERS[0], self.MONSTERS[-1]
        LAST_CHARACTER = 6
        itself, amount = 0xf0, 0xf2             # scratch (the game's own is about to use them from zero)

        src = [
            Read(APPLY_START, APPLY_END),
            asm.LDA(enemy_ids + FIRST, asm.ABS),
            asm.CMP(self.enemy_id, asm.IMM16),
            asm.BNE("DONE"),
            asm.PHY(),
            asm.A8(),
            asm.STX(itself, asm.DIR),
            asm.LDA(attack, asm.DIR),
            asm.CPX(FIRST, asm.IMM8),
            asm.BGE("THEIRS"),
            # one of the party, who sketched it: overclock is the party's then
            asm.CMP(name_id[self.OVERCLOCK], asm.IMM8),
            asm.BNE("OURS"),
            asm.LDY(LAST_CHARACTER, asm.IMM8),
            "OTHER_CHARACTER",
            asm.CPY(itself, asm.DIR),
            asm.BEQ("NOT_OTHER_CHARACTER"),
            asm.LDA(masks, asm.ABS_Y),
            asm.BIT(present, asm.ABS),
            asm.BEQ("NOT_OTHER_CHARACTER"),     # (not there, or dead)
            asm.LDA(wait + 1, asm.ABS_Y),
            asm.BEQ("NOT_OTHER_CHARACTER"),     # (over already)
            asm.LDA(0xff, asm.IMM8),
            asm.STA(wait, asm.ABS_Y),
            asm.STA(wait + 1, asm.ABS_Y),
            "NOT_OTHER_CHARACTER",
            asm.DEY(),
            asm.DEY(),
            asm.BPL("OTHER_CHARACTER"),
            asm.BRA("OURS"),
            "THEIRS",
            asm.CMP(name_id[self.REGENERATE], asm.IMM8),
            asm.BEQ("REGENERATE"),
            asm.CMP(name_id[self.OVERCLOCK], asm.IMM8),
            asm.BEQ("OVERCLOCK"),
            asm.CMP(name_id[self.EXECUTE], asm.IMM8),
            asm.BEQ("EXECUTE"),
            "OURS",
            asm.A16(),
            asm.STZ(itself, asm.DIR),
            asm.STZ(amount, asm.DIR),
            asm.PLY(),
            "DONE",
            asm.RTL(),

            "REGENERATE",
            asm.A16(),
            asm.LDY(LAST, asm.IMM8),
            "LIVING",
            asm.CPY(itself, asm.DIR),
            asm.BEQ("NOT_LIVING"),
            asm.LDA(statuses, asm.ABS_Y),
            asm.BIT(0x0080, asm.IMM16),
            asm.BNE("NOT_LIVING"),              # (dead)
            asm.LDA(masks, asm.ABS_Y),
            asm.BIT(present, asm.ABS),
            asm.BEQ("NOT_LIVING"),
            asm.LDA(amount, asm.DIR),
            asm.BEQ("FIRST_LIVING"),
            asm.LSR(),                          # (half each: together they can be more than a word holds)
            asm.STA(amount, asm.DIR),
            asm.LDA(hp, asm.ABS_Y),
            asm.LSR(),
            asm.CLC(),
            asm.ADC(amount, asm.DIR),
            asm.BRA("HAVE"),
            "FIRST_LIVING",
            asm.LDA(hp, asm.ABS_Y),
            "HAVE",
            asm.STA(amount, asm.DIR),
            "NOT_LIVING",
            asm.DEY(),
            asm.DEY(),
            asm.CPY(FIRST, asm.IMM8),
            asm.BGE("LIVING"),
            asm.LDA(amount, asm.DIR),
            asm.BEQ("REGENERATED"),             # (nobody else lives)
            asm.CMP(most_hp, asm.ABS_X),
            asm.BGE("REGENERATED"),
            asm.STA(hp, asm.ABS_X),
            "REGENERATED",
            asm.A8(),
            asm.BRA("OURS"),

            "OVERCLOCK",
            asm.LDY(LAST, asm.IMM8),
            "OTHER",
            asm.CPY(itself, asm.DIR),
            asm.BEQ("NOT_OTHER"),
            asm.LDA(wait + 1, asm.ABS_Y),
            asm.BEQ("NOT_OTHER"),               # (over already)
            asm.LDA(0xff, asm.IMM8),
            asm.STA(wait, asm.ABS_Y),
            asm.STA(wait + 1, asm.ABS_Y),
            "NOT_OTHER",
            asm.DEY(),
            asm.DEY(),
            asm.CPY(FIRST, asm.IMM8),
            asm.BGE("OTHER"),
            asm.BRA("OURS_TOO"),

            "EXECUTE",
            asm.A16(),
            asm.LDY(LAST_CHARACTER, asm.IMM8),
            "CHARACTER",
            asm.LDA(masks, asm.ABS_Y),
            asm.BIT(present, asm.ABS),
            asm.BEQ("NOT_THERE"),
            asm.LDA(most_hp, asm.ABS_Y),
        ] + [asm.LSR()] * self.EXECUTE_HP_SHIFT + [
            asm.CMP(hp, asm.ABS_Y),
            asm.LDA(NONE, asm.IMM16),
            asm.BLT("SPARED"),
            asm.LDA(self.EXECUTE_DAMAGE, asm.IMM16),
            "SPARED",
            asm.STA(damage_taken, asm.ABS_Y),
            "NOT_THERE",
            asm.DEY(),
            asm.DEY(),
            asm.BPL("CHARACTER"),
            asm.A8(),
            "OURS_TOO",
            asm.A16(),
            asm.STZ(itself, asm.DIR),
            asm.STZ(amount, asm.DIR),
            asm.PLY(),
            asm.RTL(),
        ]
        hook = Write(Bank.F0, src, "ctrl/alt/del: their own attacks, when their damage is applied")
        Reserve(APPLY_START, APPLY_END, "ctrl/alt/del: damage is applied", asm.NOP()).write(
            asm.JSL(hook.start_address_snes))
