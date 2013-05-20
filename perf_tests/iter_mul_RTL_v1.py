#=========================================================================
# Lab 1 - Iterative Variable Latency Integer Multiplier Unit
#=========================================================================

from new_pymtl  import *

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

  def elaborate_logic( s ):

    #---------------------------------------------------------------------
    # Combinational logic comparing number of ones in A and B
    #---------------------------------------------------------------------

    # Count how many leftbounds are in the input A

    s.in_msg_a_bits_cnt = LeftBoundCounter()
    s.connect( s.in_msg_a_bits_cnt.in_, s.in_msg_a )

    # Count how many leftbounds are in the input B

    s.in_msg_b_bits_cnt = LeftBoundCounter()
    s.connect( s.in_msg_b_bits_cnt.in_, s.in_msg_b )

    # Compare number of ones in A and B

    s.b_a_num_one_cmp = m = GtComparator(6)
    s.connect_dict({
      m.in0    : s.in_msg_b_bits_cnt.out,
      m.in1    : s.in_msg_a_bits_cnt.out,
      m.out    : s.swap_ab,
    })

    #---------------------------------------------------------------------
    # Swap muxes
    #---------------------------------------------------------------------

    # A swap mux

    s.swap_a_mux = m = Mux(32,2)
    s.connect_dict({
      m.sel                         : s.swap_mux_sel,
      m.in_[ IN_MUX_SEL_DONT_SWAP ] : s.in_msg_a,
      m.in_[ IN_MUX_SEL_SWAP ]      : s.in_msg_b,
    })

    # B swap mux

    s.swap_b_mux = m = Mux(32,2)
    s.connect_dict({
      m.sel                         : s.swap_mux_sel,
      m.in_[ IN_MUX_SEL_DONT_SWAP ] : s.in_msg_b,
      m.in_[ IN_MUX_SEL_SWAP ]      : s.in_msg_a,
    })

    #---------------------------------------------------------------------
    # Combinational logic after swap
    #---------------------------------------------------------------------

    # A zero extend

    s.a_zext = ZeroExtender(32,64)
    s.connect( s.a_zext.in_, s.swap_a_mux.out )

    # A mux

    s.a_shift_out = Wire(64)

    s.a_mux = m = Mux(64,2)
    s.connect_dict({
      m.sel                    : s.a_mux_sel,
      m.in_[ A_MUX_SEL_SETUP ] : s.a_zext.out,
      m.in_[ A_MUX_SEL_CALC  ] : s.a_shift_out,
    })

    # B mux

    s.b_shift_out = Wire(32)

    s.b_mux = m = Mux(32,2)
    s.connect_dict({
      m.sel    : s.b_mux_sel,
      m.in_[ B_MUX_SEL_SETUP ] : s.swap_b_mux.out,
      m.in_[ B_MUX_SEL_CALC  ] : s.b_shift_out,
    })

    # B zero comparator

    s.b_zcmp = m = ZeroComparator(32)
    s.connect_dict({
      m.in_   : s.b_mux.out,
      m.out   : s.b_equ_zero,
    })

    # B trailing zero counter
    #---------------------------------------------------------------------
    # Combinational logic before result register
    #---------------------------------------------------------------------

    # Result mux

    s.add_mux_out = Wire(64)

    s.result_mux = m = Mux(64,2)
    s.connect_dict({
      m.sel                         : s.result_mux_sel,
      m.in_[ RESULT_MUX_SEL_SETUP ] : 0,
      m.in_[ RESULT_MUX_SEL_CALC  ] : s.add_mux_out,
    })

    #---------------------------------------------------------------------
    # Working registers
    #---------------------------------------------------------------------

    # A register

    s.a_reg = Reg(64)
    s.connect( s.a_reg.in_, s.a_mux.out )

    # B register

    s.b_reg = Reg(32)
    s.connect( s.b_reg.in_, s.b_mux.out )

    # Result register

    s.result_reg = m = RegEn(64)
    s.connect_dict({
      m.en  : s.result_en,
      m.in_ : s.result_mux.out,
    })

    #---------------------------------------------------------------------
    # Combinational logic after A register
    #---------------------------------------------------------------------

    # A shifter

    s.a_shift = m = LeftLogicalShifter(64,6)
    s.connect_dict({
      m.in_   : s.a_reg.out,
      m.shamt : s.shamt,
    })

    s.connect( s.a_shift.out, s.a_shift_out )

    #---------------------------------------------------------------------
    # Combinational logic after B register
    #---------------------------------------------------------------------

    # s.connect least significant bit to status signal

    s.connect( s.b_reg.out[0], s.b_reg_lsb )

    # B shifter

    s.b_shift = m = RightLogicalShifter(32,6)
    s.connect_dict({
      m.in_   : s.b_reg.out,
      m.shamt : s.shamt,
    })

    s.connect( s.b_shift.out, s.b_shift_out )

    # Number of consecutive zeros in the LSB and is considered the
    # leading zeros

    s.b_trailzero = m = TrailingZeroCounter()
    s.connect_dict({
      m.in_   : s.b_reg.out,
      m.out   : s.b_leading_zero,
    })

    # B trailing one counter
    # Number of consecutive ones in the LSB and is considered the
    # leading ones

    s.b_trailone = m = TrailingOneCounter()
    s.connect_dict({
      m.in_   : s.b_reg.out,
      m.out   : s.b_leading_one,
    })

    #---------------------------------------------------------------------
    # Combinational logic after result register
    #---------------------------------------------------------------------

    # Subtractor

    s.sub = m = Subtractor(64)
    s.connect_dict({
      m.in0 : s.a_shift.out,
      m.in1 : s.a_reg.out,
    })

    # Adder

    s.adder = m = Adder(64)
    s.connect_dict({
      m.in0 : s.sub.out,
      m.in1 : s.result_reg.out,
    })

    # Adder mux

    s.add_mux = m = Mux(64,2)
    s.connect_dict({
      m.sel                       : s.add_mux_sel,
      m.in_[ ADD_MUX_SEL_RESULT ] : s.result_reg.out,
      m.in_[ ADD_MUX_SEL_ADD    ] : s.adder.out,
    })

    s.connect( s.add_mux.out, s.add_mux_out )

    # Direct output result register

    s.connect( s.result_reg.out, s.out_msg )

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

  def elaborate_logic( s ):

    # Directly s.connect least significant bit of the B register to the mux
    # select for the add mux. Careful, because we are exploiting a
    # specific encoding of the mux select bits!

    s.connect( s.b_reg_lsb, s.add_mux_sel )

    # Directly s.connect swap select to B-has-more-one signal
    # if B has more one, then we swap A and B

    s.connect( s.swap_mux_sel, s.swap_ab )

    # State element

    s.STATE_NBITS = 2
    s.STATE_IDLE  = 0
    s.STATE_SETUP = 1
    s.STATE_CALC  = 2
    s.STATE_DONE  = 3

    s.state = RegRst( s.STATE_NBITS, reset_value = s.STATE_IDLE )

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

    @s.combinational
    def state_outputs():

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

    @s.combinational
    def extra_logic():

      # Assign shift amount to B's number leading zeros but at least 1

      s.shamt.value = s.b_leading_zero.value if s.b_leading_zero.value > 0 \
        else s.b_leading_one.value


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

  def elaborate_logic( s ):

    #---------------------------------------------------------------------
    # Static elaboration
    #---------------------------------------------------------------------

    s.dpath = IntMulIterVarLatDpath()
    s.ctrl  = IntMulIterVarLatCtrl()

    # s.connect input interface to dpath/ctrl

    s.connect( s.in0,           s.dpath.in_msg_a  )
    s.connect( s.in1,           s.dpath.in_msg_b  )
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
      x.shamt          : y.shamt,
      x.swap_mux_sel   : y.swap_mux_sel,

      # Status Signals (dpath -> ctrl)
      x.b_reg_lsb      : y.b_reg_lsb,
      x.b_equ_zero     : y.b_equ_zero,
      x.b_leading_zero : y.b_leading_zero,
      x.b_leading_one  : y.b_leading_one,
      x.swap_ab        : y.swap_ab,
    })

  #-----------------------------------------------------------------------
  # Line tracing
  #-----------------------------------------------------------------------

  def line_trace( s ):

    in_msg  = "{} {}".format( s.in0, s.in1 )
    in_str  = valrdy_to_str( in_msg,    s.in_val,  s.in_rdy )
    out_str = valrdy_to_str( s.out_msg, s.out_val, s.out_rdy )

    # If you would like poke into your design and add extra line trace
    # debugging information to the line_trace_str string. Ensure that the
    # line trace string always has the same fixed width every cycle to
    # create well-structured line traces

    line_trace_str = " {} {} | {} {} | {} {} | {} " \
        .format( s.dpath.in_msg_a,
                 s.dpath.in_msg_b,
                 s.dpath.swap_a_mux.out,
                 s.dpath.swap_b_mux.out,
                 s.dpath.a_reg.out,
                 s.dpath.b_reg.out,
                 s.dpath.result_reg.out[0:32], )

    if s.ctrl.state.out == s.ctrl.STATE_IDLE: line_trace_str += "I"
    if s.ctrl.state.out == s.ctrl.STATE_CALC: line_trace_str += "C"
    if s.ctrl.state.out == s.ctrl.STATE_DONE: line_trace_str += "D"

    line_trace_str += "s" if s.dpath.swap_ab else "-"

    return "{} ({}) {}".format( in_str, line_trace_str, out_str )


