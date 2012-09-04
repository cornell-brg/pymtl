#=========================================================================
# Iterative Fixed-Latency Integer Multiplier Test Suite
#=========================================================================

from pymtl import *
import pmlib

from IntMulIterFixedLat import IntMulIterFixedLat

# We can use the same test harness from the  model

from IntMulBL_test import run_imul_test

#-------------------------------------------------------------------------
# IntMulIterFixedLat unit test for small positive * positive
#-------------------------------------------------------------------------

from IntMulBL_test import test_msgs_small_pp

def test_small_pp( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterFixedLat_test_small_pp.vcd",
                 IntMulIterFixedLat, 0, 0, test_msgs_small_pp )

#-------------------------------------------------------------------------
# IntMulIterFixedLat unit test for small negative * positive
#-------------------------------------------------------------------------

from IntMulBL_test import test_msgs_small_np

def test_small_np( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterFixedLat_test_small_np.vcd",
                 IntMulIterFixedLat, 0, 0, test_msgs_small_np )

#-------------------------------------------------------------------------
# IntMulIterFixedLat unit test with delay = 50 x 50
#-------------------------------------------------------------------------

def test_small_pp_delay5x10( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterFixedLat_test_small_pp_delay50x50.vcd",
                 IntMulIterFixedLat, 50, 50, test_msgs_small_pp )

def test_small_np_delay5x10( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterFixedLat_test_small_np_delay5x10.vcd",
                 IntMulIterFixedLat, 50, 50, test_msgs_small_np )

