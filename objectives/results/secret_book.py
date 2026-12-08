from objectives.results._objective_result import *
import data.event_bit as event_bit

# the rare item "Books" (a locked chest on mt. zozo has it in the game: this randomizer never
# gives it), made over as the Secret Book, whose description in the rare items menu tells who
# the final boss is (-fb, a random one too)
RARE_ITEM = 9
RARE_ITEM_BIT = 0x1d0 + RARE_ITEM       # rare items are event bits, in the menu's order
NAME = "Secret Book"
LEAD, KEFKA_TEXT = "Atop Kefka's Tower waits…<line>", "Kefka! Whad'ya expect?"

NAMES_START, NAME_SIZE, NAME_PADDING = 0xefba0, 13, 0xff
DESCRIPTION_POINTERS, DESCRIPTIONS_START, RARE_ITEMS = 0xefb60, 0xefcb0, 20

_text_written = False
def text_mod():
    # the item's name, and its description in the place of the one it has (no longer than it).
    # done once, when the result is written: the final boss is chosen by then
    global _text_written
    if _text_written:
        return
    _text_written = True

    import data.text as text
    import final_boss
    from final_boss.final_boss import FinalBoss
    from memory.space import Reserve, Space

    boss = final_boss.get()
    who = KEFKA_TEXT if type(boss) is FinalBoss else (boss.HINT_NAME or boss.NAME)
    description = text.get_bytes(LEAD + who, text.TEXT2) + [0x00]

    def pointer(item):
        address = DESCRIPTION_POINTERS + item * 2
        return int.from_bytes(Space.rom.get_bytes(address, 2), "little")
    assert RARE_ITEM + 1 < RARE_ITEMS
    start, room = DESCRIPTIONS_START + pointer(RARE_ITEM), pointer(RARE_ITEM + 1) - pointer(RARE_ITEM)
    assert len(description) <= room, f"the secret book's description is {len(description)} bytes of {room}"
    Reserve(start, start + len(description) - 1, "secret book description").write(description)

    name = text.get_bytes(NAME, text.TEXT2)
    assert len(name) <= NAME_SIZE
    name += [NAME_PADDING] * (NAME_SIZE - len(name))
    start = NAMES_START + RARE_ITEM * NAME_SIZE
    Reserve(start, start + NAME_SIZE - 1, "secret book name").write(name)

class Field(field_result.Result):
    def src(self):
        text_mod()
        return [
            field.SetEventBit(RARE_ITEM_BIT),
        ]

class Battle(battle_result.Result):
    def src(self):
        text_mod()
        return [
            battle_result.SetBit(event_bit.address(RARE_ITEM_BIT), RARE_ITEM_BIT),
        ]

class Result(ObjectiveResult):
    NAME = NAME
    def __init__(self):
        super().__init__(Field, Battle)