#-------------------------------------------------------------------------
# Bits Counter Tree Style
#-------------------------------------------------------------------------
# Count how many ones are in the input.
# The other style is to use several small Lookup Tables and add together
# the results.

class PopCount32( Model ):

  def __init__( s ):
    s.in_  = InPort  ( 32 )
    s.out  = OutPort ( 6 )

  def elaborate_logic( s ):

    # Count how many ones are in the input. Start by counting the
    # neighbour two bits, then count neighbour four bits, until
    # neighbour 16 bits. Each result is stored in different space of the
    # data so they don't interfere with each other.

    # TODO: workaround for sensitivity list limitation... fix

    s.temp0 = Wire( 32 )
    s.temp1 = Wire( 32 )
    s.temp2 = Wire( 32 )
    s.temp3 = Wire( 32 )
    s.temp4 = Wire( 32 )

    @s.combinational
    def stage0():
      s.temp0.value = ((s.in_   >> 1 ) & 0x55555555) + (s.in_   & 0x55555555)

    @s.combinational
    def stage1():
      s.temp1.value = ((s.temp0 >> 2 ) & 0x33333333) + (s.temp0 & 0x33333333)

    @s.combinational
    def stage2():
      s.temp2.value = ((s.temp1 >> 4 ) & 0x0f0f0f0f) + (s.temp1 & 0x0f0f0f0f)

    @s.combinational
    def stage3():
      s.temp3.value = ((s.temp2 >> 8 ) & 0x00ff00ff) + (s.temp2 & 0x00ff00ff)

    @s.combinational
    def stage4():
      s.temp4.value = ((s.temp3 >> 16) & 0x0000ffff) + (s.temp3 & 0x0000ffff)

    s.connect( s.out, s.temp4[0:6] )

    #s.temp = [Wire( 32 ) for x in xrange(5)]
    #s.connect( s.out, s.temp[4][0:6] )
    #@s.combinational
    #def comb_logic():
    #  s.temp[0].value = ((s.in_     >> 1 ) & 0x55555555) + (s.in_     & 0x55555555)
    #  s.temp[1].value = ((s.temp[0] >> 2 ) & 0x33333333) + (s.temp[0] & 0x33333333)
    #  s.temp[2].value = ((s.temp[1] >> 4 ) & 0x0f0f0f0f) + (s.temp[1] & 0x0f0f0f0f)
    #  s.temp[3].value = ((s.temp[2] >> 8 ) & 0x00ff00ff) + (s.temp[2] & 0x00ff00ff)
    #  s.temp[4].value = ((s.temp[3] >> 16) & 0x0000ffff) + (s.temp[3] & 0x0000ffff)

