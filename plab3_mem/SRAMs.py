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

  def __init__( self, mem_sz = 32, data_sz = 32 ):

    addr_sz         = int( math.ceil( math.log( mem_sz, 2 ) ) )
    self.num_bytes  = ( data_sz + 7 ) / 8
    self.mem_sz     = mem_sz
    self.data_sz    = data_sz

    self.en         = InPort  ( 1 )               # RAM enable
    self.wen        = InPort  ( 1 )               # Write enable
    self.byte_en    = InPort  ( self.num_bytes )  # Byte enable
    self.addr       = InPort  ( addr_sz   )       # Access address
    self.write_data = InPort  ( data_sz   )       # Write data
    self.read_data  = OutPort ( data_sz   )       # Read data

    # Memory array

    self.mem        = [ Wire( data_sz ) for x in xrange( mem_sz ) ]

  @posedge_clk
  def seq_logic( self ):

    addr  = self.addr.value.uint
    wdata = Bits( self.data_sz )

    if self.en.value:
      self.read_data.next = self.mem[0].value

      if self.wen.value:
        for i in xrange( self.num_bytes ):
          if self.byte_en[i].value:
            wdata[ i*8 : i*8+8 ] = \
              self.write_data[ i*8 : i*8+8 ].value.uint
          else:
            wdata[ i*8 : i*8+8 ] = \
              self.mem[ addr ][ i*8 : i*8+8 ].value

        self.mem[ addr ].next = wdata
