#=========================================================================
# ParcV1 Instruction Decoder
#=========================================================================

from pymtl import *

#-------------------------------------------------------------------------
# Parc Instruction Fields
#-------------------------------------------------------------------------

op    = slice( 26, 32 )
rs    = slice( 21, 26 )
rt    = slice( 16, 21 )
rd    = slice( 11, 16 )
shamt = slice(  6, 11 )
func  = slice(  0,  6 )
imm   = slice(  0, 16 )
tgt   = slice(  0, 26 )

#-------------------------------------------------------------------------
# ParcV1 Instruction Definitions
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

#=========================================================================
# ParcV1 Instruction Decoder
#=========================================================================
class InstDecoder( Model ):

  def __init__( self ):

    self.bits     = InPort( 32 )
    self.itype    = OutPort( 8 )
    self.rd_addr0 = OutPort( 5 )
    self.rd_addr1 = OutPort( 5 )
    self.wr_en    = OutPort( 1 )
    self.wr_addr  = OutPort( 5 )
    self.alu_sel  = OutPort( 1 )

  @combinational
  def comb_logic( self ):
    if   self.bits.value       == 0:            self.itype.value = NOP
    elif self.bits[ op ].value == 0b001001:     self.itype.value = ADDIU
    elif self.bits[ op ].value == 0b001101:     self.itype.value = ORI
    # TODO: needs more checks?
    elif self.bits[ op ].value == 0b001111:     self.itype.value = LUI
    elif self.bits[ op ].value == 0b100011:     self.itype.value = LW
    elif self.bits[ op ].value == 0b101011:     self.itype.value = SW
    elif self.bits[ op ].value == 0b000011:     self.itype.value = JAL
    elif self.bits[ op ].value == 0b000101:     self.itype.value = BNE
    elif self.bits[ op ].value == 0b000000:
      # TODO Needs more checks?
      if   self.bits[ func ].value == 0b100001: self.itype.value = ADDU
      elif self.bits[ func ].value == 0b001000: self.itype.value = JR
      else: raise DecodeException("Unknown opcode encountered!")
    else: raise DecodeException("Unknown opcode encountered!")

  # TODO: this should work!
  #@combinational
  #def comb_logic( self ):
    if   self.itype.value == NOP:
      self.alu_sel.value  = 0
      self.rd_addr0.value = 0
      self.rd_addr1.value = 0
      self.wr_en.value    = 0
      self.wr_addr.value  = 0
    elif self.itype.value == ADDU:
      self.alu_sel.value  = 0
      self.rd_addr0.value = self.bits[ rs ].value
      self.rd_addr1.value = self.bits[ rt ].value
      self.wr_en.value    = 1
      self.wr_addr.value  = self.bits[ rd ].value
    elif self.itype.value == ADDIU:
      self.alu_sel.value  = 0
      self.rd_addr0.value = self.bits[ rs ].value
      self.rd_addr1.value = 0
      self.wr_en.value    = 1
      self.wr_addr.value  = self.bits[ rt ].value
    elif self.itype.value == ORI:
      self.alu_sel.value  = 1
      self.rd_addr0.value = self.bits[ rs ].value
      self.rd_addr1.value = 0
      self.wr_en.value    = 1
      self.wr_addr.value  = self.bits[ rt ].value
    #elif self.itype.value == LUI
    #elif self.itype.value == LW
    #elif self.itype.value == SW
    #elif self.itype.value == JAL
    #elif self.itype.value == JR
    #elif self.itype.value == BNE


class DecodeException(Exception):
  pass
