from memory.space import Bank, START_ADDRESS_SNES, Reserve, Write, Read
from instruction.event import _Instruction, _Branch
import instruction.asm as asm
import instruction.c0 as c0
import args
from enum import IntEnum

def _set_opcode_address(opcode, address):
    FIRST_OPCODE = 0x35
    opcode_table_address = 0x098c4 + (opcode - FIRST_OPCODE) * 2
    space = Reserve(opcode_table_address, opcode_table_address + 1, "field opcode table, {opcode} {hex(address)}")
    space.write(
        (address & 0xffff).to_bytes(2, "little"),
    )

def _add_esper_increment():
    import data.event_word as event_word
    src = [
        asm.INC(event_word.address(event_word.ESPERS_FOUND), asm.ABS),
        Read(0xadd4, 0xadd6),   # advance event script
    ]
    space = Write(Bank.C0, src, "add esper command increment espers found event word")
    increment_found = space.start_address

    space = Reserve(0xadd4, 0xadd6, "add esper command jmp to increment event word", asm.NOP())
    space.write(asm.JMP(increment_found, asm.ABS))
_add_esper_increment()

class RemoveDeath(_Instruction):
    def __init__(self, character):
        import instruction.field as field
        from instruction.c0 import character_data_offset

        self.current_status = 0x1614 # character status effects address
        self.death_mask = field.Status.DEATH >> 8
        # add a special command specifically for removing death. 
        # This is used in special events (like Moogle Defense), where we want to revive even with permadeath
        # Code based on C0/AE2D - AE44 (gen. act. 88 to Remove status effects)
        src = [
            asm.JSR(character_data_offset, asm.ABS),
            asm.CPY(0x0250, asm.IMM16),
            asm.BCS("DONE"),
            asm.A16(),
            asm.LDA(self.current_status, asm.ABS_Y),
            asm.AND(~self.death_mask, asm.IMM16), # clear the DEATH bit
            asm.STA(self.current_status, asm.ABS_Y),
            asm.TDC(),
            asm.A8(),
            "DONE",
            asm.LDA(0x02, asm.IMM8),        # command size
            asm.JMP(0x9b5c, asm.ABS),       # next command
        ]
        space = Write(Bank.C0, src, "custom remove_death command")
        address = space.start_address

        opcode = 0x6f
        _set_opcode_address(opcode, address)

        RemoveDeath.__init__ = lambda self, character : super().__init__(opcode, character)
        self.__init__(character)

