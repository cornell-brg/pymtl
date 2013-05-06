from pymtl import *

class FullAdder( Model ):
  def __init__( s ):
    s.in0  = InPort ( 1 )
    s.in1  = InPort ( 1 )
    s.cin  = InPort ( 1 )
    s.sum  = OutPort( 1 )
    s.cout = OutPort( 1 )

  @combinational
  def logic( s ):
    a = s.in0.value
    b = s.in1.value
    c = s.cin.value
    s.sum.value  = (a ^ b) ^ c
    s.cout.value = (a & b) | (a & c) | (b & c)


class RippleCarryRTL( Model ):
  def __init__( s, nbits ):
    s.in0 = InPort ( nbits )
    s.in1 = InPort ( nbits )
    s.sum = OutPort( nbits )
    s.adders = [ FullAdder() for i in xrange( nbits ) ]
    for i in xrange( nbits ):
      connect( s.adders[i].in0, s.in0[i] )
      connect( s.adders[i].in1, s.in1[i] )
      connect( s.adders[i].sum, s.sum[i] )
    for i in xrange( nbits - 1 ):
      connect( s.adders[i+1].cin, s.adders[i].cout )
    connect( s.adders[0].cin, 0 )


class RippleCarryCL( Model ):
  def __init__( s, nbits ):
    s.in0 = InPort ( nbits )
    s.in1 = InPort ( nbits )
    s.sum = OutPort( nbits )
  @tick
  def seq_logic( s ):
    s.sum.next = s.in0.value + s.in1.value
