#=========================================================================
# IntMul behavioral-level Test Suite
#=========================================================================

from new_pymtl import *
from new_pmlib import TestSource, TestSink

from muldiv_msg import BitStructIndex
from muldiv_msg import createMulDivMessage
from IntMulBL   import IntMulBL

import random

from new_pymtl.translation_tools.verilator_sim import get_verilated

# Fix the random seed so results are reproducible
random.seed(0xdeadbeef)

idx= BitStructIndex()

# Helper function to create 32b Bits objects

def B( num ):
  return Bits( 32, num )

# Accumulate all test messages for use when doing random delay testing

test_msgs_all = []

#-------------------------------------------------------------------------
# TestHarness
#-------------------------------------------------------------------------

class TestHarness( Model ):

  def __init__( s, ModelType, test_verilog, src_msgs, sink_msgs,
                src_delay, sink_delay ):

    s.src  = TestSource ( idx.length, src_msgs,  src_delay  )
    s.imul = ModelType  ()
    s.sink = TestSink   ( 32, sink_msgs, sink_delay )

    if test_verilog:
      s.imul = get_verilated( s.imul )

  def elaborate_logic( s ):

    s.connect( s.src.out,  s.imul.in_ )
    s.connect( s.imul.out, s.sink.in_ )

    #connect_chain([ s.src, s.imul, s.sink ]) # TODO?

  def done( s ):
    return s.src.done and s.sink.done

  def line_trace( s ):
    return s.src.line_trace()  + " > " + \
           s.imul.line_trace() + " > " + \
           s.sink.line_trace()

#-------------------------------------------------------------------------
# Run test
#-------------------------------------------------------------------------

def run_imul_test( dump_vcd, vcd_file_name,
                   ModelType, src_delay, sink_delay, test_msgs,
                   test_verilog=False ):

  src_msgs  = test_msgs[::2]
  sink_msgs = test_msgs[1::2]

  # Instantiate and elaborate the model

  model = TestHarness( ModelType, test_verilog,
                       src_msgs,  sink_msgs,
                       src_delay, sink_delay )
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
# IntMulBL unit test for small positive * positive
#-------------------------------------------------------------------------

mul_test_msgs_small_pp = [
  createMulDivMessage( idx.MUL_OP,  2,  3 ), B(  6 ),
  createMulDivMessage( idx.MUL_OP,  4,  5 ), B( 20 ),
  createMulDivMessage( idx.MUL_OP,  3,  4 ), B( 12 ),
  createMulDivMessage( idx.MUL_OP, 10, 13 ), B( 130),
  createMulDivMessage( idx.MUL_OP,  8,  7 ), B( 56 ),
]

test_msgs_all.extend( mul_test_msgs_small_pp )

def test_small_pp( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_small_pp.vcd",
                 IntMulBL, 0, 0, mul_test_msgs_small_pp )

#-------------------------------------------------------------------------
# IntMulBL unit test for small negative * positive
#-------------------------------------------------------------------------

mul_test_msgs_small_np = [
  createMulDivMessage( idx.MUL_OP,  -2,  3 ), B(  -6 ),
  createMulDivMessage( idx.MUL_OP,  -4,  5 ), B( -20 ),
  createMulDivMessage( idx.MUL_OP,  -3,  2 ), B(  -6 ),
  createMulDivMessage( idx.MUL_OP, -10, 13 ), B( -130),
  createMulDivMessage( idx.MUL_OP,  -8,  7 ), B( -56 ),
]

test_msgs_all.extend( mul_test_msgs_small_np )

def test_small_np( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_small_np.vcd",
                 IntMulBL, 0, 0, mul_test_msgs_small_np )

#-------------------------------------------------------------------------
# IntMulBL unit test for small positive * negative
#-------------------------------------------------------------------------

mul_test_msgs_small_pn = [
  createMulDivMessage( idx.MUL_OP,  3,  -2 ), B(  -6 ),
  createMulDivMessage( idx.MUL_OP,  5,  -4 ), B( -20 ),
  createMulDivMessage( idx.MUL_OP,  2,  -3 ), B(  -6 ),
  createMulDivMessage( idx.MUL_OP, 13, -10 ), B( -130),
  createMulDivMessage( idx.MUL_OP,  7,  -8 ), B( -56 ),
]

