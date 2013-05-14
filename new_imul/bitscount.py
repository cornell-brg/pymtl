#=========================================================================
# Bits counters for imul
#=========================================================================

from new_pymtl import *

from new_pmlib.arith import RightLogicalShifter

#-------------------------------------------------------------------------
# Bits Counter Tree Style
#-------------------------------------------------------------------------
# Count how many ones are in the input.
# The other style is to use several small Lookup Tables and add together
# the results.

class PopCount32( Model ):

  def __init__( s ):
    s.in_  = InPort  ( 32 )
    s.out  = OutPort ( 6 )

  def elaborate_logic( s ):

    # Count how many ones are in the input. Start by counting the
    # neighbour two bits, then count neighbour four bits, until
    # neighbour 16 bits. Each result is stored in different space of the
    # data so they don't interfere with each other.

    # TODO: workaround for sensitivity list limitation... fix

    s.temp0 = Wire( 32 )
    s.temp1 = Wire( 32 )
    s.temp2 = Wire( 32 )
    s.temp3 = Wire( 32 )
    s.temp4 = Wire( 32 )

    @s.combinational
    def stage0():
      #s.temp[0].value = ((s.in_   >> 1 ) & 0x55555555) + (s.in_   & 0x55555555)
      s.temp0.value = ((s.in_   >> 1 ) & 0x55555555) + (s.in_   & 0x55555555)

    @s.combinational
    def stage1():
      #s.temp[1].value = ((s.temp[0] >> 2 ) & 0x33333333) + (s.temp[0] & 0x33333333)
      s.temp1.value = ((s.temp0 >> 2 ) & 0x33333333) + (s.temp0 & 0x33333333)

    @s.combinational
    def stage2():
      #s.temp[2].value = ((s.temp[1] >> 4 ) & 0x0f0f0f0f) + (s.temp[1] & 0x0f0f0f0f)
      s.temp2.value = ((s.temp1 >> 4 ) & 0x0f0f0f0f) + (s.temp1 & 0x0f0f0f0f)

    @s.combinational
    def stage3():
      #s.temp[3].value = ((s.temp[2] >> 8 ) & 0x00ff00ff) + (s.temp[2] & 0x00ff00ff)
      s.temp3.value = ((s.temp2 >> 8 ) & 0x00ff00ff) + (s.temp2 & 0x00ff00ff)

    @s.combinational
    def stage4():
      #s.temp[4].value = ((s.temp[3] >> 16) & 0x0000ffff) + (s.temp[3] & 0x0000ffff)
      s.temp4.value = ((s.temp3 >> 16) & 0x0000ffff) + (s.temp3 & 0x0000ffff)

    s.connect( s.out, s.temp4[0:6] )

    #s.temp = [Wire( 32 ) for x in xrange(5)]
    #s.connect( s.out, s.temp[4][0:6] )
    #@s.combinational
    #def comb_logic():
    #  s.temp[0].value = ((s.in_     >> 1 ) & 0x55555555) + (s.in_     & 0x55555555)
    #  s.temp[1].value = ((s.temp[0] >> 2 ) & 0x33333333) + (s.temp[0] & 0x33333333)
    #  s.temp[2].value = ((s.temp[1] >> 4 ) & 0x0f0f0f0f) + (s.temp[1] & 0x0f0f0f0f)
    #  s.temp[3].value = ((s.temp[2] >> 8 ) & 0x00ff00ff) + (s.temp[2] & 0x00ff00ff)
    #  s.temp[4].value = ((s.temp[3] >> 16) & 0x0000ffff) + (s.temp[3] & 0x0000ffff)

  def line_trace( s ):
    return "{} ({}) {}" \
      .format( s.in_, s.temp4, s.out )
      #.format( s.in_, s.temp[4], s.out )

