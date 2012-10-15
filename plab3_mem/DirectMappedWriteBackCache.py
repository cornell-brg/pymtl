#=========================================================================
# DirectedMappedWriteBackCache
#=========================================================================

from   pymtl import *
import pmlib

import math

from   SRAMs import SRAM1r1w

from DirectMappedWriteBackCacheTagArray import DirectMappedWriteBackCacheTagArray

#-------------------------------------------------------------------------
# DirectMappedWriteBackCacheCtrl
#-------------------------------------------------------------------------

class DirectMappedWriteBackCacheCtrl (Model):

  def __init__( self ):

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

    self.cachereq_en    = OutPort ( 1 )
    self.memreq_type    = OutPort ( 1 )
    self.search_do      = OutPort ( 1 )
    self.write_do       = OutPort ( 1 )
    self.validate_do    = OutPort ( 1 )
    self.invalidate_do  = OutPort ( 1 )
    self.clean_do       = OutPort ( 1 )
    self.dirty_do       = OutPort ( 1 )
    self.data_array_en  = OutPort ( 1 )
    self.data_array_wen = OutPort ( 1 )
    self.is_refill      = OutPort ( 1 )

    #---------------------------------------------------------------------
    # Status Signals (ctrl <- dpath)
    #---------------------------------------------------------------------

    self.cachereq_type      = InPort ( 1 )
    self.search_match       = InPort ( 1 )
    self.search_match_dirty = InPort ( 1 )

    #---------------------------------------------------------------------
    # Control Unit
    #---------------------------------------------------------------------

    # State Element

    self.ST_NBITS  = 4

    self.ST_I      = 0
    self.ST_S      = 1
    self.ST_TC     = 2
    self.ST_DA     = 3
    self.ST_DR     = 4
    self.ST_RR     = 5
    self.ST_RW     = 6
    self.ST_RD     = 7
    self.ST_ED     = 8
    self.ST_ER     = 9
    self.ST_EW     = 10

    self.state = pmlib.regs.RegRst( self.ST_NBITS, reset_value = self.ST_I )

  #-----------------------------------------------------------------------
  # State transitions
  #-----------------------------------------------------------------------

  @combinational
  def state_transitions( self ):

    current_state = self.state.out.value
    next_state    = self.state.out.value

    # Transitions out of IDLE

    if ( self.state.out.value == self.ST_I ):
      if ( self.cachereq_val.value and self.cachereq_rdy.value ):
        next_state = self.ST_S

    # Transitions out of SEARCH

    if ( self.state.out.value == self.ST_S ):
      next_state = self.ST_TC

    # Transitions out of TAG CHECK

    if ( self.state.out.value == self.ST_TC ):
      if   ( self.search_match.value ):
        next_state = self.ST_DA
      elif ( ~self.search_match.value and ~self.search_match_dirty.value ):
        next_state = self.ST_RR
      elif ( ~self.search_match.value and self.search_match_dirty.value ):
        next_state = self.ST_ED

    # Transitions out of DATA ACCESS

    if ( self.state.out.value == self.ST_DA ):
      next_state = self.ST_DR

    # Transitions out of DATA RESPONSE

    if ( self.state.out.value == self.ST_DR ):
      if ( self.cacheresp_val.value and self.cacheresp_rdy.value ):
        next_state = self.ST_I

    # Transitions out of REFILL REQUEST

    if ( self.state.out.value == self.ST_RR ):
      if ( self.memreq_val.value and self.memreq_rdy.value ):
        next_state = self.ST_RW

    # Transitions out of REFILL WAIT

    if ( self.state.out.value == self.ST_RW ):
      if ( self.memresp_val.value and self.memresp_rdy.value ):
        next_state = self.ST_RD

    # Transitions our of REFILL DO

    if ( self.state.out.value == self.ST_RD ):
      next_state = self.ST_DA

    # Transitions out of EVICT DO

    if ( self.state.out.value == self.ST_ED ):
      next_state = self.ST_ER

    # Transitions out of EVICT REQUEST

    if ( self.state.out.value == self.ST_ER ):
      if ( self.memreq_val.value and self.memreq_rdy.value ):
        next_state = self.ST_EW

    # Transitions out of EVICT WAIT

    if ( self.state.out.value == self.ST_EW ):
      if ( self.memresp_val.value and self.memresp_rdy.value ):
        next_state = self.ST_RR

    self.state.in_.value = next_state

  #-----------------------------------------------------------------------
  # State outputs
  #-----------------------------------------------------------------------

  def c( self, cachereq_en, cachereq_rdy, cacheresp_val, memreq_val,
         memreq_type, memresp_rdy, search_do, write_do, validate_do,
         invalidate_do, clean_do, dirty_do, sram_en, sram_wen ):

    cs = Bits( 14 )

    cs[ 0  ] = cachereq_en
    cs[ 1  ] = cachereq_rdy
    cs[ 2  ] = cacheresp_val
    cs[ 3  ] = memreq_val
    cs[ 4  ] = memreq_type
    cs[ 5  ] = memresp_rdy
    cs[ 6  ] = search_do
    cs[ 7  ] = write_do
    cs[ 8  ] = validate_do
    cs[ 9  ] = invalidate_do
    cs[ 10 ] = clean_do
    cs[ 11 ] = dirty_do
    cs[ 12 ] = sram_en
    cs[ 13 ] = sram_wen

    return cs

  @combinational
  def state_outputs( self ):

    st = self.state.out.value # Helper Signal
    c  = self.c               # Helper Function

    # Short Names for Signals

    ST_I  = self.ST_I
    ST_S  = self.ST_S
    ST_TC = self.ST_TC
    ST_DA = self.ST_DA
    ST_DR = self.ST_DR
    ST_RR = self.ST_RR
    ST_RW = self.ST_RW
    ST_RD = self.ST_RD
    ST_ED = self.ST_ED
    ST_ER = self.ST_ER
    ST_EW = self.ST_EW

    # Local Constants

    n = 0
    y = 1

    r = 0
    w = 1

    # Dirty do helper signal

    d_h = self.cachereq_type.value

    # Data Array write enable helper signal

    wen_h = self.cachereq_type.value

    #                      creq creq cresp mreq mreq mresp search write val inval clean dirty sram sram
    #                      en   rdy  val   val  type rdy   do     do    do  do    do    do    en   wen
    if   st == ST_I :cs=c( y,   y,   n,    n,   n,   n,    n,     n,    n,  n,    n,    n,    n,   n     )
    elif st == ST_S :cs=c( n,   n,   n,    n,   n,   n,    y,     n,    n,  n,    n,    n,    n,   n     )
    elif st == ST_TC:cs=c( n,   n,   n,    n,   n,   n,    n,     n,    n,  n,    n,    n,    n,   n     )
    elif st == ST_DA:cs=c( n,   n,   n,    n,   n,   n,    n,     n,    n,  n,    n,    d_h,  y,   wen_h )
    elif st == ST_DR:cs=c( n,   n,   y,    n,   n,   n,    n,     n,    n,  n,    n,    n,    n,   n     )
    elif st == ST_RR:cs=c( n,   n,   n,    y,   r,   n,    n,     n,    n,  n,    n,    n,    n,   n     )
    elif st == ST_RW:cs=c( n,   n,   n,    n,   n,   y,    n,     n,    n,  n,    n,    n,    n,   n     )
    elif st == ST_RD:cs=c( n,   n,   n,    n,   n,   n,    n,     y,    y,  n,    y,    n,    y,   y     )
    elif st == ST_ED:cs=c( n,   n,   n,    n,   n,   n,    n,     n,    n,  n,    n,    n,    y,   n     )
    elif st == ST_ER:cs=c( n,   n,   n,    y,   w,   n,    n,     n,    n,  n,    n,    n,    n,   n     )
    elif st == ST_EW:cs=c( n,   n,   n,    n,   n,   y,    n,     n,    n,  n,    n,    n,    n,   n     )

    # Output Signals

    self.cachereq_en.value    = cs[ 0  ]
    self.cachereq_rdy.value   = cs[ 1  ]
    self.cacheresp_val.value  = cs[ 2  ]
    self.memreq_val.value     = cs[ 3  ]
    self.memreq_type.value    = cs[ 4  ]
    self.memresp_rdy.value    = cs[ 5  ]
    self.search_do.value      = cs[ 6  ]
    self.write_do.value       = cs[ 7  ]
    self.validate_do.value    = cs[ 8  ]
    self.invalidate_do.value  = cs[ 9  ]
    self.clean_do.value       = cs[ 10 ]
    self.dirty_do.value       = cs[ 11 ]
    self.data_array_en.value  = cs[ 12 ]
    self.data_array_wen.value = cs[ 13 ]

    self.is_refill.value     = ( self.state.out.value == self.ST_RD )

  # Simulation Stats

  @posedge_clk
  def stats( self ):
    if self.reset.value:
      self.num_cycles.next   = 0
      self.num_requests.next = 0
      self.num_misses.next   = 0
    else:
      if self.state.out.value != self.ST_I:
        self.num_cycles.next = self.num_cycles.value + 1
      if self.state.out.value == self.ST_DR:
        self.num_requests.next = self.num_requests.value + 1
      if self.state.out.value == self.ST_RR:
        self.num_misses.next = self.num_misses.value + 1

