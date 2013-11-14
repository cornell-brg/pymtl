#=========================================================================
# PARC Processor 5-stage Stalling Pipeline Test Harness
#=========================================================================

from new_pymtl import *
import new_pmlib

from new_pmlib.SparseMemoryImage import SparseMemoryImage
from new_pmlib.TestMemory        import TestMemory
#from plab2_proc_v1.TestMemory        import TestMemory
from new_pmlib.TestProcManager   import TestProcManager
from ParcProc5stStall        import ParcProc5stStall
import new_pmlib.mem_msgs as mem_msgs
#import plab2_proc_v1.mem_msgs as mem_msgs

#---------------------------------------------------------------------------
# TestHarness
#---------------------------------------------------------------------------

class TestHarness(Model):

  #-------------------------------------------------------------------------
  # Constructor
  #-------------------------------------------------------------------------

  def __init__( s, ModelType, memreq_params, memresp_params,
                mem_delay, sparse_mem_img ):

    mem_delay = 0
    # Instantiate models

    s.proc     = ModelType( reset_vector =0x00000400 )

    s.mem      = TestMemory( memreq_params, memresp_params, 2,
                             mem_delay, mem_nbytes=2**24  )

    s.proc_mgr = TestProcManager( s.mem, sparse_mem_img )

  def elaborate_logic( s ):

    # Connect Manager Signals

    s.connect( s.proc_mgr.proc_go,     s.proc.go         )
    s.connect( s.proc_mgr.proc_status, s.proc.status     )

    # Instruction Memory Request/Response Signals

    s.connect( s.proc.imemreq  , s.mem.reqs[0]   )

    s.connect( s.proc.imemresp  , s.mem.resps[0] )

    # Data Memory Request/Response Signals

    s.connect( s.proc.dmemreq  , s.mem.reqs[1]   )
   
    s.connect( s.proc.dmemresp  , s.mem.resps[1] )

  #-------------------------------------------------------------------------
  # Done
  #-------------------------------------------------------------------------

  def done( s ):
    return s.proc_mgr.done.value

  #-------------------------------------------------------------------------
  # Line Trace
  #-------------------------------------------------------------------------

  def line_trace( s ):
    return s.proc_mgr.line_trace() + \
           s.proc.line_trace() + \
           s.mem.line_trace()

#---------------------------------------------------------------------------
# run_stall_proc_test - function to drive the unit tests
#---------------------------------------------------------------------------

def run_stall_proc_test( dump_vcd, vcd_file_name, input_list ):

  # Instantiate and elaborate the model

  memreq_params  = mem_msgs.MemReqParams( 32, 32 )
  memresp_params = mem_msgs.MemRespParams( 32 )

  # input_list parameters
  
  mem_delay       = input_list[0]
  sparse_mem_img  = input_list[1]
  expected_result = input_list[2]

  # Instantiate and elaborate test harness model

  model = TestHarness( ParcProc5stStall, memreq_params, memresp_params,
                       mem_delay, sparse_mem_img )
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
