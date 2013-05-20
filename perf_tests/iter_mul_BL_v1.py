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

    s.buf_a    = 0
    s.buf_b    = 0
    s.buf_full = False

    # Connect ready signal to input to ensure pipeline behavior

    s.connect( s.in_rdy, s.out_rdy )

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
        s.buf_a    = s.in0.int()
        s.buf_b    = s.in1.int()
        s.buf_full = True

      # The output message is always the multiplication of the operands
      # stored in the buffer

      s.out_msg.next = Bits( 32, s.buf_a * s.buf_b, trunc=True )

      # The output message if valid if the buffer is full

      s.out_val.next = s.buf_full

  #-----------------------------------------------------------------------
  # Line Trace
  #-----------------------------------------------------------------------

  def line_trace( s ):

    in_msg  = "{} {}".format( s.in0, s.in1 )
    in_str  = valrdy_to_str( in_msg,    s.in_val,  s.in_rdy )
    out_str = valrdy_to_str( s.out_msg, s.out_val, s.out_rdy )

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
