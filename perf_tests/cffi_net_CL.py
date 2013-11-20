#=========================================================================
# mesh_net_CL_v1.py
#=========================================================================

from new_pymtl        import *
#from new_pmlib        import InValRdyBundle, OutValRdyBundle, NetMsg
from NetObject        import NetObject
from new_pmlib        import InValRdyBundle, OutValRdyBundle
#from new_pmlib.queues import InValRdyQueue,  OutValRdyQueue
from new_pmlib.queues import Queue
from collections      import deque
from math             import sqrt
from copy import copy

#net_msg = NetMsg( nrouters, nmessages, payload_nbits )
#net_msg = NetObject
net_msg = 32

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
  # TODO: doesn't work for ints!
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

    s.nentries  = nentries

    #---------------------------------------------------------------------
    # Interface
    #---------------------------------------------------------------------

    #net_msg = NetMsg( nrouters, nmessages, payload_nbits )
    s.in_ = InValRdyBundle [ 5 ]( net_msg )
    s.out = OutValRdyBundle[ 5 ]( net_msg )

  #-----------------------------------------------------------------------
  # elaborate_logic
  #-----------------------------------------------------------------------
  def elaborate_logic( s ):

    # Input/Output Buffers
    s.input_buffers = [ Queue(2) for x in range(5) ]
    s.output_regs   = [ Queue(2) for x in range(5) ]

    # Route Compute Vars
    s.x_dest = 0
    s.y_dest = 0

    # Arbitration vars
    s.priorities = [0]*5
    s.winners    = [0]*5
    s.i          = 0
    s.last       = 0
    s.enter      = 0

    s.data       = 0

    #---------------------------------------------------------------------
    # router_logic
    #---------------------------------------------------------------------
    @s.tick
    def router_logic():

      # Input/Ouput Buffering
      for i in range( 5 ):
        # Enqueue to input buffers
        if s.in_[i].rdy and s.in_[i].val:
          #print hex(0xEEEEEE), i
          s.input_buffers[i].enq( copy( s.in_[i].msg ) )

        # Dequeue from output buffers
        if s.out[i].rdy and s.out[i].val:
          #print hex(0xDDDDDD), i
          s.output_regs[i].deq()

        # Set val rdy ports
        if not s.output_regs[i].is_empty():
          s.out[i].msg.next = s.output_regs[i].peek()
        s.out[i].val.next = not s.output_regs[i].is_empty()
        s.in_[i].rdy.next = not s.input_buffers[i].is_full()

        s.winners[i] = 0

        #if not s.input_buffers[ i ].is_empty():
        #  print hex(0xBBBB), i, s.input_buffers[i].peek()

      # Arbitration and Crossbar Traversal
      for i in range( 5 ):
        if not s.output_regs[ i ].is_full():
          s.data = s.arbitrate( i )
          if s.data != 0xFF:
            s.output_regs[ i ].enq( s.data )

      # Dequeue data from input buffers
      for i in range( 5 ):
        if s.winners[i] == 1:
          s.input_buffers[i].deq()
        #print hex(0xFFFF), s.priorities[ i ]

  #-----------------------------------------------------------------------
  # route_compute
  #-----------------------------------------------------------------------
  # dimension-ordered (x then y) routing algorithm
  def route_compute( s=0, dest=0 ):
    s.x_dest = dest % s.xnodes
    s.y_dest = dest / s.xnodes
    if   s.x_dest < s.x: return s.WEST
    elif s.x_dest > s.x: return s.EAST
    elif s.y_dest < s.y: return s.NORTH
    elif s.y_dest > s.y: return s.SOUTH
    else:
      assert s.x_dest == s.x
      assert s.y_dest == s.y
      return s.TERM

  #-----------------------------------------------------------------------
  # arbitrate
  #-----------------------------------------------------------------------
  # round robin arbitration algorithm
  def arbitrate( s=0, output=0 ):
    s.i     = s.priorities[output]
    s.last  = s.i
    s.enter = 0
    while not (s.i == s.last and s.enter):
      s.enter = 1
      if not s.winners[s.i] and not s.input_buffers[s.i].is_empty():
        if s.route_compute( s.input_buffers[s.i].peek() ) == output:
          #print hex(0xAAAAAA), output, s.i
          s.priorities[ output ] = ( s.i + 1 ) % 5
          s.winners[ s.i ] = 1
          return s.input_buffers[s.i].peek()
      s.i = (s.i + 1) % 5
    return 0xFF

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
