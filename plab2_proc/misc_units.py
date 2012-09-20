#=========================================================================
# misc_units - Collection of Miscellaneous Processor Logic Units
#=========================================================================

from pymtl import *

#=========================================================================
# Branch Target Unit
#=========================================================================

class BranchTarget(Model):

  def __init__( self, nbits ):
    self.nbits = nbits
    self.pc_4  = InPort  (  nbits )
    self.imm   = InPort  (  16    )
    self.out   = OutPort ( nbits  )

  @combinational
  def comb_logic( self ):
    # Verilog: wire [31:0] branch_targ = pc_plus4 + ( imm_sext << 2 );
    self.out.value = ( self.pc_4.value +
                     ( self.imm.value.sext( self.nbits ) << 2 ) )

#=========================================================================
# Jump Target Unit
#=========================================================================

class JumpTarget(Model):

  def __init__( self, nbits ):
    self.nbits = nbits
    self.pc_4  = InPort  ( nbits )
    self.tgt   = InPort  ( 26    )
    self.out   = OutPort ( nbits )

  @combinational
  def comb_logic( self ):
    # Verilog: wire [31:0] jump_targ = { pc_plus4[31:28], inst_targ, 2'b0 };
    self.out.value = concat( [self.pc_4.value[28:32],
                              self.tgt.value, Bits(2, 0)] )

