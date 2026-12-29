from memory.space import Bank, Reserve, Write, Read
import instruction.asm as asm

from final_boss.final_boss import FinalBoss, GRAPHICS_SPEC_SIZE

class Ziegfried(FinalBoss):
    # ziegfried, of the extended catalog (the name the game's own impostor siegfried is known by):
    # siegfried, giant, in another palette. a fighter: blows,
    # his special (four times a blow), thrown skeans, and below half his hp a turn in which he
    # laughs and then one with eight blows in a row
    NAME = "Ziegfried"
    SKETCH = "Battle"
    LEVELS = 6                              # above final kefka's 71: 77
    HP, MP = 64000, 6000
    # (what the design gives as numbers: an enemy's own stats, not parts of final kefka's)
    # (but his battle power, for the design's 53: halved after its first test, then for blows of 1.5
    # times that damage; and his magic power, for its 25)
    BATTLE_POWER, DEFENSE, EVASION, MAGIC, MAGIC_DEFENSE, MAGIC_EVASION, SPEED = 41, 160, 25, 15, 150, 25, 90
    STEAL = "Tack Star"
    SOURCE = "Siegfried"                    # his sprite, with its colors' red and blue the other way round
    # the siegfried of the phantom train (the one who laughs, then has eight blows at once):
    # ziegfried's blows look and sound as his do. the other siegfried's special is knuckles's looks
    TRAIN_SIEGFRIED = 305
    SPECIAL_ATTACK_GRAPHICS = 0xf37c0       # a byte for each enemy
    SPECIAL_NAME, SPECIAL_EFFECT = "Knuckles", 0x25     # a blow of 4 times the damage (0x20 + n: 1 + (n + 1) / 2 times)
    FIX_VANISH_DOOM = True                  # (he can vanish, by his own inviz edge: not a way past his protection from death)

    SECOND_STAGE, ANSWERS = 50, 38          # percent of his hp: below 32000; below 24000 (24320)
    ULTIMATE_BLOWS = 8
    # suckrpunch, in the place of confusion (which nothing uses): a blow that muddles, of about a
    # third of his battle's damage (a blow's damage goes with 4 x its power + about 48: power 1)
    SUCKER_PUNCH_POWER = 1
    SUCKER_PUNCH, SUCKER_PUNCH_NAME, SUCKER_PUNCH_SOURCE, SUCKER_PUNCH_LOOKS = "Confusion", "SuckrPunch", "Battle", "Pummel"
    POWER_BYTE, HIT_RATE_BYTE, STATUS_BYTE = 6, 8, 10       # in an attack's data
    MUDDLE = (1, 0x20)                      # status byte, status
    BLOW_HIT_RATE = 100                     # the hit rate of the enemies' own blows
    LAUGH_TEXT = "Ha<wait 60 frames> Ha<wait 60 frames> Ha<wait 60 frames><end>"      # (a battle line's waits are 60 frames)
    LAUGH_TEXT_ID = 140
    SHADOW_EDGE, INVIZ_EDGE = "Shadow Edge", "Inviz Edge"   # (thrown, they are image and clear for the one who throws them)
    THROWN = ["Fire Skean", "Bolt Edge", "Water Edge"]     # (a thrown shadow edge is image, for the one who throws it)
    TACK_STAR = "Tack Star"
    # a monster's throw at his level is a kill whatever the weapon (or what is left of more than
    # a damage can be): his tack star does the part of 9999 that its battle power (190) is of
    # the strongest weapon's (255), as kijin's throws do
    TACK_STAR_DAMAGE = round(9999 * 190 / 255)

    # script
    HP_BELOW, HIT = 0x06, 0x05              # conditions
    SELF, AS_AIMED, ATTACKER = 0x36, 0x47, 0x45     # targets
    THROW = 0x08                            # command

    def enemies_mod(self, enemies):
        from data.item_names import name_id as item_id

        self.source = enemies.get_enemy(self.SOURCE)
        source = enemies.enemies[self.source]
        ziegfried = self.enemy(enemies)
        ziegfried.name = self.NAME
        ziegfried.hp, ziegfried.mp = self.HP, self.MP
        ziegfried.vigor, ziegfried.defense, ziegfried.evasion = self.BATTLE_POWER, self.DEFENSE, self.EVASION     # (a monster's "vigor" is the power of its battle)
        ziegfried.magic, ziegfried.magic_defense, ziegfried.magic_evasion = self.MAGIC, self.MAGIC_DEFENSE, self.MAGIC_EVASION
        ziegfried.speed = self.SPEED
        ziegfried.absorb_elements = ziegfried.immune_elements = ziegfried.weak_elements = 0
        ziegfried.human = 1
        ziegfried.steal_rare = ziegfried.steal_common = item_id[self.STEAL]
        ziegfried.special_name = self.SPECIAL_NAME
        ziegfried.special_effect, ziegfried.special_no_damage = self.SPECIAL_EFFECT, 0
        train = enemies.enemies[self.TRAIN_SIEGFRIED]
        assert train.name == self.SOURCE
        ziegfried.attack_animation = train.attack_animation
        ziegfried.status_immunities.slow = 0
        ziegfried.status_immunities.image = 0            # (his own shadow edge's)
        ziegfried.status_immunities.clear = 0            # (his own inviz edge's)
        ziegfried.status_immunities.haste = 0            # (an enemy protected from haste is protected from slow)
        ziegfried.status_effects.dance = 0               # final kefka floats for good ("dance" in a monster's data): he stands

    def scripts_mod(self, scripts):
        # (his battle program is written out in final_boss/README.md: keep it up to date with this)
        import data.enemy_script_commands as ai_instr
        from data.spell_names import name_id
        from data.item_names import name_id as item_id
        If, Spell, Target, Random = ai_instr.If, ai_instr.Spell, ai_instr.SetTarget, ai_instr.RandomAttack
        EndTurn, EndIf = ai_instr.EndTurn, ai_instr.EndIf

        battle, special, shrapnel, missile, hyperdrive, tek_missile = (
            name_id[name] for name in ("Battle", "Special", "Shrapnel", "Missile", "HyperDrive", "TekMissile"))
        sucker_punch = name_id[self.SUCKER_PUNCH]
        def thrown(item):
            return (item_id[item], 0x00, self.THROW)

        # his choices (choices_mod): what he throws
        self.choices = [
            [thrown(item) for item in self.THROWN],
            [thrown(self.TACK_STAR), special, battle],
            [battle, (item_id[self.SHADOW_EDGE], self.AS_AIMED, self.THROW), missile],
            [sucker_punch] + [(item_id[item], self.AS_AIMED, self.THROW) for item in (self.INVIZ_EDGE, self.SHADOW_EDGE)],
        ]
        throw, answer, fourth, last = (Spell(self.choice_value(index)) for index in range(len(self.choices)))

        script = scripts.get_script(self.ENEMY)
        instructions = script.instructions
        first_turn = instructions.index(EndIf())        # its first turn, as it appears (the entrance, and that it was made)
        main_end = instructions.index(ai_instr.EndMainLoop())
        death_end = instructions.index(EndIf(), main_end)       # what it does when it is hit starts with its death
        death = instructions[main_end + 1 : death_end + 1]
        assert len(death) == 4 and isinstance(death[1], ai_instr.Animate)

        as_aimed = Target(self.AS_AIMED)        # (a condition on his own hp leaves him as the target of what follows)
        turns = [
            # below half his hp: he laughs, and the turn after it is eight blows; then four turns
            If(self.HP_BELOW, self.SELF, self.SECOND_STAGE),
            ai_instr.Message(self.LAUGH_TEXT_ID), EndTurn(),
            as_aimed] + [Spell(battle)] * self.ULTIMATE_BLOWS + [EndTurn(),
            as_aimed, Random(special, hyperdrive, shrapnel), EndTurn(),
            as_aimed, throw, EndTurn(),
            as_aimed, Random(special, missile, tek_missile), EndTurn(),
            as_aimed, last, EndIf(),

            # above it: four turns
            Random(battle, shrapnel, battle), EndTurn(),
            Random(battle, sucker_punch, shrapnel), EndTurn(),
            Random(battle, sucker_punch, special), EndTurn(),
            fourth,
        ]
        hit = [
            If(self.HP_BELOW, self.SELF, self.ANSWERS), If(self.HIT, 0x00, 0x00), Target(self.ATTACKER), answer,
        ]
        instructions[:] = (instructions[:first_turn + 1] + turns
                           + [instructions[main_end]] + death + hit + instructions[-1:])
        assert isinstance(instructions[-1], ai_instr.EndScript)
        # (what he does when he dies is whole: the final death's animation, and the end of the battle)
        died = instructions.index(ai_instr.EndMainLoop()) + 1
        assert instructions[died : died + len(death)] == death

    def data_mod(self, data):
        from data.spell_names import name_id
        self.goner_text_mod(data, self.LAUGH_TEXT, room = True)

        # suckrpunch: battle's data (a blow on one), with little power and muddle
        punch = self.new_attack_mod(data, name_id[self.SUCKER_PUNCH], name_id[self.SUCKER_PUNCH_SOURCE], self.SUCKER_PUNCH_NAME,
                                    animation_source = name_id[self.SUCKER_PUNCH_LOOKS])
        data.rom.set_bytes(punch + self.POWER_BYTE, [self.SUCKER_PUNCH_POWER])
        data.rom.set_bytes(punch + self.HIT_RATE_BYTE, [self.BLOW_HIT_RATE])
        data.rom.set_bytes(punch + self.STATUS_BYTE + self.MUDDLE[0], [self.MUDDLE[1]])

    def battle_mod(self):
        self.giant_sprite_mod(self.source, palette = self.palette())
        self.choices_mod(self.choices)
        self.tack_star_mod()
        # knuckles looks as the other siegfried's special does
        graphic = Read(self.SPECIAL_ATTACK_GRAPHICS + self.source, self.SPECIAL_ATTACK_GRAPHICS + self.source)
        Reserve(self.SPECIAL_ATTACK_GRAPHICS + self.enemy_id, self.SPECIAL_ATTACK_GRAPHICS + self.enemy_id,
                "ziegfried: special attack graphic").write(graphic)

    def palette(self):
        # siegfried's own colors, with red and blue the other way round
        MONSTER_PALETTES, MONSTER_PALETTE_SIZE = 0x127820, 16
        spec = Read(self._spec_address(self.source), self._spec_address(self.source) + GRAPHICS_SPEC_SIZE - 1)
        address = MONSTER_PALETTES + (((spec[2] & 0x03) << 8) | spec[3]) * MONSTER_PALETTE_SIZE
        colors = Read(address, address + 2 * MONSTER_PALETTE_SIZE - 1)
        colors = [colors[index] | (colors[index + 1] << 8) for index in range(0, len(colors), 2)]
        return [((color >> 10) & 0x1f, (color >> 5) & 0x1f, color & 0x1f) for color in colors]

    def tack_star_mod(self):
        # his thrown tack star does TACK_STAR_DAMAGE, less up to 63, whatever the game worked
        # out. where a strike's damage is applied (C2/62EF, for every entity that has some: a
        # word each, 0xffff for none), before it is, when the strike is his throw of it (he is
        # the first monster of his battle)
        # x = the attacker. 16 bit a, 8 bit x and y
        from data.item_names import name_id as item_id
        APPLY_START, APPLY_END = 0x262f1, 0x262f4           # stz $f0 / stz $f2
        assert Read(APPLY_START, APPLY_END) == [0x64, 0xf0, 0x64, 0xf2]
        damage_taken, NONE = 0x33d0, 0xffff
        monster, enemy_ids = 8, 0x33a8
        command, attack = 0xb5, 0xb6
        random_index, RANDOM_NUMBERS = 0xbe, 0xc0fd00
        LAST = 6                                # the last of the four characters

        hook = Write(Bank.F0, [
            Read(APPLY_START, APPLY_END),
            asm.CPX(monster, asm.IMM8),
            asm.BNE("DONE"),
            asm.LDA(enemy_ids + monster, asm.ABS),
            asm.CMP(self.enemy_id, asm.IMM16),
            asm.BNE("DONE"),
            asm.LDA(command, asm.DIR),          # (the command, and what it is used with)
            asm.CMP(self.THROW | (item_id[self.TACK_STAR] << 8), asm.IMM16),
            asm.BNE("DONE"),
            asm.PHY(),
            asm.LDY(LAST, asm.IMM8),
            "THROWN_AT",
            asm.LDA(damage_taken, asm.ABS_Y),
            asm.CMP(NONE, asm.IMM16),
            asm.BEQ("NOT_THROWN_AT"),
            asm.A8(),
            asm.INC(random_index, asm.DIR),
            asm.LDX(random_index, asm.DIR),
            asm.LDA(RANDOM_NUMBERS, asm.LNG_X),
            asm.A16(),
            asm.AND(0x003f, asm.IMM16),
            asm.EOR(0xffff, asm.IMM16),
            asm.SEC(),
            asm.ADC(self.TACK_STAR_DAMAGE, asm.IMM16),      # (the damage less the number)
            asm.STA(damage_taken, asm.ABS_Y),
            "NOT_THROWN_AT",
            asm.DEY(),
            asm.DEY(),
            asm.BPL("THROWN_AT"),
            asm.PLY(),
            asm.LDX(monster, asm.IMM8),
            "DONE",
            asm.RTL(),
        ], "ziegfried: his thrown tack star's damage")
        Reserve(APPLY_START, APPLY_END, "ziegfried: damage is applied", asm.NOP()).write(
            asm.JSL(hook.start_address_snes))
