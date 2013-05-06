from pymtl import *

class PassThrough( Model ):
  def __init__( self, nbits ):
    self.in_ = InPort ( nbits )
    self.out = OutPort( nbits )

class ValueChain( Model ):
  def __init__( self, nbits, nlinks ):
    self.nlinks = nlinks
    self.in_ = InPort ( nbits )
    self.out = OutPort( nbits )
    self.pt  = [ PassThrough( nbits ) for x in range( nlinks ) ]
    connect( self.in_, self.pt[0].in_  )
    connect( self.out, self.pt[-1].out )
  @tick
  def tick_logic( self ):
    for i in range( self.nlinks ):
      self.pt[ i ].out.next = self.in_.value
