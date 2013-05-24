from new_pymtl  import *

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

  def elaborate_logic( s ):

    #---------------------------------------------------------------------
    # Combinational logic comparing number of ones in A and B
    #---------------------------------------------------------------------

   # A and B sign status signals

    s.connect( s.sign_a, s.in_msg_a[31] )
    s.connect( s.sign_b, s.in_msg_b[31] )

    # A unsign unit

    s.unsign_a = UnsignUnit( 32 )
    s.connect( s.unsign_a.in_, s.in_msg_a )

    # B unsign unit

    s.unsign_b = UnsignUnit( 32 )
    s.connect( s.unsign_b.in_, s.in_msg_b )

    #---------------------------------------------------------------------
    # Combinational logic after swap
    #---------------------------------------------------------------------

    # A zero extend

    s.a_zext = ZeroExtender(32,64)
    s.connect( s.a_zext.in_, s.unsign_a.out )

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
      m.in_[ B_MUX_SEL_SETUP ] : s.unsign_b.out,
      m.in_[ B_MUX_SEL_CALC  ] : s.b_shift_out,
    })

    # B zero comparator

    s.b_zcmp = m = ZeroComparator(32)
    s.connect_dict({
      m.in_   : s.b_mux.out,
      m.out   : s.b_equ_zero,
    })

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
      m.out   : s.a_shift_out,
    })

    #---------------------------------------------------------------------
    # Combinational logic after B register
    #---------------------------------------------------------------------

    # Connect least significant bit to status signal

    s.connect( s.b_reg.out[0], s.b_reg_lsb )

    # B shifter

    s.b_shift = m = RightLogicalShifter(32,6)
    s.connect_dict({
      m.in_   : s.b_reg.out,
      m.shamt : s.shamt,
      m.out   : s.b_shift_out,
    })

    s.b_shift_one = m = RightLogicalShifter(32,6)
    s.connect_dict({
      m.in_   : s.b_reg.out,
      m.shamt : 1,
    })

    # Determine position of least significant set bit, use this for shift

    s.encoder = m = ReversePriorityEncoder()
    s.connect_dict({
      m.in_   : s.b_shift_one.out,
      m.out   : s.b_tail_zeros,
    })

    #---------------------------------------------------------------------
    # Combinational logic after result register
    #---------------------------------------------------------------------

    # Adder

    s.adder = m = Adder(64)
    s.connect_dict({
      m.in0 : s.a_reg.out,
      m.in1 : s.result_reg.out,
    })

    # Adder mux

    s.add_mux = m = Mux(64,2)
    s.connect_dict({
      m.sel                       : s.add_mux_sel,
      m.in_[ ADD_MUX_SEL_RESULT ] : s.result_reg.out,
      m.in_[ ADD_MUX_SEL_ADD    ] : s.adder.out,
      m.out                       : s.add_mux_out,
    })

    # Result Sign Unit

    s.signed_result = SignUnit( 64 )
    s.connect( s.signed_result.in_, s.result_reg.out )

    # Signed Result Mux

    s.signed_result_mux = m = Mux(64,2)
    s.connect_dict({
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

      # Assign shift amount to B's number trailing zeros but at least 1

      s.shamt.value = s.b_tail_zeros + 1;

      # If either input is signed, make the output signed as well

      s.sign_mux_sel.value = s.sign_a ^ s.sign_b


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

    # Connect input interface to dpath/ctrl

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
      x.sign_mux_sel   : y.sign_mux_sel,

      # Status Signals (dpath -> ctrl)
      x.b_reg_lsb      : y.b_reg_lsb,
      x.b_equ_zero     : y.b_equ_zero,
      x.b_tail_zeros   : y.b_tail_zeros,
      x.sign_a         : y.sign_a,
      x.sign_b         : y.sign_b,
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
                 s.dpath.unsign_a.out,
                 s.dpath.unsign_b.out,
                 s.dpath.a_reg.out,
                 s.dpath.b_reg.out,
                 s.dpath.result_reg.out[0:32], )

    if s.ctrl.state.out == s.ctrl.STATE_IDLE: line_trace_str += "I"
    if s.ctrl.state.out == s.ctrl.STATE_CALC: line_trace_str += "C"
    if s.ctrl.state.out == s.ctrl.STATE_DONE: line_trace_str += "D"

    line_trace_str += "s" if s.dpath.sign_mux_sel else "-"

    return "{} ({}) {}".format( in_str, line_trace_str, out_str )


#-------------------------------------------------------------------------
# ReversePriorityEncoder
#-------------------------------------------------------------------------
class ReversePriorityEncoder( Model ):

  def __init__( s ):
    s.in_  = InPort  ( 32 )
    s.out  = OutPort ( 6 )
    s.val  = OutPort ( 1 )

  def elaborate_logic( s ):

    @s.combinational
    def comb_logic():

      # Look-up table for encodings

      if   s.in_[ 0]: s.out.v =  0
      elif s.in_[ 1]: s.out.v =  1
      elif s.in_[ 2]: s.out.v =  2
      elif s.in_[ 3]: s.out.v =  3
      elif s.in_[ 4]: s.out.v =  4
      elif s.in_[ 5]: s.out.v =  5
      elif s.in_[ 6]: s.out.v =  6
      elif s.in_[ 7]: s.out.v =  7
      elif s.in_[ 8]: s.out.v =  8
      elif s.in_[ 9]: s.out.v =  9
      elif s.in_[10]: s.out.v = 10
      elif s.in_[11]: s.out.v = 11
      elif s.in_[12]: s.out.v = 12
      elif s.in_[13]: s.out.v = 13
      elif s.in_[14]: s.out.v = 14
      elif s.in_[15]: s.out.v = 15
      elif s.in_[16]: s.out.v = 16
      elif s.in_[17]: s.out.v = 17
      elif s.in_[18]: s.out.v = 18
      elif s.in_[19]: s.out.v = 19
      elif s.in_[20]: s.out.v = 20
      elif s.in_[21]: s.out.v = 21
      elif s.in_[22]: s.out.v = 22
      elif s.in_[23]: s.out.v = 23
      elif s.in_[24]: s.out.v = 24
      elif s.in_[25]: s.out.v = 25
      elif s.in_[26]: s.out.v = 26
      elif s.in_[27]: s.out.v = 27
      elif s.in_[28]: s.out.v = 28
      elif s.in_[29]: s.out.v = 29
      elif s.in_[30]: s.out.v = 30
      elif s.in_[31]: s.out.v = 31
      else:           s.out.v =  0

      # Output is valid only if there is a 1 in the input

      s.val.v = s.in_ != 0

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

    self.in_ = InPort( nbits )
    self.out = OutPort( nbits )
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
# UnsignUnit
#-------------------------------------------------------------------------
class UnsignUnit( Model ):

  @capture_args
  def __init__( s, nbits ):

    s.nbits = nbits
    s.in_ = InPort  ( nbits )
    s.out = OutPort ( nbits )

  def elaborate_logic( s ):
    @s.combinational
    def comb_logic():
      if s.in_.value[s.nbits-1]:
        s.out.value = ~s.in_.value + 1
      else:
        s.out.value = s.in_.value

#-------------------------------------------------------------------------
# SignUnit
#-------------------------------------------------------------------------
class SignUnit( Model ):

  @capture_args
  def __init__( s, nbits = 1 ):

    s.in_ = InPort  ( nbits )
    s.out = OutPort ( nbits )

  def elaborate_logic( s ):
    @s.combinational
    def comb_logic():
      s.out.value = ~s.in_.value + 1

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
