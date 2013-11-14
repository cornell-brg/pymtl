#=========================================================================
# ParcV1 ALU
#=========================================================================

from new_pymtl import *

#-------------------------------------------------------------------------
# Function Constants
#-------------------------------------------------------------------------

ADD  =  0
SUB  =  1
OR   =  2
SLL  =  3
SLT  =  4
SLTU =  5
AND  =  6
XOR  =  7
NOR  =  8
SRL  =  9
SRA  = 10

#-------------------------------------------------------------------------
# ALU
#-------------------------------------------------------------------------
class ALU( Model ):

  #-----------------------------------------------------------------------
  # Port Interface
  #-----------------------------------------------------------------------
  def __init__( s, nbits ):

    s.in0 = InPort(  nbits )
    s.in1 = InPort(  nbits )
    s.sel = InPort(      4 )
    s.out = OutPort( nbits )

  #-----------------------------------------------------------------------
  # Combinational Logic
  #-----------------------------------------------------------------------
  def elaborate_logic( s ):

    @s.combinational
    def comb_logic():

      if   s.sel.value == ADD:
        s.out.value = s.in0.value + s.in1.value
      elif s.sel.value == SUB:
        s.out.value = s.in0.value - s.in1.value
      elif s.sel.value == OR:
        s.out.value = s.in0.value | s.in1.value
      elif s.sel.value == SLL:
        s.out.value = s.in1.value << s.in0[0:5].value
      elif s.sel.value == AND:
        s.out.value = s.in0.value & s.in1.value
      elif s.sel.value == XOR:
        s.out.value = s.in0.value ^ s.in1.value
      elif s.sel.value == SLT:
        sign = s.in0[31].value ^ s.in1[31].value
        if sign == 1:
          if s.in0[31].value == 0:
            s.out.value = 0
          else:
            s.out.value = 1
        else:
          diff = s.in0.value - s.in1.value
          if diff[31] == 0:
            s.out.value = 0
          else:
            s.out.value = 1
      elif s.sel.value == SLTU:
        sign = s.in0[31].value ^ s.in1[31].value
        if sign == 1:
          if s.in0[31].value == 1:
            s.out.value = 0
          else:
            s.out.value = 1
        else:
          diff = s.in0.value - s.in1.value
          if diff[31] == 0:
            s.out.value = 0
          else:
            s.out.value = 1
      elif s.sel.value == SRL:
        s.out.value = s.in1.value >> s.in0[0:5].value
      elif s.sel.value == SRA:
        if s.in1[31].value:
          mask  = Bits( 32 )
          mask  = int( 'ffffffff', 16)
          mask_shift = 32 - s.in0[0:5].value.uint()
          if s.in0[0:5].value == 0:
            s.out.value = s.in1.value
          else:
            s.out.value = \
            ( s.in1.value >> s.in0[0:5].value ) | ( mask << mask_shift )
        else:
          s.out.value = s.in1.value >> s.in0[0:5].value
      elif s.sel.value == NOR:
        s.out.value = ~( s.in0.value | s.in1.value )
      else:
        raise Exception("Unimplemented ALU operation!")

  def line_trace( s ):
    return "{} ({}) {} = {}".format(s.in0.value,
                                    s.sel.value,
                                    s.in1.value,
                                    s.out.value)
