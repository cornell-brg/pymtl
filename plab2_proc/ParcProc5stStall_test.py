#=========================================================================
# ParcProc5stStall_test.py
#=========================================================================
# ParcProc5stStall assembly tests driver

from ParcProc5stStallTestHarness import run_stall_proc_test

#---------------------------------------------------------------------------
# 1. parcv1-addiu tests
#---------------------------------------------------------------------------

from parcv1_addiu import addiu_no_hazards
from parcv1_addiu import addiu_hazard_W
from parcv1_addiu import addiu_hazard_M
from parcv1_addiu import addiu_hazard_X
from parcv1_addiu import addiu_vmh_delay0
from parcv1_addiu import addiu_vmh_delay5

def test_stall_addiu_no_hazards( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_addiu_no_hazards.vcd",
                       addiu_no_hazards() )

def test_stall_addiu_hazard_W( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_addiu_hazard_W.vcd",
                       addiu_hazard_W() )

def test_stall_addiu_hazard_M( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_addiu_hazard_M.vcd",
                       addiu_hazard_M() )

def test_stall_addiu_hazard_X( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_addiu_hazard_X.vcd",
                       addiu_hazard_X() )

def test_stall_addiu_vmh_delay0( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_addiu_vmh_delay0.vcd",
                       addiu_vmh_delay0() )

def test_stall_addiu_vmh_delay5( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_addiu_vmh_delay5.vcd",
                       addiu_vmh_delay5() )

#---------------------------------------------------------------------------
# 2. parcv1-ori tests
#---------------------------------------------------------------------------

from parcv1_ori import ori_no_hazards
from parcv1_ori import ori_hazard_W
from parcv1_ori import ori_hazard_M
from parcv1_ori import ori_hazard_X
from parcv1_ori import ori_vmh_delay0
from parcv1_ori import ori_vmh_delay5

def test_stall_ori_no_hazards( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_ori_no_hazards.vcd",
                       ori_no_hazards() )

def test_stall_ori_hazard_W( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_ori_hazard_W.vcd",
                       ori_hazard_W() )

def test_stall_ori_hazard_M( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_ori_hazard_M.vcd",
                       ori_hazard_M() )

def test_stall_ori_hazard_X( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_ori_hazard_X.vcd",
                       ori_hazard_X() )

def test_stall_ori_vmh_delay0( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_ori_vmh_delay0.vcd",
                       ori_vmh_delay0() )

def test_stall_ori_vmh_delay5( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_ori_vmh_delay5.vcd",
                       ori_vmh_delay5() )

#---------------------------------------------------------------------------
# 3. parcv1-lui tests
#---------------------------------------------------------------------------

from parcv1_lui import lui_no_hazards
from parcv1_lui import lui_hazard_W
from parcv1_lui import lui_hazard_M
from parcv1_lui import lui_hazard_X
from parcv1_lui import lui_vmh_delay0
from parcv1_lui import lui_vmh_delay5

def test_stall_lui_no_hazards( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_lui_no_hazards.vcd",
                       lui_no_hazards() )

def test_stall_lui_hazard_W( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_lui_hazard_W.vcd",
                       lui_hazard_W() )

def test_stall_lui_hazard_M( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_lui_hazard_M.vcd",
                       lui_hazard_M() )

def test_stall_lui_hazard_X( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_lui_hazard_X.vcd",
                       lui_hazard_X() )

def test_stall_lui_vmh_delay0( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_lui_vmh_delay0.vcd",
                       lui_vmh_delay0() )

def test_stall_lui_vmh_delay5( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_lui_vmh_delay5.vcd",
                       lui_vmh_delay5() )

#---------------------------------------------------------------------------
# 4. parcv1-addu tests
#---------------------------------------------------------------------------

from parcv1_addu import addu_no_hazards
from parcv1_addu import addu_hazard_W
from parcv1_addu import addu_hazard_M
from parcv1_addu import addu_hazard_X
from parcv1_addu import addu_vmh_delay0
from parcv1_addu import addu_vmh_delay5

def test_stall_addu_no_hazards( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_addu_no_hazards.vcd",
                       addu_no_hazards() )

def test_stall_addu_hazard_W( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_addu_hazard_W.vcd",
                       addu_hazard_W() )

def test_stall_addu_hazard_M( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_addu_hazard_M.vcd",
                       addu_hazard_M() )

def test_stall_addu_hazard_X( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_addu_hazard_X.vcd",
                       addu_hazard_X() )

def test_stall_addu_vmh_delay0( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_addu_vmh_delay0.vcd",
                       addu_vmh_delay0() )

def test_stall_addu_vmh_delay5( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_addu_vmh_delay5.vcd",
                       addu_vmh_delay5() )

