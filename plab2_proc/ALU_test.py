#=========================================================================
# ALU Test
#=========================================================================

from pymtl import *
import pmlib

from ALU import ALU

def test_alu( dump_vcd ):

  # Test vectors

  test_vectors = [
    # func   in0         in1         out
    # ADD
    [    0,  0x00000000, 0x00000000, 0x00000000 ],
    [    0,  0x00000001, 0x00000001, 0x00000002 ],
    [    0,  0x00000003, 0x00000007, 0x0000000a ],
    [    0,  0x00000000, 0xffff8000, 0xffff8000 ],
    [    0,  0x80000000, 0x00000000, 0x80000000 ],
    [    0,  0x80000000, 0xffff8000, 0x7fff8000 ],
    [    0,  0x00000000, 0x00007fff, 0x00007fff ],
    [    0,  0x7fffffff, 0x00000000, 0x7fffffff ],
    [    0,  0x7fffffff, 0x00007fff, 0x80007ffe ],
    [    0,  0x80000000, 0x00007fff, 0x80007fff ],
    [    0,  0x7fffffff, 0xffff8000, 0x7fff7fff ],
    [    0,  0x00000000, 0xffffffff, 0xffffffff ],
    [    0,  0xffffffff, 0x00000001, 0x00000000 ],
    [    0,  0xffffffff, 0xffffffff, 0xfffffffe ],
    # OR
    [    1,  0xff00ff00, 0x0f0f0f0f, 0xff0fff0f ],
    [    1,  0x0ff00ff0, 0xf0f0f0f0, 0xfff0fff0 ],
    [    1,  0x00ff00ff, 0x0f0f0f0f, 0x0fff0fff ],
    [    1,  0xf00ff00f, 0xf0f0f0f0, 0xf0fff0ff ],

  ]

  # Instantiate and elaborate the model

  model = ALU( 32 )
  model.elaborate()

  # Define functions mapping the test vector to ports in model

  def tv_in( model, test_vector ):
    model.sel.value = test_vector[0]
    model.in0.value = test_vector[1]
    model.in1.value = test_vector[2]

  def tv_out( model, test_vector ):
    #if test_vector[3] != '?':
    assert model.out.value == test_vector[3]

  # Run the test

  sim = pmlib.TestVectorSimulator( model, test_vectors, tv_in, tv_out )
  if dump_vcd:
    sim.dump_vcd( "plab2-test_alu_add.vcd" )
  sim.run_test()



