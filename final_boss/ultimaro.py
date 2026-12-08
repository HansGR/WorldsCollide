from memory.space import Bank, Reserve, Write, Read
import instruction.asm as asm
import graphics.monster_sprite as monster_sprite
import graphics.green_cherry as green_cherry

from final_boss.final_boss import FinalBoss, VULNERABLE

class Ultimaro(FinalBoss):
    # umaro, giant. he is 5 levels above final kefka and a fifth faster, absorbs ice and is weak to
    # fire and poison as umaro is, and has ice where kefka had fire and bolt. he jumps as umaro does, landing 2 to 4 times as with a
    # dragon horn, and eats a green cherry before u'ghaaaa (goner)
    #
    #   Havoc Wing  Yeti Punch, with the looks of umaro's tackle
    #   HyperDrive  Yeti Blast
    #   Goner       U'ghaaaa
    #   Revenger    Enrager: the bserk spell on the whole party
    #   Fallen One  (ice age in its place: ice 3 on the whole party, which may freeze as n. cross does)
    NAME = "Ultimaro"
    FIRE, BOLT = 0x01, 0x04     # elements
    SKETCH = "Special"                 # sketched: yeti punch
    LEVELS = 5
    SPEED = 1.2

    UMARO = "Umaro"
    SHADOW_COLOR, SHADOW_ROWS = 1, 8        # umaro stands on a shadow, a patch of his outline color

    ABILITY_NAMES = {
        "HyperDrive"    : "Yeti Blast",
        "Goner"         : "U'ghaaaa",
        "Revenger"      : "Enrager",
    }
    GONER_TEXT = "Yeti used a Green Cherry!<wait 60 frames><end>"
    ENRAGER_HIT_RATE = 50       # a third of bserk's: a coin flip for each character, before magic block

    # ice age, where final kefka has fallen one: the power of ice 3 on the whole party with the
    # looks of absolute 0, and after its damage it freezes some of those still alive, never all
    # of them (ice_age_freeze_mod)
    ICE_AGE = "Confusion"       # an attack no script, sketch, control or rage uses
    ICE_AGE_NAME = "Ice Age"
    GONER_TEXT_ID = 140
    SET_STATUS = 0x0b           # a script's misc command: set a status on himself
    REMOVE_STATUS, POISON_STATUS = 0x0c, 2      # misc command: take a status off himself; the status's number
    CHERRY_STATUSES = [22, 21, 19, 17]      # safe, shell, haste, regen (the status's number: 16 to 23 are the third byte's)
    CHERRY_STATUS_NAMES = ["safe", "shell", "haste", "regen"]
    ICE_AGE_EFFECT = 0x45       # a special effect that does nothing in the game
    FROZEN_BYTE, FROZEN = 3, 0x02
    FREEZE_SECOND, FREEZE_THIRD = 85, 171   # of 256 (1 in 3, 2 in 3): the chance ice age freezes the second and the third it takes
    POWER_BYTE, EFFECT_BYTE = 6, 9      # in an attack's data

    def enemies_mod(self, enemies):
        ultimaro = self.enemy(enemies)
        umaro = enemies.enemies[enemies.get_enemy(self.UMARO)]

        ultimaro.name = self.NAME
        ultimaro.special_name = "Yeti Punch"        # was Havoc Wing
        ultimaro.speed = min(round(ultimaro.speed * self.SPEED), 2 ** 8 - 1)
        ultimaro.absorb_elements |= umaro.absorb_elements       # ice
        ultimaro.weak_elements |= umaro.weak_elements           # fire and poison
        ultimaro.immune_elements &= ~umaro.weak_elements        # (final kefka nullifies poison)
        # as with a rage ring on: he absorbs fire and takes nothing from bolt, and poison is his one weakness
        ultimaro.weak_elements &= ~self.FIRE
        ultimaro.absorb_elements |= self.FIRE
        ultimaro.immune_elements |= self.BOLT
        # final kefka is protected from every status: he is not from the green cherry's, nor from
        # slow and seizure (the game takes one of haste and slow, or of regen and seizure, being
        # blocked for both)
        # and he can be poisoned (poison is his weakness): u'ghaaaa cures him of it
        for status in self.CHERRY_STATUS_NAMES + ["slow", "seizure", "poison"]:
            setattr(ultimaro.status_immunities, status, 0)

    def scripts_mod(self, scripts):
        # (his battle program is written out in final_boss/README.md: keep it up to date with this)
        import data.enemy_script_commands as ai_instr
        from data.spell_names import name_id
        from data.enemy_script_custom_commands import JUMP

        # a script can choose JUMP as it does its attacks
        scripts.enemy_script_custom_commands.jump_attack_mod()

        special, train, revenger, nothing, battle = (name_id[name] for name in ["Special", "Train", "Revenger", "Nothing", "Battle"])
        script = scripts.get_script(self.ENEMY)

        # ice age where final kefka has fallen one, at the start of his turns above 53% hp
        script.replace(ai_instr.Spell(name_id["Fallen One"]), ai_instr.Spell(name_id[self.ICE_AGE]))

        # below 13% hp, after u'ghaaaa: n. cross or a jump, where final kefka has meteor
        script.replace(ai_instr.Spell(name_id["Meteor"]), ai_instr.RandomAttack(name_id["N. Cross"], JUMP, JUMP))
        # hit below 17% hp: ice age where final kefka has ultima
        script.replace(ai_instr.RandomAttack(nothing, battle, name_id["Ultima"]),
                       ai_instr.RandomAttack(nothing, battle, name_id[self.ICE_AGE]))

        # the green cherry does for him what it does for umaro (whose script says "power 100 times
        # up" and sets these four on him): safe, shell, haste and regen, each time he eats one
        instructions = script.instructions
        said = [index for index, instruction in enumerate(instructions) if instruction == ai_instr.Message(self.GONER_TEXT_ID)]
        assert len(said) == 2
        for index in reversed(said):
            script.insert(index + 1, [ai_instr.Misc(self.SET_STATUS, status) for status in self.CHERRY_STATUSES])

        # u'ghaaaa takes poison off him: with each one, in his turns
        instructions = script.instructions
        end = instructions.index(ai_instr.EndMainLoop())
        goners = [index for index in range(end) if instructions[index] == ai_instr.Spell(name_id["Goner"])]
        assert len(goners) == 2
        for index in reversed(goners):
            script.insert(index + 1, [ai_instr.Misc(self.REMOVE_STATUS, self.POISON_STATUS)])

        # above 53% hp, every other turn
        script.replace(ai_instr.RandomAttack(name_id["Fire 3"], train, special),
                       ai_instr.RandomAttack(name_id["Storm"], revenger, special))    # (revenger is enrager)
        script.replace(ai_instr.RandomAttack(name_id["Bolt 3"], nothing, special),
                       ai_instr.RandomAttack(name_id["Surge"], battle, special))
        # (train is not his: a blow in its place)
        script.replace(ai_instr.RandomAttack(name_id["Ice 3"], train, special),
                       ai_instr.RandomAttack(name_id["Ice 3"], battle, special))
        # and the turns between them: no turn of his is nothing
        for _ in range(3):
            script.replace(ai_instr.RandomAttack(battle, nothing, special), ai_instr.RandomAttack(battle, battle, special))
        script.replace(ai_instr.RandomAttack(special, nothing, nothing), ai_instr.RandomAttack(special, battle, battle))

        # at 53% hp and below, the turns after goner
        script.replace(ai_instr.RandomAttack(special, train, revenger),      # (revenger is enrager)
                       ai_instr.RandomAttack(special, name_id["Ice 3"], revenger))
        script.replace(ai_instr.RandomAttack(train, special, revenger),
                       ai_instr.RandomAttack(revenger, special, JUMP))
        script.replace(ai_instr.RandomAttack(special, special, nothing),
                       ai_instr.RandomAttack(special, JUMP, battle))

    def data_mod(self, data):
        self.rename_abilities(data, self.ABILITY_NAMES)
        self.party_status_attack_mod(data, "Bserk", self.ENRAGER_HIT_RATE)

        self.goner_text_mod(data, self.GONER_TEXT)

        # ice age
        from data.spell_names import name_id
        from data.ability_data import AbilityData
        from final_boss.final_boss import ABILITY_DATA_START
        absolute_0, ice_3 = name_id["Absolute 0"], name_id["Ice 3"]
        ice_age = self.new_attack_mod(data, name_id[self.ICE_AGE], absolute_0, self.ICE_AGE_NAME)
        power = data.rom.get_bytes(ABILITY_DATA_START + ice_3 * AbilityData.DATA_SIZE + self.POWER_BYTE, 1)
        data.rom.set_bytes(ice_age + self.POWER_BYTE, power)
        data.rom.set_bytes(ice_age + self.EFFECT_BYTE, [self.ICE_AGE_EFFECT])

    def battle_mod(self):
        from data.bosses import name_enemy
        umaro = name_enemy[self.UMARO]

        self.giant_sprite_mod(umaro, self.SHADOW_COLOR, self.SHADOW_ROWS)
        self.special_attack_mod(umaro)
        self.ice_age_freeze_mod()
        self.jump_mod()
        self.jump_animation_mod()
        self.goner_sprite_mod(green_cherry.pixels(), green_cherry.palette())     # he eats a green cherry

        # yeti blast (hyperdrive) is white: each color of its palettes as bright a white as it was bright
        from data.spell_names import name_id
        def white(color):
            red, green, blue = color & 0x1f, (color >> 5) & 0x1f, (color >> 10) & 0x1f
            bright = max(red, green, blue)
            return min(bright + 2, 31) | (min(bright + 2, 31) << 5) | (min(bright + 4, 31) << 10) if bright else 0
        self.attack_colors_mod(name_id["HyperDrive"], white)

        # u'ghaaaa (goner) is purple, then blue for red: blue streaks (red and blue change places),
        # the background turns violet and purple, then blue and stays blue, and he turns blue
        def blue(color):
            return (color >> 10) & 0x1f | (color & 0x03e0) | ((color & 0x1f) << 10)
        self.goner_colors_mod(name_id["Goner"], blue, (
            ("b6 61", "b6 41"),             # the background turns red: less green only. the commands take colors away (or give them back),
                                            # and the final battle's background is gold: without its green it is a red violet
            ("b6 31", "b6 81"),             # then to purple: less red, through purple to blue
            ("b6 91 b6 21", "b6 81 b6 81"), # and back to red: stays blue (after the game's own "then to blue", less red, which is as it was)
            ("b9 60", "b9 c0"),             # the monster turns red: blue
            ("bc 61", "bc c1"),
            ("b6 8f bc 8f", "b6 2f bc 2f"), # both go dark: from blue
        ))

    def ice_age_freeze_mod(self):
        # ice age freezes after its damage is dealt, among the characters who are still alive
        # (frozen ones chosen before the damage, some of whom it then killed, left every survivor
        # frozen). they are taken in a random order: the first is spared, the second is frozen 1
        # time in 3, the third 2 times in 3 and the fourth always. so one alone is never frozen, and
        # there is always one who is not. protection from the status still prevents it.
        #
        # where a strike's damage is applied to its targets' hp (C2/3470: jsr $62ef), and before
        # the statuses to set are: for the attack with ice age's special effect (which has no
        # effect of its own: it marks the attack). 16 bit a, 8 bit x and y there
        APPLY_DAMAGE_CALL, APPLY_DAMAGE = 0x23470, 0x62ef
        RANDOM_TABLE = 0xc0fd00             # the battle's random numbers, and its index in them
        random_index, attack_effect = 0xbe, 0x11a9      # (the effect's number, doubled)
        character_bit, alive_characters, hp = 0x3018, 0x3a74, 0x3bf4
        vulnerable, status_to_set = VULNERABLE[self.FROZEN_BYTE], 0x3de9
        candidates, taken = 0xee, 0xef      # kept, and restored: those not yet taken (a bit each), how many were
        LAST_CHARACTER = 6
        CMP_STACK, SBC_STACK = 0xc3, 0xe3   # cmp n,s / sbc n,s

        assert Read(APPLY_DAMAGE_CALL, APPLY_DAMAGE_CALL + 2) == [0x20] + list(APPLY_DAMAGE.to_bytes(2, "little"))

        def random():
            return [
                asm.INC(random_index, asm.DIR),
                asm.LDX(random_index, asm.DIR),
                asm.LDA(RANDOM_TABLE, asm.LNG_X),
            ]

        src = [
            asm.PHP(),
            asm.AXY8(),
            asm.LDA(attack_effect, asm.ABS),
            asm.CMP(self.ICE_AGE_EFFECT * 2, asm.IMM8),
            asm.BEQ("ICE_AGE"),
            asm.PLP(),
            asm.RTL(),
            "ICE_AGE",
            asm.PHX(),
            asm.PHY(),
            asm.LDA(candidates, asm.DIR),
            asm.PHA(),
            asm.LDA(taken, asm.DIR),
            asm.PHA(),

            # the characters in the battle who have hp left
            asm.STZ(candidates, asm.DIR),
            asm.STZ(taken, asm.DIR),
            asm.LDY(LAST_CHARACTER, asm.IMM8),
            "CHARACTER",
            asm.LDA(character_bit, asm.ABS_Y),
            asm.AND(alive_characters, asm.ABS),
            asm.BEQ("NOT_ONE"),
            asm.LDA(hp, asm.ABS_Y),
            asm.ORA(hp + 1, asm.ABS_Y),
            asm.BEQ("NOT_ONE"),
            asm.LDA(character_bit, asm.ABS_Y),
            asm.TSB(candidates, asm.DIR),
            "NOT_ONE",
            asm.DEY(),
            asm.DEY(),
            asm.BPL("CHARACTER"),

            "NEXT",
            asm.LDX(0x00, asm.IMM8),            # x = how many are left
            asm.LDA(candidates, asm.DIR),
            "COUNT",
            asm.BEQ("COUNTED"),
            asm.LSR(),
            asm.BCC("COUNT"),
            asm.INX(),
            asm.BRA("COUNT"),
            "COUNTED",
            asm.CPX(0x00, asm.IMM8),
            asm.BEQ("DONE"),
            asm.PHX(),
        ] + random() + [
            "MODULO",                           # one of them, at random: a = 0 to (how many) - 1
            CMP_STACK, 0x01,
            asm.BLT("CHOSEN"),
            SBC_STACK, 0x01,
            asm.BRA("MODULO"),
            "CHOSEN",
            asm.PLX(),
            asm.TAX(),
            asm.LDY(0x00, asm.IMM8),
            "FIND",
            asm.LDA(character_bit, asm.ABS_Y),
            asm.BIT(candidates, asm.DIR),
            asm.BEQ("NOT_THIS"),
            asm.DEX(),
            asm.BMI("FOUND"),
            "NOT_THIS",
            asm.INY(),
            asm.INY(),
            asm.BRA("FIND"),
            "FOUND",
            asm.TRB(candidates, asm.DIR),

            asm.INC(taken, asm.DIR),            # the first, second, third or fourth taken
            asm.LDA(taken, asm.DIR),
            asm.CMP(0x02, asm.IMM8),
            asm.BLT("NEXT"),                    # the first: spared
            asm.CMP(0x04, asm.IMM8),
            asm.BGE("FREEZE"),                  # the fourth: always
        ] + random() + [
            asm.LDX(taken, asm.DIR),
            asm.CPX(0x03, asm.IMM8),
            asm.BEQ("THIRD"),
            asm.CMP(self.FREEZE_SECOND, asm.IMM8),
            asm.BGE("NEXT"),
            asm.BRA("FREEZE"),
            "THIRD",
            asm.CMP(self.FREEZE_THIRD, asm.IMM8),
            asm.BGE("NEXT"),
            "FREEZE",
            asm.LDA(vulnerable, asm.ABS_Y),
            asm.AND(self.FROZEN, asm.IMM8),
            asm.ORA(status_to_set, asm.ABS_Y),
            asm.STA(status_to_set, asm.ABS_Y),
            asm.BRA("NEXT"),

            "DONE",
            asm.PLA(),
            asm.STA(taken, asm.DIR),
            asm.PLA(),
            asm.STA(candidates, asm.DIR),
            asm.PLY(),
            asm.PLX(),
            asm.PLP(),
            asm.RTL(),
        ]
        freeze = Write(Bank.F0, src, "ultimaro: ice age freezes the living after its damage")
        space = Write(Bank.C2, [
            asm.JSR(APPLY_DAMAGE, asm.ABS),
            asm.JSL(freeze.start_address_snes),
            asm.RTS(),
        ], "ultimaro: ice age freezes call")
        Reserve(APPLY_DAMAGE_CALL, APPLY_DAMAGE_CALL + 2, "ultimaro: ice age freezes after damage").write(
            asm.JSR(space.start_address, asm.ABS))

    def special_attack_mod(self, umaro):
        # ultimaro's special attack (yeti punch: final kefka's havoc wing, and still that
        # attack in every other way) looks and sounds like umaro's (tackle)
        SPECIAL_ATTACK_GRAPHICS = 0xf37c0       # a byte for each enemy

        space = Reserve(SPECIAL_ATTACK_GRAPHICS + self.enemy_id, SPECIAL_ATTACK_GRAPHICS + self.enemy_id, "final kefka special attack graphic")
        space.write(
            Read(SPECIAL_ATTACK_GRAPHICS + umaro, SPECIAL_ATTACK_GRAPHICS + umaro),
        )
