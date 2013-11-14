#=========================================================================
# IntDiv behavioral-level Test Suite
#=========================================================================

from new_pymtl import *
import new_pmlib
import random
from muldiv_msg import BitStructIndex

from IntDivBL_test import run_idivrem_test

from IntDivIterCL import IntDivIterCL

# Fix the random seed so results are reproducible
random.seed(0xdeadbeef)
idx= BitStructIndex()

# Helper function to create 32b Bits objects
def B( num ):
  return Bits( 32, num )

# Helper function to create 1b Bits objects
def Op( num ):
  return Bits( 2, num )
  
def BitsMessage(op, a, b):
  return concat([ Op(op), B(  a ), B(  b ) ])

# Accumulate all test messages for use when doing random delay testing

test_msgs_all = []

#-------------------------------------------------------------------------
# TestHarness
#-------------------------------------------------------------------------

class TestHarness (Model):

  def __init__( s, ModelType, src_msgs, sink_msgs,
                src_delay, sink_delay ):
    
    

    # Instantiate models

    s.src  = new_pmlib.TestSource ( idx.length, src_msgs,  src_delay  )
    s.idiv = ModelType        ()
    s.sink = new_pmlib.TestSink   ( 32, sink_msgs, sink_delay )

  def elaborate_logic( s ):
    # Connect chain
    s.connect( s.src.out, s.idiv.in_ )
    s.connect( s.idiv.out, s.sink.in_) 
 
    #connect_chain([ s.src, s.idiv, s.sink ])

  def done( s ):
    return s.src.done.value and s.sink.done.value

  def line_trace( s ):
    return s.src.line_trace()  + " > " + \
           s.idiv.line_trace() + " > " + \
           s.sink.line_trace()


#-------------------------------------------------------------------------
# IntDivIterCL unit test for small positive / positive division
#-------------------------------------------------------------------------
from IntDivBL_test import div_test_msgs_small_pp

test_msgs_all.extend( div_test_msgs_small_pp )

def test_small_pp( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterCL_test_small_pp.vcd",
                 IntDivIterCL, 0, 0, div_test_msgs_small_pp )

#-------------------------------------------------------------------------
# IntDivIterCL unit test for small negative / positive division
#-------------------------------------------------------------------------
from IntDivBL_test import div_test_msgs_small_np

test_msgs_all.extend( div_test_msgs_small_np )

def test_small_np( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterCL_test_small_np.vcd",
                 IntDivIterCL, 0, 0, div_test_msgs_small_np )

#-------------------------------------------------------------------------
# IntDivIterCL unit test for small positive / negative division
#-------------------------------------------------------------------------
from IntDivBL_test import div_test_msgs_small_pn

test_msgs_all.extend( div_test_msgs_small_pn )

def test_small_pn( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterCL_test_small_pn.vcd",
                 IntDivIterCL, 0, 0, div_test_msgs_small_pn )

#-------------------------------------------------------------------------
# IntDivIterCL unit test for small negative / negative division
#-------------------------------------------------------------------------
from IntDivBL_test import div_test_msgs_small_nn

test_msgs_all.extend( div_test_msgs_small_nn )

def test_small_nn( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterCL_test_small_nn.vcd",
                 IntDivIterCL, 0, 0, div_test_msgs_small_nn )

#-------------------------------------------------------------------------
# div legacy test
#-------------------------------------------------------------------------

from IntDivBL_test import div_test_msgs_legacy

test_msgs_all.extend( div_test_msgs_legacy )

def test_div_legacy( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-legacy-IntDivBL_test.vcd",
                 IntDivIterCL, 0, 0, div_test_msgs_legacy )


#-------------------------------------------------------------------------
# rem legacy test
#-------------------------------------------------------------------------

from IntDivBL_test import rem_test_msgs_legacy

test_msgs_all.extend( rem_test_msgs_legacy )

def test_rem_legacy( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-irem-legacy-IntDivBL_test.vcd",
                 IntDivIterCL, 0, 0, rem_test_msgs_legacy )


#-------------------------------------------------------------------------
# divu legacy test
#-------------------------------------------------------------------------

from IntDivBL_test import divu_test_msgs_legacy

test_msgs_all.extend( divu_test_msgs_legacy )

def test_divu_legacy( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idivu-legacy-IntDivBL_test.vcd",
                 IntDivIterCL, 0, 0, divu_test_msgs_legacy )


#-------------------------------------------------------------------------
# remu legacy test
#-------------------------------------------------------------------------

from IntDivBL_test import remu_test_msgs_legacy

test_msgs_all.extend( remu_test_msgs_legacy )

def test_remu_legacy( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-iremu-legacy-IntDivBL_test.vcd",
                 IntDivIterCL, 0, 0, remu_test_msgs_legacy )




#-------------------------------------------------------------------------
# IntDivIterCL unit test for large positive / positive division
#-------------------------------------------------------------------------

from IntDivBL_test import div_test_msgs_large_pp

test_msgs_all.extend( div_test_msgs_large_pp )

