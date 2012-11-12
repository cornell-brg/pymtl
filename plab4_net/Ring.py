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

  def __init__( s, num_routers, num_messages, payload_nbits, num_entries ):

#--- gen-harness : begin  cut ---------------------------------------------

    # Local Parameters

    netmsg_params = NetMsgParams( num_routers, num_messages, payload_nbits )

    #---------------------------------------------------------------------
    # Interface Ports
    #---------------------------------------------------------------------

    s.in_msg  = [ InPort  ( netmsg_params.nbits ) for x in xrange( num_routers ) ]
    s.in_val  = [ InPort  ( 1 ) for x in xrange( num_routers ) ]
    s.in_rdy  = [ OutPort ( 1 ) for x in xrange( num_routers ) ]

    s.out_msg = [ OutPort ( netmsg_params.nbits ) for x in xrange(num_routers ) ]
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

    s.east_channels = [ NormalQueue( num_entries, netmsg_params.nbits )
                        for x in xrange( num_routers ) ]

    s.west_channels = [ NormalQueue( num_entries, netmsg_params.nbits )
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
