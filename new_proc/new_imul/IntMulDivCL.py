#=========================================================================
# IntMulDiv behavorial-level model
#=========================================================================

from new_pymtl import *

from new_pmlib.ValRdyBundle import InValRdyBundle, OutValRdyBundle
import new_pmlib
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

  def __init__( s ):

    s.in_ = InValRdyBundle( s.idx.length )
    s.out = OutValRdyBundle( 32 )

  def elaborate_logic( s ):

    s.in_op   = Wire    ( 1  )  # determines mul/div
    s.op      = Wire    ( 1  )

    s.intMul= IntMulIterVarLat()
    s.intDiv= IntDivIterCL()

    #s.connect(s.in_.msg, s.intMul.in_.msg)
    #s.connect(s.in_.msg, s.intDiv.in_.msg)
    #s.connect(s.intMul.out.rdy, s.out.rdy)
    #s.connect(s.intDiv.out.rdy, s.out.rdy)


    @s.combinational
    def comblogic():

      s.intMul.in_.msg.value = s.in_.msg.value 
      s.intDiv.in_.msg.value = s.in_.msg.value 
      s.intMul.out.rdy.value = s.out.rdy.value 
      s.intDiv.out.rdy.value = s.out.rdy.value

      s.in_.rdy.value= s.intDiv.in_.rdy.value and s.intMul.in_.rdy.value
      s.out.val.value= s.intDiv.out.val.value or s.intMul.out.val.value
      s.intMul.in_.val.value= s.in_.val.value and s.in_.rdy.value \
                                                  and Bits(1,(s.in_.msg[s.idx.muldiv_op].value == s.idx.MUL_OP))
      s.intDiv.in_.val.value= s.in_.val.value and s.in_.rdy.value \
                                                  and Bits(1,(s.in_.msg[s.idx.muldiv_op].value == s.idx.DIV_OP  or
                                                              s.in_.msg[s.idx.muldiv_op].value == s.idx.REM_OP  or
                                                              s.in_.msg[s.idx.muldiv_op].value == s.idx.DIVU_OP or
                                                              s.in_.msg[s.idx.muldiv_op].value == s.idx.REMU_OP ))

      if (s.intMul.out.val == 1):
        s.out.msg.value= s.intMul.out.msg.value
      elif (s.intDiv.out.val == 1):
        s.out.msg.value= s.intDiv.out.msg.value
      else:
        s.out.msg.value= 0

  #-----------------------------------------------------------------------
  # Line tracing
  #-----------------------------------------------------------------------

  def line_trace( s ):

    memtrace_str = ''

    in_str = \
      new_pmlib.valrdy.valrdy_to_str( s.in_.msg.value,
        s.in_.val.value, s.in_.rdy.value )

    out_str = \
      new_pmlib.valrdy.valrdy_to_str( s.out.msg.value,
        s.out.val.value, s.out.rdy.value )

    memtrace_str += "|{} () {}" \
        .format( in_str, out_str )

    return memtrace_str

    #if (s.in_.msg[s.idx.muldiv_op] == s.idx.MUL_OP):
    #  op= "mul "
    #if (s.in_.msg[s.idx.muldiv_op] == s.idx.DIV_OP):
    #  op= "div "
    #if (s.in_.msg[s.idx.muldiv_op] == s.idx.REM_OP):
    #  op= "rem "
    #if (s.in_.msg[s.idx.muldiv_op] == s.idx.DIVU_OP):
    #  op= "divu"
    #if (s.in_.msg[s.idx.muldiv_op] == s.idx.REMU_OP):
    #  op= "remu"

    #return "{} sri={} svi={} sro={} svo={} mri={} mvi={} mro={} mvo={} dri={} dvi={} dro={} dvo={} mout{}" \
    #    .format( op, s.in_.rdy , s.in_.val , s.out.rdy , s.out.val , \
    #    s.intMul.in_.rdy , s.intMul.in_.val , s.intMul.out.rdy , s.intMul.out.val , \
    #    s.intDiv.in_.rdy , s.intDiv.in_.val ,  s.intDiv.out.rdy , s.intDiv.out.val , \
    #    s.intMul.out.msg         )

