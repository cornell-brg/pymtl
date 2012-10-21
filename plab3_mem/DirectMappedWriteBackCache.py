#=========================================================================
# DirectedMappedWriteBackCacheSync
#=========================================================================
# DirectMappedWriteBackCache using combinational reads and synchronous
# writes for the Tag and Data Arrays. Control unit implements a mixed Moore
# and Mealy style FSM.

from   pymtl import *
import pmlib
import math
from   SRAMs import SRAMBitsSync_rst_1rw
from   SRAMs import SRAMBytesSync_rst_1rw

#-------------------------------------------------------------------------
# DirectMappedWriteBackCacheCtrl
#-------------------------------------------------------------------------

class DirectMappedWriteBackCacheCtrl (Model):

#--- gen-harness : begin cut ---------------------------------------------
  def __init__( self, num_lines ):

    # size cache line index in bits

    idx_nbits   = int( math.ceil( math.log( num_lines, 2 ) ) )

    #---------------------------------------------------------------------
    # Interface Ports
    #---------------------------------------------------------------------

    self.cachereq_val  = InPort  ( 1 )
    self.cachereq_rdy  = OutPort ( 1 )

    self.cacheresp_val = OutPort ( 1 )
    self.cacheresp_rdy = InPort  ( 1 )

    self.memreq_val    = OutPort ( 1 )
    self.memreq_rdy    = InPort  ( 1 )

    self.memresp_val   = InPort  ( 1 )
    self.memresp_rdy   = OutPort ( 1 )

    self.num_cycles    = OutPort ( 32 )
    self.num_requests  = OutPort ( 32 )
    self.num_misses    = OutPort ( 32 )

    #---------------------------------------------------------------------
    # Control Signals (ctrl -> dpath)
    #---------------------------------------------------------------------

    self.cachereq_en     = OutPort ( 1 )
    self.memreq_type     = OutPort ( 1 )
    self.tag_array_wen   = OutPort ( 1 )
    self.data_array_wen  = OutPort ( 1 )
    self.is_refill       = OutPort ( 1 )
    self.is_search       = OutPort ( 1 )

    #---------------------------------------------------------------------
    # Status Signals (ctrl <- dpath)
    #---------------------------------------------------------------------

    self.valid_idx       = InPort ( idx_nbits )
    self.dirty_idx       = InPort ( idx_nbits )
    self.cachereq_type   = InPort ( 1 )
    self.tag_match       = InPort ( 1 )

    #---------------------------------------------------------------------
    # Control Unit
    #---------------------------------------------------------------------

    # Valid Bits SRAM

    self.valid_bits = m = SRAMBitsSync_rst_1rw( num_lines, 1 )
    connect( self.valid_bits.addr, self.valid_idx )

    # Dirty Bits SRAM

    self.dirty_bits = m = SRAMBitsSync_rst_1rw( num_lines, 1 )
    connect( self.dirty_bits.addr, self.dirty_idx )

    # State Element

    self.ST_NBITS       = 3

    self.ST_IDLE        = 0
    self.ST_TAG_CHECK   = 1
    self.ST_DATA_ACCESS = 2
    self.ST_WAIT        = 3
    self.ST_REFILL_REQ  = 4
    self.ST_REFILL_WAIT = 5
    self.ST_EVICT_REQ   = 6
    self.ST_EVICT_WAIT  = 7

    self.state = pmlib.regs.RegRst( self.ST_NBITS,
                                    reset_value = self.ST_IDLE )

  #-----------------------------------------------------------------------
  # State transitions
  #-----------------------------------------------------------------------

  @combinational
  def state_transitions( self ):

    current_state = self.state.out.value
    next_state    = self.state.out.value

    # Transitions out of IDLE

    if ( self.state.out.value == self.ST_IDLE ):
      if ( self.cachereq_val.value ):
        next_state = self.ST_TAG_CHECK

    # Transitions out of TAG CHECK

    match = self.valid_bits.rdata.value & self.tag_match.value
    dirty = self.dirty_bits.rdata.value

    if ( self.state.out.value == self.ST_TAG_CHECK ):
      if   match:
        next_state = self.ST_DATA_ACCESS
      elif (  ~dirty & ~match ):
        next_state = self.ST_REFILL_REQ
      elif (  dirty  & ~match ):
        next_state = self.ST_EVICT_REQ

    # Transitions out of DATA ACCESS

    if ( self.state.out.value == self.ST_DATA_ACCESS ):
      next_state = self.ST_WAIT

    # Transitions out of WAIT

    if ( self.state.out.value == self.ST_WAIT ):
      if ( self.cacheresp_rdy.value ):
        next_state = self.ST_IDLE

    # Transitions out of REFILL REQUEST

    if ( self.state.out.value == self.ST_REFILL_REQ ):
      if ( self.memreq_rdy.value ):
        next_state = self.ST_REFILL_WAIT

    # Transitions out of REFILL WAIT

    if ( self.state.out.value == self.ST_REFILL_WAIT ):
      if ( self.memresp_val.value ):
        next_state = self.ST_DATA_ACCESS

    # Transitions out of EVICT REQUEST

    if ( self.state.out.value == self.ST_EVICT_REQ ):
      if ( self.memreq_rdy.value ):
        next_state = self.ST_EVICT_WAIT

    # Transitions out of EVICT WAIT

    if ( self.state.out.value == self.ST_EVICT_WAIT ):
      if ( self.memresp_val.value ):
        next_state = self.ST_REFILL_REQ

    self.state.in_.value = next_state

  #-----------------------------------------------------------------------
  # State outputs
  #-----------------------------------------------------------------------

  # Control Output Table Helper Function

  def c( self, cachereq_rdy, cachereq_en, cacheresp_val, memreq_val,
         memreq_type, memresp_rdy, valid_wen, dirty_wen ):

    cs = Bits( 8 )

    cs[ 0 ] = cachereq_rdy
    cs[ 1 ] = cachereq_en
    cs[ 2 ] = cacheresp_val
    cs[ 3 ] = memreq_val
    cs[ 4 ] = memreq_type
    cs[ 5 ] = memresp_rdy
    cs[ 6 ] = valid_wen
    cs[ 7 ] = dirty_wen

    return cs

  # State Ouputs

  @combinational
  def state_outputs( self ):

    st = self.state.out.value # Helper Signal
    c  = self.c               # Helper Function

    # Short Names for Signals

    I  = self.ST_IDLE
    TC = self.ST_TAG_CHECK
    DA = self.ST_DATA_ACCESS
    W  = self.ST_WAIT
    RR = self.ST_REFILL_REQ
    RW = self.ST_REFILL_WAIT
    ER = self.ST_EVICT_REQ
    EW = self.ST_EVICT_WAIT

    # Local Constants

    n = 0
    y = 1

    r = 0
    w = 1

    # Write request enable helper signal

    w_h = self.cachereq_type.value

    #                   creq creq cresp mreq mreq mresp valid dirty
    #                   val  en   val   val  type rdy   wen   wen
    if   st == I :cs=c( y,   y,   n,    n,   n,   n,    n,    n    )
    elif st == TC:cs=c( n,   n,   n,    n,   n,   n,    n,    n    )
    elif st == DA:cs=c( n,   n,   n,    n,   n,   n,    n,    w_h  )
    elif st == W :cs=c( n,   n,   y,    n,   n,   n,    n,    n    )
    elif st == RR:cs=c( n,   n,   n,    y,   r,   n,    n,    n    )
    elif st == RW:cs=c( n,   n,   n,    n,   n,   y,    y,    y    )
    elif st == ER:cs=c( n,   n,   n,    y,   w,   n,    n,    n    )
    elif st == EW:cs=c( n,   n,   n,    n,   n,   y,    n,    n    )

    # Moore Output Signals

    self.cachereq_rdy.value   = cs[ 0 ]
    self.cachereq_en.value    = cs[ 1 ]
    self.cacheresp_val.value  = cs[ 2 ]
    self.memreq_val.value     = cs[ 3 ]
    self.memreq_type.value    = cs[ 4 ]
    self.memresp_rdy.value    = cs[ 5 ]
    self.valid_bits.wen.value = cs[ 6 ]
    self.dirty_bits.wen.value = cs[ 7 ]

    # Mealy Output Signals

    match = self.valid_bits.rdata.value.uint & self.tag_match.value.uint

    #if ( ( self.state.out.value == self.ST_TAG_CHECK )
    #    & match ):
    #  self.tag_array_wen.value  = w_h
    #  self.data_array_wen.value = w_h
    #elif ( ( self.state.out.value == self.ST_DATA_ACCESS )
    #    & ~match ):
    if ( self.state.out.value == self.ST_DATA_ACCESS ):
      self.tag_array_wen.value  = w_h
      self.data_array_wen.value = w_h
    elif (  ( self.state.out.value == self.ST_REFILL_WAIT )
          & self.memresp_val.value.uint ):
      self.tag_array_wen.value  = y
      self.data_array_wen.value = y
    else:
      self.tag_array_wen.value  = n
      self.data_array_wen.value = n

    # valid wdata calculations

    self.valid_bits.wdata.value =  \
      ( self.state.out.value == self.ST_REFILL_WAIT )

    # dirty wdata calculations

    if   self.state.out.value == self.ST_DATA_ACCESS:
      self.dirty_bits.wdata.value = self.cachereq_type.value
    elif self.state.out.value == self.ST_REFILL_WAIT:
      self.dirty_bits.wdata.value = 0

    # is_refill calculation

    self.is_refill.value = ( self.state.out.value == self.ST_REFILL_WAIT )

    # is_search calculation

    self.is_search.value = ( self.state.out.value == self.ST_IDLE )

  # Simulation Stats

  @posedge_clk
  def stats( self ):
    if self.reset.value:
      self.num_cycles.next   = 0
      self.num_requests.next = 0
      self.num_misses.next   = 0
    else:
      if self.state.out.value != self.ST_IDLE:
        self.num_cycles.next = self.num_cycles.value + 1
      if self.state.out.value == self.ST_DATA_ACCESS:
        self.num_requests.next = self.num_requests.value + 1
      if ( ( self.state.out.value == self.ST_REFILL_WAIT ) &
           self.memresp_val.value.uint ):
        self.num_misses.next = self.num_misses.value + 1
