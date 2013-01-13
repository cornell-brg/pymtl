#=========================================================================
# Ring
#=========================================================================

from   pymtl import *
import pmlib

from math import ceil, log

from pmlib.queues import NormalQueue
from pmlib.net_msgs import NetMsgParams
from Router import Router

class Ring (Model):

  @capture_args
  def __init__( s, num_routers, num_messages, payload_nbits, num_entries ):

#--- gen-harness : begin  cut ---------------------------------------------

    # Local Parameters

    s.num_routers = num_routers
    s.netmsg_params = NetMsgParams( num_routers, num_messages, payload_nbits )

    #---------------------------------------------------------------------
    # Interface Ports
    #---------------------------------------------------------------------

    s.in_msg  = [ InPort  ( s.netmsg_params.nbits ) for x in xrange( num_routers ) ]
    s.in_val  = [ InPort  ( 1 ) for x in xrange( num_routers ) ]
    s.in_rdy  = [ OutPort ( 1 ) for x in xrange( num_routers ) ]

    s.out_msg = [ OutPort ( s.netmsg_params.nbits ) for x in xrange(num_routers ) ]
    s.out_val = [ OutPort ( 1 ) for x in xrange( num_routers ) ]
    s.out_rdy = [ InPort  ( 1 ) for x in xrange( num_routers ) ]

    #---------------------------------------------------------------------
    # Static elaboration
    #---------------------------------------------------------------------

    # Instantiate Routers

    s.routers = [ Router( x, num_routers, num_messages,
                          payload_nbits, num_entries )
                  for x in xrange( num_routers ) ]

    # Instantiate Channel Queues

    s.east_channels = [ NormalQueue( num_entries, s.netmsg_params.nbits )
                        for x in xrange( num_routers ) ]

    s.west_channels = [ NormalQueue( num_entries, s.netmsg_params.nbits )
                        for x in xrange( num_routers ) ]

    # connect input/output terminals

    for i in xrange( num_routers ):

      connect( s.routers[i].in0_msg, s.in_msg[i] )
      connect( s.routers[i].in0_val, s.in_val[i] )
      connect( s.routers[i].in0_rdy, s.in_rdy[i] )

      connect( s.routers[i].out0_msg, s.out_msg[i] )
      connect( s.routers[i].out0_val, s.out_val[i] )
      connect( s.routers[i].out0_rdy, s.out_rdy[i] )

    # connect west side ports and channels

    connect( s.routers[0].in1_msg, s.east_channels[num_routers - 1].deq_bits )
    connect( s.routers[0].in1_val, s.east_channels[num_routers - 1].deq_val  )
    connect( s.routers[0].in1_rdy, s.east_channels[num_routers - 1].deq_rdy  )

    connect( s.routers[0].out1_msg, s.west_channels[num_routers - 1].enq_bits )
    connect( s.routers[0].out1_val, s.west_channels[num_routers - 1].enq_val  )
    connect( s.routers[0].out1_rdy, s.west_channels[num_routers - 1].enq_rdy  )

    for i in xrange( 1, num_routers ):

      connect( s.routers[i].in1_msg, s.east_channels[i-1].deq_bits )
      connect( s.routers[i].in1_val, s.east_channels[i-1].deq_val  )
      connect( s.routers[i].in1_rdy, s.east_channels[i-1].deq_rdy  )

      connect( s.routers[i].out1_msg, s.west_channels[i-1].enq_bits )
      connect( s.routers[i].out1_val, s.west_channels[i-1].enq_val  )
      connect( s.routers[i].out1_rdy, s.west_channels[i-1].enq_rdy  )

    # connect east side ports and channels

    for i in xrange( num_routers ):

      connect( s.routers[i].in2_msg, s.west_channels[i].deq_bits )
      connect( s.routers[i].in2_val, s.west_channels[i].deq_val  )
      connect( s.routers[i].in2_rdy, s.west_channels[i].deq_rdy  )

      connect( s.routers[i].out2_msg, s.east_channels[i].enq_bits )
      connect( s.routers[i].out2_val, s.east_channels[i].enq_val  )
      connect( s.routers[i].out2_rdy, s.east_channels[i].enq_rdy  )

