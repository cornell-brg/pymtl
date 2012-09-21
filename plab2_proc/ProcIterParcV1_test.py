#=========================================================================
# Iterative ParcV1 Processor Test Suite
#=========================================================================

from pymtl import *
import pmlib
from pmlib import mem_msgs

from pmlib.SparseMemoryImage import SparseMemoryImage
from pmlib.TestMemory        import TestMemory
from pmlib.TestProcManager   import TestProcManager
from ProcIterParcV1          import ProcIterParcV1
from asm_macros              import *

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

#-------------------------------------------------------------------------
# run_proc_mgr_test
#-------------------------------------------------------------------------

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

#-------------------------------------------------------------------------
# basic Test
#-------------------------------------------------------------------------

def test_basic_delay0( dump_vcd ):
  asm_str  = "addiu $3, $2, 1"
  sparse_mem_img = SparseMemoryImage( asm_str = asm_str )
  run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                     "test_basic_delay0.vcd",
                     0, sparse_mem_img )

def test_basic_delay5( dump_vcd ):
  asm_str  = "addiu $3, $2, 1"
  sparse_mem_img = SparseMemoryImage( asm_str = asm_str )
  run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                     "test_basic_delay5.vcd",
                     5, sparse_mem_img )

#-------------------------------------------------------------------------
# ori Test
#-------------------------------------------------------------------------
ori_str = [ genasm_test_imm_op( "ori", 0xff00ff00, 0x0f0f, 0xff00ff0f ),
            genasm_test_imm_op( "ori", 0x0ff00ff0, 0xf0f0, 0x0ff0fff0 ),
            genasm_test_imm_op( "ori", 0x00ff00ff, 0x0f0f, 0x00ff0fff ),
            genasm_test_imm_op( "ori", 0xf00ff00f, 0xf0f0, 0xf00ff0ff ),
          ]

