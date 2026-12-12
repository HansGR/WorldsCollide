import graphics.star_eater as star_eater_sprite

from memory.space import Bank, Reserve, Write, Read, Space
import instruction.asm as asm

from final_boss.final_boss import FinalBoss, HELPER_ENEMY, CHANCE, ABILITY_DATA_START

class StarEater(FinalBoss):
    # star eater, of the extended catalog (asked for by name: never the random final boss). a
    # design from the community, after flameeater: it calls spirits, four at the most, which
    # heal it with what hp they have left when they are hurt and not finished off. few counters.
    # three stages by its hp; the last is for good, and alternates supernova and ultima
    #
    #   Goner       Supernova: flare star in white, yellow and purple, of the pearl element
    #   HyperDrive  Judgment: demi in cream, on the whole party: a third to two thirds of each one's hp
    #   Revenger    Imploder: exploder that heals: the caster's hp to an ally, and the caster dies (the spirits')
    #   new         Starburst: star prism in white. 1200 to 3200 to one of the party, dispel, and sleep and slow 1 time in 3 each
    #   new         Solar Wind: bababreath in white, on one of the party at random
    #   (havoc wing, its special, is not used: starburst is where the design has it)
    NAME = "Star Eater"
    SKETCH = "Ultima"
    HP = 55000
    DEFENSE, MAGIC_DEFENSE, SPEED = 1.1, 0.9, 1.1      # of final kefka's
    STEAL = "Ice Shld"
    FIRE, PEARL, WATER = 0x01, 0x20, 0x80   # elements

    # the spirits
    HELPER_NAME, HELPER_SOURCE = "Spirit", "Bomb"
    HELPER_HP, HELPER_MP, HELPER_LEVEL = 4500, 1000, 39
    HELPER_DEFENSE, HELPER_MAGIC_DEFENSE, HELPER_VIGOR, HELPER_MAGIC, HELPER_SPEED = 60, 130, 80, 15, 35     # ("vigor": the power of its battle, final kefka's)
    HELPER_VULNERABLE = ["petrify", "death", "muddle", "slow", "sleep"]     # and it can be controlled
    HELPER_IMPLODES = 78                    # percent of its hp: hit below this (3499 of 4500), it implodes
    HELPER_CONTROL = ["Pearl Wind", "Pearl", "Battle", "Goner"]
    HELPERS = 4
    ALL_HELPERS = 0x1e                      # the second to fifth enemies of the formation
    FIRST_MONSTER = 0x30                    # a script's target: star eater

    ABILITY_NAMES = {
        "Goner"         : "Supernova",
    }
    JUDGMENT, JUDGMENT_NAME, JUDGMENT_SOURCE = "HyperDrive", "Judgment", "Demi"
    IMPLODER, IMPLODER_NAME, IMPLODER_SOURCE = "Revenger", "Imploder", "Exploder"
    STARBURST, STARBURST_NAME, STARBURST_SOURCE, STARBURST_LOOKS = "Clear", "Starburst", "Quasar", "Star Prism"
    SOLAR_WIND, SOLAR_WIND_NAME, SOLAR_WIND_SOURCE = "Confusion", "Solar Wind", "BabaBreath"
    SUPERNOVA_SOURCE = "Flare Star"
    DISPEL = "Dispel"                       # the spell whose statuses starburst takes off
    GONER_TEXT = "The light cedes to darkness...<wait 60 frames><end>"
    GONER_TEXT_ID = 140

    # attack data
    TARGETS_BYTE, ELEMENT_BYTE, FLAGS1_BYTE, FLAGS2_BYTE, FLAGS3_BYTE = 0, 1, 2, 3, 4
    POWER_BYTE, HIT_RATE_BYTE, EFFECT_BYTE, STATUS_BYTE = 6, 8, 9, 10
    ALL_OF_THE_PARTY, ONE_TARGET, ONE_ALLY = 0x6e, 0x41, 0x01
    HEALS, NOT_DODGED = 0x01, 0x20          # of flags 3
    NOT_REFLECTED = 0x02                    # of flags 2
    IGNORES_DEFENSE = 0x20                  # of flags 1
    JUDGMENT_EFFECT, STARBURST_EFFECT = 0x45, 0x46      # special effects that do nothing in the game
    JUDGMENT_LEAST, JUDGMENT_RANGE = 85, 86             # of 256, of the target's hp: 33% to 67%
    STARBURST_LEAST, STARBURST_STEP = 1200, 125         # damage: 1200 + (0 to 255) * 125 / 16, to 3192
    ONE_IN_THREE = 85                       # of 256
    SLEEP, SLOW = 0x80, 0x04                # of the second and third status bytes

    # script
    HP_BELOW, AT_LEAST, BIT_SET, BIT_CLEAR, HIT, HIT_BY_SPELL = 0x06, 0x0d, 0x14, 0x15, 0x05, 0x02    # conditions
    DEAD = 0x12                             # condition: the monsters of a mask are dead (0: the one whose script it is)
    TIMER_AT_LEAST, ALIVE = 0x0b, 0x13      # conditions: its timer; how many are alive (0, n: n characters or more; 1, n: n monsters or fewer)
    SELF, DEFAULT, ATTACKER, ALL_CHARACTERS = 0x36, 0x47, 0x47, 0x43      # targets (when it is hit, the default is who hit it)
    SET_BIT, CLEAR_BIT = 0x01, 0x02
    SECOND_STAGE, SAFE_BELOW, LAST_STAGE = 51, 36, 16   # percentages of its hp: 28050, 19800 and 8800 of 55000
    # the battle's script variables (the spirits read FLAGS), and FLAGS's bits
    WAVE, FIRST_STAGE_TURN, FLAGS, SECOND_STAGE_TURN = 0, 1, 2, 3
    LAST, SAFE_CAST, SOLAR_WIND_CAST = 0, 1, 2
    ONE_IN_TWO, ONE_IN_FOUR = 128, 64       # of 256
    CALL_TIME = 30                          # half its timer when it calls spirits: the timer counts about 1.7 a second, so 35 seconds
    CALL_ANIMATION = 1                      # as flameeater's bombs come
    FLASH, FLASH_ATTACK, ATTACK_COMMAND = 0x68, "Flash?", 0x0c     # an attack value for its script (no attack it could use has it)
    DIM_ANIMATION = 0x15                    # a script's animation of its own: the background dims, for good (dim_mod)
    CHARGE_ANIMATION = 0x0a                 # a script's animation: final kefka's before goner (the battlefield shakes)
    # how many spirits it calls: four as the battle starts, then 2, 3, 2, 3, 4 and again from the 2
    WAVES = [4, 2, 3, 2, 3, 4]

    # its sprite is 46x50 pixels, shown as it is, with the spirits in front of it in an arc
    # (flameeater's formation). the monsters of the formation share 16x16 tiles of graphics: it
    # has 6x12 of them at the top left (its sprite 40 pixels down in them, level with the middle
    # of the arc), and the spirits 4x4 each. the final death shows all the tiles where the boss
    # is, so each spirit is on the screen at the boss's position plus its tiles': the living ones
    # then crumble where they are. on the screen, (x, y) in steps of 8 pixels (0 to 15)
    TILES, HELPER_TILES, LOWER = (6, 12), (4, 4), 40
    HELPER_RECTANGLES = [(0, 7), (4, 11), (8, 11), (12, 7)]         # (row, column) of the tiles
    POSITION = (2, 2)
    HELPER_POSITIONS = [(9, 2), (13, 6), (13, 10), (9, 14)]         # (x, y): the position plus (column, row)

    def enemies_mod(self, enemies):
        assert self.HELPER_POSITIONS == [(self.POSITION[0] + column, self.POSITION[1] + row)
                                         for row, column in self.HELPER_RECTANGLES]
        from data.item_names import name_id as item_id

        star_eater = self.enemy(enemies)
        star_eater.name = self.NAME
        star_eater.hp = self.HP
        star_eater.defense = min(round(star_eater.defense * self.DEFENSE), 255)
        star_eater.magic_defense = min(round(star_eater.magic_defense * self.MAGIC_DEFENSE), 255)
        star_eater.speed = min(round(star_eater.speed * self.SPEED), 255)
        star_eater.absorb_elements = 0
        star_eater.immune_elements = self.PEARL         # (and half from fire: battle_mod)
        star_eater.weak_elements = self.WATER
        star_eater.steal_rare = star_eater.steal_common = item_id[self.STEAL]
        star_eater.status_immunities.safe = 0           # (its own safe, below 20000 hp)

        spirit = self.helper_enemy_mod(enemies, enemies.get_enemy(self.HELPER_SOURCE), self.HELPER_NAME)
        spirit.hp, spirit.mp, spirit.level = self.HELPER_HP, self.HELPER_MP, self.HELPER_LEVEL
        spirit.defense, spirit.magic_defense = self.HELPER_DEFENSE, self.HELPER_MAGIC_DEFENSE
        spirit.vigor, spirit.magic, spirit.speed = self.HELPER_VIGOR, self.HELPER_MAGIC, self.HELPER_SPEED
        spirit.evasion = spirit.magic_evasion = 0
        spirit.exp = spirit.gold = 0
        spirit.absorb_elements = spirit.immune_elements = 0
        spirit.weak_elements = self.WATER               # (and half from pearl: battle_mod)
        for status in self.HELPER_VULNERABLE:
            setattr(spirit.status_immunities, status, 0)
        spirit.no_control = 0
        for group in spirit.status_effects.groups:
            for status in group:
                setattr(spirit.status_effects, status, 0)
        spirit.float = 0
        spirit.steal_rare = spirit.steal_common = spirit.drop_rare = spirit.drop_common = 0xff
        self.helpers_mod(enemies, HELPER_ENEMY, self.HELPER_POSITIONS, self.POSITION)

    def scripts_mod(self, scripts):
        # (its battle program is written out in final_boss/README.md: keep it up to date with this)
        import data.enemy_script_commands as ai_instr
        from data.spell_names import name_id
        If, Spell, Rand, Target = ai_instr.If, ai_instr.Spell, ai_instr.RandomAttack, ai_instr.SetTarget
        EndTurn, EndIf, Misc, Message, Bits = ai_instr.EndTurn, ai_instr.EndIf, ai_instr.Misc, ai_instr.Message, ai_instr.Bits

        (battle, nothing, quasar, pearl, flare, meteor, ultima, pearl_l, flare_l, grav_bomb, safe,
         scar_beam, pearl_wind) = (name_id[name] for name in [
            "Battle", "Nothing", "Quasar", "Pearl", "Flare", "Meteor", "Ultima", "L? Pearl", "L.4 Flare",
            "Grav Bomb", "Safe", "Scar Beam", "Pearl Wind"])
        # flash is the tool's attack. a script's attack of that number would be used with the
        # tools command, which does not do it for a monster: it has an attack value of its own,
        # used as the monsters' own attacks are
        flash = self.FLASH
        scripts.enemy_script_custom_commands.command_attacks_mod({
            flash   : (self.ATTACK_COMMAND, name_id[self.FLASH_ATTACK]),
        })
        supernova, judgment, imploder, starburst, solar_wind = (name_id[name] for name in (
            "Goner", self.JUDGMENT, self.IMPLODER, self.STARBURST, self.SOLAR_WIND))

        def below(percent):
            return If(self.HP_BELOW, self.SELF, percent)
        def turn(variable, number):
            return If(self.AT_LEAST, variable, number)
        def next_turn(variable, number):
            return ai_instr.Arithmetic(variable, number)
        def flag(bit):
            return If(self.BIT_SET, self.FLAGS, bit)
        def no_flag(bit):
            return If(self.BIT_CLEAR, self.FLAGS, bit)
        def set_flag(bit):
            return Bits(self.SET_BIT, self.FLAGS, bit)
        never = If(CHANCE, 0, 0)
        party = Target(self.DEFAULT)            # (a condition on its own hp leaves it as the target of what follows)
        # it calls spirits: the battle chooses how many and which (call_mod), for all of them asked
        call = [Misc(0x00, 0x00), ai_instr.ChangeEnemies(self.CALL_ANIMATION, 0x00, self.ALL_HELPERS)]

        # a spirit: every turn battle 6 times in 12, scar beam 3, pearl 2, pearl wind 1. once star
        # eater is in its last stage, imploder on it. hit below 3500 hp: imploder on it
        scripts.scripts[HELPER_ENEMY].instructions = [
            flag(self.LAST), Target(self.FIRST_MONSTER), Spell(imploder), EndIf(),
            If(CHANCE, self.ONE_IN_TWO, 0), Spell(battle), EndIf(),
            If(CHANCE, self.ONE_IN_TWO, 0), Spell(scar_beam), EndIf(),
            Rand(pearl, pearl, pearl_wind),
            ai_instr.EndMainLoop(),
            If(self.DEAD, 0x00, 0x00), EndIf(),     # (the hit killed it: nothing)
            below(self.HELPER_IMPLODES), Target(self.FIRST_MONSTER), Spell(imploder),
            ai_instr.EndScript(),
        ]

        script = scripts.get_script(self.ENEMY)
        instructions = script.instructions
        first_turn = instructions.index(EndIf())        # its first turn, as it appears (the entrance, and that it was made)
        main_end = instructions.index(ai_instr.EndMainLoop())
        death_end = instructions.index(EndIf(), main_end)       # what it does when it is hit starts with its death

        # a script is blocks which end with EndIf: each turn, from the top, the first block whose
        # conditions are all true is the turn (up to an EndTurn in it, from where it goes on the
        # next time it is reached). a block that ends with a condition which is never true is done
        # and the turn goes on with the blocks after it. a turn with more than one way to go is
        # blocks of its own, by the number of the turn that comes next in its stage
        turns = [
            # the last stage, for good: supernova and ultima in turn
            flag(self.LAST),
            Spell(supernova), EndTurn(), Spell(ultima), EndIf(),
            # and how it starts: it charges up (the battlefield shakes), and flash
            below(self.LAST_STAGE), set_flag(self.LAST),
            Message(self.GONER_TEXT_ID), ai_instr.Animate(self.DIM_ANIMATION, 0x01, 0x00),
            ai_instr.Animate(self.CHARGE_ANIMATION, 0x01, 0x00),
            Target(self.ALL_CHARACTERS), Spell(flash), EndIf(),

            # before that: it calls spirits when one or none is left (two monsters or fewer are
            # alive) and its timer is at the time, which does not cost it the turn
            If(self.TIMER_AT_LEAST, self.CALL_TIME, 0x00), If(self.ALIVE, 0x01, 0x02),
            *call, never, EndIf(),
            # and safe, once, below 20000 hp: not its turn either
            below(self.SAFE_BELOW), no_flag(self.SAFE_CAST), set_flag(self.SAFE_CAST),
            Target(self.SELF), Spell(safe), never, EndIf(),

            # the second stage's seventh turn, and its sixth: one of two
            turn(self.SECOND_STAGE_TURN, 2), next_turn(self.SECOND_STAGE_TURN, 0),
            Spell(starburst), EndIf(),
            turn(self.SECOND_STAGE_TURN, 1), If(CHANCE, self.ONE_IN_TWO, 0), next_turn(self.SECOND_STAGE_TURN, 2),
            Spell(quasar), Spell(judgment), EndIf(),
            turn(self.SECOND_STAGE_TURN, 1), next_turn(self.SECOND_STAGE_TURN, 2),
            Spell(judgment), Spell(battle), EndIf(),
            # and its first five
            below(self.SECOND_STAGE),
            party, Spell(supernova), EndTurn(),
            party, Rand(pearl, pearl_l, starburst), EndTurn(),
            party, Spell(judgment), EndTurn(),
            party, Rand(flare_l, flare, starburst), EndTurn(),
            party, Rand(meteor, battle, grav_bomb), next_turn(self.SECOND_STAGE_TURN, 1), EndIf(),

            # the first stage. solar wind once, as its first turn, when four characters are alive
            no_flag(self.SOLAR_WIND_CAST), If(self.ALIVE, 0x00, 0x04), set_flag(self.SOLAR_WIND_CAST),
            Spell(solar_wind), EndIf(),
            # its last three turns, the one before them (one of two), and its first
            turn(self.FIRST_STAGE_TURN, 2),
            Rand(starburst, pearl, flare), EndTurn(),
            Rand(starburst, judgment, flare), EndTurn(),
            Rand(starburst, meteor, battle), next_turn(self.FIRST_STAGE_TURN, 0), EndIf(),
            turn(self.FIRST_STAGE_TURN, 1), If(CHANCE, self.ONE_IN_TWO, 0), next_turn(self.FIRST_STAGE_TURN, 2),
            Spell(judgment), EndIf(),
            turn(self.FIRST_STAGE_TURN, 1), next_turn(self.FIRST_STAGE_TURN, 2),
            Spell(battle), EndIf(),
            Rand(starburst, quasar, battle), next_turn(self.FIRST_STAGE_TURN, 1),
        ]

        # hit: by ultima, meteor or flare, the same spell at the one who cast it. otherwise 1 time
        # in 4 battle in the last stage, 1 in 3 starburst in the second and battle in the first
        answers = [instruction for spell in (ultima, meteor, flare) for instruction in (
            If(self.HIT_BY_SPELL, spell, spell), Target(self.ATTACKER), Spell(spell), EndIf())]
        hit = answers + [
            flag(self.LAST), If(self.HIT, 0x00, 0x00), If(CHANCE, self.ONE_IN_FOUR, 0),
            Target(self.ATTACKER), Spell(battle), EndIf(),
            flag(self.LAST), EndIf(),
            If(self.HIT, 0x00, 0x00), below(self.SECOND_STAGE), Target(self.ATTACKER), Rand(nothing, nothing, starburst), EndIf(),
            If(self.HIT, 0x00, 0x00), Target(self.ATTACKER), Rand(nothing, nothing, battle),
        ]

        # its opener, as it appears and before the party can act: four spirits
        death = instructions[main_end + 1 : death_end + 1]
        assert len(death) == 4 and isinstance(death[1], ai_instr.Animate)
        instructions[:] = (instructions[:first_turn] + call[1:] + [EndIf()] + turns
                           + [instructions[main_end]] + death + hit + instructions[-1:])
        assert isinstance(instructions[-1], ai_instr.EndScript)
        # (what it does when it dies is whole: the final death's animation, and the end of the battle)
        died = instructions.index(ai_instr.EndMainLoop()) + 1
        assert instructions[died : died + len(death)] == death

    def sketch_mod(self, sketches):
        from data.spell_names import name_id
        super().sketch_mod(sketches)
        spirit = sketches.sketches[HELPER_ENEMY]
        spirit.rare = spirit.common = name_id[self.IMPLODER]

    def data_mod(self, data):
        from data.spell_names import name_id
        from data.ability_data import AbilityData

        self.rename_abilities(data, self.ABILITY_NAMES)
        self.goner_text_mod(data, self.GONER_TEXT, room = True)

        def get(attack, byte):
            return data.rom.get_bytes(attack + byte, 1)[0]
        def put(attack, byte, *values):
            data.rom.set_bytes(attack + byte, list(values))
        def change(attack, byte, on = 0, off = 0):
            put(attack, byte, (get(attack, byte) | on) & ~off & 0xff)

        # (the attacks' looks are battle_mod's, which is done before this: animation = False)
        # supernova: flare star, of the pearl element
        supernova = self.new_attack_mod(data, name_id["Goner"], name_id[self.SUPERNOVA_SOURCE], self.ABILITY_NAMES["Goner"],
                                        animation = False)
        put(supernova, self.ELEMENT_BYTE, self.PEARL)

        # judgment: demi's looks, on all of the party and not dodged. its damage is its special
        # effect's (effects_mod): a part of each target's hp, whatever the defenses
        judgment = self.new_attack_mod(data, name_id[self.JUDGMENT], name_id[self.STARBURST_SOURCE], self.JUDGMENT_NAME,
                                       animation = False)
        # starburst: star prism's looks, on one of the party, not dodged, and sent back by
        # reflect. its damage and statuses are its special effect's
        starburst = self.new_attack_mod(data, name_id[self.STARBURST], name_id[self.STARBURST_SOURCE], self.STARBURST_NAME,
                                        animation = False)
        for attack, effect, targets in ((judgment, self.JUDGMENT_EFFECT, self.ALL_OF_THE_PARTY),
                                        (starburst, self.STARBURST_EFFECT, self.ONE_TARGET)):
            put(attack, self.TARGETS_BYTE, targets)
            put(attack, self.ELEMENT_BYTE, 0x00)
            put(attack, self.FLAGS3_BYTE, self.NOT_DODGED)
            put(attack, self.HIT_RATE_BYTE, 0)
            put(attack, self.EFFECT_BYTE, effect)
            put(attack, self.STATUS_BYTE, 0x00, 0x00, 0x00, 0x00)
        change(judgment, self.FLAGS2_BYTE, on = self.NOT_REFLECTED)
        change(starburst, self.FLAGS2_BYTE, off = self.NOT_REFLECTED)

        # imploder: exploder (the caster's hp, and the caster dies) that heals, on an ally
        imploder = self.new_attack_mod(data, name_id[self.IMPLODER], name_id[self.IMPLODER_SOURCE], self.IMPLODER_NAME,
                                       animation = False)
        put(imploder, self.TARGETS_BYTE, self.ONE_ALLY)
        change(imploder, self.FLAGS3_BYTE, on = self.HEALS)

        # solar wind: bababreath, which takes one of the party out of the battle
        self.new_attack_mod(data, name_id[self.SOLAR_WIND], name_id[self.SOLAR_WIND_SOURCE], self.SOLAR_WIND_NAME,
                            animation = False)

        # controlled, a spirit has these
        data.controls.controls[HELPER_ENEMY].attack_data_array = [name_id[name] for name in self.HELPER_CONTROL]

    def battle_mod(self):
        from data.spell_names import name_id

        self.helper_sprite_mod(star_eater_sprite.spirit(), star_eater_sprite.SPIRIT_PALETTE)
        self.giant_sprite_mod(self.enemy_id, pixels = star_eater_sprite.star_eater(), scale = (1, 1), lower = self.LOWER,
                              palette = star_eater_sprite.STAR_EATER_PALETTE)
        self.helpers_layout_mod(self.TILES, self.HELPER_TILES, self.HELPERS, self.HELPER_RECTANGLES,
                                death_without_helpers = True)
        self.chance_condition_mod()
        self.half_damage_mod(self.FIRE, helper_elements = self.PEARL)
        self.call_mod()
        self.effects_mod()
        self.flash_mod()
        self.dim_mod()
        self.answers_mod()

        # its attacks' looks: each has the animation of another attack (an animation record of
        # its own), in other colors where the design asks
        ANIMATIONS, ANIMATION_SIZE = 0x107fb2, 14
        for attack, looks, color in (("Goner", self.SUPERNOVA_SOURCE, star_eater_sprite.nova),
                                     (self.JUDGMENT, self.JUDGMENT_SOURCE, star_eater_sprite.cream),
                                     (self.STARBURST, self.STARBURST_LOOKS, star_eater_sprite.white),
                                     (self.SOLAR_WIND, self.SOLAR_WIND_SOURCE, star_eater_sprite.white),
                                     (self.IMPLODER, self.IMPLODER_SOURCE, None)):
            source = ANIMATIONS + name_id[looks] * ANIMATION_SIZE
            address = ANIMATIONS + name_id[attack] * ANIMATION_SIZE
            Space.rom.set_bytes(address, Read(source, source + ANIMATION_SIZE - 1))     # (attack_colors_mod reserves its palettes)
            if color:
                self._attack_colors(address, color)

        # it charges up before its last stage as final kefka does before goner, without the
        # laughing head: it is a picture of nothing
        HEAD_PIXELS, PALETTE_COLORS = 32, 8
        self.goner_sprite_mod([[0] * HEAD_PIXELS for _ in range(HEAD_PIXELS)], [0] * PALETTE_COLORS)

    def _attack_colors(self, animation, color):
        # as attack_colors_mod, for an animation record of the attack's own (not reserved), and
        # with one new palette for layers that share one: there is room for 8 in all
        from final_boss.final_boss import PALETTES, PALETTE_SIZE
        LAYERS, LAYER_PALETTES = 3, 6
        if not hasattr(self, "recolored"):
            self.recolored = {}
        for layer in range(LAYERS):
            if Read(animation + layer * 2, animation + layer * 2 + 1) == [0xff, 0xff]:
                continue                    # the layer has no animation
            palette = Read(animation + LAYER_PALETTES + layer, animation + LAYER_PALETTES + layer)[0]
            if (palette, color) not in self.recolored:
                address = PALETTES + palette * PALETTE_SIZE
                data = Read(address, address + PALETTE_SIZE - 1)
                colors = [data[index * 2] | (data[index * 2 + 1] << 8) for index in range(PALETTE_SIZE // 2)]
                self.recolored[(palette, color)] = self.add_palette([color(old) for old in colors])
            Space.rom.set_bytes(animation + LAYER_PALETTES + layer, [self.recolored[(palette, color)]])

    def call_mod(self):
        # how many spirits come when its script calls them, and which: where the script reader
        # reads "bring monsters in" (C2/1B57: with no monsters named, the caster). when star
        # eater asks for all four, it is as many as this call's number in WAVES, of those that
        # are not in the battle (fewer when not that many are gone)
        # y = the caster. 8 bit a, x and y
        NAMED_START, NAMED_END = 0x21b57, 0x21b61       # lda $3a2f / bne / lda $3019,y / sta $3a2f
        assert Read(NAMED_START, NAMED_END) == [0xad, 0x2f, 0x3a, 0xd0, 0x06, 0xb9, 0x19, 0x30, 0x8d, 0x2f, 0x3a]
        named, monster_bit, monsters_alive = 0x3a2f, 0x3019, 0x3a75
        enemy_ids, wave = 0x33a8, 0x3eb0 + self.WAVE
        monster, size, chosen = 8, 0xee, 0xef       # (scratch bytes of the script's conditions)

        waves = Write(Bank.F0, self.WAVES, "star eater: how many spirits it calls")
        src = [
            asm.LDA(named, asm.ABS),
            asm.BNE("NAMED"),
            asm.LDA(monster_bit, asm.ABS_Y),
            asm.STA(named, asm.ABS),
            asm.RTL(),

            "NAMED",
            asm.CMP(self.ALL_HELPERS, asm.IMM8),
            asm.BNE("DONE"),
            asm.CPY(monster, asm.IMM8),
            asm.BNE("DONE"),
            asm.A16(),
            asm.LDA(enemy_ids, asm.ABS_Y),
            asm.CMP(self.enemy_id, asm.IMM16),
            asm.A8(),                               # (keeps the zero flag)
            asm.BNE("DONE"),

            asm.PHX(),
            asm.LDA(wave, asm.ABS),
            asm.TAX(),
            asm.LDA(waves.start_address_snes, asm.LNG_X),
            asm.STA(size, asm.DIR),
            asm.INX(),
            asm.CPX(len(self.WAVES), asm.IMM8),
            asm.BLT("NEXT_WAVE"),
            asm.LDX(0x01, asm.IMM8),                # (after the last, again from the second: the first is the opener's)
            "NEXT_WAVE",
            asm.STX(wave, asm.ABS),

            asm.STZ(chosen, asm.DIR),
            asm.LDA(0x02, asm.IMM8),                # the first spirit's bit
            "SPIRIT",
            asm.LDX(size, asm.DIR),
            asm.BEQ("CHOSEN"),
            asm.BIT(monsters_alive, asm.ABS),
            asm.BNE("NEXT_SPIRIT"),
            asm.TSB(chosen, asm.DIR),
            asm.DEC(size, asm.DIR),
            "NEXT_SPIRIT",
            asm.ASL(),
            asm.CMP(self.ALL_HELPERS + 2, asm.IMM8),    # (past the last spirit's bit)
            asm.BLT("SPIRIT"),
            "CHOSEN",
            asm.LDA(chosen, asm.DIR),
            asm.STA(named, asm.ABS),
            asm.PLX(),
            "DONE",
            asm.RTL(),
        ]
        call = Write(Bank.F0, src, "star eater: the spirits it calls")
        Reserve(NAMED_START, NAMED_END, "star eater: call hook", asm.NOP()).write(
            asm.JSL(call.start_address_snes))

    def dim_mod(self):
        # as its last stage starts the background dims, and stays so: an animation its script
        # asks for (as king pug's steps are: carried out in its turn, after what was said has
        # been shown), which shows nothing and halves the background's colors: the sixth of the
        # battle's palettes, in the one shown and in the one the battle's fades go back to
        ANIMATE_START, ANIMATE_END = 0x2642d, 0x26433       # rep #$20 / lda $b8 / sta $3a2a
        RETURN = 0xc262c6                       # an rts of bank c2
        assert Read(RETURN & 0x3fffff, RETURN & 0x3fffff) == [0x60]
        kind = 0xb6
        PALETTES, PALETTES_KEPT, BACKGROUND_PALETTE, PALETTE_SIZE = 0x7c00, 0x7e00, 5, 32
        HALF = 0x3def                           # (of each of a color's three parts, once shifted)
        background = BACKGROUND_PALETTE * PALETTE_SIZE

        src = [
            asm.LDA(kind, asm.DIR),
            asm.CMP(self.DIM_ANIMATION, asm.IMM8),
            asm.BEQ("DIM"),
            Read(ANIMATE_START, ANIMATE_END),
            asm.RTL(),

            "DIM",
            asm.PHP(),
            asm.PHX(),
            asm.A16(),
            asm.XY8(),
            asm.LDX(PALETTE_SIZE - 2, asm.IMM8),
            "COLOR",
        ]
        for palettes in (PALETTES, PALETTES_KEPT):
            src += [
                asm.LDA(palettes + background, asm.ABS_X),
                asm.LSR(),
                asm.AND(HALF, asm.IMM16),
                asm.STA(palettes + background, asm.ABS_X),
            ]
        src += [
            asm.DEX(),
            asm.DEX(),
            asm.BPL("COLOR"),
            asm.PLX(),
            asm.PLP(),
            asm.PLA(),                          # nothing more of this animation: back to who asked for
            asm.PLA(),                          # it, not to where this was called from
            asm.PLA(),
            asm.JMP(RETURN, asm.LNG),
        ]
        dim = Write(Bank.F0, src, "star eater: the background dims")
        Reserve(ANIMATE_START, ANIMATE_END, "script animation: the kind", asm.NOP()).write(
            asm.JSL(dim.start_address_snes))

    def answers_mod(self):
        # its answers to ultima, meteor and flare are for the spell it was last hit with. the
        # battle keeps that spell, and who cast it, through every hit that is not a spell (a
        # weapon, a tool, a skill): once hit by flare, it answered flare to whatever hit it after.
        # and a spirit's imploder on it, which is done before its own answer to the same hit, took
        # the place of the spell both were hit with. here a hit without a spell forgets the last
        # spell, and what a monster does to it in answer to a hit is not kept at all. only with
        # star eater as the target: for every other target the battle does what it did
        SPELL_START, SPELL_END = 0x235f3, 0x23600       # lda $3410 / cmp #$ff / beq / sta $3d49,y / txa / sta $3291,y
        assert Read(SPELL_START, SPELL_END) == [0xad, 0x10, 0x34, 0xc9, 0xff, 0xf0, 0x07, 0x99, 0x49, 0x3d, 0x8a, 0x99, 0x91, 0x32]
        spell, last_spell, spell_attacker = 0x3410, 0x3d49, 0x3291
        FIRST_MONSTER_INDEX = 0x08
        attack_kind = 0xb1                      # bit 0: not a turn's attack (an answer to a hit, among others)
        enemy_ids = 0x33a8
        src = [
            # for star eater as the target only: any other target is as the game has it
            asm.CPY(FIRST_MONSTER_INDEX, asm.IMM8),
            asm.BLT("GAME"),
            asm.A16(),
            asm.LDA(enemy_ids, asm.ABS_Y),
            asm.CMP(self.enemy_id, asm.IMM16),
            asm.A8(),                               # (keeps the zero flag)
            asm.BEQ("STAR_EATER"),
            "GAME",
            asm.LDA(spell, asm.ABS),
            asm.CMP(0xff, asm.IMM8),
            asm.BNE("KEEP"),
            asm.RTL(),

            "STAR_EATER",
            asm.LDA(spell, asm.ABS),
            asm.CMP(0xff, asm.IMM8),
            asm.BNE("SPELL"),
            asm.STA(last_spell, asm.ABS_Y),
            asm.STA(spell_attacker, asm.ABS_Y),     # (no attacker: no answer)
            asm.RTL(),
            "SPELL",
            asm.CPX(FIRST_MONSTER_INDEX, asm.IMM8),
            asm.BLT("KEEP"),
            asm.LDA(attack_kind, asm.DIR),
            asm.LSR(),
            asm.LDA(spell, asm.ABS),
            asm.BCC("KEEP"),                        # (its turn's: kept, as any other hit)
            asm.RTL(),
            "KEEP",
            asm.STA(last_spell, asm.ABS_Y),
            asm.TXA(),
            asm.STA(spell_attacker, asm.ABS_Y),
            asm.RTL(),
        ]
        answers = Write(Bank.F0, src, "star eater: the spell it was last hit with")
        Reserve(SPELL_START, SPELL_END, "the spell a target was last hit with", asm.NOP()).write(
            asm.JSL(answers.start_address_snes))

    def flash_mod(self):
        # flash, as the tools' other attacks, is not to hit characters (a flag of its data: "abort
        # on characters", which takes the characters out of an attack's targets). that does not
        # hold for star eater
        # x = the attacker. 8 bit a, x and y
        ABORT_START, ABORT_END = 0x25905, 0x2590a       # lda $ba / bpl / stz $b8
        target_flags, character_targets, enemy_ids = 0xba, 0xb8, 0x33a8
        FIRST_ENEMY = 8
        assert Read(ABORT_START, ABORT_END) == [0xa5, target_flags, 0x10, 0x02, 0x64, character_targets]
        abort = Write(Bank.F0, [
            asm.LDA(target_flags, asm.DIR),
            asm.BPL("RETURN"),                  # not abort on characters
            asm.CPX(FIRST_ENEMY, asm.IMM8),
            asm.BLT("ABORT"),
            asm.A16(),
            asm.LDA(enemy_ids, asm.ABS_X),
            asm.CMP(self.enemy_id, asm.IMM16),
            asm.A8(),
            asm.BEQ("NO_ABORT"),
            "ABORT",
            asm.STZ(character_targets, asm.DIR),
            "NO_ABORT",
            asm.LDA(target_flags, asm.DIR),
            "RETURN",
            asm.RTL(),
        ], "star eater: flash on characters")
        Reserve(ABORT_START, ABORT_END, "star eater: abort on characters", asm.NOP()).write(
            asm.JSL(abort.start_address_snes))

    def _target_effect(self, effect, src, name):
        # a special effect for each target an attack hits: y = the target. 8 bit a, x and y
        # (bank c2 has little room: the code is in bank f0)
        TARGET_EFFECTS = 0x23dcd
        NOTHING = 0x388c
        pointer = TARGET_EFFECTS + effect * 2
        assert Read(pointer, pointer + 1) == list(NOTHING.to_bytes(2, "little")), "the effect is in use"
        code = Write(Bank.F0, src + [asm.RTL()], f"star eater: {name}")
        space = Write(Bank.C2, [
            asm.JSL(code.start_address_snes),
            asm.RTS(),
        ], f"star eater: {name} call")
        Reserve(pointer, pointer + 1, f"star eater: {name} pointer").write(
            list((space.start_address & 0xffff).to_bytes(2, "little")))

    def effects_mod(self):
        from data.spell_names import name_id
        # judgment and starburst: the damage is set for each target, and nothing changes it (as
        # blow fish's 1000). with the console's multiplier, by long addresses (the battle's data
        # bank is 7e, where these addresses are ram)
        MULTIPLICAND, MULTIPLIER, PRODUCT = 0x4202, 0x4203, 0x4216
        RANDOM_TABLE, random_index = 0xc0fd00, 0xbe     # the battle's random numbers, and its index in them
        hp, damage_modifiers, damage = 0x3bf4, 0x3414, 0x11b0
        vulnerable_2, vulnerable_3 = 0x331d, 0x3330     # status bytes 2 and 3: not protected from
        set_2, set_3 = 0x3dd5, 0x3de8                   # statuses to set, and to take off (a word for two bytes)
        clear_12, clear_34 = 0x3dfc, 0x3e10
        part, low = 0xee, 0xef                          # (scratch bytes)
        ATTACK_DATA_SIZE = 14
        dispel = ABILITY_DATA_START + name_id[self.DISPEL] * ATTACK_DATA_SIZE + self.STATUS_BYTE
        dispelled = Read(dispel, dispel + 3)

        def random():
            return [
                asm.INC(random_index, asm.DIR),
                asm.LDX(random_index, asm.DIR),
                asm.LDA(RANDOM_TABLE, asm.LNG_X),
            ]
        def product():                                  # a * the multiplicand
            return [asm.STA(MULTIPLIER, asm.LNG)] + [asm.NOP() for _ in range(4)]     # (8 cycles)

        # judgment: a third to two thirds of the target's hp, at random for each
        self._target_effect(self.JUDGMENT_EFFECT, [
            asm.STZ(damage_modifiers, asm.ABS),
            *random(),
            "RANGE",
            asm.CMP(self.JUDGMENT_RANGE, asm.IMM8),
            asm.BLT("PART"),
            asm.SBC(self.JUDGMENT_RANGE, asm.IMM8),
            asm.BRA("RANGE"),
            "PART",
            asm.CLC(),
            asm.ADC(self.JUDGMENT_LEAST, asm.IMM8),
            asm.STA(part, asm.DIR),
            asm.STA(MULTIPLICAND, asm.LNG),
            asm.LDA(hp, asm.ABS_Y),                     # hp's low byte * the part: its high byte
            *product(),
            asm.LDA(PRODUCT + 1, asm.LNG),
            asm.STA(low, asm.DIR),
            asm.LDA(hp + 1, asm.ABS_Y),                 # hp's high byte * the part
            *product(),
            asm.A16(),
            asm.LDA(low, asm.DIR),
            asm.AND(0x00ff, asm.IMM16),
            asm.CLC(),
            asm.ADC(PRODUCT, asm.LNG),
            asm.STA(damage, asm.ABS),
            asm.A8(),
        ], "judgment")

        # starburst: 1200 to 3200. it takes off what dispel does, and sets sleep and slow 1 time
        # in 3 each, unless the target is protected (slow is then not among what is taken off)
        self._target_effect(self.STARBURST_EFFECT, [
            asm.STZ(damage_modifiers, asm.ABS),
            asm.LDA(self.STARBURST_STEP, asm.IMM8),
            asm.STA(MULTIPLICAND, asm.LNG),
            *random(),
            *product(),
            asm.A16(),
            asm.LDA(PRODUCT, asm.LNG),
            asm.LSR(), asm.LSR(), asm.LSR(), asm.LSR(),
            asm.CLC(),
            asm.ADC(self.STARBURST_LEAST, asm.IMM16),
            asm.STA(damage, asm.ABS),
            asm.LDA(dispelled[0] | (dispelled[1] << 8), asm.IMM16),
            asm.ORA(clear_12, asm.ABS_Y),
            asm.STA(clear_12, asm.ABS_Y),
            asm.LDA(dispelled[2] | (dispelled[3] << 8), asm.IMM16),
            asm.ORA(clear_34, asm.ABS_Y),
            asm.STA(clear_34, asm.ABS_Y),
            asm.A8(),
            *random(),
            asm.CMP(self.ONE_IN_THREE, asm.IMM8),
            asm.BGE("NO_SLEEP"),
            asm.LDA(self.SLEEP, asm.IMM8),
            asm.AND(vulnerable_2, asm.ABS_Y),
            asm.ORA(set_2, asm.ABS_Y),
            asm.STA(set_2, asm.ABS_Y),
            "NO_SLEEP",
            *random(),
            asm.CMP(self.ONE_IN_THREE, asm.IMM8),
            asm.BGE("NO_SLOW"),
            asm.LDA(self.SLOW, asm.IMM8),
            asm.AND(vulnerable_3, asm.ABS_Y),
            asm.BEQ("NO_SLOW"),
            asm.ORA(set_3, asm.ABS_Y),
            asm.STA(set_3, asm.ABS_Y),
            asm.LDA(clear_34, asm.ABS_Y),
            asm.AND(~self.SLOW & 0xff, asm.IMM8),
            asm.STA(clear_34, asm.ABS_Y),
            "NO_SLOW",
        ], "starburst")
