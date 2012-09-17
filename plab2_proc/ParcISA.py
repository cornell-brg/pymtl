from pymtl import *

#-------------------------------------------------------------------------
# Parc Instruction Fields
#-------------------------------------------------------------------------

OP    = slice( 26, 32 )
RS    = slice( 21, 26 )
RT    = slice( 16, 21 )
RD    = slice( 11, 16 )
SHAMT = slice(  6, 11 )
FUNC  = slice(  0,  6 )
IMM   = slice(  0, 16 )
TGT   = slice(  0, 26 )

#-------------------------------------------------------------------------
# Parc Instruction Definitions
#-------------------------------------------------------------------------

NOP   =   0   # 0b000000_00000_00000_00000_00000_000000
ADDIU =   1   # 0b001001_?????_?????_?????_?????_??????
ORI   =   2   # 0b001101_?????_?????_?????_?????_??????
LUI   =   3   # 0b001111_00000_?????_?????_?????_??????
ADDU  =   4   # 0b000000_?????_?????_?????_00000_100001
LW    =   5   # 0b100011_?????_?????_?????_?????_??????
SW    =   6   # 0b101011_?????_?????_?????_?????_??????
JAL   =   7   # 0b000011_?????_?????_?????_?????_??????
JR    =   8   # 0b000000_?????_00000_00000_00000_001000
BNE   =   9   # 0b000101_?????_?????_?????_?????_??????
#MTC0  =      # 0b010000_00100_?????_?????_00000_000000 )

#-------------------------------------------------------------------------
# Parc Instruction Disassembler
#-------------------------------------------------------------------------

inst_to_str = {
    NOP    : "nop",
    ADDIU  : "addiu",
    ORI    : "ori",
    LUI    : "lui",
    ADDU   : "addu",
    LW     : "lw",
    SW     : "sw",
    JAL    : "jal",
    JR     : "jr",
    BNE    : "bne",
}

#op_case = {
#    NOP  [ ParcInst.op ] : 0,
#    ADDIU[ ParcInst.op ] : 1,
#    ORI  [ ParcInst.op ] : 2,
#    LUI  [ ParcInst.op ] : 3,
#    ADDU [ ParcInst.op ] : 4,
#    SW   [ ParcInst.op ] : 4,
#    LW   [ ParcInst.op ] : 5,
#    JAL  [ ParcInst.op ] : 6,
#    BNE  [ ParcInst.op ] : 7,
#  }


#-------------------------------------------------------------------------
# Parc ASM Test Macros
#-------------------------------------------------------------------------
def mk_rtype( op, rs=0, rt=0, rd=0, sa=0, func=0 ):
  inst        = Bits(32)
  inst[OP]    = op
  inst[RS]    = rs
  inst[RT]    = rt
  inst[RD]    = rd
  inst[SHAMT] = sa
  inst[FUNC]  = func
  return inst

# TODO: make this function automatically handle li with imm > 16 bits?
#       this scenario would emit a lui/ori inst pair instead
def mk_itype( op, rs=0, rt=0, imm=0 ):
  inst        = Bits(32)
  inst[OP]    = op
  inst[RS]    = rs
  inst[RT]    = rt
  inst[IMM]   = imm
  return inst

def mk_jtype( op, tgt ):
  inst        = Bits(32)
  inst[OP]    = op
  inst[TGT]   = tgt


