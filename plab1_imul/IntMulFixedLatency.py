#=========================================================================
# Lab 1 - Fixed Latency Integer Multiplier Unit 
#=========================================================================

from pymtl import *
from pmlib import *

#-------------------------------------------------------------------------
# Fixed Latency Integer Multiplier Datapath
#-------------------------------------------------------------------------

class IntMulFixedLatencyDpath( Model ):

  def __init__( self, bits ):

    #---------------------------------------------------------------------
    # local constants
    #---------------------------------------------------------------------

    result_bits  = 2*bits
    self.bits = bits

    #---------------------------------------------------------------------
    # Interface Ports 
    #---------------------------------------------------------------------

    self.clk   = InPort( 1 )
    self.reset = InPort( 1 ) 

    self.mulreq_msg_a = InPort( bits )
    self.mulreq_msg_b = InPort( bits )
    self.mulresp_msg_result = OutPort( result_bits )

    #---------------------------------------------------------------------
    # Status Signals
    #---------------------------------------------------------------------

    self.a_msb   = OutPort( 1 )
    self.b_msb   = OutPort( 1 )

    #---------------------------------------------------------------------
    # Control Signals
    #---------------------------------------------------------------------

    self.result_en      = InPort( 1 )
    self.a_mux_sel      = InPort( 1 )  
    self.b_mux_sel      = InPort( 1 )
    self.result_mux_sel = InPort( 1 )
    self.sign_mux_sel   = InPort( 1 )

    #---------------------------------------------------------------------
    # Wires
    #---------------------------------------------------------------------

    self.zero_res = Wire( 2*bits )
    connect( self.zero_res, 0 )

    self.a_shift_out = Wire( result_bits )
    self.b_shift_out = Wire( bits )
    self.add_mux_out = Wire( result_bits ) 

    #---------------------------------------------------------------------
    # Static Elaboration 
    #---------------------------------------------------------------------

    #---------------------------------------------------------------------
    # combinational logic before a_reg 
    #---------------------------------------------------------------------

    # unsign a
    self.unsign_a = UnSign( bits )
    connect( self.unsign_a.in_, self.mulreq_msg_a )

    # zero extend
    self.zero_extend_a = ZeroExtend( bits )
    connect( self.zero_extend_a.in_, self.unsign_a.out )

    # a_mux
    self.a_mux = m = Mux2( result_bits )
    connect({
      m.in0 : self.zero_extend_a.out,
      m.in1 : self.a_shift_out,
      m.sel : self.a_mux_sel
    })

    #---------------------------------------------------------------------
    # combinational logic before b_reg 
    #---------------------------------------------------------------------

    # unsign b
    self.unsign_b = UnSign( bits )
    connect( self.unsign_b.in_, self.mulreq_msg_b )

    # b_mux
    self.b_mux = m = Mux2( bits )
    connect({
      m.in0 : self.unsign_b.out,
      m.in1 : self.b_shift_out,
      m.sel : self.b_mux_sel
    })

    #---------------------------------------------------------------------
    # combinational logic before result_reg 
    #---------------------------------------------------------------------

    # result_mux
    self.result_mux = m = Mux2( result_bits )
    connect({
      m.in0 : self.zero_res, 
      m.in1 : self.add_mux_out,
      m.sel : self.result_mux_sel
    })

    #---------------------------------------------------------------------
    # registers: a_reg, b_reg, result_reg 
    #---------------------------------------------------------------------

    # a_reg
    self.a_reg = Reg( result_bits )
    connect( self.a_reg.in_, self.a_mux.out )

    # b_reg
    self.b_reg = Reg( bits )
    connect( self.b_reg.in_, self.b_mux.out )
 
    # result register 
    self.result_reg = m = RegEn( result_bits )
    connect({
      m.in_ : self.result_mux.out,
      m.en  : self.result_en
    })

    #---------------------------------------------------------------------
    # combinational logic after a_reg 
    #---------------------------------------------------------------------

    # shifter after a_reg
    self.a_shift = m = ShiftLogLeft( result_bits )
    connect({
      m.in0 : self.a_reg.out,
      m.in1 : 1
    })

    connect( self.a_shift.out, self.a_shift_out )

    #---------------------------------------------------------------------
    # combinational logic after b_reg 
    #---------------------------------------------------------------------

    # shifter after b_reg 
    self.b_shift = m = ShiftLogRight( bits )
    connect({
      m.in0 : self.b_reg.out,
      m.in1 : 1
    })

    connect( self.b_shift.out, self.b_shift_out )

    #---------------------------------------------------------------------
    # combinational logic after result_reg 
    #---------------------------------------------------------------------

    # adder 
    self.adder = m = Adder( result_bits )
    connect({
      m.in0 : self.a_reg.out,
      m.in1 : self.result_reg.out
    })

    # add_mux
  
    self.b_lsb = Wire( 1 )
    
    self.add_mux = m = Mux2( result_bits )
    connect({
      m.in0 : self.result_reg.out,
      m.in1 : self.adder.out,
      m.sel : self.b_lsb
    })

    connect( self.add_mux.out, self.add_mux_out )

    # sign result_reg
    self.sign = Sign( result_bits )
    connect( self.sign.in_, self.result_reg.out )

    # sign mux
    self.sign_mux = m = Mux2( result_bits )
    connect({
      m.in0 : self.result_reg.out,
      m.in1 : self.sign.out,
      m.sel : self.sign_mux_sel,
      m.out : self.mulresp_msg_result
    })

  @combinational
  def comb( self ):
    self.a_msb.value = self.mulreq_msg_a.value >> self.bits-1 
    self.b_msb.value = self.mulreq_msg_b.value >> self.bits-1 
    self.b_lsb.value = self.b_reg.out.value & 1 

