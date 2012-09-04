#=========================================================================
# Lab 1 - Iterative Fixed Latency Integer Multiplier Unit
#=========================================================================

from pymtl import *
import pmlib

#=========================================================================
# Iterative Fixed Latency Integer Multiplier Dapapath
#=========================================================================

class IntMulIterFixedLatDpath (Model):

  def __init__( s ):

    #---------------------------------------------------------------------
    # Ports
    #---------------------------------------------------------------------

    # Interface ports

    s.in_msg_a       = InPort  (32)
    s.in_msg_b       = InPort  (32)
    s.out_msg        = OutPort (64)

    # Control signals (ctrl -> dpath)

    s.result_en      = InPort  (1)
    s.a_mux_sel      = InPort  (1)
    s.b_mux_sel      = InPort  (1)
    s.result_mux_sel = InPort  (1)
    s.sign_mux_sel   = InPort  (1)

    # Status signals (dpath -> ctrl)

    s.a_msb          = OutPort (1)
    s.b_msb          = OutPort (1)

    #---------------------------------------------------------------------
    # Combinational logic handling A input
    #---------------------------------------------------------------------

    # A unsign unit

    s.a_unsign = pmlib.arith.UnsignUnit(32)
    connect( s.a_unsign.in_, s.in_msg_a )

    # A zero extend

    s.a_zext = pmlib.arith.ZeroExtender(32,64)
    connect( s.a_zext.in_, s.a_unsign.out )

    # A mux

    s.a_shift_out = Wire(64)

    s.a_mux = m = pmlib.muxes.Mux2(64)
    connect({
      m.sel    : s.a_mux_sel,
      m.in_[0] : s.a_zext.out,
      m.in_[1] : s.a_shift_out,
    })

    #---------------------------------------------------------------------
    # Combinational logic handling B input
    #---------------------------------------------------------------------

    # B unsign unit

    s.b_unsign = pmlib.arith.UnsignUnit(32)
    connect( s.b_unsign.in_, s.in_msg_b )

    # B mux

    s.b_shift_out = Wire(32)

    s.b_mux = m = pmlib.muxes.Mux2(32)
    connect({
      m.sel    : s.b_mux_sel,
      m.in_[0] : s.b_unsign.out,
      m.in_[1] : s.b_shift_out,
    })

    #---------------------------------------------------------------------
    # Combinational logic before result register
    #---------------------------------------------------------------------

    # Result mux

    s.add_mux_out = Wire(64)

    s.result_mux = m = pmlib.muxes.Mux2(64)
    connect({
      m.sel    : s.result_mux_sel,
      m.in_[0] : 0,
      m.in_[1] : s.add_mux_out,
    })

    #---------------------------------------------------------------------
    # Registers
    #---------------------------------------------------------------------

    # A register

    s.a_reg = pmlib.regs.Reg(64)
    connect( s.a_reg.in_, s.a_mux.out )

    # B register

    s.b_reg = pmlib.regs.Reg(32)
    connect( s.b_reg.in_, s.b_mux.out )

    # Result register

    s.result_reg = m = pmlib.regs.RegEn(64)
    connect({
      m.en  : s.result_en,
      m.in_ : s.result_mux.out,
    })

    #---------------------------------------------------------------------
    # Combinational logic after A register
    #---------------------------------------------------------------------

    # A shifter

    s.a_shift = m = pmlib.arith.LeftLogicalShifter(64)
    connect({
      m.in_   : s.a_reg.out,
      m.shamt : 1,
    })

    connect( s.a_shift.out, s.a_shift_out )

    #---------------------------------------------------------------------
    # Combinational logic after B register
    #---------------------------------------------------------------------

    # B shifter

    s.b_shift = m = pmlib.arith.RightLogicalShifter(32)
    connect({
      m.in_   : s.b_reg.out,
      m.shamt : 1,
    })

    connect( s.b_shift.out, s.b_shift_out )

    #---------------------------------------------------------------------
    # Combinational logic after result register
    #---------------------------------------------------------------------

    # Adder

    s.adder = m = pmlib.arith.Adder(64)
    connect({
      m.in0 : s.a_reg.out,
      m.in1 : s.result_reg.out,
    })

    # Adder mux

    s.b_lsb = Wire(1)

    s.add_mux = m = pmlib.muxes.Mux2(64)
    connect({
      m.sel    : s.b_lsb,
      m.in_[0] : s.result_reg.out,
      m.in_[1] : s.adder.out,
    })

    connect( s.add_mux.out, s.add_mux_out )

    # Sign result register

    s.result_sign_unit = pmlib.arith.SignUnit(64)
    connect( s.result_sign_unit.in_, s.result_reg.out )

    # Sign mux

    s.sign_mux = m = pmlib.muxes.Mux2(64)
    connect({
      m.sel    : s.sign_mux_sel,
      m.in_[0] : s.result_reg.out,
      m.in_[1] : s.result_sign_unit.out,
      m.out    : s.out_msg,
    })

  # We need to get rid of this when slicing is fixed

  @combinational
  def comb( s ):
    s.a_msb.value = (s.in_msg_a.value >> ( 32 - 1 ))[0]
    s.b_msb.value = (s.in_msg_b.value >> ( 32 - 1 ))[0]
    s.b_lsb.value = s.b_reg.out.value[0]

