#=========================================================================
# DirectedMappedCacheTagArray
#=========================================================================
# Directed Mapped Cache Tag Array

from   pymtl import *
import pmlib

import math

from   SRAMs import SRAM1r1w
from   RAMs  import RAM_rst_1r1w

#-------------------------------------------------------------------------
# DirectMappedCacheTagArrayCtrl
#-------------------------------------------------------------------------

class DirectMappedCacheTagArrayCtrl (Model):

  def __init__( self, p_num_entries = 16 ):

    c_addr_sz            = int( math.ceil( math.log( p_num_entries, 2 ) ) )

    self.search_do       = InPort  ( 1 )
    self.search_ptr      = InPort  ( c_addr_sz )

    self.write_do        = InPort  ( 1 )
    self.write_ptr       = InPort  ( c_addr_sz )

    self.validate_do     = InPort  ( 1 )
    self.validate_ptr    = InPort  ( c_addr_sz )

    self.invalidate_do   = InPort  ( 1 )
    self.invalidate_ptr  = InPort  ( c_addr_sz )

    self.clean_do        = InPort  ( 1 )
    self.clean_ptr       = InPort  ( c_addr_sz )

    self.dirty_do        = InPort  ( 1 )
    self.dirty_ptr       = InPort  ( c_addr_sz )

    self.ctrl_tag_en     = OutPort ( 1 )
    self.ctrl_tag_wen    = OutPort ( 1 )
    self.ctrl_tag_ptr    = OutPort ( c_addr_sz )

    self.ctrl_valid_wen  = OutPort ( 1 )
    self.ctrl_valid_next = OutPort ( 1 )
    self.ctrl_valid_ptr  = OutPort ( c_addr_sz )

    self.ctrl_dirty_wen  = OutPort ( 1 )
    self.ctrl_dirty_next = OutPort ( 1 )
    self.ctrl_dirty_ptr  = OutPort ( c_addr_sz )

    self.n              = 0
    self.y              = 1

    self.m_none         = 0b00

    self.m_search       = 0b01
    self.m_write        = 0b10

    self.m_validate     = 0b01
    self.m_invalidate   = 0b10

    self.m_clean        = 0b01
    self.m_dirty        = 0b10

    self.tag_sel        = Wire ( 2 )

    connect( self.tag_sel[0],      self.search_do     )
    connect( self.tag_sel[1],      self.write_do      )

    self.valid_sel   = Wire ( 2 )

    connect( self.valid_sel[0],    self.validate_do   )
    connect( self.valid_sel[1],    self.invalidate_do )

    self.dirty_sel      = Wire ( 2 )

    connect( self.dirty_sel[0],    self.clean_do      )
    connect( self.dirty_sel[1],    self.dirty_do      )

  @combinational
  def comb( self ):

    tag_sel = self.tag_sel.value

    if   tag_sel == self.m_none   :
      self.ctrl_tag_en.value  = self.n
      self.ctrl_tag_wen.value = self.n
      self.ctrl_tag_ptr.value = 0
    elif tag_sel == self.m_search :
      self.ctrl_tag_en.value  = self.y
      self.ctrl_tag_wen.value = self.n
      self.ctrl_tag_ptr.value = self.search_ptr.value
    elif tag_sel == self.m_write  :
      self.ctrl_tag_en.value  = self.y
      self.ctrl_tag_wen.value = self.y
      self.ctrl_tag_ptr.value = self.write_ptr.value
    else                          : assert False

    valid_sel = self.valid_sel.value

    if   valid_sel == self.m_none       :
      self.ctrl_valid_wen.value  = self.n
      self.ctrl_valid_next.value = self.n
      # Give precedence to search method
      if self.search_do.value:
        self.ctrl_valid_ptr.value = self.search_ptr.value
      else:
        self.ctrl_valid_ptr.value = 0
    elif valid_sel == self.m_validate   :
      self.ctrl_valid_wen.value  = self.y
      self.ctrl_valid_next.value = self.y
      # Give precedence to search method
      if self.search_do.value:
        self.ctrl_valid_ptr.value = self.search_ptr.value
      else:
        self.ctrl_valid_ptr.value = self.validate_ptr.value
    elif valid_sel == self.m_invalidate :
      self.ctrl_valid_wen.value  = self.y
      self.ctrl_valid_next.value = self.n
      # Give precedence to search method
      if self.search_do.value:
        self.ctrl_valid_ptr.value = self.search_ptr.value
      else:
        self.ctrl_valid_ptr.value = self.invalidate_ptr.value
    else                                : assert False

    dirty_sel = self.dirty_sel.value

    if   dirty_sel == self.m_none  :
      self.ctrl_dirty_wen.value  = self.n
      self.ctrl_dirty_next.value = self.n
      # Give precedence to search method
      if self.search_do.value:
        self.ctrl_dirty_ptr.value = self.search_ptr.value
      else:
        self.ctrl_dirty_ptr.value = 0
    elif dirty_sel == self.m_clean :
      self.ctrl_dirty_wen.value  = self.y
      self.ctrl_dirty_next.value = self.n
      # Give precedence to search method
      if self.search_do.value:
        self.ctrl_dirty_ptr.value = self.search_ptr.value
      else:
        self.ctrl_dirty_ptr.value = self.clean_ptr.value
    elif dirty_sel == self.m_dirty :
      self.ctrl_dirty_wen.value  = self.y
      self.ctrl_dirty_next.value = self.y
      # Give precedence to search method
      if self.search_do.value:
        self.ctrl_dirty_ptr.value = self.search_ptr.value
      else:
        self.ctrl_dirty_ptr.value = self.dirty_ptr.value
    else                           : assert False