test_msgs_all.extend( mul_test_msgs_small_pn )

def test_small_pn( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_small_pn.vcd",
                 IntMulBL, 0, 0, mul_test_msgs_small_pn )

#-------------------------------------------------------------------------
# IntMulBL unit test for small negative * negative
#-------------------------------------------------------------------------

mul_test_msgs_small_nn = [
  createMulDivMessage( idx.MUL_OP,  -3,  -2 ), B(  6 ),
  createMulDivMessage( idx.MUL_OP,  -5,  -4 ), B( 20 ),
  createMulDivMessage( idx.MUL_OP,  -2,  -3 ), B(  6 ),
  createMulDivMessage( idx.MUL_OP, -13, -10 ), B( 130),
  createMulDivMessage( idx.MUL_OP,  -7,  -8 ), B( 56 ),
]

test_msgs_all.extend( mul_test_msgs_small_nn )

def test_small_nn( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_small_nn.vcd",
                 IntMulBL, 0, 0, mul_test_msgs_small_nn )

#-------------------------------------------------------------------------
# IntMulBL unit test for large positive * positive
#-------------------------------------------------------------------------

mul_test_msgs_large_pp = [
  createMulDivMessage( idx.MUL_OP,  0x0bcd0000,  0x0000abcd ), B(  0x62290000 ),
  createMulDivMessage( idx.MUL_OP,  0x0fff0000,  0x0000ffff ), B(  0xf0010000 ),
  createMulDivMessage( idx.MUL_OP,  0x0fff0000,  0x0fff0000 ), B(  0x00000000 ),
  createMulDivMessage( idx.MUL_OP,  0x04e5f14d,  0x7839d4fc ), B(  0x10524bcc ),
]

test_msgs_all.extend( mul_test_msgs_large_pp )

def test_large_pp( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_large_pp.vcd",
                 IntMulBL, 0, 0, mul_test_msgs_large_pp )

#-------------------------------------------------------------------------
# IntMulBL unit test for large negative * negative
#-------------------------------------------------------------------------

mul_test_msgs_large_nn = [
  createMulDivMessage( idx.MUL_OP,  0x80000001,  0x80000001 ), B(  0x00000001 ),
  createMulDivMessage( idx.MUL_OP,  0x8000abcd,  0x8000ef00 ), B(  0x20646300 ),
  createMulDivMessage( idx.MUL_OP,  0x80340580,  0x8aadefc0 ), B(  0x6fa6a000 ),
]

test_msgs_all.extend( mul_test_msgs_large_nn )

def test_large_nn( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_large_nn.vcd",
                 IntMulBL, 0, 0, mul_test_msgs_large_nn )

#-------------------------------------------------------------------------
# IntMulBL unit test with delay = 10 x 5
#-------------------------------------------------------------------------

def test_delay5x10( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_delay5x10.vcd",
                 IntMulBL, 5, 10, test_msgs_all )

#-------------------------------------------------------------------------
# IntMulBL unit test with delay = 10 x 5
#-------------------------------------------------------------------------

def test_delay10x5( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_delay10x5.vcd",
                 IntMulBL, 10, 5, test_msgs_all )

#-------------------------------------------------------------------------
# IntMulBL random testing
#-------------------------------------------------------------------------

# Create random inputs with reference outputs. Notice how we have to skew
# the reference outputs by two cycles since we are testing a cycle-level
# model with a two-cycle latency.

mul_test_msgs_random = []

for i in xrange(50):

  # Create two random numbers

  a = random.randint(0,2**32-1)
  b = random.randint(0,2**32-1)

  result = Bits( 32, a * b, trunc=True )

  # Add this to our test messages

  mul_test_msgs_random.append( createMulDivMessage( idx.MUL_OP, a, b ) )
  mul_test_msgs_random.append( result )

def test_random( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_random.vcd",
                 IntMulBL, 0, 0, mul_test_msgs_random )

def test_random_delay5x10( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_random_delay5x10.vcd",
                 IntMulBL, 5, 10, mul_test_msgs_random )

