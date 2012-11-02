#=========================================================================
# DirectedMappedWriteBackCacheSync
#=========================================================================
# DirectMappedWriteBackCache using combinational reads and synchronous
# writes for the Tag and Data Arrays. Control unit implements a mixed Moore
# and Mealy style FSM.

from   pymtl import *
import pmlib
import math
from   SRAMs import SRAMBitsComb_rst_1rw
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

    #---------------------------------------------------------------------
    # Control Signals (ctrl -> dpath)
    #---------------------------------------------------------------------

    self.cachereq_en     = OutPort ( 1 )
    self.memresp_en      = OutPort ( 1 )
    self.wr_shamt        = OutPort ( 5 )
    self.tag_array_wen   = OutPort ( 1 )
    self.is_refill       = OutPort ( 1 )
    self.is_search       = OutPort ( 1 )
    self.data_array_wen  = OutPort ( 1 )
    self.data_array_wben = OutPort ( 16 )
    self.memreq_type     = OutPort ( 1 )
    self.word_offset     = OutPort ( 2 )
    self.rd_shamt        = OutPort ( 5 )
    self.cacheresp_type  = OutPort ( 1 )
    self.cacheresp_len   = OutPort ( 2 )

    #---------------------------------------------------------------------
    # Status Signals (ctrl <- dpath)
    #---------------------------------------------------------------------

    self.valid_idx       = InPort ( idx_nbits )
    self.dirty_idx       = InPort ( idx_nbits )
    self.cachereq_type   = InPort ( 1 )
    self.cachereq_len    = InPort ( 2 )
    self.cachereq_off    = InPort ( 4 )
    self.tag_match       = InPort ( 1 )

    #---------------------------------------------------------------------
    # Control Unit
    #---------------------------------------------------------------------

    # connect cacheresp type and len

    connect( self.cacheresp_type, self.cachereq_type )
    connect( self.cacheresp_len,  self.cachereq_len  )

    # Valid Bits SRAM

    self.valid_bits = m = SRAMBitsComb_rst_1rw( num_lines, 1 )
    connect( self.valid_bits.addr, self.valid_idx )

    # Dirty Bits SRAM

    self.dirty_bits = m = SRAMBitsComb_rst_1rw( num_lines, 1 )
    connect( self.dirty_bits.addr, self.dirty_idx )

    # State Element

    self.ST_NBITS       = 4

    self.ST_IDLE        = 0
    self.ST_TAG_CHECK   = 1
    self.ST_DATA_ACCESS = 2
    self.ST_WAIT        = 3
    self.ST_REFILL_REQ  = 4
    self.ST_REFILL_WAIT = 5
    self.ST_REFILL_DO   = 6
    self.ST_EVICT_REQ   = 7
    self.ST_EVICT_WAIT  = 8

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
        next_state = self.ST_REFILL_DO

    # Transitions out of REFILL DO

    if ( self.state.out.value == self.ST_REFILL_DO ):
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
    RD = self.ST_REFILL_DO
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
    elif st == RW:cs=c( n,   n,   n,    n,   n,   y,    n,    n    )
    elif st == RD:cs=c( n,   n,   n,    n,   n,   n,    y,    y    )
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

    if ( self.state.out.value == self.ST_REFILL_DO ):
      self.tag_array_wen.value  = w_h
      self.data_array_wen.value = w_h
    elif (  ( self.state.out.value == self.ST_TAG_CHECK )
          & match ):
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
      ( self.state.out.value == self.ST_REFILL_DO )

    # dirty wdata calculations

    if   self.state.out.value == self.ST_DATA_ACCESS:
      self.dirty_bits.wdata.value = self.cachereq_type.value
    elif self.state.out.value == self.ST_REFILL_DO:
      self.dirty_bits.wdata.value = 0

    # is_refill calculation

    self.is_refill.value = ( self.state.out.value == self.ST_REFILL_WAIT )

    # is_search calculation

    self.is_search.value = ( self.state.out.value == self.ST_IDLE )

    # data array wben, rd_shamt, wr_shamt calculations

    if self.state.out.value == self.ST_REFILL_WAIT:
      self.data_array_wben.value = 0xffff

    elif self.cachereq_len.value == 0:

      # for word operations

      self.data_array_wben.value = ( 0b1111 << self.cachereq_off.value.uint )
      self.rd_shamt.value        = 0
      self.wr_shamt.value        = 0

    else:

      # for subword operations

      self.data_array_wben.value = \
        ( ( ( 1 << self.cachereq_len.value.uint ) - 1 )
          << self.cachereq_off.value.uint )
      self.rd_shamt.value        = \
        self.cachereq_off[0:2].value.uint << 3
      self.wr_shamt.value        = \
        self.cachereq_off[0:2].value.uint << 3

    # word_offset

    self.word_offset.value = self.cachereq_off[2:4].value

