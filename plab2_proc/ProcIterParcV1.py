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

#-------------------------------------------------------------------------
# Constants
#-------------------------------------------------------------------------

STATE_F  = 0
STATE_D  = 1
STATE_AA = 2
STATE_AW = 3
STATE_MA = 4
STATE_MR = 5
STATE_MW = 6

state_to_str = {
  STATE_F  : "F",
  STATE_D  : "D",
  STATE_AA : "AA",
  STATE_AW : "AW",
  STATE_MA : "MA",
  STATE_MR : "MR",
  STATE_MW : "MW",
}

#=========================================================================
# Iterative ParcV1 Processor Control
#=========================================================================

class ProcIterParcV1Ctrl( Model ):

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( self, nbits ):
    self.mreq = mreq = pmlib.mem_msgs.MemReqParams( nbits, nbits )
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

    # Control Signals

    self.rd_addr0     = OutPort( 5 )
    self.rd_addr1     = OutPort( 5 )
    self.wr_en        = OutPort( 1 )
    self.wr_addr      = OutPort( 5 )
    self.alu_sel      = OutPort( 1 )
    self.rd_mux0_sel  = OutPort( 1 )
    self.rd_mux1_sel  = OutPort( 2 )
    self.wr_mux_sel   = OutPort( 2 )

    # PC
    self.pc = Wire(nbits)
    connect( self.pc , self.imem_req_msg[ mreq.addr_slice ] )
    #self.pc = pmlib.regs.RegEn(nbits)
    #connect( self.pc.en , self.imem_req_rdy )
    #connect( self.pc.out, self.imem_req_msg )
    # TODO: throw error when connecting an InPort to a constant!
    connect( self.imem_req_val, 1 )

    # Inst
    self.inst = Wire(nbits)
    #self.inst = pmlib.regs.RegEn(nbits)
    #connect( self.inst.en , self.imem_resp_val )
    #connect( self.inst.in_, self.imem_resp_msg )

    #self.inst_mux = pmlib.muxes.Mux2(32)
    #connect( self.inst_mux.sel   , self.imem_resp_rdy )
    #connect( self.inst_mux.in_[0], self.inst.out      )
    #connect( self.inst_mux.in_[1], self.imem_resp_msg )

    # Instruction Decoder
    self.inst_type = DecodeInstType()
    connect( self.inst,     self.inst_type.in_ )

    self.ctrl_signals = DecodeCtrlSignals()
    connect( self.inst,           self.ctrl_signals.inst_bits )
    connect( self.inst_type.out,  self.ctrl_signals.inst_type )
    connect( self.rd_addr0,       self.ctrl_signals.rd_addr0  )
    connect( self.rd_addr1,       self.ctrl_signals.rd_addr1  )
    connect( self.wr_en,          self.ctrl_signals.wr_en     )
    connect( self.wr_addr,        self.ctrl_signals.wr_addr   )
    connect( self.alu_sel,        self.ctrl_signals.alu_sel   )
    connect( self.rd_mux0_sel,    self.ctrl_signals.rd_mux0   )
    connect( self.rd_mux1_sel,    self.ctrl_signals.rd_mux1   )
    connect( self.wr_mux_sel,     self.ctrl_signals.wr_mux    )

    self.state    = Wire(3)
    self.dispatch = Wire(3)

  @posedge_clk
  def seq_logic(self):
    #print self.state.value, self.imem_req_val.value, self.imem_resp_val.value
    if self.reset.value:
      self.pc.next = 0
      self.state.next = STATE_F
    else:
      if self.imem_req_val.value and self.imem_req_rdy.value:
        self.pc.next    = self.pc.value + 4
        self.state.next = STATE_D
      elif (self.state.value == STATE_D
            and self.imem_resp_val.value and self.imem_resp_rdy.value):
        self.state.next = self.dispatch.value
      # ALU states
      elif (self.state.value == STATE_AA):
        self.state.next = STATE_AW
      elif (self.state.value == STATE_AW):
        self.state.next = STATE_F
      # Memory states
      elif (self.state.value == STATE_MA):
        self.state.next = STATE_MR
      elif (self.state.value == STATE_MR):
        self.state.next = STATE_MW
      elif (self.state.value == STATE_MW):
        self.state.next = STATE_F

  @combinational
  def comb_logic(self):
    self.imem_req_val.value  = (self.state.value == STATE_F)
    #self.imem_resp_rdy.value = 1
    self.imem_resp_rdy.value = (self.state.value == STATE_D)
    self.dmem_req_val.value  = (self.state.value >  STATE_D)
    self.dmem_resp_rdy.value = (self.state.value >  STATE_D)

    if self.imem_resp_val.value and self.imem_resp_rdy.value:
      self.inst.value = self.imem_resp_msg.value[self.mreq.data_slice]
    elif self.state.value == STATE_F:
      self.inst.value = isa.NOP

    if   self.inst_type.out.value == isa.NOP:
      self.dispatch.value = STATE_F
    elif self.inst_type.out.value == isa.ADDIU:
      self.dispatch.value = STATE_AA
    elif self.inst_type.out.value == isa.ORI:
      self.dispatch.value = STATE_AA
    #elif self.inst_type.out.value == isa.LUI:
    #  self.dispatch.value = STATE_AA
    elif self.inst_type.out.value == isa.ADDU:
      self.dispatch.value = STATE_AA
    elif self.inst_type.out.value == isa.LW:
      self.dispatch.value = STATE_MA
    elif self.inst_type.out.value == isa.SW:
      self.dispatch.value = STATE_MA
    #elif self.inst_type.out.value == isa.JAL:
    #  self.dispatch.value = STATE_??
    #elif self.inst_type.out.value == isa.JR:
    #  self.dispatch.value = STATE_??
    #elif self.inst_type.out.value == isa.BNE:
    #  self.dispatch.value = STATE_??


