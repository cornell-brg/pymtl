#=========================================================================
# SRAMs
#=========================================================================
# Collection of various SRAM models.

from   pymtl import *
import pmlib
import math

#-------------------------------------------------------------------------
# SRAMBitsComb_rst_1rw
#-------------------------------------------------------------------------
# Single Ported SRAM model with combinational reads and synchronous writes
# and a reset value. Modeled using flip-flops. SRAM model is parameterized
# with parameters for number of entries, number of bits for each entry and
# the default reset value.
#
# The behavior of a combinational SRAM is very similar to that of the
# register file. The read and write operations are as below:
#
# Read Operation
# --------------
#
# For read operations, the address at the input port must be set to the
# address of the location we intend to read and the write enable must set
# low during a given cycle. The data is read out combinationally in the same
# cycle. The read data is undefined if the write enable is set high and we
# model this by setting it to value zero.
#
# Write Operation
# ---------------
#
# For write operations, the address at the input port is set to the address
# of the memory cells we intend to write to along with the write data and
# the write enable is set high during a given cycle. The write operation
# takes place at the end of the cycle.
#
# Note: Real SRAM cells do not model the reset value.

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

    addr = self.addr.value.uint
    if ~self.wen.value:
      self.rdata.value = self.mem[ addr ].value
    else:
      self.rdata.value = 0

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
#
# The behavior of a combinational SRAM is very similar to that of the
# register file. The read and write operations are as below:
#
# Read Operation
# --------------
#
# For read operations, the address at the input port must be set to the
# address of the location we intend to read and the write enable must set
# low during a given cycle. The data is read out combinationally in the same
# cycle. The read data is undefined if the write enable is set high and we
# model this by setting it to value zero.
#
# Write Operation
# ---------------
#
# For write operations, the address at the input port is set to the address
# of the memory cells we intend to write to along with the write data,
# write byte enables and the write enable is set high during a given cycle.
# The write operation takes place at the end of the cycle.
#
# Note: Real SRAM cells do not model the reset value.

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

    addr = self.addr.value.uint
    if ~self.wen.value:
      self.rdata.value = self.mem[ addr ].value
    else:
      self.rdata.value = 0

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
#
# Synchronous SRAMs register the input control signals and the write data
# before begining the read or write operations. This is modeled by input
# registering the control signals and the write data with the acutal SRAM
# memory cells being modeled by the combinational SRAM model.
#
# For more details refer to IBM Application Note on "Understanding Static
# RAM Operation"
#
# Note: Real SRAM cells do not model the reset value.

class SRAMBitsSync_rst_1rw( Model ):

  def __init__( self, num_entries, data_nbits, reset_value = 0 ):

    addr_nbits  = int( math.ceil( math.log( num_entries, 2 ) ) )
    reset_value = reset_value
    num_entries = num_entries
    data_nbits  = data_nbits

    self.wen    = InPort  ( 1 )           # Write enable
    self.addr   = InPort  ( addr_nbits  ) # Address
    self.wdata  = InPort  ( data_nbits  ) # Write data
    self.rdata  = OutPort ( data_nbits  ) # Read  data

    # input register wen, addr, wdata

    self.wen_reg   = pmlib.regs.Reg( 1 )
    connect( self.wen_reg.in_,   self.wen   )

    self.addr_reg  = pmlib.regs.Reg( addr_nbits )
    connect( self.addr_reg.in_,  self.addr  )

    self.wdata_reg = pmlib.regs.Reg( data_nbits )
    connect( self.wdata_reg.in_, self.wdata )

    # instantiate a combinational SRAM

    self.SRAM = m = \
      SRAMBitsComb_rst_1rw( num_entries, data_nbits, reset_value = reset_value )
    connect({
      m.wen    : self.wen_reg.out,
      m.addr   : self.addr_reg.out,
      m.wdata  : self.wdata_reg.out,
      m.rdata  : self.rdata
    })

#-------------------------------------------------------------------------
# SRAMBytesSync_rst_1rw
#-------------------------------------------------------------------------
# Single Ported SRAM model with synchronous reads and synchronous writes
# and a reset value. SRAM model is parameterized with parameters for number
# of entries, number of bytes for each entry and the default reset value.
#
# Synchronous SRAMs register the input control signals and the write data
# before begining the read or write operations. This is modeled by input
# registering the control signals and the write data with the acutal SRAM
# memory cells being modeled by the combinational SRAM model.
#
# For more details refer to IBM Application Note on "Understanding Static
# RAM Operation"
#
# Note: Real SRAM cells do not model the reset value.

class SRAMBytesSync_rst_1rw( Model ):

  def __init__( self, num_entries, num_nbytes, reset_value = 0 ):

    addr_nbits  = int( math.ceil( math.log( num_entries, 2 ) ) )
    reset_value = reset_value
    num_entries = num_entries
    num_nbytes  = num_nbytes
    data_nbits  = num_nbytes*8

    self.wen    = InPort  ( 1 )           # Write enable
    self.wben   = InPort  ( num_nbytes  ) # Write byte enable
    self.addr   = InPort  ( addr_nbits  ) # Address
    self.wdata  = InPort  ( data_nbits  ) # Write data
    self.rdata  = OutPort ( data_nbits  ) # Read  data

    # input register wen, wben, addr, wdata

    self.wen_reg   = pmlib.regs.Reg( 1 )
    connect( self.wen_reg.in_,   self.wen   )

    self.wben_reg  = pmlib.regs.Reg( num_nbytes )
    connect( self.wben_reg.in_,  self.wben  )

    self.addr_reg  = pmlib.regs.Reg( addr_nbits )
    connect( self.addr_reg.in_,  self.addr  )

    self.wdata_reg = pmlib.regs.Reg( data_nbits )
    connect( self.wdata_reg.in_, self.wdata )

    # instantiate a combinational SRAM

    self.SRAM = m = \
      SRAMBytesComb_rst_1rw( num_entries, num_nbytes, reset_value = reset_value )
    connect({
      m.wen    : self.wen_reg.out,
      m.wben   : self.wben_reg.out,
      m.addr   : self.addr_reg.out,
      m.wdata  : self.wdata_reg.out,
      m.rdata  : self.rdata
    })
