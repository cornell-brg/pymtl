#=========================================================================
# Snoop Unit
#=========================================================================
# Snoop Unit snoops a transaction between any two models connected by using
# the val-rdy handshake protocol. It receives a drop signal as an input and
# if the drop signal is high, it will drop the next message it sees.
#
# Inputs
# ------
#
# drop   : drop signal
# in_msg : input msg
# in_val : input val signal
# in_rdy : input rdy signal
#
# Outputs
# -------
#
# out_msg : output msg
# out_val : output val signal
# out_rdy : output rdy signal

from pymtl import *
import pmlib

# State Constants

SNOOP = 0
WAIT  = 1

#-------------------------------------------------------------------------
# Drop Unit
#-------------------------------------------------------------------------

class SnoopUnit (Model):

  def __init__( self, nbits ):

    self.drop    = InPort  ( 1 )

    self.in_val  = InPort  ( 1 )
    self.in_rdy  = OutPort ( 1 )
    self.in_msg  = InPort  ( nbits )

    self.out_val = OutPort ( 1 )
    self.out_rdy = InPort  ( 1 )
    self.out_msg = OutPort ( nbits )

    # connect in_msg and out_msg

    connect( self.in_msg, self.out_msg )

    # snoop state

    self.snoop_state = pmlib.regs.RegRst( 1, reset_value = 0 )

  @combinational
  def transitions( self ):

    in_go = self.in_rdy.value and self.in_val.value

    if self.snoop_state.out.value == SNOOP:

      if (    ( not self.drop.value and not in_go )
           or ( not self.drop.value and     in_go )
           or (     self.drop.value and     in_go ) ):
        self.snoop_state.in_.value = SNOOP
      elif    (     self.drop.value and not in_go ):
        self.snoop_state.in_.value = WAIT

    if self.snoop_state.out.value == WAIT:

      if in_go:
        self.snoop_state.in_.value = SNOOP
      else:
        self.snoop_state.in_.value = WAIT

  @combinational
  def outputs( self ):

    if   self.snoop_state.out.value == SNOOP:

      self.out_val.value = self.in_val.value and not self.drop.value
      self.in_rdy.value  = self.out_rdy.value

    elif self.snoop_state.out.value == WAIT:

      self.out_val.value = 0
      self.in_rdy.value  = 1
