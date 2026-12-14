import graphics.negarapa as negarapa_sprite
import graphics.skull as skull

from memory.space import Reserve, Read

from final_boss.final_boss import FinalBoss, ABILITY_DATA_START

class Negarapa(FinalBoss):
    # nerapa, giant: death on a clock. her looks are those a later release of the game gave nerapa,
    # brought down to this game's pixels and nerapa's own colors (graphics/negarapa.py): her sprite
    # in this game is hard to make out at this size.
    #
    # she starts as nerapa does, with condemned on each of the
    # party, and her attacks are those that kill outright or take a part of the hp there is, with
    # nerapa's fire. final kefka's stats; she absorbs fire as nerapa does, and is weak to ice and pearl
    #
    #   Havoc Wing  Demon Whip, with the sound of a flail and a red line
    #   Goner       Last Rites: it also sets condemned
    NAME = "Negarapa"
    HINT_PRONOUN = "her"
    SKETCH = "Special"                 # sketched: demon whip
    NERAPA = "Nerapa"
    SPECIAL_NAME = "Demon Whip"
    SCALE = (1, 1)                          # her sprite (graphics/negarapa.py) is 66x112 pixels: as it is. taller, her head would be behind the boxes at the top
    LOWER, RIGHT = 16, 20                   # pixels: clear of the boxes at the top, and not at the far left of the enemies' side
    SKULL_MOVE = (1, 0)                     # the skull: 16 pixels left of the laughing head's place, by her knee

    FIRE, ICE, PEARL = 0x01, 0x02, 0x20     # elements

    ABILITY_NAMES = {
        "Goner"     : "Last Rites",
    }
    # nerapa's one line in the game, before last rites. the box holds 32 letters: it is said in two
    # texts, the second in the place of one of vargas's that the randomizer never shows
    GONER_TEXT = "Mwa-ha-ha... You think...<wait 30 frames><end>"
    GONER_TEXT_2, GONER_TEXT_2_ID = "...I'm going to let you escape?<wait 60 frames><end>", 0x12
    GONER_TEXT_ID = 140
    CONDEMNED = "Condemned"
    CHARACTERS = [0x48, 0x49, 0x4a, 0x4b]   # targets: each of the party (condemned is for one)
    ATTACKER = 0x47                         # target: who hit her last
    NOT_CHARGING, HIT = 0x15, 0x05          # script conditions
    HEAD, CHARGING_VARIABLE = 0x0a, 0x00    # the animation of the laughing head; the script variable with the "charging" bits
    COUNTERS = ["Special", "Battle", "Nothing"]
    # calmness: the special attack of sleep (kefka's last tier): a blow that does no damage and
    # kills, dodged as a blow is and stopped by protection from death. an attack of her own, in
    # the place of one nothing of hers uses, shown as sleep's is
    CALMNESS, CALMNESS_NAME, CALMNESS_SOURCE, SLEEP = "Confusion", "Calmness", "Tentacle", "Sleep"
    ONE_TARGET = 0x41                       # an attack's targets
    FLAGS1_BYTE, FLAGS3_BYTE, POWER_BYTE, FLAGS4_BYTE, HIT_RATE_BYTE, STATUS_1_BYTE = 2, 4, 6, 7, 8, 10
    MISS_IF_DEATH_PROTECTED, NOT_DODGED, NO_DAMAGE, DEATH = 0x02, 0x20, 0x01, 0x80
    BLOW_HIT_RATE = 100                     # the hit rate of the enemies' own blows
    # where condemned counts from, in her battle: this, plus 0 to 10, plus the target's stamina / 4.
    # 20 on average: the 14 characters' stamina is 19 (strago) to 46 (umaro), 30.5 on average,
    # and a quarter of it (rounded down) 7.2, so it starts from 20 - 5 - 7
    CONDEMNED_COUNT, CONDEMNED_COUNT_RANGE, CONDEMNED_STAMINA_SHIFT = 8, 11, 2
    HP_BELOW, SELF = 0x06, 0x36             # script condition, and its target
    KEFKA_LAST_PHASE, LAST_PHASE = 13, 25   # percent of the most hp
    KEFKA_SECOND_PHASE, SECOND_PHASE = 53, 60

    # demon whip: the blow a monster's special attack is shown with is one of a table (8 bytes
    # each: byte 3 the picture of the hit, byte 4 its palette, byte 6 its sound). one that no
    # monster uses becomes hers: a line across its target (0) in red (0x35), and the sound of the
    # flail (0x5b)
    SPECIAL_ATTACK_GRAPHICS, SPECIAL_GRAPHICS_DATA, SPECIAL_GRAPHIC_SIZE = 0xf37c0, 0x2ce6e8, 8
    ENEMIES = 384
    WHIP_GRAPHIC = 29
    WHIP = [0x41, 0x41, 0x00, 0x00, 0x35, 0x00, 0x5b, 0x00]

    STATUS_2_BYTE, CONDEMNED_STATUS = 11, 0x01      # in an attack's data
    EFFECT_BYTE, LAST_RITES_EFFECT = 9, 0x46        # a special effect nothing has

    def enemies_mod(self, enemies):
        self.nerapa = enemies.get_enemy(self.NERAPA)
        self.sleep = enemies.get_enemy(self.SLEEP)
        negarapa = self.enemy(enemies)
        negarapa.name = self.NAME
        negarapa.special_name = self.SPECIAL_NAME
        negarapa.absorb_elements |= self.FIRE
        negarapa.weak_elements |= self.ICE | self.PEARL

    def scripts_mod(self, scripts):
        # (her battle program is written out in final_boss/README.md: keep it up to date with this)
        import data.enemy_script_commands as ai_instr
        from data.spell_names import name_id

        battle, special, train, revenger, nothing = (
            name_id[name] for name in ["Battle", "Special", "Train", "Revenger", "Nothing"])
        fire, s_cross, demi, quartr, doom, x_zone, roulette, merton, flare = (name_id[name] for name in [
            "Fire 3", "S. Cross", "Demi", "Quartr", "Doom", "X-Zone", "Roulette", "Merton", "Flare"])
        condemned = name_id[self.CONDEMNED]
        script = scripts.get_script(self.ENEMY)
        instructions = script.instructions

        def condemn():
            return [instruction for character in self.CHARACTERS
                    for instruction in (ai_instr.SetTarget(character), ai_instr.Spell(condemned))]

        # her first turn (where the battle's first turn is known, once): condemned on each of the party
        first_turn = instructions.index(ai_instr.EndIf())
        script.insert(first_turn, condemn() + [ai_instr.EndTurn()])

        # above 53% hp: six turns, as final kefka has after fallen one (which she does not have)
        instructions = script.instructions
        fallen_one = instructions.index(ai_instr.Spell(name_id["Fallen One"]))
        end = instructions.index(ai_instr.EndMainLoop())
        assert isinstance(instructions[fallen_one - 1], ai_instr.SetTarget)
        instructions[fallen_one - 1:end] = [
            ai_instr.RandomAttack(fire, s_cross, special),
            ai_instr.EndTurn(),
            ai_instr.RandomAttack(battle, demi, nothing),
            ai_instr.EndTurn(),
            ai_instr.RandomAttack(fire, doom, special),
            ai_instr.EndTurn(),
            ai_instr.RandomAttack(battle, roulette, nothing),
            ai_instr.EndTurn(),
            ai_instr.RandomAttack(s_cross, demi, special),
            ai_instr.EndTurn(),
            ai_instr.RandomAttack(battle, doom, nothing),
        ]

        # at 53% hp and below, the turns after goner (last rites)
        script.replace(ai_instr.RandomAttack(special, train, revenger),
                       ai_instr.RandomAttack(quartr, fire, x_zone))
        script.replace(ai_instr.RandomAttack(special, nothing, nothing),
                       ai_instr.RandomAttack(special, doom, nothing))
        script.replace(ai_instr.RandomAttack(train, special, revenger),
                       ai_instr.RandomAttack(merton, quartr, battle))
        script.replace(ai_instr.RandomAttack(special, special, nothing),
                       ai_instr.RandomAttack(flare, nothing, nothing))

        # her last stage: flare star (fire on the whole party, by level) where kefka has meteor
        script.replace(ai_instr.Spell(name_id["Meteor"]), ai_instr.Spell(name_id["Flare Star"]))

        # her stages are from 60% and from 25% hp, where final kefka's are from 53% and 13%
        # (the two tests of her hp in her turns, the last stage first: percentages of her most, here)
        instructions = script.instructions
        end = instructions.index(ai_instr.EndMainLoop())
        phases = [index for index in range(end) if isinstance(instructions[index], ai_instr.If)
                  and instructions[index]()[1:3] == [self.HP_BELOW, self.SELF]]
        assert [instructions[index]()[3] for index in phases] == [self.KEFKA_LAST_PHASE, self.KEFKA_SECOND_PHASE]
        instructions[phases[0]] = ai_instr.If(self.HP_BELOW, self.SELF, self.LAST_PHASE)
        instructions[phases[1]] = ai_instr.If(self.HP_BELOW, self.SELF, self.SECOND_PHASE)

        # the second half of what she says before last rites, after the first (both times it is said)
        instructions = script.instructions
        said = [index for index, instruction in enumerate(instructions) if instruction == ai_instr.Message(self.GONER_TEXT_ID)]
        assert len(said) == 2
        for index in reversed(said):
            script.insert(index + 1, [ai_instr.Message(self.GONER_TEXT_2_ID)])

        # no turn of charging up: the skull appears and last rites follows in the same turn, and
        # she is never "charging" (which is when her counters are skipped, as final kefka's are from
        # the head to the turn after goner): she answers every hit
        instructions = script.instructions
        end = instructions.index(ai_instr.EndMainLoop())
        heads = [index for index in range(end) if instructions[index] == ai_instr.Animate(self.HEAD, 0x01, 0x00)]
        assert len(heads) == 2 and all(instructions[index + 1] == ai_instr.EndTurn() for index in heads)
        charging = [index for index in range(end) if isinstance(instructions[index], ai_instr.Bits)
                    and instructions[index]()[2] == self.CHARGING_VARIABLE]
        assert len(charging) == 6
        for index in sorted(charging + [index + 1 for index in heads], reverse = True):
            del instructions[index]

        # hit: below 17% hp two of hers, where final kefka has nothing, battle or ultima. at any other hp one of
        # her counters on who hit her: in the place of his below 49% hp, and (the last of what she
        # does when she is hit, under the same conditions as kefka's own) above that, where he
        # does nothing
        calmness = name_id[self.CALMNESS]
        script.replace(ai_instr.RandomAttack(nothing, battle, name_id["Ultima"]),
                       [ai_instr.RandomAttack(doom, calmness, special), ai_instr.SetTarget(self.ATTACKER),
                        ai_instr.RandomAttack(doom, special, battle)])
        counter = ai_instr.RandomAttack(*(name_id[name] for name in self.COUNTERS))
        script.replace(ai_instr.RandomAttack(nothing, battle, name_id["HyperDrive"]), counter)
        script.insert(len(script.instructions) - 1, [
            ai_instr.EndIf(),
            ai_instr.If(self.NOT_CHARGING, 0x00, 0x00),
            ai_instr.If(self.HIT, 0x00, 0x00),
            ai_instr.SetTarget(self.ATTACKER),
            counter,
        ])

    def data_mod(self, data):
        from data.spell_names import name_id
        from data.ability_data import AbilityData

        self.rename_abilities(data, self.ABILITY_NAMES)
        self.goner_text_mod(data, self.GONER_TEXT, room = True)
        data.dialogs.set_single_line_battle_text(self.GONER_TEXT_2_ID, self.GONER_TEXT_2)

        # last rites: goner also sets condemned on those it hits
        # (by its special effect, last_rites_mod: not on one who is protected from instant death,
        # whose count would end in a doom that misses)
        effect = ABILITY_DATA_START + name_id["Goner"] * AbilityData.DATA_SIZE + self.EFFECT_BYTE
        assert data.rom.get_bytes(effect, 1)[0] == 0xff, "the attack has a special effect"
        data.rom.set_bytes(effect, [self.LAST_RITES_EFFECT])

        # calmness
        calmness = self.new_attack_mod(data, name_id[self.CALMNESS], name_id[self.CALMNESS_SOURCE], self.CALMNESS_NAME)
        def flags(byte, on = 0, off = 0):
            data.rom.set_bytes(calmness + byte, [(data.rom.get_bytes(calmness + byte, 1)[0] | on) & ~off & 0xff])
        data.rom.set_bytes(calmness, [self.ONE_TARGET])
        flags(self.FLAGS1_BYTE, on = self.MISS_IF_DEATH_PROTECTED)
        flags(self.FLAGS3_BYTE, off = self.NOT_DODGED)
        flags(self.FLAGS4_BYTE, on = self.NO_DAMAGE)
        flags(self.STATUS_1_BYTE, on = self.DEATH)
        data.rom.set_bytes(calmness + self.POWER_BYTE, [0])
        data.rom.set_bytes(calmness + self.HIT_RATE_BYTE, [self.BLOW_HIT_RATE])

    def battle_mod(self):
        self.giant_sprite_mod(self.nerapa, pixels = negarapa_sprite.pixels(), palette = negarapa_sprite.palette(),
                              scale = self.SCALE, lower = self.LOWER, right = self.RIGHT)

        # the party is condemned when she dies, more often than not
        self.no_counters_in_final_death_mod()
        self.condemned_count_mod()
        self.last_rites_mod()

        # demon whip
        used = Read(self.SPECIAL_ATTACK_GRAPHICS, self.SPECIAL_ATTACK_GRAPHICS + self.ENEMIES - 1)
        assert self.WHIP_GRAPHIC not in used, "a monster's special attack is shown with it"
        graphic = self.SPECIAL_GRAPHICS_DATA + self.WHIP_GRAPHIC * self.SPECIAL_GRAPHIC_SIZE
        Reserve(graphic, graphic + self.SPECIAL_GRAPHIC_SIZE - 1, "demon whip graphic").write(self.WHIP)
        special = self.SPECIAL_ATTACK_GRAPHICS + self.enemy_id
        Reserve(special, special, "final kefka special attack graphic").write(self.WHIP_GRAPHIC)

        # calmness is shown as sleep's special attack is
        from data.spell_names import name_id
        self.attack_special_animation_mod(name_id[self.CALMNESS], self.sleep)

        # she charges up before last rites as final kefka does before goner, and his laughing head
        # is a skull with skin hanging off it: his head in other colors, with a few details
        self.goner_sprite_mod(skull.pixels(), skull.palette(), self.SKULL_MOVE)

    def last_rites_mod(self):
        # last rites' special effect, for each target hit: condemned, unless the target is
        # protected from instant death (as the condemned attack itself misses them) or from the
        # status, or is condemned already: setting the status again starts its count again,
        # which gave one whose count was low a new, higher one
        # y = the target. 8 bit a, x and y
        from memory.space import Bank, Write
        import instruction.asm as asm
        TARGET_EFFECTS = 0x23dcd
        NOTHING = 0x388c
        relic_effects, death_protection = 0x3aa1, 0x04
        vulnerable, status_to_set = 0x331d, 0x3dd5      # the second status byte: not protected from, to set
        status = 0x3ee5                                 # and as it is now

        pointer = TARGET_EFFECTS + self.LAST_RITES_EFFECT * 2
        assert Read(pointer, pointer + 1) == list(NOTHING.to_bytes(2, "little")), "the effect is in use"
        condemn = Write(Bank.F0, [
            asm.LDA(relic_effects, asm.ABS_Y),
            asm.AND(death_protection, asm.IMM8),
            asm.BNE("DONE"),
            asm.LDA(status, asm.ABS_Y),
            asm.AND(self.CONDEMNED_STATUS, asm.IMM8),
            asm.BNE("DONE"),                        # (condemned already: the count goes on as it is)
            asm.LDA(self.CONDEMNED_STATUS, asm.IMM8),
            asm.AND(vulnerable, asm.ABS_Y),
            asm.ORA(status_to_set, asm.ABS_Y),
            asm.STA(status_to_set, asm.ABS_Y),
            "DONE",
            asm.RTL(),
        ], "negarapa: last rites condemns")
        space = Write(Bank.C2, [
            asm.JSL(condemn.start_address_snes),
            asm.RTS(),
        ], "negarapa: last rites condemns call")
        Reserve(pointer, pointer + 1, "negarapa: last rites effect pointer").write(
            list((space.start_address & 0xffff).to_bytes(2, "little")))

    def condemned_count_mod(self):
        # where condemned counts from. the game's is 81 - (the attacker's level + a number below
        # that level), and 20 at the least: at her level of 71 it is 20 for everyone, every time,
        # and the whole party's counts run out within a second of each other. in her battle it is
        # 8 + (0 to 10) + the target's stamina / 4: for each of the party a number of its own,
        # 20 on average, and more with more stamina.
        # a count is about 2 seconds, and haste and slow change how fast it runs, as they did.
        # in any other battle it is the game's
        # x = the one condemned. 8 bit a, x and y
        from memory.space import Bank, Reserve, Write, Read
        import instruction.asm as asm
        COUNT_START, COUNT_END = 0x209b4, 0x209c9       # up to where the count is stored
        RANDOM = 0x4b65                                 # 0 to a - 1
        level, enemy_ids, stamina = 0x11af, 0x33a8, 0x3b40
        first_enemy = 8
        scratch = 0xee

        original = Read(COUNT_START, COUNT_END)
        assert original[:6] == [0xad, 0xaf, 0x11, 0x20, 0x65, 0x4b], "lda $11af / jsr $4b65"
        rest = original[6:]                             # from the random number to the count, in a

        def hers(yes):
            # (the zero flag after it: this is her battle. a is as it was)
            return [
                asm.PHA(),
                asm.A16(),
                asm.LDA(enemy_ids + first_enemy, asm.ABS),  # the battle's first monster
                asm.CMP(self.enemy_id, asm.IMM16),
                asm.A8(),                                   # (keeps the zero flag)
                asm.BEQ(yes),
                asm.PLA(),
            ]
        before = Write(Bank.F0, hers("HERS") + [
            asm.LDA(level, asm.ABS),
            asm.RTL(),
            "HERS",
            asm.PLA(),
            asm.LDA(self.CONDEMNED_COUNT_RANGE, asm.IMM8),
            asm.RTL(),
        ], "negarapa: condemned count, the range")
        after = Write(Bank.F0, hers("HERS") + [
            rest,
            asm.RTL(),
            "HERS",
            asm.PLA(),
            asm.CLC(),
            asm.ADC(self.CONDEMNED_COUNT + 1, asm.IMM8),    # (the count shown is one less than the one kept)
            asm.STA(scratch, asm.DIR),
            asm.LDA(stamina, asm.ABS_X),
        ] + [asm.LSR()] * self.CONDEMNED_STAMINA_SHIFT + [
            asm.CLC(),
            asm.ADC(scratch, asm.DIR),
            asm.RTL(),
        ], "negarapa: condemned count")
        space = Reserve(COUNT_START, COUNT_END, "condemned count", asm.NOP())
        space.write(
            asm.JSL(before.start_address_snes),
            asm.JSR(RANDOM, asm.ABS),
            asm.JSL(after.start_address_snes),
        )
