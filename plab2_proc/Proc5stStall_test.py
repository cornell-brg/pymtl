#=========================================================================
# 5-Stage Pipelined Parc Processor with Stalls
#=========================================================================

from pymtl import *
import pmlib

from Proc5stStall import Proc5stStall
from ProcIterParcV1 import ProcIterParcV1
import ParcISA as isa

from ProcIterParcV1_test import *

#-------------------------------------------------------------------------
# addiu
#-------------------------------------------------------------------------

def test_addiu( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_addiu.vcd', Proc5stStall, 0 )
  run_addiu( sim )

def test_addiu_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_addiu_d.vcd', Proc5stStall, 2 )
  run_addiu( sim )

#-------------------------------------------------------------------------
# ori
#-------------------------------------------------------------------------

def test_ori( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_ori.vcd', Proc5stStall, 0 )
  run_ori( sim )

def test_ori_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_ori_d.vcd', Proc5stStall, 2 )
  run_ori( sim )

#-------------------------------------------------------------------------
# lui
#-------------------------------------------------------------------------

def test_lui( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_lui.vcd', Proc5stStall, 0 )
  run_lui( sim )

def test_lui_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_lui_d.vcd', Proc5stStall, 2 )
  run_lui( sim )

#-------------------------------------------------------------------------
# addu
#-------------------------------------------------------------------------

def test_addu( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_addu.vcd', Proc5stStall, 0 )
  run_addu( sim )

def test_addu_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_addu_d.vcd', Proc5stStall, 2 )
  run_addu( sim )

#-------------------------------------------------------------------------
# lw
#-------------------------------------------------------------------------

def test_lw( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_lw.vcd', Proc5stStall, 0 )
  run_lw( sim )

def test_lw_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_lw_d.vcd', Proc5stStall, 2 )
  run_lw( sim )

#-------------------------------------------------------------------------
# sw
#-------------------------------------------------------------------------

def test_sw( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_sw.vcd', Proc5stStall, 0 )
  run_sw( sim )

def test_sw_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_sw_d.vcd', Proc5stStall, 2 )
  run_sw( sim )

#-------------------------------------------------------------------------
# bne
#-------------------------------------------------------------------------

def test_bne( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_bne.vcd', Proc5stStall, 0 )
  run_bne( sim )

def test_bne_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_bne_d.vcd', Proc5stStall, 2 )
  run_bne( sim )

#-------------------------------------------------------------------------
# jal
#-------------------------------------------------------------------------

def test_jal( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_jal.vcd', Proc5stStall, 0 )
  run_jal( sim )

def test_jal_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_jal_d.vcd', Proc5stStall, 2 )
  run_jal( sim )

#-------------------------------------------------------------------------
# jr
#-------------------------------------------------------------------------

def test_jr( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_jr.vcd', Proc5stStall, 0 )
  run_jr( sim )

def test_jr_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_jr_d.vcd', Proc5stStall, 2 )
  run_jr( sim )

#-------------------------------------------------------------------------
# mtc0
#-------------------------------------------------------------------------

def test_mtc0( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_mtc0.vcd', Proc5stStall, 0 )
  run_mtc0( sim )

def test_mtc0_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_mtc0_d.vcd', Proc5stStall, 2 )
  run_mtc0( sim )

