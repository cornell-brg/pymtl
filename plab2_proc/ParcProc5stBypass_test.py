#=========================================================================
# 5-Stage Pipelined Parc Processor with Bypass Test Suite
#=========================================================================

from pymtl import *
import pmlib

from pmlib.SparseMemoryImage import SparseMemoryImage
from pmlib.TestMemory        import TestMemory
from pmlib.TestProcManager   import TestProcManager
from ParcProc5stBypass       import ParcProc5stBypass

from ParcProc5stStall_test   import run_proc_mgr_test

#---------------------------------------------------------------------------
# Assembly Tests Using Strings
#---------------------------------------------------------------------------

# Add your string based assembly tests here !!!

#-------------------------------------------------------------------------
# ori
#-------------------------------------------------------------------------

vmh_dir = '../tests/build/vmh/'

def test_ori_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-ori.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                    "test_ori_delay0.vcd", 0, sparse_mem_img )

#def test_ori_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-ori.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
#                    "test_ori_delay5.vcd", 5, sparse_mem_img )

#-------------------------------------------------------------------------
# addiu
#-------------------------------------------------------------------------

def test_addiu_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-addiu.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                    "test_addiu_delay0.vcd", 0, sparse_mem_img )

#def test_addiu_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-addiu.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
#                    "test_addiu_delay5.vcd", 5, sparse_mem_img )

#-------------------------------------------------------------------------
# lui
#-------------------------------------------------------------------------

def test_lui_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-lui.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                     "test_lui_delay0.vcd", 0, sparse_mem_img )

#def test_lui_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-lui.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
#                    "test_lui_delay5.vcd", 5, sparse_mem_img )

#-------------------------------------------------------------------------
# addu
#-------------------------------------------------------------------------

def test_addu_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-addu.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                     "test_addu_delay0.vcd", 0, sparse_mem_img )

#def test_addu_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-addu.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
#                    "test_addu_delay5.vcd", 5, sparse_mem_img )

#-------------------------------------------------------------------------
# lw
#-------------------------------------------------------------------------

def test_lw_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-lw.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                     "test_lw_delay0.vcd", 0, sparse_mem_img )

#def test_lw_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-lw.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
#                    "test_lw_delay5.vcd", 5, sparse_mem_img )

#-------------------------------------------------------------------------
# sw
#-------------------------------------------------------------------------

def test_sw_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-lw.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                     "test_lw_delay0.vcd", 0, sparse_mem_img )

#def test_sw_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-sw.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
#                    "test_sw_delay5.vcd", 5, sparse_mem_img )

#-------------------------------------------------------------------------
# bne
#-------------------------------------------------------------------------

def test_bne_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-bne.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                     "test_bne_delay0.vcd", 0, sparse_mem_img )

#def test_bne_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-bne.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
#                    "test_bne_delay5.vcd", 5, sparse_mem_img )

#-------------------------------------------------------------------------
# jal
#-------------------------------------------------------------------------

def test_jal_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-jal.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                     "test_jal_delay0.vcd", 0, sparse_mem_img )

#def test_jal_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-jal.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
#                    "test_jal_delay5.vcd", 5, sparse_mem_img )

#-------------------------------------------------------------------------
# jr
#-------------------------------------------------------------------------

def test_jr_delay0( dump_vcd ):
 test_file = vmh_dir + 'parcv1-jr.vmh'
 sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
 run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
                     "test_jr_delay0.vcd", 0, sparse_mem_img )

#def test_jr_delay5( dump_vcd ):
# test_file = vmh_dir + 'parcv1-jr.vmh'
# sparse_mem_img = SparseMemoryImage( vmh_filename = test_file )
# run_proc_mgr_test( ParcProc5stBypass, dump_vcd,
#                    "test_jr_delay5.vcd", 5, sparse_mem_img )

