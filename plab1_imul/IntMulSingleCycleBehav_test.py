#=========================================================================
# Lab 1 - Single Cycle Integer Multiplier Unit Test Harness 
#=========================================================================
# Test Harness for Single Cycle Integer Multiplier Unit
  
from pymtl import *

from IntMulSingleCycleBehav import IntMulSingleCycleBehav

class Harness( Model ):

  def __init__( self, nbits, msg_list1, msg_list2, msg_list3 ):

    self.src1 = TestSource( nbits, msg_list1 )
    self.src2 = TestSource( nbits, msg_list2 )
    self.sink = TestSink( 2*nbits, msg_list3 ) 
    self.imul = IntMulSingleCycleBehav( nbits )

    connect( self.src1.out_msg, self.imul.mulreq_msg_a )
    connect( self.src2.out_msg, self.imul.mulreq_msg_b )
    # TODO: really should be anding src1 and src2 val...
    #       will need to change this if we have random delay
    connect( self.src1.out_val, self.imul.mulreq_val )
    connect( self.src1.out_rdy, self.imul.mulreq_rdy )
    connect( self.src2.out_rdy, self.imul.mulreq_rdy )

    connect( self.sink.in_msg, self.imul.mulresp_msg_result )
    connect( self.sink.in_val, self.imul.mulresp_val )
    connect( self.sink.in_rdy, self.imul.mulresp_rdy )

  def done( self ):
    return self.src1.done() and self.src2.done() and self.sink.done()


def test_using_harness():
#if __name__ == '__main__':

  msg_list1 = [ 0x00000008, 0x00000001  ]
  msg_list2 = [ 0x00000003, 0xffffffff  ]
  msg_list3 = [ 0x0000000000000018, 0xffffffffffffffff  ]

  model = Harness( 32, msg_list1, msg_list2, msg_list3 )
  model.elaborate()

  sim = SimulationTool( model )
  sim.reset()
  cycle_count = 0

  while ( not model.done() ):
    sim.cycle()
    cycle_count += 1
