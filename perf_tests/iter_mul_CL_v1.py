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
        s.signed      = s.in0[31] ^ s.in1[31]

        # Unsign negative inputs

        if s.in0[31]: s.buf_a = zext( ~s.in0 + 1, 64 )
        else:         s.buf_a = zext(  s.in0    , 64 )

        if s.in1[31]: s.buf_b = ~s.in1 + 1
        else:         s.buf_b =  s.in1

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
        s.out_msg.next =  s.result[0:32]
      else:
        s.out_msg.next = ~s.result[0:32] + 1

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
# reverse_priority_encoder utility function
#-------------------------------------------------------------------------
# Takes a Bits object and returns the position of the lowest set bit.
def reverse_priority_encoder( bits ):
  uint = bits.uint()
  lsb  = (uint & -uint).bit_length() - 1

  # If uint == 0, then lsb == -1, just return 0 in this case
  return lsb if lsb >= 0 else 0

