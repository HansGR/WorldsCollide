from event.event import *
import final_boss

class FanaticsTower(Event):
    def name(self):
        return "Fanatic's Tower"

    def character_gate(self):
        return self.characters.STRAGO

    def init_rewards(self):
        self.reward1 = self.add_reward(RewardType.CHARACTER | RewardType.ESPER)
        self.reward2 = self.add_reward(RewardType.ITEM)

    def mod(self):
        self.strago_npc_id = 0x13
        self.strago_npc = self.maps.get_npc(0x16a, self.strago_npc_id)

        self.gau_magic_mod()
        self.relm_event_mod()
        self.tower_top_mod()
        self.magimaster_battle_mod()
        if self.args.final_boss != final_boss.KEFKA:
            self.final_boss_hint_mod()

        if self.reward1.type == RewardType.CHARACTER:
            self.character_mod(self.reward1.id)
        elif self.reward1.type == RewardType.ESPER:
            self.esper_mod(self.reward1.id)
        elif self.reward1.type == RewardType.ITEM:
            self.item_mod(self.reward1.id)

        self.finish_magimaster_check_mod()
        self.finish_strago_check_mod()

        self.log_reward(self.reward1)
        self.log_reward(self.reward2)

    def final_boss_hint_mod(self):
        # with -fb, what the man on the first floor sells for 100000 gp is who the final boss is (a
        # random one too, which may be kefka), in the style of the hint it replaces: he tells it
        # and hands over the secret book (objectives/results/secret_book.py), which says the same.
        # the game is saved to all three files as he is paid, so that the price cannot be had
        # back by loading one (not with -nosaves: there are no files). with the book, he tells it
        # again for nothing
        import importlib
        secret_book = importlib.import_module("objectives.results.secret_book")
        from final_boss.final_boss import FinalBoss
        OFFER_DIALOG, HINT_DIALOG = 2248, 2249
        NPC_EVENT_START, NPC_EVENT_END = 0xc51ff, 0xc5229
        NOT_ENOUGH_GP_BIT, NOT_ENOUGH_GP = 0x1be, 0xb69ff     # (set by RemoveGP; "not enough money.")
        PRICE = [60000, 40000]              # (an amount is 16 bits)

        boss = final_boss.get()
        if type(boss) is FinalBoss:
            hint = "Atop Kefka's Tower waits… Kefka!<page>Whad'ya expect me to say?"
        else:
            hint = ("Atop Kefka's Tower waits someone who ain't Kefka…"
                    f"<page>…they call {boss.HINT_PRONOUN} {boss.HINT_NAME or boss.NAME}.")
        saves = not self.args.no_saves
        offer = "For 100000 GP ya get my Secret Book, and the big secret in it!"
        if saves:
            offer += "<page>No take-backs: I write the deal into all three of yer save files."
        offer += "<page>Whad'ya say?<line><choice> (Hand over 100000 GP!)<line><choice> (No way!)<end>"
        received = "<page>It's all in the book. It's yers!<line>Received “Secret Book”!"
        if saves:
            received += "<line>(The game was saved to all three files.)"
        self.dialogs.set_text(OFFER_DIALOG, offer)
        self.dialogs.set_text(HINT_DIALOG, "Hooey!!!! <wait 60 frame><line>Right, here's the scoop:<line>" + hint + received + "<end>")
        again_dialog = self.dialogs.allocate_dialog("Ya got my book, don't ya? Fine, once more:<line>" + hint + "<end>")
        secret_book.text_mod()

        src = [
            field.BranchIfEventBitSet(secret_book.RARE_ITEM_BIT, "AGAIN"),
            field.DialogBranch(OFFER_DIALOG, dest1 = "PAY", dest2 = field.RETURN),
            field.Return(),

            "PAY",
            field.RemoveGP(PRICE[0]),
            field.BranchIfEventBitSet(NOT_ENOUGH_GP_BIT, NOT_ENOUGH_GP),
            field.RemoveGP(PRICE[1]),
            field.BranchIfEventBitSet(NOT_ENOUGH_GP_BIT, "REFUND"),
            field.SetEventBit(secret_book.RARE_ITEM_BIT),
        ]
        if saves:
            src += [
                field.SaveAllFiles(),
            ]
        src += [
            field.Dialog(HINT_DIALOG),
            field.Return(),

            "REFUND",
            field.AddGP(PRICE[0]),
            field.Branch(NOT_ENOUGH_GP),

            "AGAIN",
            field.Dialog(again_dialog),
            field.Return(),
        ]
        hint_event = Write(Bank.CC, src, "fanatics tower final boss hint")

        space = Reserve(NPC_EVENT_START, NPC_EVENT_END, "fanatics tower hint npc", field.NOP())
        space.write(
            field.Branch(hint_event.start_address),
        )

    def gau_magic_mod(self):
        # normally only the Fight command replaces magic, causing Gau to only have Item.
        # NOP the logic that blanks out everything except Magic + Item
        Reserve(0x2538c, 0x2538d, "fanatics tower magic cmd", field.NOP())

    def relm_event_mod(self):
        # normally there are 4 event tiles surrounding player when they enter map and if player steps on one
        # with relm in party and strago not already recruited the relm/strago event is triggered
        # need to move the event tiles to the bottom of the stairs so player can not go around them and miss
        # recruiting the character after defeating magi master
        # create left/right event tiles which move the player to the original north event tile and
        # call the original event code (skipping the old checks for strago recruited/relm in party)
        space = Reserve(0xc522e, 0xc5282, "fanatics tower relm/strago event tiles", field.NOP())

        relm_strago_event = 0xc5283
        left_tile_event = space.next_address
        space.write(
            field.ReturnIfEventBitClear(event_bit.DEFEATED_MAGIMASTER),
            field.ReturnIfEventBitSet(event_bit.RECRUITED_STRAGO_FANATICS_TOWER),
        )
        if self.args.character_gating:
            space.write(
                field.ReturnIfEventBitClear(event_bit.character_recruited(self.character_gate())),
            )
        space.write(
            field.Call(field.DISABLE_COLLISIONS_FOR_PARTY_MEMBERS),

            # move to where event normally happens and call normal event code
            field.EntityAct(0x31, True,
                field_entity.Move(direction.DOWN, 3),
                field_entity.Move(direction.RIGHT, 1),
                field_entity.Turn(direction.UP),
            ),
            field.Call(relm_strago_event),
            field.Return(),
        )

        right_tile_event = space.next_address
        space.write(
            field.ReturnIfEventBitClear(event_bit.DEFEATED_MAGIMASTER),
            field.ReturnIfEventBitSet(event_bit.RECRUITED_STRAGO_FANATICS_TOWER),
        )
        if self.args.character_gating:
            space.write(
                field.ReturnIfEventBitClear(event_bit.character_recruited(self.character_gate())),
            )
        space.write(
            field.Call(field.DISABLE_COLLISIONS_FOR_PARTY_MEMBERS),

            # move to where event normally happens and call normal event code
            field.EntityAct(0x31, True,
                field_entity.Move(direction.DOWN, 3),
                field_entity.Turn(direction.UP),
            ),
            field.Call(relm_strago_event),
            field.Return(),
        )

        self.maps.delete_event(0x16a, 8, 12) # relm/strago event tile (north)
        self.maps.delete_event(0x16a, 7, 13) # relm/strago event tile (west)
        self.maps.delete_event(0x16a, 9, 13) # relm/strago event tile (east)
        self.maps.delete_event(0x16a, 8, 14) # relm/strago event tile (south)

        from data.map_event import MapEvent

        # add event tile to bottom left of stairs
        new_event = MapEvent()
        new_event.x = 7
        new_event.y = 9
        new_event.event_address = left_tile_event - EVENT_CODE_START
        self.maps.add_event(0x16a, new_event)

        # add event tile to bottom right of stairs
        new_event = MapEvent()
        new_event.x = 8
        new_event.y = 9
        new_event.event_address = right_tile_event - EVENT_CODE_START
        self.maps.add_event(0x16a, new_event)

        space = Reserve(0xc528b, 0xc528f, "fanatics tower don't change party for relm", field.NOP())
        space = Reserve(0xc52aa, 0xc52cc, "fanatics tower relm runs up stairs you old fool", field.NOP())
        space = Reserve(0xc5303, 0xc5307, "fanatics tower relm looks up after strago jumps", field.NOP())
        space = Reserve(0xc5316, 0xc5326, "fanatics tower relm and strago face each other", field.NOP())
        space = Reserve(0xc5329, 0xc5350, "fanatics tower various relm animations", field.NOP())
        space = Reserve(0xc5356, 0xc5389, "fanatics tower more relm animations and foul mouthed", field.NOP())
        space = Reserve(0xc5392, 0xc5395, "fanatics tower turn relm left", field.NOP())
        space = Reserve(0xc53a2, 0xc53a5, "fanatics tower turn relm down", field.NOP())
        space = Reserve(0xc53ca, 0xc53df, "fanatics tower all right, make room for me", field.NOP())

        space = Reserve(0xc53fd, 0xc53fd, "fanatics tower party leader head nod", field.NOP())
        space.write(field_entity.PARTY0)

        space = Reserve(0xc5407, 0xc5408, "fanatics tower stop relm song before screen fade", field.NOP())

    def tower_top_mod(self):
        space = Reserve(0xc5548, 0xc554a, "fanatics tower master kefka's treasure", field.NOP())
        space = Reserve(0xc554d, 0xc554e, "fanatics tower long pause before magic master appears", field.NOP())

        self.item = self.reward2.id
        self.maps.set_chest_item(0x16e, 7, 7, self.item)

    def magimaster_battle_mod(self):
        boss_pack_id = self.get_boss("MagiMaster")

        space = Reserve(0xc5578, 0xc557e, "fanatic's tower invoke battle magimaster", field.NOP())
        space.write(
            field.InvokeBattle(boss_pack_id),
        )

    def character_music_mod(self, character):
        from music.song_utils import get_character_theme

        space = Reserve(0xc5327, 0xc5328, "Play Song Relm")
        space.write([
            field.StartSong(get_character_theme(character)),
        ])

    def character_mod(self, character):
        self.character_music_mod(character)
        self.strago_npc.sprite = character
        self.strago_npc.palette = self.characters.get_palette(character)

        space = Reserve(0xc540d, 0xc542a, "fanatics tower add character", field.NOP())
        space.write(
            field.RecruitAndSelectParty(character),
        )

    def esper_item_mod(self, esper_item_instructions):
        self.strago_npc.sprite = self.characters.get_random_esper_item_sprite()
        self.strago_npc.palette = self.characters.get_palette(self.strago_npc.sprite)

        space = Reserve(0xc5409, 0xc542a, "fanatics tower esper/item reward", field.NOP())
        space.write(
            esper_item_instructions,
            field.FadeOutScreen(4),
            field.WaitForFade(),
        )

    def esper_mod(self, esper):
        self.esper_item_mod([
            field.AddEsper(esper),
            field.Dialog(self.espers.get_receive_esper_dialog(esper)),
        ])

    def item_mod(self, item):
        self.esper_item_mod([
            field.AddItem(item),
            field.Dialog(self.items.get_receive_dialog(item)),
        ])

    def finish_magimaster_check_mod(self):
        src = [
            Read(0xc5583, 0xc5588), # load map
            field.FinishCheck(),
            field.Return(),
        ]
        space = Write(Bank.CC, src, "fanatic's tower magimaster finish check")
        finish_check = space.start_address

        space = Reserve(0xc5583, 0xc5588, "fanatic's tower load map after magimaster", field.NOP())
        space.write(
            field.Call(finish_check),
        )

    def finish_strago_check_mod(self):
        src = [
            Read(0xc5438, 0xc543d), # load map
            field.FinishCheck(),
            field.Return(),
        ]
        space = Write(Bank.CC, src, "fanatics tower strago finish check")
        finish_check = space.start_address

        space = Reserve(0xc5438, 0xc543d, "fanatics tower load map after strago", field.NOP())
        space.write(
            field.Call(finish_check),
        )
