#=========================================================================
# Parc Instruction Type Decoder
#=========================================================================

from pymtl import *

import ParcISA as isa

#-------------------------------------------------------------------------
# Parc Instruction Type Decoder
#-------------------------------------------------------------------------
class DecodeInstType( Model ):

  def __init__( self ):

    self.in_      = InPort( 32 )
    self.out      = OutPort( 8 )

  @combinational
  def comb_logic( self ):
    if   self.in_.value           == 0:            self.out.value = isa.NOP
    elif self.in_[ isa.OP ].value == 0b001001:     self.out.value = isa.ADDIU
    elif self.in_[ isa.OP ].value == 0b001101:     self.out.value = isa.ORI
    elif self.in_[ isa.OP ].value == 0b001111:     self.out.value = isa.LUI
    elif self.in_[ isa.OP ].value == 0b100011:     self.out.value = isa.LW
    elif self.in_[ isa.OP ].value == 0b101011:     self.out.value = isa.SW
    elif self.in_[ isa.OP ].value == 0b000011:     self.out.value = isa.JAL
    elif self.in_[ isa.OP ].value == 0b000101:     self.out.value = isa.BNE
    elif self.in_[ isa.OP ].value == 0b010000:
      if   self.in_[ isa.RS].value  == 0b00100:    self.out.value = isa.MTC0
      elif self.in_[ isa.RS].value  == 0b00000:    self.out.value = isa.MFC0
      else: raise DecodeException("Unknown opcode encountered!")
    elif self.in_[ isa.OP ].value == 0b000000:
      if   self.in_[ isa.FUNC ].value == 0b100001: self.out.value = isa.ADDU
      elif self.in_[ isa.FUNC ].value == 0b001000: self.out.value = isa.JR
      elif self.in_[ isa.FUNC ].value == 0b000000: self.out.value = isa.SLL
      elif self.in_[ isa.FUNC ].value == 0b000010: self.out.value = isa.SRL
      elif self.in_[ isa.FUNC ].value == 0b000011: self.out.value = isa.SRA
      elif self.in_[ isa.FUNC ].value == 0b000100: self.out.value = isa.SLLV
      elif self.in_[ isa.FUNC ].value == 0b000110: self.out.value = isa.SRLV
      elif self.in_[ isa.FUNC ].value == 0b000111: self.out.value = isa.SRAV
      elif self.in_[ isa.FUNC ].value == 0b100011: self.out.value = isa.SUBU
      elif self.in_[ isa.FUNC ].value == 0b100100: self.out.value = isa.AND
      elif self.in_[ isa.FUNC ].value == 0b100101: self.out.value = isa.OR
      elif self.in_[ isa.FUNC ].value == 0b100110: self.out.value = isa.XOR
      elif self.in_[ isa.FUNC ].value == 0b100111: self.out.value = isa.NOR
      elif self.in_[ isa.FUNC ].value == 0b101010: self.out.value = isa.SLT
      elif self.in_[ isa.FUNC ].value == 0b101011: self.out.value = isa.SLTU
      elif self.in_[ isa.FUNC ].value == 0b001001: self.out.value = isa.JALR
      else: raise DecodeException("Unknown opcode encountered!")
    elif self.in_[ isa.OP ].value == 0b001100:     self.out.value = isa.ANDI
    elif self.in_[ isa.OP ].value == 0b001110:     self.out.value = isa.XORI
    elif self.in_[ isa.OP ].value == 0b001010:     self.out.value = isa.SLTI
    elif self.in_[ isa.OP ].value == 0b001011:     self.out.value = isa.SLTIU
    elif self.in_[ isa.OP ].value == 0b011100:     self.out.value = isa.MUL
    elif self.in_[ isa.OP ].value == 0b100111:
      if   self.in_[ isa.FUNC ].value == 0b000101: self.out.value = isa.DIV
      elif self.in_[ isa.FUNC ].value == 0b000111: self.out.value = isa.DIVU
      elif self.in_[ isa.FUNC ].value == 0b000110: self.out.value = isa.REM
      elif self.in_[ isa.FUNC ].value == 0b001000: self.out.value = isa.REMU
      else: raise DecodeException("Unknown opcode encountered!")
    elif self.in_[ isa.OP ].value == 0b100001:     self.out.value = isa.LH
    elif self.in_[ isa.OP ].value == 0b100101:     self.out.value = isa.LHU
    elif self.in_[ isa.OP ].value == 0b100000:     self.out.value = isa.LB
    elif self.in_[ isa.OP ].value == 0b100100:     self.out.value = isa.LBU
    elif self.in_[ isa.OP ].value == 0b101001:     self.out.value = isa.SH
    elif self.in_[ isa.OP ].value == 0b101000:     self.out.value = isa.SB
    elif self.in_[ isa.OP ].value == 0b000010:     self.out.value = isa.J
    elif self.in_[ isa.OP ].value == 0b000011:     self.out.value = isa.JAL
    elif self.in_[ isa.OP ].value == 0b000100:     self.out.value = isa.BEQ
    elif self.in_[ isa.OP ].value == 0b000110:     self.out.value = isa.BLEZ
    elif self.in_[ isa.OP ].value == 0b000111:     self.out.value = isa.BGTZ
    elif self.in_[ isa.OP ].value == 0b000001:
      if   self.in_[isa.RT].value == 0b00000:      self.out.value = isa.BLTZ
      elif self.in_[isa.RT].value == 0b00001:      self.out.value = isa.BGEZ
      else: raise DecodeException("Unknown opcode encountered!")
    else: raise DecodeException("Unknown opcode encountered!")

#-------------------------------------------------------------------------
# Decode Exception
#-------------------------------------------------------------------------
class DecodeException(Exception):
  pass
