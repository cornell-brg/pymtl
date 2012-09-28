#=========================================================================
# 5-Stage Pipelined Parc Processor with Stalls Test Suite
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
                mem_delay, sparse_mem_img, reset_vector ):

    # Instantiate models

    s.proc     = ModelType( reset_vector )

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
# run_proc_mgr_test - function to drive the unit tests
#---------------------------------------------------------------------------

def run_proc_mgr_test( ModelType, dump_vcd, vcd_file_name,
                       mem_delay, sparse_mem_img, reset_vector = 0x400,
                       result = 1 ):

  # Instantiate and elaborate the model

  memreq_params  = pmlib.mem_msgs.MemReqParams( 32, 32 )
  memresp_params = pmlib.mem_msgs.MemRespParams( 32 )

  model = TestHarness( ModelType, memreq_params, memresp_params,
                       mem_delay, sparse_mem_img, reset_vector )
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
  assert model.proc.status.value.uint == result

  # Add a couple extra ticks so that the VCD dump is nicer

  sim.cycle()
  sim.cycle()
  sim.cycle()

#---------------------------------------------------------------------------
# Assembly Tests
#---------------------------------------------------------------------------

def test_addiu_no_stall( dump_vcd ):

  sparse_mem_img = SparseMemoryImage( asm_str = """
                          .text;
                          .align  4;
                          .global _test;
                          .ent    _test;
                          _test:
                            addiu $2, $0, 4
                            nop
                            nop
                            nop
                            mtc0  $2, $1
                          .end    _test;
                          """ )

  run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_addiu_no_stall.vcd",
                     0, sparse_mem_img, 0x808000, 4 )

def test_addiu_stall_W( dump_vcd ):

  sparse_mem_img = SparseMemoryImage( asm_str = """
                          .text;
                          .align  4;
                          .global _test;
                          .ent    _test;
                          _test:
                            addiu $2, $0, 4
                            nop
                            nop
                            mtc0  $2, $1
                          .end    _test;
                          """ )

  run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_addiu_stall_W.vcd",
                     0, sparse_mem_img, 0x808000, 4 )

def test_addiu_stall_M( dump_vcd ):

  sparse_mem_img = SparseMemoryImage( )

  sparse_mem_img = SparseMemoryImage( asm_str = """
                          .text;
                          .align  4;
                          .global _test;
                          .ent    _test;
                          _test:
                            addiu $2, $0, 4
                            nop
                            mtc0  $2, $1
                          .end    _test;
                          """ )

  run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_addiu_stall_M.vcd",
                     0, sparse_mem_img, 0x808000, 4 )

def test_addiu_stall_X( dump_vcd ):

  sparse_mem_img = SparseMemoryImage( )

  sparse_mem_img = SparseMemoryImage( asm_str = """
                          .text;
                          .align  4;
                          .global _test;
                          .ent    _test;
                          _test:
                            addiu $2, $0, 4
                            mtc0  $2, $1
                          .end    _test;
                          """ )

  run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_addiu_stall_X.vcd",
                     0, sparse_mem_img, 0x808000, 4 )

#---------------------------------------------------------------------------
# Assembly Tests - Using Start/End Macros
#---------------------------------------------------------------------------

test_start = """
  .text;
  .align  4;
  .global _test;
  .ent    _test;
  _test:
"""

test_end   = """
  .end    _test;
"""

def test_lui( dump_vcd ):

  asm_test = ( test_start +
              """
                lui   $2, 0x7fff
                mtc0  $2, $1
              """
              + test_end )

  sparse_mem_img = SparseMemoryImage( asm_str = asm_test )
  run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_lui.vcd",
                     0, sparse_mem_img, 0x808000, 0x7fff0000 )

def test_ori( dump_vcd ):

  asm_test = ( test_start +
              """
                lui  $2, 0xffff
                ori  $2, $2, 0xffff
                mtc0 $2, $1
              """
              + test_end )

  sparse_mem_img = SparseMemoryImage( asm_str = asm_test )
  run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_ori.vcd",
                     0, sparse_mem_img, 0x808000, 0xffffffff )

def test_addu( dump_vcd ):

  asm_test = ( test_start +
              """
                addiu $2, $0,  4
                addu  $3, $2, $0
                mtc0  $3, $1
              """
              + test_end )

  sparse_mem_img = SparseMemoryImage( asm_str = asm_test )
  run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_addu.vcd",
                     0, sparse_mem_img, 0x808000, 4 )

def test_lw_sw( dump_vcd ):

  asm_test = ( test_start +
              """
                la    $2, tdata_0
                lw    $3, 0($2)
                addiu $3, $3, 2
                sw    $3, 0($2)
                lw    $3, 0($2)
                mtc0  $3, $1
                nop; nop; nop; nop;
                nop; nop; nop; nop;
              """
              + test_end +
              """
              .data
              .align 4
                tdata_0:  .word 0x00000002
              """ )

  sparse_mem_img = SparseMemoryImage( asm_str = asm_test )
  run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_lw_sw.vcd",
                     0, sparse_mem_img, 0x808000, 4 )

