#!/usr/bin/env python
#=========================================================================
# iter_mul.py [options] nmults
#=========================================================================
#
#  -h --help           Display this message
#  -v --verbose        Verbose mode
#
#  --kernel            Choose pymtl implementation (default v1)
#                       v0 : pymtl v0
#                       v1 : pymtl v1
#
#  --impl              Choose model implementation (default bl)
#                       bl  : behavioral level
#                       cl  : cycle level
#                       rtl : register-transfer level
#
#  --elaborate_only    Only perform elaboration.
#
#  --profile           Use cProfile on the simulation.
#
# Benchmark testing of a variable latency iterative multiplier.
#

import argparse
import sys
import random

#-------------------------------------------------------------------------
# Command line processing
#-------------------------------------------------------------------------

class ArgumentParserWithCustomError(argparse.ArgumentParser):
  def error( self, msg = "" ):
    if ( msg ): print("\n ERROR: %s" % msg)
    print("")
    file = open( sys.argv[0] )
    for ( lineno, line ) in enumerate( file ):
      if ( line[0] != '#' ): sys.exit(msg != "")
      if ( (lineno == 2) or (lineno >= 4) ): print( line[1:].rstrip("\n") )

def parse_cmdline():
  p = ArgumentParserWithCustomError( add_help=False )

  p.add_argument( "-v", "--verbose",  action="store_true" )
  p.add_argument( "-h", "--help",     action="store_true" )

  p.add_argument( "--elaborate_only", action="store_true" )
  p.add_argument( "--profile",        action="store_true" )

  p.add_argument( "--kernel", default="v1", choices=["v0","v1"] )

  p.add_argument( "--impl", default="rtl", choices=["bl","cl","rtl"] )

  p.add_argument( "nmults", type=int )

  opts = p.parse_args()
  if opts.help: p.error()
  return opts

#-------------------------------------------------------------------------
# get current filename
#-------------------------------------------------------------------------

def get_filename():
  from os.path import basename
  from os.path import splitext
  return splitext( basename( __file__ ) )[0]

#-------------------------------------------------------------------------
# create random add values
#-------------------------------------------------------------------------

def gen_rand_test( Bits, nbits, nvalues ):
  test_vectors = []
  for i in xrange( nvalues ):

    # Create two random numbers

    a = random.randint(0,2**nbits-1)
    b = random.randint(0,2**nbits-1)
    result = Bits( nbits, a * b, trunc=True )
    a = Bits( nbits, a )
    b = Bits( nbits, b )

    # Add this to our test messages

    test_vectors.append( [a, b, result] )

  return test_vectors

#-------------------------------------------------------------------------
# test_func
#-------------------------------------------------------------------------

def test_func( model_class, sim_class, opts, test_vectors ):

  model = model_class()
  print "Instantiation done..."

  model.elaborate()
  print "Elaboration done..."
  if opts.elaborate_only: return

  sim = sim_class( model )
  print "Simulator Creation done..."

  sim.reset()

  model.in_val.value  = 1
  model.out_rdy.value = 1

  i = 0
  sim_ncycles = 2
  while i < opts.nmults or not model.out_val.value:
    if model.in_rdy.value:
      model.in0.value = test_vectors[i][0]
      model.in1.value = test_vectors[i][1]
    sim.cycle()
    #sim.print_line_trace()
    if model.out_val.value:
      assert model.out_msg.value == test_vectors[i][2]
      i += 1
    sim_ncycles += 1

  print "Simulation done! Executed: {} cycles".format( sim_ncycles )

#-------------------------------------------------------------------------
# main
#-------------------------------------------------------------------------

def main():

  # Parse commandline, set seed for reproducible results
  opts = parse_cmdline()
  random.seed( 0x4750 )

  # Import proper model
  if   opts.kernel == "v0" and opts.impl == "bl":
    from iter_mul_BL_v0  import SimulationTool   as sim_class
    from iter_mul_BL_v0  import Bits             as Bits
    from iter_mul_BL_v0  import IterMul          as model_class
  elif opts.kernel == "v0" and opts.impl == "cl":
    from iter_mul_CL_v0  import SimulationTool   as sim_class
    from iter_mul_CL_v0  import Bits             as Bits
    from iter_mul_CL_v0  import IterMul          as model_class
  elif opts.kernel == "v0" and opts.impl == "rtl":
    from iter_mul_RTL_v0 import SimulationTool   as sim_class
    from iter_mul_RTL_v0 import Bits             as Bits
    from iter_mul_RTL_v0 import IterMul          as model_class
  elif opts.kernel == "v1" and opts.impl == "bl":
    from iter_mul_BL_v1  import SimulationTool   as sim_class
    from iter_mul_BL_v1  import Bits             as Bits
    from iter_mul_BL_v1  import IterMul          as model_class
  elif opts.kernel == "v1" and opts.impl == "cl":
    from iter_mul_CL_v1  import SimulationTool   as sim_class
    from iter_mul_CL_v1  import Bits             as Bits
    from iter_mul_CL_v1  import IterMul          as model_class
  elif opts.kernel == "v1" and opts.impl == "rtl":
    from iter_mul_RTL_v1 import SimulationTool   as sim_class
    from iter_mul_RTL_v1 import Bits             as Bits
    from iter_mul_RTL_v1 import IterMul          as model_class

  test_vectors = gen_rand_test( Bits, 32, opts.nmults )

  # Run the test, profile if necessary
  if opts.profile:
    import cProfile
    filename = ("{pfx}-{kernel}-{impl}-{nmults}-e{elaborate_only}.prof"
                .format( pfx = get_filename(), **vars( opts ) ) )
    cProfile.runctx('test_func( model_class, sim_class, opts, test_vectors )',
                    globals(), locals(), filename=filename )
  else:
    test_func( model_class, sim_class, opts, test_vectors )

main()