#--- gen-harness : end cut ---------------------------------------------

#-------------------------------------------------------------------------
# DirectMappedWriteBackCacheDpath
#-------------------------------------------------------------------------

#--- gen-harness : begin cut ---------------------------------------------
# DataArrayWriteBlock

class DataArrayWriteBlock(Model):

  def __init__( self, off_nbits, msg_nbits, line_nbytes, data_nbytes ):

    self.line_nbytes = line_nbytes
    self.data_nbytes = data_nbytes
    self.line_nbits  = line_nbytes * 8
    self.data_nbits  = data_nbytes * 8
    self.data_bits_sz = int( math.ceil( math.log( self.data_nbits/8, 2 ) ) )

    self.is_refill   = InPort  ( 1 )
    self.byte_offset = InPort  ( off_nbits  )
    self.msg_len     = InPort  ( msg_nbits  )
    self.mem_data    = InPort  ( self.line_nbits )
    self.proc_data   = InPort  ( self.data_nbits )

    self.byte_en     = OutPort ( line_nbytes )
    self.wdata       = OutPort ( self.line_nbits  )

    self.proc_data_shifted  = Wire ( self.data_nbits )
    self.proc_data_modified = Wire ( self.line_nbits )
    self.shamt              = Wire ( self.data_bits_sz + 3 )

  @combinational
  def comb_logic( self ):

    # CONST_ALL_ONES

    CONST_ALL_ONES = ( 1 << self.line_nbytes ) - 1

    if self.is_refill.value:
      self.byte_en.value = CONST_ALL_ONES
      self.wdata.value   = self.mem_data.value

    else:

      self.shamt.value = \
        self.byte_offset[ 0: self.data_bits_sz ].value.uint * 8

      self.proc_data_shifted.value = \
        self.proc_data.value << self.shamt.value

      for i in xrange( self.data_nbytes ):
        self.proc_data_modified[ i*self.data_nbits : i*self.data_nbits + self.data_nbits ].value = \
          self.proc_data_shifted.value

      self.wdata.value = self.proc_data_modified.value

      if self.msg_len.value == 0:
        self.byte_en.value = \
          ( ( ( 1 << self.data_nbytes ) - 1 ) << self.byte_offset.value.uint )
      else:
        self.byte_en.value = \
          ( ( ( 1 << self.msg_len.value.uint ) - 1 ) << self.byte_offset.value.uint )