#--- gen-harness : end cut ---------------------------------------------

#-------------------------------------------------------------------------
# DirectMappedWriteBackCacheDpath
#-------------------------------------------------------------------------

#--- gen-harness : begin cut ---------------------------------------------
class AddrGen (Model):

  def __init__( s, tag_nbits, idx_nbits, addr_nbits ):

    s.tag_nbits  = tag_nbits
    s.idx_nbits  = idx_nbits
    s.addr_nbits = addr_nbits

    s.tag        = InPort  ( tag_nbits )
    s.idx        = InPort  ( idx_nbits )
    s.addr       = OutPort ( addr_nbits )

  @combinational
  def comb( s ):

    s.addr[0:(s.addr_nbits - s.tag_nbits - s.idx_nbits)].value = 0
    s.addr[(s.addr_nbits - s.tag_nbits - s.idx_nbits ):(s.addr_nbits - s.tag_nbits)].value = \
      s.idx.value
    s.addr[(s.addr_nbits - s.tag_nbits):s.addr_nbits].value = \
      s.tag.value

class Replicate (Model):

  def __init__( s, in_nbits, out_nbits ):

    s.in_nbits  = in_nbits
    s.out_nbits = out_nbits

    s.in_       = InPort  ( in_nbits )
    s.out       = OutPort ( out_nbits )

  @combinational
  def comb(s):
    for i in xrange( s.out_nbits/s.in_nbits ):
      s.out[ i*s.in_nbits : i*s.in_nbits + s.in_nbits ].value = s.in_.value
#--- gen-harness : end cut ---------------------------------------------

# DirectMappedWriteBackCacheDpath

class DirectMappedWriteBackCacheDpath (Model):

