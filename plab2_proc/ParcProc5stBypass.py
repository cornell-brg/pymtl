#=========================================================================
# Lab 2 - 5-Stage Pipelined Parc Processor with Bypassing
#=========================================================================

from pymtl import *
import pmlib

from DecodeInstType    import DecodeInstType
from DecodeCtrlSignals import DecodeCtrlSignals
from RegisterFile      import RegisterFile
from ALU               import ALU
from misc_units        import BranchTarget
from misc_units        import JumpTarget

import ParcISA as isa
import pmlib

#--- gen-harness : begin cut ---------------------------------------------
from ParcProcMultiCycle import ParcProcMultiCycleDpath, ParcProcMultiCycleCtrl
#--- gen-harness : end cut ---------------------------------------------

#=========================================================================
# 5-Stage Pipelined Parc Processor Datapath
#=========================================================================

class ParcProc5stBypassDpath(Model):

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( self, nbits, reset_vector ):

    self.mreq = mreq = pmlib.mem_msgs.MemReqParams( nbits, nbits )
    mresp = pmlib.mem_msgs.MemRespParams( nbits )

    self.status       = OutPort ( 32 )

    # Instruction and Data Memory Request/Response Ports

    self.imemreq_msg  = OutPort ( mreq.nbits  )
    self.imemresp_msg = InPort  ( mresp.nbits )

    self.dmemreq_msg  = OutPort ( mreq.nbits  )
    self.dmemresp_msg = InPort  ( mresp.nbits )

    # Add Control/Status Signals Here!!!





#--- gen-harness : begin cut ---------------------------------------------

    # Control Signals

    self.inst         = OutPort ( nbits )
    self.br_eq        = OutPort ( 1 )
    self.inst_en      = InPort  ( 1 )
    self.inst_rst     = InPort  ( 1 )
    self.rd_addr0     = InPort  ( 5 )
    self.rd_addr1     = InPort  ( 5 )
    self.rf_wen       = InPort  ( 1 )
    self.rf_waddr     = InPort  ( 5 )
    self.alu_fn       = InPort  ( 4 )
    self.op0_mux_sel  = InPort  ( 1 )
    self.op1_mux_sel  = InPort  ( 2 )
    self.wb_mux_sel   = InPort  ( 2 )
    self.mreq_type    = InPort  ( 1 )
    self.pc_mux_sel   = InPort  ( 2 )
    self.pc_reg_en    = InPort  ( 1 )
    self.status_en    = InPort  ( 1 )

    # TEMPORARY: Wrapper Connections

    self.idpath = ParcProcMultiCycleDpath( nbits, reset_vector )

    connect( self.status       , self.idpath.status        )

    connect( self.imemreq_msg  , self.idpath.imemreq_msg   )

    connect( self.imemresp_msg , self.idpath.imemresp_msg  )

    connect( self.dmemreq_msg  , self.idpath.dmemreq_msg   )

    connect( self.dmemresp_msg , self.idpath.dmemresp_msg  )

    connect( self.inst        , self.idpath.inst        )
    connect( self.br_eq       , self.idpath.br_eq       )
    connect( self.inst_en     , self.idpath.inst_en     )
    connect( self.inst_rst    , self.idpath.inst_rst    )
    connect( self.rd_addr0    , self.idpath.rd_addr0    )
    connect( self.rd_addr1    , self.idpath.rd_addr1    )
    connect( self.rf_wen      , self.idpath.rf_wen      )
    connect( self.rf_waddr    , self.idpath.rf_waddr    )
    connect( self.alu_fn      , self.idpath.alu_fn      )
    connect( self.op0_mux_sel , self.idpath.op0_mux_sel )
    connect( self.op1_mux_sel , self.idpath.op1_mux_sel )
    connect( self.wb_mux_sel  , self.idpath.wb_mux_sel  )
    connect( self.mreq_type   , self.idpath.mreq_type   )
    connect( self.pc_mux_sel  , self.idpath.pc_mux_sel  )
    connect( self.pc_reg_en   , self.idpath.pc_reg_en   )
    connect( self.status_en   , self.idpath.status_en   )

    self.pc           = self.idpath.pc
    self.rf           = self.idpath.rf

#--- gen-harness : end cut ---------------------------------------------