# DataArrayResponseMux

class DataArrayResponseMux (Model):

  def __init__( self, off_nbits, line_nbits, data_nbits ):

    self.off_nbits    = off_nbits
    self.line_nbits   = line_nbits
    self.data_nbits   = data_nbits
    self.data_nbytes  = data_nbits / 8
    self.line_nwords  = line_nbits / data_nbits
    self.data_bits_sz = int( math.ceil( math.log( data_nbits/8, 2 ) ) )

    self.read_data   = InPort  ( line_nbits )
    self.byte_offset = InPort  ( off_nbits  )
    self.resp_data   = OutPort ( data_nbits )

    self.resp_word   = Wire ( data_nbits )
    self.shamt       = Wire ( self.data_bits_sz + 3 )

  @combinational
  def comb_logic( self ):

    self.shamt.value = \
      self.byte_offset[ 0: self.data_bits_sz ].value.uint * 8

    sel   = self.byte_offset.value.uint >> self.data_bits_sz

    for i in xrange( self.line_nwords ):
      if i == sel:
        self.resp_word.value = \
          self.read_data[ i*self.data_nbits : i*self.data_nbits + self.data_nbits ].value

    self.resp_data.value = self.resp_word.value >> self.shamt.value
#--- gen-harness : end cut ---------------------------------------------

