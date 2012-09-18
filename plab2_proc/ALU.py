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
    else:
      raise Exception("Unimplemented ALU operation!")

  def line_trace( self ):
    return "{} ({}) {} = {}".format(self.in0.value,
                                    self.sel.value,
                                    self.in1.value,
                                    self.out.value)