def test_large_pp( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterCL_test_large_pp.vcd",
                 IntDivIterCL, 0, 0, div_test_msgs_large_pp )

#-------------------------------------------------------------------------
# IntDivIterCL unit test for large negative / negative division
#-------------------------------------------------------------------------

from IntDivBL_test import div_test_msgs_large_nn

test_msgs_all.extend( div_test_msgs_large_nn )

def test_large_nn( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterCL_test_large_nn.vcd",
                 IntDivIterCL, 0, 0, div_test_msgs_large_nn )

#-------------------------------------------------------------------------
# IntDivIterCL unit test with delay = 10 x 5 division
#-------------------------------------------------------------------------

def test_delay5x10( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterCL_test_delay5x10.vcd",
                 IntDivIterCL, 5, 10, test_msgs_all )

#-------------------------------------------------------------------------
# IntDivIterCL unit test with delay = 10 x 5 division
#-------------------------------------------------------------------------

def test_delay10x5( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterCL_test_delay10x5.vcd",
                 IntDivIterCL, 10, 5, test_msgs_all )

#-------------------------------------------------------------------------
# IntDivIterCL random testing division
#-------------------------------------------------------------------------

# Create random inputs with reference outputs. Notice how we have to skew
# the reference outputs by two cycles since we are testing a cycle-level
# model with a two-cycle latency.

from IntDivBL_test import div_test_msgs_random
def test_random( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterCL_test_random.vcd",
                 IntDivIterCL, 0, 0, div_test_msgs_random )

def test_random_delay5x10( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterCL_test_random_delay5x10.vcd",
                 IntDivIterCL, 5, 10, div_test_msgs_random )
                 
def test_random_delay10x5( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterCL_test_random_delay10x5.vcd",
                 IntDivIterCL, 10, 5, div_test_msgs_random )

                 
                 
#-------------------------------------------------------------------------
# IntDivIterCL unit test for small positive % positive remainder
# Test remainder
#-------------------------------------------------------------------------
from IntDivBL_test import rem_test_msgs_small_pp

test_msgs_all.extend( rem_test_msgs_small_pp )

def test_remainder_small_pp( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterCL_test_small_pp.vcd",
                 IntDivIterCL, 0, 0, rem_test_msgs_small_pp )


#-------------------------------------------------------------------------
# IntDivIterCL unit test for small positive % negative remainder
# Test remainder
#-------------------------------------------------------------------------
from IntDivBL_test import rem_test_msgs_small_pn

test_msgs_all.extend( rem_test_msgs_small_pn )

def test_remainder_small_pn( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterCL_test_small_pn.vcd",
                 IntDivIterCL, 0, 0, rem_test_msgs_small_pn )

#-------------------------------------------------------------------------
# IntDivIterCL unit test for small negative % positive remainder
# Test remainder
#-------------------------------------------------------------------------
from IntDivBL_test import rem_test_msgs_small_np

test_msgs_all.extend( rem_test_msgs_small_np )

def test_remainder_small_np( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterCL_test_small_np.vcd",
                 IntDivIterCL, 0, 0, rem_test_msgs_small_np )

#-------------------------------------------------------------------------
# IntDivIterCL unit test for small negative % negative remainder
# Test remainder
#-------------------------------------------------------------------------
from IntDivBL_test import rem_test_msgs_small_nn

test_msgs_all.extend( rem_test_msgs_small_nn )

def test_remainder_small_nn( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterCL_test_small_nn.vcd",
                 IntDivIterCL, 0, 0, rem_test_msgs_small_nn )

                 

#-------------------------------------------------------------------------
# rem unit test for large positive / positive
#-------------------------------------------------------------------------

from IntDivBL_test import rem_test_msgs_large_pp

test_msgs_all.extend( rem_test_msgs_large_pp )

def test_remainder_large_pp( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-irem-IntDivIterCL_test_large_pp.vcd",
                 IntDivIterCL, 0, 0, rem_test_msgs_large_pp )

#-------------------------------------------------------------------------
# rem unit test for large negative / negative
#-------------------------------------------------------------------------

from IntDivBL_test import rem_test_msgs_large_nn

test_msgs_all.extend( rem_test_msgs_large_nn )

def test_remainder_large_nn( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-irem-IntDivIterCL_test_large_nn.vcd",
                 IntDivIterCL, 0, 0, rem_test_msgs_large_nn )

                 

          

                 
#-------------------------------------------------------------------------
# IntDivIterCL random testing for remainder
#-------------------------------------------------------------------------

# Create random inputs with reference outputs. Notice how we have to skew
# the reference outputs by two cycles since we are testing a cycle-level
# model with a two-cycle latency.

from IntDivBL_test import rem_test_msgs_random

def test_remainder_random( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterCL_test_random.vcd",
                 IntDivIterCL, 0, 0, rem_test_msgs_random )

def test_remainder_random_delay5x10( dump_vcd ):
  run_idivrem_test( dump_vcd, "pex-idiv-IntDivIterCL_test_random_delay5x10.vcd",
                 IntDivIterCL, 5, 10, rem_test_msgs_random )

           
