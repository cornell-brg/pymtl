#=========================================================================
# Lab 1 - Iterative Fixed Latency Integer Multiplier Unit
#=========================================================================

from new_pymtl  import *
from muldiv_msg import BitStructIndex
from new_pmlib  import valrdy, arith, regs, Mux

# Define datapath and control unit models here

#--- gen-harness : begin cut ---------------------------------------------

# Constants

A_MUX_SEL_NBITS      = 1
A_MUX_SEL_SETUP      = 0
A_MUX_SEL_CALC       = 1
A_MUX_SEL_X          = 0

B_MUX_SEL_NBITS      = 1
B_MUX_SEL_SETUP      = 0
B_MUX_SEL_CALC       = 1
B_MUX_SEL_X          = 0

RESULT_MUX_SEL_NBITS = 1
RESULT_MUX_SEL_SETUP = 0
RESULT_MUX_SEL_CALC  = 1
RESULT_MUX_SEL_X     = 0

ADD_MUX_SEL_NBITS    = 1
ADD_MUX_SEL_RESULT   = 0
ADD_MUX_SEL_ADD      = 1
ADD_MUX_SEL_X        = 0

SIGN_MUX_SEL_NBITS   = 1
SIGN_MUX_SEL_RESULT  = 0
SIGN_MUX_SEL_SIGNED  = 1
SIGN_MUX_SEL_X       = 0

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
    s.a_mux_sel      = InPort  (A_MUX_SEL_NBITS)
    s.b_mux_sel      = InPort  (B_MUX_SEL_NBITS)
    s.result_mux_sel = InPort  (RESULT_MUX_SEL_NBITS)
    s.add_mux_sel    = InPort  (ADD_MUX_SEL_NBITS)
    s.sign_mux_sel   = InPort  (SIGN_MUX_SEL_NBITS)

    # Status signals (dpath -> ctrl)

    s.in_msg_a_msb   = OutPort (1)
    s.in_msg_b_msb   = OutPort (1)
    s.b_reg_lsb      = OutPort (1)

  def elaborate_logic( s ):

    #---------------------------------------------------------------------
    # Combinational logic before input registers
    #---------------------------------------------------------------------

    # Send most significant bit of A to control unit

    s.connect( s.in_msg_a[31:32], s.in_msg_a_msb )

    # Send most significant bit of B to control unit

    s.connect( s.in_msg_b[31:32], s.in_msg_b_msb )

    #---------------------------------------------------------------------
    # Input registers
    #---------------------------------------------------------------------

    # A register

    s.in_msg_a_reg = regs.Reg(32)
    s.connect( s.in_msg_a_reg.in_, s.in_msg_a )

    # B register

    s.in_msg_b_reg = regs.Reg(32)
    s.connect( s.in_msg_b_reg.in_, s.in_msg_b )

    #---------------------------------------------------------------------
    # Combinational logic handling A input
    #---------------------------------------------------------------------

    # A unsign unit

    s.a_unsign = arith.UnsignUnit(32)
    s.connect( s.a_unsign.in_, s.in_msg_a_reg.out )

    # A zero extend

    s.a_zext = arith.ZeroExtender(32,64)
    s.connect( s.a_zext.in_, s.a_unsign.out )

    # A mux

    s.a_shift_out = Wire(64)

    s.a_mux = m = Mux(64, 2)
    s.connect_dict({
      m.sel                    : s.a_mux_sel,
      m.in_[ A_MUX_SEL_SETUP ] : s.a_zext.out,
      m.in_[ A_MUX_SEL_CALC  ] : s.a_shift_out,
    })

    #---------------------------------------------------------------------
    # Combinational logic handling B input
    #---------------------------------------------------------------------

    # B unsign unit

    s.b_unsign = arith.UnsignUnit(32)
    s.connect( s.b_unsign.in_, s.in_msg_b_reg.out )

    # B mux

    s.b_shift_out = Wire(32)

    s.b_mux = m = Mux(32, 2)
    s.connect_dict({
      m.sel    : s.b_mux_sel,
      m.in_[ B_MUX_SEL_SETUP ] : s.b_unsign.out,
      m.in_[ B_MUX_SEL_CALC  ] : s.b_shift_out,
    })

    #---------------------------------------------------------------------
    # Combinational logic before result register
    #---------------------------------------------------------------------

    # Result mux

    s.add_mux_out = Wire(64)

    s.result_mux = m = Mux(64, 2)
    s.connect_dict({
      m.sel                         : s.result_mux_sel,
      m.in_[ RESULT_MUX_SEL_SETUP ] : 0,
      m.in_[ RESULT_MUX_SEL_CALC  ] : s.add_mux_out,
    })

    #---------------------------------------------------------------------
    # Working registers
    #---------------------------------------------------------------------

    # A register

    s.a_reg = regs.Reg(64)
    s.connect( s.a_reg.in_, s.a_mux.out )

    # B register

    s.b_reg = regs.Reg(32)
    s.connect( s.b_reg.in_, s.b_mux.out )

    # Result register

    s.result_reg = m = regs.RegEn(64)
    s.connect_dict({
      m.en  : s.result_en,
      m.in_ : s.result_mux.out,
    })

    #---------------------------------------------------------------------
    # Combinational logic after A register
    #---------------------------------------------------------------------

    # A shifter

    s.a_shift = m = arith.LeftLogicalShifter(64)
    s.connect_dict({
      m.in_   : s.a_reg.out,
      m.shamt : 1,
    })

    s.connect( s.a_shift.out, s.a_shift_out )

    #---------------------------------------------------------------------
    # Combinational logic after B register
    #---------------------------------------------------------------------

    # s.connect least significant bit to status signal

    s.connect( s.b_reg.out[0:1], s.b_reg_lsb )

    # B shifter

    s.b_shift = m = arith.RightLogicalShifter(32)
    s.connect_dict({
      m.in_   : s.b_reg.out,
      m.shamt : 1,
    })

    s.connect( s.b_shift.out, s.b_shift_out )

    #---------------------------------------------------------------------
    # Combinational logic after result register
    #---------------------------------------------------------------------

    # Adder

    s.adder = m = arith.Adder(64)
    s.connect_dict({
      m.in0 : s.a_reg.out,
      m.in1 : s.result_reg.out,
    })

    # Adder mux

    s.add_mux = m = Mux(64, 2)
    s.connect_dict({
      m.sel                       : s.add_mux_sel,
      m.in_[ ADD_MUX_SEL_RESULT ] : s.result_reg.out,
      m.in_[ ADD_MUX_SEL_ADD    ] : s.adder.out,
    })

    s.connect( s.add_mux.out, s.add_mux_out )

    # Sign result register

    s.result_sign_unit = arith.SignUnit(64)
    s.connect( s.result_sign_unit.in_, s.result_reg.out )

    # Sign mux

    s.sign_mux = m = Mux(64, 2)
    s.connect_dict({
      m.sel                        : s.sign_mux_sel,
      m.in_[ SIGN_MUX_SEL_RESULT ] : s.result_reg.out,
      m.in_[ SIGN_MUX_SEL_SIGNED ] : s.result_sign_unit.out,
      m.out                        : s.out_msg,
    })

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
    s.a_mux_sel      = OutPort (A_MUX_SEL_NBITS)
    s.b_mux_sel      = OutPort (B_MUX_SEL_NBITS)
    s.result_mux_sel = OutPort (RESULT_MUX_SEL_NBITS)
    s.add_mux_sel    = OutPort (ADD_MUX_SEL_NBITS)
    s.sign_mux_sel   = OutPort (SIGN_MUX_SEL_NBITS)

    # Status signals (dpath -> ctrl)

    s.in_msg_a_msb   = InPort  (1)
    s.in_msg_b_msb   = InPort  (1)
    s.b_reg_lsb      = InPort  (1)


  def elaborate_logic( s ):

    # Directly s.connect least significant bit of the B register to the mux
    # select for the add mux. Careful, because we are exploiting a
    # specific encoding of the mux select bits!

    s.connect( s.b_reg_lsb, s.add_mux_sel )

    # State element

    s.STATE_NBITS = 2
    s.STATE_IDLE  = 0
    s.STATE_SETUP = 1
    s.STATE_CALC  = 2
    s.STATE_DONE  = 3

    s.state    = regs.RegRst( s.STATE_NBITS, reset_value = s.STATE_IDLE )
    s.sign_bit = regs.RegEnRst( 1, reset_value = 0 )
    s.counter  = regs.RegRst( 6, reset_value = 31 )

    #-----------------------------------------------------------------------
    # State transitions
    #-----------------------------------------------------------------------

    @s.combinational
    def state_transitions():

      current_state = s.state.out.value
      next_state    = s.state.out.value

      # Transistions out of IDLE state

      if ( s.state.out.value == s.STATE_IDLE ):
        if ( s.in_val.value and s.in_rdy.value ):
          next_state = s.STATE_SETUP

      # Transistions out of SETUP state

      if ( s.state.out.value == s.STATE_SETUP ):
        next_state = s.STATE_CALC

      # Transistions out of CALC state

      if ( s.state.out.value == s.STATE_CALC ):
        if s.counter.out.value == 0:
          next_state = s.STATE_DONE

      # Transistions out of DONE state

      if ( s.state.out.value == s.STATE_DONE ):
        if ( s.out_val.value and s.out_rdy.value ):
          next_state = s.STATE_IDLE

      s.state.in_.value = next_state

    #-----------------------------------------------------------------------
    # State outputs
    #-----------------------------------------------------------------------

    @s.combinational
    def state_outputs():

      current_state = s.state.out.value

      # In IDLE state we simply wait for inputs to arrive and latch them in

      if current_state == s.STATE_IDLE:

        s.in_rdy.value          = 1
        s.out_val.value         = 0

        s.sign_bit.en.value     = 1
        s.result_en.value       = 1
        s.a_mux_sel.value       = A_MUX_SEL_X
        s.b_mux_sel.value       = B_MUX_SEL_X
        s.result_mux_sel.value  = RESULT_MUX_SEL_X
        s.sign_mux_sel.value    = SIGN_MUX_SEL_X
        s.counter.in_.value     = 31

      # In SETUP state we prepare the operands for processing

      if current_state == s.STATE_SETUP:

        s.in_rdy.value          = 0
        s.out_val.value         = 0

        s.sign_bit.en.value     = 0
        s.result_en.value       = 1
        s.a_mux_sel.value       = A_MUX_SEL_SETUP
        s.b_mux_sel.value       = B_MUX_SEL_SETUP
        s.result_mux_sel.value  = RESULT_MUX_SEL_SETUP
        s.sign_mux_sel.value    = SIGN_MUX_SEL_X
        s.counter.in_.value     = 31

      # In CALC state we iteratively add/shift to caculate mult

      elif current_state == s.STATE_CALC:

        s.in_rdy.value          = 0
        s.out_val.value         = 0

        s.sign_bit.en.value     = 0
        s.result_en.value       = 1
        s.a_mux_sel.value       = A_MUX_SEL_CALC
        s.b_mux_sel.value       = B_MUX_SEL_CALC
        s.result_mux_sel.value  = RESULT_MUX_SEL_CALC
        s.sign_mux_sel.value    = SIGN_MUX_SEL_X
        s.counter.in_.value     = s.counter.out.value - 1

      # In DONE state we choose whether to use the unsigned or signed
      # version of the output and wait for the output transaction to occur

      elif current_state == s.STATE_DONE:

        s.in_rdy.value          = 0
        s.out_val.value         = 1

        s.sign_bit.en.value     = 0
        s.result_en.value       = 0
        s.a_mux_sel.value       = A_MUX_SEL_X
        s.b_mux_sel.value       = B_MUX_SEL_X
        s.result_mux_sel.value  = RESULT_MUX_SEL_X

        if s.sign_bit.out.value:
          s.sign_mux_sel.value = SIGN_MUX_SEL_SIGNED
        else:
          s.sign_mux_sel.value = SIGN_MUX_SEL_RESULT

        s.counter.in_.value     = 31

    #-----------------------------------------------------------------------
    # Extra logic
    #-----------------------------------------------------------------------

    # Always set input to sign bit register

    @s.combinational
    def extra_logic():
      s.sign_bit.in_.value = s.in_msg_a_msb.value ^ s.in_msg_b_msb.value

