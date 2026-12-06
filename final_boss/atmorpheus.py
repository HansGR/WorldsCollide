from memory.space import Bank, Reserve, Write, Read
import instruction.asm as asm

from final_boss.final_boss import FinalBoss, ABILITY_DATA_START

class Atmorpheus(FinalBoss):
    # the big brother of atmaweapon and atma, with their looks in colors of his own: much defense,
    # healing of his own, and many weaknesses. he reflects spells, and does not float as final
    # kefka does: his own quake hits him. final kefka's stats with 1.5x the defense and magic defense
    #
    #   Havoc Wing  Pierce: 2000 damage, whatever the defenses
    #   HyperDrive  Breach: 3000 damage, whatever the defenses
    #   Goner       Empower: half of each of the party's most hp and poison, and he gains 6666 hp and regen
    #   Fallen One  (he does not have it: his first attack is meteo and two blow fish, once)
    NAME = "Atmorpheus"
    SKETCH = "Quake"                   # sketched: quake, which he is weak to (and which hits the party too)
    ATMA_WEAPON = "AtmaWeapon"
    DEFENSE, MAGIC_DEFENSE = 1.5, 1.5       # of final kefka's
    SCALE = (1, 1)                          # atmaweapon's sprite is 128x128 pixels: as it is

    FIRE, ICE, BOLT, POISON, WIND, PEARL, EARTH, WATER = 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80
    ABSORBS, NULLIFIES, WEAK_TO = BOLT | FIRE, PEARL, EARTH | WATER | WIND | POISON     # (ice: as it is)

    ABILITY_NAMES = {
        "Goner"         : "Empower",
        "HyperDrive"    : "Breach",
    }
    PIERCE = "Confusion"                    # an attack no script, sketch, control or rage uses: his pierce
    PIERCE_NAME = "Pierce"

    # what his own attacks do is one special effect (one that does nothing in the game), which
    # tells them apart by their power
    EFFECT = 0x45
    PIERCE_POWER, BREACH_POWER, EMPOWER_POWER = 1, 2, 3
    PIERCE_DAMAGE, BREACH_DAMAGE, EMPOWER_HEALING = 2000, 3000, 6666
    POISON_STATUS, REGEN_STATUS = 0x04, 0x02            # in status bytes 1 and 3
    NO_DEFENSE_NO_SPLIT = 0x60              # flags 1: as blow fish

    RANDOM_CHARACTER, DEFAULT, ATTACKER = 0x44, 0x47, 0x47      # targets: one of the party at random; the attack's own, or who hit him last
    OPENING_BLOW_FISH = 2
    BIT_CLEAR, SET_BIT, OWN_VARIABLE, OPENED_BIT = 0x15, 0x01, 0x24, 1     # script condition and command; final kefka's script uses bit 0
    NOT_CHARGING, HIT = 0x15, 0x05          # script conditions

    def enemies_mod(self, enemies):
        self.atma_weapon = enemies.get_enemy(self.ATMA_WEAPON)
        atmorpheus = self.enemy(enemies)
        atmorpheus.name = self.NAME
        atmorpheus.special_name = self.PIERCE_NAME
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

        (nothing, bolt, revenger, merton, w_wind, flare, pearl_wind, meteo, quake, quartr, quasar, raid,
         blow_fish, bolt_edge, water_edge, grand_train) = (name_id[name] for name in [
            "Nothing", "Bolt 3", "Revenger", "Merton", "W Wind", "Flare", "Pearl Wind", "Meteo", "Quake", "Quartr",
            "Quasar", "Raid", "Blow Fish", "Bolt Edge", "Water Edge", "GrandTrain"])
        pierce, breach, empower = name_id[self.PIERCE], name_id["HyperDrive"], name_id["Goner"]
        script = scripts.get_script(self.ENEMY)
        instructions = script.instructions

        def turns(*attacks):
            # a turn for each: one attack, or one of three. each names its target as the attack's
            # own (the party for what harms, him for pearl wind), as final kefka's turns do:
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

        instructions[first_turn + 1:end] = (
            # below 13% hp: empower with no turn to charge up, then two turns
            [last_phase]
            + turns(empower, (breach, quasar, flare), (meteo, raid, quasar))
            + [ai_instr.EndIf()]
            # at 53% hp and below: empower, then three turns
            + [second_phase]
            + turns(empower, (meteo, quake, breach), (merton, quake, quartr), (empower, pearl_wind, quake))
            + [ai_instr.EndIf()]
            # above 53% hp: five turns
            + turns((bolt, revenger, pierce), (pierce, breach, merton), (pierce, revenger, water_edge),
                    (breach, w_wind, flare), (pearl_wind, revenger, pierce))
        )

        # his opening move, once: meteo, and two blow fish, each for one of the party at random
        # (it can be the same one twice). not as he appears (which is before the party can act:
        # they come to him from three fights, and it can kill) but in his next turn, after a wait
        # of his: a block of its own after the first turn's, done once (a bit of his variable
        # that the first turn's block uses)
        opener = [ai_instr.SetTarget(self.DEFAULT), ai_instr.Spell(meteo)]
        for _ in range(self.OPENING_BLOW_FISH):
            opener += [ai_instr.SetTarget(self.RANDOM_CHARACTER), ai_instr.Spell(blow_fish)]
        script.insert(first_turn + 1, [
            ai_instr.If(self.BIT_CLEAR, self.OWN_VARIABLE, self.OPENED_BIT),
            ai_instr.Bits(self.SET_BIT, self.OWN_VARIABLE, self.OPENED_BIT),
        ] + opener + [ai_instr.EndTurn(), ai_instr.EndIf()])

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
                       ai_instr.RandomAttack(breach, grand_train, blow_fish))
        script.replace(ai_instr.RandomAttack(nothing, name_id["Battle"], name_id["HyperDrive"]),
                       ai_instr.RandomAttack(blow_fish, pierce, raid))
        script.insert(len(script.instructions) - 1, [
            ai_instr.EndIf(),
            ai_instr.If(self.NOT_CHARGING, 0x00, 0x00),
            ai_instr.If(self.HIT, 0x00, 0x00),
            ai_instr.SetTarget(self.ATTACKER),
            ai_instr.RandomAttack(blow_fish, bolt_edge, nothing),
        ])

    def data_mod(self, data):
        from data.spell_names import name_id
        from data.ability_data import AbilityData
        FLAGS_1, MP, POWER, EFFECT, STATUS_1 = 2, 5, 6, 9, 10      # in an attack's data

        self.rename_abilities(data, self.ABILITY_NAMES)

        def set_byte(address, offset, value):
            data.rom.set_bytes(address + offset, [value])

        def own(address, power):
            flags = data.rom.get_bytes(address + FLAGS_1, 1)[0]
            set_byte(address, FLAGS_1, flags | self.NO_DEFENSE_NO_SPLIT)
            set_byte(address, POWER, power)
            set_byte(address, EFFECT, self.EFFECT)

        # pierce: a new attack (blow fish, for one of the party), with 2000 damage
        pierce = self.new_attack_mod(data, name_id[self.PIERCE], name_id["Blow Fish"], self.PIERCE_NAME)
        set_byte(pierce, MP, 0)
        own(pierce, self.PIERCE_POWER)

        # breach: hyperdrive with 3000 damage
        own(ABILITY_DATA_START + name_id["HyperDrive"] * AbilityData.DATA_SIZE, self.BREACH_POWER)

        # empower: goner with half of each target's most hp for damage, and poison
        empower = ABILITY_DATA_START + name_id["Goner"] * AbilityData.DATA_SIZE
        own(empower, self.EMPOWER_POWER)
        set_byte(empower, STATUS_1, data.rom.get_bytes(empower + STATUS_1, 1)[0] | self.POISON_STATUS)

        self.effect_mod()

    def effect_mod(self):
        # the special effect of his own attacks, for each target: the damage is set, and nothing
        # changes it (as blow fish's 1000). pierce 2000, breach 3000, and empower half of the
        # target's most hp. with empower he also gains 6666 hp, shown as healing is, and regen
        # y = the target, and the attacker is on the stack (C2/387E pushes x, y and the flags, and
        # calls this). 8 bit a, x and y
        ATTACKER = 5
        TARGET_EFFECTS, STRIKE_EFFECTS = 0x23dcd, 0x242e1
        NOTHING, NOTHING_FOR_STRIKE = 0x388c, 0x3e8a
        FIRST_ENEMY = 8

        damage_modifiers, damage, power = 0x3414, 0x11b0, 0x11a6
        most_hp, healed, status_3_to_set = 0x3c1c, 0x33e4, 0x3de8

        pointer = TARGET_EFFECTS + self.EFFECT * 2
        assert Read(pointer, pointer + 1) == list(NOTHING.to_bytes(2, "little")), "the effect is in use"
        pointer_for_strike = STRIKE_EFFECTS + self.EFFECT * 2
        assert Read(pointer_for_strike, pointer_for_strike + 1) == list(NOTHING_FOR_STRIKE.to_bytes(2, "little"))

        src = [
            asm.STZ(damage_modifiers, asm.ABS),
            asm.LDA(power, asm.ABS),
            asm.CMP(self.EMPOWER_POWER, asm.IMM8),
            asm.BEQ("EMPOWER"),
            asm.CMP(self.BREACH_POWER, asm.IMM8),
            asm.A16(),                              # (keeps the zero flag)
            asm.BEQ("BREACH"),
            asm.LDA(self.PIERCE_DAMAGE, asm.IMM16),
            asm.BRA("SET"),
            "BREACH",
            asm.LDA(self.BREACH_DAMAGE, asm.IMM16),
            asm.BRA("SET"),

            "EMPOWER",
            asm.LDA(ATTACKER, asm.S),
            asm.TAX(),
            asm.CPX(FIRST_ENEMY, asm.IMM8),
            asm.BLT("HALF"),
            asm.LDA(status_3_to_set, asm.ABS_X),
            asm.ORA(self.REGEN_STATUS, asm.IMM8),
            asm.STA(status_3_to_set, asm.ABS_X),
            asm.A16(),
            asm.LDA(self.EMPOWER_HEALING, asm.IMM16),
            asm.STA(healed, asm.ABS_X),
            "HALF",
            asm.A16(),
            asm.LDA(most_hp, asm.ABS_Y),
            asm.LSR(),
            "SET",
            asm.STA(damage, asm.ABS),
            asm.A8(),
            asm.RTS(),
        ]
        space = Write(Bank.C2, src, "final boss: atmorpheus's attacks")
        Reserve(pointer, pointer + 1, "final boss: atmorpheus's attacks pointer").write(
            list((space.start_address & 0xffff).to_bytes(2, "little")))

    def battle_mod(self):
        import graphics.atmorpheus as atmorpheus_sprite
        from data.spell_names import name_id

        self.giant_sprite_mod(self.atma_weapon, scale = self.SCALE,
                              palette = atmorpheus_sprite.palette(self.monster_palette(self.atma_weapon)))

        # pierce looks and sounds like final kefka's special attack (havoc wing)
        self.attack_special_animation_mod(name_id[self.PIERCE], self.enemy_id)