#-------------------------------------------------------------------------
# DirectMappedWriteBackCacheDpath
#-------------------------------------------------------------------------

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

# DirectMappedWriteBackCacheDpath

class DirectMappedWriteBackCacheDpath (Model):

  def __init__( self, mem_nbytes, addr_nbits, data_nbits, line_nbits ):

    # cache/memory request/response message parameters

    creq  = pmlib.mem_msgs.MemReqParams ( addr_nbits, data_nbits )
    cresp = pmlib.mem_msgs.MemRespParams( data_nbits )

    mreq  = pmlib.mem_msgs.MemReqParams ( addr_nbits, line_nbits )
    mresp = pmlib.mem_msgs.MemRespParams( line_nbits )

    #---------------------------------------------------------------------
    # Interface Ports
    #---------------------------------------------------------------------

    # processor to cache request interface

    self.cachereq_msg  = InPort  ( creq.nbits )
    self.cachereq_val  = InPort  ( 1 )
    self.cachereq_rdy  = OutPort ( 1 )

    # cache to processor response interface

    self.cacheresp_msg = OutPort ( cresp.nbits )
    self.cacheresp_val = OutPort ( 1 )
    self.cacheresp_rdy = InPort  ( 1 )

    # cache to memory request interface

    self.memreq_msg    = OutPort ( mreq.nbits )
    self.memreq_val    = OutPort ( 1 )
    self.memreq_rdy    = InPort  ( 1 )

    # memory to cache response interface

    self.memresp_msg   = InPort  ( mresp.nbits )
    self.memresp_val   = InPort  ( 1 )
    self.memresp_rdy   = OutPort ( 1 )

    #---------------------------------------------------------------------
    # Control Signals (ctrl -> dpath)
    #---------------------------------------------------------------------

    self.cachereq_en        = InPort ( 1 )
    self.memreq_type        = InPort ( 1 )
    self.search_do          = InPort ( 1 )
    self.write_do           = InPort ( 1 )
    self.validate_do        = InPort ( 1 )
    self.invalidate_do      = InPort ( 1 )
    self.clean_do           = InPort ( 1 )
    self.dirty_do           = InPort ( 1 )
    self.data_array_en      = InPort ( 1 )
    self.data_array_wen     = InPort ( 1 )
    self.is_refill          = InPort ( 1 )

    #---------------------------------------------------------------------
    # Status Signals (ctrl <- dpath)
    #---------------------------------------------------------------------

    self.cachereq_type      = OutPort ( 1 )
    self.search_match       = OutPort ( 1 )
    self.search_match_dirty = OutPort ( 1 )

    #---------------------------------------------------------------------
    # Local Constants
    #---------------------------------------------------------------------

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

    # Local Constants

    EVICT  = 1
    REFILL = 0

    RD     = creq.type_read
    WR     = creq.type_write

    #---------------------------------------------------------------------
    # Datapath
    #---------------------------------------------------------------------

    # in_msg_reg

    self.in_msg_reg = pmlib.regs.RegEn( creq.nbits )

    connect( self.in_msg_reg.in_, self.cachereq_msg )
    connect( self.in_msg_reg.en,  self.cachereq_en  )

    connect( self.in_msg_reg.out[ creq.type_slice ], self.cachereq_type )

    # in_val_reg

    self.in_val_reg = pmlib.regs.RegEn( 1 )

    connect( self.in_val_reg.in_, self.cachereq_val )
    connect( self.in_val_reg.en,  self.cachereq_en  )

    # tag array

    self.tag_array = m =  DirectMappedWriteBackCacheTagArray( num_lines,
                                                         tag_nbits  )
    connect({
      m.search_do          : self.search_do,
      m.search_ptr         : self.in_msg_reg.out[ creq_idx ],
      m.search_tag         : self.in_msg_reg.out[ creq_tag ],
      m.search_match       : self.search_match,
      m.search_match_dirty : self.search_match_dirty,
      m.write_do           : self.write_do,
      m.write_ptr          : self.in_msg_reg.out[ creq_idx ],
      m.write_tag          : self.in_msg_reg.out[ creq_tag ],
      m.validate_do        : self.validate_do,
      m.validate_ptr       : self.in_msg_reg.out[ creq_idx ],
      m.invalidate_do      : self.invalidate_do,
      m.invalidate_ptr     : self.in_msg_reg.out[ creq_idx ],
      m.clean_do           : self.clean_do,
      m.clean_ptr          : self.in_msg_reg.out[ creq_idx ],
      m.dirty_do           : self.dirty_do,
      m.dirty_ptr          : self.in_msg_reg.out[ creq_idx ]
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

    self.data_array = m = SRAM1r1w( num_lines, line_nbits )
    connect({
      m.en          : self.data_array_en,
      m.wen         : self.data_array_wen,
      m.byte_en     : self.data_array_write.byte_en,
      m.addr        : self.in_msg_reg.out[ creq_idx ],
      m.write_data  : self.data_array_write.wdata
    })

    # memreq_msg

    connect( self.memreq_msg[ mreq_off ], 0  )
    connect( self.memreq_msg[ mreq_idx ],
             self.in_msg_reg.out[ creq_idx ] )
    connect( self.memreq_msg[ mreq.type_slice ],
             self.memreq_type )
    connect( self.memreq_msg[ mreq.len_slice  ], 0 )
    connect( self.memreq_msg[ mreq.data_slice ],
             self.data_array.read_data )

    self.tag_mux = m = pmlib.muxes.Mux2( tag_nbits )
    connect({
      m.in_[REFILL] : self.in_msg_reg.out[ creq_tag ],
      m.in_[EVICT]  : self.tag_array.search_match_tag,
      m.sel         : self.memreq_type
    })

    connect( self.memreq_msg[ mreq_tag ],
             self.tag_mux.out )

    # data array output response mux

    self.outresp_mux = m = DataArrayResponseMux( off_nbits,
                                                 line_nbits, data_nbits )
    connect({
      m.read_data   : self.data_array.read_data,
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

#-------------------------------------------------------------------------
# DirectMappedWriteBackCache
#-------------------------------------------------------------------------

class DirectMappedWriteBackCache (Model):

  def __init__( self, mem_nbytes, addr_nbits, data_nbits, line_nbits):

    creq  = pmlib.mem_msgs.MemReqParams ( addr_nbits, data_nbits )
    cresp = pmlib.mem_msgs.MemRespParams( data_nbits )

    mreq    = pmlib.mem_msgs.MemReqParams ( addr_nbits, line_nbits )
    mresp   = pmlib.mem_msgs.MemRespParams( line_nbits )

    #---------------------------------------------------------------------
    # Interface Ports
    #---------------------------------------------------------------------

    # Processor <-> Cache Interface

    self.cachereq_msg  = InPort  ( creq.nbits )
    self.cachereq_val  = InPort  ( 1 )
    self.cachereq_rdy  = OutPort ( 1 )

    self.cacheresp_msg = OutPort ( cresp.nbits )
    self.cacheresp_val = OutPort ( 1 )
    self.cacheresp_rdy = InPort  ( 1 )

    # Cache <-> Memory Interface

    self.memreq_msg    = OutPort ( mreq.nbits )
    self.memreq_val    = OutPort ( 1 )
    self.memreq_rdy    = InPort  ( 1 )

    self.memresp_msg   = InPort  ( mresp.nbits )
    self.memresp_val   = InPort  ( 1 )
    self.memresp_rdy   = OutPort ( 1 )

    #---------------------------------------------------------------------
    # Static elaboration
    #---------------------------------------------------------------------

    self.ctrl  = DirectMappedWriteBackCacheCtrl( )
    self.dpath = DirectMappedWriteBackCacheDpath( mem_nbytes, addr_nbits,
                                                  data_nbits, line_nbits )

    # Connect ctrl

    connect( self.ctrl.cachereq_val,  self.cachereq_val  )
    connect( self.ctrl.cachereq_rdy,  self.cachereq_rdy  )
    connect( self.ctrl.cacheresp_val, self.cacheresp_val )
    connect( self.ctrl.cacheresp_rdy, self.cacheresp_rdy )
    connect( self.ctrl.memreq_val,    self.memreq_val    )
    connect( self.ctrl.memreq_rdy,    self.memreq_rdy    )
    connect( self.ctrl.memresp_val,   self.memresp_val   )
    connect( self.ctrl.memresp_rdy,   self.memresp_rdy   )

    # Connect dpath

    connect( self.dpath.cachereq_msg,  self.cachereq_msg  )
    connect( self.dpath.cacheresp_msg, self.cacheresp_msg )
    connect( self.dpath.memreq_msg,    self.memreq_msg    )
    connect( self.dpath.memresp_msg,   self.memresp_msg   )

    # Connect control signals (ctrl -> dpath)

    connect( self.ctrl.cachereq_en,    self.dpath.cachereq_en    )
    connect( self.ctrl.memreq_type,    self.dpath.memreq_type    )
    connect( self.ctrl.search_do,      self.dpath.search_do      )
    connect( self.ctrl.write_do,       self.dpath.write_do       )
    connect( self.ctrl.validate_do,    self.dpath.validate_do    )
    connect( self.ctrl.invalidate_do,  self.dpath.invalidate_do  )
    connect( self.ctrl.clean_do,       self.dpath.clean_do       )
    connect( self.ctrl.dirty_do,       self.dpath.dirty_do       )
    connect( self.ctrl.data_array_en,  self.dpath.data_array_en  )
    connect( self.ctrl.data_array_wen, self.dpath.data_array_wen )
    connect( self.ctrl.is_refill,      self.dpath.is_refill      )

    # Connect status signals (ctrl <- dpath)

    connect( self.ctrl.cachereq_type,      self.dpath.cachereq_type      )
    connect( self.ctrl.search_match,       self.dpath.search_match       )
    connect( self.ctrl.search_match_dirty, self.dpath.search_match_dirty )
