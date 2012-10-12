#=========================================================================
# DirectedMappedWriteBackCacheTagArray
#=========================================================================
# Directed Mapped Cache Tag Array. Each entry in the Tag Array has a valid
# and dirty bit along with the tag contents. Tag Array is modeled using a
# method interfaces. Tag Array provides a search, write method which
# perform actions on the tag contents. It also provides validate /
# invalidate which operate on the valid bit and clean / dirty methods which
# operate on the dirty bit.

from   pymtl import *
import pmlib

import math

from   SRAMs import SRAM1r1w
from   RAMs  import RAM_rst_1r1w

#-------------------------------------------------------------------------
# DirectMappedWriteBackCacheTagArrayCtrl
#-------------------------------------------------------------------------

class DirectMappedWriteBackCacheTagArrayCtrl (Model):

  def __init__( self, num_entries ):

    # address bits

    self.addr_nbits = int( math.ceil( math.log( num_entries, 2 ) ) )

    #---------------------------------------------------------------------
    # Interface Ports
    #---------------------------------------------------------------------

    # Search Method : enable search and tag search pointer

    self.search_do       = InPort  ( 1 )
    self.search_ptr      = InPort  ( self.addr_nbits )

    # Write Method : enable write and tag write pointer

    self.write_do        = InPort  ( 1 )
    self.write_ptr       = InPort  ( self.addr_nbits )

    # Validate Method : enable validate and pointer to validate tag entry

    self.validate_do     = InPort  ( 1 )
    self.validate_ptr    = InPort  ( self.addr_nbits )

    # Invalidate Method : enable invalidate and pointer to invalidate tag
    # entry

    self.invalidate_do   = InPort  ( 1 )
    self.invalidate_ptr  = InPort  ( self.addr_nbits )

    # Clean Method : enable clean and pointer to clean tag entry

    self.clean_do        = InPort  ( 1 )
    self.clean_ptr       = InPort  ( self.addr_nbits )

    # Dirty Method : enable dirty and pointer to dirty tag entry

    self.dirty_do        = InPort  ( 1 )
    self.dirty_ptr       = InPort  ( self.addr_nbits )

    # Control Signals (ctrl -> dpath)

    self.ctrl_tag_en     = OutPort ( 1 )
    self.ctrl_tag_wen    = OutPort ( 1 )
    self.ctrl_tag_ptr    = OutPort ( self.addr_nbits )

    self.ctrl_valid_wen  = OutPort ( 1 )
    self.ctrl_valid_next = OutPort ( 1 )
    self.ctrl_valid_ptr  = OutPort ( self.addr_nbits )

    self.ctrl_dirty_wen  = OutPort ( 1 )
    self.ctrl_dirty_next = OutPort ( 1 )
    self.ctrl_dirty_ptr  = OutPort ( self.addr_nbits )

    # Temporary Wires

    self.tag_sel        = Wire ( 2 )

    connect( self.tag_sel[0],      self.search_do     )
    connect( self.tag_sel[1],      self.write_do      )

    self.valid_sel   = Wire ( 2 )

    connect( self.valid_sel[0],    self.validate_do   )
    connect( self.valid_sel[1],    self.invalidate_do )

    self.dirty_sel      = Wire ( 2 )

    connect( self.dirty_sel[0],    self.clean_do      )
    connect( self.dirty_sel[1],    self.dirty_do      )

  #-----------------------------------------------------------------------
  # Utility Functions
  #-----------------------------------------------------------------------

  def t( self, en, wen, ptr ):

    tag_cs = Bits( self.addr_nbits + 2 )

    tag_cs[ 0                   : self.addr_nbits     ] = ptr
    tag_cs[ self.addr_nbits     : self.addr_nbits + 1 ] = wen
    tag_cs[ self.addr_nbits + 1 : self.addr_nbits + 2 ] = en

    return tag_cs

  def v( self, wen, data, ptr ):

    valid_cs = Bits( self.addr_nbits + 2 )

    valid_cs[ 0                   : self.addr_nbits     ] = ptr
    valid_cs[ self.addr_nbits     : self.addr_nbits + 1 ] = data
    valid_cs[ self.addr_nbits + 1 : self.addr_nbits + 2 ] = wen

    return valid_cs

  def d( self, wen, data, ptr ):

    dirty_cs = Bits( self.addr_nbits + 2 )

    dirty_cs[ 0                   : self.addr_nbits     ] = ptr
    dirty_cs[ self.addr_nbits     : self.addr_nbits + 1 ] = data
    dirty_cs[ self.addr_nbits + 1 : self.addr_nbits + 2 ] = wen

    return dirty_cs

  #-----------------------------------------------------------------------
  # Combinational Logic
  #-----------------------------------------------------------------------

  @combinational
  def comb( self ):

    # Local Constants

    n              = 0
    y              = 1

    # Method Encodings

    m_none         = 0b00

    m_search       = 0b01
    m_write        = 0b10

    m_validate     = 0b01
    m_invalidate   = 0b10

    m_clean        = 0b01
    m_dirty        = 0b10

    # output table for tag methods

    t_sel = self.tag_sel.value # Helper Signal
    t     = self.t             # Helper Function

    #                              tag tag tag
    #                              en  wen ptr
    if   t_sel == m_none  :t_cs=t( n,  n,  0                     )
    elif t_sel == m_search:t_cs=t( y,  n,  self.search_ptr.value )
    elif t_sel == m_write :t_cs=t( y,  y,  self.write_ptr.value  )
    else:
      assert False

    # output table for valid bit methods

    v_sel = self.valid_sel.value # Helper Signal
    v     = self.v               # Helper Function

    #                                  val val  val
    #                                  wen next ptr
    if   v_sel == m_none      :v_cs=v( n,  n,   0                         )
    elif v_sel == m_validate  :v_cs=v( y,  y,   self.validate_ptr.value   )
    elif v_sel == m_invalidate:v_cs=v( y,  n,   self.invalidate_ptr.value )
    else:
      assert False

    # output table for dirty bit methods

    d_sel = self.dirty_sel.value # Helper Signal
    d     = self.d               # Helper Function

    #                             dirty dirty dirty
    #                             wen   next  ptr
    if   d_sel == m_none :d_cs=d( n,    n,    0                    )
    elif d_sel == m_clean:d_cs=d( y,    n,    self.clean_ptr.value )
    elif d_sel == m_dirty:d_cs=d( y,    y,    self.dirty_ptr.value )
    else:
      assert False

    # Outputs

    self.ctrl_tag_ptr.value = t_cs[ 0                   : self.addr_nbits     ]
    self.ctrl_tag_wen.value = t_cs[ self.addr_nbits     : self.addr_nbits + 1 ]
    self.ctrl_tag_en.value  = t_cs[ self.addr_nbits + 1 : self.addr_nbits + 2 ]

    # give precedence to search method

    if self.search_do.value:
      self.ctrl_valid_ptr.value = t_cs[ 0 : self.addr_nbits ]
    else:
      self.ctrl_valid_ptr.value = v_cs[ 0 : self.addr_nbits ]
    self.ctrl_valid_next.value  = v_cs[ self.addr_nbits     : self.addr_nbits + 1 ]
    self.ctrl_valid_wen.value   = v_cs[ self.addr_nbits + 1 : self.addr_nbits + 2 ]

    # give precedence to search method

    if self.search_do.value:
      self.ctrl_dirty_ptr.value = t_cs[ 0 : self.addr_nbits ]
    else:
      self.ctrl_dirty_ptr.value = d_cs[ 0 : self.addr_nbits ]
    self.ctrl_dirty_next.value  = d_cs[ self.addr_nbits     : self.addr_nbits + 1 ]
    self.ctrl_dirty_wen.value   = d_cs[ self.addr_nbits + 1 : self.addr_nbits + 2 ]