class SetEquipmentAndCommands(_Instruction):
    def __init__(self, to_character, from_character):
        from instruction.c0 import character_data_offset

        # subset of SetProperties vanilla command (0x40), which only sets equipment, commands, and character ID
        src = [
            #C0/A07C:	20AD9D  	JSR $9DAD		
            asm.JSR(character_data_offset, asm.ABS),
            # C0/A07F:	A916    	LDA #$16
            asm.LDA(0x16, asm.IMM8),
            # C0/A081:	8D0242  	STA $4202
            asm.STA(0x4202, asm.ABS),
            # C0/A084:	A5EC    	LDA $EC
            asm.LDA(0xEC, asm.DIR),
            # C0/A086:	8D0342  	STA $4203
            asm.STA(0x4203, asm.ABS),
            # C0/A089:	EA      	NOP
            asm.NOP(),
            # C0/A08A:	EA      	NOP
            asm.NOP(),
            # C0/A08B:	EA      	NOP
            asm.NOP(),
            # C0/A08C:	AE1642  	LDX $4216
            asm.LDX(0x4216, asm.ABS),
            # Commands
            # C0/A08F:	BFA27CED	LDA $ED7CA2,X	(command 1)
            asm.LDA(0xED7CA2, asm.LNG_X),
            # C0/A093:	991616  	STA $1616,Y
            asm.STA(0x1616, asm.ABS_Y),
            # C0/A096:	BFA37CED	LDA $ED7CA3,X	(command 2)
            asm.LDA(0xED7CA3, asm.LNG_X),
            # C0/A09A:	991716  	STA $1617,Y
            asm.STA(0x1617, asm.ABS_Y),
            # C0/A09D:	BFA47CED	LDA $ED7CA4,X	(command 3)
            asm.LDA(0xED7CA4, asm.LNG_X),
            # C0/A0A1:	991816  	STA $1618,Y
            asm.STA(0x1618, asm.ABS_Y),
            # C0/A0A4:	BFA57CED	LDA $ED7CA5,X	(command 4)
            asm.LDA(0xED7CA5, asm.LNG_X),
            # C0/A0A8:	991916  	STA $1619,Y
            asm.STA(0x1619, asm.ABS_Y),
            # Equipment
            # C0/A0CC:	BFAF7CED	LDA $ED7CAF,X	(R-hand)
            asm.LDA(0xED7CAF, asm.LNG_X),
            # C0/A0D0:	991F16  	STA $161F,Y
            asm.STA(0x161F, asm.ABS_Y),
            # C0/A0D3:	BFB07CED	LDA $ED7CB0,X	(L-hand)
            asm.LDA(0xED7CB0, asm.LNG_X),
            # C0/A0D7:	992016  	STA $1620,Y
            asm.STA(0x1620, asm.ABS_Y),
            # C0/A0DA:	BFB17CED	LDA $ED7CB1,X	(Body)
            asm.LDA(0xED7CB1, asm.LNG_X),
            # C0/A0DE:	992116  	STA $1621,Y
            asm.STA(0x1621, asm.ABS_Y),
            # C0/A0E1:	BFB27CED	LDA $ED7CB2,X	(Head)
            asm.LDA(0xED7CB2, asm.LNG_X),
            # C0/A0E5:	992216  	STA $1622,Y
            asm.STA(0x1622, asm.ABS_Y),
            # C0/A0E8:	BFB37CED	LDA $ED7CB3,X	(Relic 1)
            asm.LDA(0xED7CB3, asm.LNG_X),
            # C0/A0EC:	992316  	STA $1623,Y
            asm.STA(0x1623, asm.ABS_Y),
            # C0/A0EF:	BFB47CED	LDA $ED7CB4,X	(Relic 2)
            asm.LDA(0xED7CB4, asm.LNG_X),
            # C0/A0F3:	992416  	STA $1624,Y
            asm.STA(0x1624, asm.ABS_Y),

            # C0/A10D:	A5EC    	LDA $EC        (load parameter)
            asm.LDA(0xec, asm.DIR),
            # C0/A10F:	990016  	STA $1600,Y    (save character ID)
            asm.STA(0x1600, asm.ABS_Y),

            # C0/A17A:	A903    	LDA #$03
            asm.LDA(0x03, asm.IMM8),        # command size
            # C0/A17C:	4C5C9B  	JMP $9B5C
            asm.JMP(0x9b5c, asm.ABS),       # next command
        ]
        space = Write(Bank.C0, src, "custom swap equipment and commands command")
        address = space.start_address

        opcode = 0xa3
        _set_opcode_address(opcode, address)

        SetEquipmentAndCommands.__init__ = lambda self, to_character, from_character : super().__init__(opcode, to_character, from_character)
        self.__init__(to_character, from_character)


