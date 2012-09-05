#=========================================================================
# Iterative Variable Latency Integer Multiplier Test Suite
#=========================================================================
# To test your iterative variable latency integer multiplier, we first
# run all of the tests we ran on the fixed latency implementation (which
# are the same tests we ran on the behavioral-level implementation). Then
# at the end of this test suite, you are supposed to add new tests which
# effectively test the implementation details specific to your variable
# latency multiplier.

from pymtl import *
import pmlib

from IntMulIterVarLat import IntMulIterVarLat

# We can use the same test harness from the behavioral-level model

from IntMulBL_test import run_imul_test

# Helper function to create 32b Bits objects

def B( num ):
  return Bits( 32, num )

#-------------------------------------------------------------------------
# IntMulIterVarLat unit test for small positive * positive
#-------------------------------------------------------------------------

from IntMulBL_test import test_msgs_small_pp

def test_small_pp( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_small_pp.vcd",
                 IntMulIterVarLat, 0, 0, test_msgs_small_pp )

#-------------------------------------------------------------------------
# IntMulIterVarLat unit test for small negative * positive
#-------------------------------------------------------------------------

from IntMulBL_test import test_msgs_small_np

def test_small_np( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_small_np.vcd",
                 IntMulIterVarLat, 0, 0, test_msgs_small_np )

#-------------------------------------------------------------------------
# IntMulIterVarLat unit test for small positive * negative
#-------------------------------------------------------------------------

from IntMulBL_test import test_msgs_small_pn

def test_small_pn( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_small_pn.vcd",
                 IntMulIterVarLat, 0, 0, test_msgs_small_pn )

#-------------------------------------------------------------------------
# IntMulIterVarLat unit test for small negative * negative
#-------------------------------------------------------------------------

from IntMulBL_test import test_msgs_small_nn

def test_small_nn( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_small_nn.vcd",
                 IntMulIterVarLat, 0, 0, test_msgs_small_nn )

#-------------------------------------------------------------------------
# IntMulIterVarLat unit test for large positive * positive
#-------------------------------------------------------------------------

from IntMulBL_test import test_msgs_large_pp

def test_large_pp( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_large_pp.vcd",
                 IntMulIterVarLat, 0, 0, test_msgs_large_pp )

#-------------------------------------------------------------------------
# IntMulIterVarLat unit test for large negative * negative
#-------------------------------------------------------------------------

from IntMulBL_test import test_msgs_large_nn

def test_large_nn( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_large_nn.vcd",
                 IntMulIterVarLat, 0, 0, test_msgs_large_nn )

#-------------------------------------------------------------------------
# IntMulIterVarLat unit test with delay = 50 x 50
#-------------------------------------------------------------------------

from IntMulBL_test import test_msgs_all

def test_delay5x10( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_delay50x50.vcd",
                 IntMulIterVarLat, 50, 50, test_msgs_all )

#-------------------------------------------------------------------------
# IntMulIterVarLat random testing
#-------------------------------------------------------------------------

from IntMulBL_test import test_msgs_random

def test_random( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_random.vcd",
                 IntMulIterVarLat, 0, 0, test_msgs_random )

def test_random_delay5x10( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_random_delay5x10.vcd",
                 IntMulIterVarLat, 50, 50, test_msgs_random )

#-------------------------------------------------------------------------
# Extra tests specifically for variable latency multiplier
#-------------------------------------------------------------------------
# You need to add tests here which effectively test the details of your
# variable latency implementation (i.e., gray box testing). Think
# critically about what each test really tests. Feel free to add extra
# test cases or just put all your tests here in this one test case.

test_msgs_var_lat = [
  #           operand A        operand B           result
  concat([ B( 0x00000002 ), B( 0x00000002 ) ]), B( 0x00000004 ),
]

def test_var_lat( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_var_lat.vcd",
                 IntMulIterVarLat, 0, 0, test_msgs_var_lat )

