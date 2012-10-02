#=========================================================================
# Lab 2 - ParcProc5stStallDecodeCtrl
#=========================================================================

from pymtl import *

from ParcISA        import *
from DecodeInstType import DecodeInstType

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

x        =  0
y        =  1

alu_add  =  0
alu_sub  =  1
alu_or   =  2
alu_sll  =  3
alu_slt  =  4
alu_sltu =  5
alu_and  =  6
alu_xor  =  7
alu_nor  =  8
alu_srl  =  9
alu_sra  = 10
alu_and  = 11
alu_nor  = 12

rd0_rf   =  0
rd0_16   =  1
rd0_0    =  2
rd0_sh   =  3

rd1_rf   =  0
rd1_zext =  1
rd1_sext =  2
rd1_pc4  =  3

mem_en   =  1
mem_lw   =  0
mem_sw   =  1

wr_alu   =  0
wr_mem   =  1

#-------------------------------------------------------------------------
# Control Signal Helper Function
#-------------------------------------------------------------------------

def c( rs_en, rs_addr, rt_en, rt_addr, rf_wen, rf_addr,
       op0_mux_sel, op1_mux_sel, alu_fn, mem_req_en,
       mem_req_type, wb_mux_sel, cpr_wen ):

  cs                     = Bits( CS_WIDTH )
  cs[RS_EN]        = rs_en
  cs[RS_RADDR]     = rs_addr
  cs[RT_EN]        = rt_en
  cs[RT_RADDR]     = rt_addr
  cs[RF_WEN]       = rf_wen
  cs[RF_WADDR]     = rf_addr
  cs[OP0_MUX_SEL]  = op0_mux_sel
  cs[OP1_MUX_SEL]  = op1_mux_sel
  cs[ALU_FN]       = alu_fn
  cs[MEM_REQ_EN]   = mem_req_en
  cs[MEM_REQ_TYPE] = mem_req_type
  cs[WB_MUX_SEL]   = wb_mux_sel
  cs[CPR_WEN]      = cpr_wen

  return cs

#-------------------------------------------------------------------------
# Control Signal Decoder
#-------------------------------------------------------------------------

class ParcProc5stStallDecodeCtrl( Model ):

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

    # helper signals

    rs   = self.inst_bits[ RS ].value
    rt   = self.inst_bits[ RT ].value
    rd   = self.inst_bits[ RD ].value
    ra   = 31

    inst = self.inst_type.out.value

                           #  rs rs   rt rt   rf  rf   op0_mux op1_mux   alu      memreq  memreq  wb_mux  cpr
                           #  en addr en addr wen addr sel     sel       fn       en      type    sel     en
    if   inst == NOP  :cs= c( x, x,   x, x,   x,  x,   x,      x,        x,       x,      x,      x,      x  )
    elif inst == ADDIU:cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_sext, alu_add, x,      x,      wr_alu, x  )
    elif inst == ORI  :cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_zext, alu_or,  x,      x,      wr_alu, x  )
    elif inst == LUI  :cs= c( y, rs,  x, x,   y,  rt,  rd0_16, rd1_zext, alu_sll, x,      x,      wr_alu, x  )
    elif inst == ADDU :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_add, x,      x,      wr_alu, x  )
    elif inst == MTC0 :cs= c( x, x,   y, rt,  x,  x,   rd0_0,  rd1_rf,   alu_add, x,      x,      wr_alu, y  )
    elif inst == LW   :cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_sext, alu_add, mem_en, mem_lw, wr_mem, x  )
    elif inst == SW   :cs= c( y, rs,  y, rt,  x,  x,   rd0_rf, rd1_sext, alu_add, mem_en, mem_sw, x,      x  )
    elif inst == BNE  :cs= c( y, rs,  y, rt,  x,  x,   rd0_rf, rd1_rf,   alu_sub, x,      x,      x,      x  )
    elif inst == JAL  :cs= c( x, x,   x, x,   y,  ra,  rd0_0,  rd1_pc4,  alu_add, x,      x,      wr_alu, x  )
    elif inst == JR   :cs= c( y, rs,  x, x,   x,  x,   x,      x,        x,       x,      x,      x,      x  )
    elif inst == ANDI :cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_zext, alu_and, x,      x,      wr_alu, x  )
    elif inst == XORI :cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_zext, alu_xor, x,      x,      wr_alu, x  )
    elif inst == SLTI :cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_sext, alu_slt, x,      x,      wr_alu, x  )
    elif inst == SLTIU:cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_sext, alu_sltu,x,      x,      wr_alu, x  )
    elif inst == SLL  :cs= c( x, x,   y, rt,  y,  rd,  rd0_sh, rd1_rf,   alu_sll, x,      x,      wr_alu, x  )
    elif inst == SRL  :cs= c( x, x,   y, rt,  y,  rd,  rd0_sh, rd1_rf,   alu_srl, x,      x,      wr_alu, x  )
    elif inst == SRA  :cs= c( x, x,   y, rt,  y,  rd,  rd0_sh, rd1_rf,   alu_sra, x,      x,      wr_alu, x  )
    elif inst == SLLV :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_sll, x,      x,      wr_alu, x  )
    elif inst == SRLV :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_srl, x,      x,      wr_alu, x  )
    elif inst == SRAV :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_sra, x,      x,      wr_alu, x  )
    elif inst == SUBU :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_sub, x,      x,      wr_alu, x  )
    elif inst == AND  :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_and, x,      x,      wr_alu, x  )
    elif inst == OR   :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_or,  x,      x,      wr_alu, x  )
    elif inst == XOR  :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_xor, x,      x,      wr_alu, x  )
    elif inst == NOR  :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_nor, x,      x,      wr_alu, x  )
    elif inst == SLT  :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_slt, x,      x,      wr_alu, x  )
    elif inst == SLTU :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_sltu,x,      x,      wr_alu, x  )

    # Unsupported Inst Type
    else:
      assert False

    self.cs.value = cs
