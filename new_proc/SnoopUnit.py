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

from new_pymtl import *

from new_pmlib.ValRdyBundle import InValRdyBundle, OutValRdyBundle
import new_pmlib

# State Constants

SNOOP = 0
WAIT  = 1

#-------------------------------------------------------------------------
# Drop Unit
#-------------------------------------------------------------------------

class SnoopUnit (Model):

  def __init__( s, nbits ):

    s.drop    = InPort  ( 1 )

    s.in_     = InValRdyBundle( nbits )

    s.out     = OutValRdyBundle( nbits )

  def elaborate_logic( s ):

    # connect in_msg and out_msg

    #TODO - test
    #s.connect( s.in_.msg, s.out.msg )

    # snoop state

    s.snoop_state = new_pmlib.regs.RegRst( 1, reset_value = 0 )

    @s.combinational
    def transitions():

      in_go = s.in_.rdy.value and s.in_.val.value

      if s.snoop_state.out.value == SNOOP:

        if (    ( not s.drop.value and not in_go )
             or ( not s.drop.value and     in_go )
             or (     s.drop.value and     in_go ) ):
          s.snoop_state.in_.value = SNOOP
        elif    (     s.drop.value and not in_go ):
          s.snoop_state.in_.value = WAIT

      if s.snoop_state.out.value == WAIT:

        if in_go:
          s.snoop_state.in_.value = SNOOP
        else:
          s.snoop_state.in_.value = WAIT

    @s.combinational
    def outputs():

      s.out.msg.value = s.in_.msg[0:32].value

      if   s.snoop_state.out.value == SNOOP:

        s.out.val.value = s.in_.val.value and not s.drop.value
        s.in_.rdy.value  = s.out.rdy.value

      elif s.snoop_state.out.value == WAIT:

        s.out.val.value = 0
        s.in_.rdy.value  = 1