#---------------------------------------------------------------------------
# 5. parcv1-lw tests
#---------------------------------------------------------------------------

from parcv1_lw import lw_no_hazards
from parcv1_lw import lw_hazard_W
from parcv1_lw import lw_hazard_M
from parcv1_lw import lw_hazard_X
from parcv1_lw import lw_vmh_delay0
from parcv1_lw import lw_vmh_delay5

def test_stall_lw_no_hazards( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_lw_no_hazards.vcd",
                       lw_no_hazards() )

def test_stall_lw_hazard_W( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_lw_hazard_W.vcd",
                       lw_hazard_W() )

def test_stall_lw_hazard_M( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_lw_hazard_M.vcd",
                       lw_hazard_M() )

def test_stall_lw_hazard_X( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_lw_hazard_X.vcd",
                       lw_hazard_X() )

def test_stall_lw_vmh_delay0( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_lw_vmh_delay0.vcd",
                       lw_vmh_delay0() )

def test_stall_lw_vmh_delay5( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_lw_vmh_delay5.vcd",
                       lw_vmh_delay5() )

#---------------------------------------------------------------------------
# 6. parcv1-sw tests
#---------------------------------------------------------------------------

from parcv1_sw import sw_no_hazards
from parcv1_sw import sw_hazard_W
from parcv1_sw import sw_hazard_M
from parcv1_sw import sw_hazard_X
from parcv1_sw import sw_vmh_delay0
from parcv1_sw import sw_vmh_delay5

def test_stall_sw_no_hazards( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_sw_no_hazards.vcd",
                       sw_no_hazards() )

def test_stall_sw_hazard_W( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_sw_hazard_W.vcd",
                       sw_hazard_W() )

def test_stall_sw_hazard_M( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_sw_hazard_M.vcd",
                       sw_hazard_M() )

def test_stall_sw_hazard_X( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_sw_hazard_X.vcd",
                       sw_hazard_X() )

def test_stall_sw_vmh_delay0( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_sw_vmh_delay0.vcd",
                       sw_vmh_delay0() )

def test_stall_sw_vmh_delay5( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_sw_vmh_delay5.vcd",
                       sw_vmh_delay5() )

#---------------------------------------------------------------------------
# 7. parcv1-jal tests
#---------------------------------------------------------------------------

from parcv1_jal import jal_asm
from parcv1_jal import jal_vmh_delay0
from parcv1_jal import jal_vmh_delay5

def test_stall_jal_asm( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_jal.vcd",
                       jal_asm() )

def test_stall_jal_vmh_delay0( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_jal_vmh_delay0.vcd",
                       jal_vmh_delay0() )

def test_stall_jal_vmh_delay5( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_jal_vmh_delay5.vcd",
                       jal_vmh_delay5() )

#---------------------------------------------------------------------------
# 8. parcv1-jr tests
#---------------------------------------------------------------------------

from parcv1_jr import jr_asm
from parcv1_jr import jr_vmh_delay0
from parcv1_jr import jr_vmh_delay5

def test_stall_jr_asm( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_jr.vcd",
                       jr_asm() )

def test_stall_jr_vmh_delay0( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_jr_vmh_delay0.vcd",
                       jr_vmh_delay0() )

def test_stall_jr_vmh_delay5( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_jr_vmh_delay5.vcd",
                       jr_vmh_delay5() )

#---------------------------------------------------------------------------
# 9. parcv1-bne tests
#---------------------------------------------------------------------------

from parcv1_bne import bne_asm
from parcv1_bne import bne_vmh_delay0
from parcv1_bne import bne_vmh_delay5

def test_stall_bne_asm( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_bne.vcd",
                       bne_asm() )

def test_stall_bne_vmh_delay0( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_bne_vmh_delay0.vcd",
                       bne_vmh_delay0() )

def test_stall_bne_vmh_delay5( dump_vcd ):
  run_stall_proc_test( dump_vcd, "stall_bne_vmh_delay5.vcd",
                       bne_vmh_delay5() )


##---------------------------------------------------------------------------
## Assembly Tests - Using Start/End Macros
##---------------------------------------------------------------------------
#def test_bne( dump_vcd ):
#
#  asm_test = ( test_start +
#              """
#              li    $2,  0
#              li    $3,  1
#              bne   $2, $3, 1f
#              jal   2f
#              mtc0  $4, $1
#              nop
#              nop
#              nop
#           1: mtc0  $3, $1
#           2: nop; nop; nop; nop;
#              nop; nop; nop; nop;
#              """
#            + test_end )
#
#  sparse_mem_img = SparseMemoryImage( asm_str = asm_test )
#  run_proc_mgr_test( ParcProc5stStall, dump_vcd,
#                     "test_bne.vcd",
#                     0, sparse_mem_img, 1 )
