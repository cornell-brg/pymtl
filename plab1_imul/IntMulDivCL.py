#=========================================================================
# IntMulDiv behavorial-level model
#=========================================================================

from pymtl import *
import pmlib
from IntDivIterCL import IntDivIterCL
from IntDivBL import IntDivBL
from IntMulIterVarLat import IntMulIterVarLat
from IntMulIterFixedLat import IntMulIterFixedLat
from IntMulBL import IntMulBL
from muldiv_msg import BitStructIndex




class IntMulDivCL (Model):
  # Constants
  idx= BitStructIndex()

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( self ):

    self.in_msg  = InPort  ( self.idx.length )
    self.in_val  = InPort  ( 1  )
    self.in_rdy  = OutPort ( 1  )
    self.in_op   = Wire    ( 1  )  # determines mul/div
    self.op      = Wire    ( 1  )

    self.out_msg = OutPort ( 32 )
    self.out_val = OutPort ( 1  )
    self.out_rdy = InPort  ( 1  )

    self.intMul= IntMulIterVarLat()
    self.intDiv= IntDivIterCL()


    connect(self.in_msg, self.intMul.in_msg)
    connect(self.in_msg, self.intDiv.in_msg)
    connect(self.intMul.out_rdy, self.out_rdy)
    connect(self.intDiv.out_rdy, self.out_rdy)


  @combinational
  def comblogic(self):
    self.in_rdy.value= self.intDiv.in_rdy.value and self.intMul.in_rdy.value
    self.out_val.value= self.intDiv.out_val.value or self.intMul.out_val.value
    self.intMul.in_val.value= self.in_val.value and self.in_rdy.value \
                                                and Bits(1,(self.in_msg.value[self.idx.muldiv_op] == self.idx.MUL_OP))
    self.intDiv.in_val.value= self.in_val.value and self.in_rdy.value \
                                                and Bits(1,(self.in_msg.value[self.idx.muldiv_op] == self.idx.DIV_OP  or
                                                            self.in_msg.value[self.idx.muldiv_op] == self.idx.REM_OP  or
                                                            self.in_msg.value[self.idx.muldiv_op] == self.idx.DIVU_OP or
                                                            self.in_msg.value[self.idx.muldiv_op] == self.idx.REMU_OP ))

    if (self.intMul.out_val.value == 1):
      self.out_msg.value= self.intMul.out_msg.value
    elif (self.intDiv.out_val.value == 1):
      self.out_msg.value= self.intDiv.out_msg.value
    else:
      self.out_msg.value= 0

  #-----------------------------------------------------------------------
  # Line tracing
  #-----------------------------------------------------------------------

  def line_trace( self ):

    #in_str = \
    #  pmlib.valrdy.valrdy_to_str( self.in_msg.value,
    #    self.in_val.value, self.in_rdy.value )

    #out_str = \
    #  pmlib.valrdy.valrdy_to_str( self.out_msg.value,
    #    self.out_val.value, self.out_rdy.value )
    if (self.in_msg.value[self.idx.muldiv_op] == self.idx.MUL_OP):
      op= "mul "
    if (self.in_msg.value[self.idx.muldiv_op] == self.idx.DIV_OP):
      op= "div "
    if (self.in_msg.value[self.idx.muldiv_op] == self.idx.REM_OP):
      op= "rem "
    if (self.in_msg.value[self.idx.muldiv_op] == self.idx.DIVU_OP):
      op= "divu"
    if (self.in_msg.value[self.idx.muldiv_op] == self.idx.REMU_OP):
      op= "remu"

    return "{} sri={} svi={} sro={} svo={} mri={} mvi={} mro={} mvo={} dri={} dvi={} dro={} dvo={} mout{}" \
        .format( op, self.in_rdy.value, self.in_val.value, self.out_rdy.value, self.out_val.value, \
        self.intMul.in_rdy.value, self.intMul.in_val.value, self.intMul.out_rdy.value, self.intMul.out_val.value, \
        self.intDiv.in_rdy.value, self.intDiv.in_val.value,  self.intDiv.out_rdy.value, self.intDiv.out_val.value, \
        self.intMul.out_msg.value        )