#-------------------------------------------------------------------------
# DirectMappedWriteBackCacheTagArrayDpath
#-------------------------------------------------------------------------

# SearchMatch Model

class SearchMatch (Model):

  def __init__( self, tag_nbits ):

    self.valid      = InPort  ( 1 )
    self.tag_in     = InPort  ( tag_nbits )
    self.tag_rdata  = InPort  ( tag_nbits )

    self.match      = OutPort ( 1 )

  @combinational
  def comb( self ):

    self.match.value = \
      self.valid.value & ( self.tag_in.value == self.tag_rdata.value )

# DirectMappedWriteBackCacheTagArrayDpath Model

class DirectMappedWriteBackCacheTagArrayDpath (Model):

  def __init__( self, num_entries, tag_nbits ):

    # address bits

    addr_nbits  = int( math.ceil( math.log( num_entries, 2 ) ) )

    # number of bytes

    num_bytes = ( tag_nbits + 7 ) / 8

    #---------------------------------------------------------------------
    # Interface Ports
    #---------------------------------------------------------------------

    # Search Method : search tag

    self.search_tag         = InPort  ( tag_nbits )

    # Write Method  : write tag

    self.write_tag          = InPort  ( tag_nbits )

    # Outputs

    self.search_match       = OutPort ( 1 )
    self.search_match_dirty = OutPort ( 1 )
    self.search_match_tag   = OutPort ( tag_nbits )

    # Control Signals (ctrl -> dpath)

    self.ctrl_tag_en        = InPort  ( 1 )
    self.ctrl_tag_wen       = InPort  ( 1 )
    self.ctrl_tag_ptr       = InPort  ( addr_nbits )

    self.ctrl_valid_wen     = InPort  ( 1 )
    self.ctrl_valid_next    = InPort  ( 1 )
    self.ctrl_valid_ptr     = InPort  ( addr_nbits )

    self.ctrl_dirty_wen     = InPort  ( 1 )
    self.ctrl_dirty_next    = InPort  ( 1 )
    self.ctrl_dirty_ptr     = InPort  ( addr_nbits )

    #---------------------------------------------------------------------
    # Datapath
    #---------------------------------------------------------------------

    # valid bits

    self.valid_bits = RAM_rst_1r1w( num_entries,
                                    1,
                                    reset_value = 0 )

    connect( self.valid_bits.wen,   self.ctrl_valid_wen  )
    connect( self.valid_bits.wdata, self.ctrl_valid_next )
    connect( self.valid_bits.waddr, self.ctrl_valid_ptr  )
    connect( self.valid_bits.raddr, self.ctrl_valid_ptr  )

    # dirty bits

    self.dirty_bits = RAM_rst_1r1w( num_entries,
                                    1,
                                    reset_value = 0 )

    connect( self.dirty_bits.wen,   self.ctrl_dirty_wen  )
    connect( self.dirty_bits.wdata, self.ctrl_dirty_next )
    connect( self.dirty_bits.waddr, self.ctrl_dirty_ptr  )
    connect( self.dirty_bits.raddr, self.ctrl_dirty_ptr  )

    # tag array

    CONST_ALL_ONES = ( 1 << num_bytes ) - 1

    self.tag_mem = SRAM1r1w( num_entries,
                             tag_nbits )

    connect( self.tag_mem.en,         self.ctrl_tag_en  )
    connect( self.tag_mem.wen,        self.ctrl_tag_wen )
    connect( self.tag_mem.byte_en,    CONST_ALL_ONES    )
    connect( self.tag_mem.addr,       self.ctrl_tag_ptr )
    connect( self.tag_mem.write_data, self.write_tag    )

    # valid rdata register

    self.valid_rdata_reg = pmlib.regs.RegRst( 1, reset_value = 0 )

    connect( self.valid_rdata_reg.in_, self.valid_bits.rdata )

    # dirty rdata register

    self.dirty_rdata_reg = pmlib.regs.RegRst( 1, reset_value = 0 )

    connect( self.dirty_rdata_reg.in_, self.dirty_bits.rdata )

    # search tag register

    self.search_tag_reg = pmlib.regs.Reg( tag_nbits )

    connect( self.search_tag_reg.in_, self.search_tag )

    # search match logic

    self.smatch = SearchMatch( tag_nbits )

    connect( self.smatch.valid,     self.valid_rdata_reg.out )
    connect( self.smatch.tag_in,    self.search_tag_reg.out  )
    connect( self.smatch.tag_rdata, self.tag_mem.read_data   )

    # outputs

    connect( self.smatch.match,       self.search_match        )
    connect( self.search_match_dirty, self.dirty_rdata_reg.out )
    connect( self.search_match_tag,   self.tag_mem.read_data   )

