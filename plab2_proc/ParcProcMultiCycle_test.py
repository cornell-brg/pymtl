#=========================================================================
# MultiCycle ParcV1 Processor Test Suite
#=========================================================================

from pymtl import *
import pmlib

from pmlib.SparseMemoryImage import SparseMemoryImage
from pmlib.TestMemory        import TestMemory
from pmlib.TestProcManager   import TestProcManager
from ParcProcMultiCycle      import ParcProcMultiCycle

from asm_parcv1_tests import *

#=========================================================================
# TestHarness
#=========================================================================

class TestHarness(Model):

  #-------------------------------------------------------------------------
  # Constructor
  #-------------------------------------------------------------------------

  def __init__( s, ModelType, memreq_params, memresp_params,
                mem_delay, sparse_mem_img ):

    # Instantiate models

    s.proc     = ModelType( 32, reset_vector=0x808000 )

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
    return s.proc_mgr.line_trace() + " | " + \
           s.proc.line_trace() + " | " + \
           s.mem.line_trace()

#=========================================================================
# run_proc_mgr_test - function to drive the unit tests
#=========================================================================

def run_proc_mgr_test( ModelType, dump_vcd, vcd_file_name,
                       mem_delay, sparse_mem_img ):

  # Instantiate and elaborate the model

  memreq_params  = pmlib.mem_msgs.MemReqParams( 32, 32 )
  memresp_params = pmlib.mem_msgs.MemRespParams( 32 )

  model = TestHarness( ModelType, memreq_params, memresp_params,
                       mem_delay, sparse_mem_img )
  model.elaborate()

  # Create a simulator using the simulation tool

  sim = SimulationTool( model )
  if dump_vcd:
    sim.dump_vcd( vcd_file_name )

  # Run the simulation

  print ""

  sim.reset()
  while not model.done() and sim.num_cycles < 1000:
    sim.print_line_trace()
    sim.cycle()

  assert model.done()
  assert model.proc.status.value == 1

  # Add a couple extra ticks so that the VCD dump is nicer

  sim.cycle()
  sim.cycle()
  sim.cycle()

#=========================================================================
# Assembly Unit Tests
#=========================================================================

#-------------------------------------------------------------------------
# basic test
#-------------------------------------------------------------------------

def test_basic_delay0( dump_vcd ):
  asm_str  = "addiu $3, $2, 1"
  sparse_mem_img = SparseMemoryImage( asm_str = asm_str )
  run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                     "test_basic_delay0.vcd",
                     0, sparse_mem_img )

def test_basic_delay5( dump_vcd ):
  asm_str  = "addiu $3, $2, 1"
  sparse_mem_img = SparseMemoryImage( asm_str = asm_str )
  run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                     "test_basic_delay5.vcd",
                     5, sparse_mem_img )

#-------------------------------------------------------------------------
# ori
#-------------------------------------------------------------------------

def test_ori_delay0( dump_vcd ):
  for i, test in enumerate( ori_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                      "test_ori_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_ori_delay5( dump_vcd ):
  for i, test in enumerate( ori_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                      "test_ori_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# addiu
#-------------------------------------------------------------------------

def test_addiu_delay0( dump_vcd ):
  for i, test in enumerate( addiu_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                      "test_addiu_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_addiu_delay5( dump_vcd ):
  for i, test in enumerate( addiu_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                      "test_addiu_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# lui
#-------------------------------------------------------------------------

def test_lui_delay0( dump_vcd ):
  for i, test in enumerate( lui_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                      "test_lui_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_lui_delay5( dump_vcd ):
  for i, test in enumerate( lui_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                      "test_lui_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# addu
#-------------------------------------------------------------------------

def test_addu_delay0( dump_vcd ):
  for i, test in enumerate( addu_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                      "test_addu_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_addu_delay5( dump_vcd ):
  for i, test in enumerate( addu_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                      "test_addu_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# lw
#-------------------------------------------------------------------------

def test_lw_delay0( dump_vcd ):
  for i, test in enumerate( lw_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test,
                                       asm_data_str = lw_data_sec )
   run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                      "test_lw_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_lw_delay5( dump_vcd ):
  for i, test in enumerate( lw_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test,
                                       asm_data_str = lw_data_sec )
   run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                      "test_lw_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# sw
#-------------------------------------------------------------------------

def test_sw_delay0( dump_vcd ):
  for i, test in enumerate( sw_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test,
                                       asm_data_str = sw_data_sec )
   run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                      "test_sw_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_sw_delay5( dump_vcd ):
  for i, test in enumerate( sw_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test,
                                       asm_data_str = sw_data_sec )
   run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                      "test_sw_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# bne
#-------------------------------------------------------------------------

def test_bne_delay0( dump_vcd ):
  for i, test in enumerate( bne_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                      "test_bne_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_bne_delay5( dump_vcd ):
  for i, test in enumerate( bne_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                      "test_bne_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# jal
#-------------------------------------------------------------------------

def test_jal_delay0( dump_vcd ):
  sparse_mem_img = SparseMemoryImage( asm_str = jal_str )
  run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                     "test_jal_delay0.vcd",
                     0, sparse_mem_img )

def test_jal_delay5( dump_vcd ):
  sparse_mem_img = SparseMemoryImage( asm_str = jal_str )
  run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                     "test_jal_delay5.vcd",
                     5, sparse_mem_img )

#-------------------------------------------------------------------------
# jr
#-------------------------------------------------------------------------

def test_jr_delay0( dump_vcd ):
  sparse_mem_img = SparseMemoryImage( asm_str = jr_str )
  run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                     "test_jr_delay0.vcd",
                     0, sparse_mem_img )

def test_jr_delay5( dump_vcd ):
  sparse_mem_img = SparseMemoryImage( asm_str = jr_str )
  run_proc_mgr_test( ParcProcMultiCycle, dump_vcd,
                     "test_jr_delay5.vcd",
                      5, sparse_mem_img )
