import graphics.lantern_glow as lantern_glow
import graphics.king_pug as king_pug_sprite

from memory.space import Bank, Reserve, Write, Read
import instruction.asm as asm

from final_boss.final_boss import FinalBoss, DAMAGED, ABILITY_DATA_START

class KingPug(FinalBoss):
    # pug (the green one), giant and crowned: big, and he hits hard. he walks up to the party as
    # the pugs do: a step with each turn, and after the steps of his hp (6, 4 or 3) a cleaver for
    # 9999 and he is back where he started. grudge ray comes once, when his hp is first at 53%
    # or below, after a turn of charging up. his turns have stop, a lullaby (sleep on the whole
    # party), life mine (step mine by the target's experience) and, twice in each list, the
    # spell that gives his weakness away.
    # his elements are polar ward's, which he casts as he appears: weak to fire, ice, poison or
    # pearl, he absorbs the other of its pair and takes half damage from the rest. he casts it
    # again when he is damaged by his weakness or by magic with no element.
    # his hard mode (-fbhm) is the fight as it was first: grudge ray as his first turn, the
    # game's wallchange whenever an element damages him, his weakness given away 1 turn in 6 at
    # the most, more train
    NAME = "King Pug"
    SKETCH = "HyperDrive"              # sketched: cleaver
    SPEED, VIGOR = 1.15, 1.2                # of final kefka's
    HP = 2 ** 16 - 1                        # the most an enemy can have

    PUG = "Pug"

    # his sprite (graphics/king_pug.py: pug as a later release of the game drew him, 96x97 pixels,
    # with a crown drawn at that size) as it is. where he is in his mold, in pixels: lower, to be
    # clear of the boxes at the top, and such that the glass of his lantern is under the glow's
    # (which is in the middle of its picture, and is placed in steps of 16 pixels)
    SCALE = (1, 1)
    LOWER, RIGHT = 27, 11
    GLOW_MOVE = (2, 1)                      # the glow: 32 pixels left and 16 down from the laughing head's place

    SPECIAL_NAME = "Stab"                # was havoc wing
    ABILITY_NAMES = {
        "Goner"         : "Grudge Ray",
        "Revenger"      : "Lullaby",
        "HyperDrive"    : "Cleaver",
    }
    GONER_TEXT = "......<wait 60 frames><end>"
    LULLABY_HIT_RATE = 90                   # the sleep spell's is 111
    LIFE_MINE = "Confusion"                 # an attack no script, sketch, control or rage uses
    LIFE_MINE_DIVISOR = 85                  # 3/4 of what 64 does (64 took more than a level 40 character's hp)
    POLAR_WARD, POLAR_WARD_NAME = "Clear", "Polar Ward"      # the other attack nothing uses: wallchange's looks, his own elements
    LIFE_MINE_EFFECT = 0x46                 # a special effect nothing has (grudge ray's stop is 0x45)
    STOP_BYTE, STOP = 2, 0x10               # the third status byte
    GRUDGE_RAY_EFFECT = 0x45                # a special effect nothing has
    GRUDGE_RAY_STOPS, GRUDGE_RAY_STOPS_HARD = 1, 2      # the most it stops (and in his hard mode)
    SLOW = 0x04                             # the third status byte

    # master pug's spells for his weakness: fire, ice, bolt, poison, wind, pearl, earth, water
    # (aero for bolt, where master pug has w wind, which is not of the wind element). every list
    # of his turns has it for sure, twice: it is how he gives his weakness away
    WEAKNESS_SPELLS = ["Ice 3", "Fire 3", "Aero", "Pearl", "Bolt 3", "Bio", "CleanSweep", "Quake"]
    NO_WEAKNESS_ATTACK = "Battle"           # before his first wallchange

    WATER, ANY_ELEMENT = 0x80, 0xff         # elements
    SELF, ALL_CHARACTERS, ATTACKER = 0x36, 0x43, 0x47       # targets (the attacker: who hit him last)
    POWER_BYTE = 6                          # in an attack's data

    # his walk (scripts_mod). the cleaver is where hyperdrive was (only the final boss has it, and he
    # does not): 9999 on one of the party, whatever the defenses
    CLEAVER, CLEAVER_NAME, CLEAVER_DAMAGE = "HyperDrive", "Cleaver", 9999
    CLEAVER_EFFECT = 0x47                      # a special effect nothing has
    CLEAVER_SOURCE = "Tentacle"                # a blow that can not be dodged
    ONE_TARGET, NO_DEFENSE_NO_SPLIT = 0x41, 0x60        # an attack's targets, and of its flags 1
    FLAGS1_BYTE, EFFECT_BYTE = 2, 9
    STEPS = 1                               # a variable of his script: the steps he has taken
    STEPS_FIRST_PHASE, STEPS_SECOND_PHASE, STEPS_LAST_PHASE = 6, 4, 3
    DEFAULT = 0x47                          # target: the attack's own
    HIM = 0x01                              # the formation's first monster
    STEP_FORWARD, LAUGHING_HEAD = 0x04, 0x0a            # animations a script can ask for (the pugs' step: 8 pixels)
    STEP, WALK_BACK = 0x10, 0x11            # and two of his own (walk_mod): the game has 0x00 to 0x0d
    STEP_PIXELS = 8
    AT_LEAST, BIT_CLEAR = 0x0d, 0x15        # script conditions: a variable is at least, a bit of one is clear
    SET_BIT, CLEAR_BIT = 0x01, 0x02
    # a variable of his script and its bits: he is charging up (final kefka's own, which what he
    # does when he is hit asks about), and grudge ray is done
    FLAGS, CHARGING, GRUDGE_DONE = 0, 0, 1

    def enemies_mod(self, enemies):
        self.pug = enemies.get_enemy(self.PUG)
        king_pug = self.enemy(enemies)
        king_pug.name = self.NAME
        king_pug.special_name = self.SPECIAL_NAME
        king_pug.speed = round(king_pug.speed * self.SPEED)
        king_pug.vigor = min(round(king_pug.vigor * self.VIGOR), 2 ** 8 - 1)
        king_pug.hp = self.HP
        king_pug.absorb_elements |= self.WATER          # as the pugs do
        king_pug.status_effects.dance = 0               # final kefka floats for good ("dance" in a monster's data): he does not, so that earth can hit him

    def scripts_mod(self, scripts):
        # (his battle program is written out in final_boss/README.md: keep it up to date with this)
        import data.enemy_script_commands as ai_instr
        from data.spell_names import name_id
        from data.enemy_script_custom_commands import WEAKNESS

        scripts.enemy_script_custom_commands.command_attacks_mod(
            {}, [name_id[spell] for spell in self.WEAKNESS_SPELLS], name_id[self.NO_WEAKNESS_ATTACK])

        special, train, lullaby, nothing, battle, meteor, stop, slow, grudge_ray = (name_id[name] for name in [
            "Special", "Train", "Revenger", "Nothing", "Battle", "Meteor", "Stop", "Slow 2", "Goner"])
        life_mine, cleaver = name_id[self.LIFE_MINE], name_id[self.CLEAVER]
        # his ward: polar ward (data_mod, wallchange_mod), or the game's wallchange in his hard mode
        ward = name_id["WallChange" if self.hard_mode else self.POLAR_WARD]
        script = scripts.get_script(self.ENEMY)
        instructions = script.instructions

        # as the pugs do, he walks up to the party: a step forward with each turn, and when he has
        # taken the steps of his hp (6, 4 at 53% hp and below, 3 below 13%) his turn is the cleaver,
        # and he is back where he started with no steps taken. the steps are counted in a variable
        # of his script, and the script is read from its start each turn: so he does it as soon as
        # he has as many steps as his hp now asks for, or more (his hp fell while he walked)
        def walk(*turns, target = True):
            # a turn for each: what he does (one attack, or one of three, for each of a turn's
            # entries), then a step forward
            out = []
            for turn in turns:
                for attack in (turn if isinstance(turn, list) else [turn]):
                    out += [ai_instr.SetTarget(self.DEFAULT)] if target else []
                    out += [ai_instr.Spell(attack) if isinstance(attack, int) else ai_instr.RandomAttack(*attack)]
                out += [ai_instr.Animate(self.STEP, self.HIM, 0x00), ai_instr.EndTurn()]
            return out[:-1]

        def cleaver_after(steps):
            # (walk_mod puts him back and counts his steps from none again)
            return [
                ai_instr.If(self.AT_LEAST, self.STEPS, steps),
                ai_instr.SetTarget(self.DEFAULT),
                ai_instr.Spell(cleaver),
                ai_instr.Animate(self.WALK_BACK, self.HIM, 0x00),
                ai_instr.EndIf(),
            ]

        # the three phases, by his hp: final kefka's own conditions (below 13%, then 53% and below)
        first_turn = instructions.index(ai_instr.EndIf())
        end = instructions.index(ai_instr.EndMainLoop())
        phases = [instruction for instruction in instructions[first_turn:end]
                  if isinstance(instruction, ai_instr.If) and instruction != ai_instr.If(self.BIT_CLEAR, 0x00, 0x01)]
        assert len(phases) == 2
        last_phase, second_phase = phases
        message = next(instruction for instruction in instructions[first_turn:end] if isinstance(instruction, ai_instr.Message))

        # grudge ray, once: the first time his hp is at 53% or below. a turn of charging up
        # ("......" as his lantern lights up; while he charges he answers no hit, and does not
        # step), and grudge ray in his next. above the cleaver, which would otherwise come
        # between the two and have him charge up again
        charging, grudge_done = (self.FLAGS, self.CHARGING), (self.FLAGS, self.GRUDGE_DONE)
        grudge = [
            second_phase,
            ai_instr.If(self.BIT_CLEAR, *grudge_done),
            ai_instr.Bits(self.SET_BIT, *charging),
            message,
            ai_instr.Animate(self.LAUGHING_HEAD, self.HIM, 0x00),
            ai_instr.EndTurn(),
            ai_instr.SetTarget(self.DEFAULT),
            ai_instr.Spell(grudge_ray),
            ai_instr.Bits(self.CLEAR_BIT, *charging),
            ai_instr.Bits(self.SET_BIT, *grudge_done),      # (last: the block is read again for its second turn)
            ai_instr.EndIf(),
        ]

        # his turns, by his hp. in his hard mode (-fbhm) they are as they were before he was made
        # easier: the weakness spell in one turn only and 1 time in 3, more train, and grudge
        # ray as his first turn (below)
        if self.hard_mode:
            grudge = []
            last_turns = walk(*[[special, (special, train, stop)]] * self.STEPS_LAST_PHASE)
            second_turns = walk([(special, life_mine, lullaby), (special, battle, battle)],
                                [(train, special, stop), (special, special, battle)],
                                [(special, life_mine, slow), (special, battle, battle)],
                                [(train, special, lullaby), (special, special, battle)])
            first_turns = walk((battle, slow, special),
                               (WEAKNESS, train, special),
                               (battle, stop, special),
                               (life_mine, train, special),
                               (battle, slow, special),
                               (stop, lullaby, special), target = False)
        else:
            last_turns = walk([WEAKNESS, (special, slow, stop)],
                              [special, (special, train, stop)],
                              [WEAKNESS, (special, slow, stop)])
            second_turns = walk([(special, life_mine, lullaby), (special, battle, nothing)],
                                [WEAKNESS, (special, battle, nothing)],
                                [(special, train, slow), (special, battle, nothing)],
                                [WEAKNESS, (special, battle, nothing)])
            first_turns = walk((battle, slow, special),
                               WEAKNESS,
                               (battle, stop, special),
                               (battle, life_mine, special),
                               WEAKNESS,
                               (battle, lullaby, special), target = False)   # (as kefka's own turns there: no room for more)

        instructions[first_turn + 1:end] = (
            grudge
            # the cleaver, when he has the steps of his hp
            + [last_phase] + cleaver_after(self.STEPS_LAST_PHASE)
            + [second_phase] + cleaver_after(self.STEPS_SECOND_PHASE)
            + cleaver_after(self.STEPS_FIRST_PHASE)
            # below 13% hp
            + [last_phase] + last_turns + [ai_instr.EndIf()]
            # at 53% hp and below
            + [second_phase] + second_turns + [ai_instr.EndIf()]
            # above 53% hp
            + first_turns
        )

        if not self.hard_mode:
            # his first turn (where the battle's first turn is known, once, as he appears):
            # wallchange, so that he has a weakness from the start
            script.insert(first_turn, [
                ai_instr.SetTarget(self.SELF),
                ai_instr.Spell(ward),
            ])
        if self.hard_mode:
            # his first turn (where the battle's first turn is known, once, as he appears: before
            # the party has a turn): "......" as his lantern lights up, and grudge ray at once
            script.insert(first_turn, [
                message,
                ai_instr.Animate(self.LAUGHING_HEAD, self.HIM, 0x00),
                ai_instr.SetTarget(self.DEFAULT),
                ai_instr.Spell(grudge_ray),
            ])

        # hit below 49% hp: life mine for hyperdrive (master pug answers with step mine)
        script.replace(ai_instr.RandomAttack(nothing, battle, name_id["HyperDrive"]),
                       ai_instr.RandomAttack(nothing, battle, life_mine))

        # hit below 17% hp: life mine, then one of three, where final kefka has nothing, battle or ultima
        script.replace(ai_instr.RandomAttack(nothing, battle, name_id["Ultima"]),
                       [ai_instr.Spell(life_mine), ai_instr.SetTarget(self.ATTACKER),
                        ai_instr.RandomAttack(nothing, life_mine, lullaby)])

        # hit at any other hp: battle (final kefka does nothing when hit above 49% hp). the last of
        # what he does when he is hit, under the same conditions as kefka's own
        script.insert(len(script.instructions) - 1, [
            ai_instr.EndIf(),
            ai_instr.If(0x15, 0x00, 0x00),              # not while he charges up
            ai_instr.If(0x05, 0x00, 0x00),              # hit
            ai_instr.SetTarget(self.ATTACKER),
            ai_instr.RandomAttack(nothing, name_id["Battle"], name_id["Battle"]),
        ])

        # wallchange, on himself (before what else he does when he is hit, after what he does
        # when he dies): damaged by an attack of the element he is weak to, or by a spell with
        # no element cast as magic (the condition is his own: weakness_hit_condition_mod). in
        # his hard mode, damaged by an attack with any element
        instructions = script.instructions
        counters = instructions.index(ai_instr.EndIf(), instructions.index(ai_instr.EndMainLoop()))
        script.insert(counters + 1, [
            ai_instr.If(DAMAGED, 0x00, 0x00),           # the hit damaged him (tested for every hit)
        ] + ([
            ai_instr.If(0x04, self.ANY_ELEMENT, 0x00),  # and it had an element
        ] if self.hard_mode else [
            ai_instr.If(self.BIT_CLEAR, *charging),     # not while he charges up
        ]) + [
            ai_instr.SetTarget(self.SELF),
            ai_instr.Spell(ward),
            ai_instr.EndIf(),
        ])

    def data_mod(self, data):
        from data.spell_names import name_id
        from data.ability_data import AbilityData

        self.rename_abilities(data, self.ABILITY_NAMES)
        self.goner_text_mod(data, self.GONER_TEXT)

        # the lullaby: sleep on the whole party
        self.party_status_attack_mod(data, "Sleep", self.LULLABY_HIT_RATE)

        # life mine: step mine, by the target's experience
        life_mine = self.new_attack_mod(data, name_id[self.LIFE_MINE], name_id["Step Mine"], "Life Mine")
        data.rom.set_bytes(life_mine + self.POWER_BYTE, [self.LIFE_MINE_DIVISOR])
        self.experience_damage_mod(data, name_id[self.LIFE_MINE], self.LIFE_MINE_EFFECT)

        # polar ward: wallchange under a name of its own, as what it does to him is his own
        # (wallchange_mod: the special effect is wallchange's, which knows him as its target)
        if not self.hard_mode:
            self.new_attack_mod(data, name_id[self.POLAR_WARD], name_id["WallChange"], self.POLAR_WARD_NAME)

        # the cleaver: a blow on one of the party that can not be dodged, for 9999
        cleaver = ABILITY_DATA_START + name_id[self.CLEAVER] * AbilityData.DATA_SIZE
        tentacle = ABILITY_DATA_START + name_id[self.CLEAVER_SOURCE] * AbilityData.DATA_SIZE
        data.rom.set_bytes(cleaver, data.rom.get_bytes(tentacle, AbilityData.DATA_SIZE))
        data.rom.set_bytes(cleaver, [self.ONE_TARGET])
        data.rom.set_bytes(cleaver + self.FLAGS1_BYTE, [data.rom.get_bytes(cleaver + self.FLAGS1_BYTE, 1)[0] | self.NO_DEFENSE_NO_SPLIT])
        data.rom.set_bytes(cleaver + self.EFFECT_BYTE, [self.CLEAVER_EFFECT])

        # grudge ray may stop each one it hits, as uncle ulty's gumbo may muddle
        # (stopped or slow by their levels: grudge_ray_statuses_mod)
        goner_effect = ABILITY_DATA_START + name_id["Goner"] * AbilityData.DATA_SIZE + self.EFFECT_BYTE
        assert data.rom.get_bytes(goner_effect, 1)[0] == 0xff, "the attack has a special effect"
        data.rom.set_bytes(goner_effect, [self.GRUDGE_RAY_EFFECT])

    def weakness_hit_condition_mod(self):
        # his script's condition for wallchange, in the place of DAMAGED (condition 0x0a, which
        # the game does not use): he has lost more hp than he had at the last test (as DAMAGED
        # is), and the hit was of an element he is weak to, or had no element and came with the
        # magic or x-magic command. the battle keeps both for each target of every hit
        # y = the monster. 8 bit a, x and y
        CONDITIONS = 0x21d55                # pointers
        UNUSED_CONDITION = 0x1d2c           # rts
        hp, max_hp, last_lost = 0x3bf4, 0x3c1c, 0x3eb2
        weak, hit_elements, hit_command = 0x3be0, 0x3d5d, 0x3d48
        MAGIC, X_MAGIC = 0x02, 0x17

        pointer = CONDITIONS + DAMAGED * 2
        assert Read(pointer, pointer + 1) == list(UNUSED_CONDITION.to_bytes(2, "little"))
        condition = Write(Bank.F0, [
            asm.A16(),
            asm.LDA(max_hp, asm.ABS_Y),
            asm.SEC(),
            asm.SBC(hp, asm.ABS_Y),         # the hp he has lost
            asm.CMP(last_lost, asm.ABS),
            asm.STA(last_lost, asm.ABS),    # (keeps the flags of the comparison)
            asm.A8(),
            asm.BEQ("FALSE"),
            asm.BLT("FALSE"),
            asm.LDA(hit_elements, asm.ABS_Y),
            asm.BEQ("NO_ELEMENT"),
            asm.AND(weak, asm.ABS_Y),
            asm.BNE("TRUE"),
            "FALSE",
            asm.CLC(),
            asm.RTL(),
            "NO_ELEMENT",
            asm.LDA(hit_command, asm.ABS_Y),
            asm.CMP(MAGIC, asm.IMM8),
            asm.BEQ("TRUE"),
            asm.CMP(X_MAGIC, asm.IMM8),
            asm.BNE("FALSE"),
            "TRUE",
            asm.SEC(),
            asm.RTL(),
        ], "king pug: hit by his weakness, or by magic with no element")
        space = Write(Bank.C2, [
            asm.JSL(condition.start_address_snes),
            asm.RTS(),
        ], "king pug: wallchange script condition")
        Reserve(pointer, pointer + 1, "king pug: wallchange script condition pointer").write(
            list((space.start_address & 0xffff).to_bytes(2, "little")))

    def wallchange_mod(self):
        # polar ward, his wallchange: weak to fire, ice, poison or pearl (one he is not weak to now), he
        # absorbs the element of the spell he casts for it (ice, fire, pearl, poison: the other
        # of its pair) and takes half damage from the other six. (bolt and wind were a pair at
        # first: few parties have wind to cast.) the game's makes its caster weak to one of the eight, absorb another
        # and take nothing from the rest: any other monster's is still that
        # wallchange's special effect, for its target: y. 8 bit a, x and y
        from data.spell_names import name_id
        from data.ability_data import AbilityData
        TARGET_EFFECTS = 0x23dcd
        WALLCHANGE_EFFECT, WALLCHANGE = 0x26, 0x3989
        FIRE, ICE, POISON, PEARL = 0x01, 0x02, 0x08, 0x20
        WEAK_AND_ABSORBED = [(FIRE, ICE), (ICE, FIRE), (POISON, PEARL), (PEARL, POISON)]
        assert len(WEAK_AND_ABSORBED) == 4      # (a random number's two low bits choose one)
        FIRST_MONSTER = 8
        enemy_ids = 0x33a8
        weak, half, absorbed, nullified = 0x3be0, 0x3be1, 0x3bcc, 0x3bcd
        random_index, RANDOM_NUMBERS = 0xbe, 0xc0fd00      # the battle's random numbers, as it reads them

        effect = ABILITY_DATA_START + name_id["WallChange"] * AbilityData.DATA_SIZE + self.EFFECT_BYTE
        assert Read(effect, effect) == [WALLCHANGE_EFFECT]
        pointer = TARGET_EFFECTS + WALLCHANGE_EFFECT * 2
        assert Read(pointer, pointer + 1) == list(WALLCHANGE.to_bytes(2, "little"))

        weak_table = Write(Bank.F0, [pair[0] for pair in WEAK_AND_ABSORBED], "king pug: wallchange, weak")
        absorbed_table = Write(Bank.F0, [pair[1] for pair in WEAK_AND_ABSORBED], "king pug: wallchange, absorbed")
        his = Write(Bank.F0, [
            # (the carry after it: it was his, and is done)
            asm.A16(),
            asm.LDA(enemy_ids, asm.ABS_Y),
            asm.CMP(self.enemy_id, asm.IMM16),
            asm.A8(),                       # (keeps the zero flag)
            asm.BEQ("HIS"),
            asm.CLC(),
            asm.RTL(),
            "HIS",
            asm.PHX(),
            "ROLL",
            asm.INC(random_index, asm.DIR),
            asm.LDX(random_index, asm.DIR),
            asm.LDA(RANDOM_NUMBERS, asm.LNG_X),
            asm.AND(len(WEAK_AND_ABSORBED) - 1, asm.IMM8),
            asm.TAX(),
            asm.LDA(weak_table.start_address_snes, asm.LNG_X),
            asm.CMP(weak, asm.ABS_Y),
            asm.BEQ("ROLL"),                # (not the one he has)
            asm.STA(weak, asm.ABS_Y),
            asm.LDA(absorbed_table.start_address_snes, asm.LNG_X),
            asm.STA(absorbed, asm.ABS_Y),
            asm.ORA(weak, asm.ABS_Y),
            asm.EOR(0xff, asm.IMM8),
            asm.STA(half, asm.ABS_Y),
            asm.LDA(0x00, asm.IMM8),
            asm.STA(nullified, asm.ABS_Y),
            asm.PLX(),
            asm.SEC(),
            asm.RTL(),
        ], "king pug: wallchange")
        space = Write(Bank.C2, [
            asm.CPY(FIRST_MONSTER, asm.IMM8),
            asm.BLT("THE_GAMES"),
            asm.JSL(his.start_address_snes),
            asm.BCS("DONE"),
            "THE_GAMES",
            asm.JMP(WALLCHANGE, asm.ABS),
            "DONE",
            asm.RTS(),
        ], "king pug: wallchange, whose")
        Reserve(pointer, pointer + 1, "king pug: wallchange effect pointer").write(
            list((space.start_address & 0xffff).to_bytes(2, "little")))

    def battle_mod(self):
        # in pug's palette, with two of its colors for the gold of his crown
        palette = self.monster_palette(self.pug)
        for index, color in king_pug_sprite.GOLD.items():
            palette[index] = color
        self.giant_sprite_mod(self.pug, pixels = king_pug_sprite.pixels(), palette = palette,
                              scale = self.SCALE, lower = self.LOWER, right = self.RIGHT)

        if self.hard_mode:
            self.damaged_condition_mod()
        else:
            self.weakness_hit_condition_mod()
            self.wallchange_mod()
        self.grudge_ray_mod()
        self.cleaver_mod()
        self.grudge_ray_statuses_mod()
        self.walk_mod()

        # his lantern lights up and shines before grudge ray: the glow is shown over it, and taken away
        self.goner_sprite_mod(lantern_glow.pixels(), lantern_glow.palette(), self.GLOW_MOVE)

    def cleaver_mod(self):
        # the cleaver's special effect, for its target: the damage is set, and nothing changes it
        # (as blow fish's 1000). it looks and sounds like the pugs' own blow
        # 8 bit a, x and y
        from data.spell_names import name_id
        TARGET_EFFECTS = 0x23dcd
        NOTHING = 0x388c
        damage_modifiers, damage = 0x3414, 0x11b0

        pointer = TARGET_EFFECTS + self.CLEAVER_EFFECT * 2
        assert Read(pointer, pointer + 1) == list(NOTHING.to_bytes(2, "little")), "the effect is in use"
        src = [
            asm.STZ(damage_modifiers, asm.ABS),
            asm.A16(),
            asm.LDA(self.CLEAVER_DAMAGE, asm.IMM16),
            asm.STA(damage, asm.ABS),
            asm.A8(),
            asm.RTL(),
        ]
        cleaver = Write(Bank.F0, src, "king pug: the cleaver's damage")
        space = Write(Bank.C2, [
            asm.JSL(cleaver.start_address_snes),
            asm.RTS(),
        ], "king pug: the cleaver's damage call")
        Reserve(pointer, pointer + 1, "king pug: the cleaver's damage pointer").write(
            list((space.start_address & 0xffff).to_bytes(2, "little")))
        self.attack_special_animation_mod(name_id[self.CLEAVER], self.pug)

    def grudge_ray_statuses_mod(self):
        # grudge ray's special effect: a grudge for all that the party has killed, by their levels.
        # each one it hits loses twice their level / 100 of the hp they have, one hp left at the least, and
        # of the characters in the battle and alive, the one of the highest level is stopped and
        # the others are slow. one alone is slow, not stopped. (of equal levels, the first in the
        # party is the higher.) no roll: only protection from the status prevents it.
        # in his hard mode (-fbhm), as it was: the two highest are stopped and the next is slow,
        # the fourth is left alone, and the last in line is never stopped
        # for each target hit: y = the target. 8 bit a, x and y
        TARGET_EFFECTS = 0x23dcd
        NOTHING = 0x388c
        mask, characters = 0x3018, 0x3a74       # each one's bit; the characters present and alive
        level = 0x3b18
        vulnerable, status_to_set = 0x3330, 0x3de8      # the third status byte: not protected from, to set
        count = 0x3eb3                          # a variable of the scripts that his does not use
        target, higher = 0xee, 0xef             # kept, and restored

        stops = self.GRUDGE_RAY_STOPS_HARD if self.hard_mode else self.GRUDGE_RAY_STOPS

        pointer = TARGET_EFFECTS + self.GRUDGE_RAY_EFFECT * 2
        assert Read(pointer, pointer + 1) == list(NOTHING.to_bytes(2, "little")), "the effect is in use"

        # (bank c2 has little room)
        # its damage: the hp the target has left x twice its level / 100, whatever its defenses (as
        # the cleaver's is set), and never all of it: from level 50 all but one hp. with the console's own multiplier and divider, as
        # the battle's routines do: hp / 100 = q, remainder r; damage = q x part + r x part / 100
        # (by long addresses: the battle's data bank is 7e, where these addresses are ram)
        MULTIPLICAND, MULTIPLIER, PRODUCT = 0x4202, 0x4203, 0x4216
        DIVIDEND, DIVISOR, QUOTIENT, REMAINDER = 0x4204, 0x4206, 0x4214, 0x4216
        hp, damage_modifiers, damage = 0x3bf4, 0x3414, 0x11b0
        def wait():                             # 16 cycles for a division (8 for a product)
            return [asm.NOP() for _ in range(8)]
        LOAD_STACK = 0xa3                       # lda n,s
        fraction = [
            asm.LDA(level, asm.ABS_Y),          # the part of a hundred: twice the level, 100 at most
            asm.ASL(),
            asm.CMP(100, asm.IMM8),
            asm.BLT("PART"),
            asm.LDA(100, asm.IMM8),
            "PART",
            asm.PHA(),
            asm.A16(),
            asm.LDA(hp, asm.ABS_Y),
            asm.STA(DIVIDEND, asm.LNG),
            asm.A8(),
            asm.LDA(100, asm.IMM8),
            asm.STA(DIVISOR, asm.LNG),
        ] + wait() + [
            asm.LDA(REMAINDER, asm.LNG),
            asm.PHA(),
            asm.LDA(QUOTIENT, asm.LNG),
            asm.STA(MULTIPLICAND, asm.LNG),
            LOAD_STACK, 0x02,                   # (the remainder is above it)
            asm.STA(MULTIPLIER, asm.LNG),
        ] + wait() + [
            asm.A16(),
            asm.LDA(PRODUCT, asm.LNG),
            asm.STA(damage, asm.ABS),
            asm.A8(),
            asm.PLA(),
            asm.STA(MULTIPLICAND, asm.LNG),
            asm.PLA(),
            asm.STA(MULTIPLIER, asm.LNG),
        ] + wait() + [
            asm.A16(),
            asm.LDA(PRODUCT, asm.LNG),
            asm.STA(DIVIDEND, asm.LNG),
            asm.A8(),
            asm.LDA(100, asm.IMM8),
            asm.STA(DIVISOR, asm.LNG),
        ] + wait() + [
            asm.A16(),
            asm.LDA(QUOTIENT, asm.LNG),
            asm.CLC(),
            asm.ADC(damage, asm.ABS),
            asm.CMP(hp, asm.ABS_Y),             # never all of it: one hp is left
            asm.BLT("NOT_ALL"),
            asm.LDA(hp, asm.ABS_Y),
            asm.DEC(),
            "NOT_ALL",
            asm.STA(damage, asm.ABS),
            asm.A8(),
            asm.STZ(damage_modifiers, asm.ABS),
        ]

        choose = Write(Bank.F0, fraction + [
            asm.PHX(),
            asm.LDA(target, asm.DIR),
            asm.PHA(),
            asm.LDA(higher, asm.DIR),
            asm.PHA(),
            asm.STY(target, asm.DIR),
            asm.STZ(higher, asm.DIR),
            asm.STZ(count, asm.ABS),
            asm.LDX(0x06, asm.IMM8),
            "CHARACTER",
            asm.LDA(mask, asm.ABS_X),
            asm.AND(characters, asm.ABS),
            asm.BEQ("NEXT"),
            asm.INC(count, asm.ABS),
            asm.LDA(level, asm.ABS_X),
            asm.CMP(level, asm.ABS_Y),
            asm.BLT("NEXT"),
            asm.BNE("HIGHER"),
            asm.CPX(target, asm.DIR),           # the same level: the one before the target is the higher
            asm.BGE("NEXT"),
            "HIGHER",
            asm.INC(higher, asm.DIR),
            "NEXT",
            asm.DEX(),
            asm.DEX(),
            asm.BPL("CHARACTER"),

            asm.LDA(count, asm.ABS),            # those stopped: all but the last, and no more than the most
            asm.BEQ("DONE"),
            asm.DEC(),
            asm.CMP(stops, asm.IMM8),
            asm.BLT("STOPS"),
            asm.LDA(stops, asm.IMM8),
            "STOPS",
            asm.CMP(higher, asm.DIR),
        ] + ([
            asm.BLT("DONE"),                    # (his hard mode: the one after those stopped is slow, the rest left alone)
            asm.BEQ("SLOW"),
        ] if self.hard_mode else [
            asm.BLT("SLOW"),                    # (all who are not stopped are slow)
            asm.BEQ("SLOW"),
        ]) + [
            asm.LDA(self.STOP, asm.IMM8),
            asm.BRA("SET"),
            "SLOW",
            asm.LDA(self.SLOW, asm.IMM8),
            "SET",
            asm.AND(vulnerable, asm.ABS_Y),
            asm.ORA(status_to_set, asm.ABS_Y),
            asm.STA(status_to_set, asm.ABS_Y),
            "DONE",
            asm.PLA(),
            asm.STA(higher, asm.DIR),
            asm.PLA(),
            asm.STA(target, asm.DIR),
            asm.PLX(),
            asm.RTL(),
        ], "king pug: grudge ray stops or slows by level")
        for_target = Write(Bank.C2, [
            asm.JSL(choose.start_address_snes),
            asm.RTS(),
        ], "king pug: grudge ray stops or slows call")
        Reserve(pointer, pointer + 1, "king pug: grudge ray effect pointer").write(
            list((for_target.start_address & 0xffff).to_bytes(2, "little")))

    def walk_mod(self):
        # two animations a script can ask for, as it can for the pugs' steps:
        #   a step: the pugs' step forward (8 pixels), and it is counted in the variable of his steps
        #   the walk back: he is where he was before the steps he has taken, and has taken none.
        #       the game's own way back for the pugs is 8 steps whatever was taken, and his steps
        #       differ with his hp
        # (counting here and not in the script: the scripts have little room, and each turn of his has a step)
        #
        # where the battle carries out a script's animation (C2/642D: the kind is in $b6). each is
        # carried out in its turn, after what the script had him do before it has been shown: for
        # the walk back no animation is queued. 8 bit a
        ANIMATE_START, ANIMATE_END = 0x2642d, 0x26433       # rep #$20 / lda $b8 / sta $3a2a
        RETURN = 0xc262c6                       # an rts of bank c2
        assert Read(RETURN & 0x3fffff, RETURN & 0x3fffff) == [0x60]
        kind = 0xb6
        steps = 0x3eb0 + self.STEPS             # the script's variables
        monster_x = 0x80c3                      # a word for each monster: he is the first

        src = [
            asm.LDA(kind, asm.DIR),
            asm.CMP(self.STEP, asm.IMM8),
            asm.BNE("NOT_A_STEP"),
            asm.INC(steps, asm.ABS),
            asm.LDA(self.STEP_FORWARD, asm.IMM8),
            asm.STA(kind, asm.DIR),             # the pugs' step, from here on
            "NOT_A_STEP",
            asm.CMP(self.WALK_BACK, asm.IMM8),
            asm.BNE("NOT_THIS"),
            asm.LDA(steps, asm.ABS),
            asm.STZ(steps, asm.ABS),
            asm.A16(),
            asm.AND(0x00ff, asm.IMM16),
        ] + [asm.ASL()] * (self.STEP_PIXELS.bit_length() - 1) + [
            asm.EOR(0xffff, asm.IMM16),
            asm.INC(),
            asm.CLC(),
            asm.ADC(monster_x, asm.ABS),
            asm.STA(monster_x, asm.ABS),
            asm.A8(),
            asm.PLA(),                          # nothing more of this animation: back to who asked for
            asm.PLA(),                          # it, not to where this was called from (bank c2 has
            asm.PLA(),                          # no room for that choice)
            asm.JMP(RETURN, asm.LNG),
            "NOT_THIS",
            Read(ANIMATE_START, ANIMATE_END),
            asm.RTL(),
        ]
        walk_back = Write(Bank.F0, src, "king pug: back from his walk")
        hook = Reserve(ANIMATE_START, ANIMATE_END, "script animation: the kind", asm.NOP())
        hook.write(
            asm.JSL(walk_back.start_address_snes),
        )

    def grudge_ray_mod(self):
        # grudge ray is goner in green and gold for red: gold streaks, and the background and the
        # monster turn green, then gold, then green again
        from data.spell_names import name_id
        def gold(color):
            red, green, blue = color & 0x1f, (color >> 5) & 0x1f, (color >> 10) & 0x1f
            return red | (max(green, round(red * 0.8)) << 5) | (blue << 10)
        self.goner_colors_mod(name_id["Goner"], gold, (
            ("b6 61", "b6 a1"),             # the background turns red: green (less red and blue)
            ("b6 31", "b6 91"),             # then to purple: gold (more red)
            ("b6 81", "b6 81"),             # then to blue: green again (less red)
            ("b6 91 b6 21", "b6 a1 b6 a1"), # and back to red: stays green
            ("b9 60", "b9 a0"),             # the monster turns red: green
            ("bc 61", "bc a1"),
            ("b6 8f bc 8f", "b6 4f bc 4f"), # both go dark (less green)
        ))
