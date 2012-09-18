#=========================================================================
# Lab 1 - Iterative ParcV1 Processor
#=========================================================================

from pymtl import *
import pmlib

from DecodeInstType    import DecodeInstType
from DecodeCtrlSignals import DecodeCtrlSignals
from RegisterFile      import RegisterFile
from ALU               import ALU

import ParcISA as isa
import pmlib


#=========================================================================
# Branch Target Unit
#=========================================================================

class BranchTarget(Model):

  def __init__( self, nbits ):
    self.nbits = nbits
    self.pc_4  = InPort(  nbits )
    self.imm   = InPort(  16    )
    self.out   = OutPort( nbits )

  @combinational
  def comb_logic( self ):
    # Verilog: wire [31:0] branch_targ = pc_plus4 + ( imm_sext << 2 );
    self.out.value = ( self.pc_4.value +
                     ( self.imm.value.sext( self.nbits ) << 2 ) )

#=========================================================================
# Jump Target Unit
#=========================================================================

class JumpTarget(Model):

  def __init__( self, nbits ):
    self.nbits = nbits
    self.pc_4  = InPort(  nbits )
    self.tgt   = InPort(  26    )
    self.out   = OutPort( nbits )

  @combinational
  def comb_logic( self ):
    # Verilog: wire [31:0] jump_targ = { pc_plus4[31:28], inst_targ, 2'b0 };
    self.out.value = concat( [self.pc_4.value[28:32],
                              self.tgt.value, Bits(2, 0)] )


#=========================================================================
# Iterative ParcV1 Processor Datapath
#=========================================================================

