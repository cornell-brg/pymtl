#=========================================================================
# Lab 1 - Iterative Variable Latency Integer Multiplier Unit
#=========================================================================

from pymtl import *
import pmlib
from bitscount import *

# Define datapath and control unit models here

# Constants

IN_SWAP_MUX_SEL_NBITS  = 1
IN_MUX_SEL_DONT_SWAP   = 0
IN_MUX_SEL_SWAP        = 1

A_MUX_SEL_NBITS        = 1
A_MUX_SEL_SETUP        = 0
A_MUX_SEL_CALC         = 1
A_MUX_SEL_X            = 0

B_MUX_SEL_NBITS        = 1
B_MUX_SEL_SETUP        = 0
B_MUX_SEL_CALC         = 1
B_MUX_SEL_X            = 0

RESULT_MUX_SEL_NBITS   = 1
RESULT_MUX_SEL_SETUP   = 0
RESULT_MUX_SEL_CALC    = 1
RESULT_MUX_SEL_X       = 0

ADD_MUX_SEL_NBITS      = 1
ADD_MUX_SEL_RESULT     = 0
ADD_MUX_SEL_ADD        = 1
ADD_MUX_SEL_X          = 0

SIGN_MUX_SEL_NBITS     = 1
SIGN_MUX_SEL_RESULT    = 0
SIGN_MUX_SEL_SIGNED    = 1
SIGN_MUX_SEL_X         = 0

#=========================================================================
# Iterative Var Latency Integer Multiplier Dapapath
#=========================================================================

