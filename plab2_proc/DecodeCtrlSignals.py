#=========================================================================
# ParcV1 Control Signal Decoder
#=========================================================================

from pymtl import *

import ParcISA

class DecodeControlSignals( Model ):

  def __init__( self ):

    self.itype    = InPort(  8 )
    self.rd_addr0 = OutPort( 5 )
    self.rd_addr1 = OutPort( 5 )
    self.wr_en    = OutPort( 1 )
    self.wr_addr  = OutPort( 5 )
    self.alu_sel  = OutPort( 1 )

  @combinational
  def comb_logic( self ):
    if   self.itype.value == NOP:
      self.alu_sel.value  = 0
      self.rd_addr0.value = 0
      self.rd_addr1.value = 0
      self.wr_en.value    = 0
      self.wr_addr.value  = 0
    elif self.itype.value == ADDU:
      self.alu_sel.value  = 0
      self.rd_addr0.value = self.bits[ rs ].value
      self.rd_addr1.value = self.bits[ rt ].value
      self.wr_en.value    = 1
      self.wr_addr.value  = self.bits[ rd ].value
    elif self.itype.value == ADDIU:
      self.alu_sel.value  = 0
      self.rd_addr0.value = self.bits[ rs ].value
      self.rd_addr1.value = 0
      self.wr_en.value    = 1
      self.wr_addr.value  = self.bits[ rt ].value
    elif self.itype.value == ORI:
      self.alu_sel.value  = 1
      self.rd_addr0.value = self.bits[ rs ].value
      self.rd_addr1.value = 0
      self.wr_en.value    = 1
      self.wr_addr.value  = self.bits[ rt ].value
    #elif self.itype.value == LUI
    #elif self.itype.value == LW
    #elif self.itype.value == SW
    #elif self.itype.value == JAL
    #elif self.itype.value == JR
    #elif self.itype.value == BNE
