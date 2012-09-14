#=========================================================================
# Iterative ParcV1 Processor Test Suite
#=========================================================================

from pymtl import *
import pmlib
import random

from ProcIterParcV1 import ProcIterParcV1

#-------------------------------------------------------------------------
# TestHarness
#-------------------------------------------------------------------------

class TestHarness (Model):

  def __init__( self, ModelType, src_msgs, sink_msgs,
                src_delay, sink_delay ):

    # Instantiate models

    self.sink = pmlib.TestSink   ( 32, sink_msgs, sink_delay )
    self.proc = ModelType        ( 32, 32 )
    self.src  = pmlib.TestSource ( 32, src_msgs,  src_delay  )

    # Connect chain

    connect( self.sink.in_msg, self.proc.imem_req_msg  )
    connect( self.sink.in_val, self.proc.imem_req_val  )
    connect( self.sink.in_rdy, self.proc.imem_req_rdy  )
    connect( self.src.out_msg, self.proc.imem_resp_msg )
    connect( self.src.out_val, self.proc.imem_resp_val )
    connect( self.src.out_rdy, self.proc.imem_resp_rdy )

  def done( self ):
    return self.src.done.value and self.sink.done.value

  def line_trace( self ):
    return ( self.proc.ireq_trace()  + " > " +
             self.sink.line_trace()  + " | " +
             self.proc.state_trace() + " | " +
             self.src.line_trace()   + " > " +
             self.proc.iresp_trace() )

#-------------------------------------------------------------------------
# Test Driver
#-------------------------------------------------------------------------
def run_test( dump_vcd, vcd_file_name,
              ModelType, src_delay, sink_delay, test_msgs ):

  sink_msgs = test_msgs[::2]
  src_msgs  = test_msgs[1::2]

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
  while not model.done() and sim.num_cycles < 50:
    sim.print_line_trace()
    sim.cycle()

  print "DONE:", model.done()
  assert model.done()

  # Add a couple extra ticks so that the VCD dump is nicer

  sim.cycle()
  sim.cycle()
  sim.cycle()

#-------------------------------------------------------------------------
# Temp Test
#-------------------------------------------------------------------------
test_msgs = [
    Bits(32,  0), Bits(32, 0x24440000), # addiu
    Bits(32,  4), Bits(32, 0x3463beef), # ori
    Bits(32,  8), Bits(32, 0x3c030000), # lui
    Bits(32, 12), Bits(32, 0x8c44fff8), # addu
    Bits(32, 16), Bits(32, 0x00000000), # nop
    Bits(32, 20), Bits(32, 0x8c440004), # lw
    Bits(32, 24), Bits(32, 0xac430008), # sw
    #Bits(32, 24), Bits(32, 0x0c000110), # jal
    #Bits(32, 24), Bits(32, 0x00400008), # jr
    #Bits(32, 24), Bits(32, 0x149e0104), # bne
    # Pseudo-instructions?
    Bits(32, 28), Bits(32, 0x24040001), # li
    #Bits(32, 24), Bits(32, 0x17a000a6), # bnez
    Bits(32, 32), Bits(32, 0x00000000), # nop
    ]
def test_temp( dump_vcd ):
  run_test( dump_vcd, "proc_temp.vcd", ProcIterParcV1, 0, 0, test_msgs )