#-------------------------------------------------------------------------
# Trailing Zero Counter
#-------------------------------------------------------------------------
# Counting consecutive trailing zero bits
class TrailingZeroCounter( Model ):

  def __init__( s ):
    s.in_  = InPort  ( 32 )
    s.out  = OutPort ( 6 )

  def elaborate_logic( s ):

    s.bits_cnt = PopCount32()

    # TODO: two combinational blocks needed to break combinational path
    #       fix later!
    @s.combinational
    def count_input():

      # Count how many trailing zeros are in the input.
      # First we take the input and minus it by 1, so the trailing zeros
      # will become all ones and the last one will will become zero.
      # Then we xor input with this result. Higher bits are the same so
      # they becomes 0 and lower bits will differ, including the last
      # one and the trailing zeros.

      s.bits_cnt.in_.value = s.in_ ^ (s.in_ - 1)

    @s.combinational
    def count_xor():

      # Then we count how many ones are in the xor result.
      # Number of zeros should be number of ones in the xor_result - 1

      s.out.value = s.bits_cnt.out - 1 if s.in_ != 0 else 32

  def line_trace( s ):

    line_trace_str = "?"

    line_trace_str += "{} {}" \
        .format( s.bits_cnt.in_, s.bits_cnt.out )

    return "{} ({}) {}" \
      .format( s.in_.value, line_trace_str, s.out)

#-------------------------------------------------------------------------
# Trailing One Counter
#-------------------------------------------------------------------------
# Counting consecutive trailing one bits
class TrailingOneCounter( Model ):

  def __init__( s ):
    s.in_  = InPort  ( 32 )
    s.out  = OutPort ( 6 )

  def elaborate_logic( s ):

    s.bits_cnt = PopCount32()

    @s.combinational
    def count_input():

      # Count how many trailing ones are in the input.
      # First we take the input and add it by 1, so the trailing ones
      # will become all zeros and the last zero will will become one.
      # Then we xor input with this result. Higher bits are the same so
      # they becomes 0 and lower bits will differ, including the last
      # zero and the trailing ones.

      s.bits_cnt.in_.value = s.in_ ^ (s.in_ + 1)

    @s.combinational
    def count_xor():

      # Then we count how many ones are in the xor result.
      # Number of zeros should be number of ones in the xor_result - 1

      s.out.value = s.bits_cnt.out - 1 if s.in_ != 0xffffffff else 32

  def line_trace( s ):

    line_trace_str = "?"

    line_trace_str += "{} {}" \
        .format( s.bits_cnt.in_, s.bits_cnt.out )

    return "{} ({}) {}" \
      .format( s.in_, line_trace_str, s.out )

#-------------------------------------------------------------------------
# Left boundary Counter
#-------------------------------------------------------------------------
# Left boundaries are the bits which is different with its left neighbor
class LeftBoundCounter( Model ):

  def __init__( s ):
    s.in_  = InPort  ( 32 )
    s.out  = OutPort ( 6 )

  def elaborate_logic( s ):
    s.xor_result = Wire( 32 )

    s.r_shiter = m = RightLogicalShifter(32)
    s.connect_dict({
      m.in_   : s.in_,
      m.shamt : 1,
    })

    s.pop_cnt = m = PopCount32()
    s.connect_dict({
      m.in_    : s.xor_result,
      m.out    : s.out,
    })

    @s.combinational
    def comb_logic():

      # XOR every bit with it's left neighbor, if one bit is having a
      # different value with it's left neighbor, then it's a left boundary
      # The XOR result will be one for the left boundaries
      # We then count the number of left boundaries from the XOR result
      # If MSBs are 0, then we don't count it as a left boundary and this
      # is only for our multiplier purpose

      s.xor_result.value = s.in_ ^ s.r_shiter.out

  def line_trace( s ):

    line_trace_str = "?"

    line_trace_str += " {} {} {}" \
        .format( s.r_shiter.out, \
                 s.xor_result, \
                 s.pop_cnt.out)

    return "{} ({}) {}" \
      .format( s.in_, line_trace_str, s.out )

