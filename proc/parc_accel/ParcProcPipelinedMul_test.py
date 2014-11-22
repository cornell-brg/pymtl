#=========================================================================
# ParcProc5stBypass_test.py
#=========================================================================
# ParcProc5stBypass assembly tests driver

from pymtl                import requires_xcc, requires_vmh
from ..parc.test_runner   import run_proc_test
from ParcProcPipelinedMul import ParcProcPipelinedMulCP2

def run_bypass_proc_test( dump_vcd, test_verilog, vcd_file_name, input_list ):
  run_proc_test( ParcProcPipelinedMulCP2, test_verilog,
                 dump_vcd, vcd_file_name, input_list )

#---------------------------------------------------------------------------
# pipeline_tests
#---------------------------------------------------------------------------
import pytest
from   ..parc.parcv2_mul_pipelined import *
@pytest.mark.parametrize( "asm_test", [
  mul_pipeline_addi_raw,
  mul_pipeline_add_raw,
  mul_pipeline_addi_waw,
  mul_pipeline_add_waw,
  mul_pipeline_fill,
])
@requires_xcc
def test_mul_pipeline( dump_vcd, test_verilog, asm_test ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(), asm_test() )

#---------------------------------------------------------------------------
# 0. bypass logic direct test
#---------------------------------------------------------------------------

from bypass_direct_test import bypass_from_X

@requires_xcc
def test_bypass_direct_from_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       bypass_from_X() )

#---------------------------------------------------------------------------
# 1. parcv1-addiu tests
#---------------------------------------------------------------------------

from ..parc.parcv1_addiu import addiu_no_hazards
from ..parc.parcv1_addiu import addiu_hazard_W
from ..parc.parcv1_addiu import addiu_hazard_M
from ..parc.parcv1_addiu import addiu_hazard_X
from ..parc.parcv1_addiu import addiu_vmh_delay0
from ..parc.parcv1_addiu import addiu_vmh_delay5

@requires_xcc
def test_bypass_addiu_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       addiu_no_hazards() )

@requires_xcc
def test_bypass_addiu_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       addiu_hazard_W() )

@requires_xcc
def test_bypass_addiu_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       addiu_hazard_M() )

@requires_xcc
def test_bypass_addiu_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       addiu_hazard_X() )

@requires_vmh
def test_bypass_addiu_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       addiu_vmh_delay0() )

@requires_vmh
def test_bypass_addiu_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       addiu_vmh_delay5() )

#---------------------------------------------------------------------------
# 2. parcv1-ori tests
#---------------------------------------------------------------------------

from ..parc.parcv1_ori import ori_no_hazards
from ..parc.parcv1_ori import ori_hazard_W
from ..parc.parcv1_ori import ori_hazard_M
from ..parc.parcv1_ori import ori_hazard_X
from ..parc.parcv1_ori import ori_vmh_delay0
from ..parc.parcv1_ori import ori_vmh_delay5

@requires_xcc
def test_bypass_ori_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       ori_no_hazards() )

@requires_xcc
def test_bypass_ori_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       ori_hazard_W() )

@requires_xcc
def test_bypass_ori_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       ori_hazard_M() )

@requires_xcc
def test_bypass_ori_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       ori_hazard_X() )

@requires_vmh
def test_bypass_ori_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       ori_vmh_delay0() )

@requires_vmh
def test_bypass_ori_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       ori_vmh_delay5() )

#---------------------------------------------------------------------------
# 3. parcv1-lui tests
#---------------------------------------------------------------------------

from ..parc.parcv1_lui import lui_no_hazards
from ..parc.parcv1_lui import lui_hazard_W
from ..parc.parcv1_lui import lui_hazard_M
from ..parc.parcv1_lui import lui_hazard_X
from ..parc.parcv1_lui import lui_vmh_delay0
from ..parc.parcv1_lui import lui_vmh_delay5

@requires_xcc
def test_bypass_lui_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lui_no_hazards() )

@requires_xcc
def test_bypass_lui_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lui_hazard_W() )

@requires_xcc
def test_bypass_lui_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lui_hazard_M() )

@requires_xcc
def test_bypass_lui_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lui_hazard_X() )

@requires_vmh
def test_bypass_lui_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lui_vmh_delay0() )

@requires_vmh
def test_bypass_lui_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lui_vmh_delay5() )

#---------------------------------------------------------------------------
# 4. parcv1-addu tests
#---------------------------------------------------------------------------

from ..parc.parcv1_addu import addu_no_hazards
from ..parc.parcv1_addu import addu_hazard_W
from ..parc.parcv1_addu import addu_hazard_M
from ..parc.parcv1_addu import addu_hazard_X
from ..parc.parcv1_addu import addu_vmh_delay0
from ..parc.parcv1_addu import addu_vmh_delay5

@requires_xcc
def test_bypass_addu_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       addu_no_hazards() )

@requires_xcc
def test_bypass_addu_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       addu_hazard_W() )

