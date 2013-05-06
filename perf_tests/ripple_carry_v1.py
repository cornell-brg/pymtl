from new_pymtl import *

class FullAdder( Model ):
  def __init__( s ):
    s.in0  = InPort ( 1 )
    s.in1  = InPort ( 1 )
    s.cin  = InPort ( 1 )
    s.sum  = OutPort( 1 )
    s.cout = OutPort( 1 )

  def elaborate_logic( s ):
    @s.combinational
    def comb_logic():
      a = s.in0
      b = s.in1
      c = s.cin
      s.sum.value  = (a ^ b) ^ c
      s.cout.value = (a & b) | (a & c) | (b & c)


class RippleCarryRTL( Model ):
  def __init__( s, nbits ):
    s.nbits = nbits
    s.in0 = InPort ( nbits )
    s.in1 = InPort ( nbits )
    s.sum = OutPort( nbits )

  def elaborate_logic( s ):
    s.adders = [ FullAdder() for i in xrange( s.nbits ) ]
    for i in xrange( s.nbits ):
      s.connect( s.adders[i].in0, s.in0[i] )
      s.connect( s.adders[i].in1, s.in1[i] )
      s.connect( s.adders[i].sum, s.sum[i] )
    for i in xrange( s.nbits - 1 ):
      s.connect( s.adders[i+1].cin, s.adders[i].cout )
    s.connect( s.adders[0].cin, 0 )


class RippleCarryCL( Model ):
  def __init__( s, nbits ):
    s.in0 = InPort ( nbits )
    s.in1 = InPort ( nbits )
    s.sum = OutPort( nbits )
  def elaborate_logic( s ):
    @s.tick
    def seq_logic():
      s.sum.next = s.in0 + s.in1
