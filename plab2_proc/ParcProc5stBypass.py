#=========================================================================
# Lab 2 - ParcProc5stBypass
#=========================================================================
# parc processor 5 stage bypassing pipeline

from   pymtl import *
import pmlib

import ParcISA as isa

from ParcProc5stBypassCtrl  import ParcProc5stBypassCtrl
from ParcProc5stBypassDpath import ParcProc5stBypassDpath

#-------------------------------------------------------------------------
# parc processor 5 stage stalling pipeline
#-------------------------------------------------------------------------

class ParcProc5stBypass( Model ):

  def __init__( self, reset_vector = 0 ):

    #---------------------------------------------------------------------
    # Interface Ports
    #---------------------------------------------------------------------

    mreq  = pmlib.mem_msgs.MemReqParams ( 32, 32 )
    mresp = pmlib.mem_msgs.MemRespParams( 32 )

    # TestProcManager Interface

    self.go        = InPort   ( 1  )
    self.status    = OutPort  ( 32 )
    self.stats_en  = OutPort  ( 1  )
    self.num_insts = OutPort  ( 32 )

    # Instruction Memory Request Port

    self.imemreq_msg = OutPort  ( mreq.nbits )
    self.imemreq_val = OutPort  ( 1 )
    self.imemreq_rdy = InPort   ( 1 )

    # Instruction Memory Response Port

    self.imemresp_msg = InPort  ( mresp.nbits )
    self.imemresp_val = InPort  ( 1 )
    self.imemresp_rdy = OutPort ( 1 )

    # Data Memory Request Port

    self.dmemreq_msg = OutPort  ( mreq.nbits )
    self.dmemreq_val = OutPort  ( 1 )
    self.dmemreq_rdy = InPort   ( 1 )

    # Data Memory Response Port

    self.dmemresp_msg = InPort  ( mresp.nbits )
    self.dmemresp_val = InPort  ( 1 )
    self.dmemresp_rdy = OutPort ( 1 )

    #---------------------------------------------------------------------
    # Static elaboration
    #---------------------------------------------------------------------

    self.ctrl  = ParcProc5stBypassCtrl  ( )
    self.dpath = ParcProc5stBypassDpath ( reset_vector = reset_vector )

    # Connect ctrl

    connect( self.ctrl.go,           self.go           )
    connect( self.ctrl.num_insts,    self.num_insts    )
    connect( self.ctrl.imemreq_val,  self.imemreq_val  )
    connect( self.ctrl.imemreq_rdy,  self.imemreq_rdy  )
    connect( self.ctrl.dmemreq_val,  self.dmemreq_val  )
    connect( self.ctrl.dmemreq_rdy,  self.dmemreq_rdy  )
    connect( self.ctrl.dmemresp_val, self.dmemresp_val )
    connect( self.ctrl.dmemresp_rdy, self.dmemresp_rdy )

    # Connect dpath

    connect( self.dpath.status,       self.status       )
    connect( self.dpath.stats_en,     self.stats_en     )
    connect( self.dpath.imemreq_msg,  self.imemreq_msg  )
    connect( self.dpath.imemresp_val, self.imemresp_val )
    connect( self.dpath.imemresp_rdy, self.imemresp_rdy )
    connect( self.dpath.imemresp_msg, self.imemresp_msg )
    connect( self.dpath.dmemreq_msg,  self.dmemreq_msg  )
    connect( self.dpath.dmemresp_msg, self.dmemresp_msg )

    # Connect control signals (ctrl -> dpath)

    connect( self.ctrl.pc_mux_sel_P,         self.dpath.pc_mux_sel_P        )
    connect( self.ctrl.pc_reg_wen_P,         self.dpath.pc_reg_wen_P        )
    connect( self.ctrl.pc_bypass_mux_sel_P,  self.dpath.pc_bypass_mux_sel_P )
    connect( self.ctrl.pipe_en_F,            self.dpath.pipe_en_F           )
    connect( self.ctrl.pipe_en_D,            self.dpath.pipe_en_D           )
    connect( self.ctrl.drop_resp_F,          self.dpath.drop_resp_F         )
    connect( self.ctrl.imemresp_rdy_F,       self.dpath.imemresp_rdy_F      )
    connect( self.ctrl.op0_mux_sel_D,        self.dpath.op0_mux_sel_D       )
    connect( self.ctrl.op0_byp_mux_sel_D,    self.dpath.op0_byp_mux_sel_D   )
    connect( self.ctrl.op1_mux_sel_D,        self.dpath.op1_mux_sel_D       )
    connect( self.ctrl.op1_byp_mux_sel_D,    self.dpath.op1_byp_mux_sel_D   )
    connect( self.ctrl.muldiv_fn_D,          self.dpath.muldiv_fn_D         )
    connect( self.ctrl.muldivreq_val_D,      self.dpath.muldivreq_val_D     )
    connect( self.ctrl.pipe_en_X,            self.dpath.pipe_en_X           )
    connect( self.ctrl.alu_fn_X,             self.dpath.alu_fn_X            )
    connect( self.ctrl.execute_mux_sel_X,    self.dpath.execute_mux_sel_X   )
    connect( self.ctrl.muldivresp_rdy_X,     self.dpath.muldivresp_rdy_X    )
    connect( self.ctrl.dmemreq_type_X,       self.dpath.dmemreq_type_X      )
    connect( self.ctrl.dmemreq_len_X,        self.dpath.dmemreq_len_X       )
    connect( self.ctrl.pipe_en_M,            self.dpath.pipe_en_M           )
    connect( self.ctrl.dmemresp_sel_M,       self.dpath.dmemresp_sel_M      )
    connect( self.ctrl.wb_mux_sel_M,         self.dpath.wb_mux_sel_M        )
    connect( self.ctrl.pipe_en_W,            self.dpath.pipe_en_W           )
    connect( self.ctrl.cp0_status_wen_W,     self.dpath.cp0_status_wen_W    )
    connect( self.ctrl.cp0_stats_wen_W,      self.dpath.cp0_stats_wen_W     )
    connect( self.ctrl.rf_wen_W,             self.dpath.rf_wen_W            )
    connect( self.ctrl.rf_waddr_W,           self.dpath.rf_waddr_W          )

    # Connect status signals (ctrl <- dpath)

    connect( self.ctrl.imemresp_val_F,       self.dpath.imemresp_val_F      )
    connect( self.ctrl.inst_D,               self.dpath.inst_D              )
    connect( self.ctrl.muldivreq_rdy_D,      self.dpath.muldivreq_rdy_D     )
    connect( self.ctrl.br_cond_eq_X,         self.dpath.br_cond_eq_X        )
    connect( self.ctrl.br_cond_zero_X,       self.dpath.br_cond_zero_X      )
    connect( self.ctrl.br_cond_neg_X,        self.dpath.br_cond_neg_X       )
    connect( self.ctrl.muldivresp_val_X,     self.dpath.muldivresp_val_X    )
    connect( self.ctrl.stats_en,             self.dpath.stats_en            )

  #-----------------------------------------------------------------------
  # Line tracing
  #-----------------------------------------------------------------------

  def line_trace( self ):

    # Transactions in the pipeline

    # P stage

    if   self.ctrl.go_bit.value and not self.ctrl.imemreq_rdy.value:
      P_str = "{:^8s}".format( '#' )
    elif ( self.ctrl.go_bit.value and self.ctrl.pipe_ctrl_F.pstall.value
           and not self.ctrl.pipe_ctrl_F.psquash.value ) :
      P_str = "{:^8s}".format( '#' )
    elif self.ctrl.go_bit.value:
      P_str = "{:^8x}".format( self.imemreq_msg[34:66].value.uint )
    else:
      P_str = "{:^8s}".format( ' ' )

    # F stage

    if not self.ctrl.pipe_ctrl_F.pipereg_val.value:
      F_str = "{:^8s}".format( ' ' )
    elif self.ctrl.pipe_ctrl_F.nsquash.value:
      F_str = "{:^8s}".format( '-' )
    elif self.ctrl.pipe_ctrl_F.pstall.value:
      F_str = "{:^8s}".format( '#' )
    else:
      F_str = "{:^8x}".format( self.dpath.pc_reg_F.out.value.uint )

    # D stage

    if not self.ctrl.pipe_ctrl_D.pipereg_val.value:
      D_str = "{:^5s}".format( ' ' )
    elif self.ctrl.pipe_ctrl_D.nsquash.value:
      D_str = "{:^5s}".format( '-' )
    elif self.ctrl.pipe_ctrl_D.pstall.value:
      D_str = "{:^5s}".format( '#' )
    else:
      D_str = "{:^5s}".format(
         isa.inst_to_str[self.ctrl.pipe_decode_ctrl_D.inst.value.uint] )

    # X stage

    if not self.ctrl.pipe_ctrl_X.pipereg_val.value:
      X_str = "{:^5s}".format( ' ' )
    elif self.ctrl.pipe_ctrl_X.nsquash.value:
      X_str = "{:^5s}".format( '-' )
    elif self.ctrl.pipe_ctrl_X.pstall.value:
      X_str = "{:^5s}".format( '#' )
    else:
      X_str = "{:^5s}".format(
         isa.inst_to_str[self.ctrl.inst_X.value.uint] )

    # M stage

    if not self.ctrl.pipe_ctrl_M.pipereg_val.value:
      M_str = "{:^5s}".format( ' ' )
    elif self.ctrl.pipe_ctrl_M.nsquash.value:
      M_str = "{:^5s}".format( '-' )
    elif self.ctrl.pipe_ctrl_M.pstall.value:
      M_str = "{:^5s}".format( '#' )
    else:
      M_str = "{:^5s}".format(
         isa.inst_to_str[self.ctrl.inst_M.value.uint] )

    # W stage

    if not self.ctrl.pipe_ctrl_W.pipereg_val.value:
      W_str = "{:^5s}".format( ' ' )
    elif self.ctrl.pipe_ctrl_W.nsquash.value:
      W_str = "{:^5s}".format( '-' )
    elif self.ctrl.pipe_ctrl_W.pstall.value:
      W_str = "{:^5s}".format( '#' )
    else:
      W_str = "{:^5s}".format(
         isa.inst_to_str[self.ctrl.inst_W.value.uint] )

    pipeline_str = ( P_str + "|" + F_str + "|" + D_str + "|"
                   + X_str + "|" + M_str + "|"
                   + W_str )

    return pipeline_str
