#=========================================================================
# RAMs
#=========================================================================
# TODO: Needs translation support for port lists and for loop constructs in
# combinational and posedge blocks.

from pymtl import *

import math

#-------------------------------------------------------------------------
# RAM_rst_1r1w
#-------------------------------------------------------------------------
# This is a RAM model with combinational reads and synchronous writes.
# RAM with 1 read and 1 write and reset port. Modeled using flip-flops.

class RAM_rst_1r1w( Model ):

  def __init__( self, nentries = 32, data_sz = 32, reset_value = 0 ):

    addr_sz          = int( math.ceil( math.log( nentries, 2 ) ) )
    self.reset_value = reset_value
    self.nentries    = nentries
    self.data_sz     = data_sz

    self.raddr       = InPort  ( addr_sz   )   # Read  address
    self.rdata       = OutPort ( data_sz   )   # Read  data
    self.wen         = InPort  ( 1 )           # Write enable
    self.waddr       = InPort  ( addr_sz   )   # Write address
    self.wdata       = InPort  ( data_sz   )   # Write data

    # Memory array

    self.mem         = [ Wire( data_sz ) for x in xrange( nentries ) ]

  @combinational
  def comb_logic( self ):

    raddr = self.raddr.value.uint

    self.rdata.value = self.mem[ raddr ].value

  @posedge_clk
  def seq_logic( self ):

    waddr = self.waddr.value.uint

    if   self.reset.value:
      for i in xrange( self.nentries ):
        self.mem[ i ].next = self.reset_value
    elif self.wen.value:
      for i in xrange( self.nentries ):
        if i == waddr:
          self.mem[ waddr ].next = self.wdata.value
