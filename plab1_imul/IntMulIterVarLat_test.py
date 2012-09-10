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

#-------------------------------------------------------------------------
# IntMulIterVarLat trailing zores (TZ) testing
#-------------------------------------------------------------------------

test_msgs_var_lat_tz = [
  #           operand A        operand B           result
  concat([ B( 0x00000002 ), B( 0x00000000 ) ]), B( 0x00000000 ),
  concat([ B( 0xffffffff ), B( 0x00000000 ) ]), B( 0x00000000 ),
  concat([ B( 0x00000002 ), B( 0x00000001 ) ]), B( 0x00000002 ),
  concat([ B( 0xffffffff ), B( 0x00000001 ) ]), B( 0xffffffff ),
  concat([ B( 0x00000002 ), B( 0x00000002 ) ]), B( 0x00000004 ),
  concat([ B( 0xffffffff ), B( 0x00000002 ) ]), B( 0xfffffffe ),
  concat([ B( 0x00000002 ), B( 0x00000003 ) ]), B( 0x00000006 ),
  concat([ B( 0xffffffff ), B( 0x00000003 ) ]), B( 0xfffffffd ),
  concat([ B( 0x00000002 ), B( 0x00000004 ) ]), B( 0x00000008 ),
  concat([ B( 0xffffffff ), B( 0x00000004 ) ]), B( 0xfffffffc ),
  concat([ B( 0x00000002 ), B( 0x00000005 ) ]), B( 0x0000000a ),
  concat([ B( 0xffffffff ), B( 0x00000005 ) ]), B( 0xfffffffb ),
  concat([ B( 0x00000002 ), B( 0x00000007 ) ]), B( 0x0000000e ),
  concat([ B( 0xffffffff ), B( 0x00000007 ) ]), B( 0xfffffff9 ),
  concat([ B( 0x00000002 ), B( 0x0000000f ) ]), B( 0x0000001e ),
  concat([ B( 0xffffffff ), B( 0x0000000f ) ]), B( 0xfffffff1 ),
  concat([ B( 0x00000002 ), B( 0x000000ff ) ]), B( 0x000001fe ),
  concat([ B( 0xffffffff ), B( 0x000000ff ) ]), B( 0xffffff01 ),
  concat([ B( 0x00000002 ), B( 0x0000ffff ) ]), B( 0x0001fffe ),
  concat([ B( 0xffffffff ), B( 0x0000ffff ) ]), B( 0xffff0001 ),
  concat([ B( 0x00000002 ), B( 0x3fffffff ) ]), B( 0x7ffffffe ),
  concat([ B( 0xffffffff ), B( 0x3fffffff ) ]), B( 0xC0000001 ),
  concat([ B( 0x00000002 ), B( 0x7fffffff ) ]), B( 0xfffffffe ),
  concat([ B( 0xffffffff ), B( 0x7fffffff ) ]), B( 0x80000001 ),
  concat([ B( 0x00000002 ), B( 0x7aaaaaaa ) ]), B( 0xf5555554 ),
  concat([ B( 0xffffffff ), B( 0x7aaaaaaa ) ]), B( 0x85555556 ),
  concat([ B( 0x00000002 ), B( 0xffffffff ) ]), B( 0xfffffffe ),
  concat([ B( 0xffffffff ), B( 0xffffffff ) ]), B( 0x00000001 ),
]

def test_var_lat_tz( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_var_lat_tz.vcd",
                 IntMulIterVarLat, 0, 0, test_msgs_var_lat_tz )

#def test_var_lat_tz_delay5x10( dump_vcd ):
#  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_var_lat_tz_delay5x10.vcd",
#                 IntMulIterVarLat, 50, 50, test_msgs_var_lat_tz )

#-------------------------------------------------------------------------
# IntMulIterVarLat leading zores (LZ) testing
#-------------------------------------------------------------------------