class IntMulIterVarLatDpath (Model):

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
    s.shamt          = InPort  (6)
    s.swap_mux_sel   = InPort  (IN_SWAP_MUX_SEL_NBITS)

    # Status signals (dpath -> ctrl)

    s.in_msg_a_msb   = OutPort (1)
    s.in_msg_b_msb   = OutPort (1)
    s.b_reg_lsb      = OutPort (1)
    s.b_equ_zero     = OutPort (1)
    s.b_leading_zero = OutPort (6)
    s.b_leading_one  = OutPort (6)
    s.swap_ab        = OutPort (1)

    #---------------------------------------------------------------------
    # Input registers
    #---------------------------------------------------------------------

    # A register

    s.in_msg_a_reg = pmlib.regs.Reg(32)
    connect( s.in_msg_a_reg.in_, s.in_msg_a )

    # B register

    s.in_msg_b_reg = pmlib.regs.Reg(32)
    connect( s.in_msg_b_reg.in_, s.in_msg_b )

    #---------------------------------------------------------------------
    # Combinational logic sending the MSBs after registered the inputs
    #---------------------------------------------------------------------

    # Send most significant bit of swaped A to control unit

    connect( s.in_msg_a_reg.out[31], s.in_msg_a_msb )

    # Send most significant bit of swaped B to control unit

    connect( s.in_msg_b_reg.out[31], s.in_msg_b_msb )

    #---------------------------------------------------------------------
    # Unsign inputs before swap
    #---------------------------------------------------------------------

    # A unsign unit

    s.a_unsign = pmlib.arith.UnsignUnit(32)
    connect( s.a_unsign.in_, s.in_msg_a_reg.out )

    # B unsign unit

    s.b_unsign = pmlib.arith.UnsignUnit(32)
    connect( s.b_unsign.in_, s.in_msg_b_reg.out )

    #---------------------------------------------------------------------
    # Combinational logic comparing number of ones in A and B
    #---------------------------------------------------------------------

    # Count how many leftbounds are in the unsigned input A

    s.in_msg_a_bits_cnt = LeftBoundCounter()
    connect( s.in_msg_a_bits_cnt.in_, s.a_unsign.out )

    # Count how many leftbounds are in the unsigned input B

    s.in_msg_b_bits_cnt = LeftBoundCounter()
    connect( s.in_msg_b_bits_cnt.in_, s.b_unsign.out )

    # Compare number of ones in A and B

    s.b_a_num_one_cmp = m = pmlib.arith.GtComparator(6)
    connect({
      m.in0    : s.in_msg_b_bits_cnt.out,
      m.in1    : s.in_msg_a_bits_cnt.out,
      m.out    : s.swap_ab,
    })

    #---------------------------------------------------------------------
    # Swap muxes
    #---------------------------------------------------------------------

    # A swap mux
    
    s.swap_a_mux = m = pmlib.muxes.Mux2(32)
    connect({
      m.sel                         : s.swap_mux_sel,
      m.in_[ IN_MUX_SEL_DONT_SWAP ] : s.a_unsign.out,
      m.in_[ IN_MUX_SEL_SWAP ]      : s.b_unsign.out,
    })

    # B swap mux
    
    s.swap_b_mux = m = pmlib.muxes.Mux2(32)
    connect({
      m.sel                         : s.swap_mux_sel,
      m.in_[ IN_MUX_SEL_DONT_SWAP ] : s.b_unsign.out,
      m.in_[ IN_MUX_SEL_SWAP ]      : s.a_unsign.out,
    })

    #---------------------------------------------------------------------
    # Combinational logic after swap
    #---------------------------------------------------------------------

    # A zero extend

    s.a_zext = pmlib.arith.ZeroExtender(32,64)
    connect( s.a_zext.in_, s.swap_a_mux.out )

    # A mux

    s.a_shift_out = Wire(64)

    s.a_mux = m = pmlib.muxes.Mux2(64)
    connect({
      m.sel                    : s.a_mux_sel,
      m.in_[ A_MUX_SEL_SETUP ] : s.a_zext.out,
      m.in_[ A_MUX_SEL_CALC  ] : s.a_shift_out,
    })

    # B mux

    s.b_shift_out = Wire(32)

    s.b_mux = m = pmlib.muxes.Mux2(32)
    connect({
      m.sel    : s.b_mux_sel,
      m.in_[ B_MUX_SEL_SETUP ] : s.swap_b_mux.out,
      m.in_[ B_MUX_SEL_CALC  ] : s.b_shift_out,
    })

    #---------------------------------------------------------------------
    # Combinational logic before result register
    #---------------------------------------------------------------------

    # Result mux

    s.add_mux_out = Wire(64)

    s.result_mux = m = pmlib.muxes.Mux2(64)
    connect({
      m.sel                         : s.result_mux_sel,
      m.in_[ RESULT_MUX_SEL_SETUP ] : 0,
      m.in_[ RESULT_MUX_SEL_CALC  ] : s.add_mux_out,
    })

    #---------------------------------------------------------------------
    # Working registers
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

    s.a_shift = m = pmlib.arith.LeftLogicalShifter(64,6)
    connect({
      m.in_   : s.a_reg.out,
      m.shamt : s.shamt,
    })

    connect( s.a_shift.out, s.a_shift_out )

    #---------------------------------------------------------------------
    # Combinational logic after B register
    #---------------------------------------------------------------------

    # Connect least significant bit to status signal

    connect( s.b_reg.out[0:1], s.b_reg_lsb )

    # B shifter

    s.b_shift = m = pmlib.arith.RightLogicalShifter(32,6)
    connect({
      m.in_   : s.b_reg.out,
      m.shamt : s.shamt,
    })

    connect( s.b_shift.out, s.b_shift_out )

    # B zero comparator
    
    s.b_zcmp = m = pmlib.arith.ZeroComparator(32)
    connect({
      m.in_   : s.b_reg.out,
      m.out   : s.b_equ_zero,
    })

    # B trailing zero counter
    # Number of consecutive zeros in the LSB and is considered the 
    # leading zeros
    
    s.b_trailzero = m = TrailingZeroCounter()
    connect({
      m.in_   : s.b_reg.out,
      m.out   : s.b_leading_zero,
    })

    # B trailing one counter
    # Number of consecutive ones in the LSB and is considered the 
    # leading ones
    
    s.b_trailone = m = TrailingOneCounter()
    connect({
      m.in_   : s.b_reg.out,
      m.out   : s.b_leading_one,
    })

    #---------------------------------------------------------------------
    # Combinational logic after result register
    #---------------------------------------------------------------------

    # Subtractor

    s.sub = m = pmlib.arith.Subtractor(64)
    connect({
      m.in0 : s.a_shift.out,
      m.in1 : s.a_reg.out,
    })

    # Adder

    s.adder = m = pmlib.arith.Adder(64)
    connect({
      m.in0 : s.sub.out,
      m.in1 : s.result_reg.out,
    })

    # Adder mux

    s.add_mux = m = pmlib.muxes.Mux2(64)
    connect({
      m.sel                       : s.add_mux_sel,
      m.in_[ ADD_MUX_SEL_RESULT ] : s.result_reg.out,
      m.in_[ ADD_MUX_SEL_ADD    ] : s.adder.out,
    })

    connect( s.add_mux.out, s.add_mux_out )

    # Sign result register

    s.result_sign_unit = pmlib.arith.SignUnit(64)
    connect( s.result_sign_unit.in_, s.result_reg.out )

    # Sign mux

    s.sign_mux = m = pmlib.muxes.Mux2(64)
    connect({
      m.sel                        : s.sign_mux_sel,
      m.in_[ SIGN_MUX_SEL_RESULT ] : s.result_reg.out,
      m.in_[ SIGN_MUX_SEL_SIGNED ] : s.result_sign_unit.out,
      m.out                        : s.out_msg,
    })

#=========================================================================
# Iterative Var Latency Integer Multiplier Control
#=========================================================================

