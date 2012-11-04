#=========================================================================
# net_msgs
#=========================================================================
# This module contains helper classes for working with network messages.

from   pymtl import *
import math

#=========================================================================
# Network Messages
#=========================================================================
# A network message consists of the destination, source and payload fields.
#
# Network Message Format:
#
#  +------+------+---------------+
#  | dest | src  | payload_nbits |
#  +------+------+---------------+
#
# The network message is parameterized for given source/destination
# bitwidth based on the number of routers present in the network and the
# payload bitwidth. For example, srcdest_nbits = 3, payload_nbits = 32,
# would have a network message format as below:
#
# 37   35 34  32 31             0
# +------+------+----------------+
# | dest | src  | payload        |
# +------+------+----------------+
#
# We include a model that can unpack/pack a message from/to bits. This
# should be translatable because it uses pure structural conectivity.
# Eventually, all of this should be replaced by a BitsStruct.

#-------------------------------------------------------------------------
# NetMsgParams
#-------------------------------------------------------------------------

class NetMsgParams:

  def __init__( self, srcdest_nbits, payload_nbits ):

    # Specify the size of each field

    self.srcdest_nbits = srcdest_nbits
    self.payload_nbits = payload_nbits

    # Total size in bits

    self.nbits = 0
    self.nbits += self.payload_nbits
    self.nbits += 2*self.srcdest_nbits

    # Specify the location of each field

    pos = self.nbits

    self.dest_slice = slice( pos - self.srcdest_nbits, pos )
    pos -= self.srcdest_nbits

    self.src_slice = slice( pos - self.srcdest_nbits, pos )
    pos -= self.srcdest_nbits

    self.payload_slice = slice( pos - self.payload_nbits, pos )
    pos -= self.payload_nbits

  def mk_msg( self, dest, src, payload ):

    bits = Bits( self.nbits )
    bits[ self.dest_slice    ] = dest
    bits[ self.src_slice     ] = src
    bits[ self.payload_slice ] = payload

    return bits

#-------------------------------------------------------------------------
# NetMsgFromBits
#-------------------------------------------------------------------------

class NetMsgFromBits (Model):

  def __init__( self, netmsg_params ):

    self.bits     = InPort  ( netmsg_params.nbits         )

    self.dest     = OutPort ( netmsg_params.srcdest_nbits )
    self.src      = OutPort ( netmsg_params.srcdest_nbits )
    self.payload  = OutPort ( netmsg_params.payload_nbits )

    self.netmsg_params = netmsg_params

    # Connections

    connect( self.bits[ self.netmsg_params.dest_slice    ], self.dest    )
    connect( self.bits[ self.netmsg_params.src_slice     ], self.src     )
    connect( self.bits[ self.netmsg_params.payload_slice ], self.payload )

  def line_trace( self ):
    return "{}:{}:{}" \
      .format( self.dest.value, self.src.value, self.payload.value )

#-------------------------------------------------------------------------
# NetMsgToBits
#-------------------------------------------------------------------------

class NetMsgToBits (Model):

  def __init__( self, netmsg_params ):

    self.dest    = InPort  ( netmsg_params.srcdest_nbits )
    self.src     = InPort  ( netmsg_params.srcdest_nbits )
    self.payload = InPort  ( netmsg_params.payload_nbits )

    self.bits    = OutPort ( netmsg_params.nbits         )

    self.netmsg_params = netmsg_params

    # Connections

    connect( self.bits[ self.netmsg_params.dest_slice     ], self.dest    )
    connect( self.bits[ self.netmsg_params.src_slice      ], self.src     )
    connect( self.bits[ self.netmsg_params.payload_slice  ], self.payload )

  def line_trace( self ):
    return "{}:{}:{}" \
      .format( self.dest.value, self.src.value, self.payload.value )
