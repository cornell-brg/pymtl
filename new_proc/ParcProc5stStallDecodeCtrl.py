#=========================================================================
# Lab 2 - ParcProc5stStallDecodeCtrl
#=========================================================================

from new_pymtl import *

from ParcISA        import *
from DecodeInstType import DecodeInstType

#-------------------------------------------------------------------------
# Constants
#-------------------------------------------------------------------------

# Control Signal Bus Width

CS_WIDTH = 46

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
MD_EN        = slice( 26, 27 )
MD_FN        = slice( 27, 30 )
EX_MUX_SEL   = slice( 30, 31 )
MEM_REQ_EN   = slice( 31, 32 )
MEM_REQ_TYPE = slice( 33, 34 )
MEM_REQ_LEN  = slice( 34, 36 )
MEM_RESP_SEL = slice( 36, 39 )
WB_MUX_SEL   = slice( 39, 40 )
CPR_WEN      = slice( 40, 41 )
CPR_WADDR    = slice( 41, 46 )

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

md_div   =  0
md_rem   =  1
md_mul   =  2
md_divu  =  3
md_remu  =  4

alu      =  0
md       =  1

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

byte     =  1
hword    =  2
ubyte    =  3
uhword   =  4
word     =  0

wr_alu   =  0
wr_mem   =  1

#-------------------------------------------------------------------------
# Control Signal Helper Function
#-------------------------------------------------------------------------

def c( rs_en, rs_addr, rt_en, rt_addr, rf_wen, rf_addr,
       op0_mux_sel, op1_mux_sel, alu_fn, md_en, md_fn,
       ex_mux_sel, mem_req_en, mem_req_type, mem_req_len,
       mem_resp_sel, wb_mux_sel, cpr_wen, cpr_waddr ):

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
  cs[MD_EN]        = md_en
  cs[MD_FN]        = md_fn
  cs[EX_MUX_SEL]   = ex_mux_sel
  cs[MEM_REQ_EN]   = mem_req_en
  cs[MEM_REQ_TYPE] = mem_req_type
  cs[MEM_REQ_LEN]  = mem_req_len
  cs[MEM_RESP_SEL] = mem_resp_sel
  cs[WB_MUX_SEL]   = wb_mux_sel
  cs[CPR_WEN]      = cpr_wen
  cs[CPR_WADDR]    = cpr_waddr

  return cs

#-------------------------------------------------------------------------
# Control Signal Decoder
#-------------------------------------------------------------------------

