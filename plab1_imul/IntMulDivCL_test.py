#=========================================================================
# IntDiv behavioral-level Test Suite
#=========================================================================

from pymtl import *
import pmlib
import random

from IntMulDivCL import IntMulDivCL
from IntMulBL_test import BitsMessage
from IntMulBL_test import Op
from IntMulBL_test import B
from IntMulBL_test import idx

# Fix the random seed so results are reproducible
random.seed(0xdeadbeef)

# Helper function to create 32b Bits objects
def B( num ):
  return Bits( 32, num )

# Helper function to create 1b Bits objects
def Op( num ):
  return Bits( 1, num )

# Accumulate all test messages for use when doing random delay testing

test_msgs_all = []

#-------------------------------------------------------------------------
# TestHarness
#-------------------------------------------------------------------------

class TestHarness (Model):

  def __init__( self, ModelType, src_msgs, sink_msgs,
                src_delay, sink_delay ):

    # Instantiate models

    self.src  = pmlib.TestSource ( 66, src_msgs,  src_delay  )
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
# IntMulDivCL unit test for small positive * positive
#-------------------------------------------------------------------------

from IntDivBL_test import div_test_msgs_small_pp

test_msgs_all.extend( div_test_msgs_small_pp )

def test_div_small_pp( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntMulDivCL_test_small_pp.vcd",
                 IntMulDivCL, 0, 0, div_test_msgs_small_pp )

#-------------------------------------------------------------------------
# IntMulDivCL unit test for small negative * positive
#-------------------------------------------------------------------------

from IntDivBL_test import div_test_msgs_small_np

test_msgs_all.extend( div_test_msgs_small_np )

def test_div_small_np( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntMulDivCL_test_small_np.vcd",
                 IntMulDivCL, 0, 0, div_test_msgs_small_np )

#-------------------------------------------------------------------------
# IntMulDivCL unit test for small positive * negative
#-------------------------------------------------------------------------

from IntDivBL_test import div_test_msgs_small_pn

test_msgs_all.extend( div_test_msgs_small_pn )

def test_small_pn( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntMulDivCL_test_small_pn.vcd",
                 IntMulDivCL, 0, 0, div_test_msgs_small_pn )

#-------------------------------------------------------------------------
# IntMulDivCL unit test for small negative * negative
#-------------------------------------------------------------------------

from IntDivBL_test import div_test_msgs_small_nn

test_msgs_all.extend( div_test_msgs_small_nn )

def test_small_nn( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntMulDivCL_test_small_nn.vcd",
                 IntMulDivCL, 0, 0, div_test_msgs_small_nn )

#-------------------------------------------------------------------------
# IntMulDivCL unit test for large positive * positive
#-------------------------------------------------------------------------

from IntDivBL_test import div_test_msgs_large_pp 

test_msgs_all.extend( div_test_msgs_large_pp )

def test_large_pp( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntMulDivCL_test_large_pp.vcd",
                 IntMulDivCL, 0, 0, div_test_msgs_large_pp )

#-------------------------------------------------------------------------
# IntMulDivCL unit test for large negative * negative
#-------------------------------------------------------------------------

from IntDivBL_test import div_test_msgs_large_nn

test_msgs_all.extend( div_test_msgs_large_nn )

def test_large_nn( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntMulDivCL_test_large_nn.vcd",
                 IntMulDivCL, 0, 0, div_test_msgs_large_nn )

#-------------------------------------------------------------------------
# IntMulDivCL unit test with delay = 10 x 5
#-------------------------------------------------------------------------

def test_delay5x10( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntMulDivCL_test_delay5x10.vcd",
                 IntMulDivCL, 5, 10, div_test_msgs_small_pp )

#-------------------------------------------------------------------------
# IntMulDivCL unit test with delay = 10 x 5
#-------------------------------------------------------------------------

def test_delay10x5( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntMulDivCL_test_delay10x5.vcd",
                 IntMulDivCL, 10, 5, div_test_msgs_small_pp )

#-------------------------------------------------------------------------
# IntMulDivCL random testing
#-------------------------------------------------------------------------

# Create random inputs with reference outputs. Notice how we have to skew
# the reference outputs by two cycles since we are testing a cycle-level
# model with a two-cycle latency.

from IntDivBL_test import div_test_msgs_random

def test_random( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntMulDivCL_test_random.vcd",
                 IntMulDivCL, 0, 0, div_test_msgs_random )

def test_random_delay5x10( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntMulDivCL_test_random_delay5x10.vcd",
                 IntMulDivCL, 5, 10, div_test_msgs_random )

                 
                 
#-------------------------------------------------------------------------
# IntMulDivCL unit test for small positive * positive
# Test remainder
#-------------------------------------------------------------------------

from IntDivBL_test import rem_test_msgs_small_pp

test_msgs_all.extend( rem_test_msgs_small_pp )

def test_remainder_small_pp( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntMulDivCL_test_small_pp.vcd",
                 IntMulDivCL, 0, 0, rem_test_msgs_small_pp )


                 
#-------------------------------------------------------------------------
# IntMulDivCL random testing
#-------------------------------------------------------------------------

# Create random inputs with reference outputs. Notice how we have to skew
# the reference outputs by two cycles since we are testing a cycle-level
# model with a two-cycle latency.

from IntDivBL_test import rem_test_msgs_random

def test_remainder_random( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntMulDivCL_test_random.vcd",
                 IntMulDivCL, 0, 0, rem_test_msgs_random )

def test_remainder_random_delay5x10( dump_vcd ):
  run_idiv_test( dump_vcd, "pex-idiv-IntMulDivCL_test_random_delay5x10.vcd",
                 IntMulDivCL, 5, 10, rem_test_msgs_random )