#=========================================================================
# Router
#=========================================================================

from   pymtl import *
import pmlib

from math import ceil, log

from pmlib.net_msgs    import NetMsgParams
from pmlib.queues      import NormalQueue
from InputTerminalCtrl import InputTerminalCtrl
from InputCtrl         import InputCtrl
from OutputCtrl        import OutputCtrl
from Crossbar          import Crossbar

class RouterCtrl (Model):

  @capture_args
  def __init__( s, router_id, num_routers,  netmsg_params, num_entries ):

    # Local Parameters

    buffer_nbits    = int( ceil( log( num_entries, 2 ) ) ) + 1
    s.router_id     = router_id
    s.netmsg_params = netmsg_params

    #---------------------------------------------------------------------
    # Interface Ports
    #---------------------------------------------------------------------

    # Port 0 - Terminal

    s.dest0         = InPort  ( s.netmsg_params.srcdest_nbits )
    s.in0_deq_val   = InPort  ( 1 )
    s.in0_deq_rdy   = OutPort ( 1 )
    s.out0_val      = OutPort ( 1 )
    s.out0_rdy      = InPort  ( 1 )
    s.xbar_sel0     = OutPort ( 2 )

    # Port 1 - West Side

    s.dest1         = InPort  ( s.netmsg_params.srcdest_nbits )
    s.in1_deq_val   = InPort  ( 1 )
    s.in1_deq_rdy   = OutPort ( 1 )
    s.out1_val      = OutPort ( 1 )
    s.out1_rdy      = InPort  ( 1 )
    s.num_free_west = InPort  ( buffer_nbits )
    s.xbar_sel1     = OutPort ( 2 )

    # Port 2 - East Side

    s.dest2         = InPort  ( s.netmsg_params.srcdest_nbits )
    s.in2_deq_val   = InPort  ( 1 )
    s.in2_deq_rdy   = OutPort ( 1 )
    s.out2_val      = OutPort ( 1 )
    s.out2_rdy      = InPort  ( 1 )
    s.num_free_east = InPort  ( buffer_nbits )
    s.xbar_sel2     = OutPort ( 2 )

    # Wires

    s.inreqs0       = Wire ( 3 )
    s.inreqs1       = Wire ( 3 )
    s.inreqs2       = Wire ( 3 )

    s.ingrants0     = Wire ( 3 )
    s.ingrants1     = Wire ( 3 )
    s.ingrants2     = Wire ( 3 )

    s.outreqs0      = Wire ( 3 )
    s.outreqs1      = Wire ( 3 )
    s.outreqs2      = Wire ( 3 )

    s.outgrants0    = Wire ( 3 )
    s.outgrants1    = Wire ( 3 )
    s.outgrants2    = Wire ( 3 )

