#=========================================================================
# 5-Stage Pipelined Parc Processor with Stalls
#=========================================================================

from pymtl import *
import pmlib

from Proc5stStall import Proc5stStall
import ParcISA as isa

from ProcIterParcV1_test import *

#-------------------------------------------------------------------------
# basic Test
#-------------------------------------------------------------------------

def test_basic_delay0( dump_vcd ):
  asm_str  = "addiu $3, $2, 1"
  sparse_mem_img = SparseMemoryImage( asm_str = asm_str )
  run_proc_mgr_test( Proc5stStall, dump_vcd,
                     "test_basic_delay0.vcd",
                     0, sparse_mem_img )

def test_basic_delay5( dump_vcd ):
  asm_str  = "addiu $3, $2, 1"
  sparse_mem_img = SparseMemoryImage( asm_str = asm_str )
  run_proc_mgr_test( Proc5stStall, dump_vcd,
                     "test_basic_delay5.vcd",
                     5, sparse_mem_img )

#-------------------------------------------------------------------------
# ori Test
#-------------------------------------------------------------------------

def test_ori_delay0( dump_vcd ):
  for i, test in enumerate( ori_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( Proc5stStall, dump_vcd,
                      "test_ori_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_ori_delay5( dump_vcd ):
  for i, test in enumerate( ori_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( Proc5stStall, dump_vcd,
                      "test_ori_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# addiu Test
#-------------------------------------------------------------------------

def test_addiu_delay0( dump_vcd ):
  for i, test in enumerate( addiu_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( Proc5stStall, dump_vcd,
                      "test_addiu_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_addiu_delay5( dump_vcd ):
  for i, test in enumerate( addiu_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( Proc5stStall, dump_vcd,
                      "test_addiu_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# lui Test
#-------------------------------------------------------------------------

def test_lui_delay0( dump_vcd ):
  for i, test in enumerate( lui_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( Proc5stStall, dump_vcd,
                      "test_lui_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_lui_delay5( dump_vcd ):
  for i, test in enumerate( lui_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( Proc5stStall, dump_vcd,
                      "test_lui_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# addu Test
#-------------------------------------------------------------------------

def test_addu_delay0( dump_vcd ):
  for i, test in enumerate( addu_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( Proc5stStall, dump_vcd,
                      "test_addu_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_addu_delay5( dump_vcd ):
  for i, test in enumerate( addu_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( Proc5stStall, dump_vcd,
                      "test_addu_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# lw Test
#-------------------------------------------------------------------------

def test_lw_delay0( dump_vcd ):
  for i, test in enumerate( lw_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test,
                                       asm_data_str = lw_data_sec )
   run_proc_mgr_test( Proc5stStall, dump_vcd,
                     "test_lw_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_lw_delay5( dump_vcd ):
  for i, test in enumerate( lw_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test,
                                       asm_data_str = lw_data_sec )
   run_proc_mgr_test( Proc5stStall, dump_vcd,
                      "test_lw_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# sw Test
#-------------------------------------------------------------------------

def test_sw_delay0( dump_vcd ):
  for i, test in enumerate( sw_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test,
                                       asm_data_str = sw_data_sec )
   run_proc_mgr_test( Proc5stStall, dump_vcd,
                      "test_sw_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_sw_delay5( dump_vcd ):
  for i, test in enumerate( sw_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test,
                                       asm_data_str = sw_data_sec )
   run_proc_mgr_test( Proc5stStall, dump_vcd,
                      "test_sw_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# bne Test
#-------------------------------------------------------------------------

def test_bne_delay0( dump_vcd ):
  for i, test in enumerate( bne_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( Proc5stStall, dump_vcd,
                      "test_bne_delay0_{}.vcd".format(i),
                      0, sparse_mem_img )

def test_bne_delay5( dump_vcd ):
  for i, test in enumerate( bne_str ):
   sparse_mem_img = SparseMemoryImage( asm_str = test )
   run_proc_mgr_test( Proc5stStall, dump_vcd,
                      "test_bne_delay5_{}.vcd".format(i),
                      5, sparse_mem_img )

#-------------------------------------------------------------------------
# jal Test
#-------------------------------------------------------------------------

def test_jal_delay0( dump_vcd ):
  sparse_mem_img = SparseMemoryImage( asm_str = jal_str )
  run_proc_mgr_test( Proc5stStall, dump_vcd,
                     "test_jal_delay0.vcd",
                     0, sparse_mem_img )

def test_jal_delay5( dump_vcd ):
  sparse_mem_img = SparseMemoryImage( asm_str = jal_str )
  run_proc_mgr_test( Proc5stStall, dump_vcd,
                     "test_jal_delay5.vcd",
                     5, sparse_mem_img )

#-------------------------------------------------------------------------
# jr Test
#-------------------------------------------------------------------------

def test_jr_delay0( dump_vcd ):
  sparse_mem_img = SparseMemoryImage( asm_str = jr_str )
  run_proc_mgr_test( Proc5stStall, dump_vcd,
                     "test_jr_delay0.vcd",
                     0, sparse_mem_img )

def test_jr_delay5( dump_vcd ):
  sparse_mem_img = SparseMemoryImage( asm_str = jr_str )
  run_proc_mgr_test( Proc5stStall, dump_vcd,
                     "test_jr_delay5.vcd",
                     5, sparse_mem_img )
