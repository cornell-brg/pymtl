#=========================================================================
# IntDiv behavorial-level model
#=========================================================================

# Python division when the result is expected to be negative, rounds it
# towards negative infinity as opposed to positive infinity. We use the
# division operator and cast it to an integer to get the right behavior.

from   __future__ import division

from   pymtl      import *
import pmlib
from   muldiv_msg import BitStructIndex

class IntDivIterCL (Model):

  # Constants

  idx= BitStructIndex()
  latency= 34

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( self ):

    msgIdx= BitStructIndex()
    self.in_msg  = InPort  ( self.idx.length )
    self.in_val  = InPort  ( 1  )
    self.in_rdy  = OutPort ( 1  )

    self.out_msg = OutPort ( 32 )
    self.out_val = OutPort ( 1  )
    self.out_rdy = InPort  ( 1  )

    # Buffer to hold message

    self.in_op    = 0
    self.buf_a    = 0
    self.buf_b    = 0
    self.buf_full = False
    self.counter  = 0

    # Connect ready signal to input to ensure pipeline behavior


  #-----------------------------------------------------------------------
  # Tick
  #-----------------------------------------------------------------------

  @posedge_clk
  def tick( self ):

    # At the end of the cycle, we AND together the val/rdy bits to
    # determine if the input/output message transactions occured.

    in_go  = self.in_val.value  and self.in_rdy.value
    out_go = self.out_val.value and self.out_rdy.value

    # If the output transaction occured, then clear the buffer full bit.
    # Note that we do this _first_ before we process the input
    # transaction so we can essentially pipeline this control logic.

    if out_go:
      self.buf_full = False

    # If the input transaction occured, then write the input message into
    # our internal buffer and update the buffer full bit

    if in_go:
      self.in_op    = self.in_msg.value[self.idx.muldiv_op].uint

      if   self.in_op == self.idx.DIV_OP or self.in_op == self.idx.REM_OP:
        self.buf_a    = self.in_msg.value[self.idx.arg_A].int
        self.buf_b    = self.in_msg.value[self.idx.arg_B].int
      elif self.in_op == self.idx.DIVU_OP or self.in_op == self.idx.REMU_OP:
        self.buf_a    = self.in_msg.value[self.idx.arg_A].uint
        self.buf_b    = self.in_msg.value[self.idx.arg_B].uint

      self.buf_full = True
      self.counter  = self.latency

    # The output message is always the division of the operands
    # stored in the buffer

    if ( self.buf_b != 0 ):
      if ( self.in_op == self.idx.DIV_OP or self.in_op == self.idx.DIVU_OP ):
        if (   ( self.buf_a < 0 and self.buf_b < 0 )
            or ( self.buf_a > 0 and self.buf_b > 0 ) ):
          result= int(self.buf_a / self.buf_b)
          self.out_msg.next = Bits( 32, result, trunc=True )
        else:
          result= int(- ( abs( self.buf_a ) / abs( self.buf_b )))
          self.out_msg.next = Bits( 32,  result, trunc=True)
      else:
        if (   ( self.buf_a < 0 and self.buf_b < 0 )
            or ( self.buf_a > 0 and self.buf_b > 0 ) ):
          self.out_msg.next = Bits( 32, self.buf_a % self.buf_b, trunc=True )
        elif( self.buf_a < 0 and self.buf_b > 0 ):
          result = - ( abs( self.buf_a ) % abs( self.buf_b ) )
          self.out_msg.next = Bits( 32, result, trunc=True )
        else:
          result = ( abs( self.buf_a ) % abs( self.buf_b ) )
          self.out_msg.next = Bits( 32, result, trunc=True )
    else:
      self.out_msg.next = 0

    # The output message is valid if the buffer is full
    self.out_val.next = self.buf_full and (self.counter == 0)
    self.in_rdy.next=  (self.counter == 0)

    if (self.counter != 0):
      self.counter= self.counter - 1

  #-----------------------------------------------------------------------
  # Line tracing
  #-----------------------------------------------------------------------

  def line_trace( self ):

    in_str = \
      pmlib.valrdy.valrdy_to_str( self.in_msg.value,
        self.in_val.value, self.in_rdy.value )

    out_str = \
      pmlib.valrdy.valrdy_to_str( self.out_msg.value,
        self.out_val.value, self.out_rdy.value )

    return "{} ({} {}) {}" \
        .format( in_str, Bits(32,self.buf_a,trunc=True),
                 Bits(32,self.buf_b,trunc=True), out_str )