#--- gen-harness : begin cut ---------------------------------------------

    #---------------------------------------------------------------------
    # Static elaboration
    #---------------------------------------------------------------------

    # InputCtrl - Terminal

    s.inctrl_term = m = InputTerminalCtrl( router_id, num_routers, buffer_nbits,
                                           netmsg_params )
    connect({
      m.deq_val       : s.in0_deq_val,
      m.dest          : s.dest0,
      m.num_free_east : s.num_free_east,
      m.num_free_west : s.num_free_west,
      m.deq_rdy       : s.in0_deq_rdy,
    })

    # InputCtrl - West

    s.inctrl_west = m = InputCtrl( router_id, num_routers, netmsg_params )
    connect({
      m.deq_val : s.in1_deq_val,
      m.dest    : s.dest1,
      m.deq_rdy : s.in1_deq_rdy,
    })

    # InputCtrl - East

    s.inctrl_east = m = InputCtrl( router_id, num_routers, netmsg_params )
    connect({
      m.deq_val : s.in2_deq_val,
      m.dest    : s.dest2,
      m.deq_rdy : s.in2_deq_rdy,
    })

    # OutputCtrl - Terminal

    s.outctrl_term = m = OutputCtrl( netmsg_params )
    connect({
      m.out_rdy  : s.out0_rdy,
      m.xbar_sel : s.xbar_sel0,
      m.out_val  : s.out0_val
    })

    # OutputCtrl - West

    s.outctrl_west = m = OutputCtrl( netmsg_params )
    connect({
      m.out_rdy  : s.out1_rdy,
      m.xbar_sel : s.xbar_sel1,
      m.out_val  : s.out1_val
    })

    # OutputCtrl - East

    s.outctrl_east = m = OutputCtrl( netmsg_params )
    connect({
      m.out_rdy  : s.out2_rdy,
      m.xbar_sel : s.xbar_sel2,
      m.out_val  : s.out2_val
    })

    # requests / grants connections

    connect( s.outctrl_term.reqs[0], s.inctrl_term.reqs[0] )
    connect( s.outctrl_term.reqs[1], s.inctrl_west.reqs[0] )
    connect( s.outctrl_term.reqs[2], s.inctrl_east.reqs[0] )

    connect( s.outctrl_west.reqs[0], s.inctrl_term.reqs[1] )
    connect( s.outctrl_west.reqs[1], s.inctrl_west.reqs[1] )
    connect( s.outctrl_west.reqs[2], s.inctrl_east.reqs[1] )

    connect( s.outctrl_east.reqs[0],  s.inctrl_term.reqs[2] )
    connect( s.outctrl_east.reqs[1],  s.inctrl_west.reqs[2] )
    connect( s.outctrl_east.reqs[2],  s.inctrl_east.reqs[2] )

    connect( s.inctrl_term.grants[0], s.outctrl_term.grants[0] )
    connect( s.inctrl_term.grants[1], s.outctrl_west.grants[0] )
    connect( s.inctrl_term.grants[2], s.outctrl_east.grants[0] )

    connect( s.inctrl_west.grants[0], s.outctrl_term.grants[1] )
    connect( s.inctrl_west.grants[1], s.outctrl_west.grants[1] )
    connect( s.inctrl_west.grants[2], s.outctrl_east.grants[1] )

    connect( s.inctrl_east.grants[0], s.outctrl_term.grants[2] )
    connect( s.inctrl_east.grants[1], s.outctrl_west.grants[2] )
    connect( s.inctrl_east.grants[2], s.outctrl_east.grants[2] )

#--- gen-harness : end cut ---------------------------------------------

class RouterDpath (Model):

  @capture_args
  def __init__( s, netmsg_params, num_entries ):

    # Local Parameters

    buffer_nbits   = int( ceil( log( num_entries, 2 ) ) ) + 1

    #---------------------------------------------------------------------
    # Interface Ports
    #---------------------------------------------------------------------

    # Ports 0 - Terminal

    s.in0_enq_msg   = InPort  ( netmsg_params.nbits )
    s.in0_enq_val   = InPort  ( 1 )
    s.in0_enq_rdy   = OutPort ( 1 )

    s.in0_dest      = OutPort ( netmsg_params.srcdest_nbits )
    s.in0_deq_val   = OutPort ( 1 )
    s.in0_deq_rdy   = InPort  ( 1 )

    s.xbar_sel0     = InPort  ( 2 )
    s.out0_msg      = OutPort ( netmsg_params.nbits )

    # Ports 1 - West Side

    s.in1_enq_msg   = InPort  ( netmsg_params.nbits )
    s.in1_enq_val   = InPort  ( 1 )
    s.in1_enq_rdy   = OutPort ( 1 )

    s.in1_dest      = OutPort ( netmsg_params.srcdest_nbits )
    s.in1_deq_val   = OutPort ( 1 )
    s.in1_deq_rdy   = InPort  ( 1 )
    s.num_free_west = OutPort ( buffer_nbits )

    s.xbar_sel1     = InPort  ( 2 )
    s.out1_msg      = OutPort ( netmsg_params.nbits )

    # Ports 2 - East Side

    s.in2_enq_msg   = InPort  ( netmsg_params.nbits )
    s.in2_enq_val   = InPort  ( 1 )
    s.in2_enq_rdy   = OutPort ( 1 )

    s.in2_dest      = OutPort ( netmsg_params.srcdest_nbits )
    s.in2_deq_val   = OutPort ( 1 )
    s.in2_deq_rdy   = InPort  ( 1 )
    s.num_free_east = OutPort ( buffer_nbits )

    s.xbar_sel2     = InPort  ( 2 )
    s.out2_msg      = OutPort ( netmsg_params.nbits )