#-------------------------------------------------------------------------
# Fixed Latency Integer Multiplier Control
#-------------------------------------------------------------------------

class IntMulFixedLatencyCtrl( Model ):

  def __init__( self, bits ):

    #---------------------------------------------------------------------
    # local constants
    #---------------------------------------------------------------------

    counter_bits = bits
    self.max_count = counter_bits-1 

    self.STATE_IDLE = 0
    self.STATE_CALC = 1
    self.STATE_SIGN = 2

    self.y = 1
    self.n = 0

    self.op_load = 0
    self.op_next = 1

    #---------------------------------------------------------------------
    # Interface Ports 
    #---------------------------------------------------------------------

    self.clk   = InPort( 1 )
    self.reset = InPort( 1 ) 

    self.mulreq_val = InPort( 1 )
    self.mulreq_rdy = OutPort( 1 )
    self.mulresp_val = OutPort( 1 )
    self.mulresp_rdy = InPort( 1 )

    #---------------------------------------------------------------------
    # Status Signals 
    #---------------------------------------------------------------------

    self.a_msb   = InPort( 1 )
    self.b_msb   = InPort( 1 )

    #---------------------------------------------------------------------
    # Control Signals
    #---------------------------------------------------------------------

    self.result_en      = OutPort( 1 )
    self.a_mux_sel      = OutPort( 1 )  
    self.b_mux_sel      = OutPort( 1 )
    self.result_mux_sel = OutPort( 1 )
    self.sign_mux_sel   = OutPort( 1 )

    #---------------------------------------------------------------------
    # Wires 
    #---------------------------------------------------------------------

    self.state = Wire( 2 )

    self.counter = Wire( counter_bits )
    
    self.sign     = Wire( 1 )
    self.sign_reg = Wire( 1 )
    self.sign_en  = Wire( 1 )

    self.mulreq_go  = Wire( 1 )
    self.mulresp_go = Wire( 1 )

  #---------------------------------------------------------------------
  # Sequential Logic
  #---------------------------------------------------------------------

  @posedge_clk
  def sign_reg_logic( self ):
    if self.reset.value == 1:
      self.sign_reg.next = 0
    elif self.sign_en.value == 1:
      self.sign_reg.next = self.sign.value

  @posedge_clk
  def counter_logic( self ):
    if self.reset.value == 1:
      self.counter.next = self.max_count
    else:
      if self.state.value == self.STATE_IDLE:
        self.counter.next = self.max_count
      elif self.state.value == self.STATE_CALC:
        self.counter.next = self.counter.value - 1 
      if self.state.value == self.STATE_SIGN:
        self.counter.next = self.max_count

  @posedge_clk
  def state_transition( self ):
    if self.reset.value == 1:
      self.state.next = self.STATE_IDLE

    else:

      if self.state.value == self.STATE_IDLE:
        if self.mulreq_go.value == 1:
          self.state.next = self.STATE_CALC
        else:
          self.state.next = self.STATE_IDLE

      if self.state.value == self.STATE_CALC:
        if self.counter.value == 0:
          self.state.next = self.STATE_SIGN
        else:
          self.state.next = self.STATE_CALC

      if self.state.value == self.STATE_SIGN:
        if self.mulresp_go.value == 1:
          self.state.next = self.STATE_IDLE
        else:
          self.state.next = self.STATE_SIGN  
     
  #---------------------------------------------------------------------
  #  Combinational Logic 
  #---------------------------------------------------------------------

  @combinational
  def control_signals( self ):

    self.sign_mux_sel.value = self.sign_reg.value

    if self.state.value == self.STATE_IDLE:
      self.mulreq_rdy.value      = self.y
      self.mulresp_val.value     = self.n
      self.result_en.value       = self.y
      self.sign_en.value         = self.y
      self.a_mux_sel.value       = self.op_load
      self.b_mux_sel.value       = self.op_load
      self.result_mux_sel.value  = self.op_load
    
    elif self.state.value == self.STATE_CALC:
      self.mulreq_rdy.value      = self.n
      self.mulresp_val.value     = self.n
      self.result_en.value       = self.y
      self.sign_en.value         = self.n
      self.a_mux_sel.value       = self.op_next
      self.b_mux_sel.value       = self.op_next
      self.result_mux_sel.value  = self.op_next

    elif self.state.value == self.STATE_SIGN:
      self.mulreq_rdy.value      = self.n
      self.mulresp_val.value     = self.y
      self.result_en.value       = self.n
      self.sign_en.value         = self.n
      self.a_mux_sel.value       = self.op_load
      self.b_mux_sel.value       = self.op_load
      self.result_mux_sel.value  = self.op_load

  @combinational
  def sign_comb( self ):
    self.sign.value = self.a_msb.value ^ self.b_msb.value

  @combinational
  def val_rdy( self ):
    self.mulreq_go.value = self.mulreq_val.value & self.mulreq_rdy.value
    self.mulresp_go.value = self.mulresp_val.value & self.mulresp_rdy.value

