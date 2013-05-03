from pymtl import *

class PassThrough( Model ):
  def __init__( self, nbits ):
    self.in_ = InPort ( nbits )
    self.out = OutPort( nbits )
    connect( self.in_, self.out )

class ValueChain( Model ):
  def __init__( self, nbits, nlinks ):
    self.in_ = InPort ( nbits )
    self.out = OutPort( nbits )
    self.pt  = [ PassThrough( nbits ) for x in range( nlinks ) ]
    connect( self.in_, self.pt[0].in_  )
    connect( self.out, self.pt[-1].out )
    for i in range( nlinks - 1 ):
      connect( self.pt[ i ].out, self.pt[ i+1 ].in_ )
