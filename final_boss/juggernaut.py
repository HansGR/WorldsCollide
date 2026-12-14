from memory.space import Reserve, Read

from final_boss.final_boss import FinalBoss, ABILITY_DATA_START


class Juggernaut(FinalBoss):
    # tunnelarmr, giant: armor that blows do little to, and that answers magic. final kefka's stats
    # with much more defense and less magic defense, weak to bolt and water as tunnelarmr is
    #
    #   Havoc Wing  Drill: a blow of its own, weaker and whatever the defense, with the looks of tunnelarmr's
    #   Goner       Soul Flare: it takes from hp twice what it takes from mp, and no more than twice the mp there is
    #   HyperDrive  Crush, with the looks of io's
    #   Revenger    (mirrorcast in its place: he casts the esper that one of the party has equipped)
    NAME = "Juggernaut"
    SKETCH = "Flare Star"              # sketched: flare star
    DEFENSE, MAGIC_DEFENSE, SPEED = 1.8, 0.75, 1.75     # of final kefka's
    MAGIC = 2.0                             # his magic power (final kefka's is 8): his spells do about 1.75x

    TUNNEL_ARMOR = "TunnelArmr"
    # drill, where kefka has havoc wing (his special: 4x his battle, which defense lowers): an attack
    # of its own, in the place of confusion, which nothing uses. a blow with half the power of his
    # battle whatever the defense, and dodged as his battle is
    DRILL, DRILL_NAME, DRILL_SOURCE = "Confusion", "Drill", "Tentacle"
    DRILL_BATTLE_POWER = 0.5                # of his battle's
    MONSTER_VIGOR = 60                      # a monster's is 56 to 63, chosen as the battle begins
    ONE_TARGET = 0x41                       # an attack's targets
    FLAGS1_BYTE, FLAGS3_BYTE, HIT_RATE_BYTE = 2, 4, 8
    NO_DEFENSE, NOT_DODGED = 0x20, 0x20     # of flags 1, of flags 3
    BLOW_HIT_RATE = 100                     # the hit rate of the enemies' own blows
    SHADOW_COLOR, SHADOW_ROWS = 1, 12
    SCALE = (4, 3)                          # his sprite is 95x59 pixels without its shadow: 127 wide is the most that fits
    LOWER = 40                              # pixels: clear of the boxes at the top, and lower still
    LOGO_MOVE = (3, -2)                     # the glow of his logo, in steps of 16 pixels to the left and down

    BOLT, WATER = 0x04, 0x80                # elements

    # the armors' attacks, where final kefka has fire 3, ice 3 and bolt 3
    LASERS = ["Atomic Ray", "Shrapnel", "Diffuser"]

    # hit by magic: one of these, at any hp
    MAGIC, X_MAGIC, LORE, SUMMON = 0x02, 0x17, 0x0c, 0x19       # commands
    MAGIC_ANSWERS = ["TekBarrier", "HyperDrive"]    # safe and reflect on himself if he has no reflect, or else his crush

    ABILITY_NAMES = {
        "Goner"         : "Soul Flare",
        "HyperDrive"    : "Crush",
        "Revenger"      : "MirrorCast",     # (what his mirrorcast is named by: he does not use the attack)
    }
    GONER_TEXT = "MagiTek engine going critical!<wait 60 frames><end>"
    SOUL_FLARE_POWER = 180                   # 18x rasp's
    SOUL_FLARE_EFFECT = 0x47                 # a special effect that does nothing
    POWER_BYTE = 6                          # in an attack's data

    LAUNCHER = "Launcher"
    IO = "Io"                               # crush is his special attack

    # mirrorcast: the esper he does not cast (ragnarok changes its target into an item), and what
    # he does if there is none to cast. with palidor he jumps, and lands on one of the party
    NO_MIRROR_CASTS = {"Ragnarok" : 16}
    GOLEM_HP = 9999                         # the wall golem makes for him: the damage of physical attacks it takes

    # statuses final kefka is protected from and he is not: the party's espers set them on him
    # with mirrorcast (fenrir, phantom, carbunkl, zoneseek, kirin) and the party can
    STATUSES = ["image", "clear", "reflect", "safe", "shell", "regen", "seizure"]
    # (regen for kirin. the game takes one of regen and seizure being blocked for both, so he can be
    # sapped as well)
    FIX_VANISH_DOOM = True                  # (clear, without the fix: a spell that kills would not miss him)
    NO_MIRROR_CAST = "Diffuser"

    HIT_BY_COMMAND, NOT_CHARGING = 0x01, 0x15                   # script conditions
    HIT_BY_SPELL = 0x02                                         # script condition: the spell he was last hit with
    LACKS_STATUS, SELF, REFLECT = 0x09, 0x36, 23                # a script condition, its target and the status's number
    SET_STATUS, SHELL = 0x0b, 21                                # a script's misc command: a status on himself (its number)
    DEFAULT, ALL_CHARACTERS, RANDOM_CHARACTER = 0x47, 0x43, 0x44    # targets: the attack's own, the party, one of it

    def enemies_mod(self, enemies):
        self.tunnel_armor = enemies.get_enemy(self.TUNNEL_ARMOR)
        self.io = enemies.get_enemy(self.IO)
        juggernaut = self.enemy(enemies)
        juggernaut.name = self.NAME
        # a blow's damage goes with (4 x power + vigor), and the enemy's "vigor" here is the power of his
        # battle: drill has the power that is this part of it
        self.drill_power = max(1, round(((4 * juggernaut.vigor + self.MONSTER_VIGOR) * self.DRILL_BATTLE_POWER - self.MONSTER_VIGOR) / 4))
        juggernaut.speed = min(round(juggernaut.speed * self.SPEED), 2 ** 8 - 1)
        juggernaut.magic = min(round(juggernaut.magic * self.MAGIC), 2 ** 8 - 1)
        juggernaut.defense = min(round(juggernaut.defense * self.DEFENSE), 2 ** 8 - 1)
        juggernaut.magic_defense = min(round(juggernaut.magic_defense * self.MAGIC_DEFENSE), 2 ** 8 - 1)
        juggernaut.weak_elements |= self.BOLT | self.WATER
        for status in self.STATUSES:
            setattr(juggernaut.status_immunities, status, 0)

    def scripts_mod(self, scripts):
        # (his battle program is written out in final_boss/README.md: keep it up to date with this)
        import data.enemy_script_commands as ai_instr
        from data.spell_names import name_id

        special, train, nothing, battle, meteor, ultima, fallen_one = (name_id[name] for name in [
            "Special", "Train", "Nothing", "Battle", "Meteor", "Ultima", "Fallen One"])
        drill, crush, launcher, missile, flare_star, shrapnel = (name_id[name] for name in [
            self.DRILL, "HyperDrive", self.LAUNCHER, "Missile", "Flare Star", "Shrapnel"])
        schiller, grav_bomb, giga_volt, wave_cannon = (name_id[name] for name in ["Schiller", "Grav Bomb", "Giga Volt", "WaveCannon"])
        script = scripts.get_script(self.ENEMY)

        # above 53% hp: more of the armors' attacks where kefka does nothing. schiller, grav bomb
        # and giga volt in the three turns of battle, nothing or his special, in that order
        blow = ai_instr.RandomAttack(battle, nothing, special)
        blows = [index for index, instruction in enumerate(script.instructions) if instruction == blow]
        assert len(blows) == 3
        for index, turn in zip(blows, ((battle, schiller, special), (shrapnel, grav_bomb, special), (battle, giga_volt, special))):
            script.instructions[index] = ai_instr.RandomAttack(*turn)

        # above 53% hp, every other turn: the armors' attacks, and the launcher where kefka has train
        fire, ice, bolt = (name_id[name] for name in self.LASERS)
        script.replace(ai_instr.RandomAttack(name_id["Fire 3"], train, special), ai_instr.RandomAttack(fire, launcher, special))
        script.replace(ai_instr.RandomAttack(name_id["Ice 3"], train, special), ai_instr.RandomAttack(ice, launcher, special))
        script.replace(ai_instr.RandomAttack(name_id["Bolt 3"], nothing, special), ai_instr.RandomAttack(bolt, wave_cannon, special))

        # at 53% hp and below, the turns after goner (soul flare): mirrorcast for revenger, flare
        # star (io's) and shrapnel for the trains, and the launcher in one roll of the last
        from data.enemy_script_custom_commands import MIRROR_CAST
        scripts.enemy_script_custom_commands.command_attacks_mod(
            {}, mirror_cast = (list(self.NO_MIRROR_CASTS.values()), name_id[self.NO_MIRROR_CAST], self.enemy_id, name_id["Revenger"]))
        revenger = name_id["Revenger"]
        script.replace(ai_instr.RandomAttack(special, train, revenger), ai_instr.RandomAttack(special, flare_star, MIRROR_CAST))
        script.replace(ai_instr.RandomAttack(train, special, revenger), ai_instr.RandomAttack(shrapnel, special, MIRROR_CAST))
        script.replace(ai_instr.RandomAttack(special, special, nothing), ai_instr.RandomAttack(special, launcher, grav_bomb))
        script.replace(ai_instr.RandomAttack(special, nothing, nothing), ai_instr.RandomAttack(special, wave_cannon, giga_volt))

        # soul flare also gives him shell (both times he has it)
        goners = [index for index, instruction in enumerate(script.instructions) if instruction == ai_instr.Spell(name_id["Goner"])]
        assert len(goners) == 2
        for index in reversed(goners):
            script.insert(index + 1, [ai_instr.Misc(self.SET_STATUS, self.SHELL)])

        # below 13% hp: crush twice where kefka has meteor
        instructions = script.instructions
        end = instructions.index(ai_instr.EndMainLoop())
        last = instructions.index(ai_instr.Spell(meteor), 0, end)
        assert instructions[last - 1] == ai_instr.SetTarget(self.DEFAULT)
        instructions[last - 1:last + 1] = [ai_instr.SetTarget(self.RANDOM_CHARACTER), ai_instr.Spell(crush)] * 2

        # launcher where kefka has fallen one: in his first turn (where the battle's first turn is
        # known, once, as he appears: before the party has a turn), and as the last of the turns
        # above 53% hp where fallen one was the first, so that it is not his next turn as well
        opening = [ai_instr.SetTarget(self.ALL_CHARACTERS), ai_instr.Spell(fallen_one), ai_instr.EndTurn()]
        end = instructions.index(ai_instr.EndMainLoop())
        start = next(index for index in range(end) if instructions[index:index + 3] == opening)
        del instructions[start:start + 3]
        end -= 3
        instructions[end:end] = [ai_instr.EndTurn(), ai_instr.SetTarget(self.DEFAULT), ai_instr.Spell(launcher)]
        first_turn = instructions.index(ai_instr.EndIf())
        script.insert(first_turn, [ai_instr.SetTarget(self.DEFAULT), ai_instr.Spell(launcher)])

        # hit below 17% hp: blaster (io's) where kefka has ultima
        script.replace(ai_instr.RandomAttack(nothing, battle, ultima), ai_instr.RandomAttack(nothing, battle, name_id["Blaster"]))

        # drill for his special, wherever he has it
        for instruction in script.instructions:
            if isinstance(instruction, ai_instr.RandomAttack):
                for attack in ("attack1", "attack2", "attack3"):
                    if getattr(instruction, attack) == special:
                        setattr(instruction, attack, drill)

        # hit by a spell (magic, x-magic, a lore or an esper): he answers, before what else he does
        # when he is hit and after what he does when he dies. also while he charges up, when
        # kefka's own answers are not given: at 53% hp and below that is half of the time or more
        instructions = script.instructions
        counters = instructions.index(ai_instr.EndIf(), instructions.index(ai_instr.EndMainLoop()))
        barrier, crush_answer = (name_id[name] for name in self.MAGIC_ANSWERS)
        # in his hard mode (-fbhm) that is every time, dispel too. otherwise dispel is not
        # answered at all (so it can take his reflect off, and a spell can follow), and with
        # reflect he answers 1 time in 3
        # (the spell he was last hit with is kept through hits that are not spells, the command
        # is not: the command first, or every hit after a dispel would go unanswered)
        nothing, dispel = name_id["Nothing"], name_id["Dispel"]
        crush_spell = ai_instr.Spell(crush_answer) if self.hard_mode else ai_instr.RandomAttack(crush_answer, nothing, nothing)
        answer = [] if self.hard_mode else [
            ai_instr.If(self.HIT_BY_COMMAND, self.MAGIC, self.X_MAGIC),
            ai_instr.If(self.HIT_BY_SPELL, dispel, dispel),
            ai_instr.EndIf(),
        ]
        for commands in ((self.MAGIC, self.X_MAGIC), (self.LORE, self.SUMMON)):
            answer += [
                # without reflect: tekbarrier (it can be reflected itself: with reflect it would bounce to the party)
                ai_instr.If(self.HIT_BY_COMMAND, *commands),
                ai_instr.If(self.LACKS_STATUS, self.SELF, self.REFLECT),
                ai_instr.SetTarget(self.DEFAULT),       # its own target: the conditions leave others
                ai_instr.Spell(barrier),
                ai_instr.EndIf(),
                # with it: crush
                ai_instr.If(self.HIT_BY_COMMAND, *commands),
                ai_instr.SetTarget(self.DEFAULT),
                crush_spell,
                ai_instr.EndIf(),
            ]
        script.insert(counters + 1, answer)

    def data_mod(self, data):
        from data.spell_names import name_id

        self.rename_abilities(data, self.ABILITY_NAMES)
        self.goner_text_mod(data, self.GONER_TEXT, room = True)

        # soul burn: goner with 12x the power of rasp, which takes as much from mp as from hp
        goner = ABILITY_DATA_START + name_id["Goner"] * 14
        data.rom.set_bytes(goner + self.POWER_BYTE, [self.SOUL_FLARE_POWER])
        self.mp_damage_mod(data, name_id["Goner"], self.SOUL_FLARE_EFFECT, mp_cap = True, hp_twice = True)

        # drill
        drill = self.new_attack_mod(data, name_id[self.DRILL], name_id[self.DRILL_SOURCE], self.DRILL_NAME)
        data.rom.set_bytes(drill, [self.ONE_TARGET])
        data.rom.set_bytes(drill + self.FLAGS1_BYTE, [data.rom.get_bytes(drill + self.FLAGS1_BYTE, 1)[0] | self.NO_DEFENSE])
        data.rom.set_bytes(drill + self.FLAGS3_BYTE, [data.rom.get_bytes(drill + self.FLAGS3_BYTE, 1)[0] & ~self.NOT_DODGED & 0xff])
        data.rom.set_bytes(drill + self.HIT_RATE_BYTE, [self.BLOW_HIT_RATE])
        data.rom.set_bytes(drill + self.POWER_BYTE, [self.drill_power])

    def battle_mod(self):
        self.giant_sprite_mod(self.tunnel_armor, self.SHADOW_COLOR, self.SHADOW_ROWS,
                              scale = self.SCALE, lower = self.LOWER,
                              palette = self.chrome(self.monster_palette(self.tunnel_armor)))
        self.golem_mod(self.GOLEM_HP)

        # with palidor's mirrorcast he is carried off, and lands on one of the party
        self.carried_jump_mod()

        # drill is shown as tunnelarmr's special attack is, and crush (hyperdrive) as io's
        from data.spell_names import name_id
        self.attack_special_animation_mod({
            name_id[self.DRILL]     : self.tunnel_armor,
            name_id["HyperDrive"]   : self.io,
        })

        # he charges up before soul flare as final kefka does before goner. in the place of the
        # laughing head the logo on his nose glows, and rays go up and to the right from it
        import graphics.juggernaut_logo as juggernaut_logo
        self.goner_sprite_mod(juggernaut_logo.pixels(), juggernaut_logo.palette(), self.LOGO_MOVE)

    @staticmethod
    def chrome(palette):
        # tunnelarmr's palette in chrome: his purple body (colors 3 to 7) in a dark cerulean chrome, and
        # his wheels and claws (8 to 11, and 14: olive) in bright chrome with a little blue. the red
        # of the mark on his nose (12 and 15), the white and the dark outline stay
        BODY, WHEELS = range(3, 8), [8, 9, 10, 11, 14]
        DARK, BRIGHT = 0.90, 1.25
        BODY_TINT, WHEELS_TINT = (0.45, 1.05, 1.30), (0.94, 0.98, 1.10)
        colors = list(palette)
        for index, (red, green, blue) in enumerate(palette):
            if index in BODY or index in WHEELS:
                body = index in BODY
                brightness = (0.30 * red + 0.59 * green + 0.11 * blue) * (DARK if body else BRIGHT)
                colors[index] = tuple(min(max(round(brightness * tint), 0), 31) for tint in (BODY_TINT if body else WHEELS_TINT))
        return colors
