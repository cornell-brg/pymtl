from pymtl import *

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
    s.swap_mux_sel   = InPort  (IN_SWAP_MUX_SEL_NBITS)

    # Status signals (dpath -> ctrl)

    s.b_reg_lsb      = OutPort (1)
    s.b_equ_zero     = OutPort (1)
    s.b_leading_zero = OutPort (6)
    s.b_leading_one  = OutPort (6)
    s.swap_ab        = OutPort (1)

    #---------------------------------------------------------------------
    # Combinational logic comparing number of ones in A and B
    #---------------------------------------------------------------------

    # Count how many leftbounds are in the input A

    s.in_msg_a_bits_cnt = LeftBoundCounter()
    connect( s.in_msg_a_bits_cnt.in_, s.in_msg_a )

    # Count how many leftbounds are in the input B

    s.in_msg_b_bits_cnt = LeftBoundCounter()
    connect( s.in_msg_b_bits_cnt.in_, s.in_msg_b )

    # Compare number of ones in A and B

    s.b_a_num_one_cmp = m = GtComparator(6)
    connect({
      m.in0    : s.in_msg_b_bits_cnt.out,
      m.in1    : s.in_msg_a_bits_cnt.out,
      m.out    : s.swap_ab,
    })

    #---------------------------------------------------------------------
    # Swap muxes
    #---------------------------------------------------------------------

    # A swap mux

    s.swap_a_mux = m = Mux2(32)
    connect({
      m.sel                         : s.swap_mux_sel,
      m.in_[ IN_MUX_SEL_DONT_SWAP ] : s.in_msg_a,
      m.in_[ IN_MUX_SEL_SWAP ]      : s.in_msg_b,
    })

    # B swap mux

    s.swap_b_mux = m = Mux2(32)
    connect({
      m.sel                         : s.swap_mux_sel,
      m.in_[ IN_MUX_SEL_DONT_SWAP ] : s.in_msg_b,
      m.in_[ IN_MUX_SEL_SWAP ]      : s.in_msg_a,
    })

    #---------------------------------------------------------------------
    # Combinational logic after swap
    #---------------------------------------------------------------------

    # A zero extend

    s.a_zext = ZeroExtender(32,64)
    connect( s.a_zext.in_, s.swap_a_mux.out )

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
      m.in_[ B_MUX_SEL_SETUP ] : s.swap_b_mux.out,
      m.in_[ B_MUX_SEL_CALC  ] : s.b_shift_out,
    })

    # B zero comparator

    s.b_zcmp = m = ZeroComparator(32)
    connect({
      m.in_   : s.b_mux.out,
      m.out   : s.b_equ_zero,
    })

    # B trailing zero counter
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

    s.sub = m = Subtractor(64)
    connect({
      m.in0 : s.a_shift.out,
      m.in1 : s.a_reg.out,
    })

    # Adder

    s.adder = m = Adder(64)
    connect({
      m.in0 : s.sub.out,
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

    # Direct output result register

    connect( s.result_reg.out, s.out_msg )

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
    s.swap_mux_sel   = OutPort (IN_SWAP_MUX_SEL_NBITS)

    # Status signals (dpath -> ctrl)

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

    # Assign shift amount to B's number leading zeros but at least 1

    s.shamt.value = s.b_leading_zero.value if s.b_leading_zero.value > 0 \
      else s.b_leading_one.value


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

    line_trace_str = "?"

    line_trace_str += " {} {} | {} {} | {} {} | {} " \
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

    line_trace_str += "s" if self.dpath.swap_ab.value else "-"

    return "{} ({}) {}" \
        .format( in_str, line_trace_str, out_str )

#-------------------------------------------------------------------------
# Bits Counter Tree Style
#-------------------------------------------------------------------------
# Count how many ones are in the input.
# The other style is to use several small Lookup Tables and add together
# the results.
class PopCount32( Model ):

  def __init__( self ):
    self.in_  = InPort  ( 32 )
    self.out  = OutPort ( 6 )

    self.temp = [Wire( 32 ) for x in xrange(5)]

    connect( self.out, self.temp[4][0:6] )

  @combinational
  def comb_logic( self ):

    # Count how many ones are in the input. Start by counting the 
    # neighbour two bits, then count neighbour four bits, until
    # neighbour 16 bits. Each result is stored in different space of the 
    # data so they don't interfere with each other.

    self.temp[0].value = ((self.in_.value     >> 1 ) & 0x55555555) + (self.in_.value     & 0x55555555)
    self.temp[1].value = ((self.temp[0].value >> 2 ) & 0x33333333) + (self.temp[0].value & 0x33333333)
    self.temp[2].value = ((self.temp[1].value >> 4 ) & 0x0f0f0f0f) + (self.temp[1].value & 0x0f0f0f0f)
    self.temp[3].value = ((self.temp[2].value >> 8 ) & 0x00ff00ff) + (self.temp[2].value & 0x00ff00ff)
    self.temp[4].value = ((self.temp[3].value >> 16) & 0x0000ffff) + (self.temp[3].value & 0x0000ffff)

#-------------------------------------------------------------------------
# Trailing One Counter
#-------------------------------------------------------------------------
# Counting consecutive trailing one bits
class TrailingOneCounter( Model ):

  def __init__( self ):
    self.in_  = InPort  ( 32 )
    self.out  = OutPort ( 6 )

    self.xor_result = Wire( 32 )

    self.bits_cnt = PopCount32()
    connect( self.bits_cnt.in_, self.xor_result )

  @combinational
  def comb_logic( self ):

    # Count how many trailing ones are in the input.
    # First we take the input and add it by 1, so the trailing ones
    # will become all zeros and the last zero will will become one.
    # Then we xor input with this result. Higher bits are the same so
    # they becomes 0 and lower bits will differ, including the last
    # zero and the trailing ones.

    self.xor_result.value = self.in_.value ^ (self.in_.value + 1)

    # Then we count how many ones are in the xor result.
    # Number of zeros should be number of ones in the xor_result - 1

    self.out.value = self.bits_cnt.out.value - 1 if self.in_.value != 0xffffffff else 32

#-------------------------------------------------------------------------
# Trailing Zero Counter
#-------------------------------------------------------------------------
# Counting consecutive trailing zero bits
class TrailingZeroCounter( Model ):

  def __init__( self ):
    self.in_  = InPort  ( 32 )
    self.out  = OutPort ( 6 )

    self.xor_result = Wire( 32 )

    self.bits_cnt = PopCount32()
    connect( self.bits_cnt.in_, self.xor_result )

  @combinational
  def comb_logic( self ):

    # Count how many trailing zeros are in the input.
    # First we take the input and minus it by 1, so the trailing zeros
    # will become all ones and the last one will will become zero.
    # Then we xor input with this result. Higher bits are the same so
    # they becomes 0 and lower bits will differ, including the last
    # one and the trailing zeros.

    self.xor_result.value = self.in_.value ^ (self.in_.value - 1)

    # Then we count how many ones are in the xor result.
    # Number of zeros should be number of ones in the xor_result - 1

    self.out.value = self.bits_cnt.out.value - 1 if self.in_.value != 0 else 32

#-------------------------------------------------------------------------
# Left boundary Counter
#-------------------------------------------------------------------------
# Left boundaries are the bits which is different with its left neighbor
class LeftBoundCounter( Model ):

  def __init__( self ):
    self.in_  = InPort  ( 32 )
    self.out  = OutPort ( 6 )

    self.xor_result = Wire( 32 )

    self.r_shiter = m = RightLogicalShifter(32)
    connect({
      m.in_   : self.in_,
      m.shamt : 1,
    })

    self.pop_cnt = m = PopCount32()
    connect({
      m.in_    : self.xor_result,
      m.out    : self.out,
    })

  @combinational
  def comb_logic( self ):

    # XOR every bit with it's left neighbor, if one bit is having a
    # different value with it's left neighbor, then it's a left boundary
    # The XOR result will be one for the left boundaries
    # We then count the number of left boundaries from the XOR result
    # If MSBs are 0, then we don't count it as a left boundary and this
    # is only for our multiplier purpose

    self.xor_result.value = self.in_.value ^ self.r_shiter.out.value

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
# Mux3
#-------------------------------------------------------------------------
class Mux3( Model ):

  def __init__( self, nbits = 1 ):
    self.in_ = [ InPort( nbits ) for x in xrange(3) ]
    self.sel = InPort  ( 2     )
    self.out = OutPort ( nbits )

  @combinational
  def comb_logic( self ):
    assert self.sel.value < 3

    if self.sel.value == 0:
      self.out.value = self.in_[0].value
    elif self.sel.value == 1:
      self.out.value = self.in_[1].value
    else:
      self.out.value = self.in_[2].value

#-------------------------------------------------------------------------
# Greater-Than Comparator
#-------------------------------------------------------------------------
class GtComparator( Model ):

  def __init__( self, nbits = 1 ):
    self.in0 = InPort  ( nbits )
    self.in1 = InPort  ( nbits )
    self.out = OutPort ( 1     )

  @combinational
  def comb_logic( self ):
    self.out.value = self.in0.value > self.in1.value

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
# Subtractor
#-------------------------------------------------------------------------
class Subtractor( Model ):

  def __init__( self, nbits = 1 ):
    self.in0 = InPort  ( nbits )
    self.in1 = InPort  ( nbits )
    self.out = OutPort ( nbits )

  @combinational
  def comb_logic( self ):
    self.out.value = self.in0.value - self.in1.value;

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