#-------------------------------------------------------------------------
# DirectMappedCacheTagArrayDpath
#-------------------------------------------------------------------------

class SearchMatch (Model):

  def __init__( self, p_tag_sz ):

    self.valid      = InPort  ( 1 )
    self.tag_in     = InPort  ( p_tag_sz )
    self.tag_rdata  = InPort  ( p_tag_sz )

    self.match      = OutPort ( 1 )

  @combinational
  def comb( self ):

    self.match.value = \
      self.valid.value & ( self.tag_in.value == self.tag_rdata.value )

class DirectMappedCacheTagArrayDpath (Model):

  def __init__( self, p_num_entries = 16, p_tag_sz = 26 ):

    c_addr_sz               = int( math.ceil( math.log( p_num_entries, 2 ) ) )
    c_num_bytes             = ( p_tag_sz + 7 ) / 8

    self.search_tag         = InPort  ( p_tag_sz )
    self.search_match       = OutPort ( 1 )
    self.search_match_dirty = OutPort ( 1 )
    self.search_match_tag   = OutPort ( p_tag_sz )

    self.write_tag          = InPort  ( p_tag_sz )

    self.ctrl_tag_en        = InPort  ( 1 )
    self.ctrl_tag_wen       = InPort  ( 1 )
    self.ctrl_tag_ptr       = InPort  ( c_addr_sz )

    self.ctrl_valid_wen     = InPort  ( 1 )
    self.ctrl_valid_next    = InPort  ( 1 )
    self.ctrl_valid_ptr     = InPort  ( c_addr_sz )

    self.ctrl_dirty_wen     = InPort  ( 1 )
    self.ctrl_dirty_next    = InPort  ( 1 )
    self.ctrl_dirty_ptr     = InPort  ( c_addr_sz )

    self.valid_mem = RAM_rst_1r1w( nentries = p_num_entries,
                                   data_sz = 1,
                                   reset_value = 0 )

    connect( self.valid_mem.wen,   self.ctrl_valid_wen  )
    connect( self.valid_mem.wdata, self.ctrl_valid_next )
    connect( self.valid_mem.waddr, self.ctrl_valid_ptr  )
    connect( self.valid_mem.raddr, self.ctrl_valid_ptr  )

    self.dirty_mem = RAM_rst_1r1w( nentries = p_num_entries,
                                   data_sz = 1,
                                   reset_value = 0 )


    connect( self.dirty_mem.wen,   self.ctrl_dirty_wen  )
    connect( self.dirty_mem.wdata, self.ctrl_dirty_next )
    connect( self.dirty_mem.waddr, self.ctrl_dirty_ptr  )
    connect( self.dirty_mem.raddr, self.ctrl_dirty_ptr  )

    CONST_ALL_ONES = ( 1 << c_num_bytes ) - 1

    self.tag_mem = SRAM1r1w( p_num_entries,
                             p_tag_sz )

    connect( self.tag_mem.en,         self.ctrl_tag_en  )
    connect( self.tag_mem.wen,        self.ctrl_tag_wen )
    connect( self.tag_mem.byte_en,    CONST_ALL_ONES    )
    connect( self.tag_mem.addr,       self.ctrl_tag_ptr )
    connect( self.tag_mem.write_data, self.write_tag    )


    self.valid_rdata_reg = pmlib.regs.Reg( 1 )

    connect( self.valid_rdata_reg.in_, self.valid_mem.rdata )

    self.dirty_rdata_reg = pmlib.regs.Reg( 1 )

    connect( self.dirty_rdata_reg.in_, self.dirty_mem.rdata )

    self.search_tag_reg = pmlib.regs.Reg( p_tag_sz )

    connect( self.search_tag_reg.in_, self.search_tag )

    # Outputs

    connect( self.search_match_dirty, self.dirty_rdata_reg.out )
    connect( self.search_match_tag,   self.tag_mem.read_data   )

    self.smatch = SearchMatch( p_tag_sz )

    connect( self.smatch.valid,     self.valid_rdata_reg.out )
    connect( self.smatch.tag_in,    self.search_tag_reg.out  )
    connect( self.smatch.tag_rdata, self.tag_mem.read_data   )

    connect( self.smatch.match,     self.search_match        )

