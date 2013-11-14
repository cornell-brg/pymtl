#=========================================================================
# TestMemory with Multiple Ports
#=========================================================================
# This model implements a behavioral Test Memory which is parameterized
# based on the number of memory request/response ports.

from new_pymtl import *
from new_pmlib.ValRdyBundle import InValRdyBundle, OutValRdyBundle
import new_pmlib
import mem_msgs

class TestSimpleMemory (Model):

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( self, memreq_params, memresp_params, nports,
                mem_nbytes=2**20 ):

    # Local constant - store the number of ports

    self.nports = nports
    self.mem_nbytes = mem_nbytes

    # List of memory request port bundles

    self.reqs = [ InValRdyBundle( memreq_params.nbits ) for x in
                         xrange( nports ) ]

    # List of memory response msg, val, rdy ports

    self.resps = [ OutValRdyBundle( memresp_params.nbits ) for x in
                         xrange( nports ) ]

    # Memory message parameters

    self.memreq_params  = memreq_params
    self.memresp_params = memresp_params

    # Checks

    assert self.memreq_params.data_nbits  % 8 == 0
    assert self.memresp_params.data_nbits % 8 == 0

    # List of Unpack models

    self.memreq = [ mem_msgs.MemReqFromBits( memreq_params ) for x in
                    xrange( nports ) ]

    # List of Pack models

    self.memresp = [ mem_msgs.MemRespToBits( memresp_params ) for x in
                     xrange( nports ) ]

    # Buffers to hold memory request messages

    self.memreq_type = [ 0 for x in xrange( self.nports ) ]
    self.memreq_addr = [ 0 for x in xrange( self.nports ) ]
    self.memreq_len  = [ 0 for x in xrange( self.nports ) ]
    self.memreq_data = [ 0 for x in xrange( self.nports ) ]
    self.memreq_full = [ False for x in xrange( self.nports ) ]
    self.memreq_full_ = [ Wire(1) for x in xrange( self.nports ) ]
    self.memreq_halt_ = [ Wire(1) for x in xrange( self.nports ) ]

    # Input Output Transaction Signals

    self.memreq_go  = [0]*self.nports
    self.memresp_go = [0]*self.nports

    # Actual memory

    self.mem = bytearray( self.mem_nbytes )

    self.amo_reqs = set()


  def elaborate_logic( self ):

    # Connect memreq_msg port list to Unpack port list

    for i in xrange( self.nports ):
      self.connect( self.reqs[i].msg, self.memreq[i].bits )

    # Connect memresp_msg port list to Pack port list

    for i in xrange( self.nports ):
      self.connect( self.resps[i].msg, self.memresp[i].bits )


    #---------------------------------------------------------------------
    # Tick
    #---------------------------------------------------------------------

    @self.posedge_clk
    def tick():

      for i in xrange( self.nports ):

        # At the end of the cycle, we AND together the val/rdy bits to
        # determine if the request/memresp message transactions occured.

        self.memreq_go[i]  = self.reqs[i].val and self.reqs[i].rdy
        self.memresp_go[i] = self.resps[i].val and self.resps[i].rdy

        # If the memresp transaction occured, then clear the buffer full bit
        # Note that we do this _first_ before we process the request
        # transaction so we can essentially pipeline this control logic.

        if self.memresp_go[i]:
          self.memreq_full[i] = False
          # if the next is set twice, it does not work, so we only set it
          # if we don't also have a request
          self.memreq_full_[i].next = 0

        # If the request transaction occured, then write the request message
        # into our internal buffer and update the buffer full bit

        if self.memreq_go[i] or self.memreq_halt_[i]:

          if self.memreq_go[i]:
            self.memreq_type[i] = self.memreq[i].type_.value.uint()
            self.memreq_addr[i] = self.memreq[i].addr.value.uint()
            self.memreq_len[i]  = self.memreq[i].len_.value.uint()
            self.memreq_data[i] = self.memreq[i].data.value[:]
          self.memreq_full[i] = True
          self.memreq_full_[i].next = 1

          # When len is zero, then we use all of the data

          nbytes = self.memreq_len[i]
          if self.memreq_len[i] == 0:
            nbytes = self.memreq_params.data_nbits/8

          read = (self.memreq_type[i] == self.memreq_params.type_read) or \
                 (self.memreq_type[i] == self.memreq_params.type_amo_read)

          write = (self.memreq_type[i] == self.memreq_params.type_write) or \
                  (self.memreq_type[i] == self.memreq_params.type_amo_write)

          amo = (self.memreq_type[i] == self.memreq_params.type_amo_read) or \
                (self.memreq_type[i] == self.memreq_params.type_amo_write)

          # Handle a read request

          if read:

            # get the word-indexed address
            addr = self.memreq_addr[i] & 0xfffffffc

            if addr in self.amo_reqs:
              self.memreq_full[i] = False
              self.memreq_full_[i].next = 0
              self.memreq_halt_[i].next = 1
              #print addr, "in amo_reqs", self.amo_reqs, "read"
              continue

            if amo:
              self.amo_reqs.add( addr )
              #print addr, "added to amo_reqs", self.amo_reqs, "read"

            self.memreq_halt_[i].next = 0

            # Copy the bytes from the bytearray into read data bits

            read_data = Bits( self.memreq_params.data_nbits )
            for j in xrange( nbytes ):
              read_data[j*8:j*8+8] = self.mem[ self.memreq_addr[i] + j ]

            # Create the response message

            self.memresp[i].type_.next = self.memresp_params.type_read
            self.memresp[i].len_.next  = self.memreq_len[i]
            self.memresp[i].data.next  = read_data

          # Handle a write request

          elif write:

            # get the word-indexed address
            addr = self.memreq_addr[i] & 0xfffffffc

            if (not amo) and (addr in self.amo_reqs):
              self.memreq_full[i] = False
              self.memreq_full_[i].next = 0
              self.memreq_halt_[i].next = 1
              #print addr, "in amo_reqs", self.amo_reqs, "write"
              continue

            if amo:
              self.amo_reqs.remove( addr )
              #print addr, "removed from amo_reqs", self.amo_reqs, "write"

            self.memreq_halt_[i].next = 0

            # Copy write data bits into bytearray

            write_data = self.memreq_data[i]
            for j in xrange( nbytes ):

              self.mem[ self.memreq_addr[i] + j ] = \
                                    write_data[j*8:j*8+8].uint()

            # Create the response message

            self.memresp[i].type_.next = self.memresp_params.type_write
            self.memresp[i].len_.next  = 0
            self.memresp[i].data.next  = 0

          elif self.memreq_type[i] == self.memreq_params.type_amo_read:
            print "AMO READ", self.memreq_addr[i]

          elif self.memreq_type[i] == self.memreq_params.type_amo_write:
            print "AMO WRITE", self.memreq_addr[i]



      for i in xrange( self.nports ):
        # The memresp message if valid if the buffer is full

        self.resps[i].val.next = self.memreq_full[i]


    #-----------------------------------------------------------------------
    # Combinational Logic
    #-----------------------------------------------------------------------
    # We model the TestSimpleMemory to behave like a normal queue. Instead
    # of
    # combinationally hooking up the memresp_rdy to memreq_rdy, we see if
    # there is anything present in the buffer or not, to calculate request
    # ready signal.

    @self.combinational
    def comb():

      # Iterate over the port list

      for i in xrange( self.nports ):
        self.reqs[i].rdy.value = ( not self.memreq_full_[i] or  \
                                         self.resps[i].rdy ) and not \
                                         self.memreq_halt_[i]




  #-----------------------------------------------------------------------
  # load memory function
  #-----------------------------------------------------------------------
  # load memory function accepts a section address and a list of bytes to
  # load the memory data structure.
  # section_len, section_addr, section_data encapsulated in a helper
  # function?

  def load_memory( self, section_list ):

    section_addr = section_list[0]
    section_data = section_list[1]
    section_len  = len( section_data )

    assert len(self.mem) > (section_addr + section_len)
    self.mem[ section_addr : section_addr + section_len ] = section_data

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

      if self.reqs[i].rdy:
        memreq_str = "R" + memreq_str
      else:
        memreq_str = " " + memreq_str

      if self.reqs[i].val:
        memreq_str = "V" + memreq_str
      else:
        memreq_str = " " + memreq_str

      if self.memreq_full[i]:
        memreq_str = "F" + memreq_str
      else:
        memreq_str = " " + memreq_str

      memresp_str = \
        new_pmlib.valrdy.valrdy_to_str( self.memresp[i].line_trace(),
          self.resps[i].val, self.resps[i].rdy )

      if self.resps[i].rdy:
        memresp_str = "R" + memresp_str
      else:
        memresp_str = " " + memresp_str

      if self.resps[i].val:
        memresp_str = "V" + memresp_str
      else:
        memresp_str = " " + memresp_str

      memtrace_str += "|{} () {}" \
        .format( memreq_str, memresp_str )

    return memtrace_str

