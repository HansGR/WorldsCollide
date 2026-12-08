from memory.space import Bank, Reserve, Write, Read
import instruction.asm as asm

from final_boss.final_boss import FinalBoss, ABILITY_DATA_START

class Atmorpheus(FinalBoss):
    # the big brother of atmaweapon and atma, with their looks in colors of his own: much defense,
    # healing of his own, and many weaknesses. he reflects spells, and does not float as final
    # kefka does: his own quake hits him. final kefka's stats with 1.5x the defense and magic defense
    #
    #   Havoc Wing  Ravage: 2000 damage, whatever the defenses, to its target and to himself
    #   HyperDrive  Despoil: 3000 damage, whatever the defenses, to its target and to himself
    #   Goner       Empower: charged up for a turn, shown as mind blast; half of each of the party's most hp and poison, and he gains 6666 hp and regen
    #   Fallen One  (he does not have it: his first attack is quake, once, and blow fish for those it did not harm)
    NAME = "Atmorpheus"
    SKETCH = "Quake"                   # sketched: quake, which he is weak to (and which hits the party too)
    ATMA_WEAPON = "AtmaWeapon"
    DEFENSE, MAGIC_DEFENSE = 1.5, 1.5       # of final kefka's
    SCALE = (1, 1)                          # atmaweapon's sprite is 128x128 pixels: as it is

    FIRE, ICE, BOLT, POISON, WIND, PEARL, EARTH, WATER = 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80
    ABSORBS, NULLIFIES, WEAK_TO = BOLT, PEARL, EARTH | WATER | WIND | POISON            # (ice: as it is)
    HALF = FIRE                             # half damage. (of an attack's elements the game takes the first of: absorbed,
                                            # nullified, halved, weak. so merton, fire and wind, does him half damage)
    SPEED = 0.9                             # of final kefka's

    ABILITY_NAMES = {
        "Goner"         : "Empower",
        "HyperDrive"    : "Despoil",
    }
    RAVAGE = "Confusion"                    # an attack no script, sketch, control or rage uses: his ravage
    RAVAGE_NAME = "Ravage"

    # what his own attacks do is one special effect (one that does nothing in the game), which
    # tells them apart by their power
    EFFECT = 0x45
    RAVAGE_POWER, DESPOIL_POWER, EMPOWER_POWER, AFTERSHOCK_POWER = 1, 2, 3, 4
    # after his opening quake, blow fish for each of the party it did not harm (one who floats, or
    # who absorbs or nullifies earth): an attack of his own with that name, in the place of one
    # nothing uses
    AFTERSHOCK, AFTERSHOCK_NAME, AFTERSHOCK_DAMAGE = "Clear", "Blow Fish", 1000
    ALL_TARGETS, ALL_CHARACTERS = 0x6e, 0x43       # an attack's targets (one side); a script's target
    EARTH_ELEMENT = 0x40
    RAVAGE_DAMAGE, DESPOIL_DAMAGE, EMPOWER_HEALING = 2000, 3000, 6666
    EMPOWER_HALVINGS = 1                    # of the target's most hp, for empower's damage: half
    EMPOWER_LOOKS = "Mind Blast"             # the attack whose animation empower has
    CHARGE_TEXT = "Vast cosmic energy focused!<wait 60 frames><end>"
    CHARGE_TEXT_ID = 140                    # the text before goner, which becomes his (atmaweapon's is "Vast energy focused")
    GLOW, RELEASE = 0x0c, 0x0b              # a script's animations: atmaweapon's glow as it charges up, and its end
    SPARED = 0x0a                           # a script condition of his own (spared_condition_mod)
    HALF_WAIT = 0x14                        # a script's animation of his own: the wait after this turn is half (half_wait_mod)
    CLEAR_BIT, CHARGING_VARIABLE, CHARGING_BIT = 0x02, 0x00, 0     # (final kefka's "charging": NOT_CHARGING tests it)
    POISON_STATUS, REGEN_STATUS = 0x04, 0x02            # in status bytes 1 and 3
    NO_DEFENSE_NO_SPLIT = 0x60              # flags 1: as blow fish

    RANDOM_CHARACTER, DEFAULT, ATTACKER = 0x44, 0x47, 0x47      # targets: one of the party at random; the attack's own, or who hit him last
    BIT_CLEAR, SET_BIT, OWN_VARIABLE, OPENED_BIT = 0x15, 0x01, 0x24, 1     # script condition and command; final kefka's script uses bit 0
    BIT_SET, EMPOWERED_BIT, CHARGED_SECOND_BIT = 0x14, 2, 3         # script condition; he has charged up (empower follows), and in his second stage
    NOT_CHARGING, HIT = 0x15, 0x05          # script conditions

    def enemies_mod(self, enemies):
        self.atma_weapon = enemies.get_enemy(self.ATMA_WEAPON)
        atmorpheus = self.enemy(enemies)
        atmorpheus.name = self.NAME
        atmorpheus.special_name = self.RAVAGE_NAME
        atmorpheus.speed = max(1, round(atmorpheus.speed * self.SPEED))
        atmorpheus.defense = min(round(atmorpheus.defense * self.DEFENSE), 2 ** 8 - 1)
        atmorpheus.magic_defense = min(round(atmorpheus.magic_defense * self.MAGIC_DEFENSE), 2 ** 8 - 1)
        atmorpheus.absorb_elements = self.ABSORBS
        atmorpheus.immune_elements = self.NULLIFIES
        atmorpheus.weak_elements = self.WEAK_TO
        atmorpheus.status_effects.reflect = 1           # from the start
        atmorpheus.status_immunities.reflect = 0        # (final kefka is protected from every status: one he is protected from is not set)
        atmorpheus.status_effects.dance = 0             # final kefka floats for good ("dance" in a monster's data): he does not, so that quake hits him, his own too
        atmorpheus.status_immunities.regen = 0          # (empower's)
        atmorpheus.status_immunities.seizure = 0        # (the game takes one of regen and seizure being blocked for both)

    def scripts_mod(self, scripts):
        # (his battle program is written out in final_boss/README.md: keep it up to date with this)
        import data.enemy_script_commands as ai_instr
        from data.spell_names import name_id

        (nothing, battle, bolt, revenger, merton, w_wind, flare, meteo, quake, quartr, quasar, raid,
         water_edge, bolt_edge) = (name_id[name] for name in [
            "Nothing", "Battle", "Bolt 3", "Revenger", "Merton", "W Wind", "Flare", "Meteo", "Quake", "Quartr",
            "Quasar", "Raid", "Water Edge", "Bolt Edge"])
        aftershock = name_id[self.AFTERSHOCK]
        ravage, despoil, empower = name_id[self.RAVAGE], name_id["HyperDrive"], name_id["Goner"]
        script = scripts.get_script(self.ENEMY)
        instructions = script.instructions

        def turns(*attacks):
            # a turn for each: one attack, or one of three. each names its target as the attack's
            # own (the party), as final kefka's turns do:
            # a turn that names none can take him for its target
            out = []
            for attack in attacks:
                out += [ai_instr.SetTarget(self.DEFAULT),
                        ai_instr.Spell(attack) if isinstance(attack, int) else ai_instr.RandomAttack(*attack), ai_instr.EndTurn()]
            return out[:-1]

        # the three phases, by his hp: final kefka's own conditions (below 13%, then 53% and below)
        first_turn = instructions.index(ai_instr.EndIf())
        end = instructions.index(ai_instr.EndMainLoop())
        phases = [instruction for instruction in instructions[first_turn:end]
                  if isinstance(instruction, ai_instr.If) and instruction != ai_instr.If(self.NOT_CHARGING, 0x00, 0x01)]
        assert len(phases) == 2
        last_phase, second_phase = phases

        # empower is charged up, as atmaweapon charges up for flare star: its text (as
        # atmaweapon's), and he glows. he does not answer hits while he charges (the bit final kefka's
        # script has for that, which what he does when he is hit tests), and the glow is let go as
        # he strikes. the charge is half a turn: the wait after it is half his usual one
        # (half_wait_mod).
        # once he has charged up his next turn is empower, whatever his hp are by then: a block
        # of its own above his stages, which are tested again every turn (were the charge and
        # empower two turns of one stage, damage or his regen taking him to another stage between
        # them would start that stage instead: below 13% hp, with another charge). a block that
        # runs to its end makes the script below start over, so each stage is two blocks: what
        # follows its empower, and the stage from its first turn. two bits the charge sets say
        # which: after any empower his last stage goes on with what follows its own (he does not
        # charge up twice running), and his second stage does only if the charge was its own
        # (healed into it from his last stage, he starts it from its first turn)
        def bit(command, which):
            return ai_instr.Bits(command, self.OWN_VARIABLE, which)
        def charge(second_stage):
            return [
                ai_instr.Message(self.CHARGE_TEXT_ID),
                ai_instr.Bits(self.SET_BIT, self.CHARGING_VARIABLE, self.CHARGING_BIT),
                bit(self.SET_BIT, self.EMPOWERED_BIT),
                bit(self.SET_BIT if second_stage else self.CLEAR_BIT, self.CHARGED_SECOND_BIT),
                ai_instr.Animate(self.GLOW, 0x01, 0x00),
                ai_instr.Animate(self.HALF_WAIT, 0x01, 0x00),
            ]
        charged_empower = [
            ai_instr.If(self.BIT_SET, self.CHARGING_VARIABLE, self.CHARGING_BIT),
            ai_instr.Animate(self.RELEASE, 0x01, 0x00),
            ai_instr.SetTarget(self.DEFAULT), ai_instr.Spell(empower),
            ai_instr.Bits(self.CLEAR_BIT, self.CHARGING_VARIABLE, self.CHARGING_BIT),
            ai_instr.EndIf(),
        ]
        # in his hard mode empower is not charged up: its text, he glows, and he strikes in the
        # same turn (and answers hits all the while)
        def sudden_empower():
            return [
                ai_instr.Message(self.CHARGE_TEXT_ID),       # (the text first: showing it ends the glow)
                ai_instr.Animate(self.GLOW, 0x01, 0x00),
                ai_instr.Animate(self.RELEASE, 0x01, 0x00),
                ai_instr.SetTarget(self.DEFAULT), ai_instr.Spell(empower),
            ]
        end_turn = [ai_instr.EndTurn()]

        if self.hard_mode:
            # as he was before he was made easier (2026-12-07): each of his last two stages starts
            # with empower, so that one which heals him out of the last stage is followed by another
            last_stage = sudden_empower() + end_turn + turns((despoil, quasar, flare), (meteo, raid, quasar))
            second_stage = (sudden_empower() + end_turn
                            + turns((meteo, quake, despoil), (merton, quake, quartr), (ravage, despoil, quake)))
            stages = ([last_phase] + last_stage + [ai_instr.EndIf()]
                      + [second_phase] + second_stage + [ai_instr.EndIf()])
            above = []
        else:
            # empower is the third turn of his second stage, not its first: one that heals him out
            # of his last stage is not followed at once by another
            done, second = self.EMPOWERED_BIT, self.CHARGED_SECOND_BIT
            forget = [bit(self.CLEAR_BIT, done), bit(self.CLEAR_BIT, second)]
            stages = (
                charged_empower
                # below 13% hp: the charge (and empower), then two turns
                # (the bits are cleared at the end: a block's conditions are tested every turn)
                + [last_phase, ai_instr.If(self.BIT_SET, self.OWN_VARIABLE, done)]
                + turns((despoil, quasar, flare), (meteo, raid, quasar)) + forget + [ai_instr.EndIf()]
                + [last_phase] + charge(False) + [ai_instr.EndIf()]
                # at 53% hp and below: two turns, the charge (and empower), then one turn
                + [second_phase, ai_instr.If(self.BIT_SET, self.OWN_VARIABLE, second)]
                + turns((ravage, despoil, quake)) + forget + [ai_instr.EndIf()]
                + [second_phase, bit(self.CLEAR_BIT, done)]
                + turns((meteo, quake, despoil), (merton, quake, quartr)) + end_turn + charge(True) + [ai_instr.EndIf()]
            )
            above = forget

        instructions[first_turn + 1:end] = (
            stages
            # above 53% hp: five turns
            + above
            + turns((bolt, revenger, ravage), (ravage, despoil, merton), (ravage, revenger, water_edge),
                    (despoil, w_wind, flare), (bolt_edge, revenger, ravage))
        )

        # his opening move, once: quake, which hits him too, and then blow fish for each of the
        # party it did not harm (the aftershock: effect_mod). not as he appears (which is before
        # the party can act: they come to him from three fights) but in his next turn, after a
        # wait of his: a block of its own after the first turn's, done once (a bit of his
        # variable that the first turn's block uses)
        # the blow fish only if there is someone for it (spared_condition_mod): with no one, it
        # would still be named and shown, on no one. so the opening move is two blocks, the first
        # for when someone is spared
        opener = [ai_instr.Bits(self.SET_BIT, self.OWN_VARIABLE, self.OPENED_BIT),
                  ai_instr.SetTarget(self.DEFAULT), ai_instr.Spell(quake)]
        after = [ai_instr.SetTarget(self.ALL_CHARACTERS), ai_instr.Spell(aftershock)]
        not_opened = ai_instr.If(self.BIT_CLEAR, self.OWN_VARIABLE, self.OPENED_BIT)
        script.insert(first_turn + 1,
            [not_opened, ai_instr.If(self.SPARED, 0x00, 0x00)] + opener + after + [ai_instr.EndTurn(), ai_instr.EndIf()]
            + [not_opened] + opener + [ai_instr.EndTurn(), ai_instr.EndIf()])

        # hit: one of three on who hit him, by the same phases. the game's are below 17% and below
        # 49% hp: they get the phases' conditions, and above 53% is the last of what he does when
        # he is hit (as kefka's own, not while he charges up: he never does)
        instructions = script.instructions
        counters = instructions.index(ai_instr.EndMainLoop())
        hp_conditions = [index for index in range(counters, len(instructions))
                         if isinstance(instructions[index], ai_instr.If) and type(instructions[index]) == type(last_phase)
                         and str(instructions[index]).split()[:2] == str(last_phase).split()[:2]]
        assert len(hp_conditions) == 2
        instructions[hp_conditions[0]], instructions[hp_conditions[1]] = last_phase, second_phase
        script.replace(ai_instr.RandomAttack(nothing, name_id["Battle"], name_id["Ultima"]),
                       ai_instr.RandomAttack(ravage, quake, battle))
        script.replace(ai_instr.RandomAttack(nothing, name_id["Battle"], name_id["HyperDrive"]),
                       ai_instr.RandomAttack(ravage, despoil, battle))
        script.insert(len(script.instructions) - 1, [
            ai_instr.EndIf(),
            ai_instr.If(self.NOT_CHARGING, 0x00, 0x00),
            ai_instr.If(self.HIT, 0x00, 0x00),
            ai_instr.SetTarget(self.ATTACKER),
            ai_instr.RandomAttack(nothing, nothing, ravage),
        ])

    def data_mod(self, data):
        from data.spell_names import name_id
        from data.ability_data import AbilityData
        FLAGS_1, MP, POWER, EFFECT, STATUS_1 = 2, 5, 6, 9, 10      # in an attack's data

        self.rename_abilities(data, self.ABILITY_NAMES)
        self.goner_text_mod(data, self.CHARGE_TEXT)

        def set_byte(address, offset, value):
            data.rom.set_bytes(address + offset, [value])

        def own(address, power):
            flags = data.rom.get_bytes(address + FLAGS_1, 1)[0]
            set_byte(address, FLAGS_1, flags | self.NO_DEFENSE_NO_SPLIT)
            set_byte(address, POWER, power)
            set_byte(address, EFFECT, self.EFFECT)

        # ravage: a new attack (blow fish, for one of the party), with 2000 damage
        ravage = self.new_attack_mod(data, name_id[self.RAVAGE], name_id["Blow Fish"], self.RAVAGE_NAME)
        set_byte(ravage, MP, 0)
        own(ravage, self.RAVAGE_POWER)

        # despoil: hyperdrive with 3000 damage
        own(ABILITY_DATA_START + name_id["HyperDrive"] * AbilityData.DATA_SIZE, self.DESPOIL_POWER)

        # the aftershock: blow fish for the whole party (effect_mod leaves out those quake harmed)
        aftershock = self.new_attack_mod(data, name_id[self.AFTERSHOCK], name_id["Blow Fish"], self.AFTERSHOCK_NAME)
        set_byte(aftershock, 0, self.ALL_TARGETS)
        set_byte(aftershock, MP, 0)
        own(aftershock, self.AFTERSHOCK_POWER)

        # empower: goner with half of each target's most hp for damage, and poison
        empower = ABILITY_DATA_START + name_id["Goner"] * AbilityData.DATA_SIZE
        own(empower, self.EMPOWER_POWER)
        set_byte(empower, STATUS_1, data.rom.get_bytes(empower + STATUS_1, 1)[0] | self.POISON_STATUS)
        # it is shown as mind blast is (the attack atmaweapon's own charge-up follows), not as goner
        ANIMATIONS, ANIMATION_SIZE = 0x107fb2, 14
        looks = data.rom.get_bytes(ANIMATIONS + name_id[self.EMPOWER_LOOKS] * ANIMATION_SIZE, ANIMATION_SIZE)
        data.rom.set_bytes(ANIMATIONS + name_id["Goner"] * ANIMATION_SIZE, looks)

        self.effect_mod()

    def spared_condition_mod(self):
        # a script condition the game does not have: ai_instr.If(SPARED, 0, 0) is true when his
        # quake will not harm one of the living party: one who floats, or absorbs or nullifies
        # earth (those the aftershock is for: effect_mod has the same test).
        # in the place of condition 0x0a, which the game does not use (as chance_condition_mod
        # is, which he does not have). 8 bit a, x and y
        CONDITIONS = 0x21d55                # pointers
        UNUSED_CONDITION = 0x1d2c           # rts
        LAST_CHARACTER = 6
        entity_bit, alive = 0x3018, 0x3a74
        status_4, absorbed, nullified = 0x3ef9, 0x3bcc, 0x3bcd

        pointer = CONDITIONS + self.SPARED * 2
        assert Read(pointer, pointer + 1) == list(UNUSED_CONDITION.to_bytes(2, "little"))
        src = [
            asm.PHX(),
            asm.LDX(LAST_CHARACTER, asm.IMM8),
            "CHARACTER",
            asm.LDA(entity_bit, asm.ABS_X),
            asm.BIT(alive, asm.ABS),
            asm.BEQ("NEXT"),
            asm.LDA(status_4, asm.ABS_X),
            asm.BMI("TRUE"),                        # (float)
            asm.LDA(absorbed, asm.ABS_X),
            asm.ORA(nullified, asm.ABS_X),
            asm.AND(self.EARTH_ELEMENT, asm.IMM8),
            asm.BNE("TRUE"),
            "NEXT",
            asm.DEX(),
            asm.DEX(),
            asm.BPL("CHARACTER"),
            asm.PLX(),
            asm.CLC(),
            asm.RTS(),
            "TRUE",
            asm.PLX(),
            asm.SEC(),
            asm.RTS(),
        ]
        space = Write(Bank.C2, src, "final boss: atmorpheus's spared script condition")
        Reserve(pointer, pointer + 1, "spared script condition pointer").write(
            list((space.start_address & 0xffff).to_bytes(2, "little")))

    def effect_mod(self):
        # the special effect of his own attacks, which tells them apart by their power.
        #
        # for each target: the damage is set, and nothing changes it (as blow fish's 1000).
        #   ravage 2000 and despoil 3000, and as much to himself (the damage an attacker takes
        #       from his own attack, as with shock's recoil: he can die of it)
        #   empower half of the target's most hp. with it he also gains 6666 hp, shown as healing
        #       is, and regen
        #   the aftershock 1000
        # y = the target, and the attacker is on the stack (C2/387E pushes x, y and the flags and
        # calls bank c2's part of this, which calls this). 8 bit a, x and y
        #
        # for each strike, before its targets are gone through: the aftershock is not for those
        # his quake harmed. one who does not float (quake misses those who do) and neither absorbs
        # nor nullifies earth is taken out of its targets
        # (bank c2 has little room: the code is in bank f0)
        ATTACKER = 8
        TARGET_EFFECTS, STRIKE_EFFECTS = 0x23dcd, 0x242e1
        NOTHING, NOTHING_FOR_STRIKE = 0x388c, 0x3e8a
        FIRST_ENEMY, LAST_CHARACTER = 8, 6
        FLOAT = 0x80                            # of the fourth status byte (tested as the sign)

        damage_modifiers, damage, power = 0x3414, 0x11b0, 0x11a6
        most_hp, healed, damage_taken, status_3_to_set = 0x3c1c, 0x33e4, 0x33d0, 0x3de8
        targets, entity_bit = 0xa4, 0x3018
        status_4, absorbed, nullified = 0x3ef9, 0x3bcc, 0x3bcd

        pointer = TARGET_EFFECTS + self.EFFECT * 2
        assert Read(pointer, pointer + 1) == list(NOTHING.to_bytes(2, "little")), "the effect is in use"
        pointer_for_strike = STRIKE_EFFECTS + self.EFFECT * 2
        assert Read(pointer_for_strike, pointer_for_strike + 1) == list(NOTHING_FOR_STRIKE.to_bytes(2, "little"))

        src = [
            asm.STZ(damage_modifiers, asm.ABS),
            asm.LDA(ATTACKER, asm.S),
            asm.TAX(),
            asm.LDA(power, asm.ABS),
            asm.CMP(self.EMPOWER_POWER, asm.IMM8),
            asm.BEQ("EMPOWER"),
            asm.CMP(self.AFTERSHOCK_POWER, asm.IMM8),
            asm.BEQ("AFTERSHOCK"),
            asm.CMP(self.DESPOIL_POWER, asm.IMM8),
            asm.A16(),                              # (keeps the zero flag)
            asm.BEQ("DESPOIL"),
            asm.LDA(self.RAVAGE_DAMAGE, asm.IMM16),
            asm.BRA("RECOIL"),
            "DESPOIL",
            asm.LDA(self.DESPOIL_DAMAGE, asm.IMM16),
            "RECOIL",
            asm.CPX(FIRST_ENEMY, asm.IMM8),
            asm.BLT("SET"),
            asm.STA(damage_taken, asm.ABS_X),
            asm.BRA("SET"),

            "AFTERSHOCK",
            asm.A16(),
            asm.LDA(self.AFTERSHOCK_DAMAGE, asm.IMM16),
            asm.BRA("SET"),

            "EMPOWER",
            asm.CPX(FIRST_ENEMY, asm.IMM8),
            asm.BLT("PART"),
            asm.LDA(status_3_to_set, asm.ABS_X),
            asm.ORA(self.REGEN_STATUS, asm.IMM8),
            asm.STA(status_3_to_set, asm.ABS_X),
            asm.A16(),
            asm.LDA(self.EMPOWER_HEALING, asm.IMM16),
            asm.STA(healed, asm.ABS_X),
            "PART",
            asm.A16(),
            asm.LDA(most_hp, asm.ABS_Y),
        ] + [asm.LSR() for _ in range(self.EMPOWER_HALVINGS)] + [
            "SET",
            asm.STA(damage, asm.ABS),
            asm.A8(),
            asm.RTL(),
        ]
        for_target = Write(Bank.F0, src, "final boss: atmorpheus's attacks")

        src = [
            asm.LDA(power, asm.ABS),
            asm.CMP(self.AFTERSHOCK_POWER, asm.IMM8),
            asm.BNE("DONE"),
            asm.LDX(LAST_CHARACTER, asm.IMM8),
            "CHARACTER",
            asm.LDA(status_4, asm.ABS_X),
            asm.BMI("NEXT"),                        # (float)
            asm.LDA(absorbed, asm.ABS_X),
            asm.ORA(nullified, asm.ABS_X),
            asm.AND(self.EARTH_ELEMENT, asm.IMM8),
            asm.BNE("NEXT"),
            asm.LDA(entity_bit, asm.ABS_X),
            asm.TRB(targets, asm.DIR),
            "NEXT",
            asm.DEX(),
            asm.DEX(),
            asm.BPL("CHARACTER"),
            "DONE",
            asm.RTL(),
        ]
        for_strike = Write(Bank.F0, src, "final boss: atmorpheus's aftershock")

        for address, code, name in ((pointer, for_target, "attacks"), (pointer_for_strike, for_strike, "aftershock")):
            space = Write(Bank.C2, [
                asm.JSL(code.start_address_snes),
                asm.RTS(),
            ], f"final boss: atmorpheus's {name} call")
            Reserve(address, address + 1, f"final boss: atmorpheus's {name} pointer").write(
                list((space.start_address & 0xffff).to_bytes(2, "little")))

    def battle_mod(self):
        import graphics.atmorpheus as atmorpheus_sprite
        from data.spell_names import name_id

        self.half_damage_mod(self.HALF)
        # the recoil of ravage and despoil can kill him in the middle of his own counterattack
        self.death_in_own_counter_mod()
        self.spared_condition_mod()
        if not self.hard_mode:
            self.half_wait_mod(self.HALF_WAIT)
        self.giant_sprite_mod(self.atma_weapon, scale = self.SCALE,
                              palette = atmorpheus_sprite.palette(self.monster_palette(self.atma_weapon)))

        # ravage looks and sounds like final kefka's special attack (havoc wing)
        self.attack_special_animation_mod(name_id[self.RAVAGE], self.enemy_id)
