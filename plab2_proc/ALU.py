#=========================================================================
# ParcV1 ALU
#=========================================================================

from pymtl import *

#-------------------------------------------------------------------------
# Function Constants
#-------------------------------------------------------------------------

ADD  =  0
SUB  =  1
OR   =  2
SLL  =  3
SLT  =  4
SLTU =  5
AND  =  6
XOR  =  7
NOR  =  8
SRL  =  9
SRA  = 10
AND  = 11
NOR  = 12

#-------------------------------------------------------------------------
# ALU
#-------------------------------------------------------------------------
class ALU( Model ):

  def __init__( self, nbits ):

    self.in0 = InPort(  nbits )
    self.in1 = InPort(  nbits )
    self.sel = InPort(      4 )
    self.out = OutPort( nbits )

  @combinational
  def comb_logic( self ):

    if   self.sel.value == ADD:
      self.out.value = self.in0.value + self.in1.value
    elif self.sel.value == SUB:
      self.out.value = self.in0.value - self.in1.value
    elif self.sel.value == OR:
      self.out.value = self.in0.value | self.in1.value
    elif self.sel.value == SLL:
      self.out.value = self.in1.value << self.in0.value
    elif self.sel.value == AND:
      self.out.value = self.in0.value & self.in1.value
    elif self.sel.value == XOR:
      self.out.value = self.in0.value ^ self.in1.value
    elif self.sel.value == SLT:
      sign = self.in0[31].value ^ self.in1[31].value
      if sign == 1:
        if self.in0[31].value == 0:
          self.out.value = 0
        else:
          self.out.value = 1
      else:
        diff = self.in0.value - self.in1.value
        if diff[31] == 0:
          self.out.value = 0
        else:
          self.out.value = 1
    elif self.sel.value == SLTU:
      sign = self.in0[31].value ^ self.in1[31].value
      if sign == 1:
        if self.in0[31].value == 1:
          self.out.value = 0
        else:
          self.out.value = 1
      else:
        diff = self.in0.value - self.in1.value
        if diff[31] == 0:
          self.out.value = 0
        else:
          self.out.value = 1
    elif self.sel.value == SRL:
      self.out.value = self.in1.value >> self.in0[0:5].value
    elif self.sel.value == SRA:
      if self.in1[31].value:
        mask       = Bits( 32 )
        mask.uint  = 0xffffffff
        mask_shift = 32 - self.in0[0:5].value.uint
        if self.in0[0:5].value == 0:
          self.out.value = self.in1.value
        else:
          self.out.value = \
          ( self.in1.value >> self.in0[0:5].value ) | ( mask << mask_shift )
      else:
        self.out.value = self.in1.value >> self.in0[0:5].value
    elif self.sel.value == NOR:
      self.out.value = ~( self.in0.value | self.in1.value )
    else:
      raise Exception("Unimplemented ALU operation!")

  def line_trace( self ):
    return "{} ({}) {} = {}".format(self.in0.value,
                                    self.sel.value,
                                    self.in1.value,
                                    self.out.value)