#-------------------------------------------------------------------------
# Fixed Latency Integer Multiplier Unit
#-------------------------------------------------------------------------

class IntMulFixedLatency( Model ):

  def __init__( self, bits ):

    self.clk   = InPort( 1 )
    self.reset = InPort( 1 )

    self.mulreq_msg_a = InPort( bits )
    self.mulreq_msg_b = InPort( bits )
    self.mulreq_val  = InPort( 1 )
    self.mulreq_rdy = OutPort( 1 )

    self.mulresp_msg_result = OutPort( 2*bits )
    self.mulresp_val = OutPort( 1 )
    self.mulresp_rdy = InPort( 1 )

    #---------------------------------------------------------------------
    # ctrl unit   
    #---------------------------------------------------------------------

    self.ctrl = m = IntMulFixedLatencyCtrl( bits )
    connect({
      m.clk         : self.clk,
      m.reset       : self.reset,
      m.mulreq_val  : self.mulreq_val,
      m.mulreq_rdy  : self.mulreq_rdy,
      m.mulresp_val : self.mulresp_val,
      m.mulresp_rdy : self.mulresp_rdy 
    })

    #---------------------------------------------------------------------
    # dpath unit   
    #---------------------------------------------------------------------

    self.dpath = m = IntMulFixedLatencyDpath( bits )
    connect({
      m.clk                : self.clk,
      m.reset              : self.reset,
      m.mulreq_msg_a       : self.mulreq_msg_a,
      m.mulreq_msg_b       : self.mulreq_msg_b,
      m.mulresp_msg_result : self.mulresp_msg_result
    })

    #---------------------------------------------------------------------
    #  control / status signal connections   
    #---------------------------------------------------------------------

    connect( self.ctrl.a_msb,          self.dpath.a_msb          )
    connect( self.ctrl.b_msb,          self.dpath.b_msb          )
    connect( self.ctrl.result_en,      self.dpath.result_en      )
    connect( self.ctrl.a_mux_sel,      self.dpath.a_mux_sel      )
    connect( self.ctrl.b_mux_sel,      self.dpath.b_mux_sel      )
    connect( self.ctrl.result_mux_sel, self.dpath.result_mux_sel )
    connect( self.ctrl.sign_mux_sel,   self.dpath.sign_mux_sel   )