@requires_xcc
def test_bypass_addu_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       addu_hazard_M() )

@requires_xcc
def test_bypass_addu_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       addu_hazard_X() )

@requires_vmh
def test_bypass_addu_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       addu_vmh_delay0() )

@requires_vmh
def test_bypass_addu_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       addu_vmh_delay5() )

#---------------------------------------------------------------------------
# 5. parcv1-lw tests
#---------------------------------------------------------------------------

from ..parc.parcv1_lw import lw_no_hazards
from ..parc.parcv1_lw import lw_hazard_W
from ..parc.parcv1_lw import lw_hazard_M
from ..parc.parcv1_lw import lw_hazard_X
from ..parc.parcv1_lw import lw_vmh_delay0
from ..parc.parcv1_lw import lw_vmh_delay5

@requires_xcc
def test_bypass_lw_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lw_no_hazards() )

@requires_xcc
def test_bypass_lw_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lw_hazard_W() )

@requires_xcc
def test_bypass_lw_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lw_hazard_M() )

@requires_xcc
def test_bypass_lw_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lw_hazard_X() )

@requires_vmh
def test_bypass_lw_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lw_vmh_delay0() )

@requires_vmh
def test_bypass_lw_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lw_vmh_delay5() )

#---------------------------------------------------------------------------
# 6. parcv1-sw tests
#---------------------------------------------------------------------------

from ..parc.parcv1_sw import sw_no_hazards
from ..parc.parcv1_sw import sw_hazard_W
from ..parc.parcv1_sw import sw_hazard_M
from ..parc.parcv1_sw import sw_hazard_X
from ..parc.parcv1_sw import sw_vmh_delay0
from ..parc.parcv1_sw import sw_vmh_delay5

@requires_xcc
def test_bypass_sw_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sw_no_hazards() )

@requires_xcc
def test_bypass_sw_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sw_hazard_W() )

@requires_xcc
def test_bypass_sw_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sw_hazard_M() )

@requires_xcc
def test_bypass_sw_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sw_hazard_X() )

@requires_vmh
def test_bypass_sw_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sw_vmh_delay0() )

@requires_vmh
def test_bypass_sw_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sw_vmh_delay5() )

#---------------------------------------------------------------------------
# 7. parcv1-jal tests
#---------------------------------------------------------------------------

from ..parc.parcv1_jal import jal_asm
from ..parc.parcv1_jal import jal_vmh_delay0
from ..parc.parcv1_jal import jal_vmh_delay5

@requires_xcc
def test_bypass_jal_asm( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       jal_asm() )

@requires_vmh
def test_bypass_jal_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       jal_vmh_delay0() )

@requires_vmh
def test_bypass_jal_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       jal_vmh_delay5() )

#---------------------------------------------------------------------------
# 8. parcv1-jr tests
#---------------------------------------------------------------------------

from ..parc.parcv1_jr import jr_asm
from ..parc.parcv1_jr import jr_vmh_delay0
from ..parc.parcv1_jr import jr_vmh_delay5

@requires_xcc
def test_bypass_jr_asm( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       jr_asm() )

@requires_vmh
def test_bypass_jr_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       jr_vmh_delay0() )

@requires_vmh
def test_bypass_jr_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       jr_vmh_delay5() )

#---------------------------------------------------------------------------
# 9. parcv1-bne tests
#---------------------------------------------------------------------------

from ..parc.parcv1_bne import bne_asm
from ..parc.parcv1_bne import bne_vmh_delay0
from ..parc.parcv1_bne import bne_vmh_delay5

@requires_xcc
def test_bypass_bne_asm( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       bne_asm() )

@requires_vmh
def test_bypass_bne_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       bne_vmh_delay0() )

@requires_vmh
def test_bypass_bne_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       bne_vmh_delay5() )

#---------------------------------------------------------------------------
# 10. parcv2-andi tests
#---------------------------------------------------------------------------

from ..parc.parcv2_andi import andi_no_hazards
from ..parc.parcv2_andi import andi_hazard_W
from ..parc.parcv2_andi import andi_hazard_M
from ..parc.parcv2_andi import andi_hazard_X
from ..parc.parcv2_andi import andi_vmh_delay0
from ..parc.parcv2_andi import andi_vmh_delay5

@requires_xcc
def test_bypass_andi_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       andi_no_hazards() )

@requires_xcc
def test_bypass_andi_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       andi_hazard_W() )

@requires_xcc
def test_bypass_andi_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       andi_hazard_M() )

@requires_xcc
def test_bypass_andi_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       andi_hazard_X() )

@requires_vmh
def test_bypass_andi_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       andi_vmh_delay0() )

@requires_vmh
def test_bypass_andi_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       andi_vmh_delay5() )

#---------------------------------------------------------------------------
# 11. parcv2-xori tests
#---------------------------------------------------------------------------

