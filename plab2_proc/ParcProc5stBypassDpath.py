#=========================================================================
# Lab 2 - ParcProc5stBypassDpath
#=========================================================================
# parc processor 5 stage bypassing pipeline control unit

from   pymtl import *
import pmlib
import plab1_imul

import ParcISA as isa

from plab1_imul.muldiv_msg   import BitStructIndex as md_msg
from plab1_imul.IntMulDivCL  import IntMulDivCL
from RegisterFile            import RegisterFile
from ALU                     import ALU
from SnoopUnit               import SnoopUnit
from misc_units              import BranchTarget
from misc_units              import JumpTarget

#-------------------------------------------------------------------------
# Constants
#-------------------------------------------------------------------------

CONSTANT_0  =  0
CONSTANT_16 = 16

# Control Signal Value Encoding

X           =  0

RD0_BYP_RF  =  0
RD0_BYP_X   =  1
RD0_BYP_M   =  2
RD0_BYP_W   =  3

RD0_RF      =  0
RD0_16      =  1
RD0_0       =  2
RD0_SH      =  3

RD1_BYP_RF  =  0
RD1_BYP_X   =  1
RD1_BYP_M   =  2
RD1_BYP_W   =  3

RD1_RF      =  0
RD1_ZEXT    =  1
RD1_SEXT    =  2
RD1_PC4     =  3

ALU_X       =  0
MD_X        =  1

MEM_EN      =  1

MEM_LW      =  0
MEM_SW      =  1

WR_ALU      =  0
WR_MEM      =  1

PC_PC4      =  0
PC_BR       =  1
PC_JAL      =  2
PC_JR       =  3

BYTE        =  1
HWORD       =  2
UBYTE       =  3
UHWORD      =  4
WORD        =  0

#-------------------------------------------------------------------------
# ParcProc5stBypassDpath
#-------------------------------------------------------------------------

