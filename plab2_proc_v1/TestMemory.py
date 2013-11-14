#=========================================================================
# TestMemory with Multiple Ports
#=========================================================================
# This model implements a behavioral Test Memory which is parameterized
# based on the number of memory request/response ports and includes random
# delays for responses.

from new_pymtl import *
from new_pmlib.ValRdyBundle import InValRdyBundle, OutValRdyBundle
import new_pmlib
import mem_msgs

from TestSimpleMemory import TestSimpleMemory
# the random delay is part of the new_pmlib, but not simple memory so far
from new_pmlib.TestRandomDelay  import TestRandomDelay

class TestMemory (Model):

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( self, memreq_params, memresp_params, nports,
                max_mem_delay = 0, mem_nbytes=2**20 ):

    # Local constant - store the number of ports

    self.nports = nports

    # List of memory request port bundles

    self.reqs = [ InValRdyBundle( memreq_params.nbits ) for x in
                         xrange( nports ) ]

    # List of memory response msg, val, rdy ports

    self.resps = [ OutValRdyBundle( memresp_params.nbits ) for x in
                         xrange( nports ) ]

    # delay responses

    self.delay_resps = [ TestRandomDelay( memresp_params.nbits,
                                          max_mem_delay )
                         for x in xrange( nports ) ]

    # simple test memory with no delays

    self.mem = TestSimpleMemory( memreq_params, memresp_params,
                                 nports, mem_nbytes )
    # List of Unpack models

    self.memreq = [ mem_msgs.MemReqFromBits( memreq_params ) for x in
                    xrange( nports ) ]

    # List of Pack models

    self.memresp = [ mem_msgs.MemRespFromBits( memresp_params ) for x in
                     xrange( nports ) ]


  def elaborate_logic( self ):
    # Connect memreq_msg port list to Unpack port list

    for i in xrange( self.nports ):
      self.connect( self.reqs[i].msg, self.memreq[i].bits )

    # Connect memresp_msg port list to Pack port list

    for i in xrange( self.nports ):
      self.connect( self.delay_resps[i].out.msg, self.memresp[i].bits )

    # Connect

    for i in xrange( self.nports ):

      # Connect memory inputs

      self.connect( self.reqs[i],  self.mem.reqs[i] )

      # Connect memory outputs to random delays

      self.connect( self.mem.resps[i], self.delay_resps[i].in_ )

      # Connect random delays to memory outputs

      self.connect( self.delay_resps[i].out, self.resps[i] )


  #-----------------------------------------------------------------------
  # load memory function
  #-----------------------------------------------------------------------
  # load memory function accepts a section address and a list of bytes to
  # load the memory data structure.
  # section_len, section_addr, section_data encapsulated in a helper
  # function?

  def load_memory( self, section_list ):

    self.mem.load_memory( section_list )

  #-----------------------------------------------------------------------
  # Line tracing
  #-----------------------------------------------------------------------

  def line_trace( self ):

    memreq_str   = ''
    memresp_str  = ''
    memtrace_str = ''

    for i in xrange( self.nports ):
      memreq_str  = \
        new_pmlib.valrdy.valrdy_to_str( self.memreq[i].line_trace(),
          self.reqs[i].val, self.reqs[i].rdy )

      memresp_str = \
        new_pmlib.valrdy.valrdy_to_str( self.memresp[i].line_trace(),
          self.resps[i].val, self.resps[i].rdy )

      memtrace_str += "|{} () {}" \
        .format( memreq_str, memresp_str )

    return memtrace_str