from ..parc.parcv2_xori import xori_no_hazards
from ..parc.parcv2_xori import xori_hazard_W
from ..parc.parcv2_xori import xori_hazard_M
from ..parc.parcv2_xori import xori_hazard_X
from ..parc.parcv2_xori import xori_vmh_delay0
from ..parc.parcv2_xori import xori_vmh_delay5

@requires_xcc
def test_bypass_xori_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       xori_no_hazards() )

@requires_xcc
def test_bypass_xori_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       xori_hazard_W() )

@requires_xcc
def test_bypass_xori_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       xori_hazard_M() )

@requires_xcc
def test_bypass_xori_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       xori_hazard_X() )

@requires_vmh
def test_bypass_xori_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       xori_vmh_delay0() )

@requires_vmh
def test_bypass_xori_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       xori_vmh_delay5() )

#---------------------------------------------------------------------------
# 12. parcv2-slti tests
#---------------------------------------------------------------------------

from ..parc.parcv2_slti import slti_no_hazards
from ..parc.parcv2_slti import slti_hazard_W
from ..parc.parcv2_slti import slti_hazard_M
from ..parc.parcv2_slti import slti_hazard_X
from ..parc.parcv2_slti import slti_vmh_delay0
from ..parc.parcv2_slti import slti_vmh_delay5

@requires_xcc
def test_bypass_slti_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       slti_no_hazards() )

@requires_xcc
def test_bypass_slti_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       slti_hazard_W() )

@requires_xcc
def test_bypass_slti_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       slti_hazard_M() )

@requires_xcc
def test_bypass_slti_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       slti_hazard_X() )

@requires_vmh
def test_bypass_slti_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       slti_vmh_delay0() )

@requires_vmh
def test_bypass_slti_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       slti_vmh_delay5() )

#---------------------------------------------------------------------------
# 13. parcv2-sltiu tests
#---------------------------------------------------------------------------

from ..parc.parcv2_sltiu import sltiu_no_hazards
from ..parc.parcv2_sltiu import sltiu_hazard_W
from ..parc.parcv2_sltiu import sltiu_hazard_M
from ..parc.parcv2_sltiu import sltiu_hazard_X
from ..parc.parcv2_sltiu import sltiu_vmh_delay0
from ..parc.parcv2_sltiu import sltiu_vmh_delay5

@requires_xcc
def test_bypass_sltiu_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sltiu_no_hazards() )

@requires_xcc
def test_bypass_sltiu_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sltiu_hazard_W() )

@requires_xcc
def test_bypass_sltiu_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sltiu_hazard_M() )

@requires_xcc
def test_bypass_sltiu_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sltiu_hazard_X() )

@requires_vmh
def test_bypass_sltiu_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sltiu_vmh_delay0() )

@requires_vmh
def test_bypass_sltiu_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sltiu_vmh_delay5() )

#---------------------------------------------------------------------------
# 14. parcv2-sll tests
#---------------------------------------------------------------------------

from ..parc.parcv2_sll import sll_no_hazards
from ..parc.parcv2_sll import sll_hazard_W
from ..parc.parcv2_sll import sll_hazard_M
from ..parc.parcv2_sll import sll_hazard_X
from ..parc.parcv2_sll import sll_vmh_delay0
from ..parc.parcv2_sll import sll_vmh_delay5

@requires_xcc
def test_bypass_sll_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sll_no_hazards() )

@requires_xcc
def test_bypass_sll_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sll_hazard_W() )

@requires_xcc
def test_bypass_sll_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sll_hazard_M() )

@requires_xcc
def test_bypass_sll_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sll_hazard_X() )

@requires_vmh
def test_bypass_sll_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sll_vmh_delay0() )

@requires_vmh
def test_bypass_sll_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sll_vmh_delay5() )

#---------------------------------------------------------------------------
# 15. parcv2-srl tests
#---------------------------------------------------------------------------

from ..parc.parcv2_srl import srl_no_hazards
from ..parc.parcv2_srl import srl_hazard_W
from ..parc.parcv2_srl import srl_hazard_M
from ..parc.parcv2_srl import srl_hazard_X
from ..parc.parcv2_srl import srl_vmh_delay0
from ..parc.parcv2_srl import srl_vmh_delay5

@requires_xcc
def test_bypass_srl_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srl_no_hazards() )

@requires_xcc
def test_bypass_srl_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srl_hazard_W() )

@requires_xcc
def test_bypass_srl_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srl_hazard_M() )

@requires_xcc
def test_bypass_srl_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srl_hazard_X() )

@requires_vmh
def test_bypass_srl_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srl_vmh_delay0() )

@requires_vmh
def test_bypass_srl_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srl_vmh_delay5() )

#---------------------------------------------------------------------------
# 16. parcv2-sra tests
#---------------------------------------------------------------------------

