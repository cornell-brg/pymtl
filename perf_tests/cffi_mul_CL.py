from new_pymtl import *


class IterMul( Model ):

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( s ):

    # TODO: fix, this should be 32 bits! (since we have msga & msgb field)
    s.in_     = InValRdyBundle ( 64 )
    s.out     = OutValRdyBundle( 32 )

  #-----------------------------------------------------------------------
  # Elaborate Logic
  #-----------------------------------------------------------------------

  def elaborate_logic( s ):
    # Buffer to hold message

    s.buf_a     = Bits( 64, 0 )
    s.buf_b     = Bits( 32, 0 )
    s.buf_full  = False

    s.result    = Bits( 64, 0 )
    s.signed    = 0

    # TODO: temporary
    s.in_go     = False
    s.out_go    = False
    s.b_is_zero = False
    s.a = 0
    s.b = 0
    s.a_msb = 0
    s.b_msb = 0
    s.shamt = 0
    s.x = 0

    #-----------------------------------------------------------------------
    # Tick
    #-----------------------------------------------------------------------

    @s.tick
    def logic():

      # At the end of the cycle, we AND together the val/rdy bits to
      # determine if the input/output message transactions occured.

      s.in_go  = s.in_.val and s.in_.rdy
      s.out_go = s.out.val and s.out.rdy
      #in_go  = s.in_.val and s.in_.rdy
      #out_go = s.out.val and s.out.rdy

      # If the output transaction occured, then clear the buffer full bit.
      # Note that we do this _first_ before we process the input
      # transaction so we can essentially pipeline this control logic.

      #if out_go:
      if s.out_go:
        s.buf_full = False

      # If the input transaction occured, then write the input message into
      # our internal buffer and update the buffer full bit

      #if in_go:
      if s.in_go:

        # Initialize variables

        #s.result      = Bits( 64, 0 )
        #s.buf_full    = True
        #s.b_is_zero   = False
        #s.signed      = s.in_.msg[63] ^ s.in_.msg[31]

        s.result      = 0
        s.buf_full    = True
        s.b_is_zero   = False

        s.a_msb         = s.in_.msga & 0x80000000
        s.b_msb         = s.in_.msgb & 0x80000000
        s.signed      = s.a_msb ^ s.b_msb

        # Unsign negative inputs

        #if s.in_.msg[63]: s.buf_a = zext( ~s.in_.msg[32:64] + 1, 64 )
        #else:             s.buf_a = zext(  s.in_.msg[32:64]    , 64 )

        #if s.in_.msg[31]: s.buf_b = ~s.in_.msg[ 0:32] + 1
        #else:             s.buf_b =  s.in_.msg[ 0:32]

        if s.a_msb: s.buf_a = zext( ~s.in_.msga + 1, 64 )
        else:       s.buf_a = zext(  s.in_.msga    , 64 )

        if s.b_msb: s.buf_b = ~s.in_.msgb + 1
        else:       s.buf_b =  s.in_.msgb

        # TODO: This is necessary to get python & C implementations identical.
        #
        #       Despite s.buf_b being meant to be a 32bit field, it becomes
        #       64 bits (in Python) after the add operation. (I think).
        #       For negative values the top 32 bits of s.buf_b all becomes 1s,
        #       causing the algorithm to perform 2x as many cycles as necessary!
        #
        #       This didn't happen in C because they are unsigned ints.
        #
        s.buf_b = s.buf_b & 0xFFFFFFFF

      # Else condition unnecessary, but forces a stall cycle in order to
      # make the CL ncycles match the RTL ncycles!

      else:

        # Determine shift amount based on trailing 0s in buf_b

        #s.shamt = reverse_priority_encoder( s.buf_b >> 1 ) + 1
        s.x = s.buf_b >> 1
        s.shamt = 0

        # http://graphics.stanford.edu/~seander/bithacks.html#ZerosOnRightLinear
        if s.x > 0:
          # Set v's trailing 0s to 1s and zero rest
          s.x = (s.x ^ (s.x - 1)) >> 1
          while s.x != 0:
            s.shamt += 1
            s.x = s.x >> 1
        else:
          s.shamt = 31
        s.shamt += 1
        #s.shamt = 1  # DEBUG: uncomment if you want non-varlatency behavior

        # Calculate result for this iteration if LSB of b is set

        #if s.buf_b[0]:
        if s.buf_b & 0x1:
          s.result = s.result + s.buf_a

        # Update a and b buffers, test for termination

        # TODO: this check is necessary as a C workaround!
        if s.shamt < 32:
          s.buf_a = s.buf_a << s.shamt
          s.buf_b = s.buf_b >> s.shamt
        else:
          s.buf_a = 0
          s.buf_b = 0

        s.b_is_zero = ( s.buf_b == 0 )

      # If either of the inputs were signed, make sure the output is
      # signed too

      if not s.signed:
        #s.out.msg.next =  s.result[0:32]
        s.out.msga.next =  s.result & 0xFFFFFFFF
      else:
        #s.out.msg.next = ~s.result[0:32] + 1
        s.out.msga.next =  (~(s.result & 0xFFFFFFFFF) + 1) & 0xFFFFFFFF

      # The output message if valid if the buffer is full

      s.out.val.next = s.buf_full and s.b_is_zero
      s.in_.rdy.next = not s.buf_full

  #-----------------------------------------------------------------------
  # Line Trace
  #-----------------------------------------------------------------------

  def line_trace( s ):

    line_trace_str = "{} {} | {}".format( s.buf_a, s.buf_b, s.result[0:32] )

    return "{} ({}) {}".format( s.in_, line_trace_str, s.out )

#-------------------------------------------------------------------------
# reverse_priority_encoder utility function
#-------------------------------------------------------------------------
# Takes a Bits object and returns the position of the lowest set bit.
def reverse_priority_encoder( bits ):
  x = bits ^ (bits - 1)
  c = 0
  while(x > 0):
    x &= x-1
    c+=1
  return c-1 if bits != 0 else 32

#def reverse_priority_encoder( bits ):
#  uint = bits.uint()
#  lsb  = (uint & -uint).bit_length() - 1
#
#  # If uint == 0, then lsb == -1, just return 0 in this case
#  return lsb if lsb >= 0 else 0


class ValRdyBundle( PortBundle ):

  #-----------------------------------------------------------------------
  # __init__
  #-----------------------------------------------------------------------
  # Interface for the ValRdy PortBundle.
  def __init__( self, nbits ):
    self.msga = InPort ( nbits )
    self.msgb = InPort ( nbits )
    self.val  = InPort ( 1 )
    self.rdy  = OutPort( 1 )

  #-----------------------------------------------------------------------
  # to_str
  #-----------------------------------------------------------------------
  def to_str( self, msg=None ):
    msg = self.msg if None else msg
    return valrdy_to_str( msg, self.val, self.rdy )

  #-----------------------------------------------------------------------
  # __str__
  #-----------------------------------------------------------------------
  def __str__( self ):
    return valrdy_to_str( self.msg, self.val, self.rdy )

#-------------------------------------------------------------------------
# Create InValRdyBundle and OutValRdyBundle
#-------------------------------------------------------------------------
InValRdyBundle, OutValRdyBundle = create_PortBundles( ValRdyBundle )
