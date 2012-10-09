#=========================================================================
# Bits counters for imul
#=========================================================================

from pymtl import *

import pmlib

#-------------------------------------------------------------------------
# Bits Counter Tree Style
#-------------------------------------------------------------------------
# Count how many ones are in the input.
# The other style is to use several small Lookup Tables and add together
# the results.

class PopCount32( Model ):

  def __init__( self ):

    # Ports

    self.in_  = InPort  ( 32 )
    self.out  = OutPort ( 6 )

    # Wires

    self.temp = [Wire( 32 ) for x in xrange(5)]

    # Connections

    connect( self.out, self.temp[4][0:6] )

  @combinational
  def comb_logic( self ):

    # Count how many ones are in the input. Start by counting the 
    # neighbour two bits, then count neighbour four bits, until
    # neighbour 16 bits. Each result is stored in different space of the 
    # data so they don't interfere with each other.

    self.temp[0].value = ((self.in_.value     >> 1 ) & 0x55555555) + (self.in_.value     & 0x55555555)
    self.temp[1].value = ((self.temp[0].value >> 2 ) & 0x33333333) + (self.temp[0].value & 0x33333333)
    self.temp[2].value = ((self.temp[1].value >> 4 ) & 0x0f0f0f0f) + (self.temp[1].value & 0x0f0f0f0f)
    self.temp[3].value = ((self.temp[2].value >> 8 ) & 0x00ff00ff) + (self.temp[2].value & 0x00ff00ff)
    self.temp[4].value = ((self.temp[3].value >> 16) & 0x0000ffff) + (self.temp[3].value & 0x0000ffff)

  def line_trace( self ):
    return "{} ({}) {}" \
      .format( self.in_.value, self.temp[4].value, self.out.value )

#-------------------------------------------------------------------------
# Trailing Zero Counter
#-------------------------------------------------------------------------
# Counting consecutive trailing zero bits

class TrailingZeroCounter( Model ):

  def __init__( self ):

    # Ports

    self.in_  = InPort  ( 32 )
    self.out  = OutPort ( 6 )

    # Wires

    self.xor_result = Wire( 32 )

    # Bits counter unit

    self.bits_cnt = PopCount32()
    connect( self.bits_cnt.in_, self.xor_result )

  @combinational
  def comb_logic( self ):

    # Count how many trailing zeros are in the input.
    # First we take the input and minus it by 1, so the trailing zeros
    # will become all ones and the last one will will become zero.
    # Then we xor input with this result. Higher bits are the same so
    # they becomes 0 and lower bits will differ, including the last
    # one and the trailing zeros.

    self.xor_result.value = self.in_.value ^ (self.in_.value - 1)

    # Then we count how many ones are in the xor result.
    # Number of zeros should be number of ones in the xor_result - 1

    self.out.value = self.bits_cnt.out.value - 1 if self.in_.value != 0 else 32

  def line_trace( self ):

    line_trace_str = "?"

    line_trace_str += "{} {}" \
        .format( self.xor_result.value, self.bits_cnt.out.value )

    return "{} ({}) {}" \
      .format( self.in_.value, line_trace_str, self.out.value )

#-------------------------------------------------------------------------
# Trailing One Counter
#-------------------------------------------------------------------------
# Counting consecutive trailing one bits

class TrailingOneCounter( Model ):

  def __init__( self ):

    # Ports

    self.in_  = InPort  ( 32 )
    self.out  = OutPort ( 6 )

    # Wires

    self.xor_result = Wire( 32 )

    # Bits counter unit

    self.bits_cnt = PopCount32()
    connect( self.bits_cnt.in_, self.xor_result )

  @combinational
  def comb_logic( self ):

    # Count how many trailing ones are in the input.
    # First we take the input and add it by 1, so the trailing ones
    # will become all zeros and the last zero will will become one.
    # Then we xor input with this result. Higher bits are the same so
    # they becomes 0 and lower bits will differ, including the last
    # zero and the trailing ones.

    self.xor_result.value = self.in_.value ^ (self.in_.value + 1)

    # Then we count how many ones are in the xor result.
    # Number of zeros should be number of ones in the xor_result - 1

    self.out.value = self.bits_cnt.out.value - 1 if self.in_.value != 0xffffffff else 32

  def line_trace( self ):

    line_trace_str = "?"

    line_trace_str += "{} {}" \
        .format( self.xor_result.value, self.bits_cnt.out.value )

    return "{} ({}) {}" \
      .format( self.in_.value, line_trace_str, self.out.value )

#-------------------------------------------------------------------------
# Left boundary Counter
#-------------------------------------------------------------------------
# Left boundaries are the bits which is different with its left neighbor

class LeftBoundCounter( Model ):

  def __init__( self ):

    # Ports

    self.in_  = InPort  ( 32 )
    self.out  = OutPort ( 6 )

    # Wires

    self.xor_result = Wire( 32 )

    # Right shifter
    
    self.r_shiter = m = pmlib.arith.RightLogicalShifter(32)
    connect({
      m.in_   : self.in_,
      m.shamt : 1,
    })

    # Pop counter unit

    self.pop_cnt = m = PopCount32()
    connect({
      m.in_    : self.xor_result,
      m.out    : self.out,
    })

  @combinational
  def comb_logic( self ):

    # XOR every bit with it's left neighbor, if one bit is having a
    # different value with it's left neighbor, then it's a left boundary
    # The XOR result will be one for the left boundaries
    # We then count the number of left boundaries from the XOR result
    # If MSBs are 0, then we don't count it as a left boundary and this
    # is only for our multiplier purpose

    self.xor_result.value = self.in_.value ^ self.r_shiter.out.value

  def line_trace( self ):

    line_trace_str = "?"

    line_trace_str += " {} {} {}" \
        .format( self.r_shiter.out.value, \
                 self.xor_result.value, \
                 self.pop_cnt.out.value )

    return "{} ({}) {}" \
      .format( self.in_.value, line_trace_str, self.out.value )