from ..parc.parcv2_sra import sra_no_hazards
from ..parc.parcv2_sra import sra_hazard_W
from ..parc.parcv2_sra import sra_hazard_M
from ..parc.parcv2_sra import sra_hazard_X
from ..parc.parcv2_sra import sra_vmh_delay0
from ..parc.parcv2_sra import sra_vmh_delay5

@requires_xcc
def test_bypass_sra_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sra_no_hazards() )

@requires_xcc
def test_bypass_sra_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sra_hazard_W() )

@requires_xcc
def test_bypass_sra_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sra_hazard_M() )

@requires_xcc
def test_bypass_sra_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sra_hazard_X() )

@requires_vmh
def test_bypass_sra_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sra_vmh_delay0() )

@requires_vmh
def test_bypass_sra_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sra_vmh_delay5() )

#---------------------------------------------------------------------------
# 17. parcv2-sllv tests
#---------------------------------------------------------------------------

from ..parc.parcv2_sllv import sllv_no_hazards
from ..parc.parcv2_sllv import sllv_hazard_W
from ..parc.parcv2_sllv import sllv_hazard_M
from ..parc.parcv2_sllv import sllv_hazard_X
from ..parc.parcv2_sllv import sllv_vmh_delay0
from ..parc.parcv2_sllv import sllv_vmh_delay5

@requires_xcc
def test_bypass_sllv_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sllv_no_hazards() )

@requires_xcc
def test_bypass_sllv_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sllv_hazard_W() )

@requires_xcc
def test_bypass_sllv_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sllv_hazard_M() )

@requires_xcc
def test_bypass_sllv_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sllv_hazard_X() )

@requires_vmh
def test_bypass_sllv_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sllv_vmh_delay0() )

@requires_vmh
def test_bypass_sllv_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sllv_vmh_delay5() )

#---------------------------------------------------------------------------
# 18. parcv2-srlv tests
#---------------------------------------------------------------------------

from ..parc.parcv2_srlv import srlv_no_hazards
from ..parc.parcv2_srlv import srlv_hazard_W
from ..parc.parcv2_srlv import srlv_hazard_M
from ..parc.parcv2_srlv import srlv_hazard_X
from ..parc.parcv2_srlv import srlv_vmh_delay0
from ..parc.parcv2_srlv import srlv_vmh_delay5

@requires_xcc
def test_bypass_srlv_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srlv_no_hazards() )

@requires_xcc
def test_bypass_srlv_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srlv_hazard_W() )

@requires_xcc
def test_bypass_srlv_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srlv_hazard_M() )

@requires_xcc
def test_bypass_srlv_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srlv_hazard_X() )

@requires_vmh
def test_bypass_srlv_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srlv_vmh_delay0() )

@requires_vmh
def test_bypass_srlv_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srlv_vmh_delay5() )

#---------------------------------------------------------------------------
# 19. parcv2-srav tests
#---------------------------------------------------------------------------

from ..parc.parcv2_srav import srav_no_hazards
from ..parc.parcv2_srav import srav_hazard_W
from ..parc.parcv2_srav import srav_hazard_M
from ..parc.parcv2_srav import srav_hazard_X
from ..parc.parcv2_srav import srav_vmh_delay0
from ..parc.parcv2_srav import srav_vmh_delay5

@requires_xcc
def test_bypass_srav_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srav_no_hazards() )

@requires_xcc
def test_bypass_srav_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srav_hazard_W() )

@requires_xcc
def test_bypass_srav_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srav_hazard_M() )

@requires_xcc
def test_bypass_srav_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srav_hazard_X() )

@requires_vmh
def test_bypass_srav_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srav_vmh_delay0() )

@requires_vmh
def test_bypass_srav_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       srav_vmh_delay5() )

#---------------------------------------------------------------------------
# 20. parcv2-subu tests
#---------------------------------------------------------------------------

from ..parc.parcv2_subu import subu_no_hazards
from ..parc.parcv2_subu import subu_hazard_W
from ..parc.parcv2_subu import subu_hazard_M
from ..parc.parcv2_subu import subu_hazard_X
from ..parc.parcv2_subu import subu_vmh_delay0
from ..parc.parcv2_subu import subu_vmh_delay5

@requires_xcc
def test_bypass_subu_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       subu_no_hazards() )

@requires_xcc
def test_bypass_subu_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       subu_hazard_W() )

@requires_xcc
def test_bypass_subu_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       subu_hazard_M() )

@requires_xcc
def test_bypass_subu_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       subu_hazard_X() )

@requires_vmh
def test_bypass_subu_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       subu_vmh_delay0() )

@requires_vmh
def test_bypass_subu_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       subu_vmh_delay5() )

#---------------------------------------------------------------------------
# 21. parcv2-and tests
#---------------------------------------------------------------------------

from ..parc.parcv2_and import and_no_hazards
from ..parc.parcv2_and import and_hazard_W
from ..parc.parcv2_and import and_hazard_M
from ..parc.parcv2_and import and_hazard_X
from ..parc.parcv2_and import and_vmh_delay0
from ..parc.parcv2_and import and_vmh_delay5