#--- gen-harness : begin cut ---------------------------------------------

    #---------------------------------------------------------------------
    # Static elaboration
    #---------------------------------------------------------------------

    # Input Queues

    s.in0_queue = m = NormalQueue( num_entries, netmsg_params.nbits )
    connect({
      m.enq_bits         : s.in0_enq_msg,
      m.enq_val          : s.in0_enq_val,
      m.enq_rdy          : s.in0_enq_rdy,
      m.deq_val          : s.in0_deq_val,
      m.deq_rdy          : s.in0_deq_rdy
    })

    connect( s.in0_queue.deq_bits[ netmsg_params.dest_slice ], s.in0_dest )

    s.in1_queue = m = NormalQueue( num_entries, netmsg_params.nbits )
    connect({
      m.enq_bits         : s.in1_enq_msg,
      m.enq_val          : s.in1_enq_val,
      m.enq_rdy          : s.in1_enq_rdy,
      m.deq_val          : s.in1_deq_val,
      m.deq_rdy          : s.in1_deq_rdy,
      m.num_free_entries : s.num_free_west
    })

    connect( s.in1_queue.deq_bits[ netmsg_params.dest_slice ], s.in1_dest )

    s.in2_queue = m = NormalQueue( num_entries, netmsg_params.nbits )
    connect({
      m.enq_bits         : s.in2_enq_msg,
      m.enq_val          : s.in2_enq_val,
      m.enq_rdy          : s.in2_enq_rdy,
      m.deq_val          : s.in2_deq_val,
      m.deq_rdy          : s.in2_deq_rdy,
      m.num_free_entries : s.num_free_east
    })

    connect( s.in2_queue.deq_bits[ netmsg_params.dest_slice ], s.in2_dest )

    # Crossbar

    s.crossbar = m = Crossbar( 3, netmsg_params.nbits )
    connect({
      m.in_[0] : s.in0_queue.deq_bits,
      m.sel[0] : s.xbar_sel0,
      m.out[0] : s.out0_msg,
      m.in_[1] : s.in1_queue.deq_bits,
      m.sel[1] : s.xbar_sel1,
      m.out[1] : s.out1_msg,
      m.in_[2] : s.in2_queue.deq_bits,
      m.sel[2] : s.xbar_sel2,
      m.out[2] : s.out2_msg
    })

#--- gen-harness : end cut ---------------------------------------------