#=========================================================================
# 5-Stage Pipelined Parc Processor Control
#=========================================================================

class ParcProc5stBypassCtrl( Model ):

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( self, nbits ):

    self.go            = InPort  ( 1  )

    # Instruction and Data Memory ValRdy Signals

    self.imemreq_val  = OutPort ( 1 )
    self.imemreq_rdy  = InPort  ( 1 )

    self.imemresp_val = InPort  ( 1 )
    self.imemresp_rdy = OutPort ( 1 )

    self.dmemreq_val  = OutPort ( 1 )
    self.dmemreq_rdy  = InPort  ( 1 )

    self.dmemresp_val = InPort  ( 1 )
    self.dmemresp_rdy = OutPort ( 1 )

    # Add Control/Status Signals Here!!!





#--- gen-harness : begin cut ---------------------------------------------

    # Control Signals

    self.inst          = InPort  ( nbits )
    self.br_eq         = InPort  ( 1 )
    self.inst_en       = OutPort ( 1 )
    self.inst_rst      = OutPort ( 1 )
    self.rd_addr0      = OutPort ( 5 )
    self.rd_addr1      = OutPort ( 5 )
    self.rf_wen        = OutPort ( 1 )
    self.rf_waddr      = OutPort ( 5 )
    self.alu_fn        = OutPort ( 4 )
    self.op0_mux_sel   = OutPort ( 1 )
    self.op1_mux_sel   = OutPort ( 2 )
    self.wb_mux_sel    = OutPort ( 2 )
    self.mreq_type     = OutPort ( 1 )
    self.pc_mux_sel    = OutPort ( 2 )
    self.pc_reg_en     = OutPort ( 1 )
    self.status_en     = OutPort ( 1 )

    # TEMPORARY: Wrapper Connections

    self.ictrl = ParcProcMultiCycleCtrl( nbits )

    connect( self.go           , self.ictrl.go             )

    connect( self.imemreq_val  , self.ictrl.imemreq_val    )
    connect( self.imemreq_rdy  , self.ictrl.imemreq_rdy    )

    connect( self.imemresp_val , self.ictrl.imemresp_val   )
    connect( self.imemresp_rdy , self.ictrl.imemresp_rdy   )

    connect( self.dmemreq_val  , self.ictrl.dmemreq_val    )
    connect( self.dmemreq_rdy  , self.ictrl.dmemreq_rdy    )

    connect( self.dmemresp_val , self.ictrl.dmemresp_val   )
    connect( self.dmemresp_rdy , self.ictrl.dmemresp_rdy   )

    connect( self.inst        , self.ictrl.inst        )
    connect( self.br_eq       , self.ictrl.br_eq       )
    connect( self.inst_en     , self.ictrl.inst_en     )
    connect( self.inst_rst    , self.ictrl.inst_rst    )
    connect( self.rd_addr0    , self.ictrl.rd_addr0    )
    connect( self.rd_addr1    , self.ictrl.rd_addr1    )
    connect( self.rf_wen      , self.ictrl.rf_wen      )
    connect( self.rf_waddr    , self.ictrl.rf_waddr    )
    connect( self.alu_fn      , self.ictrl.alu_fn      )
    connect( self.op0_mux_sel , self.ictrl.op0_mux_sel )
    connect( self.op1_mux_sel , self.ictrl.op1_mux_sel )
    connect( self.wb_mux_sel  , self.ictrl.wb_mux_sel  )
    connect( self.mreq_type   , self.ictrl.mreq_type   )
    connect( self.pc_mux_sel  , self.ictrl.pc_mux_sel  )
    connect( self.pc_reg_en   , self.ictrl.pc_reg_en   )
    connect( self.status_en   , self.ictrl.status_en   )

#--- gen-harness : end cut ---------------------------------------------

#=========================================================================
# Pipelined Parc Processor
#=========================================================================