@requires_xcc
def test_bypass_and_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       and_no_hazards() )

@requires_xcc
def test_bypass_and_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       and_hazard_W() )

@requires_xcc
def test_bypass_and_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       and_hazard_M() )

@requires_xcc
def test_bypass_and_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       and_hazard_X() )

@requires_vmh
def test_bypass_and_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       and_vmh_delay0() )

@requires_vmh
def test_bypass_and_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       and_vmh_delay5() )

#---------------------------------------------------------------------------
# 22. parcv2-or tests
#---------------------------------------------------------------------------

from ..parc.parcv2_or import or_no_hazards
from ..parc.parcv2_or import or_hazard_W
from ..parc.parcv2_or import or_hazard_M
from ..parc.parcv2_or import or_hazard_X
from ..parc.parcv2_or import or_vmh_delay0
from ..parc.parcv2_or import or_vmh_delay5

@requires_xcc
def test_bypass_or_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       or_no_hazards() )

@requires_xcc
def test_bypass_or_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       or_hazard_W() )

@requires_xcc
def test_bypass_or_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       or_hazard_M() )

@requires_xcc
def test_bypass_or_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       or_hazard_X() )

@requires_vmh
def test_bypass_or_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       or_vmh_delay0() )

@requires_vmh
def test_bypass_or_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       or_vmh_delay5() )

#---------------------------------------------------------------------------
# 23. parcv2-xor tests
#---------------------------------------------------------------------------

from ..parc.parcv2_xor import xor_no_hazards
from ..parc.parcv2_xor import xor_hazard_W
from ..parc.parcv2_xor import xor_hazard_M
from ..parc.parcv2_xor import xor_hazard_X
from ..parc.parcv2_xor import xor_vmh_delay0
from ..parc.parcv2_xor import xor_vmh_delay5

@requires_xcc
def test_bypass_xor_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       xor_no_hazards() )

@requires_xcc
def test_bypass_xor_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       xor_hazard_W() )

@requires_xcc
def test_bypass_xor_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       xor_hazard_M() )

@requires_xcc
def test_bypass_xor_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       xor_hazard_X() )

@requires_vmh
def test_bypass_xor_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       xor_vmh_delay0() )

@requires_vmh
def test_bypass_xor_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       xor_vmh_delay5() )

#---------------------------------------------------------------------------
# 24. parcv2-nor tests
#---------------------------------------------------------------------------

from ..parc.parcv2_nor import nor_no_hazards
from ..parc.parcv2_nor import nor_hazard_W
from ..parc.parcv2_nor import nor_hazard_M
from ..parc.parcv2_nor import nor_hazard_X
from ..parc.parcv2_nor import nor_vmh_delay0
from ..parc.parcv2_nor import nor_vmh_delay5

@requires_xcc
def test_bypass_nor_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       nor_no_hazards() )

@requires_xcc
def test_bypass_nor_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       nor_hazard_W() )

@requires_xcc
def test_bypass_nor_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       nor_hazard_M() )

@requires_xcc
def test_bypass_nor_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       nor_hazard_X() )

@requires_vmh
def test_bypass_nor_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       nor_vmh_delay0() )

@requires_vmh
def test_bypass_nor_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       nor_vmh_delay5() )

#---------------------------------------------------------------------------
# 25. parcv2-slt tests
#---------------------------------------------------------------------------

from ..parc.parcv2_slt import slt_no_hazards
from ..parc.parcv2_slt import slt_hazard_W
from ..parc.parcv2_slt import slt_hazard_M
from ..parc.parcv2_slt import slt_hazard_X
from ..parc.parcv2_slt import slt_vmh_delay0
from ..parc.parcv2_slt import slt_vmh_delay5

@requires_xcc
def test_bypass_slt_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       slt_no_hazards() )

@requires_xcc
def test_bypass_slt_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       slt_hazard_W() )

@requires_xcc
def test_bypass_slt_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       slt_hazard_M() )

@requires_xcc
def test_bypass_slt_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       slt_hazard_X() )

@requires_vmh
def test_bypass_slt_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       slt_vmh_delay0() )

@requires_vmh
def test_bypass_slt_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       slt_vmh_delay5() )

#---------------------------------------------------------------------------
# 26. parcv2-sltu tests
#---------------------------------------------------------------------------

from ..parc.parcv2_sltu import sltu_no_hazards
from ..parc.parcv2_sltu import sltu_hazard_W
from ..parc.parcv2_sltu import sltu_hazard_M
from ..parc.parcv2_sltu import sltu_hazard_X
from ..parc.parcv2_sltu import sltu_vmh_delay0
from ..parc.parcv2_sltu import sltu_vmh_delay5

@requires_xcc
def test_bypass_sltu_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sltu_no_hazards() )

@requires_xcc
def test_bypass_sltu_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sltu_hazard_W() )

@requires_xcc
def test_bypass_sltu_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sltu_hazard_M() )

