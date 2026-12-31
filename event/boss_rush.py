from event.event import *
from data.npc import NPC
import boss_rush
from boss_rush.plan import BossRushOptions, FINAL_KEFKA

class BossRush(Event):
    """Boss Rush (-brush): the whole game is a tournament in the Coliseum.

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

        self.packs_mod()
        self.hall_mod()
        self.promoter_mod()
        self.opening_mod()
        self.log()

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

        welcome_dialog = self.dialogs.allocate_dialog(
            f"PROMOTER: Welcome to the tournament!<line>"
            f"{len(candidates)} fighters answered the call.<line>"
            f"Pick the {DRAFT_PICKS} who enter the ring.<end>")
        count_dialog = self.dialogs.allocate_dialog(
            f"PROMOTER: {DRAFT_PICKS} fighters. Not more, not fewer.<end>")

        draft = "DRAFT"
        drafted = "DRAFTED"
        src = []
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
                   f"Three challengers, back to back, no breaks.")
        ask += "<line><choice> (Bring them on)<line><choice> (Not yet)<end>"
        ask_dialog = self.dialogs.allocate_dialog(ask)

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

        won_dialog = self.dialogs.allocate_dialog(
            f"PROMOTER: Round {chunk.number} goes to the challengers!<line>"
            f"Catch your breath. The next one is worse.<end>")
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
            field.Return(),
        ]
        return src

    def promoter_mod(self):
        # one script per chunk; the promoter runs the one the chunk counter points at
        chunk_addresses = []
        for chunk in self.plan.chunks:
            space = Write(Bank.CC, self._chunk_src(chunk), f"boss rush chunk {chunk.number}")
            chunk_addresses.append(space.start_address)

        src = []
        for index, address in enumerate(chunk_addresses):
            src += [
                field.BranchIfEventWordEqual(event_word.BOSS_RUSH_CHUNK, index, address),
            ]
        src += [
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
            section("Boss Rush", self.plan.log_lines(names), [])
