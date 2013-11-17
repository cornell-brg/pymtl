#=========================================================================
# mesh_net_CL_v1.py
#=========================================================================

from new_pymtl        import *
#from new_pmlib        import InValRdyBundle, OutValRdyBundle, NetMsg
from NetObject        import NetObject
from new_pmlib        import InValRdyBundle, OutValRdyBundle
from new_pmlib.queues import InValRdyQueue,  OutValRdyQueue
from collections      import deque
from math             import sqrt

#=========================================================================
# MeshNetworkCL
#=========================================================================
class MeshNetworkCL( Model ):

  #-----------------------------------------------------------------------
  # __init__
  #-----------------------------------------------------------------------
  def __init__( s, nrouters, nmessages, payload_nbits, nentries ):

    # ensure nrouters is a perfect square
    assert sqrt( nrouters ) % 1 == 0

    s.nrouters  = nrouters
    s.params    = [ nrouters, nmessages, payload_nbits, nentries ]

    #net_msg = NetMsg( nrouters, nmessages, payload_nbits )
    net_msg = NetObject
    s.in_   = InValRdyBundle [ nrouters ]( net_msg )
    s.out   = OutValRdyBundle[ nrouters ]( net_msg )

  #-----------------------------------------------------------------------
  # elaborate_logic
  #-----------------------------------------------------------------------
  def elaborate_logic( s ):

    # instantiate routers

    R = Router = MeshRouterCL
    s.routers = [ Router( x, *s.params ) for x in xrange( s.nrouters ) ]

    # connect injection terminals

    for i in xrange( s.nrouters ):
      s.connect( s.in_[i],  s.routers[i].in_[ R.TERM ] )
      s.connect( s.out[i],  s.routers[i].out[ R.TERM ] )

    # connect mesh routers

    nrouters_1D = int( sqrt( s.nrouters ) )

    for j in range( nrouters_1D ):
      for i in range( nrouters_1D ):
        idx     = i + j * nrouters_1D
        current = s.routers[ idx ]

        # East
        if i + 1 < nrouters_1D:
          right = s.routers[ idx + 1 ]
          s.connect( current.out[ R.EAST ], right.in_[ R.WEST ] )
          s.connect( current.in_[ R.EAST ], right.out[ R.WEST ] )

        # South
        if j + 1 < nrouters_1D:
          below = s.routers[ idx + nrouters_1D ]
          s.connect( current.out[ R.SOUTH ], below.in_[ R.NORTH ] )
          s.connect( current.in_[ R.SOUTH ], below.out[ R.NORTH ] )


  #-----------------------------------------------------------------------
  # line_trace
  #-----------------------------------------------------------------------
  def line_trace( s ):

    router_traces = []
    for i, r in enumerate( s.routers ):

      in_str  = s.in_[ i ].to_str( s.in_[ i ].msg.dest )
      out_str = s.out[ i ].to_str( s.out[ i ].msg.dest )

      west    = r.out[ r.WEST  ].to_str( r.out[ r.WEST  ].msg.dest )
      north   = r.out[ r.NORTH ].to_str( r.out[ r.NORTH ].msg.dest )
      south   = r.out[ r.SOUTH ].to_str( r.out[ r.SOUTH ].msg.dest )
      east    = r.out[ r.EAST  ].to_str( r.out[ r.EAST  ].msg.dest )

      router_traces  += ['{} ({}{}{}{}) {}'.format( in_str,
                         west, north, south, east, out_str ) ]

      #router_traces += ['{} {}'.format( in_str, out_str ) ]

    return '|'.join( router_traces )


#=========================================================================
# MeshRouterCL
#=========================================================================
class MeshRouterCL( Model ):

  NORTH = 0
  EAST  = 1
  SOUTH = 2
  WEST  = 3
  TERM  = 4

  #-----------------------------------------------------------------------
  # __init__
  #-----------------------------------------------------------------------
  def __init__( s, id_, nrouters, nmessages, payload_nbits, nentries ):

    s.id_       = id_
    s.xnodes    = int( sqrt( nrouters ) )
    s.x         = id_ % s.xnodes
    s.y         = id_ / s.xnodes
    #s.msg_type  = NetMsg( nrouters, nmessages, payload_nbits )
    s.msg_type  = NetObject
    s.nentries  = nentries

    #---------------------------------------------------------------------
    # Interface
    #---------------------------------------------------------------------

    s.in_ = InValRdyBundle [ 5 ]( s.msg_type )
    s.out = OutValRdyBundle[ 5 ]( s.msg_type )


  #-----------------------------------------------------------------------
  # elaborate_logic
  #-----------------------------------------------------------------------
  def elaborate_logic( s ):

    # Instantiate buffers

    s.input_buffers = InValRdyQueue [ 5 ]( s.msg_type, s.nentries )
    s.output_regs   = OutValRdyQueue[ 5 ]( s.msg_type, 1          )
    s.priorities    = [ 0 ] * 5

    # Connect

    for i in range( 5 ):
      s.connect( s.in_[ i ], s.input_buffers[ i ].in_ )
      s.connect( s.out[ i ], s.output_regs  [ i ].out )

    # Logic

    @s.tick
    def router_logic():

      #a = [ True for x in s.output_regs   if x.data          ]
      #b = [ True for x in s.input_buffers if x.data          ]
      #c = [ True for x in s.in_           if x.rdy and x.val ]
      #if ( not a and not b and not c and not s.reset ):
      #  return

      # Xfer data from input ports to input_buffers
      for i in range( 5 ):
        s.input_buffers[ i ].xtick()
        s.output_regs[ i ].xtick()


      # Arbitration and Crossbar Traversal
      s.winners = []
      for i in range( 5 ):

        if not s.output_regs[ i ].is_full():
          data = s.arbitrate( i )
          if data != None:
            s.output_regs[ i ].enq( data )

      # Deque winners
      for winner in s.winners:
        winner.deq()

  #-----------------------------------------------------------------------
  # route_compute
  #-----------------------------------------------------------------------
  # dimension-ordered (x then y) routing algorithm
  def route_compute( s, dest ):

    #x_dest = dest.uint() % s.xnodes
    #y_dest = dest.uint() / s.xnodes
    x_dest = dest % s.xnodes
    y_dest = dest / s.xnodes

    if   x_dest < s.x: return s.WEST
    elif x_dest > s.x: return s.EAST
    elif y_dest < s.y: return s.NORTH
    elif y_dest > s.y: return s.SOUTH
    else:
      assert x_dest == s.x
      assert y_dest == s.y
      return s.TERM

  #-----------------------------------------------------------------------
  # arbitrate
  #-----------------------------------------------------------------------
  # round robin arbitration algorithm
  def arbitrate( s, output ):
    first = s.priorities[ output ]
    order = range( 5 )[first:] + range( 5 )[:first]
    for i in order:
      request_q = s.input_buffers[ i ]
      if not request_q.is_empty():
        if s.route_compute( request_q.peek().dest ) == output:
          s.priorities[ output ] = ( i + 1 ) % 5
          s.winners.append( request_q )
          return request_q.peek()

  #-----------------------------------------------------------------------
  # line_trace
  #-----------------------------------------------------------------------
  def line_trace( s ):

    router_traces = []
    for i in range( 5 ):
      in_str  = s.in_[ i ].to_str( s.in_[ i ].msg.payload )
      out_str = s.out[ i ].to_str( s.out[ i ].msg.payload )
      router_traces += ['{} {}'.format( in_str, out_str ) ]

    return '|'.join( router_traces )
