#=========================================================================
# PARC Processor 5-stage Bypassing Pipeline Test Harness
#=========================================================================

from new_pymtl import *
from new_pmlib import mem_msgs

from ParcProc5stStallTestHarness import TestHarness
from ParcProc5stBypass           import ParcProc5stBypass

#---------------------------------------------------------------------------
# run_bypass_proc_test
#---------------------------------------------------------------------------
# function to drive the unit tests
def run_bypass_proc_test( dump_vcd, test_verilog, vcd_file_name, input_list ):

  # Instantiate and elaborate the model

  memreq_params  = mem_msgs.MemReqParams( 32, 32 )
  memresp_params = mem_msgs.MemRespParams( 32 )

  # input_list parameters

  mem_delay       = input_list[0]
  sparse_mem_img  = input_list[1]
  expected_result = input_list[2]

  # Instantiate and elaborate test harness model

  model = TestHarness( ParcProc5stBypass, memreq_params, memresp_params,
                       mem_delay, sparse_mem_img, test_verilog )
  model.elaborate()

  # Create a simulator using the simulation tool

  sim = SimulationTool( model )
  if dump_vcd:
    sim.dump_vcd( vcd_file_name )

  # Run the simulation

  print ""

  sim.reset()
  while not model.done() and sim.ncycles < 3000:
    sim.print_line_trace()
    sim.cycle()

  assert model.done()
  assert model.proc.status.value.uint() == expected_result

  # Add a couple extra ticks so that the VCD dump is nicer

  sim.cycle()
  sim.cycle()
  sim.cycle()
