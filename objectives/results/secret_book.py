from objectives.results._objective_result import *
import data.event_bit as event_bit

# the rare item "Books" (a locked chest on mt. zozo has it in the game: this randomizer never
# gives it), made over as the Secret Book, whose description in the rare items menu tells who
# the final boss is (-fb, a random one too)
RARE_ITEM = 9
RARE_ITEM_BIT = 0x1d0 + RARE_ITEM       # rare items are event bits, in the menu's order
NAME = "Secret Book"
# (a line from the book, in quotes: the opening one is the game's own, as in the description of "Books")
OPEN_QUOTE, CLOSE_QUOTE = "<dotted line>", '"'
LEAD, KEFKA_TEXT = "Atop Kefka's Tower waits…<line>", "Kefka! Who did ya expect?"
# rare items no event of the game gives (autograph, manicure, opera record, magn.glass, eerie
# stone, odd picture, dull picture): the room of their descriptions is the secret book's
UNUSED_RARE_ITEMS = range(12, 19)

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
    description = text.get_bytes(OPEN_QUOTE + LEAD + who + CLOSE_QUOTE, text.TEXT2) + [0x00]

    def pointer_address(item):
        return DESCRIPTION_POINTERS + item * 2
    def pointer(item):
        return int.from_bytes(Space.rom.get_bytes(pointer_address(item), 2), "little")
    def set_pointer(item, value):
        Reserve(pointer_address(item), pointer_address(item) + 1, "secret book description pointer").write(
            list(value.to_bytes(2, "little")))

    # the description is written where those of the unused rare items are (its own place has
    # room for 49 bytes), and theirs become its end: nothing
    assert max(UNUSED_RARE_ITEMS) + 1 < RARE_ITEMS
    offset = pointer(UNUSED_RARE_ITEMS[0])
    room = pointer(max(UNUSED_RARE_ITEMS) + 1) - offset
    assert len(description) <= room, f"the secret book's description is {len(description)} bytes of {room}"
    start = DESCRIPTIONS_START + offset
    Reserve(start, start + len(description) - 1, "secret book description").write(description)
    set_pointer(RARE_ITEM, offset)
    for unused in UNUSED_RARE_ITEMS:
        set_pointer(unused, offset + len(description) - 1)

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
