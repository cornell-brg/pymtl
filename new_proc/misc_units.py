#=========================================================================
# misc_units - Collection of Miscellaneous Processor Logic Units
#=========================================================================

from new_pymtl import *

#=========================================================================
# Branch Target Unit
#=========================================================================

class BranchTarget(Model):

  def __init__( s, nbits ):
    s.nbits = nbits
    s.pc_4  = InPort  (  nbits )
    s.imm   = InPort  (  16    )
    s.out   = OutPort ( nbits  )

  def elaborate_logic( s ):
    @s.combinational
    def comb_logic():
      # Verilog: wire [31:0] branch_targ = pc_plus4 + ( imm_sext << 2 );
      s.out.value = ( s.pc_4.value +
                       ( sext( s.imm, s.nbits ) << 2 ) ) 
                       #( s.imm.value.sext( s.nbits ) << 2 ) )

#=========================================================================
# Jump Target Unit
#=========================================================================

class JumpTarget(Model):

  def __init__( s, nbits ):
    s.nbits = nbits
    s.pc_4  = InPort  ( nbits )
    s.tgt   = InPort  ( 26    )
    s.out   = OutPort ( nbits )

  def elaborate_logic( s ):
    @s.combinational
    def comb_logic():
      # Verilog: wire [31:0] jump_targ = { pc_plus4[31:28], inst_targ, 2'b0 };
      #s.out.value = concat( [s.pc_4[28:32].value,
      #                          s.tgt.value, Bits(2, 0)] )
      s.out.value = (s.pc_4[28:32].value << 28) + (s.tgt.value << 2)