#-------------------------------------------------------------------------
# Trailing Zero Counter
#-------------------------------------------------------------------------
# Counting consecutive trailing zero bits
class TrailingZeroCounter( Model ):

  def __init__( s ):
    s.in_  = InPort  ( 32 )
    s.out  = OutPort ( 6 )

  def elaborate_logic( s ):

    s.bits_cnt = PopCount32()

    # TODO: two combinational blocks needed to break combinational path
    #       fix later!
    @s.combinational
    def count_input():

      # Count how many trailing zeros are in the input.
      # First we take the input and minus it by 1, so the trailing zeros
      # will become all ones and the last one will will become zero.
      # Then we xor input with this result. Higher bits are the same so
      # they becomes 0 and lower bits will differ, including the last
      # one and the trailing zeros.

      s.bits_cnt.in_.value = s.in_ ^ (s.in_ - 1)

    @s.combinational
    def count_xor():

      # Then we count how many ones are in the xor result.
      # Number of zeros should be number of ones in the xor_result - 1

      s.out.value = s.bits_cnt.out - 1 if s.in_ != 0 else 32

#-------------------------------------------------------------------------
# Trailing One Counter
#-------------------------------------------------------------------------
# Counting consecutive trailing one bits
class TrailingOneCounter( Model ):

  def __init__( s ):
    s.in_  = InPort  ( 32 )
    s.out  = OutPort ( 6 )

  def elaborate_logic( s ):

    s.bits_cnt = PopCount32()

    @s.combinational
    def count_input():

      # Count how many trailing ones are in the input.
      # First we take the input and add it by 1, so the trailing ones
      # will become all zeros and the last zero will will become one.
      # Then we xor input with this result. Higher bits are the same so
      # they becomes 0 and lower bits will differ, including the last
      # zero and the trailing ones.

      s.bits_cnt.in_.value = s.in_ ^ (s.in_ + 1)

    @s.combinational
    def count_xor():

      # Then we count how many ones are in the xor result.
      # Number of zeros should be number of ones in the xor_result - 1

      s.out.value = s.bits_cnt.out - 1 if s.in_ != 0xffffffff else 32

