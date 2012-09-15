#=========================================================================
# Decode Instruction Type Test
#=========================================================================

from pymtl import *
import pmlib

from DecodeInstType import DecodeInstType, DecodeException
import ParcISA

#-------------------------------------------------------------------------
# Test Instruction Type Decoder
#-------------------------------------------------------------------------

def test_decodeinsttype( dump_vcd ):

  # Test vectors

  test_vectors = [
    # Bits                                Instruction
    [ 0b00000000000000000000000000000000, ParcISA.NOP    ],
    [ 0b00100100000000000000000000000000, ParcISA.ADDIU  ],
    [ 0b00110100000000000000000000000000, ParcISA.ORI    ],
    [ 0b00111100000000000000000000000000, ParcISA.LUI    ],
    [ 0b00000000000000000000000000100001, ParcISA.ADDU   ],
    [ 0b10001100000000000000000000000000, ParcISA.LW     ],
    [ 0b10101100000000000000000000000000, ParcISA.SW     ],
    [ 0b00001100000000000000000000000000, ParcISA.JAL    ],
    [ 0b00000000000000000000000000001000, ParcISA.JR     ],
    [ 0b00010100000000000000000000000000, ParcISA.BNE    ],
  ]

  # Instantiate and elaborate the model

  model = DecodeInstType()
  model.elaborate()

  # Define functions mapping the test vector to ports in model

  def tv_in( model, test_vector ):
    model.in_.value = test_vector[0]

  def tv_out( model, test_vector ):
    #if test_vector[3] != '?':
    assert model.out.value == test_vector[1]

  # Run the test

  sim = pmlib.TestVectorSimulator( model, test_vectors, tv_in, tv_out )
  if dump_vcd:
    sim.dump_vcd( "plab2-test_DecodeInstType.vcd" )
  sim.run_test()


#-------------------------------------------------------------------------
# Test Decode Exception
#-------------------------------------------------------------------------

import pytest
with pytest.raises( DecodeException ):

  # Test vectors
  test_vectors = [
    # Bits                                Instruction
    [ 0b00111100000000000000000000000000, ParcISA.LUI    ],
    [ 0b00000000000000000000000000100001, ParcISA.ADDU   ],
    [ 0b10001100000000000000000000000000, ParcISA.LW     ],
    [ 0b11010100000000000000000000000000, ParcISA.BNE    ],
  ]

  # Instantiate and elaborate the model
  model = DecodeInstType()
  model.elaborate()
  # Define functions mapping the test vector to ports in model

  def tv_in( model, test_vector ):
    model.in_.value = test_vector[0]

  def tv_out( model, test_vector ):
    assert model.out.value == test_vector[1]

  # Run the test

  sim = pmlib.TestVectorSimulator( model, test_vectors, tv_in, tv_out )
  sim.run_test()
