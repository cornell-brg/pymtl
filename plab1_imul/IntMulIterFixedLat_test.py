#=========================================================================
# Iterative Fixed-Latency Integer Multiplier Test Suite
#=========================================================================

from pymtl import *
import pmlib


from IntMulIterFixedLat import IntMulIterFixedLat

# We can use the same test harness from the behavioral-level model

from IntMulBL_test import run_imul_test

#-------------------------------------------------------------------------
# IntMulIterFixedLat unit test for small positive * positive
#-------------------------------------------------------------------------

from IntMulBL_test import mul_test_msgs_small_pp

def test_small_pp( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterFixedLat_test_small_pp.vcd",
                 IntMulIterFixedLat, 0, 0, mul_test_msgs_small_pp )

#-------------------------------------------------------------------------
# IntMulIterFixedLat unit test for small negative * positive
#-------------------------------------------------------------------------

from IntMulBL_test import mul_test_msgs_small_np

def test_small_np( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterFixedLat_test_small_np.vcd",
                 IntMulIterFixedLat, 0, 0, mul_test_msgs_small_np )

#-------------------------------------------------------------------------
# IntMulIterFixedLat unit test for small positive * negative
#-------------------------------------------------------------------------

from IntMulBL_test import mul_test_msgs_small_pn

def test_small_pn( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterFixedLat_test_small_pn.vcd",
                 IntMulIterFixedLat, 0, 0, mul_test_msgs_small_pn )

#-------------------------------------------------------------------------
# IntMulIterFixedLat unit test for small negative * negative
#-------------------------------------------------------------------------

from IntMulBL_test import mul_test_msgs_small_nn

def test_small_nn( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterFixedLat_test_small_nn.vcd",
                 IntMulIterFixedLat, 0, 0, mul_test_msgs_small_nn )

#-------------------------------------------------------------------------
# IntMulIterFixedLat unit test for large positive * positive
#-------------------------------------------------------------------------

from IntMulBL_test import mul_test_msgs_large_pp

def test_large_pp( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterFixedLat_test_large_pp.vcd",
                 IntMulIterFixedLat, 0, 0, mul_test_msgs_large_pp )

#-------------------------------------------------------------------------
# IntMulIterFixedLat unit test for large negative * negative
#-------------------------------------------------------------------------

from IntMulBL_test import mul_test_msgs_large_nn

def test_large_nn( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterFixedLat_test_large_nn.vcd",
                 IntMulIterFixedLat, 0, 0, mul_test_msgs_large_nn )

#-------------------------------------------------------------------------
# IntMulIterFixedLat unit test with delay = 50 x 50
#-------------------------------------------------------------------------

from IntMulBL_test import test_msgs_all

def test_delay5x10( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterFixedLat_test_delay50x50.vcd",
                 IntMulIterFixedLat, 50, 50, test_msgs_all )

#-------------------------------------------------------------------------
# IntMulIterFixedLat random testing
#-------------------------------------------------------------------------

from IntMulBL_test import mul_test_msgs_random

def test_random( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterFixedLat_test_random.vcd",
                 IntMulIterFixedLat, 0, 0, mul_test_msgs_random )

def test_random_delay5x10( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterFixedLat_test_random_delay5x10.vcd",
                 IntMulIterFixedLat, 50, 50, mul_test_msgs_random )

