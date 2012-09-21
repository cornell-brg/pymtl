#=========================================================================
# 5-Stage Pipelined Parc Processor with Bypassing Test Suite
#=========================================================================

from pymtl import *
import pmlib

from pmlib.SparseMemoryImage  import SparseMemoryImage
from ParcProc5stBypass        import ParcProc5stBypass
from ParcProcMultiCycle_test  import run_proc_mgr_test

from asm_parcv1_tests import *

#=========================================================================
# Assembly Unit Tests
#=========================================================================

#-------------------------------------------------------------------------
# basic test
#-------------------------------------------------------------------------

def test_basic_delay0( dump_vcd ):
  asm_str  = "addiu $3, $2, 1"
  sparse_mem_img = SparseMemoryImage( asm_str = asm_str )
  run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                     "test_basic_delay0.vcd",
                     0, sparse_mem_img )

def test_basic_delay5( dump_vcd ):
  asm_str  = "addiu $3, $2, 1"
  sparse_mem_img = SparseMemoryImage( asm_str = asm_str )
  run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                     "test_basic_delay5.vcd",
                     5, sparse_mem_img )

#-------------------------------------------------------------------------
# ori
#-------------------------------------------------------------------------

def test_ori_delay0( dump_vcd ):
  for i, test in enumerate( ori_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                      "test_ori_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_ori_delay5( dump_vcd ):
  for i, test in enumerate( ori_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                      "test_ori_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# addiu
#-------------------------------------------------------------------------

def test_addiu_delay0( dump_vcd ):
  for i, test in enumerate( addiu_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                      "test_addiu_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_addiu_delay5( dump_vcd ):
  for i, test in enumerate( addiu_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                      "test_addiu_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# lui
#-------------------------------------------------------------------------

def test_lui_delay0( dump_vcd ):
  for i, test in enumerate( lui_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                      "test_lui_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_lui_delay5( dump_vcd ):
  for i, test in enumerate( lui_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                      "test_lui_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# addu
#-------------------------------------------------------------------------

def test_addu_delay0( dump_vcd ):
  for i, test in enumerate( addu_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                      "test_addu_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_addu_delay5( dump_vcd ):
  for i, test in enumerate( addu_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                      "test_addu_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# lw
#-------------------------------------------------------------------------

def test_lw_delay0( dump_vcd ):
  for i, test in enumerate( lw_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test,
                                       asm_data_str = lw_data_sec )
   run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                     "test_lw_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_lw_delay5( dump_vcd ):
  for i, test in enumerate( lw_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test,
                                       asm_data_str = lw_data_sec )
   run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                      "test_lw_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# sw
#-------------------------------------------------------------------------

def test_sw_delay0( dump_vcd ):
  for i, test in enumerate( sw_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test,
                                       asm_data_str = sw_data_sec )
   run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                      "test_sw_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_sw_delay5( dump_vcd ):
  for i, test in enumerate( sw_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test,
                                       asm_data_str = sw_data_sec )
   run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                      "test_sw_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# bne
#-------------------------------------------------------------------------

def test_bne_delay0( dump_vcd ):
  for i, test in enumerate( bne_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                      "test_bne_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_bne_delay5( dump_vcd ):
  for i, test in enumerate( bne_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                      "test_bne_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# jal
#-------------------------------------------------------------------------

def test_jal_delay0( dump_vcd ):
  sparse_mem_img = SparseMemoryImage( asm_str = jal_str )
  run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                     "test_jal_delay0.vcd",
                     0, sparse_mem_img )

def test_jal_delay5( dump_vcd ):
  sparse_mem_img = SparseMemoryImage( asm_str = jal_str )
  run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                     "test_jal_delay5.vcd",
                     5, sparse_mem_img )

#-------------------------------------------------------------------------
# jr
#-------------------------------------------------------------------------

def test_jr_delay0( dump_vcd ):
  sparse_mem_img = SparseMemoryImage( asm_str = jr_str )
  run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                     "test_jr_delay0.vcd",
                     0, sparse_mem_img )

def test_jr_delay5( dump_vcd ):
  sparse_mem_img = SparseMemoryImage( asm_str = jr_str )
  run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                     "test_jr_delay5.vcd",
                     5, sparse_mem_img )
