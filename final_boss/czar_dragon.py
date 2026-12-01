import graphics.czar_dragon as czar_dragon_sprite
import graphics.czar_fire as czar_fire

from final_boss.final_boss import FinalBoss, ABILITY_DATA_START

class CzarDragon(FinalBoss):
    # czardragon, a boss the game has an enemy for and never uses: here with the looks a later
    # release gave him (graphics/czar_dragon.py). his magic is the highest of each of the eight
    # elements, and his blows are fewer than final kefka's. final kefka's stats, with more speed
    # and magic defense and less defense
    #
    #   Goner       Megiddo: it also sets one status, chosen for each one it hits
    #   Revenger    Terror: drains the whole party, and he gets what they lose
    #   Havoc Wing  Royal Claw: 7/8 of one character's hp (a new attack, with the looks of his special)
    NAME = "CzarDragon"
    SKETCH = "Ultima"                  # sketched: ultima
    SPEED, DEFENSE, MAGIC_DEFENSE = 1.2, 0.9, 1.2   # of final kefka's
    MAGIC = 1.15                            # his magic power (final kefka's is 8: 9)

    CZAR_DRAGON = 311                       # the unused enemy (a dragon, with graphics as his are)
    SCALE = (1, 1)                          # his sprite is 118x111 pixels: as it is
    LOWER = 16                              # pixels: clear of the boxes at the top
    FIRE_MOVE = (1, -1)                     # the fire: 16 pixels left and 16 up from the laughing head's place

    ABILITY_NAMES = {
        "Goner"     : "Megiddo",
        "Revenger"  : "Terror",
    }
    GONER_TEXT = "Mwa ha ha... Prepare yourselves!<wait 60 frames><end>"

    # the highest attack of each element that an enemy can use on the party
    FIRE, ICE, BOLT, POISON = "Fire 3", "Ice 3", "Bolt 3", "Bio"
    WIND, PEARL, EARTH, WATER = "Aero", "Pearl", "Quake", "El Nino"
    # he takes half the damage of fire, ice and bolt (the magic a party has most of), absorbs wind
    # (merton, fire and wind, hits both sides: it heals him) and takes the damage of the others:
    # of poison too, where final kefka takes none. (final kefka flies, and so does every final
    # boss: what misses those who float, as quake does, misses him. not to be set again with an
    # enemy's float flag: with it he dies as any monster does, without the final death)
    HALF_ELEMENTS = 0x01 | 0x02 | 0x04
    WIND_ELEMENT, POISON_ELEMENT = 0x10, 0x08
    MERTON, N_CROSS, GIGA_VOLT = "Merton", "N. Cross", "Giga Volt"      # at 53% hp and below

    # megiddo: one of these for each one it hits (status byte 0 to 2, status), unless protected
    MEGIDDO_STATUSES = [
        (0, 0x01),      # dark
        (0, 0x04),      # poison
        (0, 0x20),      # imp
        (1, 0x08),      # mute
        (1, 0x20),      # muddle
        (1, 0x80),      # sleep
        (2, 0x04),      # slow
        (2, 0x10),      # stop
    ]

    TERROR_SOURCE, TERROR_POWER = "Drain", 150
    ALL_CHARACTERS = 0x43                   # target

    # royal claw, where kefka has havoc wing: an attack of its own (in the place of confusion,
    # which nothing uses) that takes 7/8 of the hp one character has. lode stone's data (3/4, one
    # target, and as all of its kind it misses those protected from instant death), as a blow: it
    # is dodged, an image takes it and it misses the vanished, as his battle
    ROYAL_CLAW, ROYAL_CLAW_NAME, ROYAL_CLAW_SOURCE = "Confusion", "Royal Claw", "Lode Stone"
    ROYAL_CLAW_SIXTEENTHS = 14
    FLAGS1_BYTE, FLAGS3_BYTE, MP_BYTE, POWER_BYTE, HIT_RATE_BYTE = 2, 4, 5, 6, 8    # in an attack's data
    PHYSICAL = 0x01                                 # flags 1
    NOT_DODGED = 0x20                               # flags 3
    BLOW_HIT_RATE = 100                             # the hit rate of the enemies' own blows

    # what he has where final kefka does nothing, and for poison and water at their strongest
    FLARE, FLARE_STAR, BIO_BLAST, AQUA_RAKE = "Flare", "Flare Star", "Bio Blast", "Aqua Rake"

    def enemies_mod(self, enemies):
        czar = self.enemy(enemies)
        czar.name = self.NAME
        czar.speed = min(round(czar.speed * self.SPEED), 2 ** 8 - 1)
        czar.magic = min(round(czar.magic * self.MAGIC), 2 ** 8 - 1)
        czar.defense = min(round(czar.defense * self.DEFENSE), 2 ** 8 - 1)
        czar.magic_defense = min(round(czar.magic_defense * self.MAGIC_DEFENSE), 2 ** 8 - 1)
        czar.immune_elements &= ~self.POISON_ELEMENT
        czar.absorb_elements |= self.WIND_ELEMENT

    def scripts_mod(self, scripts):
        # (his battle program is written out in final_boss/README.md: keep it up to date with this)
        import data.enemy_script_commands as ai_instr
        from data.spell_names import name_id

        battle, special, train, revenger, nothing = (
            name_id[name] for name in ["Battle", "Special", "Train", "Revenger", "Nothing"])
        fire, ice, bolt, poison, wind, pearl, earth, water = (name_id[name] for name in [
            self.FIRE, self.ICE, self.BOLT, self.POISON, self.WIND, self.PEARL, self.EARTH, self.WATER])
        claw, flare, flare_star, bio_blast, aqua_rake = (name_id[name] for name in [
            self.ROYAL_CLAW, self.FLARE, self.FLARE_STAR, self.BIO_BLAST, self.AQUA_RAKE])
        script = scripts.get_script(self.ENEMY)
        instructions = script.instructions

        # above 53% hp, after fallen one: the six turns in their order
        blow = ai_instr.RandomAttack(battle, nothing, special)
        blows = [index for index, instruction in enumerate(instructions) if instruction == blow]
        assert len(blows) == 3
        instructions[blows[0]] = ai_instr.RandomAttack(fire, ice, bolt)
        script.replace(ai_instr.RandomAttack(name_id["Fire 3"], train, special),
                       ai_instr.RandomAttack(battle, flare, claw))
        instructions[blows[1]] = ai_instr.RandomAttack(poison, wind, earth)
        script.replace(ai_instr.RandomAttack(name_id["Ice 3"], train, special),
                       ai_instr.RandomAttack(battle, train, flare_star))
        instructions[blows[2]] = ai_instr.RandomAttack(pearl, water, train)
        script.replace(ai_instr.RandomAttack(name_id["Bolt 3"], nothing, special),
                       ai_instr.RandomAttack(battle, aqua_rake, claw))

        # at 53% hp and below, the turns after goner (megiddo; revenger is terror)
        script.replace(ai_instr.RandomAttack(special, train, revenger),
                       ai_instr.RandomAttack(name_id[self.MERTON], name_id[self.N_CROSS], revenger))
        script.replace(ai_instr.RandomAttack(special, nothing, nothing),
                       ai_instr.RandomAttack(name_id[self.GIGA_VOLT], bio_blast, flare))
        script.replace(ai_instr.RandomAttack(train, special, revenger),
                       ai_instr.RandomAttack(wind, earth, revenger))
        script.replace(ai_instr.RandomAttack(special, special, nothing),
                       ai_instr.RandomAttack(pearl, water, claw))

        # fallen one is his first turn only (where the battle's first turn is known, once, as he
        # appears: before the party has a turn), and no longer the first of the turns above 53% hp
        fallen_one = [ai_instr.SetTarget(self.ALL_CHARACTERS), ai_instr.Spell(name_id["Fallen One"])]
        instructions = script.instructions
        end = instructions.index(ai_instr.EndMainLoop())
        start = next(index for index in range(end) if instructions[index:index + 3] == fallen_one + [ai_instr.EndTurn()])
        del instructions[start:start + 3]
        first_turn = instructions.index(ai_instr.EndIf())
        script.insert(first_turn, fallen_one)

    def data_mod(self, data):
        from data.spell_names import name_id
        from data.ability_data import AbilityData
        NOT_REFLECTABLE, RUNIC = 0x02, 0x08     # flags2
        NOT_DODGED = 0x20                       # flags3

        self.rename_abilities(data, self.ABILITY_NAMES)
        self.goner_text_mod(data, self.GONER_TEXT, room = True)

        self.random_status_mod(data, name_id["Goner"], self.MEGIDDO_STATUSES)

        # royal claw
        claw = self.new_attack_mod(data, name_id[self.ROYAL_CLAW], name_id[self.ROYAL_CLAW_SOURCE], self.ROYAL_CLAW_NAME)
        flags = data.rom.get_bytes(claw + self.FLAGS1_BYTE, 1)[0]
        data.rom.set_bytes(claw + self.FLAGS1_BYTE, [flags | self.PHYSICAL])
        flags = data.rom.get_bytes(claw + self.FLAGS3_BYTE, 1)[0]
        data.rom.set_bytes(claw + self.FLAGS3_BYTE, [flags & ~self.NOT_DODGED & 0xff])
        data.rom.set_bytes(claw + self.HIT_RATE_BYTE, [self.BLOW_HIT_RATE])
        data.rom.set_bytes(claw + self.MP_BYTE, [0])
        data.rom.set_bytes(claw + self.POWER_BYTE, [self.ROYAL_CLAW_SIXTEENTHS])

        # terror: revenger becomes the drain spell on the whole party, with revenger's animation.
        # it can not be reflected, absorbed by runic or dodged
        revenger = ABILITY_DATA_START + name_id["Revenger"] * AbilityData.DATA_SIZE
        revenger_targets = data.rom.get_bytes(revenger, 1)[0]       # all of the other side

        terror = AbilityData(name_id["Revenger"], data.spells.spells[name_id[self.TERROR_SOURCE]].ability_data())
        terror.targets = revenger_targets
        terror.flags2 = (terror.flags2 | NOT_REFLECTABLE) & ~RUNIC
        terror.flags3 |= NOT_DODGED
        terror.power = self.TERROR_POWER
        data.rom.set_bytes(revenger, terror.ability_data())

    def battle_mod(self):
        from data.spell_names import name_id
        self.half_damage_mod(self.HALF_ELEMENTS)
        self.attack_special_animation_mod(name_id[self.ROYAL_CLAW], self.enemy_id)     # as havoc wing looks
        self.giant_sprite_mod(self.CZAR_DRAGON, pixels = czar_dragon_sprite.pixels(),
                              palette = czar_dragon_sprite.palette(), scale = self.SCALE, lower = self.LOWER)

        # he charges up before megiddo as final kefka does before goner. for the laughing head, his
        # eye flashes and fire comes out of his nostrils: a picture of them is shown over his head,
        # and taken away
        self.goner_sprite_mod(czar_fire.pixels(), czar_fire.palette(), self.FIRE_MOVE)
