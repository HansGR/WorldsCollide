from memory.space import Bank, Reserve, Write, Read
import instruction.asm as asm
import graphics.shrimp as shrimp

from final_boss.final_boss import FinalBoss, ABILITY_DATA_START, PALETTES, PALETTE_SIZE, CHANCE, VULNERABLE

ATTACK_ANIMATIONS, ATTACK_ANIMATION_SIZE = 0x107fb2, 14     # layers' animations (3 words), their palettes (3 bytes), ...
PALETTE_COLORS = PALETTE_SIZE // 2

class UncleUlty(FinalBoss):
    # ultros (the one with all his tentacles), giant. he is 5 levels above final kefka and a fifth
    # faster, absorbs water, and has water where kefka had bolt
    #
    #   Havoc Wing  Tentacle, with the looks and sound of the tentacle attack
    #   HyperDrive  Ink Blast: black, and blinds
    #   Goner       Gumbo: he shows a shrimp before it, and it blinds
    #   Revenger    Imp Sonata: the imp spell on the whole party
    NAME = "Uncle Ulty"
    SKETCH = "Special"                 # sketched: his special
    LEVELS = 5
    HP = 1.1                                # more than final kefka's, up to the most an enemy can have

    ULTROS = "Ultros 2"                     # 1 is the head in the river, the others have the tentacles
    SHADOW_COLOR, SHADOW_ROWS = 1, range(64)
    LOWER = 32                              # pixels: his sprite is 94 high, and clear of the boxes at the top

    ABILITY_NAMES = {
        "HyperDrive"    : "Ink Blast",
        "Goner"         : "Gumbo",
        "Revenger"      : "Imp Sonata",
    }
    GONER_TEXT = "Gwee-hee-hee...<wait 60 frames><end>"
    GONER_TEXT_2 = "It's my special recipe!<wait 60 frames><end>"   # (a line holds some 32 letters)
    SECOND_TEXT = 0x12                      # a line of vargas which goner_text_mod empties
    IMP_SONATA_HIT_RATE = 110

    WATER = 0x80                            # element
    DARK = 0x01                             # status (first byte): blind
    MUDDLE_BYTE, MUDDLE = 1, 0x20           # status (second byte)
    GUMBO_MUDDLE_HIT_RATE = 65

    # tsunami, where final kefka has fallen one: water on the whole party with the looks of
    # cleansweep, and each one it hits is an imp or slow, one of the two: the other if they are
    # protected from the one chosen (runningshoes protect from slow, a ribbon from both)
    TSUNAMI = "Confusion"                   # an attack no script, sketch, control or rage uses
    TSUNAMI_NAME = "Tsunami"
    TSUNAMI_POWER = 100                     # cleansweep has 50, el nino 61
    TSUNAMI_EFFECT = 0x46                   # a special effect that does nothing in the game (gumbo's muddle has 0x45)
    MAGIC_DEFENSE = 0.9                     # of final kefka's
    ATTACKER = 0x47                         # target: who hit him last
    IMP_BYTE, IMP, SLOW_BYTE, SLOW = 0, 0x20, 2, 0x04      # statuses (byte, bit)
    POWER_BYTE, EFFECT_BYTE = 6, 9          # in an attack's data

    # he grabs one of the party as the tentacles do. when his own timer is past GRAB_TIME and he
    # holds no one: seize, on one who is slow, or entwine (slow on all) if no one is. the one he
    # holds is out of the battle and drained, and is let go (discard) when the timer is past
    # HOLD_TIME. each of these starts the timer again, and is an action more: his turn goes on
    GRAB_TIME, HOLD_TIME = 8, 10            # (a unit of the timer is about 2 seconds)
    SEIZING_VARIABLE, SEIZING_BIT = 36, 7   # the game sets it while he holds someone
    BIT_SET, BIT_CLEAR, TIMER_ABOVE, HAS_STATUS, LACKS_STATUS = 0x14, 0x15, 0x0b, 0x08, 0x09     # script conditions
    AT_LEAST, TURN = 0x0d, 2                # condition: a script variable is at least; the variable for his turns above 53% hp
    ONE_IN_THREE, ONE_IN_TWO = 85, 128      # of 256
    THROW, TRIDENT = 0x01, 30               # a script's item command: thrown, not used; the item
    SLOW_STATUS = 18                        # a status's number: 16 to 23 are the third byte's
    CHARACTERS, DEFAULT = [0x48, 0x49, 0x4a, 0x4b], 0x47    # targets: each of the party, the attack's own
    RESET_TIMER = (0x00, 0x00)              # a script's misc command
    DRAIN_POWER = 96                        # of the drain of the one he holds: 6 times the game's 16
    SEIZED_AT = (112, 38)                   # where the one he holds is on the screen: on the tentacle he holds up

    def enemies_mod(self, enemies):
        ulty = self.enemy(enemies)
        ulty.name = self.NAME
        ulty.special_name = "Tentacle"              # was Havoc Wing
        ulty.hp = min(round(ulty.hp * self.HP), 2 ** 16 - 1)
        ulty.absorb_elements |= self.WATER
        ulty.magic_defense = round(ulty.magic_defense * self.MAGIC_DEFENSE)

    def scripts_mod(self, scripts):
        # (his battle program is written out in final_boss/README.md: keep it up to date with this)
        import data.enemy_script_commands as ai_instr
        from data.spell_names import name_id

        special, train, revenger, nothing = (name_id[name] for name in ["Special", "Train", "Revenger", "Nothing"])
        clean_sweep = name_id["CleanSweep"]
        script = scripts.get_script(self.ENEMY)

        # he says two lines before goner
        goner_text = ai_instr.Message(140)
        said = [index for index, instruction in enumerate(script.instructions) if instruction == goner_text]
        assert len(said) == 2
        for index in reversed(said):
            script.insert(index + 1, ai_instr.Message(self.SECOND_TEXT))

        # tsunami where final kefka has fallen one, at the start of his turns above 53% hp
        script.replace(ai_instr.Spell(name_id["Fallen One"]), ai_instr.Spell(name_id[self.TSUNAMI]))
        # and below 13% hp, where he has meteor
        script.replace(ai_instr.Spell(name_id["Meteor"]), ai_instr.Spell(name_id[self.TSUNAMI]))
        # hit below 17% hp: ink blast twice, on who hit him, where final kefka has nothing, battle or ultima
        ink_blast = ai_instr.Spell(name_id["HyperDrive"])
        script.replace(ai_instr.RandomAttack(nothing, name_id["Battle"], name_id["Ultima"]),
                       [ink_blast, ai_instr.SetTarget(self.ATTACKER), ink_blast])

        # seize, entwine and discard: blocks above his turns, read every turn. each ends on a
        # condition that is never true, after what it does: the turn goes on with what follows
        def extra(conditions, *commands):
            return ([ai_instr.If(*condition) for condition in conditions] + list(commands)
                    + [ai_instr.Misc(*self.RESET_TIMER), ai_instr.If(CHANCE, 0, 0), ai_instr.EndIf()])
        seizing = (self.BIT_SET, self.SEIZING_VARIABLE, self.SEIZING_BIT)
        not_seizing = (self.BIT_CLEAR, self.SEIZING_VARIABLE, self.SEIZING_BIT)
        grab = (self.TIMER_ABOVE, self.GRAB_TIME, 0)
        blocks = extra([seizing, (self.TIMER_ABOVE, self.HOLD_TIME, 0)], ai_instr.Spell(name_id["Discard"]))
        # (what a block does is done after all the blocks of the turn are read: the timer has not
        # started again for the blocks after it. so only one of them is true in a turn: the
        # seize of the first one who is slow, or entwine if none is)
        not_slow = [(self.LACKS_STATUS, character, self.SLOW_STATUS) for character in self.CHARACTERS]
        for index, character in enumerate(self.CHARACTERS):
            blocks += extra([not_seizing, grab] + not_slow[:index] + [(self.HAS_STATUS, character, self.SLOW_STATUS)],
                            ai_instr.Spell(name_id["Seize"]))      # (its target is the one the last condition is true of)
        blocks += extra([not_seizing, grab] + not_slow, ai_instr.SetTarget(self.DEFAULT), ai_instr.Spell(name_id["Entwine"]))
        first_turn = script.instructions.index(ai_instr.EndIf())
        script.insert(first_turn + 1, blocks)

        # above 53% hp, his last turn
        script.replace(ai_instr.RandomAttack(name_id["Bolt 3"], nothing, special),
                       ai_instr.RandomAttack(clean_sweep, nothing, special))

        # and el nino where train was, in the turn with fire 3
        script.replace(ai_instr.RandomAttack(name_id["Fire 3"], train, special),
                       ai_instr.RandomAttack(name_id["Fire 3"], name_id["El Nino"], special))
        # in the turn with ice 3 he throws a trident where train was. a throw is a command of
        # its own, which a choice of three attacks cannot hold: that turn is three blocks, one
        # for each (1 in 3, then 1 in 2, then what is left), above the turns before it. the
        # turns' block ends by saying that this turn is next (TURN = 1), each of the three that
        # the turns after it are (2), and those, a block of their own, that it starts again (0)
        instructions = script.instructions
        ice = instructions.index(ai_instr.RandomAttack(name_id["Ice 3"], train, special))
        end = instructions.index(ai_instr.EndMainLoop())
        start = max(index for index in range(ice) if instructions[index] == ai_instr.EndIf()) + 1
        before, after = instructions[start : ice - 1], instructions[ice + 2 : end]
        assert instructions[ice - 1] == instructions[ice + 1] == ai_instr.EndTurn() and ice < end
        assert not any(instruction == ai_instr.EndIf() for instruction in after)
        def turn(number):
            return ai_instr.If(self.AT_LEAST, self.TURN, number)
        def next_turn(number):
            return ai_instr.Arithmetic(self.TURN, number)
        trident = ai_instr.RandomItem(self.THROW, self.TRIDENT, self.TRIDENT)
        instructions[start : end] = (
            [turn(2)] + after + [next_turn(0), ai_instr.EndIf()]
            + [turn(1), ai_instr.If(CHANCE, self.ONE_IN_THREE, 0), next_turn(2), trident, ai_instr.EndIf()]
            + [turn(1), ai_instr.If(CHANCE, self.ONE_IN_TWO, 0), next_turn(2), ai_instr.Spell(name_id["Ice 3"]), ai_instr.EndIf()]
            + [turn(1), next_turn(2), ai_instr.Spell(special), ai_instr.EndIf()]
            + before + [next_turn(1)])

        # at 53% hp and below, the turns after goner
        script.replace(ai_instr.RandomAttack(special, train, revenger),      # (revenger is imp sonata)
                       ai_instr.RandomAttack(special, clean_sweep, revenger))
        script.replace(ai_instr.RandomAttack(train, special, revenger),
                       ai_instr.RandomAttack(name_id["Water Edge"], special, revenger))

    def data_mod(self, data):
        from data.spell_names import name_id
        from data.ability_data import AbilityData

        self.rename_abilities(data, self.ABILITY_NAMES)
        self.party_status_attack_mod(data, "Imp", self.IMP_SONATA_HIT_RATE)

        # ink blast and the gumbo blind whoever they do not kill
        STATUS1 = 10
        for attack in ("HyperDrive", "Goner"):
            status = ABILITY_DATA_START + name_id[attack] * AbilityData.DATA_SIZE + STATUS1
            data.rom.set_bytes(status, [data.rom.get_bytes(status, 1)[0] | self.DARK])

        # and the gumbo may muddle them, as his lv.3 muddle did
        self.status_chance_mod(data, name_id["Goner"], self.MUDDLE_BYTE, self.MUDDLE, self.GUMBO_MUDDLE_HIT_RATE)

        # tsunami: cleansweep's data (water, the whole party) with more power
        tsunami = self.new_attack_mod(data, name_id[self.TSUNAMI], name_id["CleanSweep"], self.TSUNAMI_NAME)
        data.rom.set_bytes(tsunami + self.POWER_BYTE, [self.TSUNAMI_POWER])
        data.rom.set_bytes(tsunami + self.EFFECT_BYTE, [self.TSUNAMI_EFFECT])       # (tsunami_statuses_mod)

        self.goner_text_mod(data, self.GONER_TEXT, room = True)
        data.dialogs.set_single_line_battle_text(self.SECOND_TEXT, self.GONER_TEXT_2)

    def battle_mod(self):
        from data.bosses import name_enemy
        from data.spell_names import name_id

        self.giant_sprite_mod(name_enemy[self.ULTROS], self.SHADOW_COLOR, self.SHADOW_ROWS, self.LOWER)
        self.chance_condition_mod()             # (a script condition that is never true, for seize, entwine and discard)
        self.special_attack_animation_mod(name_id["Tentacle"])
        self.goner_sprite_mod(shrimp.pixels(), shrimp.palette())
        self.tsunami_statuses_mod()
        self.seized_position_mod()
        self.seize_drain_mod()
        self.ink_blast_mod(name_id["HyperDrive"])
        self.gumbo_mod(name_id["Goner"])

    def tsunami_statuses_mod(self):
        # tsunami's special effect, for each target it hits: imp or slow, 1 time in 2 each, and
        # the other one if the target is protected from the one chosen
        # y = the target. 8 bit a, x and y
        TARGET_EFFECTS, STRIKE_EFFECTS = 0x23dcd, 0x242e1
        NOTHING, NOTHING_FOR_STRIKE = 0x388c, 0x3e8a
        RANDOM = 0x4b5a                     # a = 0 to 255
        can_be_imp, can_be_slow = VULNERABLE[self.IMP_BYTE], VULNERABLE[self.SLOW_BYTE]
        set_imp, set_slow = 0x3dd4, 0x3de8  # statuses to set, first and third bytes

        pointer = TARGET_EFFECTS + self.TSUNAMI_EFFECT * 2
        assert Read(pointer, pointer + 1) == list(NOTHING.to_bytes(2, "little")), "the effect is in use"
        pointer_for_strike = STRIKE_EFFECTS + self.TSUNAMI_EFFECT * 2
        assert Read(pointer_for_strike, pointer_for_strike + 1) == list(NOTHING_FOR_STRIKE.to_bytes(2, "little"))

        # (bank c2 has little room: the choice is made there, and the rest is in f0)
        src = [
            asm.CMP(0x80, asm.IMM8),
            asm.BGE("SLOW_FIRST"),
            asm.LDA(can_be_imp, asm.ABS_Y),
            asm.AND(self.IMP, asm.IMM8),
            asm.BNE("IMP"),
            "SLOW",
            asm.LDA(can_be_slow, asm.ABS_Y),
            asm.AND(self.SLOW, asm.IMM8),
            asm.ORA(set_slow, asm.ABS_Y),
            asm.STA(set_slow, asm.ABS_Y),
            asm.RTL(),
            "SLOW_FIRST",
            asm.LDA(can_be_slow, asm.ABS_Y),
            asm.AND(self.SLOW, asm.IMM8),
            asm.BNE("SLOW"),
            "IMP",
            asm.LDA(can_be_imp, asm.ABS_Y),
            asm.AND(self.IMP, asm.IMM8),
            asm.ORA(set_imp, asm.ABS_Y),
            asm.STA(set_imp, asm.ABS_Y),
            asm.RTL(),
        ]
        statuses = Write(Bank.F0, src, "uncle ulty: tsunami's imp or slow")
        space = Write(Bank.C2, [
            asm.JSR(RANDOM, asm.ABS),
            asm.JSL(statuses.start_address_snes),
            asm.RTS(),
        ], "uncle ulty: tsunami's imp or slow choice")
        Reserve(pointer, pointer + 1, "tsunami's imp or slow pointer").write(
            list((space.start_address & 0xffff).to_bytes(2, "little")))

    def seize_drain_mod(self):
        # the drain of the one a monster holds has a power of 16 (about 64 a tick): his has
        # DRAIN_POWER. for any other monster (the tentacles of figaro castle) it is as it was
        # C2/51B2, the command that drains: x = the holder. 8 bit a, x and y
        POWER_START, POWER_END = 0x251c1, 0x251c8       # lda #$10 / sta $11af (its level) / sta $11a6 (its power)
        level, power, enemy_ids = 0x11af, 0x11a6, 0x33a8
        game = Read(POWER_START, POWER_END)
        assert game == [0xa9, 0x10, 0x8d, 0xaf, 0x11, 0x8d, 0xa6, 0x11]
        src = [
            game,
            asm.A16(),
            asm.LDA(enemy_ids, asm.ABS_X),
            asm.CMP(self.enemy_id, asm.IMM16),
            asm.A8(),                               # (keeps the zero flag)
            asm.BNE("RETURN"),
            asm.LDA(self.DRAIN_POWER, asm.IMM8),
            asm.STA(power, asm.ABS),
            "RETURN",
            asm.RTL(),
        ]
        space = Write(Bank.F0, src, "uncle ulty: the drain of the one he holds")
        Reserve(POWER_START, POWER_END, "seize drain power", asm.NOP()).write(
            asm.JSL(space.start_address_snes),
        )

    def seized_position_mod(self):
        # where the one he holds is. seize's animation puts its target at the middle of the
        # monster and 48 pixels up (C2/B331: the animation's place, which is fine for a tentacle).
        # he is 128 pixels wide, and they would be behind him: with him they are on the tentacle
        # he holds up. for any other monster (the tentacles of figaro castle) it is as it was
        # 16 bit a, y = the character's sprite data. data bank $7e
        PLACE_START, PLACE_END = 0x2b34a, 0x2b35c       # ldx $7af6 ... sta $61b9,y
        animation, place_x, place_y = 0x7af6, 0x6f7e, 0x6f80
        character_x, character_y = 0x61b7, 0x61b9
        first_enemy_id = 0x2001                         # the enemy in the formation's first place

        game = Read(PLACE_START, PLACE_END)
        assert game == [0xae, 0xf6, 0x7a, 0xbd, 0x7e, 0x6f, 0x99, 0xb7, 0x61, 0xbd, 0x80, 0x6f, 0x38, 0xe9, 0x30, 0x00, 0x99, 0xb9, 0x61]
        x, y = self.SEIZED_AT
        src = [
            asm.LDA(first_enemy_id, asm.ABS),
            asm.CMP(self.enemy_id, asm.IMM16),
            asm.BEQ("HIS"),
            game,
            asm.RTL(),
            "HIS",
            asm.LDA(x, asm.IMM16),
            asm.STA(character_x, asm.ABS_Y),
            asm.LDA(y, asm.IMM16),
            asm.STA(character_y, asm.ABS_Y),
            asm.RTL(),
        ]
        space = Write(Bank.F0, src, "uncle ulty: where the one he holds is")
        Reserve(PLACE_START, PLACE_END, "seized character's place", asm.NOP()).write(
            asm.JSL(space.start_address_snes),
        )

    def _palette(self, palette):
        address = PALETTES + palette * PALETTE_SIZE
        data = Read(address, address + PALETTE_SIZE - 1)
        return [data[index * 2] | (data[index * 2 + 1] << 8) for index in range(PALETTE_COLORS)]

    def ink_blast_mod(self, hyperdrive):
        # hyperdrive, which only final kefka has, in ink: the palettes of its animation's layers, with
        # every color as dark as it was bright and a little blue
        def ink(color):
            red, green, blue = color & 0x1f, (color >> 5) & 0x1f, (color >> 10) & 0x1f
            brightness = (red + green + blue) / 3
            return round(brightness * 0.30) | (round(brightness * 0.28) << 5) | (round(brightness * 0.42) << 10)

        animation = ATTACK_ANIMATIONS + hyperdrive * ATTACK_ANIMATION_SIZE
        LAYERS, LAYER_PALETTES = 3, 6
        for layer in range(LAYERS):
            layer_animation = Read(animation + layer * 2, animation + layer * 2 + 1)
            if layer_animation == [0xff, 0xff]:
                continue
            palette = Read(animation + LAYER_PALETTES + layer, animation + LAYER_PALETTES + layer)[0]
            ink_palette = self.add_palette([ink(color) for color in self._palette(palette)])

            space = Reserve(animation + LAYER_PALETTES + layer, animation + LAYER_PALETTES + layer, "ink blast palette")
            space.write(ink_palette)


    def gumbo_mod(self, goner):
        # goner, which only final kefka has, in blue and black for red: the palette of its streaks
        # (red and blue change places), and what its animation script does to the colors of the
        # background and of the monster
        def blue(color):
            return (color >> 10) & 0x1f | (color & 0x03e0) | ((color & 0x1f) << 10)
        self.goner_colors_mod(goner, blue, (
            ("b6 61", "b6 c1"),             # the background turns red: blue
            ("b6 31", "b6 c1"),             # then to purple: stays blue
            ("b6 81", "b6 21"),             # then to blue: black
            ("b6 91 b6 21", "b6 31 b6 c1"), # and back to red: blue
            ("b9 60", "b9 c0"),             # the monster turns red: blue
            ("bc 61", "bc c1"),
            ("b6 8f bc 8f", "b6 2f bc 2f"), # both go dark
        ))
