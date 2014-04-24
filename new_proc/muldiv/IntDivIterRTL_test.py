#=======================================================================
# IntDivIterRTL_test.py
#=======================================================================

from new_pymtl     import *
from new_pmlib     import TestSource, TestSink
from muldiv_msg    import BitStructIndex
from IntDivBL_test import run_idivrem_test
from IntDivIterRTL import IntDivIterRTL

import random

#-----------------------------------------------------------------------
# Helpers
#-----------------------------------------------------------------------

idx = BitStructIndex()

def B( num ):
  """Helper function to create 32bit Bits objects"""
  return Bits( 32, num )

def Op( num ):
  """Helper function to create 2bit Bits objects"""
  return Bits( 2, num )

def BitsMessage(op, a, b):
  """Helper function to create a MulDiv message"""
  return concat([ Op(op), B(  a ), B(  b ) ])

# Accumulate all test messages for use when doing random delay testing
test_msgs_all = []

# Fix the random seed so results are reproducible
random.seed(0xdeadbeef)

#-----------------------------------------------------------------------
# TestHarness
#-----------------------------------------------------------------------
class TestHarness( Model ):

  def __init__( s, ModelType, src_msgs, sink_msgs, src_delay, sink_delay ):

    s.src  = TestSource( idx.length, src_msgs,  src_delay  )
    s.idiv = ModelType ()
    s.sink = TestSink  ( 32, sink_msgs, sink_delay )

  def elaborate_logic( s ):

    s.connect( s.src.out,  s.idiv.in_ )
    s.connect( s.idiv.out, s.sink.in_ )

  def done( s ):
    return s.src.done.value and s.sink.done.value

  def line_trace( s ):
    return s.src.line_trace()  + " > " + \
           s.idiv.line_trace() + " > " + \
           s.sink.line_trace()

from IntDivBL_test import div_test_msgs_small_pp
from IntDivBL_test import div_test_msgs_small_np
from IntDivBL_test import div_test_msgs_small_pn
from IntDivBL_test import div_test_msgs_small_nn
from IntDivBL_test import div_test_msgs_legacy
from IntDivBL_test import rem_test_msgs_legacy
from IntDivBL_test import divu_test_msgs_legacy
from IntDivBL_test import remu_test_msgs_legacy
from IntDivBL_test import div_test_msgs_large_pp
from IntDivBL_test import div_test_msgs_large_nn
from IntDivBL_test import div_test_msgs_random
from IntDivBL_test import rem_test_msgs_small_pp
from IntDivBL_test import rem_test_msgs_small_pn
from IntDivBL_test import rem_test_msgs_small_np
from IntDivBL_test import rem_test_msgs_small_nn
from IntDivBL_test import rem_test_msgs_large_pp
from IntDivBL_test import rem_test_msgs_large_nn
from IntDivBL_test import rem_test_msgs_random

#-------------------------------------------------------------------------
# IntDivIterRTL unit test for small positive / positive division
#-------------------------------------------------------------------------

test_msgs_all.extend( div_test_msgs_small_pp )

def test_small_pp( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterRTL_test_small_pp.vcd",
                 IntDivIterRTL, 0, 0, div_test_msgs_small_pp )

#-------------------------------------------------------------------------
# IntDivIterRTL unit test for small negative / positive division
#-------------------------------------------------------------------------

test_msgs_all.extend( div_test_msgs_small_np )

def test_small_np( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterRTL_test_small_np.vcd",
                 IntDivIterRTL, 0, 0, div_test_msgs_small_np )

#-------------------------------------------------------------------------
# IntDivIterRTL unit test for small positive / negative division
#-------------------------------------------------------------------------

test_msgs_all.extend( div_test_msgs_small_pn )

def test_small_pn( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterRTL_test_small_pn.vcd",
                 IntDivIterRTL, 0, 0, div_test_msgs_small_pn )

#-------------------------------------------------------------------------
# IntDivIterRTL unit test for small negative / negative division
#-------------------------------------------------------------------------

test_msgs_all.extend( div_test_msgs_small_nn )

def test_small_nn( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterRTL_test_small_nn.vcd",
                 IntDivIterRTL, 0, 0, div_test_msgs_small_nn )

#-------------------------------------------------------------------------
# div legacy test
#-------------------------------------------------------------------------

test_msgs_all.extend( div_test_msgs_legacy )

def test_div_legacy( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-legacy-IntDivBL_test.vcd",
                 IntDivIterRTL, 0, 0, div_test_msgs_legacy )


#-------------------------------------------------------------------------
# rem legacy test
#-------------------------------------------------------------------------

test_msgs_all.extend( rem_test_msgs_legacy )

def test_rem_legacy( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-irem-legacy-IntDivBL_test.vcd",
                 IntDivIterRTL, 0, 0, rem_test_msgs_legacy )


#-------------------------------------------------------------------------
# divu legacy test
#-------------------------------------------------------------------------

test_msgs_all.extend( divu_test_msgs_legacy )

def test_divu_legacy( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idivu-legacy-IntDivBL_test.vcd",
                 IntDivIterRTL, 0, 0, divu_test_msgs_legacy )


