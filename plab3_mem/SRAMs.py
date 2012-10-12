#=========================================================================
# SRAMs
#=========================================================================
# TODO: Needs translation support for port lists and for loop constructs in
# combinational and posedge blocks.

from pymtl import *

import math

#-------------------------------------------------------------------------
# SRAM1r1w
#-------------------------------------------------------------------------
# This is a RAM model with synchronous reads and writes.
# SRAM with 1 read and 1 write

class SRAM1r1w( Model ):

  def __init__( self, mem_nbits, data_nbits ):

    addr_nbits      = int( math.ceil( math.log( mem_nbits, 2 ) ) )
    self.num_bytes  = ( data_nbits + 7 ) / 8
    self.mem_nbits  = mem_nbits
    self.data_nbits = data_nbits

    self.en         = InPort  ( 1 )               # RAM enable
    self.wen        = InPort  ( 1 )               # Write enable
    self.byte_en    = InPort  ( self.num_bytes )  # Byte enable
    self.addr       = InPort  ( addr_nbits   )    # Access address
    self.write_data = InPort  ( data_nbits   )    # Write data
    self.read_data  = OutPort ( data_nbits   )    # Read data

    # Memory array

    self.mem        = [ Wire( data_nbits ) for x in xrange( mem_nbits ) ]

  @posedge_clk
  def seq_logic( self ):

    addr  = self.addr.value.uint
    wdata = Bits( self.data_nbits )

    if self.en.value:
      self.read_data.next = self.mem[ addr ].value

      if self.wen.value:
        for i in xrange( self.data_nbits ):
          if self.byte_en[i/8].value:
            wdata[ i ] = \
              self.write_data[ i ].value.uint
          else:
            wdata[ i ] = \
              self.mem[ addr ][ i ].value

        self.mem[ addr ].next = wdata