#=========================================================================
# Iterative Fixed Latency Integer Multiplier Control
#=========================================================================

class IntMulIterFixedLatCtrl( Model ):

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( s ):

    # Interface ports

    s.in_val         = InPort  (1)
    s.in_rdy         = OutPort (1)

    s.out_val        = OutPort (1)
    s.out_rdy        = InPort  (1)

    # Control signals (ctrl -> dpath)

    s.result_en      = OutPort (1)
    s.a_mux_sel      = OutPort (1)
    s.b_mux_sel      = OutPort (1)
    s.result_mux_sel = OutPort (1)
    s.sign_mux_sel   = OutPort (1)

    # Status signals (dpath -> ctrl)

    s.a_msb          = InPort  (1)
    s.b_msb          = InPort  (1)

    # State element

    s.STATE_IDLE = 0
    s.STATE_CALC = 1
    s.STATE_DONE = 2

    s.state    = pmlib.regs.RegRst( 2, reset_value = s.STATE_IDLE )
    s.sign_bit = pmlib.regs.RegEnRst( 1, reset_value = 0 )
    s.counter  = pmlib.regs.RegRst( 6, reset_value = 32 )

  #-----------------------------------------------------------------------
  # State transitions
  #-----------------------------------------------------------------------

  @combinational
  def state_transitions( s ):

    # current_state = s.state.out.value[:]

    # Transistions out of IDLE state

    if ( s.state.out.value == s.STATE_IDLE ):
      print "in IDLE s.in_val.value=", s.in_val.value
      if ( s.in_val.value and s.in_rdy.value ):
        s.state.in_.value = s.STATE_CALC
      else:
        s.state.in_.value = s.state.out.value

    # Transistions out of CALC state

    if ( s.state.out.value == s.STATE_CALC ):
      print "in CALC s.in_val.value=", s.in_val.value
      if s.counter.out.value == 0:
        s.state.in_.value = s.STATE_DONE
      else:
        s.state.in_.value = s.state.out.value

    # Transistions out of DONE state

    if ( s.state.out.value == s.STATE_DONE ):
      print "in DONE"
      if ( s.out_val.value and s.out_rdy.value ):
        s.state.in_.value = s.STATE_IDLE
      else:
        s.state.in_.value = s.state.out.value

    #s.state.in_.value = next_state[:]

  #-----------------------------------------------------------------------
  # State outputs
  #-----------------------------------------------------------------------

  @combinational
  def state_outputs( s ):

    #s.state.out.value = s.state.out.value

    # In IDLE state we simply wait for inputs to arrive and latch them in

    if s.state.out.value == s.STATE_IDLE:

      s.in_rdy.value          = 1
      s.out_val.value         = 0

      s.sign_bit.en.value     = 1
      s.result_en.value       = 1
      s.a_mux_sel.value       = 0 # load new value
      s.b_mux_sel.value       = 0 # load new value
      s.result_mux_sel.value  = 0 # load new value
      s.sign_mux_sel.value    = 0
      s.counter.in_.value     = 32

    # In CALC state we iteratively add/shift to caculate mult

    elif s.state.out.value == s.STATE_CALC:

      s.in_rdy.value          = 0
      s.out_val.value         = 0

      s.sign_bit.en.value     = 0
      s.result_en.value       = 1
      s.a_mux_sel.value       = 1 # load next value
      s.b_mux_sel.value       = 1 # load next value
      s.result_mux_sel.value  = 1 # load next value
      s.sign_mux_sel.value    = 0
      s.counter.in_.value     = s.counter.out.value - 1

    # In DONE state we choose whether to use the unsigned or signed
    # version of the output and wait for the output transaction to occur

    elif s.state.out.value == s.STATE_DONE:

      s.in_rdy.value          = 0
      s.out_val.value         = 1

      s.sign_bit.en.value     = 0
      s.result_en.value       = 0
      s.a_mux_sel.value       = 0 # don't cares
      s.b_mux_sel.value       = 0 # don't cares
      s.result_mux_sel.value  = 0 # don't cares
      s.sign_mux_sel.value    = s.sign_bit.out.value
      s.counter.in_.value     = 32

  #-----------------------------------------------------------------------
  # Extra logic
  #-----------------------------------------------------------------------

  # Always set input to sign bit register

  @combinational
  def extra_logic( s ):
    s.sign_bit.in_.value = s.a_msb.value ^ s.b_msb.value

