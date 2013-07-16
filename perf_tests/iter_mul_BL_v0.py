from pymtl        import *
from pmlib.valrdy import InValRdyBundle, OutValRdyBundle

class IterMul( Model ):

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( self ):

    self.in_     = InValRdyBundle ( 64 )
    self.out     = OutValRdyBundle( 32 )

    # Buffer to hold message

    self.buf_a    = 0
    self.buf_b    = 0
    self.buf_full = False

    # Connect ready signal to input to ensure pipeline behavior

    connect( self.in_.rdy, self.out.rdy )

  #-----------------------------------------------------------------------
  # Tick
  #-----------------------------------------------------------------------

  @tick
  def logic( self ):

    # At the end of the cycle, we AND together the val/rdy bits to
    # determine if the input/output message transactions occured.

    in_go  = self.in_.val.value and self.in_.rdy.value
    out_go = self.out.val.value and self.out.rdy.value

    # If the output transaction occured, then clear the buffer full bit.
    # Note that we do this _first_ before we process the input
    # transaction so we can essentially pipeline this control logic.

    if out_go:
      self.buf_full = False

    # If the input transaction occured, then write the input message into
    # our internal buffer and update the buffer full bit

    if in_go:
      self.buf_a    = self.in_.msg[32:64].value.int
      self.buf_b    = self.in_.msg[ 0:32].value.int
      self.buf_full = True

    # The output message is always the multiplication of the operands
    # stored in the buffer

    self.out.msg.next = Bits( 32, self.buf_a * self.buf_b, trunc=True )

    # The output message if valid if the buffer is full

    self.out.val.next = self.buf_full