class BedHealCharacter(_Instruction):
    # -nfh bed heal, per character. Character arg is 0x00..0x0F for a
    # specific actor or 0x31..0x34 for PARTY0..PARTY3 (resolved via $9DAD).
    # Effect per character (mutually exclusive):
    #   dead                   -> revive to 1 HP (no-op if -permadeath)
    #   alive + any status     -> clear all field status bytes ($1614, $1615)
    #   alive + HP < max HP or MP < max MP:
    #                          -> current HP += max HP / 4 (capped at max)
    #                          -> current MP += max MP / 4 (capped at max)
    def __init__(self, character):
        from instruction.c0 import character_data_offset

        CURRENT_HP = 0x1609
        CURRENT_MP = 0x160d
        STATUS1    = 0x1614  # death bit is bit 7 here (matches permadeath.py)
        STATUS4    = 0x1615
        DEATH_MASK = 0x80

        MAX_HP_INTO_1E = 0xaee8  # JSR -> $1E = boosted max HP (capped at 9999)
        MAX_MP_INTO_1E = 0xafa3  # JSR -> $1E = boosted max MP
        NEXT_COMMAND   = 0x9b5c

        src = [
            # Resolve character data offset. Y = offset such that char data
            # lives at $1600+Y. Sentinel Y>=$0250 means no such slot.
            asm.JSR(character_data_offset, asm.ABS),
            asm.CPY(0x0250, asm.IMM16),
            asm.BCS("DONE"),

            # Is this character dead?
            asm.LDA(STATUS1, asm.ABS_Y),
            asm.AND(DEATH_MASK, asm.IMM8),
            asm.BEQ("NOT_DEAD"),
        ]

        if args.permadeath:
            # Permadeath: dead characters get no effect from the bed.
            src += [
                asm.BRA("DONE"),
            ]
        else:
            # Revive: clear death bit, HP = 1.
            src += [
                asm.LDA(STATUS1, asm.ABS_Y),
                asm.AND(0xff - DEATH_MASK, asm.IMM8),
                asm.STA(STATUS1, asm.ABS_Y),
                asm.A16(),
                asm.LDA(0x0001, asm.IMM16),
                asm.STA(CURRENT_HP, asm.ABS_Y),
                asm.A8(),
                asm.BRA("DONE"),
            ]

        src += [
            "NOT_DEAD",
            # Any non-death status bit in $1614?
            asm.LDA(STATUS1, asm.ABS_Y),
            asm.AND(0xff - DEATH_MASK, asm.IMM8),
            asm.BNE("HAS_STATUS"),
            # Any bit in $1615?
            asm.LDA(STATUS4, asm.ABS_Y),
            asm.BEQ("NO_STATUS"),

            "HAS_STATUS",
            # Clear both field status bytes. (Death is already 0 here.)
            asm.LDA(0x00, asm.IMM8),
            asm.STA(STATUS1, asm.ABS_Y),
            asm.STA(STATUS4, asm.ABS_Y),
            asm.BRA("DONE"),

            "NO_STATUS",
            # Alive + no status: heal HP if below max, AND heal MP.
            asm.JSR(MAX_HP_INTO_1E, asm.ABS),   # $1E = max HP, returns A8
            asm.A16(),
            asm.LDA(CURRENT_HP, asm.ABS_Y),
            asm.CMP(0x1e, asm.DIR),
            asm.BCS("HEAL_MP"),                 # current HP >= max -> heal MP

            # current HP += max HP / 4, capped at max HP.
            asm.LDA(0x1e, asm.DIR),
            asm.LSR(),
            asm.LSR(),
            asm.CLC(),
            asm.ADC(CURRENT_HP, asm.ABS_Y),
            asm.CMP(0x1e, asm.DIR),
            asm.BCC("STORE_HP"),
            asm.LDA(0x1e, asm.DIR),
            "STORE_HP",
            asm.STA(CURRENT_HP, asm.ABS_Y),
            asm.A8(),

            "HEAL_MP",
            # Reached from BCS above while still in A16. Vanilla MAX_MP
            # routine expects A8, so switch back before the JSR.
            asm.A8(),
            asm.JSR(MAX_MP_INTO_1E, asm.ABS),   # $1E = max MP, returns A8
            asm.A16(),
            asm.LDA(CURRENT_MP, asm.ABS_Y),
            asm.CMP(0x1e, asm.DIR),
            asm.BCS("DONE"),            # already at max MP, nothing to do

            # current MP += max MP / 4, capped at max MP.
            asm.LDA(0x1e, asm.DIR),
            asm.LSR(),
            asm.LSR(),
            asm.CLC(),
            asm.ADC(CURRENT_MP, asm.ABS_Y),
            asm.CMP(0x1e, asm.DIR),
            asm.BCC("STORE_MP"),
            asm.LDA(0x1e, asm.DIR),
            "STORE_MP",
            asm.STA(CURRENT_MP, asm.ABS_Y),

            "DONE",
            asm.TDC(),
            asm.A8(),
            asm.LDA(0x02, asm.IMM8),   # command size: opcode + 1 arg byte
            asm.JMP(NEXT_COMMAND, asm.ABS),
        ]

        space = Write(Bank.C0, src, "nfh bed heal single character")
        address = space.start_address

        opcode = 0xa4
        _set_opcode_address(opcode, address)

        BedHealCharacter.__init__ = lambda self, character: super().__init__(opcode, character)
        self.__init__(character)


class ToggleWorlds(_Instruction):
    def __init__(self):
        fade_load_map = 0xab47

        src = [
            asm.LDA(0x1f69, asm.ABS),           # a = low 8 bits of parent map
            asm.XOR(1, asm.IMM8),               # toggle last bit of parent map id
            asm.STA(0x1f69, asm.ABS),           # update parent map
            asm.JMP(fade_load_map, asm.ABS),    # jump to original fade load map command
        ]
        space = Write(Bank.C0, src, "custom toggle worlds instruction")
        address = space.start_address

        opcode = 0x6d
        _set_opcode_address(opcode, address)

        # same args as airship lift-off load map
        # special map 0x1ff, return to parent map at same position/direction
        args = [0xff, 0x25, 0x00, 0x00, 0x01]

        ToggleWorlds.__init__ = lambda self : super().__init__(opcode, *args)
        self.__init__()

class LoadEsperFound(_Instruction):
    def __init__(self, esper):
        import data.event_bit as event_bit
        result_byte = event_bit.address(event_bit.multipurpose(0))
        src = [
            asm.LDA(0xeb, asm.DIR),
            asm.JSR(c0.esper_found, asm.ABS),
            asm.STA(result_byte, asm.ABS),
            asm.LDA(0x02, asm.IMM8),        # command size
            asm.JMP(0x9b5c, asm.ABS),       # next command
        ]
        space = Write(Bank.C0, src, "custom load esper found instruction")
        address = space.start_address

        opcode = 0x83
        _set_opcode_address(opcode, address)

        LoadEsperFound.__init__ = lambda self, esper : super().__init__(opcode, esper)
        self.__init__(esper)