test_msgs_var_lat_lz = [
  #           operand A        operand B           result
  concat([ B( 0x00000002 ), B( 0xfffffffe ) ]), B( 0xfffffffc ),
  concat([ B( 0xffffffff ), B( 0xfffffffe ) ]), B( 0x00000002 ),
  concat([ B( 0x00000002 ), B( 0xfffffffc ) ]), B( 0xfffffff8 ),
  concat([ B( 0xffffffff ), B( 0xfffffffc ) ]), B( 0x00000004 ),
  concat([ B( 0x00000002 ), B( 0xfffffff8 ) ]), B( 0xfffffff0 ),
  concat([ B( 0xffffffff ), B( 0xfffffff8 ) ]), B( 0x00000008 ),
  concat([ B( 0x00000002 ), B( 0xfffffff0 ) ]), B( 0xffffffe0 ),
  concat([ B( 0xffffffff ), B( 0xfffffff0 ) ]), B( 0x00000010 ),
  concat([ B( 0x00000002 ), B( 0xffffff00 ) ]), B( 0xfffffe00 ),
  concat([ B( 0xffffffff ), B( 0xffffff00 ) ]), B( 0x00000100 ),
  concat([ B( 0x00000002 ), B( 0xff00ff00 ) ]), B( 0xfe01fe00 ),
  concat([ B( 0xffffffff ), B( 0xff00ff00 ) ]), B( 0x00ff0100 ),
  concat([ B( 0x00000002 ), B( 0xff000000 ) ]), B( 0xfe000000 ),
  concat([ B( 0xffffffff ), B( 0xff000000 ) ]), B( 0x01000000 ),
  concat([ B( 0x00000002 ), B( 0x80000000 ) ]), B( 0x00000000 ),
  concat([ B( 0xffffffff ), B( 0x80000000 ) ]), B( 0x80000000 ),
  concat([ B( 0x00000002 ), B( 0x80000001 ) ]), B( 0x00000002 ),
  concat([ B( 0xffffffff ), B( 0x80000001 ) ]), B( 0x7fffffff ),
  concat([ B( 0x00000002 ), B( 0x80010001 ) ]), B( 0x00020002 ),
  concat([ B( 0xffffffff ), B( 0x80010001 ) ]), B( 0x7ffeffff ),
  concat([ B( 0x00000002 ), B( 0xaaaaaaaa ) ]), B( 0x55555554 ),
  concat([ B( 0xffffffff ), B( 0xaaaaaaaa ) ]), B( 0x55555556 ),
  concat([ B( 0x00000002 ), B( 0x99999999 ) ]), B( 0x33333332 ),
  concat([ B( 0xffffffff ), B( 0x99999999 ) ]), B( 0x66666667 ),
]

def test_var_lat_lz( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_var_lat_lz.vcd",
                 IntMulIterVarLat, 0, 0, test_msgs_var_lat_lz )

#def test_var_lat_lz_delay5x10( dump_vcd ):
#  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_var_lat_lz_delay5x10.vcd",
#                 IntMulIterVarLat, 50, 50, test_msgs_var_lat_lz )

#-------------------------------------------------------------------------
# IntMulIterVarLat input swap (IS) testing
#-------------------------------------------------------------------------

test_msgs_var_lat_is = [
  #           operand A        operand B           result
  concat([ B( 0x00000000 ), B( 0xffffffff ) ]), B( 0x00000000 ),
  concat([ B( 0xffffffff ), B( 0x00000000 ) ]), B( 0x00000000 ),
  concat([ B( 0x00000001 ), B( 0xffffffff ) ]), B( 0xffffffff ),
  concat([ B( 0xffffffff ), B( 0x00000001 ) ]), B( 0xffffffff ),
  concat([ B( 0x000000ff ), B( 0xffffffff ) ]), B( 0xffffff01 ),
  concat([ B( 0xffffffff ), B( 0x000000ff ) ]), B( 0xffffff01 ),
  concat([ B( 0x0000ffff ), B( 0xffffffff ) ]), B( 0xffff0001 ),
  concat([ B( 0xffffffff ), B( 0x0000ffff ) ]), B( 0xffff0001 ),
  concat([ B( 0x0000ffff ), B( 0x0001ffff ) ]), B( 0xfffd0001 ),
  concat([ B( 0x0001ffff ), B( 0x0000ffff ) ]), B( 0xfffd0001 ),
]

def test_var_lat_is( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_var_lat_is.vcd",
                 IntMulIterVarLat, 0, 0, test_msgs_var_lat_is )

#def test_var_lat_is_delay5x10( dump_vcd ):
#  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_var_lat_is_delay5x10.vcd",
#                 IntMulIterVarLat, 50, 50, test_msgs_var_lat_is )

#-------------------------------------------------------------------------
# IntMulIterVarLat leading ones (LO) testing
#-------------------------------------------------------------------------

test_msgs_var_lat_lo = [
  #           operand A        operand B           result
  concat([ B( 0x0fffffff ), B( 0x00000001 ) ]), B( 0x0fffffff ),
  concat([ B( 0x0fffffff ), B( 0x00000003 ) ]), B( 0x2ffffffd ),
  concat([ B( 0x0fffffff ), B( 0x00000007 ) ]), B( 0x6ffffff9 ),
  concat([ B( 0x0fffffff ), B( 0x0000000f ) ]), B( 0xeffffff1 ),
  concat([ B( 0x0fffffff ), B( 0x0000ffff ) ]), B( 0xefff0001 ),
  concat([ B( 0x0fffffff ), B( 0x00ffffff ) ]), B( 0xef000001 ),
  concat([ B( 0x0fffffff ), B( 0x00000010 ) ]), B( 0xfffffff0 ),
  concat([ B( 0x0fffffff ), B( 0x00000030 ) ]), B( 0xffffffd0 ),
  concat([ B( 0x0fffffff ), B( 0x00000070 ) ]), B( 0xffffff90 ),
  concat([ B( 0x0fffffff ), B( 0x000000f0 ) ]), B( 0xffffff10 ),
  concat([ B( 0x0fffffff ), B( 0x00000ff0 ) ]), B( 0xfffff010 ),
  concat([ B( 0x0fffffff ), B( 0x000ffff0 ) ]), B( 0xfff00010 ),
  concat([ B( 0x0fffffff ), B( 0x0f0f0f0f ) ]), B( 0xe0f0f0f1 ),
  concat([ B( 0x0fffffff ), B( 0x07777777 ) ]), B( 0x68888889 ),
]

