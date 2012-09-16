#=========================================================================
# object to index bitfields in a Bits object
#=========================================================================

from pymtl import *
import pmlib


class BitStructIndex:
  DIV_OP= 0
  REM_OP= 1
  MUL_OP= 2
  length= 66
  arg_B     = slice(0, 32)
  arg_A     = slice(32, 64)
  muldiv_op = slice(64, 66)

    