# DirectMappedWriteBackCacheDpath

class DirectMappedWriteBackCacheDpath (Model):

#--- gen-harness : begin cut ---------------------------------------------
  def __init__( self, mem_nbytes, addr_nbits, data_nbits, line_nbits ):

    #---------------------------------------------------------------------
    # Local Constants
    #---------------------------------------------------------------------

    # cache/memory request/response message parameters

    creq  = pmlib.mem_msgs.MemReqParams ( addr_nbits, data_nbits )
    cresp = pmlib.mem_msgs.MemRespParams( data_nbits )

    mreq  = pmlib.mem_msgs.MemReqParams ( addr_nbits, line_nbits )
    mresp = pmlib.mem_msgs.MemRespParams( line_nbits )

    # number of bytes in data "word"

    data_nbytes = data_nbits / 8

    # number of bytes in cache line

    line_nbytes = line_nbits / 8

    # total number of cache lines

    num_lines   = mem_nbytes / line_nbytes

    # size of byte offset in bits

    off_nbits   = int( math.ceil( math.log( line_nbytes, 2 ) ) )

    # size cache line index in bits

    idx_nbits   = int( math.ceil( math.log( num_lines, 2 ) ) )

    # size of tag in bits

    tag_nbits   = addr_nbits - idx_nbits - off_nbits

    # cache request message slices

    creq_off = slice( creq.addr_slice.start, off_nbits + creq.addr_slice.start )
    creq_idx = slice( creq_off.stop,         idx_nbits + creq_off.stop         )
    creq_tag = slice( creq_idx.stop,         tag_nbits + creq_idx.stop         )

    # mem request message slices

    mreq_off = slice( mreq.addr_slice.start, off_nbits + mreq.addr_slice.start )
    mreq_idx = slice( mreq_off.stop,         idx_nbits + mreq_off.stop         )
    mreq_tag = slice( mreq_idx.stop,         tag_nbits + mreq_idx.stop         )

    # Constants

    EVICT  = 1
    REFILL = 0

    RD     = creq.type_read
    WR     = creq.type_write

    SEARCH = 1
    ACCESS = 0

    #---------------------------------------------------------------------
    # Interface Ports
    #---------------------------------------------------------------------

    # processor to cache request interface

    self.cachereq_msg    = InPort  ( creq.nbits )

    # cache to processor response interface

    self.cacheresp_msg   = OutPort ( cresp.nbits )

    # cache to memory request interface

    self.memreq_msg      = OutPort ( mreq.nbits )

    # memory to cache response interface

    self.memresp_msg     = InPort  ( mresp.nbits )

    #---------------------------------------------------------------------
    # Control Signals (ctrl -> dpath)
    #---------------------------------------------------------------------

    self.cachereq_en     = InPort ( 1 )
    self.memreq_type     = InPort ( 1 )
    self.tag_array_wen   = InPort ( 1 )
    self.data_array_wen  = InPort ( 1 )
    self.is_refill       = InPort ( 1 )
    self.is_search       = InPort ( 1 )

    #---------------------------------------------------------------------
    # Status Signals (ctrl <- dpath)
    #---------------------------------------------------------------------

    self.valid_idx       = OutPort ( idx_nbits )
    self.dirty_idx       = OutPort ( idx_nbits )
    self.cachereq_type   = OutPort ( 1 )
    self.tag_match       = OutPort ( 1 )

    #---------------------------------------------------------------------
    # Datapath
    #---------------------------------------------------------------------

    # in_msg_reg

    self.in_msg_reg = m = pmlib.regs.RegEn( creq.nbits )
    connect({
      m.in_ : self.cachereq_msg,
      m.en  : self.cachereq_en
    })

    connect( self.in_msg_reg.out[ creq.type_slice ], self.cachereq_type )

    # tag array

    self.tag_idx_mux = m = pmlib.muxes.Mux2( idx_nbits )
    connect({
      m.in_[SEARCH] : self.cachereq_msg   [ creq_idx ],
      m.in_[ACCESS] : self.in_msg_reg.out [ creq_idx ],
      m.sel         : self.is_search
    })

    connect( self.tag_idx_mux.out, self.valid_idx )
    connect( self.tag_idx_mux.out, self.dirty_idx )

    self.in_tag_mux = m = pmlib.muxes.Mux2( tag_nbits )
    connect({
      m.in_[SEARCH] : self.cachereq_msg   [ creq_tag ],
      m.in_[ACCESS] : self.in_msg_reg.out [ creq_tag ],
      m.sel         : self.is_search
    })

    self.tag_array = m = SRAMBitsSync_rst_1rw( num_lines, tag_nbits )
    connect({
      m.wen   : self.tag_array_wen,
      m.wdata : self.in_tag_mux.out,
      m.addr  : self.tag_idx_mux.out
    })

    # tag compare

    self.tag_cmp = m = pmlib.arith.EqComparator( tag_nbits )
    connect({
      m.in0 : self.in_msg_reg.out[ creq_tag ],
      m.in1 : self.tag_array.rdata,
      m.out : self.tag_match
    })

    # data array write logic

    self.data_array_write = m = DataArrayWriteBlock( off_nbits,
                              creq.len_nbits, line_nbytes, data_nbytes )
    connect({
      m.is_refill   : self.is_refill,
      m.byte_offset : self.in_msg_reg.out[ creq_off ],
      m.msg_len     : self.in_msg_reg.out[ creq.len_slice ],
      m.mem_data    : self.memresp_msg[ mresp.data_slice ],
      m.proc_data   : self.in_msg_reg.out[ creq.data_slice ]
    })

    # data array

    self.data_array = m = SRAMBytesSync_rst_1rw( num_lines, line_nbytes )
    connect({
      m.wen    : self.data_array_wen,
      m.wben   : self.data_array_write.byte_en,
      m.addr   : self.in_msg_reg.out[ creq_idx ],
      m.wdata  : self.data_array_write.wdata
    })

    # memreq_msg

    connect( self.memreq_msg[ mreq_off ], 0  )
    connect( self.memreq_msg[ mreq_idx ],
             self.in_msg_reg.out[ creq_idx ] )
    connect( self.memreq_msg[ mreq.type_slice ],
             self.memreq_type )
    connect( self.memreq_msg[ mreq.len_slice  ], 0 )
    connect( self.memreq_msg[ mreq.data_slice ],
             self.data_array.rdata )

    self.tag_mux = m = pmlib.muxes.Mux2( tag_nbits )
    connect({
      m.in_[REFILL] : self.in_msg_reg.out[ creq_tag ],
      m.in_[EVICT]  : self.tag_array.rdata,
      m.sel         : self.memreq_type
    })

    connect( self.memreq_msg[ mreq_tag ],
             self.tag_mux.out )

    # data array output response mux

    self.outresp_mux = m = DataArrayResponseMux( off_nbits,
                                                 line_nbits, data_nbits )
    connect({
      m.read_data   : self.data_array.rdata,
      m.byte_offset : self.in_msg_reg.out[ creq_off ],
    })

    # cache resp connections

    connect( self.cacheresp_msg[ cresp.type_slice ],
             self.in_msg_reg.out[ creq.type_slice ] )
    connect( self.cacheresp_msg[ cresp.len_slice ],
             self.in_msg_reg.out[ creq.len_slice ]  )

    self.cacheresp_mux = m = pmlib.muxes.Mux2( data_nbits )
    connect({
      m.in_[RD] : self.outresp_mux.resp_data,
      m.in_[WR] : 0,
      m.sel     : self.in_msg_reg.out[ creq.type_slice ],
      m.out     : self.cacheresp_msg[ cresp.data_slice ]
    })