#=========================================================================
# Iterative ParcV1 Processor Datapath
#=========================================================================

class ProcIterParcV1Dpath(Model):

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( self, nbits ):

    self.rd_addr0     = InPort( 5 )
    self.rd_addr1     = InPort( 5 )
    self.wr_en        = InPort( 1 )
    self.wr_addr      = InPort( 5 )
    self.alu_sel      = InPort( 1 )
    self.rd_mux0_sel  = InPort( 1 )
    self.rd_mux1_sel  = InPort( 2 )
    self.wr_mux_sel   = InPort( 2 )

    self.rf = RegisterFile( nbits=nbits, nregs=32, rd_ports=2 )
    connect( self.rf.rd_addr[0], self.rd_addr0 )
    connect( self.rf.rd_addr[1], self.rd_addr1 )
    connect( self.rf.wr_addr,    self.wr_addr  )
    connect( self.rf.wr_en,      self.wr_en    )

    self.rd_mux0 = pmlib.muxes.Mux2( nbits )
    connect( self.rd_mux0_sel,   self.rd_mux0.sel    )
    connect( self.rf.rd_data[0], self.rd_mux0.in_[0] )
    #connect( self.rf.rd_data[0], self.rd_mux0.in_[1] )

    self.rd_mux1 = pmlib.muxes.Mux3( nbits )
    connect( self.rd_mux1_sel,   self.rd_mux1.sel    )
    connect( self.rf.rd_data[1], self.rd_mux1.in_[0] )
    #connect( self.rf.rd_data[1], self.rd_mux1.in_[1] )
    #connect( self.rf.rd_data[1], self.rd_mux1.in_[2] )

    self.alu = ALU( nbits=nbits )
    connect( self.alu_sel,       self.alu.sel )
    connect( self.rd_mux0.out,   self.alu.in0 )
    connect( self.rd_mux1.out,   self.alu.in1 )

    self.wr_mux  = pmlib.muxes.Mux3( nbits )
    connect( self.wr_mux_sel,    self.wr_mux.sel    )
    connect( self.alu.out,       self.wr_mux.in_[0] )
    #connect( self.rf.wr_data,    self.wr_mux.in_[1] )
    #connect( self.rf.wr_data,    self.wr_mux.in_[2] )
    connect( self.wr_mux.out,    self.rf.wr_data    )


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

    connect( self.ctrl.status_msg,    self.status_msg )
    connect( self.ctrl.status_go,     self.status_go  )

    connect( self.ctrl.imem_req_msg,  self.imem_req_msg )
    connect( self.ctrl.imem_req_val,  self.imem_req_val )
    connect( self.ctrl.imem_req_rdy,  self.imem_req_rdy )

    connect( self.ctrl.imem_resp_msg, self.imem_resp_msg )
    connect( self.ctrl.imem_resp_val, self.imem_resp_val )
    connect( self.ctrl.imem_resp_rdy, self.imem_resp_rdy )

    connect( self.ctrl.dmem_req_msg,  self.dmem_req_msg )
    connect( self.ctrl.dmem_req_val,  self.dmem_req_val )
    connect( self.ctrl.dmem_req_rdy,  self.dmem_req_rdy )

    connect( self.ctrl.dmem_resp_msg, self.dmem_resp_msg )
    connect( self.ctrl.dmem_resp_val, self.dmem_resp_val )
    connect( self.ctrl.dmem_resp_rdy, self.dmem_resp_rdy )

    connect( self.ctrl.rd_addr0,    self.dpath.rd_addr0    )
    connect( self.ctrl.rd_addr1,    self.dpath.rd_addr1    )
    connect( self.ctrl.wr_en,       self.dpath.wr_en       )
    connect( self.ctrl.wr_addr,     self.dpath.wr_addr     )
    connect( self.ctrl.alu_sel,     self.dpath.alu_sel     )
    connect( self.ctrl.rd_mux0_sel, self.dpath.rd_mux0_sel )
    connect( self.ctrl.rd_mux1_sel, self.dpath.rd_mux1_sel )
    connect( self.ctrl.wr_mux_sel,  self.dpath.wr_mux_sel  )

  #-----------------------------------------------------------------------
  # Line tracing
  #-----------------------------------------------------------------------

  def state_trace( self ):
    line =  "state: {:2} ".format( state_to_str[self.ctrl.state.value.uint]  )
    line += " inst: {:5} ".format( isa.inst_to_str[self.ctrl.inst_type.out.value.uint] )
    return line

  def ctrl_trace( self ):
    line =  "{:2} {:6} {} {} {} {} {}".format(
             state_to_str[self.ctrl.state.value.uint],
             isa.inst_to_str[self.ctrl.inst_type.out.value.uint],
             self.dpath.rd_addr0.value.uint,
             self.dpath.rd_addr1.value.uint,
             self.dpath.wr_en.value.uint,
             self.dpath.wr_addr.value.uint,
             self.dpath.alu_sel.value.uint,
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