@requires_xcc
def test_bypass_sltu_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sltu_hazard_X() )

@requires_vmh
def test_bypass_sltu_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sltu_vmh_delay0() )

@requires_vmh
def test_bypass_sltu_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sltu_vmh_delay5() )

#---------------------------------------------------------------------------
# 27. parcv2-mul tests
#---------------------------------------------------------------------------

from ..parc.parcv2_mul import mul_no_hazards
from ..parc.parcv2_mul import mul_hazard_W
from ..parc.parcv2_mul import mul_hazard_M
from ..parc.parcv2_mul import mul_hazard_X
from ..parc.parcv2_mul import mul_vmh_delay0
from ..parc.parcv2_mul import mul_vmh_delay5

@requires_xcc
def test_bypass_mul_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       mul_no_hazards() )

@requires_xcc
def test_bypass_mul_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       mul_hazard_W() )

@requires_xcc
def test_bypass_mul_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       mul_hazard_M() )

@requires_xcc
def test_bypass_mul_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       mul_hazard_X() )

@requires_vmh
def test_bypass_mul_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       mul_vmh_delay0() )

@requires_vmh
def test_bypass_mul_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       mul_vmh_delay5() )

#---------------------------------------------------------------------------
# 28. parcv2-div tests
#---------------------------------------------------------------------------

from ..parc.parcv2_div import div_no_hazards
from ..parc.parcv2_div import div_hazard_W
from ..parc.parcv2_div import div_hazard_M
from ..parc.parcv2_div import div_hazard_X
from ..parc.parcv2_div import div_vmh_delay0
from ..parc.parcv2_div import div_vmh_delay5

@requires_xcc
def test_bypass_div_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       div_no_hazards() )

@requires_xcc
def test_bypass_div_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       div_hazard_W() )

@requires_xcc
def test_bypass_div_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       div_hazard_M() )

@requires_xcc
def test_bypass_div_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       div_hazard_X() )

@requires_vmh
def test_bypass_div_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       div_vmh_delay0() )

@requires_vmh
def test_bypass_div_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       div_vmh_delay5() )

#---------------------------------------------------------------------------
# 29. parcv2-divu tests
#---------------------------------------------------------------------------

from ..parc.parcv2_divu import divu_no_hazards
from ..parc.parcv2_divu import divu_hazard_W
from ..parc.parcv2_divu import divu_hazard_M
from ..parc.parcv2_divu import divu_hazard_X
from ..parc.parcv2_divu import divu_vmh_delay0
from ..parc.parcv2_divu import divu_vmh_delay5

@requires_xcc
def test_bypass_divu_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       divu_no_hazards() )

@requires_xcc
def test_bypass_divu_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       divu_hazard_W() )

@requires_xcc
def test_bypass_divu_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       divu_hazard_M() )

@requires_xcc
def test_bypass_divu_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       divu_hazard_X() )

@requires_vmh
def test_bypass_divu_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       divu_vmh_delay0() )

@requires_vmh
def test_bypass_divu_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       divu_vmh_delay5() )

#---------------------------------------------------------------------------
# 30. parcv2-rem tests
#---------------------------------------------------------------------------

from ..parc.parcv2_rem import rem_no_hazards
from ..parc.parcv2_rem import rem_hazard_W
from ..parc.parcv2_rem import rem_hazard_M
from ..parc.parcv2_rem import rem_hazard_X
from ..parc.parcv2_rem import rem_vmh_delay0
from ..parc.parcv2_rem import rem_vmh_delay5

@requires_xcc
def test_bypass_rem_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       rem_no_hazards() )

@requires_xcc
def test_bypass_rem_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       rem_hazard_W() )

@requires_xcc
def test_bypass_rem_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       rem_hazard_M() )

@requires_xcc
def test_bypass_rem_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       rem_hazard_X() )

@requires_vmh
def test_bypass_rem_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       rem_vmh_delay0() )

@requires_vmh
def test_bypass_rem_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       rem_vmh_delay5() )

#---------------------------------------------------------------------------
# 31. parcv2-remu tests
#---------------------------------------------------------------------------

from ..parc.parcv2_remu import remu_no_hazards
from ..parc.parcv2_remu import remu_hazard_W
from ..parc.parcv2_remu import remu_hazard_M
from ..parc.parcv2_remu import remu_hazard_X
from ..parc.parcv2_remu import remu_vmh_delay0
from ..parc.parcv2_remu import remu_vmh_delay5

@requires_xcc
def test_bypass_remu_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       remu_no_hazards() )

@requires_xcc
def test_bypass_remu_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       remu_hazard_W() )

@requires_xcc
def test_bypass_remu_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       remu_hazard_M() )

@requires_xcc
def test_bypass_remu_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       remu_hazard_X() )

@requires_vmh
def test_bypass_remu_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       remu_vmh_delay0() )

@requires_vmh
def test_bypass_remu_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       remu_vmh_delay5() )