class ProcIterParcV1Dpath(Model):

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( self, nbits ):

    self.mreq = mreq = pmlib.mem_msgs.MemReqParams( nbits, nbits )
    mresp = pmlib.mem_msgs.MemRespParams( nbits )

    self.imem_req_msg  = OutPort (mreq.nbits)
    self.imem_resp_msg = InPort  (mresp.nbits)

    self.dmem_req_msg  = OutPort (mreq.nbits)
    self.dmem_resp_msg = InPort  (mresp.nbits)

    # TODO: make this a port bundle!
    self.inst         = OutPort( nbits )
    self.inst_en      = InPort( 1 )
    self.inst_rst     = InPort( 1 )

    self.rd_addr0     = InPort( 5 )
    self.rd_addr1     = InPort( 5 )
    self.wr_en        = InPort( 1 )
    self.wr_addr      = InPort( 5 )
    self.alu_sel      = InPort( 4 )
    self.rd_mux0_sel  = InPort( 1 )
    self.rd_mux1_sel  = InPort( 2 )
    self.wr_mux_sel   = InPort( 2 )
    self.mreq_type    = InPort( 1 )
    self.pc_mux_sel   = InPort( 2 )
    self.pc_reg_en    = InPort( 1 )

    self.br_eq        = OutPort( 1 )

    # Wires for quick acces to variables

    self.pc           = Wire( nbits )

    #---------------------------------------------------------------------
    # P Stage
    #---------------------------------------------------------------------

    # PC Mux

    self.pc_mux = pmlib.muxes.Mux4( nbits )
    connect( self.pc_mux.sel,    self.pc_mux_sel  )

    #---------------------------------------------------------------------
    # F Stage
    #---------------------------------------------------------------------

    # PC Register

    self.pc_reg = pmlib.regs.RegEnRst( nbits )
    connect( self.pc_reg.in_, self.pc_mux.out )
    connect( self.pc_reg.en,  self.pc_reg_en  )
    connect( self.pc_reg.out, self.pc )

    # PC+4 Incrementer

    self.pc_4 = pmlib.arith.Incrementer( nbits, 4 )
    connect( self.pc_4.in_, self.pc )

    # Instruction Memory Request

    connect( self.imem_req_msg[ mreq.addr_slice ], self.pc_reg.out )

    #---------------------------------------------------------------------
    # D Stage
    #---------------------------------------------------------------------

    # Instruction Register

    self.inst_reg = pmlib.regs.RegEnRst( nbits )
    connect( self.inst_reg.in_,
             self.imem_resp_msg[self.mreq.data_slice] )
    connect( self.inst_reg.en,    self.inst_en    )
    connect( self.inst_reg.out,   self.inst )
    # TODO: figure out a way to reset inst to nop in P stage?
    #connect( self.inst_reg.reset, self.inst_rst   )

    # Register File

    self.rf = RegisterFile( nbits=nbits, nregs=32, rd_ports=2 )
    connect( self.rf.rd_addr[0], self.rd_addr0 )
    connect( self.rf.rd_addr[1], self.rd_addr1 )

    # Sign Extender

    self.sext = pmlib.arith.SignExtender( in_nbits = 16, out_nbits = nbits )
    connect( self.inst[isa.IMM], self.sext.in_ )

    # Zero Extender

    self.zext = pmlib.arith.ZeroExtender( in_nbits = 16, out_nbits = nbits )
    connect( self.inst[isa.IMM], self.zext.in_ )

    # Operand 0 Mux

    self.rd_mux0 = pmlib.muxes.Mux2( nbits )
    connect( self.rd_mux0_sel,   self.rd_mux0.sel    )
    connect( self.rf.rd_data[0], self.rd_mux0.in_[0] )
    connect( self.rd_mux0.in_[1], 16 )

    # Operand 1 Mux

    self.rd_mux1 = pmlib.muxes.Mux3( nbits )
    connect( self.rd_mux1_sel,   self.rd_mux1.sel    )
    connect( self.rf.rd_data[1], self.rd_mux1.in_[0] )
    connect( self.zext.out,      self.rd_mux1.in_[1] )
    connect( self.sext.out,      self.rd_mux1.in_[2] )

    # Branch Target

    self.br_tgt = BranchTarget( nbits )
    connect( self.br_tgt.pc_4,   self.pc_4.out      )
    connect( self.br_tgt.imm,    self.inst[isa.IMM] )

    # Jump Target

    self.j_tgt = JumpTarget( nbits )
    connect( self.j_tgt.pc_4,    self.pc_4.out      )
    connect( self.j_tgt.tgt,     self.inst[isa.TGT] )

    #---------------------------------------------------------------------
    # X Stage
    #---------------------------------------------------------------------

    # Operand 0 Register

    self.rd_reg0 = pmlib.regs.Reg( nbits )
    connect( self.rd_mux0.out, self.rd_reg0.in_ )

    # Operand 1 Register

    self.rd_reg1 = pmlib.regs.Reg( nbits )
    connect( self.rd_mux1.out, self.rd_reg1.in_ )

    # ALU

    self.alu = ALU( nbits=nbits )
    connect( self.alu_sel,       self.alu.sel )
    connect( self.rd_reg0.out,   self.alu.in0 )
    connect( self.rd_reg1.out,   self.alu.in1 )

    # Store Data Register

    self.wdata_reg = pmlib.regs.Reg( nbits )
    connect( self.rf.rd_data[1], self.wdata_reg.in_ )

    # Data Memory Request

    connect( self.mreq_type,     self.dmem_req_msg[ mreq.type_slice ]  )
    connect( self.alu.out,       self.dmem_req_msg[ mreq.addr_slice ]  )
    connect( self.wdata_reg.out, self.dmem_req_msg[ mreq.data_slice ]  )

    #---------------------------------------------------------------------
    # M Stage
    #---------------------------------------------------------------------

    # ALU Output Register

    self.alu_reg = pmlib.regs.Reg( nbits )
    connect( self.alu.out, self.alu_reg.in_ )

    # BNE Comparator

    self.br_cmp = pmlib.arith.ZeroComparator( nbits )
    connect( self.alu.out, self.br_cmp.in_ )
    connect( self.br_eq,   self.br_cmp.out )

    #---------------------------------------------------------------------
    # W Stage
    #---------------------------------------------------------------------

    # Load Data Register

    self.dmem_reg = pmlib.regs.Reg( nbits )
    connect( self.dmem_resp_msg[ mresp.data_slice ], self.dmem_reg.in_ )

    # Register Write Data Mux

    self.wr_mux  = pmlib.muxes.Mux3( nbits )
    connect( self.wr_mux_sel,    self.wr_mux.sel    )
    connect( self.alu_reg.out,   self.wr_mux.in_[0] )
    connect( self.dmem_reg.out,  self.wr_mux.in_[1] )
    connect( self.pc_4.out,      self.wr_mux.in_[2] )

    # Register Write

    connect( self.rf.wr_en,   self.wr_en      )
    connect( self.rf.wr_addr, self.wr_addr    )
    connect( self.rf.wr_data, self.wr_mux.out )

    #---------------------------------------------------------------------
    # P Stage
    #---------------------------------------------------------------------

    # PC Mux Inputs

    connect( self.pc_mux.in_[0], self.pc_4.out    )
    connect( self.pc_mux.in_[1], self.br_tgt.out  )
    connect( self.pc_mux.in_[2], self.j_tgt.out   )
    connect( self.pc_mux.in_[3], self.rd_reg0.out )

#-------------------------------------------------------------------------
# Constants
#-------------------------------------------------------------------------
# TODO: should put in control, but we need this for line tracing...

