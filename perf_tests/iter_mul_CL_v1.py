from new_pymtl import *

class IterMul( Model ):

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( s ):

    s.in0     = InPort  ( 32 )
    s.in1     = InPort  ( 32 )
    s.in_val  = InPort  ( 1  )
    s.in_rdy  = OutPort ( 1  )

    s.out_msg = OutPort ( 32 )
    s.out_val = OutPort ( 1  )
    s.out_rdy = InPort  ( 1  )

  #-----------------------------------------------------------------------
  # Elaborate Logic
  #-----------------------------------------------------------------------

  def elaborate_logic( s ):
    # Buffer to hold message

    s.buf_a     = Bits( 32, 0 )
    s.buf_b     = Bits( 32, 0 )
    s.buf_full  = False

    s.result    = Bits( 64, 0 )

    #-----------------------------------------------------------------------
    # Tick
    #-----------------------------------------------------------------------

    @s.tick
    def logic():

      # At the end of the cycle, we AND together the val/rdy bits to
      # determine if the input/output message transactions occured.

      in_go  = s.in_val  and s.in_rdy
      out_go = s.out_val and s.out_rdy

      # If the output transaction occured, then clear the buffer full bit.
      # Note that we do this _first_ before we process the input
      # transaction so we can essentially pipeline this control logic.

      if out_go:
        s.buf_full = False

      # If the input transaction occured, then write the input message into
      # our internal buffer and update the buffer full bit

      if in_go:

        # Initialize variables

        s.result      = Bits( 64, 0 )
        s.buf_full    = True
        s.b_is_zero   = False

        # Optimization: swap A and B if there's more bits in B than A

        bits_a  = pop_count( s.in0 ^ ( s.in0 >> 1 ) )
        bits_b  = pop_count( s.in1 ^ ( s.in1 >> 1 ) )
        if bits_b > bits_a:
          s.buf_a       = zext( s.in1, 64 )
          s.buf_b       = s.in0
        else:
          s.buf_a       = zext( s.in0, 64 )
          s.buf_b       = s.in1

      # Else condition unnecessary, but forces a stall cycle in order to
      # make the CL ncycles match the RTL ncycles!

      else:

        # Determine shift amount based on trailing 0s (or 1s) in buf_b

        trail_0 = trailing_zeros( s.buf_b )
        trail_1 = trailing_ones ( s.buf_b )
        shamt = trail_0 if trail_0 else trail_1

        # Calculate result for this iteration if LSB of b is set

        if s.buf_b[0]:
          a_shift  = s.buf_a << shamt
          s.result = s.result + ( a_shift - s.buf_a )

        # Update a and b buffers, test for termination

        s.buf_a     = s.buf_a << shamt
        s.buf_b     = s.buf_b >> shamt
        s.b_is_zero = ( s.buf_b == 0 )

      # The output message is always the multiplication of the operands
      # stored in the buffer

      s.out_msg.next = s.result[0:32]

      # The output message if valid if the buffer is full

      s.out_val.next = s.buf_full and s.b_is_zero
      s.in_rdy.next  = not s.buf_full

  def line_trace( s ):

    in_msg  = "{} {}".format( s.in0, s.in1 )
    in_str  = valrdy_to_str( in_msg,    s.in_val,  s.in_rdy  )
    out_str = valrdy_to_str( s.out_msg, s.out_val, s.out_rdy )

    line_trace_str = "{} {} | {}".format( s.buf_a, s.buf_b, s.result[0:32] )

    return "{} ({}) {}".format( in_str, line_trace_str, out_str )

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

#-------------------------------------------------------------------------
# pop_count utility function
#-------------------------------------------------------------------------
# Takes a Bits object and hackily counts the number of ones.
def pop_count( bits ):
  bit_str = bin( bits.uint() )
  return bit_str.count('1')

#-------------------------------------------------------------------------
# trailing_zeros utility function
#-------------------------------------------------------------------------
# Takes a Bits object and hackily counts the trailing zeros.
def trailing_zeros( bits ):
  bit_str = bin( bits.uint() )
  return len( bit_str ) - len( bit_str.rstrip('0') )

#-------------------------------------------------------------------------
# trailing_ones utility function
#-------------------------------------------------------------------------
# Takes a Bits object and hackily counts the trailing ones.
def trailing_ones( bits ):
  bit_str = bin( bits.uint() )
  return len( bit_str ) - len( bit_str.rstrip('1') )
