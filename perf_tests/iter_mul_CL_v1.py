from new_pymtl import *
from new_pmlib import InValRdyBundle, OutValRdyBundle

class IterMul( Model ):

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( s ):

    s.in_     = InValRdyBundle ( 64 )
    s.out     = OutValRdyBundle( 32 )

  #-----------------------------------------------------------------------
  # Elaborate Logic
  #-----------------------------------------------------------------------

  def elaborate_logic( s ):
    # Buffer to hold message

    s.buf_a     = Bits( 64, 0 )
    s.buf_b     = Bits( 32, 0 )
    s.buf_full  = False

    s.result    = Bits( 64, 0 )
    s.signed    = 0

    #-----------------------------------------------------------------------
    # Tick
    #-----------------------------------------------------------------------

    @s.tick
    def logic():

      # At the end of the cycle, we AND together the val/rdy bits to
      # determine if the input/output message transactions occured.

      in_go  = s.in_.val and s.in_.rdy
      out_go = s.out.val and s.out.rdy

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
        s.signed      = s.in_.msg[63] ^ s.in_.msg[31]

        # Unsign negative inputs

        if s.in_.msg[63]: s.buf_a = zext( ~s.in_.msg[32:64] + 1, 64 )
        else:             s.buf_a = zext(  s.in_.msg[32:64]    , 64 )

        if s.in_.msg[31]: s.buf_b = ~s.in_.msg[ 0:32] + 1
        else:             s.buf_b =  s.in_.msg[ 0:32]

      # Else condition unnecessary, but forces a stall cycle in order to
      # make the CL ncycles match the RTL ncycles!

      else:

        # Determine shift amount based on trailing 0s in buf_b

        shamt = reverse_priority_encoder( s.buf_b >> 1 ) + 1

        # Calculate result for this iteration if LSB of b is set

        if s.buf_b[0]:
          s.result = s.result + s.buf_a

        # Update a and b buffers, test for termination

        s.buf_a     = s.buf_a << shamt
        s.buf_b     = s.buf_b >> shamt
        s.b_is_zero = ( s.buf_b == 0 )

      # If either of the inputs were signed, make sure the output is
      # signed too

      if not s.signed:
        s.out.msg.next =  s.result[0:32]
      else:
        s.out.msg.next = ~s.result[0:32] + 1

      # The output message if valid if the buffer is full

      s.out.val.next = s.buf_full and s.b_is_zero
      s.in_.rdy.next = not s.buf_full

  def line_trace( s ):

    #in_msg  = "{} {}".format( s.in0, s.in1 )
    #in_str  = valrdy_to_str( in_msg,    s.in_val,  s.in_rdy  )
    #out_str = valrdy_to_str( s.out_msg, s.out_val, s.out_rdy )
    in_str  = s.in_.line_trace()
    out_str = s.out.line_trace()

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
# reverse_priority_encoder utility function
#-------------------------------------------------------------------------
# Takes a Bits object and returns the position of the lowest set bit.
def reverse_priority_encoder( bits ):
  uint = bits.uint()
  lsb  = (uint & -uint).bit_length() - 1

  # If uint == 0, then lsb == -1, just return 0 in this case
  return lsb if lsb >= 0 else 0