STATE_P  =  0
STATE_F  =  1
STATE_D  =  2
STATE_AA =  3
STATE_AW =  4
STATE_MA =  5
STATE_MR =  6
STATE_MW =  7
STATE_BA =  8
STATE_BW =  9
STATE_JL = 10
STATE_JR = 11

state_to_str = {
  STATE_P  : "P",
  STATE_F  : "F",
  STATE_D  : "D",
  STATE_AA : "AA",
  STATE_AW : "AW",
  STATE_MA : "MA",
  STATE_MR : "MR",
  STATE_MW : "MW",
  STATE_BA : "BA",
  STATE_BW : "BW",
  STATE_JL : "JL",
  STATE_JR : "JR",
}

#=========================================================================
# Iterative ParcV1 Processor Control
#=========================================================================

class ProcIterParcV1Ctrl( Model ):

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( self, nbits ):

    self.status_msg    = OutPort (32)
    self.status_go     = InPort  (1 )

    self.imem_req_val  = OutPort (1 )
    self.imem_req_rdy  = InPort  (1 )

    self.imem_resp_val = InPort  (1 )
    self.imem_resp_rdy = OutPort (1 )

    self.dmem_req_val  = OutPort (1 )
    self.dmem_req_rdy  = InPort  (1 )

    self.dmem_resp_val = InPort  (1 )
    self.dmem_resp_rdy = OutPort (1 )

    # Control Signals

    self.inst         = InPort( nbits )
    self.inst_en      = OutPort( 1 )
    self.inst_rst     = OutPort( 1 )
    self.rd_addr0     = OutPort( 5 )
    self.rd_addr1     = OutPort( 5 )
    self.wr_en        = OutPort( 1 )
    self.wr_addr      = OutPort( 5 )
    self.alu_sel      = OutPort( 4 )
    self.rd_mux0_sel  = OutPort( 1 )
    self.rd_mux1_sel  = OutPort( 2 )
    self.wr_mux_sel   = OutPort( 2 )
    self.mreq_type    = OutPort( 1 )
    self.pc_mux_sel   = OutPort( 2 )
    self.pc_reg_en    = OutPort( 1 )

    self.br_eq        = InPort( 1 )

    # Instruction Decoder

    self.inst_type = DecodeInstType()
    connect( self.inst,     self.inst_type.in_ )

    # Control Signal Generator

    self.ctrl_signals = DecodeCtrlSignals()
    connect( self.inst,           self.ctrl_signals.inst_bits   )
    connect( self.inst_type.out,  self.ctrl_signals.inst_type   )
    connect( self.rd_addr0,       self.ctrl_signals.rd_addr0    )
    connect( self.rd_addr1,       self.ctrl_signals.rd_addr1    )
    #connect( self.wr_en,          self.ctrl_signals.wr_en       )
    connect( self.wr_addr,        self.ctrl_signals.wr_addr     )
    connect( self.alu_sel,        self.ctrl_signals.alu_sel     )
    connect( self.rd_mux0_sel,    self.ctrl_signals.rd_mux0     )
    connect( self.rd_mux1_sel,    self.ctrl_signals.rd_mux1     )
    connect( self.wr_mux_sel,     self.ctrl_signals.wr_mux      )
    connect( self.mreq_type,      self.ctrl_signals.mreq_type   )
    #connect( self.pc_mux_sel,     self.ctrl_signals.pc_mux      )

    self.state    = Wire(4)
    self.dispatch = Wire(4)

    self.t_wr_en = Wire(1)
    connect( self.wr_en,          self.t_wr_en     )

  @posedge_clk
  def seq_logic(self):
    #print self.state.value, self.imem_req_val.value, self.imem_resp_val.value
    if self.reset.value:
      self.state.next = STATE_P
    else:
      if   (self.state.value == STATE_P
            and self.imem_req_val.value  and self.imem_req_rdy.value):
        self.state.next = STATE_F
      elif (self.state.value == STATE_F
            and self.imem_resp_val.value and self.imem_resp_rdy.value):
        self.state.next = STATE_D
      elif (self.state.value == STATE_D):
        self.state.next = self.dispatch.value
      # ALU states
      elif (self.state.value == STATE_AA):
        self.state.next = STATE_AW
      elif (self.state.value == STATE_AW):
        self.state.next = STATE_P
      # Memory states
      # TODO: wait for val & rdy!!!!
      elif (self.state.value == STATE_MA):
        self.state.next = STATE_MR
      elif (self.state.value == STATE_MR):
        self.state.next = STATE_MW
      elif (self.state.value == STATE_MW):
        self.state.next = STATE_P
      # Branch states
      elif (self.state.value == STATE_BA):
        self.state.next = STATE_BW
      elif (self.state.value == STATE_BW):
        self.state.next = STATE_P
      # Jump states
      elif (self.state.value == STATE_JL):
        self.state.next = STATE_P
      elif (self.state.value == STATE_JR):
        self.state.next = STATE_P


  @combinational
  def comb_logic(self):
    self.imem_req_val.value  = (self.state.value == STATE_P)
    self.imem_resp_rdy.value = 1
    self.dmem_req_val.value  = (self.state.value == STATE_MA)
    self.dmem_resp_rdy.value = 1
    # TODO: fix me!
    self.t_wr_en.value = ( self.ctrl_signals.wr_en.value and
                          (self.state.value == STATE_AW or
                           self.state.value == STATE_MW or
                           self.state.value == STATE_JL ))

    self.inst_en.value  = (self.imem_resp_val.value and
                           self.imem_resp_rdy.value)
    self.inst_rst.value = (self.state.value == STATE_P)

    if   self.inst_type.out.value == isa.NOP:
      self.dispatch.value = STATE_P
    elif self.inst_type.out.value == isa.ADDIU:
      self.dispatch.value = STATE_AA
    elif self.inst_type.out.value == isa.ORI:
      self.dispatch.value = STATE_AA
    elif self.inst_type.out.value == isa.LUI:
      self.dispatch.value = STATE_AA
    elif self.inst_type.out.value == isa.ADDU:
      self.dispatch.value = STATE_AA
    elif self.inst_type.out.value == isa.LW:
      self.dispatch.value = STATE_MA
    elif self.inst_type.out.value == isa.SW:
      self.dispatch.value = STATE_MA
    elif self.inst_type.out.value == isa.BNE:
      self.dispatch.value = STATE_BA
    elif self.inst_type.out.value == isa.JAL:
      self.dispatch.value = STATE_JL
    elif self.inst_type.out.value == isa.JR:
      self.dispatch.value = STATE_JR
    else:
      raise Exception("inst not implemented yet!")

    # TEMPORARY PC_MUX LOGIC
    if (self.state.value == STATE_D) and self.dispatch.value == STATE_P:
      self.pc_reg_en.value = 1
      self.pc_mux_sel.value = 0
    elif (self.state.value == STATE_AW):
      self.pc_reg_en.value = 1
      self.pc_mux_sel.value = 0
    elif (self.state.value == STATE_MW):
      self.pc_reg_en.value = 1
      self.pc_mux_sel.value = 0
    elif (self.state.value == STATE_BW) and self.br_eq.value:
      self.pc_reg_en.value = 1
      self.pc_mux_sel.value = 0
    elif (self.state.value == STATE_BW):
      self.pc_reg_en.value = 1
      self.pc_mux_sel.value = 1
    elif (self.state.value == STATE_JL):
      self.pc_reg_en.value = 1
      self.pc_mux_sel.value = 2
    elif (self.state.value == STATE_JR):
      self.pc_reg_en.value = 1
      self.pc_mux_sel.value = 3
    else:
      self.pc_reg_en.value = 0


