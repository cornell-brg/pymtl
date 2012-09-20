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
    # TODO: needs more checks?
    elif self.in_[ isa.OP ].value == 0b001111:     self.out.value = isa.LUI
    elif self.in_[ isa.OP ].value == 0b100011:     self.out.value = isa.LW
    elif self.in_[ isa.OP ].value == 0b101011:     self.out.value = isa.SW
    elif self.in_[ isa.OP ].value == 0b000011:     self.out.value = isa.JAL
    elif self.in_[ isa.OP ].value == 0b000101:     self.out.value = isa.BNE
    # TODO: needs more checks?
    elif self.in_[ isa.OP ].value == 0b010000:     self.out.value = isa.MTC0
    elif self.in_[ isa.OP ].value == 0b000000:
      # TODO Needs more checks?
      if   self.in_[ isa.FUNC ].value == 0b100001: self.out.value = isa.ADDU
      elif self.in_[ isa.FUNC ].value == 0b001000: self.out.value = isa.JR
      else: raise DecodeException("Unknown opcode encountered!")
    else: raise DecodeException("Unknown opcode encountered!")

#-------------------------------------------------------------------------
# Decode Exception
#-------------------------------------------------------------------------
class DecodeException(Exception):
  pass
