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

    s.buf_a    = 0
    s.buf_b    = 0
    s.buf_full = False

    # Connect ready signal to input to ensure pipeline behavior

    s.connect( s.in_.rdy, s.out.rdy )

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
        s.buf_a    = s.in_.msg[32:64].int()
        s.buf_b    = s.in_.msg[ 0:32].int()
        s.buf_full = True

      # The output message is always the multiplication of the operands
      # stored in the buffer

      s.out.msg.next = Bits( 32, s.buf_a * s.buf_b, trunc=True )

      # The output message if valid if the buffer is full

      s.out.val.next = s.buf_full

  #-----------------------------------------------------------------------
  # Line Trace
  #-----------------------------------------------------------------------

  def line_trace( s ):

    #in_msg  = "{} {}".format( s.in0, s.in1 )
    #in_str  = valrdy_to_str( in_msg,    s.in_val,  s.in_rdy )
    #out_str = valrdy_to_str( s.out_msg, s.out_val, s.out_rdy )
    in_str   = s.in_.line_trace()
    out_str  = s.out.line_trace()

    line_trace_str = "{}".format( 'B' if s.buf_full else ' ' )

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
