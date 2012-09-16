#=========================================================================
# IntDiv behavioral-level Test Suite
#=========================================================================

from pymtl import *
import pmlib
import random
from muldiv_msg import BitStructIndex

from IntDivBL import IntDivBL

# Fix the random seed so results are reproducible
random.seed(0xdeadbeef)
idx= BitStructIndex()

# Helper function to create 32b Bits objects
def B( num ):
  return Bits( 32, num )

# Helper function to create 1b Bits objects
def Op( num ):
  return Bits( 2, num )
  
def BitsMessage(op, a, b):
  return concat([ Op(op), B(  a ), B(  b ) ])

# Accumulate all test messages for use when doing random delay testing

test_msgs_all = []

#-------------------------------------------------------------------------
# TestHarness
#-------------------------------------------------------------------------

class TestHarness (Model):

  def __init__( self, ModelType, src_msgs, sink_msgs,
                src_delay, sink_delay ):
    
    

    # Instantiate models

    self.src  = pmlib.TestSource ( idx.length, src_msgs,  src_delay  )
    self.idiv = ModelType        ()
    self.sink = pmlib.TestSink   ( 32, sink_msgs, sink_delay )

    # Connect chain

    connect_chain([ self.src, self.idiv, self.sink ])

  def done( self ):
    return self.src.done.value and self.sink.done.value

  def line_trace( self ):
    return self.src.line_trace()  + " > " + \
           self.idiv.line_trace() + " > " + \
           self.sink.line_trace()

#-------------------------------------------------------------------------
# Run test
#-------------------------------------------------------------------------

