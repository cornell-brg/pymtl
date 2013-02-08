#=========================================================================
# Router Unit Tests
#=========================================================================

from   pymtl import *
import pmlib

import pmlib.valrdy     as valrdy
import pmlib.net_msgs   as net_msgs

from Router import Router

from pmlib.TestSource  import TestSource
from pmlib.TestNetSink import TestNetSink

from pymtl.verilator_sim import get_verilated

#-------------------------------------------------------------------------
# TestHarness
#-------------------------------------------------------------------------

class TestHarness (Model):

  def __init__( s, src_msgs, sink_msgs, src_delay, sink_delay,
                router_id, num_routers, num_messages, payload_nbits, num_entries ):

    # Instantiate Models

    s.src    = [ TestSource  ( netmsg_params.nbits, src_msgs[x], src_delay   )
                 for x in xrange( 3 ) ]
    s.router = get_verilated( Router ( router_id, num_routers, num_messages,
                              payload_nbits, num_entries ) )
    #s.router = Router ( router_id, num_routers, num_messages,
    #                    payload_nbits, num_entries )
    s.sink   = [ TestNetSink ( netmsg_params.nbits, sink_msgs[x], sink_delay )
                 for x in xrange( 3 ) ]

    # connect

    connect( s.src[0].out_msg,  s.router.in0_msg )
    connect( s.src[0].out_val,  s.router.in0_val )
    connect( s.src[0].out_rdy,  s.router.in0_rdy )
    connect( s.src[1].out_msg,  s.router.in1_msg )
    connect( s.src[1].out_val,  s.router.in1_val )
    connect( s.src[1].out_rdy,  s.router.in1_rdy )
    connect( s.src[2].out_msg,  s.router.in2_msg )
    connect( s.src[2].out_val,  s.router.in2_val )
    connect( s.src[2].out_rdy,  s.router.in2_rdy )

    connect( s.router.out0_msg, s.sink[0].in_msg )
    connect( s.router.out0_val, s.sink[0].in_val )
    connect( s.router.out0_rdy, s.sink[0].in_rdy )
    connect( s.router.out1_msg, s.sink[1].in_msg )
    connect( s.router.out1_val, s.sink[1].in_val )
    connect( s.router.out1_rdy, s.sink[1].in_rdy )
    connect( s.router.out2_msg, s.sink[2].in_msg )
    connect( s.router.out2_val, s.sink[2].in_val )
    connect( s.router.out2_rdy, s.sink[2].in_rdy )

  def done( s ):
    done_flag = 1
    for i in xrange( 3 ):
      done_flag &= s.src[i].done.value.uint and s.sink[i].done.value.uint
    return done_flag

#-------------------------------------------------------------------------
# Run test
#-------------------------------------------------------------------------

def run_net_test( dump_vcd, vcd_file_name, src_delay, sink_delay,
                 test_msgs, router_id, num_routers, num_messages,
                 payload_nbits, num_entries ):

  # src/sink msgs

  src_msgs  = test_msgs[0]
  sink_msgs = test_msgs[1]

  # Instantiate and elaborate the model

  model = TestHarness( src_msgs, sink_msgs, src_delay, sink_delay,
                       router_id, num_routers, num_messages,
                       payload_nbits, num_entries )
  model.elaborate()

  # Create a simulator using the simulation tool

  sim = SimulationTool( model )
  if dump_vcd:
    sim.dump_vcd( vcd_file_name )

  # Run the simulation

  print ""

  sim.reset()
  while not model.done():
    sim.print_line_trace()
    sim.cycle()

  # Add a couple extra ticks so that the VCD dump is nicer

  sim.cycle()
  sim.cycle()
  sim.cycle()

#-------------------------------------------------------------------------
# Test Messages
#-------------------------------------------------------------------------

num_routers   = 8
num_messages  = 128
payload_nbits = 32

netmsg_params = net_msgs.NetMsgParams( num_routers, num_messages,
                                       payload_nbits )

def basic_msgs():

  src_msgs  = [ [] for x in xrange( 3 ) ]
  sink_msgs = [ [] for x in xrange( 3 ) ]

  # Syntax helpers

  mk_msg = netmsg_params.mk_msg

  def mk_net_msg( src_, sink, dest, src, seq_num, payload ):
    msg = mk_msg( dest, src, seq_num, payload )
    src_msgs[src_].append( msg )
    sink_msgs[sink].append( msg )

  # constants

  term = 0
  west = 1
  east = 2

  #           src_  sink  dest src seq_num, payload
  mk_net_msg( west, west, 0,   0,  0,       0xaaaaaaaa )
  mk_net_msg( east, term, 1,   2,  0,       0xbbbbbbbb )
  mk_net_msg( term, east, 2,   1,  0,       0xcccccccc )
  mk_net_msg( west, west, 0,   0,  1,       0xdddddddd )
  mk_net_msg( east, term, 1,   2,  1,       0xeeeeeeee )
  mk_net_msg( term, east, 2,   1,  1,       0xffffffff )
  mk_net_msg( west, east, 2,   0,  2,       0x00001111 )
  mk_net_msg( term, east, 2,   1,  2,       0x00002222 )
  mk_net_msg( east, east, 2,   2,  2,       0x00003333 )
  mk_net_msg( east, west, 0,   7,  3,       0x11110000 )
  mk_net_msg( term, west, 0,   1,  3,       0x22220000 )
  mk_net_msg( east, west, 0,   6,  3,       0x33330000 )

  return [ src_msgs, sink_msgs ]

#-------------------------------------------------------------------------
# Router basic unit test with delay = 0 x 0, id = 1
#-------------------------------------------------------------------------

def test_router_basic_delay0x0( dump_vcd ):
  run_net_test( dump_vcd, "RouterBasic_delay0x0.vcd", 0, 0,
                basic_msgs(), 1, num_routers, num_messages, payload_nbits, 2 )

#-------------------------------------------------------------------------
# Router basic unit test with delay = 5 x 0, id = 1
#-------------------------------------------------------------------------

def test_router_basic_delay5x0( dump_vcd ):
  run_net_test( dump_vcd, "RouterBasic_delay5x0.vcd", 5, 0,
                basic_msgs(), 1, num_routers, num_messages, payload_nbits, 2 )

#-------------------------------------------------------------------------
# Router basic unit test with delay = 0 x 5, id = 1
#-------------------------------------------------------------------------

def test_router_basic_delay0x5( dump_vcd ):
  run_net_test( dump_vcd, "RouterBasic_delay0x5.vcd", 0, 5,
                basic_msgs(), 1, num_routers, num_messages, payload_nbits, 2 )

#-------------------------------------------------------------------------
# Router basic unit test with delay = 3 x 8, id = 1
#-------------------------------------------------------------------------

def test_router_basic_delay3x8( dump_vcd ):
  run_net_test( dump_vcd, "RouterBasic_delay3x8.vcd", 3, 8,
                basic_msgs(), 1, num_routers, num_messages, payload_nbits, 2 )