class ParcProc5stBypass( Model ):

  def __init__( self, nbits, reset_vector=0 ):

    #---------------------------------------------------------------------
    # Declare Interface
    #---------------------------------------------------------------------

    mreq  = pmlib.mem_msgs.MemReqParams ( nbits, nbits )
    mresp = pmlib.mem_msgs.MemRespParams( nbits )

    # Test Manager Interface

    self.status        = OutPort ( 32 )
    self.go            = InPort  ( 1  )

    # Instruction Memory Request/Response Interface

    self.imemreq_msg  = OutPort ( mreq.nbits )
    self.imemreq_val  = OutPort ( 1 )
    self.imemreq_rdy  = InPort  ( 1 )

    self.imemresp_msg = InPort  ( mresp.nbits )
    self.imemresp_val = InPort  ( 1 )
    self.imemresp_rdy = OutPort ( 1 )

    # Data Memory Request/Response Interface

    self.dmemreq_msg  = OutPort ( mreq.nbits )
    self.dmemreq_val  = OutPort ( 1 )
    self.dmemreq_rdy  = InPort  ( 1 )

    self.dmemresp_msg = InPort  ( mresp.nbits )
    self.dmemresp_val = InPort  ( 1 )
    self.dmemresp_rdy = OutPort ( 1 )

    #---------------------------------------------------------------------
    # Static elaboration
    #---------------------------------------------------------------------

    self.ctrl  = ParcProc5stBypassCtrl ( nbits )
    self.dpath = ParcProc5stBypassDpath( nbits, reset_vector=reset_vector )

    # Test Manager Signals

    connect( self.status       , self.dpath.status        )
    connect( self.go           , self.ctrl.go             )

    # Instruction Memory Request/Response Signals

    connect( self.imemreq_msg  , self.dpath.imemreq_msg   )
    connect( self.imemreq_val  , self.ctrl.imemreq_val    )
    connect( self.imemreq_rdy  , self.ctrl.imemreq_rdy    )

    connect( self.imemresp_msg , self.dpath.imemresp_msg  )
    connect( self.imemresp_val , self.ctrl.imemresp_val   )
    connect( self.imemresp_rdy , self.ctrl.imemresp_rdy   )

    # Data Memory Request/Response Signals

    connect( self.dmemreq_msg  , self.dpath.dmemreq_msg   )
    connect( self.dmemreq_val  , self.ctrl.dmemreq_val    )
    connect( self.dmemreq_rdy  , self.ctrl.dmemreq_rdy    )

    connect( self.dmemresp_msg , self.dpath.dmemresp_msg  )
    connect( self.dmemresp_val , self.ctrl.dmemresp_val   )
    connect( self.dmemresp_rdy , self.ctrl.dmemresp_rdy   )

    # Add Control/Status Signal Connections Here!!!





#--- gen-harness : begin cut ---------------------------------------------

    # Control Signals

    connect( self.ctrl.inst        , self.dpath.inst        )
    connect( self.ctrl.br_eq       , self.dpath.br_eq       )
    connect( self.ctrl.inst_en     , self.dpath.inst_en     )
    connect( self.ctrl.inst_rst    , self.dpath.inst_rst    )
    connect( self.ctrl.rd_addr0    , self.dpath.rd_addr0    )
    connect( self.ctrl.rd_addr1    , self.dpath.rd_addr1    )
    connect( self.ctrl.rf_wen      , self.dpath.rf_wen      )
    connect( self.ctrl.rf_waddr    , self.dpath.rf_waddr    )
    connect( self.ctrl.alu_fn      , self.dpath.alu_fn      )
    connect( self.ctrl.op0_mux_sel , self.dpath.op0_mux_sel )
    connect( self.ctrl.op1_mux_sel , self.dpath.op1_mux_sel )
    connect( self.ctrl.wb_mux_sel  , self.dpath.wb_mux_sel  )
    connect( self.ctrl.mreq_type   , self.dpath.mreq_type   )
    connect( self.ctrl.pc_mux_sel  , self.dpath.pc_mux_sel  )
    connect( self.ctrl.pc_reg_en   , self.dpath.pc_reg_en   )
    connect( self.ctrl.status_en   , self.dpath.status_en   )

#--- gen-harness : end cut ---------------------------------------------

  #-----------------------------------------------------------------------
  # Line tracing
  #-----------------------------------------------------------------------

  def line_trace( self ):
    return " "
  #  line =  "state: {:2}  pc: {:3x}  inst {:5}".format(
  #      state_to_str[self.ctrl.state.value.uint],
  #      self.dpath.pc.value.uint,
  #      isa.inst_to_str[self.ctrl.inst_type.out.value.uint] )
  #  return line

