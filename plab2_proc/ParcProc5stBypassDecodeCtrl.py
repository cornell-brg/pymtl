#=========================================================================
# Lab 2 - ParcProc5stBypassDecodeCtrl
#=========================================================================

from pymtl import *

import ParcISA as isa

from DecodeInstType    import DecodeInstType

#-------------------------------------------------------------------------
# Constants
#-------------------------------------------------------------------------

# Control Signal Bus Width

CS_WIDTH = 30

# Control Signal Bus Definition

RS_EN        = slice(  0, 1  )
RS_RADDR     = slice(  1, 6  )
RT_EN        = slice(  6, 7  )
RT_RADDR     = slice(  7, 12 )
RF_WEN       = slice( 12, 13 )
RF_WADDR     = slice( 13, 18 )
OP0_MUX_SEL  = slice( 18, 20 )
OP1_MUX_SEL  = slice( 20, 22 )
ALU_FN       = slice( 22, 26 )
CPR_WEN      = slice( 26, 27 )
MEM_REQ_EN   = slice( 27, 28 )
MEM_REQ_TYPE = slice( 28, 29 )
WB_MUX_SEL   = slice( 29, 30 )

# Control Signal Value Encoding

X        =  0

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

RD0_RF   =  0
RD0_16   =  1
RD0_0    =  2

RD1_RF   =  0
RD1_ZEXT =  1
RD1_SEXT =  2
RD1_PC4  =  3

MEM_EN   =  1

MEM_LW   =  0
MEM_SW   =  1

WR_ALU   =  0
WR_MEM   =  1

PC_PC4   =  0
PC_BR    =  1
PC_JAL   =  2
PC_JR    =  3

#-------------------------------------------------------------------------
# Control Signal Decoder
#-------------------------------------------------------------------------