class ParcProc5stStallDecodeCtrl( Model ):

  def __init__( s ):

    # Interface Ports

    s.inst_bits  = InPort  ( 32 )

    s.cs         = OutPort ( 46 )
    s.inst       = OutPort ( 8  )

  # Static Elaboration
  def elaborate_logic( s ):
    s.inst_type = DecodeInstType()

    s.connect( s.inst_type.in_, s.inst_bits )
    s.connect( s.inst_type.out, s.inst      )

    @s.combinational
    def comb_logic():

      # helper signals

      rs   = s.inst_bits[ RS ].value
      rt   = s.inst_bits[ RT ].value
      rd   = s.inst_bits[ RD ].value
      ra   = 31

      inst = s.inst_type.out.value

                             #  rs rs   rt rt   rf  rf   op0_mux op1_mux   alu       md  md       ex_mux memreq  memreq  memreq memresp wb_mux  cpr cpr
                             #  en addr en addr wen addr sel     sel       fn        en  fn       sel    en      type    len    sel     sel     en  waddr
      if   inst == NOP  :cs= c( x, x,   x, x,   x,  x,   x,      x,        x,        x,  x,       x,     x,      x,      x,     x,      x,      x,  x  )
      elif inst == ADDIU:cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_sext, alu_add,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == ORI  :cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_zext, alu_or,   x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == LUI  :cs= c( y, rs,  x, x,   y,  rt,  rd0_16, rd1_zext, alu_sll,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == ADDU :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_add,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == MTC0 :cs= c( x, x,   y, rt,  x,  x,   rd0_0,  rd1_rf,   alu_add,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, y,  rd )
      elif inst == LW   :cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_sext, alu_add,  x,  x,       alu,   mem_en, mem_lw, word,  x,      wr_mem, x,  x  )
      elif inst == SW   :cs= c( y, rs,  y, rt,  x,  x,   rd0_rf, rd1_sext, alu_add,  x,  x,       alu,   mem_en, mem_sw, word,  x,      x,      x,  x  )
      elif inst == BNE  :cs= c( y, rs,  y, rt,  x,  x,   rd0_rf, rd1_rf,   alu_xor,  x,  x,       x,     x,      x,      x,     x,      x,      x,  x  )
      elif inst == JAL  :cs= c( x, x,   x, x,   y,  ra,  rd0_0,  rd1_pc4,  alu_add,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == JR   :cs= c( y, rs,  x, x,   x,  x,   x,      x,        x,        x,  x,       x,     x,      x,      x,     x,      x,      x,  x  )
      elif inst == ANDI :cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_zext, alu_and,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == XORI :cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_zext, alu_xor,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == SLTI :cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_sext, alu_slt,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == SLTIU:cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_sext, alu_sltu, x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == SLL  :cs= c( x, x,   y, rt,  y,  rd,  rd0_sh, rd1_rf,   alu_sll,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == SRL  :cs= c( x, x,   y, rt,  y,  rd,  rd0_sh, rd1_rf,   alu_srl,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == SRA  :cs= c( x, x,   y, rt,  y,  rd,  rd0_sh, rd1_rf,   alu_sra,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == SLLV :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_sll,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == SRLV :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_srl,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == SRAV :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_sra,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == SUBU :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_sub,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == AND  :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_and,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == OR   :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_or,   x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == XOR  :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_xor,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == NOR  :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_nor,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == SLT  :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_slt,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == SLTU :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   alu_sltu, x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == MUL  :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   x,        y,  md_mul,  md,    x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == DIV  :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   x,        y,  md_div,  md,    x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == DIVU :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   x,        y,  md_divu, md,    x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == REM  :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   x,        y,  md_rem,  md,    x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == REMU :cs= c( y, rs,  y, rt,  y,  rd,  rd0_rf, rd1_rf,   x,        y,  md_remu, md,    x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == LB   :cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_sext, alu_add,  x,  x,       alu,   mem_en, mem_lw, byte,  byte,   wr_mem, x,  x  )
      elif inst == LBU  :cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_sext, alu_add,  x,  x,       alu,   mem_en, mem_lw, byte,  ubyte,  wr_mem, x,  x  )
      elif inst == LH   :cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_sext, alu_add,  x,  x,       alu,   mem_en, mem_lw, hword, hword,  wr_mem, x,  x  )
      elif inst == LHU  :cs= c( y, rs,  x, x,   y,  rt,  rd0_rf, rd1_sext, alu_add,  x,  x,       alu,   mem_en, mem_lw, hword, uhword, wr_mem, x,  x  )
      elif inst == SB   :cs= c( y, rs,  y, rt,  x,  x,   rd0_rf, rd1_sext, alu_add,  x,  x,       alu,   mem_en, mem_sw, byte,  x,      x,      x,  x  )
      elif inst == SH   :cs= c( y, rs,  y, rt,  x,  x,   rd0_rf, rd1_sext, alu_add,  x,  x,       alu,   mem_en, mem_sw, hword, x,      x,      x,  x  )
      elif inst == J    :cs= c( x, x,   x, x,   x,  x,   x,      x,        x,        x,  x,       x,     x,      x,      x,     x,      x,      x,  x  )
      elif inst == JALR :cs= c( y, rs,  x, x,   y,  rd,  rd0_0,  rd1_pc4,  alu_add,  x,  x,       alu,   x,      x,      x,     x,      wr_alu, x,  x  )
      elif inst == BEQ  :cs= c( y, rs,  y, rt,  x,  x,   rd0_rf, rd1_rf,   alu_xor,  x,  x,       x,     x,      x,      x,     x,      x,      x,  x  )
      elif inst == BLEZ :cs= c( y, rs,  y, rt,  x,  x,   rd0_rf, rd1_rf,   alu_sub,  x,  x,       x,     x,      x,      x,     x,      x,      x,  x  )
      elif inst == BGTZ :cs= c( y, rs,  y, rt,  x,  x,   rd0_rf, rd1_rf,   alu_sub,  x,  x,       x,     x,      x,      x,     x,      x,      x,  x  )
      elif inst == BLTZ :cs= c( y, rs,  y, rt,  x,  x,   rd0_rf, rd1_rf,   alu_sub,  x,  x,       x,     x,      x,      x,     x,      x,      x,  x  )
      elif inst == BGEZ :cs= c( y, rs,  y, rt,  x,  x,   rd0_rf, rd1_rf,   alu_sub,  x,  x,       x,     x,      x,      x,     x,      x,      x,  x  )

      # Unsupported Inst Type
      else:
        assert False

      s.cs.value = cs