def test_ori_delay0( dump_vcd ):
  for i, test in enumerate( ori_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                      "test_ori_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_ori_delay5( dump_vcd ):
  for i, test in enumerate( ori_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                      "test_ori_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# addiu Test
#-------------------------------------------------------------------------
addiu_str = [ genasm_test_imm_op( "addiu", 0x00000000, 0x0000, 0x00000000 ),
              genasm_test_imm_op( "addiu", 0x00000001, 0x0001, 0x00000002 ),
              genasm_test_imm_op( "addiu", 0x00000003, 0x0007, 0x0000000a ),
              genasm_test_imm_op( "addiu", 0x00000000, 0x8000, 0xffff8000 ),
              genasm_test_imm_op( "addiu", 0x80000000, 0x0000, 0x80000000 ),
              genasm_test_imm_op( "addiu", 0x80000000, 0x8000, 0x7fff8000 ),
              genasm_test_imm_op( "addiu", 0x00000000, 0x7fff, 0x00007fff ),
              genasm_test_imm_op( "addiu", 0x7fffffff, 0x0000, 0x7fffffff ),
              genasm_test_imm_op( "addiu", 0x7fffffff, 0x7fff, 0x80007ffe ),
              genasm_test_imm_op( "addiu", 0x80000000, 0x7fff, 0x80007fff ),
              genasm_test_imm_op( "addiu", 0x7fffffff, 0x8000, 0x7fff7fff ),
              genasm_test_imm_op( "addiu", 0x00000000, 0xffff, 0xffffffff ),
              genasm_test_imm_op( "addiu", 0xffffffff, 0x0001, 0x00000000 ),
              genasm_test_imm_op( "addiu", 0xffffffff, 0xffff, 0xfffffffe ),
            ]

def test_addiu_delay0( dump_vcd ):
  for i, test in enumerate( addiu_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                      "test_addiu_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_addiu_delay5( dump_vcd ):
  for i, test in enumerate( addiu_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                      "test_addiu_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# lui Test
#-------------------------------------------------------------------------
lui_str = [ genasm_test_lui_op( "lui", 0x0000, 0x00000000 ),
            genasm_test_lui_op( "lui", 0xffff, 0xffff0000 ),
            genasm_test_lui_op( "lui", 0x7fff, 0x7fff0000 ),
            genasm_test_lui_op( "lui", 0x8000, 0x80000000 ),
          ]

def test_lui_delay0( dump_vcd ):
  for i, test in enumerate( lui_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                      "test_lui_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_lui_delay5( dump_vcd ):
  for i, test in enumerate( lui_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                      "test_lui_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# addu Test
#-------------------------------------------------------------------------
addu_str = [ genasm_test_rr_op( "addu", 0x00000000, 0x00000000, 0x00000000 ),
             genasm_test_rr_op( "addu", 0x00000001, 0x00000001, 0x00000002 ),
             genasm_test_rr_op( "addu", 0x00000003, 0x00000007, 0x0000000a ),
             genasm_test_rr_op( "addu", 0x00000000, 0xffff8000, 0xffff8000 ),
             genasm_test_rr_op( "addu", 0x80000000, 0x00000000, 0x80000000 ),
             genasm_test_rr_op( "addu", 0x80000000, 0xffff8000, 0x7fff8000 ),
             genasm_test_rr_op( "addu", 0x00000000, 0x00007fff, 0x00007fff ),
             genasm_test_rr_op( "addu", 0x7fffffff, 0x00000000, 0x7fffffff ),
             genasm_test_rr_op( "addu", 0x7fffffff, 0x00007fff, 0x80007ffe ),
             genasm_test_rr_op( "addu", 0x80000000, 0x00007fff, 0x80007fff ),
             genasm_test_rr_op( "addu", 0x7fffffff, 0xffff8000, 0x7fff7fff ),
             genasm_test_rr_op( "addu", 0x00000000, 0xffffffff, 0xffffffff ),
             genasm_test_rr_op( "addu", 0xffffffff, 0x00000001, 0x00000000 ),
             genasm_test_rr_op( "addu", 0xffffffff, 0xffffffff, 0xfffffffe ),
           ]

def test_addu_delay0( dump_vcd ):
  for i, test in enumerate( addu_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                      "test_addu_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_addu_delay5( dump_vcd ):
  for i, test in enumerate( addu_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                      "test_addu_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# lw Test
#-------------------------------------------------------------------------
lw_str = [ genasm_test_ld_op( "lw",   0, 'tdata_0', 0x000000ff ),
           genasm_test_ld_op( "lw",   4, 'tdata_0', 0x00007f00 ),
           genasm_test_ld_op( "lw",   8, 'tdata_0', 0x00000ff0 ),
           genasm_test_ld_op( "lw",  12, 'tdata_0', 0x0000700f ),
           genasm_test_ld_op( "lw", -12, 'tdata_3', 0x000000ff ),
           genasm_test_ld_op( "lw",  -8, 'tdata_3', 0x00007f00 ),
           genasm_test_ld_op( "lw",  -4, 'tdata_3', 0x00000ff0 ),
           genasm_test_ld_op( "lw",   0, 'tdata_3', 0x0000700f ),
         ]

lw_data_sec = """
           .data
           .align 4

           tdata_0:  .word 0x000000ff
           tdata_1:  .word 0x00007f00
           tdata_2:  .word 0x00000ff0
           tdata_3:  .word 0x0000700f
           """

def test_lw_delay0( dump_vcd ):
  for i, test in enumerate( lw_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test,
                                       asm_data_str = lw_data_sec )
   run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                      "test_lw_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_lw_delay5( dump_vcd ):
  for i, test in enumerate( lw_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test,
                                       asm_data_str = lw_data_sec )
   run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                      "test_lw_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# sw Test
#-------------------------------------------------------------------------
sw_str = [ genasm_test_sw_op( "sw", 0x000000ff,   0, 'tdata_0', 0x000000ff ),
           genasm_test_sw_op( "sw", 0x00007f00,   4, 'tdata_0', 0x00007f00 ),
           genasm_test_sw_op( "sw", 0x00000ff0,   8, 'tdata_0', 0x00000ff0 ),
           genasm_test_sw_op( "sw", 0x0000700f,  12, 'tdata_0', 0x0000700f ),
           genasm_test_sw_op( "sw", 0xdeadbeef, -12, 'tdata_3', 0xdeadbeef ),
           genasm_test_sw_op( "sw", 0xdeadbeef,  -8, 'tdata_3', 0xdeadbeef ),
           genasm_test_sw_op( "sw", 0xdeadbeef,  -4, 'tdata_3', 0xdeadbeef ),
           genasm_test_sw_op( "sw", 0xdeadbeef,   0, 'tdata_3', 0xdeadbeef ),
         ]

sw_data_sec = """
           .data
           .align 4

           tdata_0:  .word 0xdeadbeef
           tdata_1:  .word 0xdeadbeef
           tdata_2:  .word 0xdeadbeef
           tdata_3:  .word 0xdeadbeef
           tdata_4:  .word 0xdeadbeef
           tdata_5:  .word 0xdeadbeef
           tdata_6:  .word 0xdeadbeef
           tdata_7:  .word 0xdeadbeef
           tdata_8:  .word 0xdeadbeef
           tdata_9:  .word 0xdeadbeef
           tdata_10: .word 0xdeadbeef
           tdata_11: .word 0xdeadbeef
           """

def test_sw_delay0( dump_vcd ):
  for i, test in enumerate( sw_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test,
                                       asm_data_str = sw_data_sec )
   run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                      "test_sw_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_sw_delay5( dump_vcd ):
  for i, test in enumerate( sw_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test,
                                       asm_data_str = sw_data_sec )
   run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                      "test_sw_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# bne Test
#-------------------------------------------------------------------------
bne_str = [ genasm_test_br2_op( "bne",  0,  1, taken=True  ),
            genasm_test_br2_op( "bne",  1,  0, taken=True  ),
            genasm_test_br2_op( "bne", -1,  1, taken=True  ),
            genasm_test_br2_op( "bne",  1, -1, taken=True  ),
            genasm_test_br2_op( "bne",  0,  0, taken=False ),
            genasm_test_br2_op( "bne",  1,  1, taken=False ),
            genasm_test_br2_op( "bne", -1, -1, taken=False ),
          ]

def test_bne_delay0( dump_vcd ):
  for i, test in enumerate( bne_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                      "test_bne_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_bne_delay5( dump_vcd ):
  for i, test in enumerate( bne_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                      "test_bne_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# jal Test
#-------------------------------------------------------------------------
jal_str = """
test:
        li $29, 1111;
        li $31, 0

linkaddr:
        jal target
        nop
        nop

        j _fail

target:
        la $2, linkaddr
        addiu $2, $2, 4
        bne $2, $31, _fail
"""

def test_jal_delay0( dump_vcd ):
  sparse_mem_img = SparseMemoryImage( asm_str = jal_str )
  run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                     "test_jal_delay0.vcd",
                     0, sparse_mem_img )

def test_jal_delay5( dump_vcd ):
  sparse_mem_img = SparseMemoryImage( asm_str = jal_str )
  run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                     "test_jal_delay5.vcd",
                     5, sparse_mem_img )

#-------------------------------------------------------------------------
# jr Test
#-------------------------------------------------------------------------
jr_str = """
test:
        li $29, 1111
        li $31, 0
        la $3, target

linkaddr:
        jr $3
        nop
        nop

        j _fail

target:
"""

def test_jr_delay0( dump_vcd ):
  sparse_mem_img = SparseMemoryImage( asm_str = jr_str )
  run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                     "test_jr_delay0.vcd",
                     0, sparse_mem_img )

def test_jr_delay5( dump_vcd ):
  sparse_mem_img = SparseMemoryImage( asm_str = jr_str )
  run_proc_mgr_test( ProcIterParcV1, dump_vcd,
                     "test_jr_delay5.vcd",
                      5, sparse_mem_img )