#=========================================================================
# Iterative ParcV1 Processor
#=========================================================================

class ProcIterParcV1( Model ):

  def __init__( self, nbits ):

    #---------------------------------------------------------------------
    # Declare Interface
    #---------------------------------------------------------------------
    mreq  = pmlib.mem_msgs.MemReqParams( nbits, nbits )
    mresp = pmlib.mem_msgs.MemRespParams( nbits )

    self.status_msg    = OutPort (32)
    self.status_go     = InPort  (1 )

    self.imem_req_msg  = OutPort (mreq.nbits)
    self.imem_req_val  = OutPort (1 )
    self.imem_req_rdy  = InPort  (1 )

    self.imem_resp_msg = InPort  (mresp.nbits)
    self.imem_resp_val = InPort  (1 )
    self.imem_resp_rdy = OutPort (1 )

    self.dmem_req_msg  = OutPort (mreq.nbits)
    self.dmem_req_val  = OutPort (1 )
    self.dmem_req_rdy  = InPort  (1 )

    self.dmem_resp_msg = InPort  (mresp.nbits)
    self.dmem_resp_val = InPort  (1 )
    self.dmem_resp_rdy = OutPort (1 )

    #---------------------------------------------------------------------
    # Static elaboration
    #---------------------------------------------------------------------

    self.ctrl  = ProcIterParcV1Ctrl ( nbits )
    self.dpath = ProcIterParcV1Dpath( nbits )

    connect( self.ctrl.status_msg,     self.status_msg )
    connect( self.ctrl.status_go,      self.status_go  )

    connect( self.dpath.imem_req_msg,  self.imem_req_msg )
    connect( self.ctrl.imem_req_val,   self.imem_req_val )
    connect( self.ctrl.imem_req_rdy,   self.imem_req_rdy )

    connect( self.dpath.imem_resp_msg, self.imem_resp_msg )
    connect( self.ctrl.imem_resp_val,  self.imem_resp_val )
    connect( self.ctrl.imem_resp_rdy,  self.imem_resp_rdy )

    connect( self.dpath.dmem_req_msg,  self.dmem_req_msg )
    connect( self.ctrl.dmem_req_val,   self.dmem_req_val )
    connect( self.ctrl.dmem_req_rdy,   self.dmem_req_rdy )

    connect( self.dpath.dmem_resp_msg, self.dmem_resp_msg )
    connect( self.ctrl.dmem_resp_val,  self.dmem_resp_val )
    connect( self.ctrl.dmem_resp_rdy,  self.dmem_resp_rdy )

    connect( self.ctrl.inst,        self.dpath.inst        )
    connect( self.ctrl.inst_en,     self.dpath.inst_en     )
    connect( self.ctrl.inst_rst,    self.dpath.inst_rst    )
    connect( self.ctrl.rd_addr0,    self.dpath.rd_addr0    )
    connect( self.ctrl.rd_addr1,    self.dpath.rd_addr1    )
    connect( self.ctrl.wr_en,       self.dpath.wr_en       )
    connect( self.ctrl.wr_addr,     self.dpath.wr_addr     )
    connect( self.ctrl.alu_sel,     self.dpath.alu_sel     )
    connect( self.ctrl.rd_mux0_sel, self.dpath.rd_mux0_sel )
    connect( self.ctrl.rd_mux1_sel, self.dpath.rd_mux1_sel )
    connect( self.ctrl.wr_mux_sel,  self.dpath.wr_mux_sel  )
    connect( self.ctrl.mreq_type,   self.dpath.mreq_type   )
    connect( self.ctrl.pc_mux_sel,  self.dpath.pc_mux_sel  )
    connect( self.ctrl.pc_reg_en,   self.dpath.pc_reg_en   )
    connect( self.ctrl.br_eq,       self.dpath.br_eq       )

  #-----------------------------------------------------------------------
  # Line tracing
  #-----------------------------------------------------------------------

  def state_trace( self ):
    line =  "state: {:2} ".format( state_to_str[self.ctrl.state.value.uint]  )
    line += " pc: {:3} ".format( self.dpath.pc.value.uint )
    line += " inst: {:5} ".format( isa.inst_to_str[self.ctrl.inst_type.out.value.uint] )
    return line

  def ctrl_trace( self ):
    line =  "{:2} {:6} {}".format(
             state_to_str[self.ctrl.state.value.uint],
             isa.inst_to_str[self.ctrl.inst_type.out.value.uint],
             [
             self.dpath.rd_addr0.value.uint,
             self.dpath.rd_addr1.value.uint,
             self.dpath.wr_en.value.uint,
             self.dpath.wr_addr.value.uint,
             self.dpath.alu_sel.value.uint,
             self.dpath.rd_mux0_sel.value.uint,
             self.dpath.rd_mux1_sel.value.uint,
             self.dpath.wr_mux_sel.value.uint,
             ]
            )
    return line

  def ireq_trace( self ):
    # TODO: overload valrdy_to_str() to to_str()
    imem_req_str  = pmlib.valrdy.valrdy_to_str( self.imem_req_msg.value,
                                                self.imem_req_val.value,
                                                self.imem_req_rdy.value )
    return "{}".format( imem_req_str )

  def iresp_trace( self ):
    imem_resp_str = pmlib.valrdy.valrdy_to_str( self.imem_resp_msg.value,
                                                self.imem_resp_val.value,
                                                self.imem_resp_rdy.value )
    return "{}".format( imem_resp_str )

  #def dreq_trace( self ):
  #  # TODO: overload valrdy_to_str() to to_str()
  #  imem_req_str  = pmlib.valrdy.valrdy_to_str( self.imem_req_msg.value,
  #                                              self.imem_req_val.value,
  #                                              self.imem_req_rdy.value )
  #  return "pc: {}".format( imem_req_str )

  #def dresp_trace( self ):
  #  imem_resp_str = pmlib.valrdy.valrdy_to_str( self.imem_resp_msg.value,
  #                                              self.imem_resp_val.value,
  #                                              self.imem_resp_rdy.value )
  #  return "inst: {}".format( imem_resp_str )
