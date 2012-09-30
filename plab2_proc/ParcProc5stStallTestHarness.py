#=========================================================================
# PARC Processor 5-stage Stalling Pipeline Test Harness
#=========================================================================

from pymtl import *
import pmlib

from pmlib.SparseMemoryImage import SparseMemoryImage
from pmlib.TestMemory        import TestMemory
from pmlib.TestProcManager   import TestProcManager
from ParcProc5stStall        import ParcProc5stStall


#---------------------------------------------------------------------------
# TestHarness
#---------------------------------------------------------------------------

class TestHarness(Model):

  #-------------------------------------------------------------------------
  # Constructor
  #-------------------------------------------------------------------------

  def __init__( s, ModelType, memreq_params, memresp_params,
                mem_delay, sparse_mem_img ):

    # Instantiate models

    s.proc     = ModelType( reset_vector =0x00000400 )

    s.mem      = TestMemory( memreq_params, memresp_params, 2,
                             mem_delay, mem_nbytes=2**24  )

    s.proc_mgr = TestProcManager( s.mem, sparse_mem_img )

    # Connect Manager Signals

    connect( s.proc_mgr.proc_go,     s.proc.go         )
    connect( s.proc_mgr.proc_status, s.proc.status     )

    # Instruction Memory Request/Response Signals

    connect( s.proc.imemreq_msg  , s.mem.memreq_msg[0]   )
    connect( s.proc.imemreq_val  , s.mem.memreq_val[0]   )
    connect( s.proc.imemreq_rdy  , s.mem.memreq_rdy[0]   )

    connect( s.proc.imemresp_msg , s.mem.memresp_msg[0]  )
    connect( s.proc.imemresp_val , s.mem.memresp_val[0]  )
    connect( s.proc.imemresp_rdy , s.mem.memresp_rdy[0]  )

    # Data Memory Request/Response Signals

    connect( s.proc.dmemreq_msg  , s.mem.memreq_msg[1]   )
    connect( s.proc.dmemreq_val  , s.mem.memreq_val[1]   )
    connect( s.proc.dmemreq_rdy  , s.mem.memreq_rdy[1]   )

    connect( s.proc.dmemresp_msg , s.mem.memresp_msg[1]  )
    connect( s.proc.dmemresp_val , s.mem.memresp_val[1]  )
    connect( s.proc.dmemresp_rdy , s.mem.memresp_rdy[1]  )

  #-------------------------------------------------------------------------
  # Done
  #-------------------------------------------------------------------------

  def done( s ):
    return s.proc_mgr.done.value

  #-------------------------------------------------------------------------
  # Line Trace
  #-------------------------------------------------------------------------

  def line_trace( s ):
    return s.proc.line_trace() + \
           s.mem.line_trace()

#---------------------------------------------------------------------------
# run_stall_proc_test - function to drive the unit tests
#---------------------------------------------------------------------------

def run_stall_proc_test( dump_vcd, vcd_file_name, input_list ):

  # Instantiate and elaborate the model

  memreq_params  = pmlib.mem_msgs.MemReqParams( 32, 32 )
  memresp_params = pmlib.mem_msgs.MemRespParams( 32 )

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
  while not model.done() and sim.num_cycles < 2000:
    sim.print_line_trace()
    sim.cycle()

  assert model.done()
  assert model.proc.status.value.uint == expected_result

  # Add a couple extra ticks so that the VCD dump is nicer

  sim.cycle()
  sim.cycle()
  sim.cycle()
