from new_pymtl.SignalValue import CreateWrappedClass

class _NetObject( object ):

    def __init__( self, d=0, s=0, n=0, p=0 ):
      self.dest    = d
      self.src     = s
      self.seqnum  = n
      self.payload = p

    def __eq__( self, other ):
      result = ( self.dest    == other.dest   and
                 self.src     == other.src    and
                 self.seqnum  == other.seqnum and
                 self.payload == other.payload )
      return result

    def __str__( self ):
      return '[ {} {} {} ]'.format( self.dest, self.src, self.seqnum )

NetObject = CreateWrappedClass( _NetObject )
