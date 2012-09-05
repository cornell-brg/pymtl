#=========================================================================
# Lab 1 - Iterative Variable Latency Integer Multiplier Unit
#=========================================================================

from pymtl import *
import pmlib

# Define datapath and control unit models here

class IntMulIterVarLat( Model ):

  def __init__( s ):

    #---------------------------------------------------------------------
    # Declare ports and wires
    #---------------------------------------------------------------------

    s.in_msg  = InPort  (64)
    s.in_val  = InPort  (1 )
    s.in_rdy  = OutPort (1 )

    s.out_msg = OutPort (32)
    s.out_val = OutPort (1 )
    s.out_rdy = InPort  (1 )

    # Instantiate datapath and control models and connect here and then
    # connect them together. As a place holder, for now we simply pass
    # input operand A through to the output, which obviously is not
    # correct.

    connect( s.in_msg[0:32], s.out_msg )
    connect( s.in_val,       s.out_val )
    connect( s.in_rdy,       s.out_rdy )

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

    # If you would like poke into your design and add extra line trace
    # debugging information to the line_trace_str string. Ensure that the
    # line trace string always has the same fixed width every cycle to
    # create well-structured line traces

    line_trace_str = "?"

    return "{} ({}) {}" \
        .format( in_str, line_trace_str, out_str )