class IntMulIterVarLatCtrl( Model ):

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
    s.shamt          = OutPort (6)
    s.swap_mux_sel   = OutPort (IN_SWAP_MUX_SEL_NBITS)

    # Status signals (dpath -> ctrl)

    s.in_msg_a_msb   = InPort  (1)
    s.in_msg_b_msb   = InPort  (1)
    s.b_reg_lsb      = InPort  (1)
    s.b_equ_zero     = InPort  (1)
    s.b_leading_zero = InPort  (6)
    s.b_leading_one  = InPort  (6)
    s.swap_ab        = InPort  (1)

    # Directly connect least significant bit of the B register to the mux
    # select for the add mux. Careful, because we are exploiting a
    # specific encoding of the mux select bits!

    connect( s.b_reg_lsb, s.add_mux_sel )
    
    # Directly connect swap select to B-has-more-one signal
    # if B has more one, then we swap A and B
    
    connect( s.swap_mux_sel, s.swap_ab )
    
    # State element

    s.STATE_NBITS = 2
    s.STATE_IDLE  = 0
    s.STATE_SETUP = 1
    s.STATE_CALC  = 2
    s.STATE_DONE  = 3

    s.state    = pmlib.regs.RegRst( s.STATE_NBITS, reset_value = s.STATE_IDLE )
    s.sign_bit = pmlib.regs.RegEnRst( 1, reset_value = 0 )

  #-----------------------------------------------------------------------
  # State transitions
  #-----------------------------------------------------------------------

  @combinational
  def state_transitions( s ):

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
      if ( s.b_equ_zero.value == 1 ):
        next_state = s.STATE_DONE

    # Transistions out of DONE state

    if ( s.state.out.value == s.STATE_DONE ):
      if ( s.out_val.value and s.out_rdy.value ):
        next_state = s.STATE_IDLE

    s.state.in_.value = next_state

  #-----------------------------------------------------------------------
  # State outputs
  #-----------------------------------------------------------------------

  @combinational
  def state_outputs( s ):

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

  #-----------------------------------------------------------------------
  # Extra logic
  #-----------------------------------------------------------------------

  # Always set input to sign bit register

  @combinational
  def extra_logic( s ):

  	# MSBs of A and B are from the input register
  	# If MSBs of A and B are different, the result will be negative

    s.sign_bit.in_.value = s.in_msg_a_msb.value ^ s.in_msg_b_msb.value
    
    # Assign shift amount to B's number leading zeros but at least 1
    
    s.shamt.value = s.b_leading_zero.value if s.b_leading_zero.value > 0 \
      else s.b_leading_one.value
    

class IntMulIterVarLat( Model ):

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

#    # Instantiate datapath and control models and connect here and then
#    # connect them together. As a place holder, for now we simply pass
#    # input operand A through to the output, which obviously is not
#    # correct.
#
#    connect( s.in_msg[0:32], s.out_msg )
#    connect( s.in_val,       s.out_val )
#    connect( s.in_rdy,       s.out_rdy )

    #---------------------------------------------------------------------
    # Static elaboration
    #---------------------------------------------------------------------

    s.dpath = IntMulIterVarLatDpath()
    s.ctrl  = IntMulIterVarLatCtrl()

    # Connect input interface to dpath/ctrl

    connect( s.in_msg[ 0:32], s.dpath.in_msg_a  )
    connect( s.in_msg[32:64], s.dpath.in_msg_b  )
    connect( s.in_val,        s.ctrl.in_val     )
    connect( s.in_rdy,        s.ctrl.in_rdy     )

    # Connect dpath/ctrl to output interface

    connect( s.dpath.out_msg[0:32], s.out_msg )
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

    # If you would like poke into your design and add extra line trace
    # debugging information to the line_trace_str string. Ensure that the
    # line trace string always has the same fixed width every cycle to
    # create well-structured line traces

    line_trace_str = "?"
    
    line_trace_str += "{} {} | {} {} | {} {} | {} | {} {} | {} {} | {} " \
        .format( self.in_msg[0:32].value,
                 self.in_msg[32:64].value,
                 self.dpath.in_msg_a.value,
                 self.dpath.in_msg_b.value,
                 self.dpath.a_unsign.out.value,
                 self.dpath.b_unsign.out.value,
                 "Swap" if self.dpath.swap_ab.value else "Remn",
                 self.dpath.swap_a_mux.out.value,
                 self.dpath.swap_b_mux.out.value,
                 self.dpath.a_reg.out.value,
                 self.dpath.b_reg.out.value,
                 self.dpath.result_reg.out[0:32].value )

    if self.ctrl.state.out.value == self.ctrl.STATE_IDLE:
      line_trace_str += "I"
    if self.ctrl.state.out.value == self.ctrl.STATE_SETUP:
      line_trace_str += "S"
    if self.ctrl.state.out.value == self.ctrl.STATE_CALC:
      line_trace_str += "C"
    if self.ctrl.state.out.value == self.ctrl.STATE_DONE:
      line_trace_str += "D"


    return "{} ({}) {}" \
        .format( in_str, line_trace_str, out_str )