class ParcProc5stBypassDpath( Model ):

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( self, reset_vector ):

    mreq  = pmlib.mem_msgs.MemReqParams( 32, 32 )
    mresp = pmlib.mem_msgs.MemRespParams( 32 )

    #---------------------------------------------------------------------
    # Interface Ports
    #---------------------------------------------------------------------

    # TestProcManager status signal

    self.status               = OutPort ( 32 )
    self.stats_en             = OutPort ( 1  )

    # Instruction memory request and response ports

    self.imemreq_msg          = OutPort ( mreq.nbits  )

    self.imemresp_val         = InPort  ( 1 )
    self.imemresp_rdy         = OutPort ( 1 )
    self.imemresp_msg         = InPort  ( mresp.nbits )

    # Data memory request and response ports

    self.dmemreq_msg          = OutPort ( mreq.nbits  )
    self.dmemresp_msg         = InPort  ( mresp.nbits )

    #---------------------------------------------------------------------
    # Control Signals (ctrl -> dpath)
    #---------------------------------------------------------------------

    self.pc_mux_sel_P         = InPort ( 2 )
    self.pc_reg_wen_P         = InPort ( 1 )
    self.pc_bypass_mux_sel_P  = InPort ( 1 )

    self.pipe_en_F            = InPort ( 1 )
    self.drop_resp_F          = InPort ( 1 )
    self.imemresp_rdy_F       = InPort ( 1 )

    self.pipe_en_D            = InPort ( 1 )
    self.op0_mux_sel_D        = InPort ( 2 )
    self.op0_byp_mux_sel_D    = InPort ( 2 )
    self.op1_mux_sel_D        = InPort ( 2 )
    self.op1_byp_mux_sel_D    = InPort ( 2 )
    self.muldiv_fn_D          = InPort ( 3 )
    self.muldivreq_val_D      = InPort ( 1 )

    self.pipe_en_X            = InPort ( 1 )
    self.alu_fn_X             = InPort ( 4 )
    self.execute_mux_sel_X    = InPort ( 1 )
    self.muldivresp_rdy_X     = InPort ( 1 )
    self.dmemreq_type_X       = InPort ( 1 )
    self.dmemreq_len_X        = InPort ( 2 )

    self.pipe_en_M            = InPort ( 1 )
    self.wb_mux_sel_M         = InPort ( 1 )
    self.dmemresp_sel_M       = InPort ( 3 )

    self.pipe_en_W            = InPort ( 1 )
    self.cp0_status_wen_W     = InPort ( 1 )
    self.cp0_stats_wen_W      = InPort ( 1 )
    self.rf_wen_W             = InPort ( 1 )
    self.rf_waddr_W           = InPort ( 5 )

    #---------------------------------------------------------------------
    # Status Signals  (ctrl <- dpath)
    #---------------------------------------------------------------------

    self.imemresp_val_F       = OutPort ( 1  )
    self.muldivreq_rdy_D      = OutPort ( 1  )
    self.inst_D               = OutPort ( 32 )
    self.br_cond_eq_X         = OutPort ( 1  )
    self.br_cond_zero_X       = OutPort ( 1  )
    self.br_cond_neg_X        = OutPort ( 1  )
    self.muldivresp_val_X     = OutPort ( 1  )
    self.stats_en             = OutPort ( 1  )

    #---------------------------------------------------------------------
    # P Stage
    #---------------------------------------------------------------------

    # inputs to pc_mux_P

    self.pc_plus_4_F      = Wire( 32 )
    self.pc_br_tgt_X      = Wire( 32 )
    self.pc_jmp_tgt_D     = Wire( 32 )
    self.pc_jmp_reg_tgt_D = Wire( 32 )

    # pc_mux_P

    self.pc_mux_P = pmlib.muxes.Mux4( 32 )

    connect( self.pc_mux_P.in_[PC_PC4], self.pc_plus_4_F      )
    connect( self.pc_mux_P.in_[PC_BR],  self.pc_br_tgt_X      )
    connect( self.pc_mux_P.in_[PC_JAL], self.pc_jmp_tgt_D     )
    connect( self.pc_mux_P.in_[PC_JR],  self.pc_jmp_reg_tgt_D )
    connect( self.pc_mux_P.sel,         self.pc_mux_sel_P     )

    # pc_reg_P

    self.pc_reg_P = pmlib.regs.RegEnRst( 32,
                                         reset_value = reset_vector )

    connect( self.pc_reg_P.en,  self.pc_reg_wen_P )
    connect( self.pc_reg_P.in_, self.pc_mux_P.out )

    # pc_bypass_mux_P

    self.pc_bypass_mux_P = pmlib.muxes.Mux2( 32 )

    connect( self.pc_bypass_mux_P.in_[0], self.pc_reg_P.out        )
    connect( self.pc_bypass_mux_P.in_[1], self.pc_mux_P.out        )
    connect( self.pc_bypass_mux_P.sel,    self.pc_bypass_mux_sel_P )

    connect( self.pc_bypass_mux_P.out,
             self.imemreq_msg[ mreq.addr_slice ] )

    #---------------------------------------------------------------------
    # F Stage
    #---------------------------------------------------------------------

    # pc_reg_F

    self.pc_reg_F = pmlib.regs.RegEn( 32 )

    connect( self.pc_reg_F.in_, self.pc_bypass_mux_P.out )
    connect( self.pc_reg_F.en,  self.pipe_en_F           )

    # pc_incr_F

    self.pc_incr_F = pmlib.arith.Incrementer( 32, 4 )

    connect( self.pc_incr_F.in_, self.pc_reg_F.out  )
    connect( self.pc_incr_F.out, self.pc_plus_4_F   )

    # snoop_unit_F

    self.snoop_unit_F = SnoopUnit( 32 )

    connect( self.snoop_unit_F.drop,    self.drop_resp_F                      )
    connect( self.snoop_unit_F.in_val,  self.imemresp_val                     )
    connect( self.snoop_unit_F.in_rdy,  self.imemresp_rdy                     )
    connect( self.snoop_unit_F.in_msg,  self.imemresp_msg[ mresp.data_slice ] )
    connect( self.snoop_unit_F.out_val, self.imemresp_val_F                   )
    connect( self.snoop_unit_F.out_rdy, self.imemresp_rdy_F                   )

    #---------------------------------------------------------------------
    # D Stage
    #---------------------------------------------------------------------

    # bypass wires

    self.op_byp_X = Wire(32)
    self.op_byp_M = Wire(32)
    self.op_byp_W = Wire(32)

    # pc_plus_4_D

    self.pc_plus4_D = pmlib.regs.RegEn( 32 )

    connect( self.pc_plus4_D.in_, self.pc_incr_F.out )
    connect( self.pc_plus4_D.en,  self.pipe_en_D     )

    # ir_reg_D

    self.ir_reg_D = pmlib.regs.RegEn( 32 )

    connect( self.ir_reg_D.in_,  self.snoop_unit_F.out_msg )
    connect( self.ir_reg_D.en,   self.pipe_en_D           )
    connect( self.ir_reg_D.out,  self.inst_D              )

    # register file

    self.rf = RegisterFile( nbits = 32, nregs = 32, rd_ports = 2 )

    connect( self.rf.rd_addr[0], self.ir_reg_D.out[ isa.RS ] )
    connect( self.rf.rd_addr[1], self.ir_reg_D.out[ isa.RT ] )

    # zext

    self.zext_D = pmlib.arith.ZeroExtender( in_nbits = 16, out_nbits = 32 )

    connect( self.zext_D.in_, self.ir_reg_D.out[ isa.IMM ] )

    # sext

    self.sext_D = pmlib.arith.SignExtender( in_nbits = 16, out_nbits = 32 )

    connect( self.sext_D.in_, self.ir_reg_D.out[ isa.IMM ] )

    # zext shamt

    self.shamt_D = pmlib.arith.ZeroExtender( in_nbits = 5, out_nbits = 32 )

    connect( self.shamt_D.in_, self.ir_reg_D.out[ isa.SHAMT ] )

    # op0_byp_mux

    self.op0_byp_mux_D = pmlib.muxes.Mux4( 32 )

    connect( self.op0_byp_mux_D.in_[RD0_BYP_RF], self.rf.rd_data[0]     )
    connect( self.op0_byp_mux_D.in_[RD0_BYP_X ], self.op_byp_X          )
    connect( self.op0_byp_mux_D.in_[RD0_BYP_M ], self.op_byp_M          )
    connect( self.op0_byp_mux_D.in_[RD0_BYP_W ], self.op_byp_W          )
    connect( self.op0_byp_mux_D.sel,             self.op0_byp_mux_sel_D )

    # op0_mux

    self.op0_mux_D = pmlib.muxes.Mux4( 32 )

    connect( self.op0_mux_D.in_[RD0_16],  CONSTANT_16            )
    connect( self.op0_mux_D.in_[RD0_RF],  self.op0_byp_mux_D.out )
    connect( self.op0_mux_D.in_[RD0_0],   CONSTANT_0             )
    connect( self.op0_mux_D.in_[RD0_SH],  self.shamt_D.out       )
    connect( self.op0_mux_D.sel,          self.op0_mux_sel_D     )

    # op1_byp_mux

    self.op1_byp_mux_D = pmlib.muxes.Mux4( 32 )

    connect( self.op1_byp_mux_D.in_[RD1_BYP_RF], self.rf.rd_data[1]     )
    connect( self.op1_byp_mux_D.in_[RD1_BYP_X ], self.op_byp_X          )
    connect( self.op1_byp_mux_D.in_[RD1_BYP_M ], self.op_byp_M          )
    connect( self.op1_byp_mux_D.in_[RD1_BYP_W ], self.op_byp_W          )
    connect( self.op1_byp_mux_D.sel,             self.op1_byp_mux_sel_D )

    # op1_mux

    self.op1_mux_D = pmlib.muxes.Mux4( 32 )

    connect( self.op1_mux_D.in_[RD1_SEXT], self.sext_D.out        )
    connect( self.op1_mux_D.in_[RD1_ZEXT], self.zext_D.out        )
    connect( self.op1_mux_D.in_[RD1_RF],   self.op1_byp_mux_D.out )
    connect( self.op1_mux_D.in_[RD1_PC4],  self.pc_plus4_D.out    )
    connect( self.op1_mux_D.sel,           self.op1_mux_sel_D     )

    # branch_target_D

    self.br_tgt_D = BranchTarget( 32 )

    connect( self.br_tgt_D.pc_4,  self.pc_plus4_D.out        )
    connect( self.br_tgt_D.imm,   self.ir_reg_D.out[isa.IMM] )

    # jump_target_D

    self.jmp_tgt_D = JumpTarget( 32 )

    connect( self.jmp_tgt_D.pc_4, self.pc_plus4_D.out        )
    connect( self.jmp_tgt_D.tgt,  self.ir_reg_D.out[isa.TGT] )
    connect( self.jmp_tgt_D.out,  self.pc_jmp_tgt_D          )

    # jump register target connection

    connect( self.pc_jmp_reg_tgt_D, self.op0_byp_mux_D.out )

    #---------------------------------------------------------------------
    # X Stage
    #---------------------------------------------------------------------

    # br_tgt_X

    self.br_tgt_reg_X = pmlib.regs.RegEn( 32 )

    connect( self.br_tgt_reg_X.in_, self.br_tgt_D.out )
    connect( self.br_tgt_reg_X.en,  self.pipe_en_X    )
    connect( self.br_tgt_reg_X.out, self.pc_br_tgt_X  )

    # wdata_X

    self.wdata_reg_X   = pmlib.regs.RegEn( 32 )

    connect( self.wdata_reg_X.in_, self.op1_byp_mux_D.out )
    connect( self.wdata_reg_X.en,  self.pipe_en_X         )

    # op0_reg_X

    self.op0_reg_X = pmlib.regs.RegEn( 32 )

    connect( self.op0_reg_X.in_, self.op0_mux_D.out )
    connect( self.op0_reg_X.en,  self.pipe_en_X     )

    # op1_reg_X

    self.op1_reg_X = pmlib.regs.RegEn( 32 )

    connect( self.op1_reg_X.in_, self.op1_mux_D.out )
    connect( self.op1_reg_X.en,  self.pipe_en_X     )

    # alu_X

    self.alu_X = ALU( nbits = 32 )

    connect( self.alu_X.sel, self.alu_fn_X      )
    connect( self.alu_X.in0, self.op0_reg_X.out )
    connect( self.alu_X.in1, self.op1_reg_X.out )

    # muldiv_X

    self.muldiv_X = IntMulDivCL()

    connect( self.muldiv_X.in_val,                     self.muldivreq_val_D )
    connect( self.muldiv_X.in_rdy,                     self.muldivreq_rdy_D )
    connect( self.muldiv_X.in_msg[ md_msg.muldiv_op ], self.muldiv_fn_D     )
    connect( self.muldiv_X.in_msg[ md_msg.arg_A     ], self.op0_mux_D.out   )
    connect( self.muldiv_X.in_msg[ md_msg.arg_B     ], self.op1_mux_D.out   )

    # br_cond_eq

    self.zero_res_cmp_X = pmlib.arith.ZeroComparator( 32 )

    connect( self.zero_res_cmp_X.in_, self.alu_X.out    )
    connect( self.zero_res_cmp_X.out, self.br_cond_eq_X )

    # br_cond_zero

    self.zero_cmp_X = pmlib.arith.ZeroComparator( 32 )

    connect( self.zero_cmp_X.in_, self.op0_reg_X.out  )
    connect( self.zero_cmp_X.out, self.br_cond_zero_X )

    # br_cond_neg

    connect( self.br_cond_neg_X, self.op0_reg_X.out[31] )

    # dmemreq_msg

    connect( self.alu_X.out,       self.dmemreq_msg[ mreq.addr_slice ] )
    connect( self.dmemreq_type_X,  self.dmemreq_msg[ mreq.type_slice ] )
    connect( self.dmemreq_len_X,   self.dmemreq_msg[ mreq.len_slice  ] )
    connect( self.wdata_reg_X.out, self.dmemreq_msg[ mreq.data_slice ] )

    # ex_mux_X

    self.ex_mux_X = pmlib.muxes.Mux2( 32 )

    connect( self.ex_mux_X.in_[0], self.alu_X.out         )
    connect( self.ex_mux_X.in_[1], self.muldiv_X.out_msg  )
    connect( self.ex_mux_X.sel,    self.execute_mux_sel_X )
    connect( self.ex_mux_X.out,    self.op_byp_X          )

    # muldivresp - val/rdy connections

    connect( self.muldiv_X.out_val, self.muldivresp_val_X )
    connect( self.muldiv_X.out_rdy, self.muldivresp_rdy_X )

    #---------------------------------------------------------------------
    # M Stage
    #---------------------------------------------------------------------

    # alu_out_reg_M

    self.alu_out_reg_M = pmlib.regs.RegEn( 32 )

    connect( self.alu_out_reg_M.in_, self.ex_mux_X.out   )
    connect( self.alu_out_reg_M.en,  self.pipe_en_M      )

    # dmemresp_data

    self.dmemresp_data_M = Wire( 32 )

    connect( self.dmemresp_data_M, self.dmemresp_msg[ mresp.data_slice ] )

    # byte extraction

    self.dmemresp_byte_M = pmlib.arith.SignExtender( in_nbits=8, out_nbits=32 )

    connect( self.dmemresp_byte_M.in_, self.dmemresp_data_M[0:8] )

    # ubyte extraction

    self.dmemresp_ubyte_M = pmlib.arith.ZeroExtender( in_nbits=8, out_nbits=32 )

    connect( self.dmemresp_ubyte_M.in_, self.dmemresp_data_M[0:8] )

    # hword extraction

    self.dmemresp_hword_M = pmlib.arith.SignExtender( in_nbits=16, out_nbits=32 )

    connect( self.dmemresp_hword_M.in_, self.dmemresp_data_M[0:16] )

    # uhword extraction

    self.dmemresp_uhword_M = pmlib.arith.ZeroExtender( in_nbits=16, out_nbits=32 )

    connect( self.dmemresp_uhword_M.in_, self.dmemresp_data_M[0:16] )

    # dmemresp_mux_M

    self.dmemresp_mux_M = pmlib.muxes.Mux8( 32 )

    connect( self.dmemresp_mux_M.in_[WORD],   self.dmemresp_data_M        )
    connect( self.dmemresp_mux_M.in_[BYTE],   self.dmemresp_byte_M.out    )
    connect( self.dmemresp_mux_M.in_[UBYTE],  self.dmemresp_ubyte_M.out   )
    connect( self.dmemresp_mux_M.in_[HWORD],  self.dmemresp_hword_M.out   )
    connect( self.dmemresp_mux_M.in_[UHWORD], self.dmemresp_uhword_M.out  )
    connect( self.dmemresp_mux_M.sel,         self.dmemresp_sel_M         )

    # wb_mux_M

    self.wb_mux_M = pmlib.muxes.Mux2( 32 )

    connect( self.wb_mux_M.in_[WR_ALU], self.alu_out_reg_M.out  )
    connect( self.wb_mux_M.in_[WR_MEM], self.dmemresp_mux_M.out )
    connect( self.wb_mux_M.sel,         self.wb_mux_sel_M       )
    connect( self.wb_mux_M.out,         self.op_byp_M           )

    #---------------------------------------------------------------------
    # W Stage
    #---------------------------------------------------------------------

    # res_reg_w

    self.res_reg_W = pmlib.regs.RegEn( 32 )

    connect( self.res_reg_W.in_, self.wb_mux_M.out  )
    connect( self.res_reg_W.en,  self.pipe_en_W     )

    connect( self.rf.wr_en,      self.rf_wen_W      )
    connect( self.rf.wr_addr,    self.rf_waddr_W    )
    connect( self.rf.wr_data,    self.res_reg_W.out )

    connect( self.res_reg_W.out, self.op_byp_W      )

    # cp0_status_reg_W

    self.cp0_status_reg_W = pmlib.regs.RegEn( 32 )

    connect( self.cp0_status_reg_W.in_, self.res_reg_W.out    )
    connect( self.cp0_status_reg_W.en,  self.cp0_status_wen_W )
    connect( self.cp0_status_reg_W.out, self.status           )

    # cp0_stats_reg_W

    self.cp0_stats_reg_W = pmlib.regs.RegEn( 32 )

    connect( self.cp0_stats_reg_W.in_,    self.res_reg_W.out   )
    connect( self.cp0_stats_reg_W.en,     self.cp0_stats_wen_W )
    connect( self.cp0_stats_reg_W.out[0], self.stats_en        )
