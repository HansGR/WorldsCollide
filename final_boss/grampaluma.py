from final_boss.final_boss import FinalBoss, HELPERS, HELPER_ENEMY, CHANCE, ABILITY_DATA_START

class Grampaluma(FinalBoss):
    HELPER_ENEMIES = (HELPER_ENEMY,)        # (of the final battle, as he is: ability scaling treats them as it does him)
    # dadaluma, giant, with what dadaluma does in zozo added to final kefka's script (a prototype:
    # his stats and attacks are final kefka's)
    #
    #   he calls in two chromefists when his timer is above 30 and both are dead or gone, as
    #   dadaluma does his iron fists. they are not in the battle at its start
    #   once, below 25% hp: x-potion, x-potion or potion three times, and safe
    #   once, when he has been hit by fight four times: he throws a wing edge
    #   once, when he has been hit by magic four times: he throws a mithril knife and jumps
    #
    #   Havoc Wing  Tiger Claw
    #   HyperDrive  Eye Gouge: a weak blow that blinds, with the looks of gold bear's gouge
    #   Goner       Chi Shock: it also saps
    #   Revenger    Time Warp: slow 2 on the whole party and haste for every enemy
    #   Fallen One  (he does not have it, and his first turn is the first of his turns)
    #   and sweep (a weak blow that saps and starts its target's wait to act over) and throat jab
    #   (a weak blow that mutes, with the looks of gigantos's throat jab), attacks of their own
    #
    # a chromefist is an iron fist in chrome with 3500 hp: each turn it throws a dirk or attacks
    # twice, one as likely as the other
    NAME = "Grampaluma"
    SKETCH = "Special"                 # sketched: tiger claw
    SPEED = 1.2                             # a fifth faster than final kefka, at his level
    VIGOR = 0.8                             # and a fifth less strong (a monster's vigor is the power of its blows)

    DADALUMA = "Dadaluma"
    HELPER = "Scrapper"                     # the highest of the enemies with the iron fist's looks: his stats
    HELPER_LOOKS = "Iron Fist"
    HELPER_NAME = "ChromeFist"
    HELPER_HP = 3500
    HELPER_LEVEL, HELPER_VIGOR, HELPER_EVADE = 38, 14, 60       # the scrapper's are 34, 10 and 120

    SPECIAL_NAME = "Tiger Claw"             # was havoc wing
    ABILITY_NAMES = {
        "Goner"         : "Chi Shock",
        "Revenger"      : "Time Warp",
        "HyperDrive"    : "Eye Gouge",
    }
    GONER_TEXT = "Friends! Lovely to see you.<wait 60 frames><end>"
    SWEEP = "Confusion"                     # an attack no script, sketch, control or rage uses: his sweep
    TIME_WARP_HIT_RATE = 150                # slow 2's

    POWER_BYTE, SWEEP_POWER = 6, 0.67       # in an attack's data; sweep has this much of tentacle's power (it is there to interrupt)
    THROAT_JAB = "Clear"                    # another attack nothing uses: his throat jab
    JAB_POWER = 0.33                        # of tentacle's power: eye gouge and throat jab
    EFFECT_BYTE, SWEEP_EFFECT = 9, 0x46     # a special effect that does nothing in the game (time warp has 0x45)
    DARK_BYTE, DARK, MUTE_BYTE, MUTE = 10, 0x01, 11, 0x08   # the first and second status bytes: blind, mute
    EYE_GOUGE_LOOKS, THROAT_JAB_LOOKS = "Gold Bear", "Gigantos"     # their specials are gouge and throat jab
    ONE_TARGET = 0x41                       # an attack's targets (its first byte): one, of the other side
    POISON, FIRE = 0x08, 0x01               # elements: his weaknesses
    SEIZURE_BYTE, SEIZURE = 11, 0x40        # in an attack's data: the second status byte (sap)
    HASTE_BYTE, HASTE = 2, 0x08             # the third status byte
    FLAGS1_BYTE, PHYSICAL = 2, 0x01         # in an attack's data: a blow (missed by the vanished) or magic
    FLAGS3_BYTE, SURE_HIT = 4, 0x20         # can not be dodged (and so is not rolled against an image)
    HIT_RATE_BYTE, BLOW_HIT_RATE = 8, 100   # the hit rate of the enemies' own blows

    # dadaluma is 88x56 pixels, and he 107x68: 1.21 times that (the most that fit the 128 pixels
    # of a formation's graphics is 1.43 times). the monsters of the formation share 16x16 tiles of
    # graphics: he has the top 14x10, and the chromefists 6x6 each under him
    HEIGHT = 68
    TILES = (14, 10)
    HELPER_TILES = (6, 6)

    # on the screen, (x, y) in steps of 8 pixels: he is clear of the boxes at the top
    POSITION = (2, 8)
    HELPER_POSITIONS = [(15, 5), (15, 12)]

    CALL_TIME = 30                          # he calls them when they are gone and his timer is above this
    CALL_ANIMATION = 3
    WHISTLE = 0xb8                          # sound effect
    HEAL_HP = 25                            # percent (data/enemy_script_custom_commands.py)
    HITS = 4                                # by the fight command, before the wing edge
    MAGIC_HITS = 4                          # by magic, before the mithril knife and the jump

    # script variables: 0 and 0x24 are final kefka's. below 0x24 they are the battle's, from it each monster's own
    FLAGS, HEALED, THROWN, JUMPED = 0x01, 0, 1, 2       # a variable and three of its bits
    HIT_COUNT, MAGIC_HIT_COUNT = 0x03, 0x02

    SELF, RANDOM_CHARACTER, DEFAULT = 0x36, 0x44, 0x47      # targets (the last: the attack's own)
    SHADOW_EDGE = 0x67                      # an attack value for a script: he throws a shadow edge (scripts_mod)
    USE, THROW = 0x00, 0x01
    FIGHT, MAGIC, X_MAGIC = 0x00, 0x02, 0x17    # commands
    JUMP_COMMAND = 0x16

    def enemies_mod(self, enemies):
        grampaluma = self.enemy(enemies)
        grampaluma.name = self.NAME
        grampaluma.special_name = self.SPECIAL_NAME
        grampaluma.speed = min(round(grampaluma.speed * self.SPEED), 2 ** 8 - 1)
        grampaluma.vigor = round(grampaluma.vigor * self.VIGOR)
        # weak to poison as dadaluma is: final kefka takes no damage from it. (he is still protected
        # from the poison status)
        grampaluma.immune_elements &= ~self.POISON
        grampaluma.weak_elements |= self.POISON | self.FIRE
        assert grampaluma.status_immunities.poison and not grampaluma.absorb_elements & self.POISON
        # for time warp: an enemy protected from slow or haste is protected from both
        grampaluma.status_immunities.haste = 0
        grampaluma.status_immunities.reflect = 0        # (his own rflect, when he is hit below 17% hp)
        grampaluma.status_immunities.image = 0          # (his own shadow edge)
        grampaluma.status_immunities.slow = 0

        self.eye_gouge_looks, self.throat_jab_looks = (enemies.get_enemy(name) for name in (self.EYE_GOUGE_LOOKS, self.THROAT_JAB_LOOKS))
        self.iron_fist_id = enemies.get_enemy(self.HELPER_LOOKS)
        helper = self.helper_enemy_mod(enemies, enemies.get_enemy(self.HELPER), self.HELPER_NAME)
        helper.hp = self.HELPER_HP
        helper.level = self.HELPER_LEVEL
        helper.vigor = self.HELPER_VIGOR
        helper.evasion = self.HELPER_EVADE
        helper.status_immunities.haste = 0
        helper.status_immunities.slow = 0
        self.helpers_mod(enemies, HELPER_ENEMY, self.HELPER_POSITIONS, self.POSITION)

    def scripts_mod(self, scripts):
        # (his battle program is written out in final_boss/README.md: keep it up to date with this)
        import data.enemy_script_commands as ai_instr
        from data.spell_names import name_id
        from data.item_names import name_id as item_id

        SET, CLEAR = 0x01, 0x02             # ai_instr.Bits
        ADD = ai_instr.Arithmetic.ADD
        battle = ai_instr.Spell(name_id["Battle"])

        # a script is blocks which end with EndIf or the end of the script: each turn, from the top,
        # the first block whose conditions are all true is what the monster does, and the turn ends
        # with the block (or at an EndTurn in it, after which the block goes on the turn it is
        # reached again). a block with no condition is always true.

        # the chromefists: a dirk, or else two attacks
        scripts.scripts[HELPER_ENEMY].instructions = [
            ai_instr.If(CHANCE, 128, 0x00),
            ai_instr.SetTarget(self.RANDOM_CHARACTER),
            ai_instr.RandomItem(self.THROW, item_id["Dirk"], item_id["Dirk"]),
            ai_instr.EndIf(),
            battle,
            battle,
            ai_instr.EndMainLoop(),
            ai_instr.EndScript(),
        ]

        # what dadaluma does: blocks before final kefka's, after his entrance, tested every turn. a
        # block which ends a turn also has final kefka's script start over (with fallen one), so
        # each of these ends with a condition that is never true: what is before it is done, and the
        # turn goes on with final kefka's script where it was
        never = ai_instr.If(CHANCE, 0, 0x00)
        call = [
            ai_instr.If(0x0b, self.CALL_TIME, 0x00),    # if his timer is above this
            ai_instr.Misc(0x00, 0x00),                  # reset his timer
            ai_instr.If(0x12, HELPERS, 0x00),           # if the helpers are dead or not in the battle
            ai_instr.Animate(0x09, 0x40, self.WHISTLE),     # he whistles, as dadaluma does
            ai_instr.ChangeEnemies(self.CALL_ANIMATION, 0x00, HELPERS),     # bring them in
            never,
            ai_instr.EndIf(),
        ]
        heal_and_throw = [
            ai_instr.If(0x06, self.SELF, self.HEAL_HP), # if his hp are below this
            ai_instr.If(0x15, self.FLAGS, self.HEALED), # and he has not done this
            ai_instr.SetTarget(self.SELF),
            ai_instr.RandomItem(self.USE, item_id["X-Potion"], item_id["Potion"]),  # 2 in 3 the first
            ai_instr.RandomItem(self.USE, item_id["X-Potion"], item_id["Potion"]),
            ai_instr.RandomItem(self.USE, item_id["X-Potion"], item_id["Potion"]),
            ai_instr.Spell(name_id["Safe"]),
            ai_instr.Bits(SET, self.FLAGS, self.HEALED),
            never,
            ai_instr.EndIf(),

            ai_instr.If(0x0d, self.HIT_COUNT, self.HITS),   # if he has been hit this many times
            ai_instr.If(0x15, self.FLAGS, self.THROWN),     # and he has not done this
            ai_instr.SetTarget(self.RANDOM_CHARACTER),
            ai_instr.RandomItem(self.THROW, item_id["Wing Edge"], item_id["Wing Edge"]),
            ai_instr.Bits(SET, self.FLAGS, self.THROWN),
            never,
            ai_instr.EndIf(),

            # (this one ends the turn: he is in the air. his turns then start with their first)
            ai_instr.If(0x0d, self.MAGIC_HIT_COUNT, self.MAGIC_HITS),   # if he has been hit by magic this many times
            ai_instr.If(0x15, self.FLAGS, self.JUMPED),                 # and he has not done this
            ai_instr.SetTarget(self.RANDOM_CHARACTER),
            ai_instr.RandomItem(self.THROW, item_id["MithrilKnife"], item_id["MithrilKnife"]),
            ai_instr.SetTarget(self.RANDOM_CHARACTER),
            ai_instr.RandomCommand(self.JUMP_COMMAND, self.JUMP_COMMAND, self.JUMP_COMMAND),
            ai_instr.Bits(SET, self.FLAGS, self.JUMPED),
            ai_instr.EndIf(),
        ]

        script = scripts.get_script(self.ENEMY)
        instructions = script.instructions

        # his attacks. a script can choose JUMP and THROW (a mithril knife) as it does its attacks
        # and a shadow edge, with an attack value of its own
        from data.enemy_script_custom_commands import JUMP, THROW
        JUMP_COMMAND, THROW_COMMAND = 0x16, 0x08
        SHADOW_EDGE = self.SHADOW_EDGE
        scripts.enemy_script_custom_commands.command_attacks_mod({
            JUMP        : (JUMP_COMMAND, 0),
            THROW       : (THROW_COMMAND, item_id["MithrilKnife"]),
            SHADOW_EDGE : (THROW_COMMAND, item_id["Shadow Edge"]),
        })
        special, train, revenger, nothing = (name_id[name] for name in ["Special", "Train", "Revenger", "Nothing"])
        sweep, eye_gouge, throat_jab, fight = name_id[self.SWEEP], name_id["HyperDrive"], name_id[self.THROAT_JAB], name_id["Battle"]

        # above 53% hp: six turns, with no fallen one before them
        fallen_one = instructions.index(ai_instr.Spell(name_id["Fallen One"]))
        assert isinstance(instructions[fallen_one - 1], ai_instr.SetTarget) and instructions[fallen_one + 1] == ai_instr.EndTurn()
        del instructions[fallen_one - 1:fallen_one + 2]
        battle_turn = ai_instr.RandomAttack(fight, nothing, special)
        for turn in ((fight, eye_gouge, sweep), (fight, sweep, special), (fight, eye_gouge, special)):
            instructions[instructions.index(battle_turn)] = ai_instr.RandomAttack(*turn)
        script.replace(ai_instr.RandomAttack(name_id["Fire 3"], train, special),
                       ai_instr.RandomAttack(THROW, throat_jab, special))
        script.replace(ai_instr.RandomAttack(name_id["Ice 3"], train, special),
                       ai_instr.RandomAttack(eye_gouge, throat_jab, sweep))
        script.replace(ai_instr.RandomAttack(name_id["Bolt 3"], nothing, special),
                       ai_instr.RandomAttack(sweep, throat_jab, special))

        # at 53% hp and below, the two turns after goner (chi shock; revenger is time warp)
        script.replace(ai_instr.RandomAttack(special, train, revenger),
                       ai_instr.RandomAttack(special, THROW, revenger))
        script.replace(ai_instr.RandomAttack(special, nothing, nothing),
                       ai_instr.RandomAttack(sweep, eye_gouge, throat_jab))
        script.replace(ai_instr.RandomAttack(train, special, revenger),
                       ai_instr.RandomAttack(fight, special, JUMP))
        script.replace(ai_instr.RandomAttack(special, special, nothing),
                       ai_instr.RandomAttack(THROW, sweep, fight))

        # below 13% hp, where final kefka has meteor: a mithril knife for one of the party at
        # random, then one of a jump, another knife or a shadow edge (which gives him an image)
        meteor = instructions.index(ai_instr.Spell(name_id["Meteor"]))
        assert isinstance(instructions[meteor - 1], ai_instr.SetTarget)
        instructions[meteor - 1:meteor + 1] = [
            ai_instr.SetTarget(self.RANDOM_CHARACTER), ai_instr.Spell(THROW),
            ai_instr.SetTarget(self.DEFAULT), ai_instr.RandomAttack(JUMP, THROW, SHADOW_EDGE),     # (the edge is for himself)
        ]

        # hit below 17% hp: a shadow edge or rflect (each for himself: the target named there is
        # each attack's own) or time warp, where final kefka has nothing, battle or ultima
        script.replace(ai_instr.RandomAttack(nothing, fight, name_id["Ultima"]),
                       ai_instr.RandomAttack(SHADOW_EDGE, revenger, name_id["Rflect"]))

        # hit below 49% hp: time warp where final kefka has hyperdrive
        script.replace(ai_instr.RandomAttack(nothing, fight, name_id["HyperDrive"]),
                       ai_instr.RandomAttack(nothing, fight, revenger))

        # his first turn is one of his own: final kefka's entrance is a turn (a block which ends
        # it), and with a condition that is never true at its end the turn goes on
        entrance_end = instructions.index(ai_instr.EndIf())
        script.insert(entrance_end, [never])

        entrance_end = instructions.index(ai_instr.EndIf())
        script.insert(entrance_end + 1, call + heal_and_throw)

        # hit by fight: one more hit (and then what final kefka's script does when he is hit)
        counters = instructions.index(ai_instr.EndIf(), instructions.index(ai_instr.EndMainLoop()))
        script.insert(counters + 1, [                   # after what he does when he dies
            ai_instr.If(0x01, self.FIGHT, self.FIGHT),
            ai_instr.Arithmetic(self.HIT_COUNT, ADD | 1),
            never,
            ai_instr.EndIf(),
            ai_instr.If(0x01, self.MAGIC, self.X_MAGIC),
            ai_instr.Arithmetic(self.MAGIC_HIT_COUNT, ADD | 1),
            never,
            ai_instr.EndIf(),
        ])

    def data_mod(self, data):
        from data.spell_names import name_id
        from data.ability_data import AbilityData

        self.rename_abilities(data, self.ABILITY_NAMES)
        self.goner_text_mod(data, self.GONER_TEXT)

        # chi shock also saps
        status = ABILITY_DATA_START + name_id["Goner"] * AbilityData.DATA_SIZE + self.SEIZURE_BYTE
        data.rom.set_bytes(status, [data.rom.get_bytes(status, 1)[0] | self.SEIZURE])

        # time warp: slow 2 on the whole party, and haste for every enemy
        self.party_status_attack_mod(data, "Slow 2", self.TIME_WARP_HIT_RATE)
        self.party_statuses_mod(data, name_id["Revenger"], self.HASTE_BYTE, self.HASTE)

        # sweep, dadaluma's special: tentacle's data (the enemies' one attack that is a blow), which
        # saps, as magic: no element, not reflected and never dodged, so it goes through an image
        # and hits one who is vanished (which ends that, as any magic does)
        sweep = self.new_attack_mod(data, name_id[self.SWEEP], name_id["Tentacle"], "Sweep")
        status = sweep + self.SEIZURE_BYTE
        data.rom.set_bytes(status, [data.rom.get_bytes(status, 1)[0] | self.SEIZURE])
        data.rom.set_bytes(sweep, [self.ONE_TARGET])
        power = sweep + self.POWER_BYTE
        tentacle_power = data.rom.get_bytes(power, 1)[0]
        data.rom.set_bytes(power, [round(tentacle_power * self.SWEEP_POWER)])
        data.rom.set_bytes(sweep + self.EFFECT_BYTE, [self.SWEEP_EFFECT])       # (sweep_wait_mod)
        flags = sweep + self.FLAGS1_BYTE
        data.rom.set_bytes(flags, [data.rom.get_bytes(flags, 1)[0] & ~self.PHYSICAL & 0xff])

        # eye gouge and throat jab: weaker blows on one character, which blind and mute. eye gouge
        # is in hyperdrive's place (only the final boss has it, and he does not), throat jab in
        # clear's, which nothing uses
        for attack, name, status_byte, status in ((name_id["HyperDrive"], None, self.DARK_BYTE, self.DARK),
                                                  (name_id[self.THROAT_JAB], "Throat Jab", self.MUTE_BYTE, self.MUTE)):
            if name is None:    # (its name is one of ABILITY_NAMES)
                blow = ABILITY_DATA_START + attack * AbilityData.DATA_SIZE
                data.rom.set_bytes(blow, data.rom.get_bytes(ABILITY_DATA_START + name_id["Tentacle"] * AbilityData.DATA_SIZE, AbilityData.DATA_SIZE))
            else:
                blow = self.new_attack_mod(data, attack, name_id["Tentacle"], name)
            data.rom.set_bytes(blow, [self.ONE_TARGET])
            data.rom.set_bytes(blow + self.POWER_BYTE, [round(tentacle_power * self.JAB_POWER)])
            data.rom.set_bytes(blow + status_byte, [data.rom.get_bytes(blow + status_byte, 1)[0] | status])
            # blows as a monster's own are: dodged, taken by an image, and missing the vanished
            # (tentacle can not be dodged, and has no hit rate of its own)
            flags = blow + self.FLAGS3_BYTE
            data.rom.set_bytes(flags, [data.rom.get_bytes(flags, 1)[0] & ~self.SURE_HIT & 0xff])
            data.rom.set_bytes(blow + self.HIT_RATE_BYTE, [self.BLOW_HIT_RATE])

    def sweep_wait_mod(self):
        # sweep's special effect, for each character it hits: what they were about to do is
        # dropped, their wait to act starts over, and if they were choosing what to do their menu
        # is closed. it is what the game does to one who is no longer controlled (C2/0783: it
        # flags the entity to leave the queues of what is to be done and to have its wait start
        # over, which the battle's loop then does, C2/0977 and C2/0A0F)
        # y = the target. 8 bit a, x and y
        from memory.space import Bank, Reserve, Write, Read
        import instruction.asm as asm
        TARGET_EFFECTS, STRIKE_EFFECTS = 0x23dcd, 0x242e1
        NOTHING, NOTHING_FOR_STRIKE = 0x388c, 0x3e8a
        FIRST_ENEMY = 8
        START_OVER = 0x0783                 # for the entity in x

        pointer = TARGET_EFFECTS + self.SWEEP_EFFECT * 2
        assert Read(pointer, pointer + 1) == list(NOTHING.to_bytes(2, "little")), "the effect is in use"
        pointer_for_strike = STRIKE_EFFECTS + self.SWEEP_EFFECT * 2
        assert Read(pointer_for_strike, pointer_for_strike + 1) == list(NOTHING_FOR_STRIKE.to_bytes(2, "little"))
        src = [
            asm.CPY(FIRST_ENEMY, asm.IMM8),
            asm.BGE("RETURN"),
            asm.PHX(),
            asm.TYX(),
            asm.JSR(START_OVER, asm.ABS),
            asm.PLX(),
            "RETURN",
            asm.RTS(),
        ]
        space = Write(Bank.C2, src, "grampaluma: sweep starts the wait over")
        Reserve(pointer, pointer + 1, "sweep's effect pointer").write(list((space.start_address & 0xffff).to_bytes(2, "little")))

    @staticmethod
    def chrome(palette):
        # a palette in chrome: its colors by their brightness as dark greys with more contrast, a
        # little blue
        CONTRAST, MIDDLE = 1.6, 14
        TINT = (0.94, 0.98, 1.08)
        colors = []
        for red, green, blue in palette:
            brightness = 0.30 * red + 0.59 * green + 0.11 * blue
            grey = MIDDLE + (brightness - MIDDLE) * CONTRAST
            colors.append(tuple(min(max(round(grey * tint), 0), 31) for tint in TINT))
        return colors

    @staticmethod
    def purple_pants(palette):
        # dadaluma's palette with what is red, orange and yellow in it (his pants, and his ornaments)
        # in purple: the strong colors, at the same strength and brightness
        import colorsys
        STRONG, PURPLE = 0.7, 275 / 360
        colors = []
        for color in palette:
            hue, saturation, value = colorsys.rgb_to_hsv(*(component / 31 for component in color))
            if saturation >= STRONG:
                color = tuple(round(component * 31) for component in colorsys.hsv_to_rgb(PURPLE, saturation, value))
            colors.append(color)
        return colors

    def battle_mod(self):
        from data.bosses import name_enemy

        width, height = self.TILES
        dadaluma = name_enemy[self.DADALUMA]
        sprite, _ = self.enemy_sprite(dadaluma)
        self.giant_sprite_mod(dadaluma, scale = (self.HEIGHT, len(sprite)),
                              palette = self.purple_pants(self.monster_palette(dadaluma)))
        self.helper_palette_mod(self.iron_fist_id, self.chrome(self.monster_palette(self.iron_fist_id)))
        self.helpers_layout_mod(self.TILES, self.HELPER_TILES, len(self.HELPER_POSITIONS))
        self.chance_condition_mod()
        from data.spell_names import name_id
        # sweep looks like dadaluma's, eye gouge like gold bear's gouge and throat jab like gigantos's
        self.attack_special_animation_mod({
            name_id[self.SWEEP]         : dadaluma,
            name_id["HyperDrive"]       : self.eye_gouge_looks,
            name_id[self.THROAT_JAB]    : self.throat_jab_looks,
        })
        self.sweep_wait_mod()
        self.jump_mod()
        self.jump_animation_mod()

        # he charges up before chi shock as final kefka does before goner, without the laughing head:
        # it is a picture of nothing
        HEAD_PIXELS, PALETTE_COLORS = 32, 8
        self.goner_sprite_mod([[0] * HEAD_PIXELS for _ in range(HEAD_PIXELS)], [0] * PALETTE_COLORS)