#=========================================================================
# Iterative Fixed Latency Integer Multiplier
#=========================================================================

# This is a helper until the splitter bug is fixed

class SplitterHelper (Model):

  def __init__( self ):
    self.in_   = InPort  (64)
    self.out_0 = OutPort (32)
    self.out_1 = OutPort (32)

  @combinational
  def comb_logic( self ):
    self.out_0.value = self.in_[ 0:32].value
    self.out_1.value = self.in_[32:64].value

class SplitterHelper2 (Model):

  def __init__( self ):
    self.in_ = InPort  (64)
    self.out = OutPort (32)

  @combinational
  def comb_logic( self ):
    self.out.value = self.in_[0:32].value

class IntMulIterFixedLat( Model ):

  def __init__( s ):

    #---------------------------------------------------------------------
    # Declare ports and wires
    #---------------------------------------------------------------------

    s.in_msg  = InPort  (64)
    s.in_val  = InPort  (1 )
    s.in_rdy  = OutPort (1 )

    s.out_msg = OutPort (32)
    s.out_val = OutPort (1 )
    s.out_rdy = InPort  (1 )

    #---------------------------------------------------------------------
    # Static elaboration
    #---------------------------------------------------------------------

    s.dpath = IntMulIterFixedLatDpath()
    s.ctrl  = IntMulIterFixedLatCtrl()

    s.split = SplitterHelper()
    connect( s.in_msg, s.split.in_ )

    # Connect input interface to dpath/ctrl

    # Ideally, we would just do this, but we can't due to the splitter
    # bug, so instead we have to have an explicit structural splitter
    #
    # connect( s.in_msg[ 0:32], s.dpath.in_msg_a  )
    # connect( s.in_msg[32:64], s.dpath.in_msg_b  )

    connect( s.split.out_0, s.dpath.in_msg_a )
    connect( s.split.out_1, s.dpath.in_msg_b )

    connect( s.in_val,      s.ctrl.in_val )
    connect( s.in_rdy,      s.ctrl.in_rdy )

    # Connect dpath/ctrl to output interface

    s.split2 = SplitterHelper2()
    connect( s.dpath.out_msg, s.split2.in_ )

    #connect( s.dpath.out_msg[0:32], s.out_msg )
    connect( s.split2.out,          s.out_msg )
    connect( s.ctrl.out_val,        s.out_val )
    connect( s.ctrl.out_rdy,        s.out_rdy )

    # Connect ports with the same name in dpath and ctrl

    connect_auto( s.dpath, s.ctrl )


  #-----------------------------------------------------------------------
  # Line tracing
  #-----------------------------------------------------------------------

  def line_trace( self ):

    in_str = \
      pmlib.valrdy.valrdy_to_str( self.in_msg.value,
        self.in_val.value, self.in_rdy.value )

    out_str = \
      pmlib.valrdy.valrdy_to_str( self.out_msg.value,
        self.out_val.value, self.out_rdy.value )

    state_str = "?"
    if self.ctrl.state.out.value == self.ctrl.STATE_IDLE:
      state_str = "I"
    if self.ctrl.state.out.value == self.ctrl.STATE_CALC:
      state_str = "C"
    if self.ctrl.state.out.value == self.ctrl.STATE_DONE:
      state_str = "D"

    return "{} ({} {} {} {}) {}" \
        .format( in_str, self.dpath.a_reg.out.value,
                 self.dpath.b_reg.out.value,
                 self.dpath.result_reg.out.value,
                 state_str, out_str )