#-------------------------------------------------------------------------
# Left boundary Counter
#-------------------------------------------------------------------------
# Left boundaries are the bits which is different with its left neighbor
class LeftBoundCounter( Model ):

  def __init__( s ):
    s.in_  = InPort  ( 32 )
    s.out  = OutPort ( 6 )

  def elaborate_logic( s ):
    s.xor_result = Wire( 32 )

    s.r_shiter = m = RightLogicalShifter(32)
    s.connect_dict({
      m.in_   : s.in_,
      m.shamt : 1,
    })

    s.pop_cnt = m = PopCount32()
    s.connect_dict({
      m.in_    : s.xor_result,
      m.out    : s.out,
    })

    @s.combinational
    def comb_logic():

      # XOR every bit with it's left neighbor, if one bit is having a
      # different value with it's left neighbor, then it's a left boundary
      # The XOR result will be one for the left boundaries
      # We then count the number of left boundaries from the XOR result
      # If MSBs are 0, then we don't count it as a left boundary and this
      # is only for our multiplier purpose

      s.xor_result.value = s.in_ ^ s.r_shiter.out

#-------------------------------------------------------------------------
# Register
#-------------------------------------------------------------------------
class Reg( Model ):

  @capture_args
  def __init__( self, nbits = 1 ):
    self.in_ = InPort  ( nbits )
    self.out = OutPort ( nbits )

  def elaborate_logic( self ):
    @self.posedge_clk
    def seq_logic():
      self.out.next = self.in_

#-------------------------------------------------------------------------
# Register with enable signal
#-------------------------------------------------------------------------
class RegEn( Model ):

  @capture_args
  def __init__( self, nbits = 1 ):
    self.in_ = InPort  ( nbits )
    self.en  = InPort  ( 1     )
    self.out = OutPort ( nbits )

  def elaborate_logic( self ):
    @self.posedge_clk
    def seq_logic():
      if self.en:
        self.out.next = self.in_

#-------------------------------------------------------------------------
# Register with reset signal
#-------------------------------------------------------------------------
# If reset = 1, then value will be reset to a default reset_value on the
# next clock edge
class RegRst( Model ):

  @capture_args
  def __init__( self, nbits = 1, reset_value = 0 ):

    # Ports

    self.in_ = InPort( nbits )
    self.out = OutPort( nbits )

    # Constants

    self.reset_value = reset_value

  def elaborate_logic( self ):
    @self.posedge_clk
    def seq_logic():
      if self.reset:
        self.out.next = self.reset_value
      else:
        self.out.next = self.in_

