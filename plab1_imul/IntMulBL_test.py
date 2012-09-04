#=========================================================================
# IntMul behavioral-level Test Suite
#=========================================================================

from pymtl import *
import pmlib

from IntMulBL import IntMulBL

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

def concat( a, b ):
  return ( a << 32 | b )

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
  concat(  2,  3 ),   6,
  concat(  4,  5 ),  20,
  concat(  3,  2 ),   6,
  concat( 10, 13 ), 130,
  concat(  8,  7 ),  56,
]

def test_small_pp( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_small_pp.vcd",
                 IntMulBL, 0, 0, test_msgs_small_pp )

#-------------------------------------------------------------------------
# IntMulBL unit test for small negative * positive
#-------------------------------------------------------------------------

test_msgs_small_np = [
  concat( 0xfffffffe,  3 ), 0xfffffffa, #  -2 *  3 =   -6
  concat( 0xfffffffc,  5 ), 0xffffffec, #  -4 *  5 =  -20
  concat( 0xfffffffd,  2 ), 0xfffffffa, #  -3 *  2 =   -6
  concat( 0xfffffff6, 13 ), 0xffffff7e, # -10 * 13 = -130
  concat( 0xfffffff8,  7 ), 0xffffffc8, #  -8 *  7 =  -56
]

def test_small_np( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_small_np.vcd",
                 IntMulBL, 0, 0, test_msgs_small_np )

#-------------------------------------------------------------------------
# IntMulBL unit test with delay = 10 x 5
#-------------------------------------------------------------------------

def test_small_pp_delay5x10( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_small_pp_delay5x10.vcd",
                 IntMulBL, 5, 10, test_msgs_small_pp )

def test_small_np_delay5x10( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_small_np_delay5x10.vcd",
                 IntMulBL, 5, 10, test_msgs_small_np )

#-------------------------------------------------------------------------
# IntMulBL unit test with delay = 5 x 10
#-------------------------------------------------------------------------

def test_small_pp_delay10x5( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_small_pp_delay10x5.vcd",
                 IntMulBL, 10, 5, test_msgs_small_pp )

def test_small_np_delay10x5( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulBL_test_small_np_delay10x5.vcd",
                 IntMulBL, 10, 5, test_msgs_small_np )

