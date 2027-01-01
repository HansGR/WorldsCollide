from event.event import *
import re
from data.npc import NPC
import boss_rush
from boss_rush.plan import BossRushOptions, FINAL_KEFKA
from boss_rush.roster import ESPER_CANDIDATES, ESPER_PICKS, skill_text

class BossRush(Event):
    """Boss Rush (-rush): the whole game is a tournament in the Coliseum.

    The run is planned by the boss_rush package (no rom involved); this event
    writes the plan into the game.  arena_mod() is called by Events after every
    other event has been modified, so the world those events build is still in
    the rom, just out of reach: the game starts in the Coliseum (see Start) and
    nothing leads out of it.
    """
    COLISEUM = 0x19d                # main hall, Siegfried's room and the back room are one map
    START_X, START_Y = 23, 13

    HALL_EXIT = (22, 16)            # the doorway to the world map
    PROMOTER_X, PROMOTER_Y = 23, 5

    # the upper floor, left and right of the promoter; the party looks at them from the row below
    ESPER_PEDESTALS = [(17, 5), (18, 5), (19, 5), (20, 5), (26, 5), (27, 5), (28, 5), (29, 5)]
    MANAGER_X, MANAGER_Y = 20, 11   # changes the lineup
    TRAINER_X, TRAINER_Y = 26, 11   # keeps the reserves level with the roster

    ARENA_BACKGROUND = 0x1c         # the battle background of the coliseum's own matches

    FINAL_ROOM = 0x164              # where the ending expects the last battle to have been
    FINAL_ROOM_X, FINAL_ROOM_Y = 15, 17
    FINAL_BACKGROUND = 0x33

    # an event battle group the game never calls: final kefka by himself
    FINAL_KEFKA_PACK = 305
    FINAL_KEFKA_FORMATION = 514

    def name(self):
        return "Boss Rush"

    def init_event_bits(self, space):
        if self.args.boss_rush:
            space.write(
                field.SetEventWord(event_word.BOSS_RUSH_CHUNK, 0),
                field.SetEventWord(event_word.BOSS_RUSH_FIGHT, 0),
                field.ClearEventBit(npc_bit.BOSS_RUSH_LEVEL_SYNC_OFF),
                field.ClearEventBit(npc_bit.BOSS_RUSH_MAGITEK_UPGRADE),
            )
            for index in range(ESPER_CANDIDATES):
                space.write(
                    field.SetEventBit(npc_bit.BOSS_RUSH_ESPER_PEDESTAL + index),
                )

    def mod(self):
        # see arena_mod: the arena is built once the rest of the world has been
        pass

    def arena_mod(self):
        import random
        options = BossRushOptions(chunks = self.args.boss_rush_chunks,
                                  difficulty = self.args.boss_rush_difficulty,
                                  phunbaba3 = self.args.shuffle_random_phunbaba3)
        self.plan = boss_rush.plan(random, options)

        # the seed's starting party (-sc1..4) is always among the draft's candidates
        start_party = [reward.id for reward in self.events["Start"].rewards
                       if reward.type == RewardType.CHARACTER]
        self.plan.candidates = boss_rush.draft_candidates(
            random, list(range(self.characters.CHARACTER_COUNT)), start_party)

        self.roster = self.roster_plan(random)

        self.packs_mod()
        self.hall_mod()
        self.starting_spells_mod()
        self.esper_draft_mod()
        self.lineup_mod()
        self.level_sync_mod()
        self.awards_mod()
        self.promoter_mod()
        self.opening_mod()
        self.log()

    def roster_plan(self, rng):
        from data.esper_spell_tiers import tiers
        # "no stronger than cure 2 / fire 2": the cure, cure 2 and fire 2 tiers and those between
        starting_tiers = (0, 1, 3, 4, 5)
        spells = [spell for tier in starting_tiers for spell in tiers[tier]
                  if spell not in self.args.remove_learnable_spell_ids]
        espers = [esper for esper in range(self.espers.ESPER_COUNT) if esper not in self.espers.starting_espers]
        characters = list(range(self.characters.CHARACTER_COUNT))
        return boss_rush.roster(rng, self.args.boss_rush_chunks, characters, espers, spells,
                                spell_learners = characters[:-2])   # gogo and umaro learn none

    DIALOG_WIDTH = 219      # pixels of text a dialog window holds on a line
    DIALOG_LINES = 4

    def _dialog(self, text, choices = (), question = None):
        """Allocate a dialog from plain text.

        The text is wrapped to the window (the game wraps too, but counts no lines: what
        it pushes off the page takes the choices with it); "<line>" in it starts a new
        line.  More than a window of lines continues on a next page.  The choices, and
        the question they answer if one is given apart from the text, stay together on
        the last page.
        """
        from data.fonts import widths
        def width(words):
            # a character's name is a token in the text: measure the widest it can be
            return widths.width(re.sub("<[A-Z]+>", "WWWWWW", words))

        def wrap(text):
            lines = []
            for paragraph in text.split("<line>"):
                line = ""
                for word in paragraph.split(" "):
                    if line and width(line + " " + word) > self.DIALOG_WIDTH:
                        lines.append(line)
                        line = word
                    else:
                        line = line + " " + word if line else word
                lines.append(line)
            return lines

        lines = wrap(text)
        pages = [lines[start : start + self.DIALOG_LINES] for start in range(0, len(lines), self.DIALOG_LINES)]
        last = (wrap(question) if question else []) + [f"<choice> ({choice})" for choice in choices]
        if len(pages[-1]) + len(last) > self.DIALOG_LINES:
            pages.append([])
        pages[-1] += last
        return self.dialogs.allocate_dialog("<page>".join("<line>".join(page) for page in pages) + "<end>")

    def _enter_hall_src(self):
        # load the main hall with the party at the foot of the carpet, and show it
        return [
            field.LoadMap(self.COLISEUM, direction.UP, default_music = True,
                          x = self.START_X, y = self.START_Y, fade_in = False, entrance_event = True),
            field.EntityAct(field_entity.PARTY0, True,
                field_entity.CenterScreen(),
            ),
            field.ShowEntity(field_entity.PARTY0),
            field.RefreshEntities(),
            field.FreeScreen(),
            field.FadeInScreen(speed = 4),
            field.WaitForFade(),
        ]

    def opening_mod(self):
        from boss_rush.plan import DRAFT_PICKS
        candidates = self.plan.candidates
        host = candidates[0]    # somebody has to walk the party into the hall

        welcome_dialog = self._dialog(
            f"PROMOTER: Welcome to the tournament!<line>"
            f"{len(candidates)} fighters answered the call.<line>"
            f"Pick the {DRAFT_PICKS} who enter the ring.")
        count_dialog = self._dialog(
            f"PROMOTER: {DRAFT_PICKS} fighters. Not more, not fewer.")

        draft = "DRAFT"
        drafted = "DRAFTED"
        src = [
            field.LongCall(self.teach_starting_spells),
        ]
        for candidate in candidates:
            src += [
                field.CreateEntity(candidate),
                field.RecruitCharacter(candidate),  # recruited for now, so the menu shows them complete
            ]
        src += [
            field.AddCharacterToParty(host, 1),
            field.SetParty(1),
            field.RefreshEntities(),
            field.UpdatePartyLeader(),
            self._enter_hall_src(),
            field.Dialog(welcome_dialog),

            field.RemoveCharacterFromParties(host),
            draft,
            field.FadeOutScreen(),
            field.WaitForFade(),
            field.Call(field.REFRESH_CHARACTERS_AND_SELECT_PARTY),
            # the party was emptied for the draft and stands nowhere: walk the new one in
            field.SetParty(1),
            field.UpdatePartyLeader(),
            self._enter_hall_src(),
            field.BranchIfPartySize(DRAFT_PICKS, drafted),
            field.Dialog(count_dialog),
            field.Branch(draft),

            drafted,
        ]
        for candidate in candidates:
            keep = f"KEEP_{candidate}"
            src += [
                field.BranchIfCharacterInParty(candidate, keep),
                # passed over: out of the menus again, until a later round offers them
                field.ClearEventBit(event_bit.character_recruited(candidate)),
                field.ClearEventBit(event_bit.character_available(candidate)),
                field.DeleteEntity(candidate),
                keep,
            ]
        src += [
            field.SetEventWord(event_word.CHARACTERS_AVAILABLE, DRAFT_PICKS),
            field.RefreshEntities(),
            field.FreeScreen(),
            field.Return(),
        ]
        space = Write(Bank.CC, src, "boss rush opening")

        self.events["Start"].start_game_space.write(
            field.Branch(space.start_address),
        )

    def starting_spells_mod(self):
        # every character starts with a few spells of their own: set them learned, once, as the game begins
        from data.spells import Spells
        learned_spells = 0x1a6e     # one byte per spell, Spells.SPELL_COUNT per character: $ff = learned
        table = []
        for character, spells in self.roster.starting_spells.items():
            for spell in spells:
                table += (character * Spells.SPELL_COUNT + spell).to_bytes(2, "little")
        table += [0xff, 0xff]
        space = Write(Bank.F0, table, "boss rush starting spells")
        spell_table = space.start_address_snes

        src = [
            asm.PHP(),
            asm.AXY16(),
            asm.LDX(0x0000, asm.IMM16),
            "SPELL_LOOP",
            asm.LDA(spell_table, asm.LNG_X),            # a = offset of the character's spell
            asm.CMP(0xffff, asm.IMM16),
            asm.BEQ("RETURN"),
            asm.TAY(),
            asm.A8(),
            asm.LDA(0xff, asm.IMM8),
            asm.STA(learned_spells, asm.ABS_Y),         # learned
            asm.A16(),
            asm.INX(),
            asm.INX(),
            asm.BRA("SPELL_LOOP"),
            "RETURN",
            asm.PLP(),
            asm.RTL(),
        ]
        space = Write(Bank.F0, src, "boss rush teach starting spells")
        self.teach_starting_spells = space.start_address_snes

    def _esper_card(self, esper_id):
        # what the magicite teaches, as the esper menu would show it
        esper = self.espers.espers[esper_id]
        spells = [f"{self.espers.spells.get_name(spell.id)} x{spell.rate}"
                  for spell in esper.spells if spell.id != esper.NO_SPELL]
        bonus = esper.get_bonus_string()
        return "<line>".join([
            esper.get_name(),
            ", ".join(spells) if spells else "Teaches no spells",
            f"At level up: {bonus}" if bonus else "No bonus at level up",
        ])

    def esper_draft_mod(self):
        candidates = self.roster.esper_candidates
        self.espers_drafted = len(self.espers.starting_espers) + ESPER_PICKS    # espers owned once the draft is over

        pedestals = []
        for index in range(len(candidates)):
            pedestal = NPC()
            pedestal.x, pedestal.y = self.ESPER_PEDESTALS[index]
            pedestal.sprite = 106   # magicite
            pedestal.palette = 6
            pedestal.split_sprite = 1
            pedestal.direction = direction.DOWN
            pedestal.event_byte = npc_bit.event_byte(npc_bit.BOSS_RUSH_ESPER_PEDESTAL + index)
            pedestal.event_bit = npc_bit.event_bit(npc_bit.BOSS_RUSH_ESPER_PEDESTAL + index)
            pedestals.append((pedestal, self.maps.append_npc(self.COLISEUM, pedestal)))

        done_dialog = self._dialog(
            f"PROMOTER: That makes {ESPER_PICKS}.<line>"
            f"The rest goes back in the vault.")

        for index, esper in enumerate(candidates):
            name = self.espers.get_name(esper)
            card_dialog = self._dialog(self._esper_card(esper), question = f"Take {name}?", choices = ("Yes", "No"))

            pedestal, pedestal_id = pedestals[index]
            take = "TAKE"
            src = [
                field.DialogBranch(card_dialog, dest1 = take, dest2 = field.RETURN),
                take,
                field.AddEsper(esper),
                field.ClearEventBit(npc_bit.BOSS_RUSH_ESPER_PEDESTAL + index),
                field.HideEntity(pedestal_id),
                field.RefreshEntities(),
                field.Dialog(self.espers.get_receive_esper_dialog(esper)),
                field.ReturnIfEventWordLess(event_word.ESPERS_FOUND, self.espers_drafted),
            ]
            # the last pick: the ones left over are never seen again
            for other in range(len(candidates)):
                src += [
                    field.ClearEventBit(npc_bit.BOSS_RUSH_ESPER_PEDESTAL + other),
                    field.HideEntity(pedestals[other][1]),
                ]
            src += [
                field.RefreshEntities(),
                field.Dialog(done_dialog),
                field.Return(),
            ]
            space = Write(Bank.CC, src, f"boss rush esper draft {name}")
            pedestal.set_event_address(space.start_address)

    def lineup_mod(self):
        # the party select menu, and back into the hall: after every award, and whenever the manager is asked
        src = [
            field.FadeOutScreen(),
            field.WaitForFade(),
            field.Call(field.REFRESH_CHARACTERS_AND_SELECT_PARTY),
            field.SetParty(1),
            field.UpdatePartyLeader(),
            self._enter_hall_src(),
            field.Return(),
        ]
        space = Write(Bank.CC, src, "boss rush change lineup")
        self.change_lineup = space.start_address

        ask_dialog = self._dialog("MANAGER: Want to change the lineup?", choices = ("Yes", "No"))
        change = "CHANGE"
        src = [
            field.DialogBranch(ask_dialog, dest1 = change, dest2 = field.RETURN),
            change,
            field.Call(self.change_lineup),
            field.Return(),
        ]
        space = Write(Bank.CC, src, "boss rush manager")

        manager = NPC()
        manager.x, manager.y = self.MANAGER_X, self.MANAGER_Y
        manager.direction = direction.DOWN
        manager.sprite = 59
        manager.palette = 0
        manager.set_event_address(space.start_address)
        self.maps.append_npc(self.COLISEUM, manager)

    def level_sync_mod(self):
        # after each chunk the characters on the bench are raised to the roster's average level,
        # as a newly recruited character is (never lowered, no esper bonus for the levels, no rest)
        import instruction.c0 as c0
        from memory.space import START_ADDRESS_SNES
        recruited = 0x1edc          # a bit per character
        party_of = 0x1850           # a byte per character: low three bits = the party they are in
        character = 0xeb            # the argument of the routines called
        current_hp = 0x1609         # + character data offset
        current_mp = 0x160d

        src = [
            asm.TDC(),
            "CHARACTER_LOOP",
            asm.STA(character, asm.DIR),
            asm.JSR(0xbaed, asm.ABS),                           # x = a mod 8 (bit), y = a // 8 (byte)
            asm.LDA(recruited, asm.ABS_Y),
            asm.AND(c0.power_of_two_table, asm.LNG_X),
            asm.BEQ("NEXT_CHARACTER"),                          # not on the roster
            asm.TDC(),
            asm.LDA(character, asm.DIR),
            asm.TAY(),
            asm.LDA(party_of, asm.ABS_Y),
            asm.AND(0x07, asm.IMM8),
            asm.BNE("NEXT_CHARACTER"),                          # in the party: levels the honest way

            # the game's routine also fills hp and mp (even at no change of level): a bench that heals
            # would be an inn for free, so they are put back as they were
            asm.JSR(c0.character_data_offset, asm.ABS),         # y = character data offset
            asm.A16(),
            asm.LDA(current_hp, asm.ABS_Y),
            asm.PHA(),
            asm.LDA(current_mp, asm.ABS_Y),
            asm.PHA(),
            asm.TDC(),
            asm.A8(),
            asm.JSR(c0.average_level, asm.ABS),
            asm.JSR(c0.character_data_offset, asm.ABS),
            asm.A16(),
            asm.PLA(),
            asm.STA(current_mp, asm.ABS_Y),
            asm.PLA(),
            asm.STA(current_hp, asm.ABS_Y),
            asm.TDC(),
            asm.A8(),
            asm.JSR(c0.update_magic_skills, asm.ABS),           # what the new level teaches
            "NEXT_CHARACTER",
            asm.TDC(),
            asm.LDA(character, asm.DIR),
            asm.INC(),
            asm.CMP(self.characters.CHARACTER_COUNT, asm.IMM8),
            asm.BLT("CHARACTER_LOOP"),
            asm.RTL(),
        ]
        space = Write(Bank.C0, src, "boss rush level the bench")
        self.level_bench = space.start_address + START_ADDRESS_SNES

        on_dialog = self._dialog(
            "TRAINER: Every round I train your reserves up to the roster's average level.",
            choices = ("Keep at it", "Leave them be"))
        off_dialog = self._dialog(
            "TRAINER: Your reserves are on their own, as you asked.",
            choices = ("Good", "Train them again"))

        # lessons for the party in the ring (prices: boss_rush/services.py, placeholders)
        from boss_rush.services import LESSON_PRICE, STUDY_MAGIC_POINTS, lesson_experience
        from boss_rush.scaling import chunk_levels
        from args.boss_rush import FIRST_CHUNK_LEVEL
        from data import level_cap
        import data.dialog_id as dialog_id

        def experience_to_next_level(level):
            # the game's table: entry i is the experience from level i + 1 to i + 2, divided by 8
            level = min(level, level_cap.EXP_TABLE_COUNT)
            return 8 * self.rom.get_short(level_cap.EXP_TABLE_START + 2 * (level - 1))
        first_level = self.args.level_scaling_boss_rush or FIRST_CHUNK_LEVEL
        levels = chunk_levels(self.args.boss_rush_chunks, first_level, self.args.max_scale_level)
        self.lesson_experience = lesson_experience(levels, experience_to_next_level)

        menu_dialog = self._dialog(
            f"TRAINER: A lesson is {LESSON_PRICE} GP. Sparring is experience for all of you, "
            f"study is magic points.",
            choices = ("Sparring", "Study", "About the reserves", "Not now"))
        done_dialog = self._dialog("TRAINER: Good work. You will feel it in the ring.")

        src = [
            field.DialogBranch(menu_dialog, dest1 = "SPAR", dest2 = "STUDY", dest3 = "RESERVES", dest4 = field.RETURN),

            "SPAR",
            field.RemoveGP(LESSON_PRICE),
            field.BranchIfEventBitSet(event_bit.NOT_ENOUGH_GP, "NO_GP"),
        ]
        for won, amount in enumerate(self.lesson_experience[:-1]):
            src += [
                field.BranchIfEventWordLess(event_word.BOSS_RUSH_CHUNK, won + 1, f"SPAR_{won}"),
            ]
        src += [
            f"SPAR_{len(self.lesson_experience) - 1}",
            field.GrantExperience(self.lesson_experience[-1]),
            field.Branch("DONE"),
        ]
        for won, amount in enumerate(self.lesson_experience[:-1]):
            src += [
                f"SPAR_{won}",
                field.GrantExperience(amount),
                field.Branch("DONE"),
            ]
        src += [
            "STUDY",
            field.RemoveGP(LESSON_PRICE),
            field.BranchIfEventBitSet(event_bit.NOT_ENOUGH_GP, "NO_GP"),
            field.GrantMagicPoints(STUDY_MAGIC_POINTS),

            "DONE",
            field.PlaySoundEffect(141),
            field.Dialog(done_dialog),
            field.Return(),

            "NO_GP",
            field.ClearEventBit(event_bit.NOT_ENOUGH_GP),
            field.Dialog(dialog_id.NOT_ENOUGH_GP),
            field.Return(),

            "RESERVES",
            field.BranchIfEventBitSet(npc_bit.BOSS_RUSH_LEVEL_SYNC_OFF, "IS_OFF"),
            field.DialogBranch(on_dialog, dest1 = field.RETURN, dest2 = "TURN_OFF"),
            "TURN_OFF",
            field.SetEventBit(npc_bit.BOSS_RUSH_LEVEL_SYNC_OFF),
            field.Return(),
            "IS_OFF",
            field.DialogBranch(off_dialog, dest1 = field.RETURN, dest2 = "TURN_ON"),
            "TURN_ON",
            field.ClearEventBit(npc_bit.BOSS_RUSH_LEVEL_SYNC_OFF),
            field.Return(),
        ]
        space = Write(Bank.CC, src, "boss rush trainer")

        trainer = NPC()
        trainer.x, trainer.y = self.TRAINER_X, self.TRAINER_Y
        trainer.direction = direction.DOWN
        trainer.sprite = 59
        trainer.palette = 1
        trainer.set_event_address(space.start_address)
        self.maps.append_npc(self.COLISEUM, trainer)

    def _recruit_next_mod(self):
        # the first character of the seed's order who is not on the roster yet joins it
        from boss_rush.plan import DRAFT_PICKS
        awards = len(self.roster.espers)
        # nobody further down the order is ever reached: the draft can pass over three at most
        order = self.roster.recruits[:awards + DRAFT_PICKS]

        src = []
        for character in order:
            src += [
                field.BranchIfEventBitClear(event_bit.character_recruited(character), f"RECRUIT_{character}"),
            ]
        src += [
            field.Return(),
        ]
        for character in order:
            token = self.characters.DEFAULT_NAME[character].upper()
            join_dialog = self._dialog(
                f"PROMOTER: A fan wants in.<line>"
                f"<{token}> joins your roster!")
            src += [
                f"RECRUIT_{character}",
                field.CreateEntity(character),
                field.RecruitCharacter(character),
                field.Dialog(join_dialog),
                field.Return(),
            ]
        space = Write(Bank.CC, src, "boss rush recruit next")
        return space.start_address

    def awards_mod(self):
        # what every chunk but the last pays, whatever was fought:
        # skills, a level for the bench, a new character, a new esper, and a look at the lineup
        from memory.space import START_ADDRESS_SNES
        import objectives   # (the results are written to the rom when first imported)
        from objectives.results.learn_lores import learn_random_lores
        from objectives.results.learn_rages import learn_random_rages
        from objectives.results.learn_dances import learn_random_dances
        from boss_rush.roster import TOP_SKILLS, top_skill_bits, MAGITEK
        from constants.commands import name_id
        magitek_in_use = any(name_id["MagiTek"] in character.commands
                             for character in self.characters.characters[:self.characters.CHARACTER_COUNT])
        learn = {
            "lores"    : START_ADDRESS_SNES + learn_random_lores,   # argument: how many
            "rages"    : START_ADDRESS_SNES + learn_random_rages,
            "dances"   : START_ADDRESS_SNES + learn_random_dances,
        }
        # swdtechs and blitzes are named: the ones no level of a run teaches (argument: their bits)
        for skill, known in (("swdtechs", 0x1cf7), ("blitzes", 0x1d28)):
            src = [
                asm.LDA(field.LongCall.ARG_ADDRESS, asm.DIR),
                asm.TSB(known, asm.ABS),
                asm.RTL(),
            ]
            space = Write(Bank.F0, src, f"boss rush learn {skill}")
            learn[skill] = space.start_address_snes

        recruit_next = self._recruit_next_mod()

        skill_dialogs = {}  # most chunks teach the same numbers: one dialog for each set
        self.awards = []
        for index, esper in enumerate(self.roster.espers):
            grants = {skill : count for skill, count in self.roster.skills[index].items() if count}
            src = []
            for skill, count in grants.items():
                if skill == MAGITEK:
                    src += [
                        field.SetEventBit(npc_bit.BOSS_RUSH_MAGITEK_UPGRADE),
                    ]
                    continue
                if skill in TOP_SKILLS:
                    count = sum(1 << bit for bit in top_skill_bits(self.roster.skills, skill, index))
                src += [
                    field.LongCall(learn[skill], count),
                ]
            if not magitek_in_use:
                grants.pop(MAGITEK, None)       # thrown all the same, but no news to anybody
            if grants:
                key = tuple(grants.items())
                if key not in skill_dialogs:
                    learned = [skill_text(skill, count) for skill, count in grants.items()]
                    skill_dialogs[key] = self._dialog(
                        "The fights taught your side:<line>" + ", ".join(learned))
                src += [
                    field.Dialog(skill_dialogs[key]),
                ]
            src += [
                field.BranchIfEventBitSet(npc_bit.BOSS_RUSH_LEVEL_SYNC_OFF, "BENCH_DONE"),
                field.LongCall(self.level_bench),
                "BENCH_DONE",
                field.Call(recruit_next),
                field.AddEsper(esper),
                field.Dialog(self.espers.get_receive_esper_dialog(esper)),
                field.Call(self.change_lineup),
                field.Return(),
            ]
            space = Write(Bank.CC, src, f"boss rush awards {index + 1}")
            self.awards.append(space.start_address)

    def packs_mod(self):
        # final kefka has no pack of his own (the real final battle reaches him through its tiers)
        pack = self.enemies.packs.packs[self.FINAL_KEFKA_PACK]
        pack.formations = [self.FINAL_KEFKA_FORMATION] * pack.FORMATION_COUNT
        pack.extra_formations = [False] * pack.FORMATION_COUNT

        for fight in self.plan.fights:
            if fight.name == FINAL_KEFKA:
                fight.pack = self.FINAL_KEFKA_PACK

    def hall_mod(self):
        # empty the house: the tournament brings its own staff
        self.maps.clear_npcs(self.COLISEUM)

        # nobody leaves before the final
        self.maps.delete_long_exit(self.COLISEUM, *self.HALL_EXIT)

    def _fight_src(self, fight):
        from boss_rush.bosses import PINCER
        if fight.battle_type == PINCER:
            return field.InvokeBattleType(fight.pack, field.BattleType.PINCER, self.ARENA_BACKGROUND)
        return field.InvokeBattle(fight.pack, background = self.ARENA_BACKGROUND)

    def _chunk_src(self, chunk):
        count = len(self.plan.chunks)
        if chunk.final:
            ask = (f"PROMOTER: This is it. The final!<line>"
                   f"Nobody has ever walked out of this one.")
        else:
            ask = (f"PROMOTER: Round {chunk.number} of {count}.<line>"
                   f"Three fights in a row, no breaks.")
        ask_dialog = self._dialog(ask, choices = ("Bring them on", "Not yet"))

        fight = "FIGHT"
        src = [
            field.DialogBranch(ask_dialog, dest1 = fight, dest2 = field.RETURN),
            fight,
        ]

        # each battle is told its place in the chunk, so the party's condition carries between them
        from boss_rush.fights import fight_codes, NOT_IN_CHUNK
        codes = fight_codes(len(chunk.fights))

        if chunk.final:
            for opener, code in zip(chunk.fights[:-1], codes):
                src += [
                    field.SetEventWord(event_word.BOSS_RUSH_FIGHT, code),
                    self._fight_src(opener),
                ]
            src += [
                # the ending's scenes are staged where the real final battle is fought
                field.LoadMap(self.FINAL_ROOM, direction.DOWN, default_music = False,
                              x = self.FINAL_ROOM_X, y = self.FINAL_ROOM_Y),
                field.StartSong(0), # silence
                field.SetEventWord(event_word.BOSS_RUSH_FIGHT, codes[-1]),
                field.InvokeBattle(chunk.fights[-1].pack, background = self.FINAL_BACKGROUND, battle_sound = False),
                field.SetEventWord(event_word.BOSS_RUSH_FIGHT, NOT_IN_CHUNK),
                field.Branch(self.events["Kefka's Tower"].final_battle_won),
            ]
            return src

        won_dialog = self._dialog(
            f"PROMOTER: Round {chunk.number} is yours!<line>"
            f"Catch your breath. The next is worse.")
        for fight, code in zip(chunk.fights, codes):
            src += [
                field.SetEventWord(event_word.BOSS_RUSH_FIGHT, code),
                self._fight_src(fight),
            ]
        src += [
            field.SetEventWord(event_word.BOSS_RUSH_FIGHT, NOT_IN_CHUNK),
            field.IncrementEventWord(event_word.BOSS_RUSH_CHUNK),
            field.FadeInScreen(),
            field.WaitForFade(),
            field.Dialog(won_dialog),
            field.Call(self.awards[chunk.number - 1]),
            field.Return(),
        ]
        return src

    def promoter_mod(self):
        # one script per chunk; the promoter runs the one the chunk counter points at
        chunk_addresses = []
        for chunk in self.plan.chunks:
            space = Write(Bank.CC, self._chunk_src(chunk), f"boss rush chunk {chunk.number}")
            chunk_addresses.append(space.start_address)

        espers_first_dialog = self._dialog(
            f"PROMOTER: Nobody fights here empty-handed.<line>"
            f"Pick {ESPER_PICKS} of the magicite on show first.")
        espers_first = "ESPERS_FIRST"
        src = [
            field.BranchIfEventWordLess(event_word.ESPERS_FOUND, self.espers_drafted, espers_first),
        ]
        for index, address in enumerate(chunk_addresses):
            src += [
                field.BranchIfEventWordEqual(event_word.BOSS_RUSH_CHUNK, index, address),
            ]
        src += [
            field.Return(),

            espers_first,
            field.Dialog(espers_first_dialog),
            field.Return(),
        ]
        space = Write(Bank.CC, src, "boss rush promoter")

        promoter = NPC()
        promoter.x = self.PROMOTER_X
        promoter.y = self.PROMOTER_Y
        promoter.direction = direction.DOWN
        promoter.sprite = 59
        promoter.palette = 2
        promoter.set_event_address(space.start_address)
        self.maps.append_npc(self.COLISEUM, promoter)

    def log(self):
        if self.args.spoiler_log:
            from log import section
            names = [self.characters.get_name(character) for character in range(self.characters.CHARACTER_COUNT)]
            esper_names = [self.espers.get_name(esper) for esper in range(self.espers.ESPER_COUNT)]
            spell_names = {spell : self.espers.spells.get_name(spell)
                           for spells in self.roster.starting_spells.values() for spell in spells}
            lines = self.plan.log_lines(names) + [""] + self.roster.log_lines(names, esper_names, spell_names)
            section("Boss Rush", lines, [])