#---------------------------------------------------------------------------
# 32. parcv2-lb tests
#---------------------------------------------------------------------------

from ..parc.parcv2_lb import lb_no_hazards
from ..parc.parcv2_lb import lb_hazard_W
from ..parc.parcv2_lb import lb_hazard_M
from ..parc.parcv2_lb import lb_hazard_X
from ..parc.parcv2_lb import lb_vmh_delay0
from ..parc.parcv2_lb import lb_vmh_delay5

@requires_xcc
def test_bypass_lb_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lb_no_hazards() )

@requires_xcc
def test_bypass_lb_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lb_hazard_W() )

@requires_xcc
def test_bypass_lb_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lb_hazard_M() )

@requires_xcc
def test_bypass_lb_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lb_hazard_X() )

@requires_vmh
def test_bypass_lb_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lb_vmh_delay0() )

@requires_vmh
def test_bypass_lb_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lb_vmh_delay5() )

#---------------------------------------------------------------------------
# 33. parcv2-lbu tests
#---------------------------------------------------------------------------

from ..parc.parcv2_lbu import lbu_no_hazards
from ..parc.parcv2_lbu import lbu_hazard_W
from ..parc.parcv2_lbu import lbu_hazard_M
from ..parc.parcv2_lbu import lbu_hazard_X
from ..parc.parcv2_lbu import lbu_vmh_delay0
from ..parc.parcv2_lbu import lbu_vmh_delay5

@requires_xcc
def test_bypass_lbu_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lbu_no_hazards() )

@requires_xcc
def test_bypass_lbu_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lbu_hazard_W() )

@requires_xcc
def test_bypass_lbu_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lbu_hazard_M() )

@requires_xcc
def test_bypass_lbu_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lbu_hazard_X() )

@requires_vmh
def test_bypass_lbu_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lbu_vmh_delay0() )

@requires_vmh
def test_bypass_lbu_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lbu_vmh_delay5() )

#---------------------------------------------------------------------------
# 34. parcv2-lh tests
#---------------------------------------------------------------------------

from ..parc.parcv2_lh import lh_no_hazards
from ..parc.parcv2_lh import lh_hazard_W
from ..parc.parcv2_lh import lh_hazard_M
from ..parc.parcv2_lh import lh_hazard_X
from ..parc.parcv2_lh import lh_vmh_delay0
from ..parc.parcv2_lh import lh_vmh_delay5

@requires_xcc
def test_bypass_lh_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lh_no_hazards() )

@requires_xcc
def test_bypass_lh_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lh_hazard_W() )

@requires_xcc
def test_bypass_lh_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lh_hazard_M() )

@requires_xcc
def test_bypass_lh_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lh_hazard_X() )

@requires_vmh
def test_bypass_lh_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lh_vmh_delay0() )

@requires_vmh
def test_bypass_lh_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lh_vmh_delay5() )

#---------------------------------------------------------------------------
# 35. parcv2-lhu tests
#---------------------------------------------------------------------------

from ..parc.parcv2_lhu import lhu_no_hazards
from ..parc.parcv2_lhu import lhu_hazard_W
from ..parc.parcv2_lhu import lhu_hazard_M
from ..parc.parcv2_lhu import lhu_hazard_X
from ..parc.parcv2_lhu import lhu_vmh_delay0
from ..parc.parcv2_lhu import lhu_vmh_delay5

@requires_xcc
def test_bypass_lhu_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lhu_no_hazards() )

@requires_xcc
def test_bypass_lhu_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lhu_hazard_W() )

@requires_xcc
def test_bypass_lhu_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lhu_hazard_M() )

@requires_xcc
def test_bypass_lhu_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lhu_hazard_X() )

@requires_vmh
def test_bypass_lhu_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lhu_vmh_delay0() )

@requires_vmh
def test_bypass_lhu_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       lhu_vmh_delay5() )

#---------------------------------------------------------------------------
# 36. parcv2-sb tests
#---------------------------------------------------------------------------

from ..parc.parcv2_sb import sb_no_hazards
from ..parc.parcv2_sb import sb_hazard_W
from ..parc.parcv2_sb import sb_hazard_M
from ..parc.parcv2_sb import sb_hazard_X
from ..parc.parcv2_sb import sb_vmh_delay0
from ..parc.parcv2_sb import sb_vmh_delay5

@requires_xcc
def test_bypass_sb_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sb_no_hazards() )

@requires_xcc
def test_bypass_sb_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sb_hazard_W() )

@requires_xcc
def test_bypass_sb_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sb_hazard_M() )

@requires_xcc
def test_bypass_sb_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sb_hazard_X() )

@requires_vmh
def test_bypass_sb_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sb_vmh_delay0() )

@requires_vmh
def test_bypass_sb_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sb_vmh_delay5() )

#---------------------------------------------------------------------------
# 37. parcv2-sh tests
#---------------------------------------------------------------------------