class Router (Model):

  @capture_args
  def __init__( s, router_id, num_routers, num_messages, payload_nbits, num_entries ):

    # Local Parameters

    s.netmsg_params = NetMsgParams( num_routers, num_messages, payload_nbits )
    s.router_id     = router_id

    #---------------------------------------------------------------------
    # Interface Ports
    #---------------------------------------------------------------------

    # Input Port 0 - Terminal

    s.in0_msg  = InPort  ( s.netmsg_params.nbits )
    s.in0_val  = InPort  ( 1 )
    s.in0_rdy  = OutPort ( 1 )

    # Input Port 1 - West Side

    s.in1_msg  = InPort  ( s.netmsg_params.nbits )
    s.in1_val  = InPort  ( 1 )
    s.in1_rdy  = OutPort ( 1 )

    # Input Port 2 - East Side

    s.in2_msg  = InPort  ( s.netmsg_params.nbits )
    s.in2_val  = InPort  ( 1 )
    s.in2_rdy  = OutPort ( 1 )

    # Output Port 0 - Terminal

    s.out0_msg = OutPort ( s.netmsg_params.nbits )
    s.out0_val = OutPort ( 1 )
    s.out0_rdy = InPort  ( 1 )

    # Output Port 1 - West Side

    s.out1_msg = OutPort ( s.netmsg_params.nbits )
    s.out1_val = OutPort ( 1 )
    s.out1_rdy = InPort  ( 1 )

    # Output Port 2 - East Side

    s.out2_msg = OutPort ( s.netmsg_params.nbits )
    s.out2_val = OutPort ( 1 )
    s.out2_rdy = InPort  ( 1 )

    #---------------------------------------------------------------------
    # Static elaboration
    #---------------------------------------------------------------------

    s.ctrl  = RouterCtrl  ( s.router_id, num_routers, s.netmsg_params, num_entries )
    s.dpath = RouterDpath ( s.netmsg_params, num_entries )

#--- gen-harness : begin  cut ---------------------------------------------

    # ctrl unit connections

    connect( s.ctrl.out0_val, s.out0_val )
    connect( s.ctrl.out0_rdy, s.out0_rdy )
    connect( s.ctrl.out1_val, s.out1_val )
    connect( s.ctrl.out1_rdy, s.out1_rdy )
    connect( s.ctrl.out2_val, s.out2_val )
    connect( s.ctrl.out2_rdy, s.out2_rdy )

    # dpath connections

    connect( s.dpath.in0_enq_msg, s.in0_msg  )
    connect( s.dpath.in0_enq_val, s.in0_val  )
    connect( s.dpath.in0_enq_rdy, s.in0_rdy  )
    connect( s.dpath.in1_enq_msg, s.in1_msg  )
    connect( s.dpath.in1_enq_val, s.in1_val  )
    connect( s.dpath.in1_enq_rdy, s.in1_rdy  )
    connect( s.dpath.in2_enq_msg, s.in2_msg  )
    connect( s.dpath.in2_enq_val, s.in2_val  )
    connect( s.dpath.in2_enq_rdy, s.in2_rdy  )
    connect( s.dpath.out0_msg,    s.out0_msg )
    connect( s.dpath.out1_msg,    s.out1_msg )
    connect( s.dpath.out2_msg,    s.out2_msg )

    # control signals (ctrl -> dpath)

    connect( s.ctrl.in0_deq_rdy, s.dpath.in0_deq_rdy )
    connect( s.ctrl.xbar_sel0,   s.dpath.xbar_sel0   )
    connect( s.ctrl.in1_deq_rdy, s.dpath.in1_deq_rdy )
    connect( s.ctrl.xbar_sel1,   s.dpath.xbar_sel1   )
    connect( s.ctrl.in2_deq_rdy, s.dpath.in2_deq_rdy )
    connect( s.ctrl.xbar_sel2,   s.dpath.xbar_sel2   )

    # status signals (ctrl <- dpath)

    connect( s.ctrl.dest0,         s.dpath.in0_dest      )
    connect( s.ctrl.in0_deq_val,   s.dpath.in0_deq_val   )
    connect( s.ctrl.dest1,         s.dpath.in1_dest      )
    connect( s.ctrl.in1_deq_val,   s.dpath.in1_deq_val   )
    connect( s.ctrl.num_free_west, s.dpath.num_free_west )
    connect( s.ctrl.dest2,         s.dpath.in2_dest      )
    connect( s.ctrl.in2_deq_val,   s.dpath.in2_deq_val   )
    connect( s.ctrl.num_free_east, s.dpath.num_free_east )

#--- gen-harness : end  cut ---------------------------------------------

    # CONNECT CONTROL AND DATAPATH UNITS HERE