#--- gen-harness : begin cut ---------------------------------------------
  def __init__( s, mem_nbytes, addr_nbits, data_nbits, line_nbits ):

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

    creq_off = slice( 0            ,   off_nbits                 )
    creq_idx = slice( creq_off.stop,   idx_nbits + creq_off.stop )
    creq_tag = slice( creq_idx.stop,   tag_nbits + creq_idx.stop )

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

    s.cachereq_msg    = InPort  ( creq.nbits )

    # cache to processor response interface

    s.cacheresp_msg   = OutPort ( cresp.nbits )

    # cache to memory request interface

    s.memreq_msg      = OutPort ( mreq.nbits )

    # memory to cache response interface

    s.memresp_msg     = InPort  ( mresp.nbits )

    #---------------------------------------------------------------------
    # Control Signals (ctrl -> dpath)
    #---------------------------------------------------------------------

    s.cachereq_en     = InPort ( 1 )
    s.memresp_en      = InPort ( 1 )
    s.wr_shamt        = InPort ( 5 )
    s.tag_array_wen   = InPort ( 1 )
    s.is_refill       = InPort ( 1 )
    s.is_search       = InPort ( 1 )
    s.data_array_wen  = InPort ( 1 )
    s.data_array_wben = InPort ( 16 )
    s.memreq_type     = InPort ( 1 )
    s.word_offset     = InPort ( 2 )
    s.rd_shamt        = InPort ( 5 )
    s.cacheresp_type  = InPort ( 1 )
    s.cacheresp_len   = InPort ( 2 )

    #---------------------------------------------------------------------
    # Status Signals (ctrl <- dpath)
    #---------------------------------------------------------------------

    s.valid_idx       = OutPort ( idx_nbits )
    s.dirty_idx       = OutPort ( idx_nbits )
    s.cachereq_type   = OutPort ( 1 )
    s.cachereq_len    = OutPort ( 2 )
    s.cachereq_off    = OutPort ( 4 )
    s.tag_match       = OutPort ( 1 )

    #---------------------------------------------------------------------
    # Datapath
    #---------------------------------------------------------------------

    # cachereq_addr_reg

    s.cachereq_addr_reg = m = pmlib.regs.RegEn( creq.addr_nbits )
    connect({
      m.in_ : s.cachereq_msg[ creq.addr_slice ],
      m.en  : s.cachereq_en
    })

    connect( s.cachereq_off, s.cachereq_addr_reg.out[0:4] )

    connect( s.cachereq_addr_reg.out[ creq_idx ], s.valid_idx )
    connect( s.cachereq_addr_reg.out[ creq_idx ], s.dirty_idx )

    # cachereq_type_reg

    s.cachereq_type_reg = m = pmlib.regs.RegEn( creq.type_nbits )
    connect({
      m.in_ : s.cachereq_msg[ creq.type_slice ],
      m.en  : s.cachereq_en
    })

    connect( s.cachereq_type, s.cachereq_type_reg.out )

    # cachereq_data_reg

    s.cachereq_data_reg = m = pmlib.regs.RegEn( creq.data_nbits )
    connect({
      m.in_ : s.cachereq_msg[ creq.data_slice ],
      m.en  : s.cachereq_en
    })

    # cachereq_len_reg

    s.cachereq_len_reg = m = pmlib.regs.RegEn( creq.len_nbits )
    connect({
      m.in_ : s.cachereq_msg[ creq.len_slice ],
      m.en  : s.cachereq_en
    })

    connect( s.cachereq_len, s.cachereq_len_reg.out )

    # cachereq_addr_mux

    s.cachereq_addr_mux = m = pmlib.muxes.Mux2( addr_nbits )
    connect({
      m.in_[SEARCH] : s.cachereq_msg[ creq.addr_slice ],
      m.in_[ACCESS] : s.cachereq_addr_reg.out,
      m.sel         : s.is_search
    })

    # tag_array

    s.tag_array = m = SRAMBitsSync_rst_1rw( num_lines, tag_nbits )
    connect({
      m.wen   : s.tag_array_wen,
      m.wdata : s.cachereq_addr_mux.out[ creq_tag ],
      m.addr  : s.cachereq_addr_mux.out[ creq_idx ]
    })

    # tag compare

    s.tag_cmp = m = pmlib.arith.EqComparator( tag_nbits )
    connect({
      m.in0 : s.cachereq_addr_reg.out[ creq_tag ],
      m.in1 : s.tag_array.rdata,
      m.out : s.tag_match
    })

    # wdata_shifter

    s.wdata_shifter = m = pmlib.arith.LeftLogicalShifter( creq.data_nbits, 5 )
    connect({
      m.in_   : s.cachereq_data_reg.out,
      m.shamt : s.wr_shamt
    })

    # replicate

    s.replicate = Replicate( 32, 128 )
    connect( s.replicate.in_, s.wdata_shifter.out )

    # wdata_mux

    s.wdata_mux = m = pmlib.muxes.Mux2( 128 )
    connect({
      m.in_[0] : s.replicate.out,
      m.in_[1] : s.memresp_msg[ mresp.data_slice ],
      m.sel    : s.is_refill
    })

    # data array

    s.data_array = m = SRAMBytesSync_rst_1rw( num_lines, line_nbytes )
    connect({
      m.wen    : s.data_array_wen,
      m.wben   : s.data_array_wben,
      m.addr   : s.cachereq_addr_reg.out[ creq_idx ],
      m.wdata  : s.wdata_mux.out
    })

    # refill_addr_gen

    s.refill_addr_gen = m = AddrGen( tag_nbits, idx_nbits, addr_nbits )
    connect({
      m.tag : s.cachereq_addr_reg.out[ creq_tag ],
      m.idx : s.cachereq_addr_reg.out[ creq_idx ]
    })

    # evict_addr_gen

    s.evict_addr_gen = m = AddrGen( tag_nbits, idx_nbits, addr_nbits )
    connect({
      m.tag : s.tag_array.rdata,
      m.idx : s.cachereq_addr_reg.out[ creq_idx ]
    })

    # memreq_addr_mux

    s.memreq_addr_mux = m = pmlib.muxes.Mux2( addr_nbits )
    connect({
      m.in_[0] : s.refill_addr_gen.addr,
      m.in_[1] : s.evict_addr_gen.addr,
      m.sel    : s.memreq_type
    })

    # memreq_msg

    connect( s.memreq_msg[ mreq.addr_slice ], s.memreq_addr_mux.out )
    connect( s.memreq_msg[ mreq.type_slice ], s.memreq_type         )
    connect( s.memreq_msg[ mreq.len_slice  ], 0                     )
    connect( s.memreq_msg[ mreq.data_slice ], s.data_array.rdata    )

    # data array output response mux

    s.outresp_mux = m = pmlib.muxes.Mux4( data_nbits )
    connect({
      m.in_[0] : s.data_array.rdata[0:32  ],
      m.in_[1] : s.data_array.rdata[32:64 ],
      m.in_[2] : s.data_array.rdata[64:96 ],
      m.in_[3] : s.data_array.rdata[96:128],
      m.sel    : s.word_offset
    })

    # out data shifter

    s.out_data_shifter = m = pmlib.arith.RightLogicalShifter( creq.data_nbits, 5 )
    connect({
      m.in_   : s.outresp_mux.out,
      m.shamt : s.rd_shamt
    })

    # cache resp connections

    connect( s.cacheresp_msg[ cresp.type_slice ], s.cacheresp_type )
    connect( s.cacheresp_msg[ cresp.len_slice ],  s.cacheresp_len  )
    connect( s.cacheresp_msg[ cresp.data_slice ], s.out_data_shifter.out )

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
    connect( self.ctrl.memresp_en,     self.dpath.memresp_en     )
    connect( self.ctrl.wr_shamt,       self.dpath.wr_shamt       )
    connect( self.ctrl.tag_array_wen,  self.dpath.tag_array_wen  )
    connect( self.ctrl.is_refill,      self.dpath.is_refill      )
    connect( self.ctrl.is_search,      self.dpath.is_search      )
    connect( self.ctrl.data_array_wen, self.dpath.data_array_wen )
    connect( self.ctrl.data_array_wben,self.dpath.data_array_wben)
    connect( self.ctrl.memreq_type,    self.dpath.memreq_type    )
    connect( self.ctrl.word_offset,    self.dpath.word_offset    )
    connect( self.ctrl.rd_shamt,       self.dpath.rd_shamt       )
    connect( self.ctrl.cacheresp_type, self.dpath.cacheresp_type )
    connect( self.ctrl.cacheresp_len,  self.dpath.cacheresp_len  )

    # Connect status signals (ctrl <- dpath)

    connect( self.ctrl.valid_idx,      self.dpath.valid_idx      )
    connect( self.ctrl.dirty_idx,      self.dpath.dirty_idx      )
    connect( self.ctrl.cachereq_type,  self.dpath.cachereq_type  )
    connect( self.ctrl.cachereq_len,   self.dpath.cachereq_len   )
    connect( self.ctrl.cachereq_off,   self.dpath.cachereq_off   )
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