from ..parc.parcv2_sh import sh_no_hazards
from ..parc.parcv2_sh import sh_hazard_W
from ..parc.parcv2_sh import sh_hazard_M
from ..parc.parcv2_sh import sh_hazard_X
from ..parc.parcv2_sh import sh_vmh_delay0
from ..parc.parcv2_sh import sh_vmh_delay5

@requires_xcc
def test_bypass_sh_no_hazards( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sh_no_hazards() )

@requires_xcc
def test_bypass_sh_hazard_W( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sh_hazard_W() )

@requires_xcc
def test_bypass_sh_hazard_M( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sh_hazard_M() )

@requires_xcc
def test_bypass_sh_hazard_X( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sh_hazard_X() )

@requires_vmh
def test_bypass_sh_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sh_vmh_delay0() )

@requires_vmh
def test_bypass_sh_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       sh_vmh_delay5() )

#---------------------------------------------------------------------------
# 38. parcv2-j tests
#---------------------------------------------------------------------------

from ..parc.parcv2_j import j_asm
from ..parc.parcv2_j import j_vmh_delay0
from ..parc.parcv2_j import j_vmh_delay5

@requires_xcc
def test_bypass_j_asm( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       j_asm() )

@requires_vmh
@requires_xcc
def test_bypass_j_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       j_vmh_delay0() )

@requires_vmh
@requires_xcc
def test_bypass_j_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       j_vmh_delay5() )

#---------------------------------------------------------------------------
# 39. parcv2-jalr tests
#---------------------------------------------------------------------------

from ..parc.parcv2_jalr import jalr_asm
from ..parc.parcv2_jalr import jalr_vmh_delay0
from ..parc.parcv2_jalr import jalr_vmh_delay5

@requires_xcc
def test_bypass_jalr_asm( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       jalr_asm() )

@requires_vmh
def test_bypass_jalr_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       jalr_vmh_delay0() )

@requires_vmh
def test_bypass_jalr_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       jalr_vmh_delay5() )

#---------------------------------------------------------------------------
# 40. parcv2-beq tests
#---------------------------------------------------------------------------

from ..parc.parcv2_beq import beq_asm
from ..parc.parcv2_beq import beq_vmh_delay0
from ..parc.parcv2_beq import beq_vmh_delay5

@requires_xcc
def test_bypass_beq_asm( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       beq_asm() )

@requires_vmh
def test_bypass_beq_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       beq_vmh_delay0() )

@requires_vmh
def test_bypass_beq_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       beq_vmh_delay5() )

#---------------------------------------------------------------------------
# 41. parcv2-blez tests
#---------------------------------------------------------------------------

from ..parc.parcv2_blez import blez_asm
from ..parc.parcv2_blez import blez_vmh_delay0
from ..parc.parcv2_blez import blez_vmh_delay5

@requires_xcc
def test_bypass_blez_asm( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       blez_asm() )

@requires_vmh
def test_bypass_blez_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       blez_vmh_delay0() )

@requires_vmh
def test_bypass_blez_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       blez_vmh_delay5() )

#---------------------------------------------------------------------------
# 42. parcv2-bgtz tests
#---------------------------------------------------------------------------

from ..parc.parcv2_bgtz import bgtz_asm
from ..parc.parcv2_bgtz import bgtz_vmh_delay0
from ..parc.parcv2_bgtz import bgtz_vmh_delay5

@requires_xcc
def test_bypass_bgtz_asm( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       bgtz_asm() )

@requires_vmh
def test_bypass_bgtz_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       bgtz_vmh_delay0() )

@requires_vmh
def test_bypass_bgtz_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       bgtz_vmh_delay5() )

#---------------------------------------------------------------------------
# 43. parcv2-bltz tests
#---------------------------------------------------------------------------

from ..parc.parcv2_bltz import bltz_asm
from ..parc.parcv2_bltz import bltz_vmh_delay0
from ..parc.parcv2_bltz import bltz_vmh_delay5

@requires_xcc
def test_bypass_bltz_asm( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       bltz_asm() )

@requires_vmh
def test_bypass_bltz_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       bltz_vmh_delay0() )

@requires_vmh
def test_bypass_bltz_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       bltz_vmh_delay5() )

#---------------------------------------------------------------------------
# 44. parcv2-bgez tests
#---------------------------------------------------------------------------

from ..parc.parcv2_bgez import bgez_asm
from ..parc.parcv2_bgez import bgez_vmh_delay0
from ..parc.parcv2_bgez import bgez_vmh_delay5

@requires_xcc
def test_bypass_bgez_asm( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       bgez_asm() )

@requires_vmh
def test_bypass_bgez_vmh_delay0( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       bgez_vmh_delay0() )

@requires_vmh
def test_bypass_bgez_vmh_delay5( dump_vcd, test_verilog ):
  run_bypass_proc_test( dump_vcd, test_verilog, get_vcd_filename(),
                       bgez_vmh_delay5() )