def run_idiv_test( dump_vcd, vcd_file_name,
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
# IntDivBL unit test for small positive * positive
#-------------------------------------------------------------------------

div_test_msgs_small_pp = [
  BitsMessage( idx.DIV_OP,   6,  3 ), B(  2 ),
  BitsMessage( idx.DIV_OP,  20,  5 ), B(  4 ),
  BitsMessage( idx.DIV_OP,   6,  2 ), B(  3 ),
  BitsMessage( idx.DIV_OP, 130, 10 ), B( 13 ),
  BitsMessage( idx.DIV_OP,  56,  7 ), B(  8 ),
  
]

test_msgs_all.extend( div_test_msgs_small_pp )

def test_small_pp( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntDivBL_test_small_pp.vcd",
                 IntDivBL, 0, 0, div_test_msgs_small_pp )

#-------------------------------------------------------------------------
# IntDivBL unit test for small negative * positive
#-------------------------------------------------------------------------

div_test_msgs_small_np = [
  BitsMessage( idx.DIV_OP,   -6,  3 ), B(  -2 ),
  BitsMessage( idx.DIV_OP,  -20,  5 ), B(  -4 ),
  BitsMessage( idx.DIV_OP,   -6,  2 ), B(  -3 ),
  BitsMessage( idx.DIV_OP, -130, 10 ), B( -13 ),
  BitsMessage( idx.DIV_OP,  -56,  7 ), B(  -8 ),
]

test_msgs_all.extend( div_test_msgs_small_np )

def test_small_np( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntDivBL_test_small_np.vcd",
                 IntDivBL, 0, 0, div_test_msgs_small_np )

#-------------------------------------------------------------------------
# IntDivBL unit test for small positive * negative
#-------------------------------------------------------------------------

div_test_msgs_small_pn = [
  BitsMessage( idx.DIV_OP,    6,  -2 ), B(  -3 ),
  BitsMessage( idx.DIV_OP,   20,  -4 ), B(  -5 ),
  BitsMessage( idx.DIV_OP,    6,  -3 ), B(  -2 ),
  BitsMessage( idx.DIV_OP,  130, -10 ), B( -13 ),
  BitsMessage( idx.DIV_OP,   56,  -8 ), B(  -7 ),
]

test_msgs_all.extend( div_test_msgs_small_pn )

def test_small_pn( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntDivBL_test_small_pn.vcd",
                 IntDivBL, 0, 0, div_test_msgs_small_pn )

#-------------------------------------------------------------------------
# IntDivBL unit test for small negative * negative
#-------------------------------------------------------------------------

div_test_msgs_small_nn = [
  BitsMessage( idx.DIV_OP,   -6,  -2 ), B(   3 ),
  BitsMessage( idx.DIV_OP,  -20,  -4 ), B(   5 ),
  BitsMessage( idx.DIV_OP,   -6,  -3 ), B(   2 ),
  BitsMessage( idx.DIV_OP, -130, -10 ), B(  13 ),
  BitsMessage( idx.DIV_OP,  -56,  -8 ), B(   7 ),
]

test_msgs_all.extend( div_test_msgs_small_nn )

def test_small_nn( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntDivBL_test_small_nn.vcd",
                 IntDivBL, 0, 0, div_test_msgs_small_nn )

#-------------------------------------------------------------------------
# IntDivBL unit test for large positive * positive
#-------------------------------------------------------------------------

div_test_msgs_large_pp = [
  BitsMessage( idx.DIV_OP,  0x00000001,  0x00000001 ), B( 0x00000001 ),
  BitsMessage( idx.DIV_OP,  0x00000001,  0x00000001 ), B( 0x00000001 ),
  BitsMessage( idx.DIV_OP,  0x00000001,  0x00000001 ), B( 0x00000001 ),
  BitsMessage( idx.DIV_OP,  0x00000001,  0x00000001 ), B( 0x00000001 ),
]

test_msgs_all.extend( div_test_msgs_large_pp )

def test_large_pp( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntDivBL_test_large_pp.vcd",
                 IntDivBL, 0, 0, div_test_msgs_large_pp )

#-------------------------------------------------------------------------
# IntDivBL unit test for large negative * negative
#-------------------------------------------------------------------------

div_test_msgs_large_nn = [
  BitsMessage( idx.DIV_OP,  0x00000001,  0x00000001 ), B( 0x00000001 ),
  BitsMessage( idx.DIV_OP,  0x00000001,  0x00000001 ), B( 0x00000001 ),
  BitsMessage( idx.DIV_OP,  0x00000001,  0x00000001 ), B( 0x00000001 ),
  BitsMessage( idx.DIV_OP,  0x00000001,  0x00000001 ), B( 0x00000001 ),
]

test_msgs_all.extend( div_test_msgs_large_nn )

def test_large_nn( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntDivBL_test_large_nn.vcd",
                 IntDivBL, 0, 0, div_test_msgs_large_nn )

#-------------------------------------------------------------------------
# IntDivBL unit test with delay = 10 x 5
#-------------------------------------------------------------------------

def test_delay5x10( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntDivBL_test_delay5x10.vcd",
                 IntDivBL, 5, 10, test_msgs_all )

#-------------------------------------------------------------------------
# IntDivBL unit test with delay = 10 x 5
#-------------------------------------------------------------------------

def test_delay10x5( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntDivBL_test_delay10x5.vcd",
                 IntDivBL, 10, 5, test_msgs_all )

#-------------------------------------------------------------------------
# IntDivBL random testing
#-------------------------------------------------------------------------

# Create random inputs with reference outputs. Notice how we have to skew
# the reference outputs by two cycles since we are testing a cycle-level
# model with a two-cycle latency.

div_test_msgs_random = []

for i in xrange(50):

  # Create two random numbers

  a = Bits( 32, random.randint(0,2**32-1) )
  b = Bits( 32, random.randint(0,2**32-1) )

  result = Bits( 32, a.int / b.int, trunc=True )

  # Add this to our test messages

  div_test_msgs_random.append( BitsMessage(idx.DIV_OP, a, b) )
  div_test_msgs_random.append( result )

def test_random( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntDivBL_test_random.vcd",
                 IntDivBL, 0, 0, div_test_msgs_random )

def test_random_delay5x10( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntDivBL_test_random_delay5x10.vcd",
                 IntDivBL, 5, 10, div_test_msgs_random )

                 
                 
#-------------------------------------------------------------------------
# IntDivBL unit test for small positive * positive
# Test remainder
#-------------------------------------------------------------------------

rem_test_msgs_small_pp = [
  BitsMessage( idx.REM_OP,   7,  3 ), B(  1 ),
  BitsMessage( idx.REM_OP,  10,  7 ), B(  3 ),
  BitsMessage( idx.REM_OP,  14,  4 ), B(  2 ),
  BitsMessage( idx.REM_OP, 130, 12 ), B( 10 ),
  BitsMessage( idx.REM_OP,  56,  9 ), B(  2 ),
]

test_msgs_all.extend( div_test_msgs_small_pp )

def test_remainder_small_pp( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntDivBL_test_small_pp.vcd",
                 IntDivBL, 0, 0, rem_test_msgs_small_pp )


                 
#-------------------------------------------------------------------------
# IntDivBL random testing
#-------------------------------------------------------------------------

# Create random inputs with reference outputs. Notice how we have to skew
# the reference outputs by two cycles since we are testing a cycle-level
# model with a two-cycle latency.

rem_test_msgs_random = []

for i in xrange(50):

  # Create two random numbers

  a = Bits( 32, random.randint(0,2**32-1) )
  b = Bits( 32, random.randint(0,2**32-1) )

  result = Bits( 32, a.int % b.int, trunc=True )

  # Add this to our test messages

  rem_test_msgs_random.append( BitsMessage(idx.REM_OP, a.int, b.int) )
  rem_test_msgs_random.append( result )

def test_remainder_random( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntDivBL_test_random.vcd",
                 IntDivBL, 0, 0, rem_test_msgs_random )

def test_remainder_random_delay5x10( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntDivBL_test_random_delay5x10.vcd",
                 IntDivBL, 5, 10, rem_test_msgs_random )

           