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
    ENRAGER_HIT_RATE = 75       # half of bserk's

    # ice age, where final kefka has fallen one: the power of ice 3 on the whole party with the
    # looks of absolute 0, and it freezes one of those it hits, a second 1 time in 2, then a
    # third 1 time in 2 (1 time in 4 of all): never all four
    ICE_AGE = "Confusion"       # an attack no script, sketch, control or rage uses
    ICE_AGE_NAME = "Ice Age"
    GONER_TEXT_ID = 140
    SET_STATUS = 0x0b           # a script's misc command: set a status on himself
    REMOVE_STATUS, POISON_STATUS = 0x0c, 2      # misc command: take a status off himself; the status's number
    CHERRY_STATUSES = [22, 21, 19, 17]      # safe, shell, haste, regen (the status's number: 16 to 23 are the third byte's)
    CHERRY_STATUS_NAMES = ["safe", "shell", "haste", "regen"]
    ICE_AGE_EFFECT = 0x45       # a special effect that does nothing in the game
    FROZEN_BYTE, FROZEN = 3, 0x02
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
        # ice age's special effect, once each time it is used: one of the party it is about to
        # hit, picked at random, is frozen; 1 time in 2 a second one, and then 1 time in 2 a
        # third, among those who are not protected from it
        # $a4: the characters it hits (a bit each). 8 bit a, x and y
        STRIKE_EFFECTS, TARGET_EFFECTS = 0x242e1, 0x23dcd
        NOTHING_FOR_STRIKE, NOTHING = 0x3e8a, 0x388c
        RANDOM = 0x4b5a                     # a = 0 to 255 (x as it was)
        RANDOM_BIT = 0x522a                 # a (16 bit) = one of its set bits, at random
        TARGET_OF_BIT = 0x51f9              # y = the target of the bit in a (16 bit)
        CHARACTERS = 0x000f

        targets, vulnerable, status_to_set = 0xa4, VULNERABLE[self.FROZEN_BYTE], 0x3de9
        COUNT, CANDIDATES = 3, 1            # on the stack: how many are still to freeze, and who may be (2 bytes)
        EOR_STACK, EOR_IMMEDIATE, AND_STACK = 0x43, 0x49, 0x23      # eor n,s / eor #n / and n,s
        LAST_CHARACTER, character_bit = 6, 0x3018

        pointer = STRIKE_EFFECTS + self.ICE_AGE_EFFECT * 2
        assert Read(pointer, pointer + 1) == list(NOTHING_FOR_STRIKE.to_bytes(2, "little")), "the effect is in use"
        pointer_for_target = TARGET_EFFECTS + self.ICE_AGE_EFFECT * 2
        assert Read(pointer_for_target, pointer_for_target + 1) == list(NOTHING.to_bytes(2, "little"))

        src = [
            asm.PHP(),
            asm.AXY8(),
            asm.LDX(0x01, asm.IMM8),
            asm.JSR(RANDOM, asm.ABS),
            asm.CMP(0x80, asm.IMM8),
            asm.BGE("PICK"),
            asm.INX(),
            asm.JSR(RANDOM, asm.ABS),
            asm.CMP(0x80, asm.IMM8),
            asm.BGE("PICK"),
            asm.INX(),
            "PICK",
            asm.PHX(),
            asm.A16(),
            asm.LDA(targets, asm.DIR),
            asm.AND(CHARACTERS, asm.IMM16),
            asm.PHA(),

            # one who is protected from it is not one who may be
            asm.A8(),
            asm.LDY(LAST_CHARACTER, asm.IMM8),
            "CHARACTER",
            asm.LDA(vulnerable, asm.ABS_Y),
            asm.AND(self.FROZEN, asm.IMM8),
            asm.BNE("VULNERABLE"),
            asm.LDA(character_bit, asm.ABS_Y),
            EOR_IMMEDIATE, 0xff,
            AND_STACK, CANDIDATES,
            asm.STA(CANDIDATES, asm.S),
            "VULNERABLE",
            asm.DEY(),
            asm.DEY(),
            asm.BPL("CHARACTER"),

            "NEXT",
            asm.A16(),
            asm.LDA(CANDIDATES, asm.S),
            asm.BEQ("DONE"),
            asm.JSR(RANDOM_BIT, asm.ABS),
            asm.PHA(),
            EOR_STACK, CANDIDATES + 2,          # no longer one who may be
            asm.STA(CANDIDATES + 2, asm.S),
            asm.PLA(),
            asm.JSR(TARGET_OF_BIT, asm.ABS),
            asm.A8(),
            asm.LDA(vulnerable, asm.ABS_Y),
            asm.AND(self.FROZEN, asm.IMM8),
            asm.ORA(status_to_set, asm.ABS_Y),
            asm.STA(status_to_set, asm.ABS_Y),
            asm.LDA(COUNT, asm.S),
            asm.DEC(),
            asm.STA(COUNT, asm.S),
            asm.BNE("NEXT"),

            "DONE",
            asm.A16(),
            asm.PLA(),
            asm.A8(),
            asm.PLA(),
            asm.PLP(),
            asm.RTS(),
        ]
        space = Write(Bank.C2, src, "final boss: ice age freezes")
        Reserve(pointer, pointer + 1, "final boss: ice age freezes pointer").write(
            list((space.start_address & 0xffff).to_bytes(2, "little")))

    def special_attack_mod(self, umaro):
        # ultimaro's special attack (yeti punch: final kefka's havoc wing, and still that
        # attack in every other way) looks and sounds like umaro's (tackle)
        SPECIAL_ATTACK_GRAPHICS = 0xf37c0       # a byte for each enemy

        space = Reserve(SPECIAL_ATTACK_GRAPHICS + self.enemy_id, SPECIAL_ATTACK_GRAPHICS + self.enemy_id, "final kefka special attack graphic")
        space.write(
            Read(SPECIAL_ATTACK_GRAPHICS + umaro, SPECIAL_ATTACK_GRAPHICS + umaro),
        )
