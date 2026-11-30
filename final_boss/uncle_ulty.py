from memory.space import Bank, Reserve, Write, Read
import instruction.asm as asm
import graphics.shrimp as shrimp

from final_boss.final_boss import FinalBoss, ABILITY_DATA_START, PALETTES, PALETTE_SIZE, CHANCE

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

    # tsunami, where final kefka has fallen one: water on the whole party, and each one it hits
    # is an imp or slow, one of the two
    TSUNAMI = "Confusion"                   # an attack no script, sketch, control or rage uses
    TSUNAMI_NAME = "Tsunami"
    TSUNAMI_POWER = 100                     # cleansweep has 50, el nino 61
    TSUNAMI_EFFECT = 0x46                   # a special effect that does nothing in the game (gumbo's muddle has 0x45)
    IMP_BYTE, IMP, SLOW_BYTE, SLOW = 0, 0x20, 2, 0x04      # statuses (byte, bit)
    ELEMENTS_BYTE, POWER_BYTE = 1, 6        # in an attack's data

    # he grabs one of the party as the tentacles do. when his own timer is past GRAB_TIME and he
    # holds no one: seize, on one who is slow, or entwine (slow on all) if no one is. the one he
    # holds is out of the battle and drained, and is let go (discard) when the timer is past
    # HOLD_TIME. each of these starts the timer again, and is an action more: his turn goes on
    GRAB_TIME, HOLD_TIME = 8, 10            # (a unit of the timer is about 2 seconds)
    SEIZING_VARIABLE, SEIZING_BIT = 36, 7   # the game sets it while he holds someone
    BIT_SET, BIT_CLEAR, TIMER_ABOVE, HAS_STATUS, LACKS_STATUS = 0x14, 0x15, 0x0b, 0x08, 0x09     # script conditions
    SLOW_STATUS = 18                        # a status's number: 16 to 23 are the third byte's
    CHARACTERS, DEFAULT = [0x48, 0x49, 0x4a, 0x4b], 0x47    # targets: each of the party, the attack's own
    RESET_TIMER = (0x00, 0x00)              # a script's misc command
    SEIZED_AT = (112, 38)                   # where the one he holds is on the screen: on the tentacle he holds up

    def enemies_mod(self, enemies):
        ulty = self.enemy(enemies)
        ulty.name = self.NAME
        ulty.special_name = "Tentacle"              # was Havoc Wing
        ulty.hp = min(round(ulty.hp * self.HP), 2 ** 16 - 1)
        ulty.absorb_elements |= self.WATER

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

        # above 53% hp, every other turn (fire 3 and ice 3 stay)
        script.replace(ai_instr.RandomAttack(name_id["Bolt 3"], nothing, special),
                       ai_instr.RandomAttack(clean_sweep, nothing, special))

        # at 53% hp and below, the turns after goner
        script.replace(ai_instr.RandomAttack(special, train, revenger),      # (revenger is imp sonata)
                       ai_instr.RandomAttack(special, clean_sweep, revenger))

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
        tsunami = self.new_attack_mod(data, name_id[self.TSUNAMI], name_id["CleanSweep"], self.TSUNAMI_NAME, animation = False)    # (tsunami_animation_mod)
        data.rom.set_bytes(tsunami + self.POWER_BYTE, [self.TSUNAMI_POWER])
        self.random_status_mod(data, name_id[self.TSUNAMI], [(self.IMP_BYTE, self.IMP), (self.SLOW_BYTE, self.SLOW)] * 4,
                               free_effect = self.TSUNAMI_EFFECT)

        self.goner_text_mod(data, self.GONER_TEXT, room = True)
        data.dialogs.set_single_line_battle_text(self.SECOND_TEXT, self.GONER_TEXT_2)

    def battle_mod(self):
        from data.bosses import name_enemy
        from data.spell_names import name_id

        self.giant_sprite_mod(name_enemy[self.ULTROS], self.SHADOW_COLOR, self.SHADOW_ROWS, self.LOWER)
        self.chance_condition_mod()             # (a script condition that is never true, for seize, entwine and discard)
        self.special_attack_animation_mod(name_id["Tentacle"])
        self.goner_sprite_mod(shrimp.pixels(), shrimp.palette())
        self.tsunami_animation_mod(name_id[self.TSUNAMI])
        self.seized_position_mod()
        self.ink_blast_mod(name_id["HyperDrive"])
        self.gumbo_mod(name_id["Goner"])

    def tsunami_animation_mod(self, tsunami):
        # tsunami looks like the second half of alexandr's summon, the flames over the whole
        # screen, in blue, with cleansweep's sound
        #
        # an attack's animation is up to three layers, each a layer animation (its graphics, 6
        # bytes, and a script). alexandr's flames are his third layer (0x105), whose script first
        # waits while the castle of the other two rises. tsunami has that layer alone, as a layer
        # animation of its own with the wait cut from the script: in the place of 0x173, which
        # only the animation of clear has (an attack nothing uses)
        ALEXANDR, CLEAN_SWEEP = 68, 141
        FLAMES_LAYER, OWN_LAYER, CLEAR = 0x105, 0x173, 164
        LAYER_ANIMATIONS, LAYER_ANIMATION_SIZE = 0x14d000, 6
        SCRIPT_POINTERS, SCRIPTS = 0x11ead8, 0x100000
        ANIMATIONS = 406
        BG3, LAYER_PALETTES, SOUND = 2, 6, 9            # in an attack animation
        NO_LAYER = [0xff, 0xff]

        def word(address):
            data = Read(address, address + 1)
            return data[0] | (data[1] << 8)

        alexandr = Read(ATTACK_ANIMATIONS + ALEXANDR * ATTACK_ANIMATION_SIZE, ATTACK_ANIMATIONS + (ALEXANDR + 1) * ATTACK_ANIMATION_SIZE - 1)
        assert alexandr[BG3 * 2] | (alexandr[BG3 * 2 + 1] << 8) == FLAMES_LAYER
        for animation in range(ANIMATIONS):
            entry = ATTACK_ANIMATIONS + animation * ATTACK_ANIMATION_SIZE
            assert animation == CLEAR or OWN_LAYER not in [word(entry + layer * 2) & 0x7fff for layer in range(3)]

        # the script: its start (how it is drawn, and where: 64 pixels down), then from where the
        # flames begin. before that it moves up and down again and waits 17 steps
        script_address = SCRIPTS + word(SCRIPT_POINTERS + FLAMES_LAYER * 2)
        START = [0x30, 0xa0, 0xc4, 0x40, 0x83, 0x3f, 0x83, 0x3f]
        WAIT = [0x89, 0x0f, 0x83, 0xc1, 0x00, 0x8a, 0x89, 0x0f, 0x83, 0x21, 0x00, 0x8a, 0x89, 0x10, 0x09, 0x8a]
        LOAD_PALETTE, FLAMES_PALETTE = [0x80, 0x2c], 0x76      # the flames' colors are a palette the script loads
        FLAMES = [0xf7, 0xa0, 0xd4, 0x02, 0x04, 0x13, 0x80, 0x38, 0xc4, 0x40]
        ITS_SOUND, THE_ATTACKS_SOUND = [0xc9, 0x12], [0xc9, 0x00]
        script = Read(script_address, script_address + 0x60)
        before = START + WAIT + LOAD_PALETTE + [FLAMES_PALETTE] + FLAMES + ITS_SOUND
        assert script[:len(before)] == before and script[-1] == 0xff
        rest = script[len(before):]

        # the flames' palette with red and blue changed places
        def blue(color):
            return (color >> 10) & 0x1f | (color & 0x03e0) | ((color & 0x1f) << 10)
        palette = self.add_palette([blue(color) for color in self._palette(FLAMES_PALETTE)])

        space = Write(Bank.D0, START + LOAD_PALETTE + [palette] + FLAMES + THE_ATTACKS_SOUND + rest, "uncle ulty: tsunami animation script")

        pointer = SCRIPT_POINTERS + OWN_LAYER * 2
        Reserve(pointer, pointer + 1, "tsunami animation script pointer").write(list((space.start_address & 0xffff).to_bytes(2, "little")))
        graphics = LAYER_ANIMATIONS + OWN_LAYER * LAYER_ANIMATION_SIZE
        flames = LAYER_ANIMATIONS + FLAMES_LAYER * LAYER_ANIMATION_SIZE
        Reserve(graphics, graphics + LAYER_ANIMATION_SIZE - 1, "tsunami layer animation").write(Read(flames, flames + LAYER_ANIMATION_SIZE - 1))

        clean_sweep_sound = Read(ATTACK_ANIMATIONS + CLEAN_SWEEP * ATTACK_ANIMATION_SIZE + SOUND, ATTACK_ANIMATIONS + CLEAN_SWEEP * ATTACK_ANIMATION_SIZE + SOUND)
        entry = (NO_LAYER + NO_LAYER + list(OWN_LAYER.to_bytes(2, "little"))
                 + alexandr[LAYER_PALETTES:SOUND] + clean_sweep_sound + alexandr[SOUND + 1:])
        address = ATTACK_ANIMATIONS + tsunami * ATTACK_ANIMATION_SIZE
        Reserve(address, address + ATTACK_ANIMATION_SIZE - 1, "tsunami animation").write(entry)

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