#--- gen-harness : end cut ---------------------------------------------

#-------------------------------------------------------------------------
# DirectMappedWriteBackCache
#-------------------------------------------------------------------------

class DirectMappedWriteBackCache (Model):

  def __init__( self, mem_nbytes, addr_nbits, data_nbits, line_nbits):

    #---------------------------------------------------------------------
    # Local Constants
    #---------------------------------------------------------------------

    # cache/memory request/response message parameters

    self.creq  = pmlib.mem_msgs.MemReqParams ( addr_nbits, data_nbits )
    self.cresp = pmlib.mem_msgs.MemRespParams( data_nbits )

    self.mreq  = pmlib.mem_msgs.MemReqParams ( addr_nbits, line_nbits )
    self.mresp = pmlib.mem_msgs.MemRespParams( line_nbits )

    # number of bytes in data "word"

    data_nbytes = data_nbits / 8

    # number of bytes in cache line

    line_nbytes = line_nbits / 8

    # total number of cache lines

    num_lines   = mem_nbytes / line_nbytes

    #---------------------------------------------------------------------
    # Interface Ports
    #---------------------------------------------------------------------

    # Processor <-> Cache Interface

    self.cachereq_msg  = InPort  ( self.creq.nbits )
    self.cachereq_val  = InPort  ( 1 )
    self.cachereq_rdy  = OutPort ( 1 )

    self.cacheresp_msg = OutPort ( self.cresp.nbits )
    self.cacheresp_val = OutPort ( 1 )
    self.cacheresp_rdy = InPort  ( 1 )

    # Cache <-> Memory Interface

    self.memreq_msg    = OutPort ( self.mreq.nbits )
    self.memreq_val    = OutPort ( 1 )
    self.memreq_rdy    = InPort  ( 1 )

    self.memresp_msg   = InPort  ( self.mresp.nbits )
    self.memresp_val   = InPort  ( 1 )
    self.memresp_rdy   = OutPort ( 1 )

    #---------------------------------------------------------------------
    # Static elaboration
    #---------------------------------------------------------------------

    self.ctrl  = DirectMappedWriteBackCacheCtrl( num_lines )
    self.dpath = DirectMappedWriteBackCacheDpath( mem_nbytes, addr_nbits,
                                                  data_nbits, line_nbits )

    # Connect ctrl

    connect( self.ctrl.cachereq_val,  self.cachereq_val   )
    connect( self.ctrl.cachereq_rdy,  self.cachereq_rdy   )
    connect( self.ctrl.cacheresp_val, self.cacheresp_val  )
    connect( self.ctrl.cacheresp_rdy, self.cacheresp_rdy  )
    connect( self.ctrl.memreq_val,    self.memreq_val     )
    connect( self.ctrl.memreq_rdy,    self.memreq_rdy     )
    connect( self.ctrl.memresp_val,   self.memresp_val    )
    connect( self.ctrl.memresp_rdy,   self.memresp_rdy    )

    # Connect dpath

    connect( self.dpath.cachereq_msg,  self.cachereq_msg  )
    connect( self.dpath.cacheresp_msg, self.cacheresp_msg )
    connect( self.dpath.memreq_msg,    self.memreq_msg    )
    connect( self.dpath.memresp_msg,   self.memresp_msg   )

    # Connect control signals (ctrl -> dpath)

