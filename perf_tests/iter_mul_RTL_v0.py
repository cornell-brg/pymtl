from pymtl import *

# Define datapath and control unit models here

# Constants

SIGN_MUX_SEL_NBITS      = 1
SIGN_MUX_SEL_NOT_SIGNED = 0
SIGN_MUX_SEL_SIGNED     = 1

A_MUX_SEL_NBITS         = 1
A_MUX_SEL_SETUP         = 0
A_MUX_SEL_CALC          = 1
A_MUX_SEL_X             = 0

B_MUX_SEL_NBITS         = 1
B_MUX_SEL_SETUP         = 0
B_MUX_SEL_CALC          = 1
B_MUX_SEL_X             = 0

RESULT_MUX_SEL_NBITS    = 1
RESULT_MUX_SEL_SETUP    = 0
RESULT_MUX_SEL_CALC     = 1
RESULT_MUX_SEL_X        = 0

ADD_MUX_SEL_NBITS       = 1
ADD_MUX_SEL_RESULT      = 0
ADD_MUX_SEL_ADD         = 1
ADD_MUX_SEL_X           = 0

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
    s.shamt          = InPort  (6)
    s.sign_mux_sel   = InPort  (SIGN_MUX_SEL_NBITS)

    # Status signals (dpath -> ctrl)

    s.b_reg_lsb      = OutPort (1)
    s.b_equ_zero     = OutPort (1)
    s.b_tail_zeros   = OutPort (6)
    s.sign_a         = OutPort (1)
    s.sign_b         = OutPort (1)

    #---------------------------------------------------------------------
    # Combinational logic comparing number of ones in A and B
    #---------------------------------------------------------------------

   # A and B sign status signals

    connect( s.sign_a, s.in_msg_a[31] )
    connect( s.sign_b, s.in_msg_b[31] )

    # A unsign unit

    s.unsign_a = UnsignUnit( 32 )
    connect( s.unsign_a.in_, s.in_msg_a )

    # B unsign unit

    s.unsign_b = UnsignUnit( 32 )
    connect( s.unsign_b.in_, s.in_msg_b )

    #---------------------------------------------------------------------
    # Combinational logic after swap
    #---------------------------------------------------------------------

    # A zero extend

    s.a_zext = ZeroExtender(32,64)
    connect( s.a_zext.in_, s.unsign_a.out )

    # A mux

    s.a_shift_out = Wire(64)

    s.a_mux = m = Mux2(64)
    connect({
      m.sel                    : s.a_mux_sel,
      m.in_[ A_MUX_SEL_SETUP ] : s.a_zext.out,
      m.in_[ A_MUX_SEL_CALC  ] : s.a_shift_out,
    })

    # B mux

    s.b_shift_out = Wire(32)

    s.b_mux = m = Mux2(32)
    connect({
      m.sel    : s.b_mux_sel,
      m.in_[ B_MUX_SEL_SETUP ] : s.unsign_b.out,
      m.in_[ B_MUX_SEL_CALC  ] : s.b_shift_out,
    })

    # B zero comparator

    s.b_zcmp = m = ZeroComparator(32)
    connect({
      m.in_   : s.b_mux.out,
      m.out   : s.b_equ_zero,
    })

    #---------------------------------------------------------------------
    # Combinational logic before result register
    #---------------------------------------------------------------------

    # Result mux

    s.add_mux_out = Wire(64)

    s.result_mux = m = Mux2(64)
    connect({
      m.sel                         : s.result_mux_sel,
      m.in_[ RESULT_MUX_SEL_SETUP ] : 0,
      m.in_[ RESULT_MUX_SEL_CALC  ] : s.add_mux_out,
    })

    #---------------------------------------------------------------------
    # Working registers
    #---------------------------------------------------------------------

    # A register

    s.a_reg = Reg(64)
    connect( s.a_reg.in_, s.a_mux.out )

    # B register

    s.b_reg = Reg(32)
    connect( s.b_reg.in_, s.b_mux.out )

    # Result register

    s.result_reg = m = RegEn(64)
    connect({
      m.en  : s.result_en,
      m.in_ : s.result_mux.out,
    })

    #---------------------------------------------------------------------
    # Combinational logic after A register
    #---------------------------------------------------------------------

    # A shifter

    s.a_shift = m = LeftLogicalShifter(64,6)
    connect({
      m.in_   : s.a_reg.out,
      m.shamt : s.shamt,
    })

    connect( s.a_shift.out, s.a_shift_out )

    #---------------------------------------------------------------------
    # Combinational logic after B register
    #---------------------------------------------------------------------

    # Connect least significant bit to status signal

    connect( s.b_reg.out[0], s.b_reg_lsb )

    # B shifter

    s.b_shift = m = RightLogicalShifter(32,6)
    connect({
      m.in_   : s.b_reg.out,
      m.shamt : s.shamt,
    })

    connect( s.b_shift.out, s.b_shift_out )

    s.b_shift_one = m = RightLogicalShifter(32,6)
    connect({
      m.in_   : s.b_reg.out,
      m.shamt : 1,
    })

    # Determine position of least significant set bit, use this for shift

    s.encoder = m = ReversePriorityEncoder()
    connect({
      m.in_   : s.b_shift_one.out,
      m.out   : s.b_tail_zeros,
    })

    #---------------------------------------------------------------------
    # Combinational logic after result register
    #---------------------------------------------------------------------

    # Adder

    s.adder = m = Adder(64)
    connect({
      m.in0 : s.a_reg.out,
      m.in1 : s.result_reg.out,
    })

    # Adder mux

    s.add_mux = m = Mux2(64)
    connect({
      m.sel                       : s.add_mux_sel,
      m.in_[ ADD_MUX_SEL_RESULT ] : s.result_reg.out,
      m.in_[ ADD_MUX_SEL_ADD    ] : s.adder.out,
    })

    connect( s.add_mux.out, s.add_mux_out )

    # Result Sign Unit

    s.signed_result = SignUnit( 64 )
    connect( s.signed_result.in_, s.result_reg.out )

    # Signed Result Mux

    s.signed_result_mux = m = Mux2(64)
    connect({
      m.sel                            : s.sign_mux_sel,
      m.in_[ SIGN_MUX_SEL_NOT_SIGNED ] : s.result_reg.out,
      m.in_[ SIGN_MUX_SEL_SIGNED     ] : s.signed_result.out,
      m.out                            : s.out_msg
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
    s.shamt          = OutPort (6)
    s.sign_mux_sel   = OutPort (SIGN_MUX_SEL_NBITS)

    # Status signals (dpath -> ctrl)

    s.b_reg_lsb      = InPort  (1)
    s.b_equ_zero     = InPort  (1)
    s.b_tail_zeros   = InPort  (6)
    s.sign_a         = InPort  (1)
    s.sign_b         = InPort  (1)

    # Directly connect least significant bit of the B register to the mux
    # select for the add mux. Careful, because we are exploiting a
    # specific encoding of the mux select bits!

    connect( s.b_reg_lsb, s.add_mux_sel )

    # State element

    s.STATE_NBITS = 2
    s.STATE_IDLE  = 0
    s.STATE_SETUP = 1
    s.STATE_CALC  = 2
    s.STATE_DONE  = 3

    s.state    = RegRst( s.STATE_NBITS, reset_value = s.STATE_IDLE )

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
        if ( s.b_equ_zero.value == 1 ):
          next_state = s.STATE_DONE
        else:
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

      s.result_en.value       = 1
      s.a_mux_sel.value       = A_MUX_SEL_SETUP
      s.b_mux_sel.value       = B_MUX_SEL_SETUP
      s.result_mux_sel.value  = RESULT_MUX_SEL_SETUP

    # In CALC state we iteratively add/shift to caculate mult

    elif current_state == s.STATE_CALC:

      s.in_rdy.value          = 0
      s.out_val.value         = 0

      s.result_en.value       = 1
      s.a_mux_sel.value       = A_MUX_SEL_CALC
      s.b_mux_sel.value       = B_MUX_SEL_CALC
      s.result_mux_sel.value  = RESULT_MUX_SEL_CALC

    # In DONE state we directly output result register

    elif current_state == s.STATE_DONE:

      s.in_rdy.value          = 0
      s.out_val.value         = 1

      s.result_en.value       = 0
      s.a_mux_sel.value       = A_MUX_SEL_X
      s.b_mux_sel.value       = B_MUX_SEL_X
      s.result_mux_sel.value  = RESULT_MUX_SEL_X

  #-----------------------------------------------------------------------
  # Extra logic
  #-----------------------------------------------------------------------

  @combinational
  def extra_logic( s ):

      # Assign shift amount to B's number trailing zeros but at least 1

      s.shamt.value = s.b_tail_zeros.value + 1;

      # If either input is signed, make the output signed as well

      s.sign_mux_sel.value = s.sign_a.value ^ s.sign_b.value


#=========================================================================
# IterMul
#=========================================================================
class IterMul( Model ):

  def __init__( s ):

    #---------------------------------------------------------------------
    # Declare ports and wires
    #---------------------------------------------------------------------

    s.in0     = InPort  (32)
    s.in1     = InPort  (32)
    s.in_val  = InPort  (1 )
    s.in_rdy  = OutPort (1 )

    s.out_msg = OutPort (32)
    s.out_val = OutPort (1 )
    s.out_rdy = InPort  (1 )


    #---------------------------------------------------------------------
    # Static elaboration
    #---------------------------------------------------------------------

    s.dpath = IntMulIterVarLatDpath()
    s.ctrl  = IntMulIterVarLatCtrl()

    # Connect input interface to dpath/ctrl

    connect( s.in0,           s.dpath.in_msg_a  )
    connect( s.in1,           s.dpath.in_msg_b  )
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
      valrdy_to_str( '{} {}'.format( self.in0.value, self.in1.value ),
        self.in_val.value, self.in_rdy.value )

    out_str = \
      valrdy_to_str( self.out_msg.value,
        self.out_val.value, self.out_rdy.value )

    # If you would like poke into your design and add extra line trace
    # debugging information to the line_trace_str string. Ensure that the
    # line trace string always has the same fixed width every cycle to
    # create well-structured line traces


    line_trace_str = " {} {} | {} {} | {} {} | {} " \
        .format( self.dpath.in_msg_a.value,
                 self.dpath.in_msg_b.value,
                 self.dpath.swap_a_mux.out.value,
                 self.dpath.swap_b_mux.out.value,
                 self.dpath.a_reg.out.value,
                 self.dpath.b_reg.out.value,
                 self.dpath.result_reg.out[0:32].value, )

    if self.ctrl.state.out.value == self.ctrl.STATE_IDLE:
      line_trace_str += "I"
    if self.ctrl.state.out.value == self.ctrl.STATE_CALC:
      line_trace_str += "C"
    if self.ctrl.state.out.value == self.ctrl.STATE_DONE:
      line_trace_str += "D"

    line_trace_str += "s" if s.dpath.sign_mux_sel.value else "-"

    return "{} ({}) {}" \
        .format( in_str, line_trace_str, out_str )


#-------------------------------------------------------------------------
# ReversePriorityEncoder
#-------------------------------------------------------------------------
class ReversePriorityEncoder( Model ):

  def __init__( s ):
    s.in_  = InPort  ( 32 )
    s.out  = OutPort ( 6 )
    s.val  = OutPort ( 1 )

  @combinational
  def comb_logic( s ):

    # Look-up table for encodings

    if   s.in_[ 0].value: s.out.value =  0
    elif s.in_[ 1].value: s.out.value =  1
    elif s.in_[ 2].value: s.out.value =  2
    elif s.in_[ 3].value: s.out.value =  3
    elif s.in_[ 4].value: s.out.value =  4
    elif s.in_[ 5].value: s.out.value =  5
    elif s.in_[ 6].value: s.out.value =  6
    elif s.in_[ 7].value: s.out.value =  7
    elif s.in_[ 8].value: s.out.value =  8
    elif s.in_[ 9].value: s.out.value =  9
    elif s.in_[10].value: s.out.value = 10
    elif s.in_[11].value: s.out.value = 11
    elif s.in_[12].value: s.out.value = 12
    elif s.in_[13].value: s.out.value = 13
    elif s.in_[14].value: s.out.value = 14
    elif s.in_[15].value: s.out.value = 15
    elif s.in_[16].value: s.out.value = 16
    elif s.in_[17].value: s.out.value = 17
    elif s.in_[18].value: s.out.value = 18
    elif s.in_[19].value: s.out.value = 19
    elif s.in_[20].value: s.out.value = 20
    elif s.in_[21].value: s.out.value = 21
    elif s.in_[22].value: s.out.value = 22
    elif s.in_[23].value: s.out.value = 23
    elif s.in_[24].value: s.out.value = 24
    elif s.in_[25].value: s.out.value = 25
    elif s.in_[26].value: s.out.value = 26
    elif s.in_[27].value: s.out.value = 27
    elif s.in_[28].value: s.out.value = 28
    elif s.in_[29].value: s.out.value = 29
    elif s.in_[30].value: s.out.value = 30
    elif s.in_[31].value: s.out.value = 31
    else:                 s.out.value =  0

    # Output is valid only if there is a 1 in the input

    s.val.value = s.in_.value != 0

#-------------------------------------------------------------------------
# Register
#-------------------------------------------------------------------------
class Reg( Model ):

  def __init__( self, nbits = 1 ):
    self.in_ = InPort  ( nbits )
    self.out = OutPort ( nbits )

  @posedge_clk
  def seq_logic( self ):
    self.out.next = self.in_.value

#-------------------------------------------------------------------------
# Register with enable signal
#-------------------------------------------------------------------------
class RegEn( Model ):

  def __init__( self, nbits = 1 ):
    self.in_ = InPort  ( nbits )
    self.en  = InPort  ( 1     )
    self.out = OutPort ( nbits )

  @posedge_clk
  def seq_logic( self ):
    if self.en.value:
      self.out.next = self.in_.value

#-------------------------------------------------------------------------
# Register with reset signal
#-------------------------------------------------------------------------
# If reset = 1, then value will be reset to a default reset_value on the
# next clock edge
class RegRst( Model ):

  def __init__( self, nbits = 1, reset_value = 0 ):
    self.in_ = InPort( nbits )
    self.out = OutPort( nbits )

    self.reset_value = reset_value

  @posedge_clk
  def seq_logic( self ):
    if self.reset.value:
      self.out.next = self.reset_value
    else:
      self.out.next = self.in_.value

#-------------------------------------------------------------------------
# Mux2
#-------------------------------------------------------------------------
class Mux2( Model ):

  def __init__( self, nbits = 1 ):
    self.in_ = [ InPort( nbits ) for x in xrange(2) ]
    self.sel = InPort  ( 1     )
    self.out = OutPort ( nbits )

  @combinational
  def comb_logic( self ):
    assert self.sel.value < 2
    if self.sel.value == 0:
      self.out.value = self.in_[0].value
    else:
      self.out.value = self.in_[1].value

#-------------------------------------------------------------------------
# Adder
#-------------------------------------------------------------------------
class Adder( Model ):

  def __init__( self, nbits = 1 ):

    self.nbits  = nbits
    self.twidth = nbits + 1
    self.in0  = InPort  ( nbits )
    self.in1  = InPort  ( nbits )
    self.cin  = InPort  ( 1     )
    self.out  = OutPort ( nbits )
    self.cout = OutPort ( 1     )

    self.temp = Wire( nbits+1 )

    connect( self.out,  self.temp[0:nbits] )
    connect( self.cout, self.temp[nbits]   )

  @combinational
  def comb_logic( self ):

    # Zero extend the inputs by one bit so we can generate an extra
    # carry out bit

    t0 = self.in0.value.zext( self.twidth )
    t1 = self.in1.value.zext( self.twidth )

    self.temp.value = t0 + t1 + self.cin.value

#-------------------------------------------------------------------------
# ZeroExtender
#-------------------------------------------------------------------------
class ZeroExtender( Model ):

  def __init__( self, in_nbits = 1, out_nbits = 1 ):
    self.in_ = InPort  ( in_nbits  )
    self.out = OutPort ( out_nbits )

    # WORKAROUND: Connecting a constant a slice directly doesn't work
    # yet, but when it does we can remove this temporary wire.
    self.temp = Wire( out_nbits - in_nbits )

    connect( self.out[0:in_nbits],         self.in_  )
    connect( self.out[in_nbits:out_nbits], self.temp )
    connect( self.temp,                    0         )

#-------------------------------------------------------------------------
# Zero Comparator
#-------------------------------------------------------------------------
class ZeroComparator( Model ):

  def __init__( self, nbits = 1 ):
    self.in_ = InPort  ( nbits )
    self.out = OutPort ( 1     )

  @combinational
  def comb_logic( self ):
    self.out.value = self.in_.value == 0

#-------------------------------------------------------------------------
# LeftLogicalShifter
#-------------------------------------------------------------------------
class LeftLogicalShifter( Model ):

  def __init__( self, inout_nbits = 1, shamt_nbits = 1 ):
    self.in_   = InPort  ( inout_nbits )
    self.shamt = InPort  ( shamt_nbits )
    self.out   = OutPort ( inout_nbits )

  @combinational
  def comb_logic( self ):
    self.out.value = self.in_.value << self.shamt.value

#-------------------------------------------------------------------------
# RightLogicalShifter
#-------------------------------------------------------------------------
class RightLogicalShifter( Model ):

  def __init__( self, inout_nbits = 1, shamt_nbits = 1 ):
    self.in_   = InPort  ( inout_nbits )
    self.shamt = InPort  ( shamt_nbits )
    self.out   = OutPort ( inout_nbits )

  @combinational
  def comb_logic( self ):
    self.out.value = self.in_.value >> self.shamt.value

#-------------------------------------------------------------------------
# UnsignUnit
#-------------------------------------------------------------------------
class UnsignUnit( Model ):

  @capture_args
  def __init__( self, nbits ):

    self.nbits = nbits
    self.in_ = InPort  ( nbits )
    self.out = OutPort ( nbits )

  @combinational
  def comb_logic( self ):
    if self.in_.value[self.nbits-1]:
      self.out.value = ~self.in_.value + 1
    else:
      self.out.value = self.in_.value

#-------------------------------------------------------------------------
# SignUnit
#-------------------------------------------------------------------------
class SignUnit( Model ):

  @capture_args
  def __init__( self, nbits = 1 ):

    self.in_ = InPort  ( nbits )
    self.out = OutPort ( nbits )

  @combinational
  def comb_logic( self ):
    self.out.value = ~self.in_.value + 1

#-------------------------------------------------------------------------
# Utility linetracing function
#-------------------------------------------------------------------------
def valrdy_to_str( msg, val, rdy ):

  str = "{}".format( msg )
  num_chars = len(str)

  if val and not rdy:
    str = "#".ljust(num_chars)
  elif not val and rdy:
    str = " ".ljust(num_chars)
  elif not val and not rdy:
    str = ".".ljust(num_chars)

  return str
