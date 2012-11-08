#=========================================================================
# RouteCompute
#=========================================================================
# This class implements the logic for route computation based on greedy
# routing algorithm. We assume a ring network with provided netmsg_params
# parameters, obtained from the net_msgs model, to calculate a route. We
# use each routers_id and route information to caculate the route.

from   pymtl import *
import pmlib

class RouteCompute (Model):

  def __init__( s, router_id, netmsg_params ):

    # Local Constants

    s.router_id     = router_id
    s.netmsg_params = netmsg_params

    s.end_node      = 2**netmsg_params.srcdest_nbits - 1

    # Interface Ports

    s.dest          = InPort  ( netmsg_params.srcdest_nbits )
    s.route         = OutPort ( netmsg_params.srcdest_nbits )

    # Temporary Wires

    s.dist_east     = Wire    ( netmsg_params.srcdest_nbits )
    s.dist_west     = Wire    ( netmsg_params.srcdest_nbits )

    # Route Constants

    s.west = 0
    s.term = 1
    s.east = 2

  @combinational
  def comb( s ):

    if ( s.dest.value < s.router_id ):
      s.dist_east.value = \
        s.dest.value.uint + ( s.end_node - s.router_id ) + 1
    else:
      s.dist_east.value = \
        s.dest.value.uint - s.router_id

    if   ( s.dest.value > s.router_id ):
      s.dist_west.value = \
        s.router_id + ( s.end_node - s.dest.value.uint ) + 1
    else:
      s.dist_west.value = \
        s.router_id - s.dest.value.uint

    if   ( s.dest.value == s.router_id ):
      s.route.value = s.term
    elif ( s.dist_east.value < s.dist_west.value ):
      s.route.value = s.east
    else:
      s.route.value = s.west