class LoadPartiesWithCharacters(_Instruction):
    ''' Sets bits 0-2 in event word when those parties have characters.'''
    def __init__(self):
        import data.event_bit as event_bit
        result_byte = event_bit.address(event_bit.multipurpose(0))
        src = [
            asm.STZ(result_byte, asm.ABS),
            asm.LDX(0x0000, asm.IMM16),
            "START_CHARACTER_LOOP",
            asm.LDA(0x1850, asm.ABS_X), # load the character data 
            asm.AND(0x47, asm.IMM8),    # isolate the enabled bit and party bits (note: there are 3 party bits, but we only use 2.)
            "CHECK_PARTY_1",
            asm.CMP(0x41, asm.IMM8),
            asm.BNE("CHECK_PARTY_2"),
            # character enabled and in party 1
            asm.LDA(result_byte, asm.ABS),
            asm.ORA(0x01, asm.IMM8), # set bit 0 in the result to indicate party 1 has an enabled character
            asm.STA(result_byte, asm.ABS),
            asm.BRA("NEXT_CHARACTER"),
            "CHECK_PARTY_2",
            asm.CMP(0x42, asm.IMM8),
            asm.BNE("CHECK_PARTY_3"),
            # character enabled and in party 2
            asm.LDA(result_byte, asm.ABS),
            asm.ORA(0x02, asm.IMM8), # set bit 1 in the result to indicate party 2 has an enabled character 
            asm.STA(result_byte, asm.ABS),
            asm.BRA("NEXT_CHARACTER"),
            "CHECK_PARTY_3",
            asm.CMP(0x43, asm.IMM8),
            asm.BNE("NEXT_CHARACTER"),
            # character enabled and in party 3
            asm.LDA(result_byte, asm.ABS),
            asm.ORA(0x04, asm.IMM8), # set bit 2 in the result to indicate party 3 has an enabled character
            asm.STA(result_byte, asm.ABS),
            # end of loop iteration -- increment X for another go
            "NEXT_CHARACTER",
            asm.INX(),
            asm.CPX(0x000f, asm.IMM16), # did we check all 16 characters?
            asm.BNE("START_CHARACTER_LOOP"), # if not, check the next one
            asm.LDA(0x01, asm.IMM8),        # command size
            asm.JMP(0x9b5c, asm.ABS),       # next command
        ]

        space = Write(Bank.C0, src, "custom load parties with characters instruction")
        address = space.start_address

        opcode = 0xe5
        _set_opcode_address(opcode, address)

        LoadPartiesWithCharacters.__init__ = lambda self : super().__init__(opcode)
        self.__init__()

class RecruitCharacter(_Instruction):
    def __init__(self, character):
        recruit_character_function = START_ADDRESS_SNES + c0.recruit_character
        src = [
            asm.JSL(recruit_character_function),
            asm.LDA(0x02, asm.IMM8),        # command size
            asm.JMP(0x9b5c, asm.ABS),       # next command
        ]
        space = Write(Bank.C0, src, "custom recruit_character command")
        address = space.start_address

        opcode = 0x76
        _set_opcode_address(opcode, address)

        RecruitCharacter.__init__ = lambda self, character : super().__init__(opcode, character)
        self.__init__(character)

    def __str__(self):
        return super().__str__(self.args[0])

