#=========================================================================
# ParcV1 ALU
#=========================================================================

from pymtl import *

#-------------------------------------------------------------------------
# Function Constants
#-------------------------------------------------------------------------

ADD = 0
OR  = 1

#-------------------------------------------------------------------------
# ALU
#-------------------------------------------------------------------------
class ALU( Model ):

  def __init__( self, nbits ):

    self.in0 = InPort(  nbits )
    self.in1 = InPort(  nbits )
    self.sel = InPort(   1 )
    self.out = OutPort( nbits )

  @combinational
  def comb_logic( self ):

    if   self.sel.value == ADD:
      self.out.value = self.in0.value + self.in1.value
    elif self.sel.value == OR:
      self.out.value = self.in0.value | self.in1.value