#-------------------------------------------------------------------------
# DirectMappedWriteBackCacheTagArray
#-------------------------------------------------------------------------

class DirectMappedWriteBackCacheTagArray (Model):

  def __init__ ( self, num_entries = 16, tag_nbits = 26 ):

    # address bits

    addr_nbits = int( math.ceil( math.log( num_entries, 2 ) ) )

    #---------------------------------------------------------------------
    # Interface Ports
    #---------------------------------------------------------------------

    self.search_do          = InPort  ( 1 )
    self.search_ptr         = InPort  ( addr_nbits )
    self.search_tag         = InPort  ( tag_nbits  )
    self.search_match       = OutPort ( 1 )
    self.search_match_dirty = OutPort ( 1 )
    self.search_match_tag   = OutPort ( tag_nbits  )

    self.write_do           = InPort  ( 1 )
    self.write_ptr          = InPort  ( addr_nbits )
    self.write_tag          = InPort  ( tag_nbits  )

    self.validate_do        = InPort  ( 1 )
    self.validate_ptr       = InPort  ( addr_nbits )

    self.invalidate_do      = InPort  ( 1 )
    self.invalidate_ptr     = InPort  ( addr_nbits )

    self.clean_do           = InPort  ( 1 )
    self.clean_ptr          = InPort  ( addr_nbits )

    self.dirty_do           = InPort  ( 1 )
    self.dirty_ptr          = InPort  ( addr_nbits )

    #---------------------------------------------------------------------
    # Static elaboration
    #---------------------------------------------------------------------

    self.ctrl  = DirectMappedWriteBackCacheTagArrayCtrl( num_entries )
    self.dpath = DirectMappedWriteBackCacheTagArrayDpath( num_entries, tag_nbits )

    # Connect ctrl

    connect( self.ctrl.search_do,      self.search_do      )
    connect( self.ctrl.search_ptr,     self.search_ptr     )
    connect( self.ctrl.write_do,       self.write_do       )
    connect( self.ctrl.write_ptr,      self.write_ptr      )
    connect( self.ctrl.validate_do,    self.validate_do    )
    connect( self.ctrl.validate_ptr,   self.validate_ptr   )
    connect( self.ctrl.invalidate_do,  self.invalidate_do  )
    connect( self.ctrl.invalidate_ptr, self.invalidate_ptr )
    connect( self.ctrl.clean_do,       self.clean_do       )
    connect( self.ctrl.clean_ptr,      self.clean_ptr      )
    connect( self.ctrl.dirty_do,       self.dirty_do       )
    connect( self.ctrl.dirty_ptr,      self.dirty_ptr      )

    # Connect dpath

    connect( self.dpath.search_tag,         self.search_tag         )
    connect( self.dpath.search_match,       self.search_match       )
    connect( self.dpath.search_match_dirty, self.search_match_dirty )
    connect( self.dpath.search_match_tag,   self.search_match_tag   )
    connect( self.dpath.write_tag,          self.write_tag          )

    # Connect control signals (ctrl -> dpath)

    connect( self.ctrl.ctrl_tag_en,      self.dpath.ctrl_tag_en     )
    connect( self.ctrl.ctrl_tag_wen,     self.dpath.ctrl_tag_wen    )
    connect( self.ctrl.ctrl_tag_ptr,     self.dpath.ctrl_tag_ptr    )
    connect( self.ctrl.ctrl_valid_wen,   self.dpath.ctrl_valid_wen  )
    connect( self.ctrl.ctrl_valid_next,  self.dpath.ctrl_valid_next )
    connect( self.ctrl.ctrl_valid_ptr,   self.dpath.ctrl_valid_ptr  )
    connect( self.ctrl.ctrl_dirty_wen,   self.dpath.ctrl_dirty_wen  )
    connect( self.ctrl.ctrl_dirty_next,  self.dpath.ctrl_dirty_next )
    connect( self.ctrl.ctrl_dirty_ptr,   self.dpath.ctrl_dirty_ptr  )
