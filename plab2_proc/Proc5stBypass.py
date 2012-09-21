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
from ProcIterParcV1 import ProcIterParcV1Dpath, ProcIterParcV1Ctrl
#--- gen-harness : end cut ---------------------------------------------

#=========================================================================
# 5-Stage Pipelined Parc Processor Datapath
#=========================================================================

class Proc5stBypassDpath(Model):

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
    self.wr_en        = InPort  ( 1 )
    self.wr_addr      = InPort  ( 5 )
    self.alu_sel      = InPort  ( 4 )
    self.rd_mux0_sel  = InPort  ( 1 )
    self.rd_mux1_sel  = InPort  ( 2 )
    self.wr_mux_sel   = InPort  ( 2 )
    self.mreq_type    = InPort  ( 1 )
    self.pc_mux_sel   = InPort  ( 2 )
    self.pc_reg_en    = InPort  ( 1 )
    self.status_en    = InPort  ( 1 )

    # TEMPORARY: Wrapper Connections

    self.idpath = ProcIterParcV1Dpath( nbits, reset_vector )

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
    connect( self.wr_en       , self.idpath.wr_en       )
    connect( self.wr_addr     , self.idpath.wr_addr     )
    connect( self.alu_sel     , self.idpath.alu_sel     )
    connect( self.rd_mux0_sel , self.idpath.rd_mux0_sel )
    connect( self.rd_mux1_sel , self.idpath.rd_mux1_sel )
    connect( self.wr_mux_sel  , self.idpath.wr_mux_sel  )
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

class Proc5stBypassCtrl( Model ):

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
    self.wr_en         = OutPort ( 1 )
    self.wr_addr       = OutPort ( 5 )
    self.alu_sel       = OutPort ( 4 )
    self.rd_mux0_sel   = OutPort ( 1 )
    self.rd_mux1_sel   = OutPort ( 2 )
    self.wr_mux_sel    = OutPort ( 2 )
    self.mreq_type     = OutPort ( 1 )
    self.pc_mux_sel    = OutPort ( 2 )
    self.pc_reg_en     = OutPort ( 1 )
    self.status_en     = OutPort ( 1 )

    # TEMPORARY: Wrapper Connections

    self.ictrl = ProcIterParcV1Ctrl( nbits )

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
    connect( self.wr_en       , self.ictrl.wr_en       )
    connect( self.wr_addr     , self.ictrl.wr_addr     )
    connect( self.alu_sel     , self.ictrl.alu_sel     )
    connect( self.rd_mux0_sel , self.ictrl.rd_mux0_sel )
    connect( self.rd_mux1_sel , self.ictrl.rd_mux1_sel )
    connect( self.wr_mux_sel  , self.ictrl.wr_mux_sel  )
    connect( self.mreq_type   , self.ictrl.mreq_type   )
    connect( self.pc_mux_sel  , self.ictrl.pc_mux_sel  )
    connect( self.pc_reg_en   , self.ictrl.pc_reg_en   )
    connect( self.status_en   , self.ictrl.status_en   )

#--- gen-harness : end cut ---------------------------------------------

#=========================================================================
# Pipelined Parc Processor
#=========================================================================

class Proc5stBypass( Model ):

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

    self.ctrl  = Proc5stBypassCtrl ( nbits )
    self.dpath = Proc5stBypassDpath( nbits, reset_vector=reset_vector )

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
    connect( self.ctrl.wr_en       , self.dpath.wr_en       )
    connect( self.ctrl.wr_addr     , self.dpath.wr_addr     )
    connect( self.ctrl.alu_sel     , self.dpath.alu_sel     )
    connect( self.ctrl.rd_mux0_sel , self.dpath.rd_mux0_sel )
    connect( self.ctrl.rd_mux1_sel , self.dpath.rd_mux1_sel )
    connect( self.ctrl.wr_mux_sel  , self.dpath.wr_mux_sel  )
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

