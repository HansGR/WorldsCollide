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

    # the coliseum's back room, on a copy of its map: a map shows 32 npcs at most, and the
    # hall's own (promoter, manager, magicite, vendors) come close to that
    BACKSTAGE = 0x19e
    HALL_DOOR = (28, 2)             # in the hall, to the back room
    HALL_DOOR_FRONT = (28, 4)
    BACKSTAGE_DOOR = (48, 21)       # in the back room, to the hall
    BACKSTAGE_X, BACKSTAGE_Y = 48, 20
    INNKEEPER = (52, 16)            # behind the counter
    INN_FRONT = (52, 18)
    BOOKIE = (44, 17)
    VAULT_KEEPER = (46, 16)
    TRAINER = (55, 18)              # sells lessons, and keeps the reserves level with the roster

    # where the vendors stand, in the order they arrive: (x, y, facing).  The game draws 24 sprites
    # on a map, in the order of its list of them (C0/7230): the party's four, a place it keeps
    # empty, then the npcs in their order. So 23 are seen, and the 24th object, the last npc of the
    # map, is there and is not drawn: in the hall that was the promoter, once 18 vendors had come.
    # The hall has its promoter, its manager and 16 vendors (one sprite to spare), and whoever
    # arrives after that sets up backstage
    SPRITES_DRAWN = 23
    HALL_STALLS = [
        (18, 10, direction.DOWN), (19, 10, direction.DOWN),     # behind the counters
        (27, 10, direction.DOWN), (28, 10, direction.DOWN),
        (17, 13, direction.RIGHT), (29, 13, direction.LEFT),    # by the walls
        (17, 7, direction.RIGHT), (29, 7, direction.LEFT),
        (21, 13, direction.RIGHT), (25, 13, direction.LEFT),    # the arrivals: at the foot of the stairs,
        (21, 7, direction.RIGHT), (25, 7, direction.LEFT),      # at their head,
        (17, 5, direction.DOWN), (29, 5, direction.DOWN),       # and where the magicite stood
        (19, 5, direction.DOWN), (27, 5, direction.DOWN),       # (not in front of the doors)
    ]
    BACKSTAGE_STALLS = [
        (49, 16, direction.DOWN), (45, 16, direction.DOWN), (47, 16, direction.DOWN),
        (44, 18, direction.RIGHT),
        (39, 10, direction.RIGHT), (39, 11, direction.RIGHT),   # down the bedroom's stairs: behind the bar,
        (39, 13, direction.RIGHT), (39, 19, direction.RIGHT),   # and in the lounge below it
    ]
    EMPTIED_TOWN = 0x155            # Thamasa after the fire: 30 npcs

    # the starting treasure room: a map the game has no use for, drawn anew (boss_rush/treasure_room.py)
    TREASURE_ROOM = 0x2d
    TREASURE_TILEMAPS = (301, 302)  # two of the game's tilemaps that no map is drawn from
    TREASURE_DOOR = (18, 2)         # in the hall: Siegfried's
    TREASURE_DOOR_FRONT = (18, 4)
    ATTENDANT_LOOKS = [(19, 1), (23, 0), (27, 1), (20, 0), (24, 1)]    # one at the head of each row of chests
    CHEST_ITEM_EVENT = 0xa0008      # what the game runs when a chest holds an item: "Received <item>!"
    CHEST_ITEM_EVENT_END = 0xa000f  # (with the next of its little table, which only monsters in boxes use)
    RECEIVED_ITEM_DIALOG = 0xb85
    VENDOR_LOOKS = [(19, 1), (24, 1), (23, 0), (27, 1), (20, 0), (38, 0), (14, 1), (37, 0),    # (sprite, palette)
                    (39, 1), (52, 1), (19, 0), (62, 4), (36, 3), (30, 1), (37, 1), (24, 0)]

    # dialogs of scenes no boss rush reaches (the opera and the deal with its gambler): the mode's own to use
    SPARE_DIALOGS = range(1157, 1300)

    ARENA_BACKGROUND = 0x1c         # the battle background of the coliseum's own matches

    FINAL_ROOM = 0x164              # where the ending expects the last battle to have been
    FINAL_ROOM_X, FINAL_ROOM_Y = 15, 17
    FINAL_BACKGROUND = 0x36         # the last tier's own: the light (0x33 is the tiers' whole tower, shown from its foot)

    # an event battle group the game never calls: final kefka by himself
    NO_ENEMY = 511                  # in a formation's place nobody has
    # as a battle loads an enemy (C2/2D49): after its level, HP, statuses to start with and the
    # rest are set from its record, it looks up its special attack's graphic
    ENEMY_LOADED_START, ENEMY_LOADED_END = 0x22d4c, 0x22d55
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
                field.ClearEventBit(npc_bit.BOSS_RUSH_PRIZE_WAITING),
                field.ClearEventBit(npc_bit.BOSS_RUSH_SCOUTED),
                field.SetEventWord(event_word.BOSS_RUSH_SPARRING, 0),
                field.SetEventWord(event_word.BOSS_RUSH_STUDY, 0),
                field.ClearEventBit(npc_bit.BOSS_RUSH_LOOTED),
                field.SetEventWord(event_word.BOSS_RUSH_TREASURE, 0),
            )
            for arrival in range(8):
                space.write(
                    field.ClearEventBit(npc_bit.BOSS_RUSH_VENDORS + arrival),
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
                                  phunbaba3 = self.args.shuffle_random_phunbaba3,
                                  marshal_lobos = self.args.boss_marshal_keep_lobos,
                                  affix_chance = self.args.boss_rush_affixes,
                                  final_affixes = self.args.boss_rush_final_affixes)
        self.options = options
        self.plan = boss_rush.plan(random, options)

        # Marshal's company is the plan's: his place in the difficulty budget goes by it
        if self.plan.marshal_company != boss_rush.bosses.MARSHAL_LOBOS:
            from constants.rages import rage_id     # (an enemy's id is its rage's)
            self.enemies.formations.set_marshal_minion(rage_id[self.plan.marshal_company])

        # the seed's starting party (-sc1..4) is always among the draft's candidates
        start_party = [reward.id for reward in self.events["Start"].rewards
                       if reward.type == RewardType.CHARACTER]
        self.plan.candidates = boss_rush.draft_candidates(
            random, list(range(self.characters.CHARACTER_COUNT)), start_party)

        self.roster = self.roster_plan(random)

        self.dialogs.release_dialogs(self.SPARE_DIALOGS)

        self.packs_mod()
        self.economy = self.economy_plan(random)    # (after the packs: it reads what the fights pay)
        from boss_rush import treasure
        self.treasure = treasure.treasure(random, self.catalog)
        self.affixes_mod(random)
        self.hall_mod()
        self.backstage_mod()
        self.prices_mod()
        self.starting_spells_mod()
        self.esper_draft_mod()
        self.lineup_mod()
        self.level_sync_mod()
        self.treasure_mod()
        self.vendors_mod()
        self.trainer_mod()
        self.inn_mod()
        self.bookie_mod()
        self.vault_mod()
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

    def economy_plan(self, rng):
        from boss_rush import economy
        tables = self.economy_tables()
        self.catalog = tables["catalog"]
        return economy.economy(rng, self.plan, **tables)

    def economy_tables(self):
        """What the economy's planner needs of this seed (tools/boss_rush_sim.py rolls many runs on them)."""
        from boss_rush import economy, vendors
        from boss_rush.scaling import chunk_levels
        from args.boss_rush import FIRST_CHUNK_LEVEL
        from constants.items import id_name
        from data import level_cap
        from data.item import Item
        from data.shop_item_tiers import tiers

        # the game's table: entry i is the experience from level i + 1 to i + 2, divided by 8
        experience = economy.Experience({
            level : 8 * self.rom.get_short(level_cap.EXP_TABLE_START + 2 * (level - 1))
            for level in range(1, level_cap.EXP_TABLE_COUNT + 1)})

        first_level = self.args.level_scaling_boss_rush or FIRST_CHUNK_LEVEL
        levels = chunk_levels(self.args.boss_rush_chunks, first_level, self.args.max_scale_level)

        kinds = {
            Item.WEAPON : vendors.WEAPON, Item.SHIELD : vendors.SHIELD, Item.HELMET : vendors.HELMET,
            Item.ARMOR : vendors.ARMOR, Item.RELIC : vendors.RELIC, Item.TOOL : vendors.TOOL, Item.ITEM : vendors.ITEM,
        }
        tier_of = {item : tier for kind_tiers in tiers if kind_tiers
                   for tier, items in enumerate(kind_tiers) for item in items}
        excluded = set(self.shops.excluded_items())
        catalog = [vendors.Ware(item.id, id_name[item.id], kinds[item.type], tier_of.get(item.id, 0), item.price)
                   for item in self.items.items if item.id not in excluded and item.id in id_name]

        magic_points_start = 0x1fb400   # a byte for each of the first 512 formations
        scaled = bool(self.args.xp_gp_scaling_boss_rush)
        def pay(fight, level):
            # what a fight is expected to pay at a monster level: an estimate, from the monsters
            # it opens with (a few bosses bring more; some are not scaled at all)
            if fight.pack is None or fight.name == FINAL_KEFKA:
                return economy.Rewards()
            formation_id = self.enemies.packs.packs[fight.pack].formations[0]
            formation = self.enemies.formations.formations[formation_id]
            totals = []
            for stat, multiplier in (("exp", self.args.xp_mult), ("gold", self.args.gp_mult)):
                total = 0
                for enemy_id in formation.enemies():
                    enemy = self.enemies.enemies[enemy_id]
                    value = getattr(enemy, stat)
                    if scaled and enemy.level:
                        value = min(value // enemy.level * level, 2 ** 16 - 1)
                    total += min(value * multiplier, 2 ** 16 - 1)
                totals.append(int(total))
            magic_points = 0
            if formation_id < 512:
                magic_points = min(self.rom.get_byte(magic_points_start + formation_id) * self.args.mp_mult, 255)
            return economy.Rewards(totals[0], totals[1], magic_points)

        return {"levels" : levels, "start_level" : self.args.start_level, "experience" : experience,
                "pay" : pay, "catalog" : catalog}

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
            field.AddGP(self.economy.starting_gp),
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

    def backstage_mod(self):
        # the back room is the same room on another map: its door in the hall leads there and back
        from data.map_event import MapEvent
        self.maps.properties[self.BACKSTAGE].data = list(self.maps.properties[self.COLISEUM].data)
        self.maps.properties[self.BACKSTAGE].name_index = self.maps.properties[self.COLISEUM].name_index
        self.maps.properties[self.BACKSTAGE].song = self.maps.properties[self.COLISEUM].song

        self.maps.delete_short_exit(self.COLISEUM, *self.HALL_DOOR)
        doors = (
            (self.COLISEUM, self.HALL_DOOR, self.BACKSTAGE, direction.UP, (self.BACKSTAGE_X, self.BACKSTAGE_Y)),
            (self.BACKSTAGE, self.BACKSTAGE_DOOR, self.COLISEUM, direction.DOWN, self.HALL_DOOR_FRONT),
        )
        for map_id, door, destination, facing, arrival in doors:
            src = [
                field.FadeLoadMap(destination, facing, default_music = True,
                                  x = arrival[0], y = arrival[1], fade_in = True),
                field.Return(),
            ]
            space = Write(Bank.CC, src, f"boss rush door {map_id:#x} to {destination:#x}")

            event = MapEvent()
            event.x, event.y = door
            event.event_address = space.start_address - EVENT_CODE_START
            self.maps.add_event(map_id, event)

    def treasure_mod(self):
        # the starting treasure: five rows of ten chests behind Siegfried's door, fifteen of them
        # the party's to open.  The chests are the game's own, so the game opens them; what it
        # runs for a chest with an item in it is the mode's to count them, and to show the party
        # out after the last
        from boss_rush import treasure, treasure_room as room
        from data.map_event import MapEvent
        from memory.space import START_ADDRESS_SNES

        properties = self.maps.properties[self.TREASURE_ROOM]
        properties.data = list(self.maps.properties[self.COLISEUM].data)
        properties.name_index = self.maps.properties[self.COLISEUM].name_index
        properties.song = self.maps.properties[self.COLISEUM].song
        for tilemap, tiles in zip(self.TREASURE_TILEMAPS, room.layers()):
            self.maps.set_tilemap(tilemap, tiles)
        properties.set_layers(*self.TREASURE_TILEMAPS)

        # the world's chests are out of reach: the last of them make room for these
        chests = self.maps.chests
        chests.free_records(len(treasure.ROWS) * treasure.CHESTS, keep = (self.TREASURE_ROOM,))
        for row, contents in enumerate(self.treasure):
            for number, ware in enumerate(contents.chests):
                chests.add_item_chest(self.TREASURE_ROOM, *room.chest(row, number), ware.id)

        hints = {
            treasure.WEAPONS : "Weapons.", treasure.SHIELDS : "Shields.",
            treasure.ARMOR : "Armor and helmets.", treasure.RELICS : "Relics.",
            treasure.SUPPLIES : "Supplies: potions, tools, rods, things to throw.",
        }
        for row, (contents, look) in enumerate(zip(self.treasure, self.ATTENDANT_LOOKS)):
            dialog = self._dialog(f"ATTENDANT: {hints[contents.kind]}<line>Ten chests, straight down from here.")
            self._staff(self.TREASURE_ROOM, room.attendant(row), direction.DOWN, look,
                        [field.Dialog(dialog), field.Return()], f"treasure attendant {row}")

        # a chest of supplies holds a few: the game has put one in the inventory, this adds the
        # rest.  It leaves the number for a dialog's "<GP>", and a flag if it is more than one
        space = Write(Bank.F0, [treasure.lot(ware) if ware is not None else 1
                                for ware in self._wares_by_id()], "boss rush chest lots")
        lots = space.start_address_snes
        space = Write(Bank.C0, [
            asm.JSR(0xacfc, asm.ABS),       # add item $1a to the inventory
            asm.RTL(),
        ], "boss rush add item")
        add_item = space.start_address + START_ADDRESS_SNES

        item = 0x0583                       # the item the chest held
        number = 0x22
        several = 1 << event_bit.bit(event_bit.NOT_ENOUGH_GP)      # (a flag for the script's next line)
        several_address = event_bit.address(event_bit.NOT_ENOUGH_GP)
        src = [
            asm.PHP(),
            asm.A16(),
            asm.XY16(),
            asm.LDA(item, asm.ABS),
            asm.AND(0x00ff, asm.IMM16),
            asm.TAX(),
            asm.LDA(lots, asm.LNG_X),
            asm.AND(0x00ff, asm.IMM16),
            asm.STA(number, asm.DIR),
            asm.STZ(number + 2, asm.DIR),
            asm.TAY(),
            asm.A8(),
            asm.LDA(several, asm.IMM8),
            asm.TRB(several_address, asm.ABS),
            asm.CPY(0x0002, asm.IMM16),
            asm.BLT("DIGITS"),
            asm.TSB(several_address, asm.ABS),

            "ONE_MORE",
            asm.DEY(),
            asm.BEQ("DIGITS"),
            asm.PHY(),
            asm.LDA(item, asm.ABS),
            asm.STA(0x1a, asm.DIR),
            asm.JSL(add_item),
            asm.PLY(),
            asm.BRA("ONE_MORE"),

            "DIGITS",
            asm.JSL(self.to_digits),
            asm.PLP(),
            asm.RTL(),
        ]
        space = Write(Bank.F0, src, "boss rush chest lot")
        chest_lot = space.start_address_snes

        picks = treasure.PICKS
        lot_dialog = self.dialogs.allocate_dialog("<line><     >Received “<item>” x<GP>!<end>")
        last_dialog = self._dialog(
            f"That was chest number {picks}. The door falls shut behind you.")
        leave_dialog = self._dialog(
            "Leave the treasure room?<line>The door will not open again.", choices = ("Not yet", "Leave"))
        welcome_dialog = self._dialog(
            f"ATTENDANT: The gifts of your sponsors!<line>"
            f"Five rows of chests: weapons, shields, armor, relics, supplies.<line>"
            f"Any {picks} of them are yours. Choose well: after that, the door stays shut.")
        shut_dialog = self._dialog("The treasure room is shut.")

        leave_src = [
            field.SetEventBit(npc_bit.BOSS_RUSH_LOOTED),
            field.SetEventWord(event_word.BOSS_RUSH_TREASURE, 0),
            field.FadeLoadMap(self.COLISEUM, direction.DOWN, default_music = True,
                              x = self.TREASURE_DOOR_FRONT[0], y = self.TREASURE_DOOR_FRONT[1], fade_in = True),
            field.Return(),
        ]
        space = Write(Bank.CC, leave_src, "boss rush treasure room leave")
        leave = space.start_address

        src = [
            field.LongCall(chest_lot),
            field.BranchIfEventBitSet(event_bit.NOT_ENOUGH_GP, "SEVERAL"),
            field.Dialog(self.RECEIVED_ITEM_DIALOG),
            field.Branch("COUNT"),
            "SEVERAL",
            field.ClearEventBit(event_bit.NOT_ENOUGH_GP),
            field.Dialog(lot_dialog),

            "COUNT",
            field.IncrementEventWord(event_word.BOSS_RUSH_TREASURE),
            field.BranchIfEventWordLess(event_word.BOSS_RUSH_TREASURE, picks, "RETURN"),
            field.Dialog(last_dialog),
            field.Branch(leave),
            "RETURN",
            field.Return(),
        ]
        space = Write(Bank.CC, src, "boss rush chest opened")
        chest_opened = space.start_address

        space = Reserve(self.CHEST_ITEM_EVENT, self.CHEST_ITEM_EVENT_END, "chest item event", field.NOP())
        space.write(
            field.Branch(chest_opened),
        )

        # the way out, for who has seen enough
        src = [
            field.DialogBranch(leave_dialog, dest1 = "STAY", dest2 = leave),
            "STAY",
            field.EntityAct(field_entity.PARTY0, True,
                field_entity.Move(direction.UP, 1),
            ),
            field.Return(),
        ]
        space = Write(Bank.CC, src, "boss rush treasure room exit")
        event = MapEvent()
        event.x, event.y = room.EXIT
        event.event_address = space.start_address - EVENT_CODE_START
        self.maps.add_event(self.TREASURE_ROOM, event)

        # ... and the way in: Siegfried's door in the hall, once
        self.maps.delete_short_exit(self.COLISEUM, *self.TREASURE_DOOR)
        src = [
            field.BranchIfEventBitSet(npc_bit.BOSS_RUSH_LOOTED, "SHUT"),
            field.FadeLoadMap(self.TREASURE_ROOM, direction.UP, default_music = True,
                              x = room.ARRIVAL[0], y = room.ARRIVAL[1], fade_in = True),
            field.WaitForFade(),
            field.Dialog(welcome_dialog),
            field.Return(),

            "SHUT",
            field.Dialog(shut_dialog),
            field.EntityAct(field_entity.PARTY0, True,     # (out of the doorway: it would ask again)
                field_entity.Move(direction.DOWN, 1),
            ),
            field.Return(),
        ]
        space = Write(Bank.CC, src, "boss rush treasure room door")
        event = MapEvent()
        event.x, event.y = self.TREASURE_DOOR
        event.event_address = space.start_address - EVENT_CODE_START
        self.maps.add_event(self.COLISEUM, event)

    def _wares_by_id(self):
        # the catalog's ware of every item id, or None
        wares = {ware.id : ware for ware in self.catalog}
        return [wares.get(item) for item in range(256)]

    def _staff(self, map_id, position, facing, look, src, name):
        # somebody of the tournament's staff, and what they do when spoken to
        space = Write(Bank.CC, src, f"boss rush {name}")
        staff = NPC()
        staff.x, staff.y = position
        staff.direction = facing
        staff.sprite, staff.palette = look
        staff.set_event_address(space.start_address)
        return staff, self.maps.append_npc(map_id, staff)

    SCOUTING, SPARRING, STUDY, INN = range(4)   # the rows of the price table

    def prices_mod(self):
        # what the staff charge rises chunk by chunk: the prices are a table in the rom, a row for
        # each service and a column for each chunk, read with the chunk counter by two routines:
        #   price: the number a dialog shows for "<GP>"
        #   pay: take the price from the party's gp, or set NOT_ENOUGH_GP and take nothing
        # (argument of both: the offset of the service's row)
        from memory.space import START_ADDRESS_SNES
        chunks = len(self.economy.chunks)
        services = ("scouting", "sparring", "study", "inn")
        table = []
        for service in services:
            for chunk in self.economy.chunks:
                table += getattr(chunk.prices, service).to_bytes(3, "little")
        space = Write(Bank.F0, table, "boss rush prices")
        price_table = space.start_address_snes
        self.price_row = lambda service: service * chunks * 3

        space = Write(Bank.C0, [
            asm.JSR(0x02e5, asm.ABS),       # $22-$25 to decimal digits, for the dialog's number
            asm.RTL(),
        ], "boss rush number to digits")
        to_digits = space.start_address + START_ADDRESS_SNES
        self.to_digits = to_digits

        chunk_counter = event_word.address(event_word.BOSS_RUSH_CHUNK)
        gp = 0x1860                         # 3 bytes
        number = 0x22                       # 4 bytes of scratch the digits are taken from
        not_enough = 1 << event_bit.bit(event_bit.NOT_ENOUGH_GP)
        not_enough_address = event_bit.address(event_bit.NOT_ENOUGH_GP)

        def price_to_x():
            # x = row + 3 * chunks won
            return [
                asm.PHP(),
                asm.A8(),
                asm.XY16(),
                asm.LDA(chunk_counter, asm.ABS),
                asm.ASL(),
                asm.CLC(),
                asm.ADC(chunk_counter, asm.ABS),
                asm.CLC(),
                asm.ADC(field.LongCall.ARG_ADDRESS, asm.DIR),
                asm.A16(),
                asm.AND(0x00ff, asm.IMM16),
                asm.TAX(),
            ]

        src = price_to_x() + [
            asm.LDA(price_table, asm.LNG_X),
            asm.STA(number, asm.DIR),
            asm.LDA(price_table + 2, asm.LNG_X),
            asm.AND(0x00ff, asm.IMM16),
            asm.STA(number + 2, asm.DIR),
            asm.A8(),
            asm.JSL(to_digits),
            asm.PLP(),
            asm.RTL(),
        ]
        space = Write(Bank.F0, src, "boss rush price")
        self.price = space.start_address_snes

        src = price_to_x() + [
            asm.A8(),
            asm.LDA(gp + 2, asm.ABS),
            asm.CMP(price_table + 2, asm.LNG_X),
            asm.BLT("SHORT"),
            asm.BNE("PAY"),
            asm.A16(),
            asm.LDA(gp, asm.ABS),
            asm.CMP(price_table, asm.LNG_X),
            asm.BLT("SHORT"),

            "PAY",
            asm.A16(),
            asm.LDA(gp, asm.ABS),
            asm.SEC(),
            asm.SBC(price_table, asm.LNG_X),
            asm.STA(gp, asm.ABS),
            asm.A8(),
            asm.LDA(gp + 2, asm.ABS),
            asm.SBC(price_table + 2, asm.LNG_X),
            asm.STA(gp + 2, asm.ABS),
            asm.LDA(not_enough, asm.IMM8),
            asm.TRB(not_enough_address, asm.ABS),
            asm.PLP(),
            asm.RTL(),

            "SHORT",
            asm.A8(),
            asm.LDA(not_enough, asm.IMM8),
            asm.TSB(not_enough_address, asm.ABS),
            asm.PLP(),
            asm.RTL(),
        ]
        space = Write(Bank.F0, src, "boss rush pay")
        self.pay = space.start_address_snes

        # the item a dialog names for "<item>" (argument: the item)
        src = [
            asm.LDA(field.LongCall.ARG_ADDRESS, asm.DIR),
            asm.STA(0x0583, asm.ABS),
            asm.RTL(),
        ]
        space = Write(Bank.F0, src, "boss rush dialog item")
        self.dialog_item = space.start_address_snes

    def _pay_src(self, service, no_gp):
        # charge the service's price of the moment; on to no_gp if the party cannot pay it
        return [
            field.LongCall(self.pay, self.price_row(service)),
            field.BranchIfEventBitSet(event_bit.NOT_ENOUGH_GP, no_gp),
        ]

    def _no_gp_src(self, no_gp):
        import data.dialog_id as dialog_id
        return [
            no_gp,
            field.ClearEventBit(event_bit.NOT_ENOUGH_GP),
            field.Dialog(dialog_id.NOT_ENOUGH_GP),
            field.Return(),
        ]

    def _by_chunk_src(self, label, src_of, first = 0):
        # run the script of the chunks won so far: src_of(chunks won) for first, first + 1 ...
        chunks = range(first, len(self.economy.chunks))
        src = []
        for won in chunks[:-1]:
            src += [
                field.BranchIfEventWordLess(event_word.BOSS_RUSH_CHUNK, won + 1, f"{label}_{won}"),
            ]
        for won in reversed(chunks):    # (the last falls through)
            src += [
                f"{label}_{won}",
                src_of(won),
                field.Return(),
            ]
        return src

    def vendors_mod(self):
        from data.shop import Shop
        from boss_rush import vendors
        shop_type = {
            vendors.WEAPONS : Shop.WEAPON, vendors.ARMORS : Shop.ARMOR, vendors.RELICS : Shop.RELIC,
            vendors.ITEMS : Shop.ITEM, vendors.MIXED : Shop.VENDOR,
        }
        # with limited inventory (-sli) a shop's stock is kept in save ram: the shops given one
        limited = getattr(self.shops, "limited_shop_sram", {})
        shops = [shop for shop in self.shops.shops if not limited or shop.id in limited]
        shops.sort(key = lambda shop: limited.get(shop.id, shop.id))

        stalls = [(self.COLISEUM, stall) for stall in self.HALL_STALLS]
        stalls += [(self.BACKSTAGE, stall) for stall in self.BACKSTAGE_STALLS]
        assert len(self.economy.vendors) <= len(stalls), "more vendors than stalls"
        # nobody may go undrawn (SPRITES_DRAWN): a map's npcs who can be there together, and the party
        PARTY, HALL_STAFF, BACKSTAGE_STAFF = 4, 2, 4    # (promoter, manager; innkeeper, bookie, vault keeper, trainer)
        assert PARTY + HALL_STAFF + len(self.HALL_STALLS) < self.SPRITES_DRAWN
        assert PARTY + BACKSTAGE_STAFF + len(self.BACKSTAGE_STALLS) < self.SPRITES_DRAWN

        self.vendor_shops = []
        for index, vendor in enumerate(self.economy.vendors):
            shop = shops[index]
            # (the last tracked shops share their bytes with the chunk's carry-over)
            from battle.chunk_carryover import CARRIED
            assert not CARRIED <= limited.get(shop.id, 0) < CARRIED + 10, "a vendor's stock in the carry-over's save ram"
            shop.clear()
            shop.type = shop_type[vendor.kind]
            shop.price_modifier = Shop.NORMAL_PRICES
            for ware, count in vendor.stock:
                shop.append(ware.id)
            if limited:
                counts = [count for ware, count in vendor.stock]
                self.shops.pack_sizes[shop.id] = counts + [0] * (Shop.ITEM_CAPACITY - len(counts))
            self.vendor_shops.append(shop.id)

            map_id, (x, y, facing) = stalls[index]
            src = [
                field.InvokeShop(shop.id),
                field.Return(),
            ]
            look = self.VENDOR_LOOKS[index % len(self.VENDOR_LOOKS)]
            stall, stall_id = self._staff(map_id, (x, y), facing, look, src, f"vendor {index + 1}")
            if vendor.opens > 0:
                # not there before the chunk they arrive after is won
                arrival = npc_bit.BOSS_RUSH_VENDORS + vendor.opens - 1
                stall.event_byte = npc_bit.event_byte(arrival)
                stall.event_bit = npc_bit.event_bit(arrival)

    def trainer_mod(self):
        # lessons for the party in the ring, so many to a run; and the say over the reserves
        from boss_rush import economy

        menu_dialog = self._dialog(
            "TRAINER: Sparring is experience for your side in the ring, study is magic points.",
            choices = ("Sparring", "Study", "About the reserves", "Not now"))
        sparring_dialog = self._dialog(
            "TRAINER: A bout with me is a level's worth to anybody your next opponents' size. <GP> GP.",
            choices = ("Yes", "No"))
        study_dialog = self._dialog(
            f"TRAINER: An evening with the books: {economy.STUDY_MAGIC_POINTS} magic points each. <GP> GP.",
            choices = ("Yes", "No"))
        done_dialog = self._dialog("TRAINER: Good work. You will feel it in the ring.")
        taught_dialog = self._dialog("TRAINER: I have taught you all I can of that.")
        on_dialog = self._dialog(
            "TRAINER: Every round I train your reserves up to the roster's average level.",
            choices = ("Keep at it", "Leave them be"))
        off_dialog = self._dialog(
            "TRAINER: Your reserves are on their own, as you asked.",
            choices = ("Good", "Train them again"))

        def sparring_src(won):
            return [
                field.GrantExperience(self.economy.chunks[won].sparring_experience),
                field.Branch("DONE"),
            ]
        src = [
            field.DialogBranch(menu_dialog, dest1 = "SPAR", dest2 = "STUDY", dest3 = "RESERVES", dest4 = field.RETURN),

            "SPAR",
            field.BranchIfEventWordLess(event_word.BOSS_RUSH_SPARRING, economy.SPARRING_LESSONS, "SPAR_OFFER"),
            field.Dialog(taught_dialog),
            field.Return(),
            "SPAR_OFFER",
            field.LongCall(self.price, self.price_row(self.SPARRING)),
            field.DialogBranch(sparring_dialog, dest1 = "SPAR_PAY", dest2 = field.RETURN),
            "SPAR_PAY",
            self._pay_src(self.SPARRING, "NO_GP"),
            field.IncrementEventWord(event_word.BOSS_RUSH_SPARRING),
            self._by_chunk_src("SPAR", sparring_src),

            "STUDY",
            field.BranchIfEventWordLess(event_word.BOSS_RUSH_STUDY, economy.STUDY_LESSONS, "STUDY_OFFER"),
            field.Dialog(taught_dialog),
            field.Return(),
            "STUDY_OFFER",
            field.LongCall(self.price, self.price_row(self.STUDY)),
            field.DialogBranch(study_dialog, dest1 = "STUDY_PAY", dest2 = field.RETURN),
            "STUDY_PAY",
            self._pay_src(self.STUDY, "NO_GP"),
            field.IncrementEventWord(event_word.BOSS_RUSH_STUDY),
            field.GrantMagicPoints(economy.STUDY_MAGIC_POINTS),

            "DONE",
            field.PlaySoundEffect(141),
            field.Dialog(done_dialog),
            field.Return(),

            self._no_gp_src("NO_GP"),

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
        self._staff(self.BACKSTAGE, self.TRAINER, direction.DOWN, (59, 1), src, "trainer")

    def inn_mod(self):
        # a night for the whole roster, whoever is in the party
        inn_dialog = self._dialog(
            "INNKEEPER: <GP> GP, and your whole roster sleeps like champions.",
            choices = ("Stay the night", "No"))
        src = [
            field.LongCall(self.price, self.price_row(self.INN)),
            field.DialogBranch(inn_dialog, dest1 = "STAY", dest2 = field.RETURN),
            "STAY",
            self._pay_src(self.INN, "NO_GP"),
            field.FadeOutScreen(),
            field.WaitForFade(),
        ]
        for character in range(self.characters.CHARACTER_COUNT):
            src += [
                field.RemoveStatusEffects(character, 0xffff & ~(field.Status.MAGITEK | field.Status.DOG_BLOCK)),
                field.RestoreHp(character, 0x7f),   # all of it
                field.RestoreMp(character, 0x7f),
            ]
        src += [
            field.StartSong(0xb8),                  # nighty night, once
            field.WaitForSong(),
            field.LoadMap(self.BACKSTAGE, direction.UP, default_music = True,
                          x = self.INN_FRONT[0], y = self.INN_FRONT[1], fade_in = True),
            field.Return(),

            self._no_gp_src("NO_GP"),
        ]
        self._staff(self.BACKSTAGE, self.INNKEEPER, direction.DOWN, (54, 1), src, "innkeeper")

    def bookie_mod(self):
        # the names of the next three, in the order they are fought, for a price; told again for nothing
        offer_dialog = self._dialog(
            "BOOKIE: Psst. The next three names on the card, in order. <GP> GP, and you never saw me.",
            choices = ("Deal", "No"))

        def card_src(won):
            chunk = self.plan.chunks[won]
            names = [fight.name for fight in chunk.fights]
            title = "The final" if chunk.final else f"Round {chunk.number}"
            card_dialog = self._dialog(
                f"BOOKIE: {title}. First {names[0]}, then {', '.join(names[1:-1])}, and {names[-1]} to finish.")
            return [
                field.Dialog(card_dialog),
            ]
        src = [
            field.BranchIfEventBitSet(npc_bit.BOSS_RUSH_SCOUTED, "CARD"),
            field.LongCall(self.price, self.price_row(self.SCOUTING)),
            field.DialogBranch(offer_dialog, dest1 = "DEAL", dest2 = field.RETURN),
            "DEAL",
            self._pay_src(self.SCOUTING, "NO_GP"),
            field.SetEventBit(npc_bit.BOSS_RUSH_SCOUTED),
            "CARD",
            self._by_chunk_src("CARD", card_src),

            self._no_gp_src("NO_GP"),
        ]
        self._staff(self.BACKSTAGE, self.BOOKIE, direction.RIGHT, (49, 3), src, "bookie")

    def _prize_src(self, prize, item_dialog, done_dialog):
        from boss_rush import economy
        if prize.kind == economy.EQUIPMENT_PRIZE:
            return [
                field.AddItem(prize.ware.id, sound_effect = True),
                field.LongCall(self.dialog_item, prize.ware.id),
                field.Dialog(item_dialog),
            ]
        if prize.kind == economy.EXPERIENCE_PRIZE:
            src = [field.GrantExperience(prize.amount)]
        elif prize.kind == economy.GP_PRIZE:
            src = [field.AddGP(prize.amount)]
        elif prize.kind == economy.MAGIC_POINTS_PRIZE:
            src = [field.GrantMagicPoints(prize.amount)]
        else:
            src = [field.AddItems(ware.id, count) for ware, count in prize.items]
        return src + [
            field.PlaySoundEffect(141),
            field.Dialog(done_dialog),
        ]

    def vault_mod(self):
        # one of three prizes after each chunk but the last; what is not chosen by the next chunk is gone
        empty_dialog = self._dialog("VAULT KEEPER: The vault opens for winners. Win a round and come back.")
        item_dialog = self.dialogs.allocate_dialog("<line><     >Received “<item>”!<end>")
        done_dialog = self._dialog("VAULT KEEPER: Yours, fair and square.")

        def offer_src(won):
            prizes = self.economy.chunks[won - 1].prizes
            text = "VAULT KEEPER: One of these is yours, winner."
            for prize in prizes:
                if prize.items:
                    text += f"<line>Supplies: {prize.contents()}."
                    break
            offer_dialog = self._dialog(text, choices = [prize.text() for prize in prizes] + ["Not yet"])
            labels = [f"PRIZE_{won}_{index}" for index in range(len(prizes))]
            src = [
                field.DialogBranch(offer_dialog, *labels, field.RETURN),
            ]
            for label, prize in zip(labels, prizes):
                src += [
                    label,
                    field.ClearEventBit(npc_bit.BOSS_RUSH_PRIZE_WAITING),
                    self._prize_src(prize, item_dialog, done_dialog),
                    field.Return(),
                ]
            return src
        src = [
            field.BranchIfEventBitSet(npc_bit.BOSS_RUSH_PRIZE_WAITING, "OFFER"),
            field.Dialog(empty_dialog),
            field.Return(),
            "OFFER",
            self._by_chunk_src("OFFER", offer_src, first = 1),
        ]
        self._staff(self.BACKSTAGE, self.VAULT_KEEPER, direction.DOWN, (23, 0), src, "vault keeper")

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
            purse = self.economy.chunks[index].purse
            src = [
                field.AddGP(purse.gp),
                field.GrantExperience(purse.experience),
                field.GrantMagicPoints(purse.magic_points),
                field.SetEventBit(npc_bit.BOSS_RUSH_PRIZE_WAITING),     # the vault has new offers,
                field.ClearEventBit(npc_bit.BOSS_RUSH_SCOUTED),         # the bookie a new card,
                field.SetEventBit(npc_bit.BOSS_RUSH_VENDORS + index),   # and new vendors set up shop
            ]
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

    def _fight_enemies(self, fight):
        """The records of everybody a fight can bring: its formation's, shown or not, and those
        of a formation one of them changes the battle to (SrBehemoth's second)."""
        from data.enemy_script_commands import SetFormation
        FORMATION_LOW, FORMATION_HIGH, HIGH_BIT = 2, 3, 0x01
        formations = list(dict.fromkeys(self.enemies.packs.packs[fight.pack].formations))
        enemy_ids = []
        for formation in formations:            # (grows as it goes)
            for enemy_id in self.enemies.formations.formations[formation].enemy_ids:
                if enemy_id == self.NO_ENEMY or enemy_id in enemy_ids:
                    continue
                enemy_ids.append(enemy_id)
                for instruction in self.enemies.scripts.scripts[enemy_id].instructions:
                    if isinstance(instruction, SetFormation):
                        values = instruction.values
                        changed_to = values[FORMATION_LOW] | (values[FORMATION_HIGH] & HIGH_BIT) << 8
                        if changed_to not in formations:
                            formations.append(changed_to)
        return [self.enemies.enemies[enemy_id] for enemy_id in enemy_ids]

    def _met(self, fight):
        """How the party meets a fight where nothing else is asked for: its formation's way."""
        from boss_rush.bosses import FRONT, BACK, PINCER, SIDE
        formation = self.enemies.formations.formations[self.enemies.packs.packs[fight.pack].formations[0]]
        for battle_type, disabled in ((FRONT, formation.disable_front_attack), (BACK, formation.disable_back_attack),
                                      (PINCER, formation.disable_pincer_attack), (SIDE, formation.disable_side_attack)):
            if not disabled:
                return battle_type

    def affixes_mod(self, rng):
        """The fights' affixes (boss_rush/affixes.py): rolled, written into the enemies' records,
        and what a record cannot hold into a table the battle reads as it loads an enemy."""
        import random
        from boss_rush import affixes
        from data import bosses as boss_data
        # a stream of its own from the seed's numbers, so that what is decided after this does
        # not move with the catalogue
        rng = random.Random(rng.getrandbits(64))

        boss_ids = set(boss_data.enemy_name)
        fights, subjects = [], []
        for chunk in self.plan.chunks:
            if chunk.final and not self.options.final_affixes:
                continue
            for fight in chunk.fights:
                if fight.name == FINAL_KEFKA:
                    continue
                enemies = self._fight_enemies(fight)
                leaders = [enemy for enemy in enemies if enemy.id in boss_ids] or enemies
                fights.append(fight)
                subjects.append(affixes.Subject(fight.name, leaders, enemies, self._met(fight)))

        rolled = affixes.roll(rng, subjects, affixes.chance(self.options))

        hooks = {}      # enemy id : what the battle adds to it
        for fight, subject, affix in zip(fights, subjects, rolled):
            if affix is None:
                continue
            fight.affix = affix
            fight.affixed = affixes.apply(affix, subject)
            if affix.battle_type is not None:
                fight.battle_type = affix.battle_type
            if affix.hook is not None:
                for enemy, _ in fight.affixed:
                    # (no boss is fought twice, and no two of them bring the same company)
                    assert enemy.id not in hooks, f"{enemy.name} is in two fights with affixes"
                    hooks[enemy.id] = affix.hook
        if hooks:
            self._affix_hook_mod(hooks)

    def _affix_hook_mod(self, hooks):
        from data.status_effects import StatusEffects
        from boss_rush import affixes
        from constants.battle_addresses import ENEMY_LEVEL
        enemy_id, special_graphics, special_graphic = 0x33a8, 0xcf37c0, 0x3c81      # (what the hook takes the place of)
        statuses_to_set_1, statuses_to_set_3 = 0x3dd4, 0x3de8
        hp, max_hp = 0x3bf4, 0x3c1c
        LEVELS, STATUSES_1, STATUSES_3, HP, SIZE, END = 2, 3, 4, 5, 6, 0xffff

        def mask(group, names):
            return sum(1 << group.index(name) for name in names if name in group)

        table = []
        for enemy, hook in sorted(hooks.items()):
            # statuses go to "to set", where a spell's would: the record's own (bytes 2 and 3) cannot be dispelled
            assert all(name in StatusEffects.GROUP_A + StatusEffects.GROUP_C for name in hook.statuses)
            assert hook.hp in (None, (3, 2)), "the hook adds half of an enemy's hp"
            table += [enemy & 0xff, enemy >> 8, hook.levels,
                      mask(StatusEffects.GROUP_A, hook.statuses), mask(StatusEffects.GROUP_C, hook.statuses),
                      int(hook.hp is not None)]
            assert len(table) % SIZE == 0
        table += list(END.to_bytes(2, "little"))
        space = Write(Bank.F0, table, "boss rush affix table")
        entries = space.start_address_snes

        src = [
            Read(self.ENEMY_LOADED_START, self.ENEMY_LOADED_END),
            asm.A16(),
            asm.LDX(0x0000, asm.IMM16),
            "ENTRY",
            asm.LDA(entries, asm.LNG_X),
            asm.CMP(END, asm.IMM16),
            asm.BEQ("RETURN"),
            asm.CMP(enemy_id, asm.ABS_Y),
            asm.BEQ("FOUND"),
        ] + [asm.INX()] * SIZE + [
            asm.BRA("ENTRY"),

            "FOUND",
            asm.A8(),
            asm.LDA(entries + LEVELS, asm.LNG_X),
            asm.CLC(),
            asm.ADC(ENEMY_LEVEL, asm.ABS_Y),
            asm.BCC("LEVEL"),
            asm.LDA(0xff, asm.IMM8),
            "LEVEL",
            asm.STA(ENEMY_LEVEL, asm.ABS_Y),
            asm.LDA(entries + STATUSES_1, asm.LNG_X),
            asm.ORA(statuses_to_set_1, asm.ABS_Y),
            asm.STA(statuses_to_set_1, asm.ABS_Y),
            asm.LDA(entries + STATUSES_3, asm.LNG_X),
            asm.ORA(statuses_to_set_3, asm.ABS_Y),
            asm.STA(statuses_to_set_3, asm.ABS_Y),
            asm.LDA(entries + HP, asm.LNG_X),
            asm.BEQ("RETURN"),
            asm.A16(),
            asm.LDA(max_hp, asm.ABS_Y),         # (as scaled)
            asm.LSR(),
            asm.CLC(),
            asm.ADC(max_hp, asm.ABS_Y),
            asm.BCC("HP"),
            asm.LDA(0xffff, asm.IMM16),
            "HP",
            asm.STA(max_hp, asm.ABS_Y),
            asm.STA(hp, asm.ABS_Y),

            "RETURN",
            asm.A8(),
            asm.LDX(enemy_id, asm.ABS_Y),
            asm.RTL(),
        ]
        hook = Write(Bank.F0, src, "boss rush affixes of an enemy as it is loaded")

        space = Reserve(self.ENEMY_LOADED_START, self.ENEMY_LOADED_END, "boss rush enemy loaded", asm.NOP())
        space.write(
            asm.JSL(hook.start_address_snes),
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

        # the rom has room for a few npcs more than the game came with, not for the tournament's
        # crowd: a town nobody can reach gives up its people
        self.maps.clear_npcs(self.EMPTIED_TOWN)

        # nobody leaves before the final
        self.maps.delete_long_exit(self.COLISEUM, *self.HALL_EXIT)

    def _fight_src(self, fight):
        from boss_rush.bosses import PINCER, BACK
        if fight.battle_type == PINCER:
            return field.InvokeBattleType(fight.pack, field.BattleType.PINCER, self.ARENA_BACKGROUND)
        if fight.battle_type == BACK:
            return field.InvokeBattleType(fight.pack, field.BattleType.BACK, self.ARENA_BACKGROUND)
        return field.InvokeBattle(fight.pack, background = self.ARENA_BACKGROUND)

    def _announce_src(self, fight, first):
        """Before a fight with an affix the promoter tells of it: the player is committed by then."""
        if fight.affix is None:
            return []
        dialog = self._dialog(f"PROMOTER: Next up: {fight.name}!<line>"
                              f"“{fight.affix.title}”: {fight.affix.effect}.")
        src = []
        if not first:
            # (a battle leaves the screen dark)
            src += [
                field.FadeInScreen(),
                field.WaitForFade(),
            ]
        src += [
            field.Dialog(dialog),
        ]
        return src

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
            field.BranchIfEventBitClear(npc_bit.BOSS_RUSH_PRIZE_WAITING, "ASK"),
            field.Dialog(self.prize_waiting_dialog),
            "ASK",
            field.DialogBranch(ask_dialog, dest1 = fight, dest2 = field.RETURN),
            fight,
            field.ClearEventBit(npc_bit.BOSS_RUSH_PRIZE_WAITING),
        ]

        # each battle is told its place in the chunk, so the party's condition carries between them
        from boss_rush.fights import fight_codes, NOT_IN_CHUNK
        codes = fight_codes(len(chunk.fights))

        if chunk.final:
            for opener, code in zip(chunk.fights[:-1], codes):
                src += self._announce_src(opener, opener is chunk.fights[0])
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

        purse = self.economy.chunks[chunk.number - 1].purse
        won_dialog = self._dialog(
            f"PROMOTER: Round {chunk.number} is yours!<line>"
            f"The purse: {purse.gp} GP, {purse.experience} Exp. each and {purse.magic_points} magic points.<line>"
            f"A prize waits in the vault backstage, and new vendors have come.")
        for fight, code in zip(chunk.fights, codes):
            src += self._announce_src(fight, fight is chunk.fights[0])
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
        self.prize_waiting_dialog = self._dialog(
            "PROMOTER: Your prize is still in the vault, backstage. Start the round and it is gone.")
        chunk_addresses = []
        for chunk in self.plan.chunks:
            space = Write(Bank.CC, self._chunk_src(chunk), f"boss rush chunk {chunk.number}")
            chunk_addresses.append(space.start_address)

        espers_first_dialog = self._dialog(
            f"PROMOTER: Nobody fights here empty-handed.<line>"
            f"Pick {ESPER_PICKS} of the magicite on show first.")
        treasure_first_dialog = self._dialog(
            f"PROMOTER: Your sponsors left you gifts.<line>"
            f"Through the door on the left, up here. Open them before you fight.")
        espers_first = "ESPERS_FIRST"
        treasure_first = "TREASURE_FIRST"
        src = [
            field.BranchIfEventWordLess(event_word.ESPERS_FOUND, self.espers_drafted, espers_first),
            field.BranchIfEventBitClear(npc_bit.BOSS_RUSH_LOOTED, treasure_first),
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

            treasure_first,
            field.Dialog(treasure_first_dialog),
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
            from boss_rush import affixes
            lines = self.plan.log_lines(names)
            lines += affixes.log_lines([[(fight.name, fight.affix, fight.affixed) for fight in chunk.fights]
                                        for chunk in self.plan.chunks])
            lines += [""] + self.roster.log_lines(names, esper_names, spell_names)
            lines += [""] + self.economy.log_lines()
            from boss_rush import treasure
            lines += [""] + treasure.log_lines(self.treasure)
            section("Boss Rush", lines, [])
