#=========================================================================
# IntMul behavioral-level Test Suite
#=========================================================================

from pymtl import *
import pmlib
import random

from IntMulBL import IntMulBL

# Fix the random seed so results are reproducible
random.seed(0xdeadbeef)

# Helper function to create 32b Bits objects

def B( num ):
  return Bits( 32, num )

# Accumulate all test messages for use when doing random delay testing

test_msgs_all = []

#-------------------------------------------------------------------------
# TestHarness
#-------------------------------------------------------------------------

class TestHarness (Model):

  def __init__( self, ModelType, src_msgs, sink_msgs,
                src_delay, sink_delay ):

    # Instantiate models

    self.src  = pmlib.TestSource ( 64, src_msgs,  src_delay  )
    self.imul = ModelType        ()
    self.sink = pmlib.TestSink   ( 32, sink_msgs, sink_delay )

    # Connect chain

    connect_chain([ self.src, self.imul, self.sink ])

  def done( self ):
    return self.src.done.value and self.sink.done.value

  def line_trace( self ):
    return self.src.line_trace()  + " > " + \
           self.imul.line_trace() + " > " + \
           self.sink.line_trace()

#-------------------------------------------------------------------------
# Run test
#-------------------------------------------------------------------------

def run_imul_test( dump_vcd, vcd_file_name,
                   ModelType, src_delay, sink_delay, test_msgs ):

  src_msgs  = test_msgs[::2]
  sink_msgs = test_msgs[1::2]

  # Instantiate and elaborate the model

  model = TestHarness( ModelType, src_msgs, sink_msgs,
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

test_msgs_small_pp = [
  concat([ B(  2 ), B(  3 ) ]), B(   6 ),
  concat([ B(  4 ), B(  5 ) ]), B(  20 ),
  concat([ B(  3 ), B(  2 ) ]), B(   6 ),
  concat([ B( 10 ), B( 13 ) ]), B( 130 ),
  concat([ B(  8 ), B(  7 ) ]), B(  56 ),
]

test_msgs_all.extend( test_msgs_small_pp )

def test_small_pp( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_small_pp.vcd",
                 IntMulBL, 0, 0, test_msgs_small_pp )

#-------------------------------------------------------------------------
# IntMulBL unit test for small negative * positive
#-------------------------------------------------------------------------

test_msgs_small_np = [
  concat([ B(  -2 ), B(  3) ]), B(   -6 ),
  concat([ B(  -4 ), B(  5) ]), B(  -20 ),
  concat([ B(  -3 ), B(  2) ]), B(   -6 ),
  concat([ B( -10 ), B( 13) ]), B( -130 ),
  concat([ B(  -8 ), B(  7) ]), B(  -56 ),
]

test_msgs_all.extend( test_msgs_small_np )

def test_small_np( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_small_np.vcd",
                 IntMulBL, 0, 0, test_msgs_small_np )

#-------------------------------------------------------------------------
# IntMulBL unit test for small positive * negative
#-------------------------------------------------------------------------

test_msgs_small_pn = [
  concat([ B(  3 ), B(  -2 ) ]), B(   -6 ),
  concat([ B(  5 ), B(  -4 ) ]), B(  -20 ),
  concat([ B(  2 ), B(  -3 ) ]), B(   -6 ),
  concat([ B( 13 ), B( -10 ) ]), B( -130 ),
  concat([ B(  7 ), B(  -8 ) ]), B(  -56 ),
]

test_msgs_all.extend( test_msgs_small_pn )

def test_small_pn( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_small_pn.vcd",
                 IntMulBL, 0, 0, test_msgs_small_pn )

#-------------------------------------------------------------------------
# IntMulBL unit test for small negative * negative
#-------------------------------------------------------------------------

test_msgs_small_nn = [
  concat([ B(  -3 ), B(  -2 ) ]), B(    6 ),
  concat([ B(  -5 ), B(  -4 ) ]), B(   20 ),
  concat([ B(  -2 ), B(  -3 ) ]), B(    6 ),
  concat([ B( -13 ), B( -10 ) ]), B(  130 ),
  concat([ B(  -7 ), B(  -8 ) ]), B(   56 ),
]

test_msgs_all.extend( test_msgs_small_nn )

def test_small_nn( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_small_nn.vcd",
                 IntMulBL, 0, 0, test_msgs_small_nn )

#-------------------------------------------------------------------------
# IntMulBL unit test for large positive * positive
#-------------------------------------------------------------------------

test_msgs_large_pp = [
  concat([ B( 0x0bcd0000 ), B( 0x0000abcd ) ]), B( 0x62290000 ),
  concat([ B( 0x0fff0000 ), B( 0x0000ffff ) ]), B( 0xf0010000 ),
  concat([ B( 0x0fff0000 ), B( 0x0fff0000 ) ]), B( 0x00000000 ),
  concat([ B( 0x04e5f14d ), B( 0x7839d4fc ) ]), B( 0x10524bcc ),
]

test_msgs_all.extend( test_msgs_large_pp )

def test_large_pp( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_large_pp.vcd",
                 IntMulBL, 0, 0, test_msgs_large_pp )

#-------------------------------------------------------------------------
# IntMulBL unit test for large negative * negative
#-------------------------------------------------------------------------

test_msgs_large_nn = [
  concat([ B( 0x80000001 ), B( 0x80000001 ) ]), B( 0x00000001 ),
  concat([ B( 0x8000abcd ), B( 0x8000ef00 ) ]), B( 0x20646300 ),
  concat([ B( 0x80340580 ), B( 0x8aadefc0 ) ]), B( 0x6fa6a000 ),
]

test_msgs_all.extend( test_msgs_large_nn )

def test_large_nn( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_large_nn.vcd",
                 IntMulBL, 0, 0, test_msgs_large_nn )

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

test_msgs_random = []

for i in xrange(50):

  # Create two random numbers

  a = Bits( 32, random.randint(0,2**32-1) )
  b = Bits( 32, random.randint(0,2**32-1) )

  result = Bits( 32, a.int * b.int, trunc=True )

  # Add this to our test messages

  test_msgs_random.append( concat([ a, b ]) )
  test_msgs_random.append( result )

def test_random( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_random.vcd",
                 IntMulBL, 0, 0, test_msgs_random )

def test_random_delay5x10( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_random_delay5x10.vcd",
                 IntMulBL, 5, 10, test_msgs_random )

