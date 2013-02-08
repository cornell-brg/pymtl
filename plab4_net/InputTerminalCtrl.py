#=========================================================================
# InputTerminalCtrl
#=========================================================================

from   pymtl import *
import pmlib

from RouteCompute import RouteCompute

class InputTerminalCtrl (Model):

  @capture_args
  def __init__( s, router_id, num_routers, buffer_nbits, netmsg_params ):

    # Local Constants

    s.router_id     = router_id
    s.netmsg_params = netmsg_params

    # Interface Ports

    s.deq_val       = InPort  ( 1 )
    s.dest          = InPort  ( netmsg_params.srcdest_nbits )
    s.grants        = InPort  ( 3 )
    s.num_free_east = InPort  ( buffer_nbits )
    s.num_free_west = InPort  ( buffer_nbits )

    s.deq_rdy       = OutPort ( 1 )
    s.reqs          = OutPort ( 3 )

#--- gen-harness : begin  cut ---------------------------------------------

    # Temporary Wires

    s.bubble_east   = Wire    ( 1 )
    s.bubble_west   = Wire    ( 1 )

    s.routecomp     = RouteCompute( router_id, num_routers, netmsg_params )
    connect( s.routecomp.dest,  s.dest  )

  @combinational
  def comb( s ):

    # bubble condition calculations

    s.bubble_west.value = s.num_free_west.value > 1
    s.bubble_east.value = s.num_free_east.value > 1

    # reqs calculations

    if   s.deq_val.value and ( s.routecomp.route.value == 0 ):
      s.reqs.value = 0b001
    elif s.deq_val.value and ( s.routecomp.route.value == 1 ) and s.bubble_east.value:
      s.reqs.value = 0b010
    elif s.deq_val.value and ( s.routecomp.route.value == 2 ) and s.bubble_west.value:
      s.reqs.value = 0b100
    else:
      s.reqs.value = 0b000

    s.deq_rdy.value = \
     ( ( s.grants.value & s.reqs.value ) != 0 )

#--- gen-harness : end cut ---------------------------------------------
