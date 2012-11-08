#=========================================================================
# OutputCtrl
#=========================================================================

from   pymtl import *
import pmlib

from   pmlib.arbiters import RoundRobinArbiterEn

class OutputControl (Model):

  def __init__( s, netmsg_params ):

    # Interface Ports

    s.reqs     = InPort  ( 3 )
    s.out_rdy  = InPort  ( 1 )

    s.grants   = OutPort ( 3 )
    s.xbar_sel = OutPort ( 2 )
    s.out_val  = OutPort ( 1 )

    # Temp Wires / Model Instantiations

    s.arb      = RoundRobinArbiterEn( 3 )

    connect( s.arb.en,     s.out_rdy )
    connect( s.arb.reqs,   s.reqs    )
    connect( s.arb.grants, s.grants  )

  def comb( s ):

    if   ( s.grants.value == 0b001 ):
      s.xbar_sel.value = 0
    elif ( s.grants.value == 0b010 ):
      s.xbar_sel.value = 1
    else:
      s.xbar_sel.value = 2

    s.out_val.value = \
      ( s.grants.value & s.reqs.value ) != 0