#--- gen-harness : end cut ---------------------------------------------

  def line_trace( s ):

    in_str       = ""
    east_in_str  = ""
    west_in_str  = ""
    out_str      = ""
    east_out_str = ""
    west_out_str = ""

    for i in xrange( s.num_routers ):

      in_msg = "{:^1x}{:^1x}{:^2x}".format(
        s.routers[i].in0_msg.value[ s.netmsg_params.src_slice ].uint,
        s.routers[i].in0_msg.value[ s.netmsg_params.dest_slice ].uint,
        s.routers[i].in0_msg.value[ s.netmsg_params.seqnum_slice ].uint,
      )

      in_str += \
        pmlib.valrdy.valrdy_to_str( in_msg, s.routers[i].in0_val.value,
          s.routers[i].in0_rdy.value )

      east_in_msg  = "{:^1x}{:^1x}{:^2x}".format(
        s.routers[i].in1_msg.value[ s.netmsg_params.src_slice ].uint,
        s.routers[i].in1_msg.value[ s.netmsg_params.dest_slice ].uint,
        s.routers[i].in1_msg.value[ s.netmsg_params.seqnum_slice ].uint )
      east_in_str += \
        pmlib.valrdy.valrdy_to_str( east_in_msg, s.routers[i].in1_val.value,
          s.routers[i].in1_rdy.value )

      west_in_msg  = "{:^1x}{:^1x}{:^2x}".format(
        s.routers[i].in2_msg.value[ s.netmsg_params.src_slice ].uint,
        s.routers[i].in2_msg.value[ s.netmsg_params.dest_slice ].uint,
        s.routers[i].in2_msg.value[ s.netmsg_params.seqnum_slice ].uint )
      west_in_str += \
        pmlib.valrdy.valrdy_to_str( west_in_msg, s.routers[i].in2_val.value,
          s.routers[i].in2_rdy.value )

      east_out_msg  = "{:^1x}{:^1x}{:^2x}".format(
        s.routers[i].out2_msg.value[ s.netmsg_params.src_slice ].uint,
        s.routers[i].out2_msg.value[ s.netmsg_params.dest_slice ].uint,
        s.routers[i].out2_msg.value[ s.netmsg_params.seqnum_slice ].uint )
      east_out_str += \
        pmlib.valrdy.valrdy_to_str( east_out_msg, s.routers[i].out2_val.value,
          s.routers[i].out2_rdy.value )

      west_out_msg  = "{:^1x}{:^1x}{:^2x}".format(
        s.routers[i].out1_msg.value[ s.netmsg_params.src_slice ].uint,
        s.routers[i].out1_msg.value[ s.netmsg_params.dest_slice ].uint,
        s.routers[i].out1_msg.value[ s.netmsg_params.seqnum_slice ].uint )
      west_out_str += \
        pmlib.valrdy.valrdy_to_str( west_out_msg, s.routers[i].out1_val.value,
          s.routers[i].out1_rdy.value )

      out_msg  = "{:^1x}{:^1x}{:^2x}".format(
        s.routers[i].out0_msg.value[ s.netmsg_params.src_slice ].uint,
        s.routers[i].out0_msg.value[ s.netmsg_params.dest_slice ].uint,
        s.routers[i].out0_msg.value[ s.netmsg_params.seqnum_slice ].uint )
      out_str += \
        pmlib.valrdy.valrdy_to_str( out_msg, s.routers[i].out0_val.value,
          s.routers[i].out0_rdy.value )

    ringtrace_str = "|{}||{}|{}|{}|".format( in_str,
      east_out_str, west_out_str, out_str )

    return ringtrace_str
