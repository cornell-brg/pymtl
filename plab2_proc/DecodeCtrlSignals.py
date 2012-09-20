#=========================================================================
# ParcV1 Control Signal Decoder
#=========================================================================

from pymtl import *

import ParcISA as isa

#-------------------------------------------------------------------------
# Constants
#-------------------------------------------------------------------------

X        = 0

ALU_ADD  =  0
ALU_SUB  =  1
ALU_OR   =  2
ALU_SLL  =  3
ALU_SLT  =  4
ALU_SLTU =  5
ALU_AND  =  6
ALU_XOR  =  7
ALU_NOR  =  8
ALU_SRL  =  9
ALU_SRA  = 10

RD0_RF   = 0
RD0_16   = 1

RD1_RF   = 0
RD1_ZEXT = 1
RD1_SEXT = 2

WR_ALU   = 0
WR_MEM   = 1
WR_PC4   = 2

MEM_LW   = 0
MEM_SW   = 1

PC_PC4   = 0
PC_BR    = 1
PC_JAL   = 2
PC_JR    = 3

#-------------------------------------------------------------------------
# Control Signal Decoder
#-------------------------------------------------------------------------

class DecodeCtrlSignals( Model ):

  def __init__( self ):

    self.inst_bits = InPort( 32 )
    self.inst_type = InPort(  8 )
    # Register File
    self.rd_addr0  = OutPort( 5 )
    self.rd_addr1  = OutPort( 5 )
    self.wr_en     = OutPort( 1 )
    self.wr_addr   = OutPort( 5 )
    # ALU
    self.alu_sel   = OutPort( 4 )
    # Muxes
    self.rd_mux0   = OutPort( 1 )
    self.rd_mux1   = OutPort( 2 )
    self.wr_mux    = OutPort( 2 )
    # Mem
    self.mreq_type = OutPort( 1 )
    # PC
    self.pc_mux    = OutPort( 2 )
    # CP0
    self.cp0_en    = OutPort( 1 )

  @combinational
  def comb_logic( self ):
    # NOP
    if   self.inst_type.value == isa.NOP:
      self.alu_sel.value   = X
      self.rd_addr0.value  = X
      self.rd_addr1.value  = X
      self.wr_en.value     = X
      self.wr_addr.value   = X
      self.rd_mux0.value   = X
      self.rd_mux1.value   = X
      self.wr_mux.value    = X
      self.mreq_type.value = X
      self.cp0_en.value          = X
      self.pc_mux.value    = PC_PC4

    # ADDU
    elif self.inst_type.value == isa.ADDU:
      self.alu_sel.value  = ALU_ADD
      self.rd_addr0.value = self.inst_bits[ isa.RS ].value
      self.rd_addr1.value = self.inst_bits[ isa.RT ].value
      self.wr_en.value    = 1
      self.wr_addr.value  = self.inst_bits[ isa.RD ].value
      self.rd_mux0.value  = RD0_RF
      self.rd_mux1.value  = RD1_RF
      self.wr_mux.value   = WR_ALU
      self.mreq_type.value = X
      self.cp0_en.value          = 0
      self.pc_mux.value    = PC_PC4

    # ADDIU
    elif self.inst_type.value == isa.ADDIU:
      self.alu_sel.value  = ALU_ADD
      self.rd_addr0.value = self.inst_bits[ isa.RS ].value
      self.rd_addr1.value = X
      self.wr_en.value    = 1
      self.wr_addr.value  = self.inst_bits[ isa.RT ].value
      self.rd_mux0.value  = RD0_RF
      self.rd_mux1.value  = RD1_SEXT
      self.wr_mux.value   = WR_ALU
      self.mreq_type.value = X
      self.cp0_en.value          = 0
      self.pc_mux.value    = PC_PC4

    # ORI
    elif self.inst_type.value == isa.ORI:
      self.alu_sel.value  = ALU_OR
      self.rd_addr0.value = self.inst_bits[ isa.RS ].value
      self.rd_addr1.value = X
      self.wr_en.value    = 1
      self.wr_addr.value  = self.inst_bits[ isa.RT ].value
      self.rd_mux0.value  = RD0_RF
      self.rd_mux1.value  = RD1_ZEXT
      self.wr_mux.value   = WR_ALU
      self.mreq_type.value = X
      self.cp0_en.value          = 0
      self.pc_mux.value    = PC_PC4

    # LUI
    elif self.inst_type.value == isa.LUI:
      self.alu_sel.value  = ALU_SLL
      self.rd_addr0.value = self.inst_bits[ isa.RS ].value
      self.rd_addr1.value = X
      self.wr_en.value    = 1
      self.wr_addr.value  = self.inst_bits[ isa.RT ].value
      self.rd_mux0.value  = RD0_16
      self.rd_mux1.value  = RD1_ZEXT
      self.wr_mux.value   = WR_ALU
      self.mreq_type.value = X
      self.cp0_en.value          = 0
      self.pc_mux.value    = PC_PC4

    # LW
    elif self.inst_type.value == isa.LW:
      self.alu_sel.value  = ALU_ADD
      self.rd_addr0.value = self.inst_bits[ isa.RS ].value
      self.rd_addr1.value = X
      self.wr_en.value    = 1
      self.wr_addr.value  = self.inst_bits[ isa.RT ].value
      self.rd_mux0.value  = RD0_RF
      self.rd_mux1.value  = RD1_SEXT
      self.wr_mux.value   = WR_MEM
      self.mreq_type.value = MEM_LW
      self.cp0_en.value          = 0
      self.pc_mux.value    = PC_PC4

    # SW
    elif self.inst_type.value == isa.SW:
      self.alu_sel.value  = ALU_ADD
      self.rd_addr0.value = self.inst_bits[ isa.RS ].value
      self.rd_addr1.value = self.inst_bits[ isa.RT ].value
      self.wr_en.value    = 0
      self.wr_addr.value  = X
      self.rd_mux0.value  = RD0_RF
      self.rd_mux1.value  = RD1_SEXT
      self.wr_mux.value   = X
      self.mreq_type.value = MEM_SW
      self.cp0_en.value          = 0
      self.pc_mux.value    = PC_PC4

    # BNE
    elif self.inst_type.value == isa.BNE:
      self.alu_sel.value  = ALU_SUB
      self.rd_addr0.value = self.inst_bits[ isa.RS ].value
      self.rd_addr1.value = self.inst_bits[ isa.RT ].value
      self.wr_en.value    = 0
      self.wr_addr.value  = X
      self.rd_mux0.value  = RD0_RF
      self.rd_mux1.value  = RD1_RF
      self.wr_mux.value   = X
      self.mreq_type.value = X
      self.cp0_en.value          = 0
      self.pc_mux.value    = PC_BR

    # JAL
    elif self.inst_type.value == isa.JAL:
      self.alu_sel.value  = X
      self.rd_addr0.value = X
      self.rd_addr1.value = X
      self.wr_en.value    = 1
      self.wr_addr.value  = 31
      self.rd_mux0.value  = X
      self.rd_mux1.value  = X
      self.wr_mux.value   = WR_PC4
      self.mreq_type.value = X
      self.cp0_en.value          = 0
      self.pc_mux.value    = PC_JAL

    # JR
    elif self.inst_type.value == isa.JR:
      self.alu_sel.value  = X
      self.rd_addr0.value = self.inst_bits[ isa.RS ].value
      self.rd_addr1.value = X
      self.wr_en.value    = 0
      self.wr_addr.value  = X
      self.rd_mux0.value  = RD0_RF
      self.rd_mux1.value  = X
      self.wr_mux.value   = X
      self.mreq_type.value = X
      self.cp0_en.value          = 0
      self.pc_mux.value    = PC_JR

    # MTC0
    elif self.inst_type.value == isa.MTC0:
      self.alu_sel.value  = X
      self.rd_addr0.value = X
      self.rd_addr1.value = self.inst_bits[ isa.RT ].value
      self.wr_en.value    = 0
      self.wr_addr.value  = X
      self.rd_mux0.value  = X
      self.rd_mux1.value  = RD1_RF
      self.wr_mux.value   = X
      self.mreq_type.value = X
      self.cp0_en.value          = 1
      self.pc_mux.value    = PC_PC4

    # Unsupported Inst Type
    else:
      assert False