class ParcProc5stBypassDecodeCtrl( Model ):

  def __init__( self ):

    # Interface Ports

    self.inst_bits  = InPort  ( 32 )

    self.cs         = OutPort ( 30 )
    self.inst       = OutPort ( 8  )

    # Static Elaboration

    self.inst_type = DecodeInstType()

    connect( self.inst_type.in_, self.inst_bits )
    connect( self.inst_type.out, self.inst      )

  @combinational
  def comb_logic( self ):

    # NOP
    if   self.inst_type.out.value == isa.NOP:

      self.cs[RS_EN].value        = X
      self.cs[RS_RADDR].value     = X
      self.cs[RT_EN].value        = X
      self.cs[RT_RADDR].value     = X
      self.cs[RF_WEN].value       = X
      self.cs[RF_WADDR].value     = X
      self.cs[OP0_MUX_SEL].value  = X
      self.cs[OP1_MUX_SEL].value  = X
      self.cs[ALU_FN].value       = X
      self.cs[CPR_WEN].value      = X
      self.cs[MEM_REQ_EN].value   = X
      self.cs[MEM_REQ_TYPE].value = X
      self.cs[WB_MUX_SEL].value   = X

    # ADDIU
    elif self.inst_type.out.value == isa.ADDIU:

      self.cs[RS_EN].value        = 1
      self.cs[RS_RADDR].value     = self.inst_bits[ isa.RS ].value
      self.cs[RT_EN].value        = X
      self.cs[RT_RADDR].value     = X
      self.cs[RF_WEN].value       = 1
      self.cs[RF_WADDR].value     = self.inst_bits[ isa.RT ].value
      self.cs[OP0_MUX_SEL].value  = RD0_RF
      self.cs[OP1_MUX_SEL].value  = RD1_SEXT
      self.cs[ALU_FN].value       = ALU_ADD
      self.cs[CPR_WEN].value      = X
      self.cs[MEM_REQ_EN].value   = X
      self.cs[MEM_REQ_TYPE].value = X
      self.cs[WB_MUX_SEL].value   = WR_ALU

    # ORI
    elif self.inst_type.out.value == isa.ORI:

      self.cs[RS_EN].value        = 1
      self.cs[RS_RADDR].value     = self.inst_bits[ isa.RS ].value
      self.cs[RT_EN].value        = X
      self.cs[RT_RADDR].value     = X
      self.cs[RF_WEN].value       = 1
      self.cs[RF_WADDR].value     = self.inst_bits[ isa.RT ].value
      self.cs[OP0_MUX_SEL].value  = RD0_RF
      self.cs[OP1_MUX_SEL].value  = RD1_ZEXT
      self.cs[ALU_FN].value       = ALU_OR
      self.cs[CPR_WEN].value      = X
      self.cs[MEM_REQ_EN].value   = X
      self.cs[MEM_REQ_TYPE].value = X
      self.cs[WB_MUX_SEL].value   = WR_ALU

    # LUI
    elif self.inst_type.out.value == isa.LUI:

      self.cs[RS_EN].value        = 1
      self.cs[RS_RADDR].value     = self.inst_bits[ isa.RS ].value
      self.cs[RT_EN].value        = X
      self.cs[RT_RADDR].value     = X
      self.cs[RF_WEN].value       = 1
      self.cs[RF_WADDR].value     = self.inst_bits[ isa.RT ].value
      self.cs[OP0_MUX_SEL].value  = RD0_16
      self.cs[OP1_MUX_SEL].value  = RD1_ZEXT
      self.cs[ALU_FN].value       = ALU_SLL
      self.cs[CPR_WEN].value      = X
      self.cs[MEM_REQ_EN].value   = X
      self.cs[MEM_REQ_TYPE].value = X
      self.cs[WB_MUX_SEL].value   = WR_ALU

    # ADDU
    elif self.inst_type.out.value == isa.ADDU:

      self.cs[RS_EN].value        = 1
      self.cs[RS_RADDR].value     = self.inst_bits[ isa.RS ].value
      self.cs[RT_EN].value        = 1
      self.cs[RT_RADDR].value     = self.inst_bits[ isa.RT ].value
      self.cs[RF_WEN].value       = 1
      self.cs[RF_WADDR].value     = self.inst_bits[ isa.RD ].value
      self.cs[OP0_MUX_SEL].value  = RD0_RF
      self.cs[OP1_MUX_SEL].value  = RD1_RF
      self.cs[ALU_FN].value       = ALU_ADD
      self.cs[CPR_WEN].value      = X
      self.cs[MEM_REQ_EN].value   = X
      self.cs[MEM_REQ_TYPE].value = X
      self.cs[WB_MUX_SEL].value   = WR_ALU

    # MTC0
    elif self.inst_type.out.value == isa.MTC0:

      self.cs[RS_EN].value        = X
      self.cs[RS_RADDR].value     = X
      self.cs[RT_EN].value        = 1
      self.cs[RT_RADDR].value     = self.inst_bits[ isa.RT ].value
      self.cs[RF_WEN].value       = X
      self.cs[RF_WADDR].value     = X
      self.cs[OP0_MUX_SEL].value  = RD0_0
      self.cs[OP1_MUX_SEL].value  = RD1_RF
      self.cs[ALU_FN].value       = ALU_ADD
      self.cs[CPR_WEN].value      = 1
      self.cs[MEM_REQ_EN].value   = X
      self.cs[MEM_REQ_TYPE].value = X
      self.cs[WB_MUX_SEL].value   = WR_ALU

    # LW
    elif self.inst_type.out.value == isa.LW:

      self.cs[RS_EN].value        = 1
      self.cs[RS_RADDR].value     = self.inst_bits[ isa.RS ].value
      self.cs[RT_EN].value        = X
      self.cs[RT_RADDR].value     = X
      self.cs[RF_WEN].value       = 1
      self.cs[RF_WADDR].value     = self.inst_bits[ isa.RT ].value
      self.cs[OP0_MUX_SEL].value  = RD0_RF
      self.cs[OP1_MUX_SEL].value  = RD1_SEXT
      self.cs[ALU_FN].value       = ALU_ADD
      self.cs[CPR_WEN].value      = X
      self.cs[MEM_REQ_EN].value   = MEM_EN
      self.cs[MEM_REQ_TYPE].value = MEM_LW
      self.cs[WB_MUX_SEL].value   = WR_MEM

    # SW
    elif self.inst_type.out.value == isa.SW:

      self.cs[RS_EN].value        = 1
      self.cs[RS_RADDR].value     = self.inst_bits[ isa.RS ].value
      self.cs[RT_EN].value        = 1
      self.cs[RT_RADDR].value     = self.inst_bits[ isa.RT ].value
      self.cs[RF_WEN].value       = X
      self.cs[RF_WADDR].value     = X
      self.cs[OP0_MUX_SEL].value  = RD0_RF
      self.cs[OP1_MUX_SEL].value  = RD1_SEXT
      self.cs[ALU_FN].value       = ALU_ADD
      self.cs[CPR_WEN].value      = X
      self.cs[MEM_REQ_EN].value   = MEM_EN
      self.cs[MEM_REQ_TYPE].value = MEM_SW
      self.cs[WB_MUX_SEL].value   = X

    # BNE
    elif self.inst_type.out.value == isa.BNE:

      self.cs[RS_EN].value        = 1
      self.cs[RS_RADDR].value     = self.inst_bits[ isa.RS ].value
      self.cs[RT_EN].value        = 1
      self.cs[RT_RADDR].value     = self.inst_bits[ isa.RT ].value
      self.cs[RF_WEN].value       = X
      self.cs[RF_WADDR].value     = X
      self.cs[OP0_MUX_SEL].value  = RD0_RF
      self.cs[OP1_MUX_SEL].value  = RD1_RF
      self.cs[ALU_FN].value       = ALU_SUB
      self.cs[CPR_WEN].value      = X
      self.cs[MEM_REQ_EN].value   = X
      self.cs[MEM_REQ_TYPE].value = X
      self.cs[WB_MUX_SEL].value   = X

    # JAL
    elif self.inst_type.out.value == isa.JAL:

      self.cs[RS_EN].value        = X
      self.cs[RS_RADDR].value     = X
      self.cs[RT_EN].value        = X
      self.cs[RT_RADDR].value     = X
      self.cs[RF_WEN].value       = 1
      self.cs[RF_WADDR].value     = 31
      self.cs[OP0_MUX_SEL].value  = RD0_0
      self.cs[OP1_MUX_SEL].value  = RD1_PC4
      self.cs[ALU_FN].value       = X
      self.cs[CPR_WEN].value      = X
      self.cs[MEM_REQ_EN].value   = X
      self.cs[MEM_REQ_TYPE].value = X
      self.cs[WB_MUX_SEL].value   = WR_ALU

    # JR
    elif self.inst_type.out.value == isa.JR:

      self.cs[RS_EN].value        = 1
      self.cs[RS_RADDR].value     = self.inst_bits[ isa.RS ].value
      self.cs[RT_EN].value        = X
      self.cs[RT_RADDR].value     = X
      self.cs[RF_WEN].value       = X
      self.cs[RF_WADDR].value     = X
      self.cs[OP0_MUX_SEL].value  = X
      self.cs[OP1_MUX_SEL].value  = X
      self.cs[ALU_FN].value       = X
      self.cs[CPR_WEN].value      = X
      self.cs[MEM_REQ_EN].value   = X
      self.cs[MEM_REQ_TYPE].value = X
      self.cs[WB_MUX_SEL].value   = X


    # Unsupported Inst Type
    else:
      assert False
