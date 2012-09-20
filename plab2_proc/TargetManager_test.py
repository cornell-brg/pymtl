#=========================================================================
# TargetManager_test
#=========================================================================

from pymtl import *
import pmlib

from pmlib.SparseMemoryImage import SparseMemoryImage
from TargetManager           import TargetManager
from asm_macros              import *

#-------------------------------------------------------------------------
# run_proc_mgr_test
#-------------------------------------------------------------------------

def run_proc_mgr_test( dump_vcd, vcd_file_name, mem_delay, sparse_mem_img ):

  # Instantiate and elaborate the model

  memreq_params  = pmlib.mem_msgs.MemReqParams( 32, 32 )
  memresp_params = pmlib.mem_msgs.MemRespParams( 32 )

  model = TargetManager( memreq_params, memresp_params,
                         mem_delay, sparse_mem_img )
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

  assert model.proc.status.value == 1

  # Add a couple extra ticks so that the VCD dump is nicer

  sim.cycle()
  sim.cycle()
  sim.cycle()


  #asm_str = ('
  #      #include "parc-macros.h"

  #      TEST_PARC_BEGIN

  #      //-------------------------------------------------------------
  #      // Logical tests
  #      //-------------------------------------------------------------

  #      TEST_IMM_OP( ori, 0xff00ff00, 0x0f0f, 0xff00ff0f )
  #      TEST_IMM_OP( ori, 0x0ff00ff0, 0xf0f0, 0x0ff0fff0 )
  #      TEST_IMM_OP( ori, 0x00ff00ff, 0x0f0f, 0x00ff0fff )
  #      TEST_IMM_OP( ori, 0xf00ff00f, 0xf0f0, 0xf00ff0ff )

  #      //-------------------------------------------------------------
  #      // Source/Destination tests
  #      //-------------------------------------------------------------

  #      TEST_IMM_SRC0_EQ_DEST( ori, 0xff00ff00, 0xf0f0, 0xff00fff0 )

  #      //-------------------------------------------------------------
  #      // Bypassing tests
  #      //-------------------------------------------------------------

  #      TEST_IMM_DEST_BYP( 0, ori, 0x0ff00ff0, 0xf0f0, 0x0ff0fff0 );
  #      TEST_IMM_DEST_BYP( 1, ori, 0x00ff00ff, 0x0f0f, 0x00ff0fff );
  #      TEST_IMM_DEST_BYP( 2, ori, 0xf00ff00f, 0xf0f0, 0xf00ff0ff );

  #      TEST_IMM_SRC0_BYP( 0, ori, 0x0ff00ff0, 0xf0f0, 0x0ff0fff0 );
  #      TEST_IMM_SRC0_BYP( 1, ori, 0x00ff00ff, 0x0f0f, 0x00ff0fff );
  #      TEST_IMM_SRC0_BYP( 2, ori, 0xf00ff00f, 0xf0f0, 0xf00ff0ff );

  #      TEST_PARC_END
  #')

#-------------------------------------------------------------------------
# TestProcManager unit test with mem_delay = 0
#-------------------------------------------------------------------------

def test_basic_delay0( dump_vcd ):
  asm_str  = "addiu $3, $2, 1"
  sparse_mem_img = SparseMemoryImage( asm_str = asm_str )
  run_proc_mgr_test( dump_vcd, "test_basic_delay0.vcd", 0,
                     sparse_mem_img )

#-------------------------------------------------------------------------
# TestProcManager unit test with mem_delay = 5
#-------------------------------------------------------------------------

def test_basic_delay5( dump_vcd ):
  asm_str  = "addiu $3, $2, 1"
  sparse_mem_img = SparseMemoryImage( asm_str = asm_str )
  run_proc_mgr_test( dump_vcd, "test_basic_delay5.vcd", 5,
                     sparse_mem_img )

def test_ori_delay0( dump_vcd ):
  asm_str  = genasm_test_imm_op( "ori", 0xff00ff00, 0x0f0f, 0xff00ff0f ) \
           + genasm_test_imm_op( "ori", 0x0ff00ff0, 0xf0f0, 0x0ff0fff0 ) \
           + genasm_test_imm_op( "ori", 0x00ff00ff, 0x0f0f, 0x00ff0fff ) \
           + genasm_test_imm_op( "ori", 0xf00ff00f, 0xf0f0, 0xf00ff0ff )


  sparse_mem_img = SparseMemoryImage( asm_str = asm_str )
  run_proc_mgr_test( dump_vcd, "test_basic_delay0.vcd", 0,
                     sparse_mem_img )