def test_bne( dump_vcd ):

  asm_test = ( test_start +
              """
              li    $2,  0
              li    $3,  1
              bne   $2, $3, 1f
              jal   2f
              mtc0  $4, $1
              nop
              nop
              nop
           1: mtc0  $3, $1
           2: nop; nop; nop; nop;
              nop; nop; nop; nop;
              """
            + test_end )

  sparse_mem_img = SparseMemoryImage( asm_str = asm_test )
  run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_bne.vcd",
                     0, sparse_mem_img, 0x808000, 1 )

def test_jal( dump_vcd ):

  asm_test = ( test_start +
              """
              li    $2,  1
              li    $3,  2
              jal   1f
              bne   $2, $3, 2f
              mtc0  $4, $1
              nop
              nop
              nop
           1: mtc0  $2, $1
           2: nop; nop; nop; nop;
              nop; nop; nop; nop;
              """
            + test_end )

  sparse_mem_img = SparseMemoryImage( asm_str = asm_test )
  run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_jal.vcd",
                     0, sparse_mem_img, 0x808000, 1 )

def test_jr( dump_vcd ):

  asm_test = ( test_start +
              """
              la    $2,  1f
              jr    $2
              mtc0  $4, $1
              nop
              nop
              nop
           1: li    $3,  1
              mtc0  $3, $1
              nop; nop; nop; nop;
              nop; nop; nop; nop;
              """
            + test_end )

  sparse_mem_img = SparseMemoryImage( asm_str = asm_test )
  run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_jr.vcd",
                     0, sparse_mem_img, 0x808000, 1 )

#-------------------------------------------------------------------------
# ori
#-------------------------------------------------------------------------

vmh_dir = '../tests/build/vmh/'

def test_ori_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-ori.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                    "test_ori_delay0.vcd", 0, sparse_mem_img )

#def test_ori_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-ori.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stStall, dump_vcd,
#                    "test_ori_delay5.vcd", 5, sparse_mem_img )

#-------------------------------------------------------------------------
# addiu
#-------------------------------------------------------------------------

def test_addiu_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-addiu.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                    "test_addiu_delay0.vcd", 0, sparse_mem_img )

#def test_addiu_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-addiu.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stStall, dump_vcd,
#                    "test_addiu_delay5.vcd", 5, sparse_mem_img )

#-------------------------------------------------------------------------
# lui
#-------------------------------------------------------------------------

def test_lui_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-lui.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_lui_delay0.vcd", 0, sparse_mem_img )

#def test_lui_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-lui.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stStall, dump_vcd,
#                    "test_lui_delay5.vcd", 5, sparse_mem_img )

#-------------------------------------------------------------------------
# addu
#-------------------------------------------------------------------------

def test_addu_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-addu.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_addu_delay0.vcd", 0, sparse_mem_img )

#def test_addu_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-addu.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stStall, dump_vcd,
#                    "test_addu_delay5.vcd", 5, sparse_mem_img )

#-------------------------------------------------------------------------
# lw
#-------------------------------------------------------------------------

def test_lw_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-lw.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_lw_delay0.vcd", 0, sparse_mem_img )

#def test_lw_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-lw.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stStall, dump_vcd,
#                    "test_lw_delay5.vcd", 5, sparse_mem_img )

#-------------------------------------------------------------------------
# sw
#-------------------------------------------------------------------------

def test_sw_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-lw.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_lw_delay0.vcd", 0, sparse_mem_img )

#def test_sw_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-sw.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stStall, dump_vcd,
#                    "test_sw_delay5.vcd", 5, sparse_mem_img )

#-------------------------------------------------------------------------
# bne
#-------------------------------------------------------------------------

def test_bne_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-bne.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_bne_delay0.vcd", 0, sparse_mem_img )

#def test_bne_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-bne.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stStall, dump_vcd,
#                    "test_bne_delay5.vcd", 5, sparse_mem_img )

#-------------------------------------------------------------------------
# jal
#-------------------------------------------------------------------------

def test_jal_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-jal.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_jal_delay0.vcd", 0, sparse_mem_img )

#def test_jal_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-jal.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stStall, dump_vcd,
#                    "test_jal_delay5.vcd", 5, sparse_mem_img )

#-------------------------------------------------------------------------
# jr
#-------------------------------------------------------------------------

def test_jr_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-jr.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stStall, dump_vcd,
                     "test_jr_delay0.vcd", 0, sparse_mem_img )

#def test_jr_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-jr.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stStall, dump_vcd,
#                    "test_jr_delay5.vcd", 5, sparse_mem_img )