#-------------------------------------------------------------------------
# Mux
#-------------------------------------------------------------------------
# Multiplexor parameterizable by ports and bitwidth.
class Mux( Model ):

  @capture_args
  def __init__( s, nbits = 1, nports = 2 ):

    s.nports = nports
    s.nsel   = get_sel_nbits( nports )

    s.in_ = [ InPort( nbits ) for x in xrange( nports ) ]
    s.sel = InPort  ( s.nsel )
    s.out = OutPort ( nbits )

  def elaborate_logic( s ):
    @s.combinational
    def comb_logic():
      assert s.sel < s.nports

      # TODO: fix to use PortLists !
      s.out.v = s.in_[ s.sel.uint() ]

#-------------------------------------------------------------------------
# Adder
#-------------------------------------------------------------------------
class Adder( Model ):

  @capture_args
  def __init__( s, nbits = 1 ):
    s.nbits  = nbits
    s.twidth = nbits + 1

    s.in0  = InPort  ( nbits )
    s.in1  = InPort  ( nbits )
    s.cin  = InPort  ( 1     )

    s.out  = OutPort ( nbits )
    s.cout = OutPort ( 1     )

  def elaborate_logic( s ):
    s.temp = Wire( s.nbits+1 )
    s.connect( s.out,  s.temp[0:s.nbits] )
    s.connect( s.cout, s.temp[s.nbits]   )

    @s.combinational
    def comb_logic():
      t0 = zext( s.in0, s.twidth )
      t1 = zext( s.in1, s.twidth )
      s.temp.value = t0 + t1 + s.cin.value

#-------------------------------------------------------------------------
# Subtractor
#-------------------------------------------------------------------------

class Subtractor( Model ):

  @capture_args
  def __init__( s, nbits = 1 ):

    s.in0 = InPort  ( nbits )
    s.in1 = InPort  ( nbits )
    s.out = OutPort ( nbits )

  def elaborate_logic( s ):
    @s.combinational
    def comb_logic():
      s.out.value = s.in0.value - s.in1.value;

#-------------------------------------------------------------------------
# ZeroExtender
#-------------------------------------------------------------------------
class ZeroExtender( Model ):

  @capture_args
  def __init__( s, in_nbits = 1, out_nbits = 1 ):

    s.in_nbits  = in_nbits
    s.out_nbits = out_nbits

    s.in_ = InPort  ( in_nbits  )
    s.out = OutPort ( out_nbits )

  def elaborate_logic( s ):

    @s.combinational
    def comb_logic():
      s.out.value = zext( s.in_, s.out_nbits)

#-------------------------------------------------------------------------
# Zero Comparator
#-------------------------------------------------------------------------
class ZeroComparator( Model ):

  @capture_args
  def __init__( s, nbits = 1 ):

    s.in_ = InPort  ( nbits )
    s.out = OutPort ( 1     )

  def elaborate_logic( s ):
    @s.combinational
    def comb_logic():
      s.out.value = s.in_.value == 0

#-------------------------------------------------------------------------
# Greater-Than Comparator
#-------------------------------------------------------------------------
class GtComparator( Model ):

  @capture_args
  def __init__( s, nbits = 1 ):

    s.in0 = InPort  ( nbits )
    s.in1 = InPort  ( nbits )
    s.out = OutPort ( 1     )

  def elaborate_logic( s ):
    @s.combinational
    def comb_logic():
      s.out.value = s.in0.value > s.in1.value

#-------------------------------------------------------------------------
# LeftLogicalShifter
#-------------------------------------------------------------------------
class LeftLogicalShifter( Model ):

  @capture_args
  def __init__( s, inout_nbits = 1, shamt_nbits = 1 ):

    s.in_   = InPort  ( inout_nbits )
    s.shamt = InPort  ( shamt_nbits )
    s.out   = OutPort ( inout_nbits )

  def elaborate_logic( s ):
    @s.combinational
    def comb_logic():
      s.out.value = s.in_.value << s.shamt.value

#-------------------------------------------------------------------------
# RightLogicalShifter
#-------------------------------------------------------------------------
class RightLogicalShifter( Model ):

  @capture_args
  def __init__( s, inout_nbits = 1, shamt_nbits = 1 ):

    s.in_   = InPort  ( inout_nbits )
    s.shamt = InPort  ( shamt_nbits )
    s.out   = OutPort ( inout_nbits )

  def elaborate_logic( s ):
    @s.combinational
    def comb_logic():
      s.out.value = s.in_.value >> s.shamt.value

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
