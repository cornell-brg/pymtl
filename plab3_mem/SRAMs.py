#=========================================================================
# SRAMs
#=========================================================================
# Collection of various SRAM models.

from   pymtl import *
import math

#-------------------------------------------------------------------------
# SRAMBitsComb_rst_1rw
#-------------------------------------------------------------------------
# Single Ported SRAM model with combinational reads and synchronous writes
# and a reset value. Modeled using flip-flops. SRAM model is parameterized
# with parameters for number of entries, number of bits for each entry and
# the default reset value.

class SRAMBitsComb_rst_1rw( Model ):

  def __init__( self, num_entries, data_nbits, reset_value = 0 ):

    addr_nbits       = int( math.ceil( math.log( num_entries, 2 ) ) )
    self.reset_value = reset_value
    self.num_entries = num_entries
    self.data_nbits  = data_nbits

    self.wen         = InPort  ( 1 )              # Write enable
    self.addr        = InPort  ( addr_nbits   )   # Address
    self.wdata       = InPort  ( data_nbits   )   # Write data
    self.rdata       = OutPort ( data_nbits   )   # Read  data

    # Memory array

    self.mem         = [ Wire( data_nbits ) for x in xrange( num_entries ) ]

  @combinational
  def comb_logic( self ):

    if ~self.wen.value:
      addr             = self.addr.value.uint
      self.rdata.value = self.mem[ addr ].value

  @posedge_clk
  def seq_logic( self ):

    addr = self.addr.value.uint
    if   self.reset.value:
      for i in xrange( self.num_entries ):
        self.mem[ i ].next = self.reset_value
    elif self.wen.value:
      self.mem[ addr ].next = self.wdata.value

#-------------------------------------------------------------------------
# SRAMBytesComb_rst_1rw
#-------------------------------------------------------------------------
# Single Ported SRAM model with combinational reads and synchronous writes
# and a reset value. Modeled using flip-flops. SRAM model is parameterized
# with parameters for number of entries, number of bytes for each entry
# and the default reset value.

class SRAMBytesComb_rst_1rw( Model ):

  def __init__( self, num_entries, num_nbytes, reset_value = 0 ):

    addr_nbits       = int( math.ceil( math.log( num_entries, 2 ) ) )
    self.reset_value = reset_value
    self.num_entries = num_entries
    self.num_nbytes  = num_nbytes
    self.data_nbits  = num_nbytes*8

    self.wen         = InPort  ( 1 )                # Write enable
    self.wben        = InPort  ( self.num_nbytes  ) # Write byte enable
    self.addr        = InPort  ( addr_nbits       ) # Address
    self.wdata       = InPort  ( self.data_nbits  ) # Write data
    self.rdata       = OutPort ( self.data_nbits  ) # Read  data

    # Memory array

    self.mem        = [ Wire( self.data_nbits ) for x in xrange( num_entries ) ]

  @combinational
  def comb_logic( self ):

    if ~self.wen.value:
      addr             = self.addr.value.uint
      self.rdata.value = self.mem[ addr ].value

  @posedge_clk
  def seq_logic( self ):

    addr  = self.addr.value.uint
    wdata = Bits( self.data_nbits )
    if  self.reset.value:
      for i in xrange( self.num_entries ):
        self.mem[i].next = self.reset_value
    elif self.wen.value:
      for i in xrange( self.num_nbytes ):
        if self.wben[i].value:
          wdata[ i*8 : (i*8 + 8) ] = \
            self.wdata[ i*8 : (i*8 + 8) ].value.uint
        else:
          wdata[ i*8 : (i*8 + 8) ] = \
            self.mem[ addr ][ i*8 : (i*8 + 8) ].value
      self.mem[ addr ].next = wdata

#-------------------------------------------------------------------------
# SRAMBitsSync_rst_1rw
#-------------------------------------------------------------------------
# Single Ported SRAM model with synchronous reads and synchronous writes
# and a reset value. SRAM model is parameterized with parameters for number
# of entries, number of bits for each entry and the default reset value.

class SRAMBitsSync_rst_1rw( Model ):

  def __init__( self, num_entries, data_nbits, reset_value = 0 ):

    addr_nbits       = int( math.ceil( math.log( num_entries, 2 ) ) )
    self.reset_value = reset_value
    self.num_entries = num_entries
    self.data_nbits  = data_nbits

    self.wen         = InPort  ( 1 )                # Write enable
    self.addr        = InPort  ( addr_nbits       ) # Address
    self.wdata       = InPort  ( self.data_nbits  ) # Write data
    self.rdata       = OutPort ( self.data_nbits  ) # Read  data

    # Memory array

    self.mem        = [ Wire( self.data_nbits ) for x in xrange( num_entries ) ]

  @posedge_clk
  def seq_logic( self ):

    addr  = self.addr.value.uint
    if   self.reset.value:
      for i in xrange( self.num_entries ):
        self.mem[i].next    = self.reset_value
    elif ~self.wen.value:
      self.rdata.next       = self.mem[ addr ].value
    elif self.wen.value:
      self.mem[ addr ].next = self.wdata.value

#-------------------------------------------------------------------------
# SRAMBytesSync_rst_1rw
#-------------------------------------------------------------------------
# Single Ported SRAM model with synchronous reads and synchronous writes
# and a reset value. SRAM model is parameterized with parameters for number
# of entries, number of bytes for each entry and the default reset value.

class SRAMBytesSync_rst_1rw( Model ):

  def __init__( self, num_entries, num_nbytes, reset_value = 0 ):

    addr_nbits       = int( math.ceil( math.log( num_entries, 2 ) ) )
    self.reset_value = reset_value
    self.num_entries = num_entries
    self.num_nbytes  = num_nbytes
    self.data_nbits  = num_nbytes*8

    self.wen         = InPort  ( 1 )                # Write enable
    self.wben        = InPort  ( self.num_nbytes  ) # Write byte enable
    self.addr        = InPort  ( addr_nbits       ) # Address
    self.wdata       = InPort  ( self.data_nbits  ) # Write data
    self.rdata       = OutPort ( self.data_nbits  ) # Read  data

    # Memory array

    self.mem        = [ Wire( self.data_nbits ) for x in xrange( num_entries ) ]

  @posedge_clk
  def seq_logic( self ):

    addr  = self.addr.value.uint
    wdata = Bits( self.data_nbits )
    if   self.reset.value:
      for i in xrange( self.num_entries ):
        self.mem[i].next = self.reset_value
    elif ~self.wen.value:
      self.rdata.next    = self.mem[ addr ].value
    elif self.wen.value:
      for i in xrange( self.num_nbytes ):
        if self.wben[i].value:
          wdata[ i*8 : (i*8 + 8) ] = \
            self.wdata[ i*8 : (i*8 + 8) ].value.uint
        else:
          wdata[ i*8 : (i*8 + 8) ] = \
            self.mem[ addr ][ i*8 : (i*8 + 8) ].value
      self.mem[ addr ].next = wdata