class _InvokeBattleType(_Instruction):
    # invoke battle with given type (front/back/pincer/side) regardless of formation settings
    def __init__(self, pack, battle_type, background):
        self.pack = pack
        self.battle_type = battle_type

        # i did not see anywhere in the event script using the sound flag and only 7 (removed)
        #   scenes using battle animation flag
        # this custom function replaces the battle sound/animation flags with battle type bits
        # front = 0, back = 1, pincer = 2, side = 3
        super().__init__(self.write(), pack - 0x100, background | (battle_type << 6))

    def __str__(self):
        return super().__str__(f"{str(self.pack)}, {str(self.battle_type)}")

    def write(self):
        src = [
            asm.A8(),
            asm.LDA(0xec, asm.DIR),         # a = type bits and background
            asm.AND(0xc0, asm.IMM8),        # a = battle type bits
            asm.ROL(),
            asm.ROL(),
            asm.ROL(),                      # shift type bits to the beginning of the byte
            asm.ORA(0x04, asm.IMM8),        # add 4 to indicate a battle type is given (even if type is zero)
            asm.TAY(),                      # y = battle type (y is unused by battle setup function)
            asm.LDA(0xc0, asm.IMM8),        # a = mask for sound/animation flags
            asm.TRB(0xec, asm.DIR),         # overwrite custom battle type bits with sound/animation true
            asm.JSR(0xa5a7, asm.ABS),       # battle setup (formation, background, music, transition animation)
            asm.TYA(),                      # a = battle type
            asm.STA(0x11e3, asm.ABS),       # store battle type in upper byte of battle background
            asm.JMP(0xa57b, asm.ABS),       # jmp to original invoke battle command code (after setup)
        ]
        space = Write(Bank.C0, src, "custom invoke_battle_type command")
        invoke_battle_type_address = space.start_address

        src = [
            asm.LDA(0x11e3, asm.ABS),       # a = battle type
            asm.CMP(0x00, asm.IMM8),        # compare to zero and set carry flag if a >= 0 (for sbc)
            asm.BEQ("LOAD_BATTLE_TYPE"),    # branch if battle type is zero
            asm.SBC(0x04, asm.IMM8),        # subtract 4 (the flag value i added)
            asm.STA(0x201f, asm.ABS),       # store battle type in correct battle ram location
            asm.LDA(0x00, asm.IMM8),
            asm.STA(0x11e3, asm.ABS),       # set upper byte of battle bg to 0 to prevent possible side-effects
            asm.RTS(),

            "LOAD_BATTLE_TYPE",
            Read(0x22e3a, 0x22e3c),
            asm.JMP(0x2e3d, asm.ABS),       # jmp back to normal battle type loading code
        ]
        space = Write(Bank.C2, src, "custom event instruction battle type check")
        battle_type_check = space.start_address

        space = Reserve(0x22e3a, 0x22e3c, "battle load relic effects 2", asm.NOP())
        space.write(
            asm.JMP(battle_type_check, asm.ABS),    # jmp to custom event instruction battle type check
        )

        opcode = 0x6e
        _set_opcode_address(opcode, invoke_battle_type_address)

        _InvokeBattleType.write = lambda self : opcode
        return self.write()

class BranchChance(_Branch):
    def __init__(self, chance, destination):
        self.chance = chance
        if chance > 255 or chance < 0:
            raise ValueError(f"branch_chance: invalid chance {chance}")
        elif chance <= 1:
            chance = int(chance * 255) # convert from decimal
        super().__init__(self.write(), [chance], destination)

    def __str__(self):
        return super().__str__(f"{self.chance:0.3}")

    def write(self):
        # after rng, jump inside event command 0xbd (50% branch command) to execute the result
        yes_branch = 0xb291
        no_branch = 0xb278

        src = [
            asm.JSR(c0.rng, asm.ABS),       # a = random number 0 to 255
            asm.CMP(0xeb, asm.DIR),         # compare to given chance
            asm.BLT("BRANCH"),              # if random number < chance

            # increment $e5 to account for branch_chance having 1 extra argument than 0xbd
            asm.INC(0xe5, asm.DIR),
            asm.JMP(no_branch, asm.ABS),

            "BRANCH",
            asm.LDX(0xec, asm.DIR),         # x = low bytes of destination
            asm.STX(0xe5, asm.DIR),
            asm.LDA(0xee, asm.DIR),         # a = high byte of destination
            asm.JMP(yes_branch, asm.ABS),
        ]
        space = Write(Bank.C0, src, "custom branch_chance command")
        address = space.start_address

        opcode = 0xa5
        _set_opcode_address(opcode, address)

        BranchChance.write = lambda self : opcode
        return self.write()

class LongCall(_Instruction):
    # call function outside of event code
    # input: 24 bit address of the function to call and an optional argument to call it with

    ARG_ADDRESS = 0xee
    def __init__(self, function_address, arg = 0):
        src = [
            asm.TDC(),
            asm.LDA(0x05, asm.IMM8),        # command size
            asm.JMP(0x9b5c, asm.ABS),       # next command
        ]
        space = Write(Bank.C0, src, "custom long call return")
        return_address = space.start_address

        src = [
            # copy jsl behavior, bank/address will be popped from stack by rtl
            asm.PHK(),                              # push program bank register
            asm.A16(),
            asm.LDA(return_address - 1, asm.IMM16), # -1 because rtl pulls pc from stack and increments it
            asm.PHA(),                              # push address to return to

            # store 24 bit address to call, and jump to it
            asm.LDA(0xeb, asm.DIR),
            asm.STA(0x05f4, asm.ABS),               # 0x05f4 is same address field.Call uses in c0
            asm.A8(),
            asm.LDA(0xed, asm.DIR),
            asm.STA(0x05f6, asm.ABS),

            asm.JMP(0x05f4, asm.ABS_24),
        ]
        space = Write(Bank.C0, src, "custom long call")
        address = space.start_address

        opcode = 0x8f # overwrite learn all swdtech
        _set_opcode_address(opcode, address)

        LongCall.__init__ = (lambda self, function_address, arg = 0 :
                             super().__init__(opcode, function_address.to_bytes(3, "little"), arg))
        self.__init__(function_address, arg)