#--- gen-harness : begin cut ---------------------------------------------
    connect( self.ctrl.cachereq_en,    self.dpath.cachereq_en    )
    connect( self.ctrl.memreq_type,    self.dpath.memreq_type    )
    connect( self.ctrl.tag_array_wen,  self.dpath.tag_array_wen  )
    connect( self.ctrl.data_array_wen, self.dpath.data_array_wen )
    connect( self.ctrl.is_refill,      self.dpath.is_refill      )
    connect( self.ctrl.is_search,      self.dpath.is_search      )

    # Connect status signals (ctrl <- dpath)

    connect( self.ctrl.valid_idx,      self.dpath.valid_idx      )
    connect( self.ctrl.dirty_idx,      self.dpath.dirty_idx      )
    connect( self.ctrl.cachereq_type,  self.dpath.cachereq_type  )
    connect( self.ctrl.tag_match,      self.dpath.tag_match      )
#--- gen-harness : end cut ---------------------------------------------

    # Line Tracing

    self.cachereq  = pmlib.mem_msgs.MemReqFromBits( self.creq  )
    connect( self.cachereq.bits, self.cachereq_msg )

    self.cacheresp = pmlib.mem_msgs.MemRespFromBits ( self.cresp )
    connect( self.cacheresp.bits, self.dpath.cacheresp_msg )

    self.memreq    = pmlib.mem_msgs.MemReqFromBits( self.mreq  )
    connect( self.memreq.bits, self.memreq_msg )

    self.memresp   = pmlib.mem_msgs.MemRespFromBits ( self.mresp )
    connect( self.memresp.bits, self.memresp_msg )

  #-----------------------------------------------------------------------
  # Line tracing
  #-----------------------------------------------------------------------

  def line_trace( self ):

    # If you would like poke into your design and add extra line trace
    # debugging information do so here. Ensure that the line trace string
    # always has the same fixed width every cycle to create well-structured
    # line traces. You may to modify the trace options below based on the
    # names you use in your design

    cachereq_str = \
      pmlib.valrdy.valrdy_to_str( self.cachereq.line_trace(),
        self.cachereq_val.value, self.cachereq_rdy.value )

    cacheresp_str = \
      pmlib.valrdy.valrdy_to_str( self.cacheresp.line_trace(),
        self.cacheresp_val.value, self.cacheresp_rdy.value )

    memreq_str = \
      pmlib.valrdy.valrdy_to_str( self.memreq.line_trace(),
        self.memreq_val.value, self.memreq_rdy.value )

    memresp_str = \
      pmlib.valrdy.valrdy_to_str( self.memresp.line_trace(),
        self.memresp_val.value, self.memresp_rdy.value )

    state_str = "? "
    if self.ctrl.state.out.value == self.ctrl.ST_IDLE:
      state_str = "I "
    if self.ctrl.state.out.value == self.ctrl.ST_TAG_CHECK:
      state_str = "TC"
    if self.ctrl.state.out.value == self.ctrl.ST_DATA_ACCESS:
      state_str = "DA"
    if self.ctrl.state.out.value == self.ctrl.ST_WAIT:
      state_str = "W "
    if self.ctrl.state.out.value == self.ctrl.ST_REFILL_REQ:
      state_str = "RR"
    if self.ctrl.state.out.value == self.ctrl.ST_REFILL_WAIT:
      state_str = "RW"
    if self.ctrl.state.out.value == self.ctrl.ST_REFILL_DO:
      state_str = "RD"
    if self.ctrl.state.out.value == self.ctrl.ST_EVICT_REQ:
      state_str = "ER"
    if self.ctrl.state.out.value == self.ctrl.ST_EVICT_WAIT:
      state_str = "EW"

    return "{}({}){}|{}|{}" \
        .format( cachereq_str, state_str, cacheresp_str,
                 memreq_str, memresp_str )
