from new_pymtl import *

class PassThrough( Model ):
  def __init__( s, nbits ):
    s.in_ = InPort ( nbits )
    s.out = OutPort( nbits )
  def elaborate_logic( s ):
    @s.combinational
    def comb_logic():
      s.out.value = s.in_

class ValueChain( Model ):
  def __init__( s, nbits, nlinks ):
    s.nbits  = nbits
    s.nlinks = nlinks
    s.in_ = InPort ( nbits )
    s.out = OutPort( nbits )
  def elaborate_logic( s ):
    s.pt  = [ PassThrough( s.nbits ) for x in range( s.nlinks ) ]
    s.connect( s.in_, s.pt[0].in_  )
    for i in range( s.nlinks - 1 ):
      s.connect( s.pt[ i ].out, s.pt[ i+1 ].in_ )
    s.connect( s.out, s.pt[-1].out )
