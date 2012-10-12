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

  def __init__( self, num_entries = 32, data_nbits = 32, reset_value = 0 ):

    addr_nbits          = int( math.ceil( math.log( num_entries, 2 ) ) )
    self.reset_value = reset_value
    self.num_entries = num_entries
    self.data_nbits  = data_nbits

    self.raddr       = InPort  ( addr_nbits   )   # Read  address
    self.rdata       = OutPort ( data_nbits   )   # Read  data
    self.wen         = InPort  ( 1 )              # Write enable
    self.waddr       = InPort  ( addr_nbits   )   # Write address
    self.wdata       = InPort  ( data_nbits   )   # Write data

    # Memory array

    self.mem         = [ Wire( data_nbits ) for x in xrange( num_entries ) ]

  @combinational
  def comb_logic( self ):

    raddr = self.raddr.value.uint

    self.rdata.value = self.mem[ raddr ].value

  @posedge_clk
  def seq_logic( self ):

    waddr = self.waddr.value.uint

    if   self.reset.value:
      for i in xrange( self.num_entries ):
        self.mem[ i ].next = self.reset_value
    elif self.wen.value:
      for i in xrange( self.num_entries ):
        if i == waddr:
          self.mem[ waddr ].next = self.wdata.value