class _Grant:
    """What GrantExperience and GrantMagicPoints share.

    Both do to every member of the current party what the end of a battle does, by calling
    the battle's own routines in bank c2 (so whatever a seed changes about levelling or spell
    learning holds here too).  Those routines expect a battle's registers (8 bit a, 16 bit x/y,
    direct page 0: the field's as well) and only touch ram below $2000 on the paths taken
    here, which the field's data bank reaches the same as the battle's.  Their messages go to
    the battle screen, so every path to one is closed off: $f2 = 0 (no "gained a level"),
    $f0 bits 6-7 set (no "new technique"/"new blitz"), and just-learned spells are marked as
    known by mark_learned here instead of c2/6133.

    Scratch: $f0-$f2 are saved and restored; $f3-$ff are the field's decompression scratch,
    free between uses; $eb-$ef hold the command's own arguments.
    """
    CHARACTER_DATA = 0x1600         # 37 bytes per character
    CHARACTER_SIZE = 37
    LEVEL = 0x1608
    EXPERIENCE = 0x1611             # 3 bytes
    ESPER = 0x161e                  # $ff = none
    EQUIPMENT = 0x161f              # weapon, shield, helmet, armor, relic, relic
    EQUIPMENT_SLOTS = 6
    RELICS = (0x1623, 0x1624)
    PARTY_OF = 0x1850               # a byte per character: low three bits = the party they are in
    CURRENT_PARTY = 0x1a6d
    SPELLS = 0x1a6e                 # 54 bytes per character: percent learned, $80 just learned, $ff known
    SPELL_COUNT = 54
    SPELL_LEARNERS = 12             # gogo and umaro have no spell list
    JUST_LEARNED, KNOWN = 0x80, 0xff
    EXPERIENCE_CAP = 0xc26276       # the battle's own cap: 15,000,000, or what a level cap (-lc) makes of it
    EXP_EGG = 228

    character = 0xf3                # loop counter ($f6-$f9 are the level check's: c2/606d shifts $f8 as a word)
    spells = 0xf4                   # address of the character's spell list (as c2/6283 leaves it)
    messages = 0xf0
    level_up_message = 0xf2
    magic_points = 0xfb             # what a battle was worth (c2/604b reads it)
    points_left = 0xfa

    _c2 = {}
    @classmethod
    def c2(cls, name, address):
        # the routines end in rts: give them a way back to another bank
        if name not in cls._c2:
            space = Write(Bank.C2, [asm.JSR(address, asm.ABS), asm.RTL()], f"grant: far {name}")
            cls._c2[name] = space.start_address_snes
        return cls._c2[name]

    _mark_learned = None
    @classmethod
    def mark_learned(cls):
        if cls._mark_learned is None:
            src = [
                asm.LDY(cls.SPELL_COUNT - 1, asm.IMM16),
                "SPELL_LOOP",
                asm.LDA(cls.spells, asm.DIR_16_Y),
                asm.CMP(cls.JUST_LEARNED, asm.IMM8),
                asm.BNE("NEXT_SPELL"),
                asm.LDA(cls.KNOWN, asm.IMM8),
                asm.STA(cls.spells, asm.DIR_16_Y),
                "NEXT_SPELL",
                asm.DEY(),
                asm.BPL("SPELL_LOOP"),
                asm.RTS(),
            ]
            cls._mark_learned = Write(Bank.F0, src, "grant: mark just learned spells as known").start_address
        return cls._mark_learned

    @classmethod
    def for_party(cls, member, characters, name):
        """A routine (rtl) that calls `member` (same bank, rts) for each of the first `characters`
        characters who is in the current party, with x = character data offset (keep it),
        $f4 = address of their spell list, 8 bit a, 16 bit x/y."""
        src = [
            asm.LDA(cls.messages, asm.DIR),
            asm.PHA(),
            asm.LDA(cls.messages + 1, asm.DIR),
            asm.PHA(),
            asm.LDA(cls.level_up_message, asm.DIR),
            asm.PHA(),

            asm.LDX(0x0000, asm.IMM16),
            asm.A16(),
            asm.LDA(cls.SPELLS, asm.IMM16),
            asm.STA(cls.spells, asm.DIR),
            asm.TDC(),
            asm.A8(),
            asm.STZ(cls.character, asm.DIR),

            "CHARACTER_LOOP",
            asm.TDC(),
            asm.LDA(cls.character, asm.DIR),
            asm.TAY(),
            asm.LDA(cls.PARTY_OF, asm.ABS_Y),
            asm.AND(0x07, asm.IMM8),
            asm.CMP(cls.CURRENT_PARTY, asm.ABS),
            asm.BNE("NEXT_CHARACTER"),
            asm.JSR(member, asm.ABS),

            "NEXT_CHARACTER",
            asm.A16(),
            asm.TXA(),
            asm.CLC(),
            asm.ADC(cls.CHARACTER_SIZE, asm.IMM16),
            asm.TAX(),
            asm.LDA(cls.spells, asm.DIR),
            asm.CLC(),
            asm.ADC(cls.SPELL_COUNT, asm.IMM16),
            asm.STA(cls.spells, asm.DIR),
            asm.TDC(),
            asm.A8(),
            asm.INC(cls.character, asm.DIR),
            asm.LDA(cls.character, asm.DIR),
            asm.CMP(characters, asm.IMM8),
            asm.BLT("CHARACTER_LOOP"),

            asm.PLA(),
            asm.STA(cls.level_up_message, asm.DIR),
            asm.PLA(),
            asm.STA(cls.messages + 1, asm.DIR),
            asm.PLA(),
            asm.STA(cls.messages, asm.DIR),
            asm.RTL(),
        ]
        return Write(Bank.F0, src, name).start_address_snes

    @staticmethod
    def command(opcode, size, routine, name):
        src = [
            asm.JSL(routine),
            asm.TDC(),
            asm.LDA(size, asm.IMM8),        # command size
            asm.JMP(0x9b5c, asm.ABS),       # next command
        ]
        space = Write(Bank.C0, src, name)
        _set_opcode_address(opcode, space.start_address)

