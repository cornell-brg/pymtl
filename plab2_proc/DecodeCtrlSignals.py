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

    self.inst_bits     = InPort( 32 )
    self.inst_type     = InPort(  8 )
    # Register File
    self.rd_addr0      = OutPort( 5 )
    self.rd_addr1      = OutPort( 5 )
    self.rf_wen        = OutPort( 1 )
    self.rf_waddr      = OutPort( 5 )
    # ALU
    self.alu_fn        = OutPort( 4 )
    # Muxes
    self.op0_mux_sel   = OutPort( 1 )
    self.op1_mux_sel   = OutPort( 2 )
    self.wb_mux_sel    = OutPort( 2 )
    # Mem
    self.mreq_type     = OutPort( 1 )
    # PC
    self.pc_mux_sel    = OutPort( 2 )
    # CP0
    self.cpr_wen       = OutPort( 1 )

  @combinational
  def comb_logic( self ):
    # NOP
    if   self.inst_type.value == isa.NOP:
      self.alu_fn.value       = X
      self.rd_addr0.value     = X
      self.rd_addr1.value     = X
      self.rf_wen.value       = X
      self.rf_waddr.value     = X
      self.op0_mux_sel.value  = X
      self.op1_mux_sel.value  = X
      self.wb_mux_sel.value   = X
      self.mreq_type.value    = X
      self.cpr_wen.value      = X
      self.pc_mux_sel.value   = PC_PC4

    # ADDU
    elif self.inst_type.value == isa.ADDU:
      self.alu_fn.value       = ALU_ADD
      self.rd_addr0.value     = self.inst_bits[ isa.RS ].value
      self.rd_addr1.value     = self.inst_bits[ isa.RT ].value
      self.rf_wen.value       = 1
      self.rf_waddr.value     = self.inst_bits[ isa.RD ].value
      self.op0_mux_sel.value  = RD0_RF
      self.op1_mux_sel.value  = RD1_RF
      self.wb_mux_sel.value   = WR_ALU
      self.mreq_type.value    = X
      self.cpr_wen.value      = 0
      self.pc_mux_sel.value   = PC_PC4

    # ADDIU
    elif self.inst_type.value == isa.ADDIU:
      self.alu_fn.value       = ALU_ADD
      self.rd_addr0.value     = self.inst_bits[ isa.RS ].value
      self.rd_addr1.value     = X
      self.rf_wen.value       = 1
      self.rf_waddr.value     = self.inst_bits[ isa.RT ].value
      self.op0_mux_sel.value  = RD0_RF
      self.op1_mux_sel.value  = RD1_SEXT
      self.wb_mux_sel.value   = WR_ALU
      self.mreq_type.value    = X
      self.cpr_wen.value      = 0
      self.pc_mux_sel.value   = PC_PC4

    # ORI
    elif self.inst_type.value == isa.ORI:
      self.alu_fn.value       = ALU_OR
      self.rd_addr0.value     = self.inst_bits[ isa.RS ].value
      self.rd_addr1.value     = X
      self.rf_wen.value       = 1
      self.rf_waddr.value     = self.inst_bits[ isa.RT ].value
      self.op0_mux_sel.value  = RD0_RF
      self.op1_mux_sel.value  = RD1_ZEXT
      self.wb_mux_sel.value   = WR_ALU
      self.mreq_type.value    = X
      self.cpr_wen.value      = 0
      self.pc_mux_sel.value   = PC_PC4

    # LUI
    elif self.inst_type.value == isa.LUI:
      self.alu_fn.value       = ALU_SLL
      self.rd_addr0.value     = self.inst_bits[ isa.RS ].value
      self.rd_addr1.value     = X
      self.rf_wen.value       = 1
      self.rf_waddr.value     = self.inst_bits[ isa.RT ].value
      self.op0_mux_sel.value  = RD0_16
      self.op1_mux_sel.value  = RD1_ZEXT
      self.wb_mux_sel.value   = WR_ALU
      self.mreq_type.value    = X
      self.cpr_wen.value      = 0
      self.pc_mux_sel.value   = PC_PC4

    # LW
    elif self.inst_type.value == isa.LW:
      self.alu_fn.value       = ALU_ADD
      self.rd_addr0.value     = self.inst_bits[ isa.RS ].value
      self.rd_addr1.value     = X
      self.rf_wen.value       = 1
      self.rf_waddr.value     = self.inst_bits[ isa.RT ].value
      self.op0_mux_sel.value  = RD0_RF
      self.op1_mux_sel.value  = RD1_SEXT
      self.wb_mux_sel.value   = WR_MEM
      self.mreq_type.value    = MEM_LW
      self.cpr_wen.value      = 0
      self.pc_mux_sel.value   = PC_PC4

    # SW
    elif self.inst_type.value == isa.SW:
      self.alu_fn.value       = ALU_ADD
      self.rd_addr0.value     = self.inst_bits[ isa.RS ].value
      self.rd_addr1.value     = self.inst_bits[ isa.RT ].value
      self.rf_wen.value       = 0
      self.rf_waddr.value     = X
      self.op0_mux_sel.value  = RD0_RF
      self.op1_mux_sel.value  = RD1_SEXT
      self.wb_mux_sel.value   = X
      self.mreq_type.value    = MEM_SW
      self.cpr_wen.value      = 0
      self.pc_mux_sel.value   = PC_PC4

    # BNE
    elif self.inst_type.value == isa.BNE:
      self.alu_fn.value       = ALU_SUB
      self.rd_addr0.value     = self.inst_bits[ isa.RS ].value
      self.rd_addr1.value     = self.inst_bits[ isa.RT ].value
      self.rf_wen.value       = 0
      self.rf_waddr.value     = X
      self.op0_mux_sel.value  = RD0_RF
      self.op1_mux_sel.value  = RD1_RF
      self.wb_mux_sel.value   = X
      self.mreq_type.value    = X
      self.cpr_wen.value      = 0
      self.pc_mux_sel.value   = PC_BR

    # JAL
    elif self.inst_type.value == isa.JAL:
      self.alu_fn.value       = X
      self.rd_addr0.value     = X
      self.rd_addr1.value     = X
      self.rf_wen.value       = 1
      self.rf_waddr.value     = 31
      self.op0_mux_sel.value  = X
      self.op1_mux_sel.value  = X
      self.wb_mux_sel.value   = WR_PC4
      self.mreq_type.value    = X
      self.cpr_wen.value      = 0
      self.pc_mux_sel.value   = PC_JAL

    # JR
    elif self.inst_type.value == isa.JR:
      self.alu_fn.value       = X
      self.rd_addr0.value     = self.inst_bits[ isa.RS ].value
      self.rd_addr1.value     = X
      self.rf_wen.value       = 0
      self.rf_waddr.value     = X
      self.op0_mux_sel.value  = RD0_RF
      self.op1_mux_sel.value  = X
      self.wb_mux_sel.value   = X
      self.mreq_type.value    = X
      self.cpr_wen.value      = 0
      self.pc_mux_sel.value   = PC_JR

    # MTC0
    elif self.inst_type.value == isa.MTC0:
      self.alu_fn.value       = X
      self.rd_addr0.value     = X
      self.rd_addr1.value     = self.inst_bits[ isa.RT ].value
      self.rf_wen.value       = 0
      self.rf_waddr.value     = X
      self.op0_mux_sel.value  = X
      self.op1_mux_sel.value  = RD1_RF
      self.wb_mux_sel.value   = X
      self.mreq_type.value    = X
      self.cpr_wen.value      = 1
      self.pc_mux_sel.value   = PC_PC4

    # Unsupported Inst Type
    else:
      assert False