def test_var_lat_lo( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_var_lat_lo.vcd",
                 IntMulIterVarLat, 0, 0, test_msgs_var_lat_lo )

#def test_var_lat_lo_delay5x10( dump_vcd ):
#  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_var_lat_lo_delay5x10.vcd",
#                 IntMulIterVarLat, 50, 50, test_msgs_var_lat_lo )

#-------------------------------------------------------------------------
# IntMulIterVarLat left bound swap (LB) testing
#-------------------------------------------------------------------------

test_msgs_var_lat_lb = [
  #           operand A        operand B           result
  concat([ B( 0x00000010 ), B( 0x00000001 ) ]), B( 0x00000010 ),
  concat([ B( 0x00000001 ), B( 0x00000010 ) ]), B( 0x00000010 ),
  concat([ B( 0x0fffffff ), B( 0x00000001 ) ]), B( 0x0fffffff ),
  concat([ B( 0x00000001 ), B( 0x0fffffff ) ]), B( 0x0fffffff ),
  concat([ B( 0x0fffffff ), B( 0x0000ffff ) ]), B( 0xefff0001 ),
  concat([ B( 0x0000ffff ), B( 0x00ffffff ) ]), B( 0xfeff0001 ),
  concat([ B( 0x0fffffff ), B( 0x0aaaaaaa ) ]), B( 0x95555556 ),
  concat([ B( 0x0aaaaaaa ), B( 0x00ffffff ) ]), B( 0x9f555556 ),
  concat([ B( 0x0fffffff ), B( 0x0f0f0f0f ) ]), B( 0xe0f0f0f1 ),
  concat([ B( 0x0fffffff ), B( 0x07777777 ) ]), B( 0x68888889 ),
  concat([ B( 0x07777777 ), B( 0x0fffffff ) ]), B( 0x68888889 ),
  concat([ B( 0x0aaaaaaa ), B( 0x07777777 ) ]), B( 0x45B05B06 ),
  concat([ B( 0x07777777 ), B( 0x0aaaaaaa ) ]), B( 0x45B05B06 ),
  concat([ B( 0x0ccccccc ), B( 0x03333333 ) ]), B( 0x8A3D70A4 ),
  concat([ B( 0x03333333 ), B( 0x0ccccccc ) ]), B( 0x8A3D70A4 ),
  concat([ B( 0x8ccccccc ), B( 0x03333333 ) ]), B( 0x0A3D70A4 ),
  concat([ B( 0x83333333 ), B( 0x0ccccccc ) ]), B( 0x8A3D70A4 ),
]

def test_var_lat_lb( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_var_lat_lb.vcd",
                 IntMulIterVarLat, 0, 0, test_msgs_var_lat_lb )

#def test_var_lat_lb_delay5x10( dump_vcd ):
#  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_var_lat_lb_delay5x10.vcd",
#                 IntMulIterVarLat, 50, 50, test_msgs_var_lat_lb )





#-------------------------------------------------------------------------
# Sign bit test
#-------------------------------------------------------------------------

test_msgs_var_lat_sb = [
  #           operand A        operand B           result
  concat([ B( 1 ), B( 1 ) ]), B( 1 ),
  concat([ B( -1 ), B( 4 ) ]), B( -4 ),
  concat([ B( -16 ), B( 5 ) ]), B( -80 ),
  concat([ B( 5 ), B( 21 ) ]), B( 105 ),
  concat([ B( 5 ), B( -21 ) ]), B( -105 ),
  concat([ B( 1231 ), B( -1 ) ]), B( -1231 ),
  concat([ B( -1231 ), B( -1 ) ]), B( 1231 ),
  concat([ B( 22222 ), B( 2 ) ]), B( 44444 ),
  concat([ B( -22222 ), B( 2 ) ]), B( -44444 ),
]

def test_var_lat_sb( dump_vcd ):
  run_imul_test( dump_vcd, "pex-imul-IntMulIterVarLat_test_var_lat_sb.vcd",
                 IntMulIterVarLat, 0, 0, test_msgs_var_lat_sb )