#--- gen-harness : end cut ---------------------------------------------

#=========================================================================
# Iterative Fixed Latency Integer Multiplier
#=========================================================================

class IntMulIterFixedLat( Model ):
  idx= BitStructIndex()

  def __init__( s ):

    #---------------------------------------------------------------------
    # Declare ports and wires
    #---------------------------------------------------------------------

    s.in_msg  = InPort  (s.idx.length)
    s.in_val  = InPort  (1 )
    s.in_rdy  = OutPort (1 )

    s.out_msg = OutPort (32)
    s.out_val = OutPort (1 )
    s.out_rdy = InPort  (1 )

  def elaborate_logic( s ):

    #--- gen-harness : begin insert --------------------------------------
    #
    # # Instantiate datapath and control models and s.connect here and then
    # # s.connect them together. As a place holder, for now we simply pass
    # # input operand A through to the output, which obviously is not
    # # correct.
    #
    # s.connect( s.in_msg[0:32], s.out_msg )
    # s.connect( s.in_val,       s.out_val )
    # s.connect( s.in_rdy,       s.out_rdy )
    #
    #--- gen-harness : end insert ----------------------------------------

    #--- gen-harness : begin cut -----------------------------------------

    #---------------------------------------------------------------------
    # Static elaboration
    #---------------------------------------------------------------------

    s.dpath = IntMulIterFixedLatDpath()
    s.ctrl  = IntMulIterFixedLatCtrl()

    # s.connect input interface to dpath/ctrl

    s.connect( s.in_msg[s.idx.arg_A], s.dpath.in_msg_a  )
    s.connect( s.in_msg[s.idx.arg_B], s.dpath.in_msg_b  )
    s.connect( s.in_val,        s.ctrl.in_val     )
    s.connect( s.in_rdy,        s.ctrl.in_rdy     )

    # s.connect dpath/ctrl to output interface

    s.connect( s.dpath.out_msg[0:32], s.out_msg )
    s.connect( s.ctrl.out_val,        s.out_val )
    s.connect( s.ctrl.out_rdy,        s.out_rdy )

    # s.connect ports with the same name in dpath and ctrl

    #s.connect_auto( s.dpath, s.ctrl )
    x = s.dpath
    y = s.ctrl
    s.connect_dict( {
      # Control Signals (ctrl -> dpath)
      x.result_en      : y.result_en,
      x.a_mux_sel      : y.a_mux_sel,
      x.b_mux_sel      : y.b_mux_sel,
      x.result_mux_sel : y.result_mux_sel,
      x.add_mux_sel    : y.add_mux_sel,
      x.sign_mux_sel   : y.sign_mux_sel,

      # Status Signals (dpath -> ctrl)
      x.in_msg_a_msb   : y.in_msg_a_msb,
      x.in_msg_b_msb   : y.in_msg_b_msb,
      x.b_reg_lsb      : y.b_reg_lsb,
    })

    #--- gen-harness : end cut -------------------------------------------

  #-----------------------------------------------------------------------
  # Line tracing
  #-----------------------------------------------------------------------

  def line_trace( s ):

    in_str  = valrdy.valrdy_to_str( s.in_msg,  s.in_val,  s.in_rdy  )
    out_str = valrdy.valrdy_to_str( s.out_msg, s.out_val, s.out_rdy )

    # If you would like poke into your design and add extra line trace
    # debugging information to the line_trace_str string. Ensure that the
    # line trace string always has the same fixed width every cycle to
    # create well-structured line traces

    line_trace_str = "?"

    #--- gen-harness : begin cut -----------------------------------------

    if s.ctrl.state.out == s.ctrl.STATE_IDLE:  line_trace_str = "I"
    if s.ctrl.state.out == s.ctrl.STATE_SETUP: line_trace_str = "S"
    if s.ctrl.state.out == s.ctrl.STATE_CALC:  line_trace_str = "C"
    if s.ctrl.state.out == s.ctrl.STATE_DONE:  line_trace_str = "D"

    line_trace_str += " {} {} {} {}" \
        .format( s.dpath.a_reg.out,
                 s.dpath.a_reg.out,
                 s.dpath.b_reg.out,
                 s.dpath.result_reg.out )

    #--- gen-harness : end cut -------------------------------------------

    return "{} ({}) {}" \
        .format( in_str, line_trace_str, out_str )

