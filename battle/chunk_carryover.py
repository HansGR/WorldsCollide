from memory.space import Bank, START_ADDRESS_SNES, Reserve, Write
import instruction.asm as asm
import data.event_word as event_word
import args

from boss_rush.fights import NOT_IN_CHUNK, FIRST_FIGHT, MIDDLE_FIGHT, LAST_FIGHT

# Boss Rush fights its bosses three to a chunk with nothing in between, and the
# party should come out of one fight and into the next as it would if they were a
# single battle: slowed stays slowed, hasted stays hasted, a spent esper stays spent.
#
# The game itself carries very little from battle to battle (C2/4957): hp, mp,
# status byte 1 (dark, zombie, poison, imp, petrify, wound...) and dog block/float.
# This adds the rest, between the fights of a chunk only:
#
#   status byte 2   condemned, image, mute, berserk, muddle, seizure, sleep
#   status byte 3   regen, slow, haste, stop, shell, safe, reflect
#   status byte 4   frozen, life 3
#   once a battle   esper summoned, desperation attack used
#
# Not carried: near fatal (follows from hp), dance, rage, morph, chant and hide,
# which are states of a command in progress rather than of the character.
#
# The statuses come back as "status to set" at the start of the next battle, the
# way a relic's are, so each goes through its normal handler and its timer
# (stop, sleep, reflect, the condemned count) starts afresh.
#
# Which fight of the chunk a battle is, the event script says in an event word
# (boss_rush/fights.py).

# statuses carried, by in-battle status byte
STATUS_2_CARRIED = 0xfd     # all but near fatal
STATUS_3_CARRIED = 0xfe     # all but dance
STATUS_4_KEPT = 0xc0        # what the game keeps after any battle: dog block, float
STATUS_4_CARRIED = 0xc6     # ... plus frozen and life 3

# save ram nothing else uses. it is not cleared on a new game and does not need to be:
# a fight only reads what the fight before it in the same chunk wrote
#   +0..+7   status bytes 2 and 3 of the four battle slots
#   +8       characters (battle slot bits) who have summoned their esper
#   +9       characters who have used their desperation attack
CARRIED = 0x1e36
ESPER_USED = CARRIED + 8
DESPERATION_USED = CARRIED + 9

class _ChunkCarryover:
    def __init__(self):
        self.fight = event_word.address(event_word.BOSS_RUSH_FIGHT)

        self.battle_end_mod()
        self.battle_start_mod()
        self.stay_in_party_mod()

    def battle_end_mod(self):
        # in: a, x 8 bit; x = battle slot * 2.  out: a = status byte 4 to keep after battle
        carry = "CARRY"
        src = [
            asm.LDA(self.fight, asm.ABS),
            asm.BEQ("KEEP"),                    # not in a chunk
            asm.CMP(LAST_FIGHT, asm.IMM8),
            asm.BNE(carry),

            "KEEP",
            asm.LDA(0x3ef9, asm.ABS_X),         # status byte 4
            asm.AND(STATUS_4_KEPT, asm.IMM8),
            asm.RTL(),

            carry,
            asm.LDA(0x3ee5, asm.ABS_X),         # status byte 2
            asm.AND(STATUS_2_CARRIED, asm.IMM8),
            asm.STA(CARRIED, asm.ABS_X),
            asm.LDA(0x3ef8, asm.ABS_X),         # status byte 3
            asm.AND(STATUS_3_CARRIED, asm.IMM8),
            asm.STA(CARRIED + 1, asm.ABS_X),

            asm.LDA(0x3f2e, asm.ABS),           # who has summoned an esper this battle
            asm.STA(ESPER_USED, asm.ABS),
            asm.LDA(0x3f2f, asm.ABS),           # who has used a desperation attack
            asm.STA(DESPERATION_USED, asm.ABS),

            asm.LDA(0x3ef9, asm.ABS_X),         # status byte 4
            asm.AND(STATUS_4_CARRIED, asm.IMM8),
            asm.RTL(),
        ]
        space = Write(Bank.F0, src, "boss rush carry statuses out of battle")
        carry_out = space.start_address

        # C2/4957: lda $3ef9,x : and #$c0   (keep only dog block and float after battle)
        space = Reserve(0x24957, 0x2495b, "boss rush call carry statuses out of battle", asm.NOP())
        space.write(
            asm.JSL(START_ADDRESS_SNES + carry_out),
        )

    def battle_start_mod(self):
        # in: a, x, y 16 bit; x = battle slot * 2.
        # out: a 8 bit; a = status byte 2 to set, b = status byte 3 to set
        src = [
            asm.A8(),
            asm.LDA(self.fight, asm.ABS),
            asm.CMP(MIDDLE_FIGHT, asm.IMM8),    # carry set: a fight with a fight before it
            asm.A16(),
            asm.LDA(0x3c6c, asm.ABS_X),         # replaced: statuses 2 and 3 given by equipment
            asm.BCC("DONE"),

            asm.ORA(CARRIED, asm.ABS_X),        # and those the last fight left behind,
            asm.STZ(CARRIED, asm.ABS_X),        # once: a slot not saved next time leaves nothing
            asm.PHA(),
            asm.A8(),
            asm.LDA(0x3018, asm.ABS_X),         # this character's battle slot bit
            asm.AND(ESPER_USED, asm.ABS),
            asm.TSB(0x3f2e, asm.ABS),           # esper already summoned this chunk
            asm.LDA(0x3018, asm.ABS_X),
            asm.AND(DESPERATION_USED, asm.ABS),
            asm.TSB(0x3f2f, asm.ABS),           # desperation attack already used this chunk
            asm.A16(),
            asm.PLA(),

            "DONE",
            asm.A8(),                           # replaced: sep #$20
            asm.RTL(),
        ]
        space = Write(Bank.F0, src, "boss rush carry statuses into battle")
        carry_in = space.start_address

        # C2/27F8: lda $3c6c,x : sep #$20
        space = Reserve(0x227f8, 0x227fc, "boss rush call carry statuses into battle", asm.NOP())
        space.write(
            asm.JSL(START_ADDRESS_SNES + carry_in),
        )

        # status byte 4 comes back through the out of battle status byte: the mask applied to it
        # at C2/2821 is written by battle/auto_status.py, which lets STATUS_4_CARRIED through

    def stay_in_party_mod(self):
        # C2/4954: a character blown out of the battle (BabaBreath) is taken out of the party
        # for good. the tournament has no bench to send them to: they sit out the fight only
        space = Reserve(0x24954, 0x24956, "boss rush do not remove characters from party after battle", asm.NOP())

if args.boss_rush:
    chunk_carryover = _ChunkCarryover()