class GrantExperience(_Instruction):
    """Every member of the current party gains `amount` experience, then the levels it is worth.

    As after a battle: the amount is doubled by an Exp. Egg, each level brings its hp and mp,
    the equipped esper's bonus, and the spells and techniques of that level.  Unlike a battle,
    the amount is not divided, the fallen are not left out, and nothing is announced.
    """
    MAX = 2 ** 24 - 1
    amount = 0xeb       # the command's argument, 3 bytes

    def __init__(self, amount):
        cap = _Grant.EXPERIENCE_CAP     # 3 bytes in the rom
        src = [
            asm.A16(),
            asm.CLC(),
            asm.LDA(_Grant.EXPERIENCE, asm.ABS_X),
            asm.ADC(self.amount, asm.DIR),
            asm.STA(_Grant.EXPERIENCE, asm.ABS_X),
            asm.A8(),
            asm.LDA(_Grant.EXPERIENCE + 2, asm.ABS_X),
            asm.ADC(self.amount + 2, asm.DIR),
            asm.STA(_Grant.EXPERIENCE + 2, asm.ABS_X),
            asm.BCS("CAP"),                 # past 24 bits
            asm.CMP(cap + 2, asm.LNG),
            asm.BLT("DONE"),
            asm.BNE("CAP"),
            asm.A16(),
            asm.LDA(_Grant.EXPERIENCE, asm.ABS_X),
            asm.CMP(cap, asm.LNG),
            asm.A8(),                       # (keeps the carry)
            asm.BLT("DONE"),
            "CAP",
            asm.A16(),
            asm.LDA(cap, asm.LNG),
            asm.STA(_Grant.EXPERIENCE, asm.ABS_X),
            asm.A8(),
            asm.LDA(cap + 2, asm.LNG),
            asm.STA(_Grant.EXPERIENCE + 2, asm.ABS_X),
            "DONE",
            asm.RTS(),
        ]
        add_experience = Write(Bank.F0, src, "grant experience: add, up to the cap").start_address

        level_up = _Grant.c2("level up", 0x606d)    # levels up while the experience allows
        src = [
            asm.JSR(add_experience, asm.ABS),
        ]
        for slot, relic in enumerate(_Grant.RELICS):
            src += [
                asm.LDA(relic, asm.ABS_X),
                asm.CMP(_Grant.EXP_EGG, asm.IMM8),
                asm.BEQ("EXP_EGG"),
            ]
        src += [
            asm.BRA("LEVEL_UP"),
            "EXP_EGG",
            asm.JSR(add_experience, asm.ABS),

            "LEVEL_UP",
            asm.STZ(_Grant.level_up_message, asm.DIR),
            asm.LDA(0xc0, asm.IMM8),
            asm.STA(_Grant.messages, asm.DIR),
            asm.JSL(level_up),
            asm.LDA(_Grant.character, asm.DIR),
            asm.CMP(_Grant.SPELL_LEARNERS, asm.IMM8),
            asm.BGE("RETURN"),
            asm.JSR(_Grant.mark_learned(), asm.ABS),
            "RETURN",
            asm.RTS(),
        ]
        member = Write(Bank.F0, src, "grant experience: one character").start_address

        import data.characters as characters
        routine = _Grant.for_party(member, characters.Characters.CHARACTER_COUNT, "grant experience")

        opcode = 0x66
        _Grant.command(opcode, 4, routine, "custom grant_experience command")

        GrantExperience.__init__ = (lambda self, amount :
                                    super().__init__(opcode, amount.to_bytes(3, "little")))
        self.__init__(amount)

