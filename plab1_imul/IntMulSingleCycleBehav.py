#=========================================================================
# Lab 1 - Single Cycle Integer Multiplier Unit ( Behavioural Model ) 
#=========================================================================

from pymtl import *

#-------------------------------------------------------------------------
# Single Cycle Integer Multiplier 
#-------------------------------------------------------------------------

class IntMulSingleCycleBehav( Model ):

  def __init__( self, nbits ):
  
    #---------------------------------------------------------------------
    # Local Constants
    #---------------------------------------------------------------------

    self.nbits = nbits   
    self.mask  = ( 1 << nbits ) - 1

    #---------------------------------------------------------------------
    # Interface Ports 
    #---------------------------------------------------------------------

    self.clk   = InPort( 1 )
    self.reset = InPort( 1 ) 

    self.mulreq_msg_a = InPort( nbits )
    self.mulreq_msg_b = InPort( nbits )
    self.mulreq_val   = InPort( 1 )
    self.mulreq_rdy   = OutPort( 1 )

    self.mulresp_msg_result = OutPort( 2*nbits )
    self.mulresp_val        = OutPort( 1 )
    self.mulresp_rdy        = InPort( 1 )
    
    #---------------------------------------------------------------------
    # Static Elaboration
    #---------------------------------------------------------------------
  
    self.a_reg   = Wire( nbits )
    self.b_reg   = Wire( nbits )
    self.val_reg = Wire( 1 )

    self.unsigned_a = Wire( nbits )
    self.unsigned_b = Wire( nbits )
    self.unsigned_result = Wire( 2*nbits )

  #-----------------------------------------------------------------------
  # Sequential Logic
  #-----------------------------------------------------------------------

  @posedge_clk
  def seq_logic( self ):
    
    if self.reset.value:
      self.a_reg.next   = 0
      self.b_reg.next   = 0
      self.val_reg.next = 0
    elif self.mulresp_rdy.value:
      self.a_reg.next   = self.mulreq_msg_a.value
      self.b_reg.next   = self.mulreq_msg_b.value
      self.val_reg.next = self.mulreq_val.value

  #-----------------------------------------------------------------------
  # Combinational Logic 
  #-----------------------------------------------------------------------

  @combinational 
  def comb_logc( self ):

    # unsign operand A
    # check the sign bit & unsign a_reg if a_reg holds a negative number
    if ( ( self.a_reg.value & self.mask ) >> ( self.nbits - 1 ) ):
      self.unsigned_a.value = ~self.a_reg.value + 1
    else:
      self.unsigned_a.value = self.a_reg.value    
    
    # unsign operand B
    # check the sign bit & unsign b_reg if b_reg holds a negative number
    if ( ( self.b_reg.value & self.mask ) >> ( self.nbits - 1 ) ):
      self.unsigned_b.value = ~self.b_reg.value + 1
    else:
      self.unsigned_b.value = self.b_reg.value     

    # multiply unsigned operands
    self.unsigned_result.value = self.unsigned_a.value * \
                                  self.unsigned_b.value

    # sign the final result based on the sign bit
    # sign of final result
    sign = ( self.a_reg.value ^ self.b_reg.value ) >> ( self.nbits - 1 )  
    if sign:
      self.mulresp_msg_result.value = ~self.unsigned_result.value + 1
    else:
      self.mulresp_msg_result.value = self.unsigned_result.value

    # mulreq_rdy 
    self.mulreq_rdy.value = self.mulresp_rdy.value
  
    # mulresp_val
    self.mulresp_val.value = self.val_reg.value
