#=========================================================================
# IntMul behavorial-level model
#=========================================================================

from pymtl        import *
from pclib.ifaces import InValRdyBundle, OutValRdyBundle
from muldiv_msg   import BitStructIndex

class IntMulBL( Model ):

  idx= BitStructIndex()

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( s ):

    s.in_  = InValRdyBundle ( s.idx.length )
    s.out  = OutValRdyBundle( 32 )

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

    #---------------------------------------------------------------------
    # Tick
    #---------------------------------------------------------------------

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
        s.buf_a    = s.in_.msg[ s.idx.arg_A ].uint()
        s.buf_b    = s.in_.msg[ s.idx.arg_B ].uint()
        s.buf_full = True

      # The output message is always the multiplication of the operands
      # stored in the buffer

      s.out.msg.next = Bits( 32, s.buf_a * s.buf_b, trunc=True )

      # The output message if valid if the buffer is full

      s.out.val.next = s.buf_full

  #-----------------------------------------------------------------------
  # Line tracing
  #-----------------------------------------------------------------------

  def line_trace( s ):

    buf_a = Bits( 32, s.buf_a, trunc=True )
    buf_b = Bits( 32, s.buf_b, trunc=True )
    return "{} ({} {}) {}".format( s.in_, buf_a, buf_b , s.out )