class GrantMagicPoints(_Instruction):
    """Every member of the current party progresses on the spells their esper and equipment
    teach, as after a battle worth `points` magic points.

    A battle's arithmetic is 8 bit (learn rate x points has to stay below 256), so the points
    are handed over as battles of at most 10.  Not counted: a battle towards uncursing the
    Cursed Shield, and Morph time.
    """
    MAX = 2 ** 8 - 1
    STEP = 10           # x the highest learn rate (20) = 200
    points = 0xeb       # the command's argument

    def __init__(self, points):
        ITEM_DATA = 0xd85000        # 30 bytes per item: +3 learn rate, +4 spell taught
        ITEM_SIZE = 30

        progress = _Grant.c2("spell progress", 0x604b)  # a = learn rate (flags set by it), y = spell
        esper = _Grant.c2("esper spell progress", 0x602a)   # a = esper, x = character data offset

        src = [
            asm.LDA(self.points, asm.DIR),
            asm.STA(_Grant.points_left, asm.DIR),
            asm.STZ(_Grant.messages + 1, asm.DIR),

            "BATTLE_LOOP",
            asm.LDA(_Grant.points_left, asm.DIR),
            asm.BEQ("LEARNED"),
            asm.CMP(self.STEP + 1, asm.IMM8),
            asm.BLT("STEP"),
            asm.LDA(self.STEP, asm.IMM8),
            "STEP",
            asm.STA(_Grant.magic_points, asm.DIR),
            asm.LDA(_Grant.points_left, asm.DIR),
            asm.SEC(),
            asm.SBC(_Grant.magic_points, asm.DIR),
            asm.STA(_Grant.points_left, asm.DIR),

            # spells taught by equipment (c2/5fef without the cursed shield's count)
            asm.PHX(),
            asm.LDY(_Grant.EQUIPMENT_SLOTS, asm.IMM16),
            "EQUIPMENT_LOOP",
            asm.LDA(_Grant.EQUIPMENT, asm.ABS_X),
            asm.CMP(0xff, asm.IMM8),
            asm.BEQ("NEXT_EQUIPMENT"),
            asm.PHX(),
            asm.PHY(),
            asm.STA(0x4202, asm.ABS),
            asm.LDA(ITEM_SIZE, asm.IMM8),
            asm.STA(0x4203, asm.ABS),
            asm.NOP(),
            asm.NOP(),
            asm.NOP(),
            asm.A16(),
            asm.LDA(0x4216, asm.ABS),       # item * size of an item's data
            asm.TAX(),
            asm.TDC(),
            asm.A8(),
            asm.LDA(ITEM_DATA + 4, asm.LNG_X),
            asm.TAY(),
            asm.LDA(ITEM_DATA + 3, asm.LNG_X),
            asm.JSL(progress),
            asm.PLY(),
            asm.PLX(),
            "NEXT_EQUIPMENT",
            asm.INX(),
            asm.DEY(),
            asm.BNE("EQUIPMENT_LOOP"),
            asm.PLX(),

            # spells taught by the esper
            asm.LDA(_Grant.ESPER, asm.ABS_X),
            asm.BMI("BATTLE_LOOP"),
            asm.JSL(esper),
            asm.BRA("BATTLE_LOOP"),

            "LEARNED",
            asm.JMP(_Grant.mark_learned(), asm.ABS),
        ]
        member = Write(Bank.F0, src, "grant magic points: one character").start_address
        routine = _Grant.for_party(member, _Grant.SPELL_LEARNERS, "grant magic points")

        opcode = 0x67
        _Grant.command(opcode, 2, routine, "custom grant_magic_points command")

        GrantMagicPoints.__init__ = lambda self, points : super().__init__(opcode, points)
        self.__init__(points)