#-------------------------------------------------------------------------
# remu legacy test
#-------------------------------------------------------------------------

test_msgs_all.extend( remu_test_msgs_legacy )

def test_remu_legacy( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-iremu-legacy-IntDivBL_test.vcd",
                 IntDivIterRTL, 0, 0, remu_test_msgs_legacy )




#-------------------------------------------------------------------------
# IntDivIterRTL unit test for large positive / positive division
#-------------------------------------------------------------------------

test_msgs_all.extend( div_test_msgs_large_pp )

def test_large_pp( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterRTL_test_large_pp.vcd",
                 IntDivIterRTL, 0, 0, div_test_msgs_large_pp )

#-------------------------------------------------------------------------
# IntDivIterRTL unit test for large negative / negative division
#-------------------------------------------------------------------------

test_msgs_all.extend( div_test_msgs_large_nn )

def test_large_nn( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterRTL_test_large_nn.vcd",
                 IntDivIterRTL, 0, 0, div_test_msgs_large_nn )

#-------------------------------------------------------------------------
# IntDivIterRTL unit test with delay = 10 x 5 division
#-------------------------------------------------------------------------

def test_delay5x10( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterRTL_test_delay5x10.vcd",
                 IntDivIterRTL, 5, 10, test_msgs_all )

#-------------------------------------------------------------------------
# IntDivIterRTL unit test with delay = 10 x 5 division
#-------------------------------------------------------------------------

def test_delay10x5( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterRTL_test_delay10x5.vcd",
                 IntDivIterRTL, 10, 5, test_msgs_all )

#-------------------------------------------------------------------------
# IntDivIterRTL random testing division
#-------------------------------------------------------------------------
# Create random inputs with reference outputs. Notice how we have to skew
# the reference outputs by two cycles since we are testing a cycle-level
# model with a two-cycle latency.

def test_random( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterRTL_test_random.vcd",
                 IntDivIterRTL, 0, 0, div_test_msgs_random )

def test_random_delay5x10( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterRTL_test_random_delay5x10.vcd",
                 IntDivIterRTL, 5, 10, div_test_msgs_random )

def test_random_delay10x5( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterRTL_test_random_delay10x5.vcd",
                 IntDivIterRTL, 10, 5, div_test_msgs_random )

#-------------------------------------------------------------------------
# IntDivIterRTL unit test for small positive % positive remainder
# Test remainder
#-------------------------------------------------------------------------

test_msgs_all.extend( rem_test_msgs_small_pp )

def test_remainder_small_pp( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterRTL_test_small_pp.vcd",
                 IntDivIterRTL, 0, 0, rem_test_msgs_small_pp )


#-------------------------------------------------------------------------
# IntDivIterRTL unit test for small positive % negative remainder
# Test remainder
#-------------------------------------------------------------------------

test_msgs_all.extend( rem_test_msgs_small_pn )

def test_remainder_small_pn( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterRTL_test_small_pn.vcd",
                 IntDivIterRTL, 0, 0, rem_test_msgs_small_pn )

#-------------------------------------------------------------------------
# IntDivIterRTL unit test for small negative % positive remainder
# Test remainder
#-------------------------------------------------------------------------

test_msgs_all.extend( rem_test_msgs_small_np )

def test_remainder_small_np( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterRTL_test_small_np.vcd",
                 IntDivIterRTL, 0, 0, rem_test_msgs_small_np )

#-------------------------------------------------------------------------
# IntDivIterRTL unit test for small negative % negative remainder
# Test remainder
#-------------------------------------------------------------------------

test_msgs_all.extend( rem_test_msgs_small_nn )

def test_remainder_small_nn( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterRTL_test_small_nn.vcd",
                 IntDivIterRTL, 0, 0, rem_test_msgs_small_nn )

#-------------------------------------------------------------------------
# rem unit test for large positive / positive
#-------------------------------------------------------------------------

test_msgs_all.extend( rem_test_msgs_large_pp )

def test_remainder_large_pp( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-irem-IntDivIterRTL_test_large_pp.vcd",
                 IntDivIterRTL, 0, 0, rem_test_msgs_large_pp )

#-------------------------------------------------------------------------
# rem unit test for large negative / negative
#-------------------------------------------------------------------------

test_msgs_all.extend( rem_test_msgs_large_nn )

def test_remainder_large_nn( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-irem-IntDivIterRTL_test_large_nn.vcd",
                 IntDivIterRTL, 0, 0, rem_test_msgs_large_nn )

#-------------------------------------------------------------------------
# IntDivIterRTL random testing for remainder
#-------------------------------------------------------------------------
# Create random inputs with reference outputs. Notice how we have to skew
# the reference outputs by two cycles since we are testing a cycle-level
# model with a two-cycle latency.

def test_remainder_random( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterRTL_test_random.vcd",
                 IntDivIterRTL, 0, 0, rem_test_msgs_random )

def test_remainder_random_delay5x10( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterRTL_test_random_delay5x10.vcd",
                 IntDivIterRTL, 5, 10, rem_test_msgs_random )

