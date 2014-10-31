#=========================================================================
# Bits counters Test Suite
#=========================================================================

from pymtl      import *
from pclib.test import TestVectorSimulator
from bitscount  import *

#-------------------------------------------------------------------------
# Bits Counter unit test
#-------------------------------------------------------------------------

def test_PopCount32( dump_vcd ):

  # Test vectors

  test_vectors = [
    # in_         out
    [ 0x00000000, 0,  ],
    [ 0x00000001, 1,  ],
    [ 0x00000003, 2,  ],
    [ 0x00000007, 3,  ],
    [ 0x00000009, 2,  ],
    [ 0x0000000f, 4,  ],
    [ 0x00001111, 4,  ],
    [ 0x0000ffff, 16, ],
    [ 0x10000000, 1,  ],
    [ 0xa0a00000, 4,  ],
    [ 0x11111111, 8,  ],
    [ 0x0000fffe, 15, ],
    [ 0xaaaaaaaa, 16, ],
    [ 0xdeadbeef, 24, ],
    [ 0xfffeffff, 31, ],
    [ 0xffffffff, 32, ],
  ]

  # Instantiate and elaborate the model

  model = PopCount32()
  model.elaborate()

  # Define functions mapping the test vector to ports in model

  def tv_in( model, test_vector ):
    model.in_.value = test_vector[0]

  def tv_out( model, test_vector ):
    if test_vector[1] != '?':
      assert model.out.value == test_vector[1]

  # Run the test

  print "THERE"
  sim = TestVectorSimulator( model, test_vectors, tv_in, tv_out )
  print "After"
  if dump_vcd:
    sim.dump_vcd( "pmlib-arith-test_bitscounter.vcd" )
  print "RUNNING"
  sim.run_test()
  print "DONE"

#-------------------------------------------------------------------------
# Trailing Zero Counter unit test
#-------------------------------------------------------------------------

def test_TrailingZeroCounter( dump_vcd ):

  # Test vectors

  test_vectors = [
    # in_         out
    [ 0x00000000, 32, ],
    [ 0x00000001, 0,  ],
    [ 0x00000003, 0,  ],
    [ 0x00000007, 0,  ],
    [ 0x00000009, 0,  ],
    [ 0x00001110, 4,  ],
    [ 0x0000ff00, 8,  ],
    [ 0x11110000, 16, ],
    [ 0x0000fffe, 1,  ],
    [ 0xaaaaaaaa, 1,  ],
    [ 0xdeadbeef, 0,  ],
    [ 0xffffffff, 0,  ],
    [ 0x00000002, 1,  ],
    [ 0x00000004, 2,  ],
    [ 0x00000008, 3,  ],
    [ 0xabcdef08, 3,  ],
    [ 0x00000010, 4,  ],
    [ 0x12345610, 4,  ],
    [ 0x10000000, 28, ],
    [ 0x80000000, 31, ],
    [ 0x40000000, 30, ],
    [ 0x20000000, 29, ],
    [ 0x28000000, 27, ],
  ]

  # Instantiate and elaborate the model

  model = TrailingZeroCounter()
  model.elaborate()

  # Define functions mapping the test vector to ports in model

  def tv_in( model, test_vector ):
    model.in_.value = test_vector[0]

  def tv_out( model, test_vector ):
    if test_vector[1] != '?':
      assert model.out.value == test_vector[1]

  # Run the test

  sim = TestVectorSimulator( model, test_vectors, tv_in, tv_out )
  if dump_vcd:
    sim.dump_vcd( "pmlib-arith-test_trailing0.vcd" )
  sim.run_test()

#-------------------------------------------------------------------------
# Trailing One Counter unit test
#-------------------------------------------------------------------------

def test_TrailingOneCounter( dump_vcd ):

  # Test vectors

  test_vectors = [
    # in_         out
    [ 0x00000000, 0,  ],
    [ 0x00000001, 1,  ],
    [ 0x00000003, 2,  ],
    [ 0x00000007, 3,  ],
    [ 0x00000009, 1,  ],
    [ 0x00001110, 0,  ],
    [ 0x0000ff00, 0,  ],
    [ 0x11110000, 0,  ],
    [ 0x0000fffe, 0,  ],
    [ 0xaaaaaaaa, 0,  ],
    [ 0xdeadbeef, 4,  ],
    [ 0xffffffff, 32, ],
    [ 0x0000000f, 4,  ],
    [ 0x0000001f, 5,  ],
    [ 0x0000003f, 6,  ],
    [ 0xabcdef7f, 7,  ],
    [ 0x000001ff, 9,  ],
    [ 0x0000ffff, 16, ],
    [ 0x000f7fff, 15, ],
    [ 0x002fffff, 20, ],
  ]

  # Instantiate and elaborate the model

  model = TrailingOneCounter()
  model.elaborate()

  # Define functions mapping the test vector to ports in model

  def tv_in( model, test_vector ):
    model.in_.value = test_vector[0]

  def tv_out( model, test_vector ):
    if test_vector[1] != '?':
      assert model.out.value == test_vector[1]

  # Run the test

  sim = TestVectorSimulator( model, test_vectors, tv_in, tv_out )
  if dump_vcd:
    sim.dump_vcd( "pmlib-arith-test_trailing1.vcd" )
  sim.run_test()

#-------------------------------------------------------------------------
# Left boundary Counter unit test
#-------------------------------------------------------------------------

def test_LeftBoundCounter( dump_vcd ):

  # Test vectors

  test_vectors = [
    # in_         out
    [ 0x00000000, 0,  ],
    [ 0x00000001, 1,  ],
    [ 0x00000003, 1,  ],
    [ 0x00000007, 1,  ],
    [ 0x00000009, 3,  ],
    [ 0x00001110, 6,  ],
    [ 0x0000ff00, 2,  ],
    [ 0x11110000, 8,  ],
    [ 0x0000fffe, 2,  ],
    [ 0xaaaaaaaa, 32, ],
    [ 0xdeadbeef, 17, ],
    [ 0xffffffff, 1,  ],
    [ 0x0000000f, 1,  ],
    [ 0x0000001f, 1,  ],
    [ 0x0000003f, 1,  ],
    [ 0x000001ff, 1,  ],
    [ 0x0000ffff, 1,  ],
    [ 0x000f7fff, 3,  ],
    [ 0x002fffff, 3,  ],
  ]

  # Instantiate and elaborate the model

  model = LeftBoundCounter()
  model.elaborate()

  # Define functions mapping the test vector to ports in model

  def tv_in( model, test_vector ):
    model.in_.value = test_vector[0]

  def tv_out( model, test_vector ):
    if test_vector[1] != '?':
      assert model.out.value == test_vector[1]

  # Run the test

  sim = TestVectorSimulator( model, test_vectors, tv_in, tv_out )
  if dump_vcd:
    sim.dump_vcd( "pmlib-arith-test_leftbound.vcd" )
  sim.run_test()

