from new_pymtl import *

class PassThrough( Model ):
  def __init__( s, nbits ):
    s.in_ = InPort ( nbits )
    s.out = OutPort( nbits )
  def elaborate_logic( s ):
    pass

class ValueChain( Model ):
  def __init__( s, nbits, nlinks ):
    s.nbits  = nbits
    s.nlinks = nlinks
    s.in_ = InPort ( nbits )
    s.out = OutPort( nbits )
  def elaborate_logic( s ):
    s.pt  = [ PassThrough( s.nbits ) for x in range( s.nlinks ) ]
    @s.tick
    def tick_logic():
      for i in range( s.nlinks ):
        s.pt[ i ].out.next = s.in_
    s.connect( s.out, s.pt[-1].out )
