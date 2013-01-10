#=========================================================================
# OutputCtrl
#=========================================================================

from   pymtl import *
import pmlib

from   pmlib.arbiters import RoundRobinArbiterEn

class OutputCtrl (Model):

  @capture_args
  def __init__( s, netmsg_params ):

    # Interface Ports

    s.reqs     = InPort  ( 3 )
    s.out_rdy  = InPort  ( 1 )

    s.grants   = OutPort ( 3 )
    s.xbar_sel = OutPort ( 2 )
    s.out_val  = OutPort ( 1 )

#--- gen-harness : begin cut ---------------------------------------------

    # Temp Wires / Model Instantiations

    s.arb      = RoundRobinArbiterEn( 3 )

    connect( s.arb.en,     s.out_rdy )
    connect( s.arb.reqs,   s.reqs    )
    connect( s.arb.grants, s.grants  )

  @combinational
  def comb( s ):

    if   ( s.grants.value == 0b001 ):
      s.xbar_sel.value = 0
    elif ( s.grants.value == 0b010 ):
      s.xbar_sel.value = 1
    elif ( s.grants.value == 0b100 ):
      s.xbar_sel.value = 2
    else:
      s.xbar_sel.value = 0

    s.out_val.value = \
      ( s.grants.value & s.reqs.value ) != 0

#--- gen-harness : end cut ---------------------------------------------