#-------------------------------------------------------------------------
# DirectMappedCacheTagArray
#-------------------------------------------------------------------------

class DirectMappedCacheTagArray (Model):

  def __init__ ( self, p_num_entries = 16, p_tag_sz = 26 ):

    c_addr_sz = int( math.ceil( math.log( p_num_entries, 2 ) ) )

    self.search_do          = InPort  ( 1 )
    self.search_ptr         = InPort  ( c_addr_sz )
    self.search_tag         = InPort  ( p_tag_sz  )
    self.search_match       = OutPort ( 1 )
    self.search_match_dirty = OutPort ( 1 )
    self.search_match_tag   = OutPort ( p_tag_sz  )

    self.write_do           = InPort  ( 1 )
    self.write_ptr          = InPort  ( c_addr_sz )
    self.write_tag          = InPort  ( p_tag_sz  )

    self.validate_do        = InPort  ( 1 )
    self.validate_ptr       = InPort  ( c_addr_sz )

    self.invalidate_do      = InPort  ( 1 )
    self.invalidate_ptr     = InPort  ( c_addr_sz )

    self.clean_do           = InPort  ( 1 )
    self.clean_ptr          = InPort  ( c_addr_sz )

    self.dirty_do           = InPort  ( 1 )
    self.dirty_ptr          = InPort  ( c_addr_sz )


    self.ctrl = DirectMappedCacheTagArrayCtrl( p_num_entries )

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

    self.dpath = DirectMappedCacheTagArrayDpath( p_num_entries, p_tag_sz )

    connect( self.dpath.search_tag,         self.search_tag         )
    connect( self.dpath.search_match,       self.search_match       )
    connect( self.dpath.search_match_dirty, self.search_match_dirty )
    connect( self.dpath.search_match_tag,   self.search_match_tag   )
    connect( self.dpath.write_tag,          self.write_tag          )

    connect( self.ctrl.ctrl_tag_en,      self.dpath.ctrl_tag_en     )
    connect( self.ctrl.ctrl_tag_wen,     self.dpath.ctrl_tag_wen    )
    connect( self.ctrl.ctrl_tag_ptr,     self.dpath.ctrl_tag_ptr    )
    connect( self.ctrl.ctrl_valid_wen,   self.dpath.ctrl_valid_wen  )
    connect( self.ctrl.ctrl_valid_next,  self.dpath.ctrl_valid_next )
    connect( self.ctrl.ctrl_valid_ptr,   self.dpath.ctrl_valid_ptr  )
    connect( self.ctrl.ctrl_dirty_wen,   self.dpath.ctrl_dirty_wen  )
    connect( self.ctrl.ctrl_dirty_next,  self.dpath.ctrl_dirty_next )
    connect( self.ctrl.ctrl_dirty_ptr,   self.dpath.ctrl_dirty_ptr  )
