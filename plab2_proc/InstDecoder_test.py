#=========================================================================
# Instruction Decoder Test
#=========================================================================

from pymtl import *
import pmlib

import InstDecoder

#-------------------------------------------------------------------------
# Test Instruction Decoder
#-------------------------------------------------------------------------

def test_instdecoder( dump_vcd ):

  # Test vectors

  test_vectors = [
    # Bits                                Instruction
    [ 0b00000000000000000000000000000000, InstDecoder.NOP    ],
    [ 0b00100100000000000000000000000000, InstDecoder.ADDIU  ],
    [ 0b00110100000000000000000000000000, InstDecoder.ORI    ],
    [ 0b00111100000000000000000000000000, InstDecoder.LUI    ],
    [ 0b00000000000000000000000000100001, InstDecoder.ADDU   ],
    [ 0b10001100000000000000000000000000, InstDecoder.LW     ],
    [ 0b10101100000000000000000000000000, InstDecoder.SW     ],
    [ 0b00001100000000000000000000000000, InstDecoder.JAL    ],
    [ 0b00000000000000000000000000001000, InstDecoder.JR     ],
    [ 0b00010100000000000000000000000000, InstDecoder.BNE    ],
  ]

  # Instantiate and elaborate the model

  model = InstDecoder.InstDecoder()
  model.elaborate()

  # Define functions mapping the test vector to ports in model

  def tv_in( model, test_vector ):
    model.bits.value = test_vector[0]

  def tv_out( model, test_vector ):
    #if test_vector[3] != '?':
    assert model.itype.value == test_vector[1]

  # Run the test

  sim = pmlib.TestVectorSimulator( model, test_vectors, tv_in, tv_out )
  if dump_vcd:
    sim.dump_vcd( "plab2-test_instdecoder.vcd" )
  sim.run_test()


#-------------------------------------------------------------------------
# Test Decode Exception
#-------------------------------------------------------------------------

import pytest
with pytest.raises(InstDecoder.DecodeException):

  # Test vectors
  test_vectors = [
    # Bits                                Instruction
    [ 0b00111100000000000000000000000000, InstDecoder.LUI    ],
    [ 0b00000000000000000000000000100001, InstDecoder.ADDU   ],
    [ 0b10001100000000000000000000000000, InstDecoder.LW     ],
    [ 0b11010100000000000000000000000000, InstDecoder.BNE    ],
  ]

  # Instantiate and elaborate the model
  model = InstDecoder.InstDecoder()
  model.elaborate()
  # Define functions mapping the test vector to ports in model

  def tv_in( model, test_vector ):
    model.bits.value = test_vector[0]

  def tv_out( model, test_vector ):
    assert model.itype.value == test_vector[1]

  # Run the test

  sim = pmlib.TestVectorSimulator( model, test_vectors, tv_in, tv_out )
  sim.run_test()
