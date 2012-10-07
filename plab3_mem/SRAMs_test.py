#=========================================================================
# SRAMs Test
#=========================================================================

from   pymtl import *
import pmlib

from SRAMs import SRAM1r1w

#-------------------------------------------------------------------------
# Test 1R1W SRAM
#-------------------------------------------------------------------------

def test_SRAM1r1w( dump_vcd ):

  # Test vectors

  test_vectors = [
    #  en, wen, byte_en, addr, write_data, read_data
    [  1,    1,  0b1111,    0, 0x00000000, '?'        ],
    [  1,    0,  0b0000,    0, 0x00000000, 0x00000000 ],
    [  0,    0,  0b0000,    0, 0x00000000, 0x00000000 ],
    [  1,    1,  0b0001,    0, 0xdeadbeef, '?'        ],
    [  1,    0,  0b0000,    0, 0x00000000, 0x00000000 ],
    [  0,    0,  0b0000,    0, 0x00000000, 0x000000ef ],
    [  1,    1,  0b0110,    0, 0xabcdefab, '?'        ],
    [  1,    0,  0b0000,    0, 0x00000000, 0x000000ef ],
    [  0,    0,  0b0000,    0, 0x00000000, 0x00cdefef ],
    [  1,    1,  0b1011,    0, 0xff000000, '?'        ],
    [  1,    0,  0b0000,    0, 0x00000000, 0x00cdefef ],
    [  0,    0,  0b0000,    0, 0x00000000, 0xffcd0000 ],
    [  1,    1,  0b1111,    0, 0xdeadbeef, '?'        ],
    [  1,    0,  0b0000,    0, 0x00000000, 0xffcd0000 ],
    [  0,    0,  0b0000,    0, 0x00000000, 0xdeadbeef ],
    [  0,    1,  0b1111,    0, 0xffffffff, '?'        ],
    [  0,    0,  0b0000,    0, 0x00000000, 0xdeadbeef ],
    [  1,    1,  0b1111,    0, 0xffffffff, '?'        ],
    [  1,    0,  0b0000,    0, 0x00000000, 0xdeadbeef ],
    [  0,    0,  0b0000,    0, 0x00000000, 0xffffffff ],
  ]

  # Instantiate and elaborate the model

  model = SRAM1r1w( mem_sz = 32, data_sz = 32 )
  model.elaborate()

  # Define functions mapping the test vector to ports in model

  def tv_in( model, test_vector ):
    model.en.value            = test_vector[0]
    model.wen.value           = test_vector[1]
    model.byte_en.value       = test_vector[2]
    model.addr.value          = test_vector[3]
    model.write_data.value    = test_vector[4]

  def tv_out( model, test_vector ):
    if test_vector[5] != '?':
      assert model.read_data.value == test_vector[5]

  # Run the test

  sim = pmlib.TestVectorSimulator( model, test_vectors, tv_in, tv_out )
  if dump_vcd:
    sim.dump_vcd( "SRAM1r1w.vcd" )
  sim.run_test()
