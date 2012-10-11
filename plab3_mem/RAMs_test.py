#=========================================================================
# RAMs Test
#=========================================================================

from   pymtl import *
import pmlib

from RAMs import RAM_rst_1r1w

#-------------------------------------------------------------------------
# Test RAM with reset and single read/write port
#-------------------------------------------------------------------------

def test_RAM_rst_1r1w( dump_vcd ):

  # Test vectors

  test_vectors = [
    #  raddr, wen,  waddr, wdata,      rdata
    [  0,     0,    0,     0x00000000, 0x00000002 ],
    [  0,     1,    0,     0x0000beef, '?'        ],
    [  0,     1,    4,     0xdeadbeef, 0x0000beef ],
    [  4,     0,    0,     0x00000000, 0xdeadbeef ],
  ]

  # Instantiate and elaborate the model

  model = RAM_rst_1r1w( nentries = 16, data_sz = 32, reset_value = 2 )
  model.elaborate()

  # Define functions mapping the test vector to ports in model

  def tv_in( model, test_vector ):
    model.raddr.value = test_vector[0]
    model.wen.value   = test_vector[1]
    model.waddr.value = test_vector[2]
    model.wdata.value = test_vector[3]

  def tv_out( model, test_vector ):
    if test_vector[4] != '?':
      assert model.rdata.value == test_vector[4]

  # Run the test

  sim = pmlib.TestVectorSimulator( model, test_vectors, tv_in, tv_out )
  if dump_vcd:
    sim.dump_vcd( "RAM_rst_1r1w.vcd" )
  sim.run_test()
