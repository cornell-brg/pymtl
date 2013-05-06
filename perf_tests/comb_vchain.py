#!/usr/bin/env python
#=========================================================================
# comb_chain.py [options] nbits nlinks nassigns
#=========================================================================
#
#  -h --help           Display this message
#  -v --verbose        Verbose mode
#
#  --kernel            Choose pymtl implementation (default v1)
#                       v0 : pymtl v0
#                       v1 : pymtl v1
#
#  --elaborate_only    Only perform elaboration.
#
#  --profile           Use cProfile on the simulation.
#
#  --no_verify         Don't verify the results of the simulation.
#
# Benchmark testing the efficiency of purely combinational design. Wires
# many combinational PassThrough modules together in series.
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
  p.add_argument( "--no_verify",      action="store_true" )

  p.add_argument( "--kernel", default="v1", choices=["v0","v1"] )

  p.add_argument( "nbits",    type=int )
  p.add_argument( "nlinks",   type=int )
  p.add_argument( "nassigns", type=int )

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
# main
#-------------------------------------------------------------------------

def main():

  # Parse commandline, set seed for reproducible results
  opts = parse_cmdline()
  random.seed( 0x4750 )

  # Import proper model
  if   opts.kernel == "v0":
    from comb_vchain_v0 import ValueChain     as model_class
    from comb_vchain_v0 import SimulationTool as sim_class
  elif opts.kernel == "v1":
    from comb_vchain_v1 import ValueChain     as model_class
    from comb_vchain_v1 import SimulationTool as sim_class

  # Run the test, profile if necessary
  if opts.profile:
    import cProfile
    filename = ("{pfx}-{kernel}-{nbits}-{nlinks}-{nassigns}-e{elaborate_only}.prof"
                .format( pfx = get_filename(), **vars( opts ) ) )
    cProfile.runctx('test_func( model_class, sim_class, opts )',
                    globals(), locals(), filename=filename )
  else:
    test_func( model_class, sim_class, opts )

def test_func( model_class, sim_class, opts ):

  model = model_class( opts.nbits, opts.nlinks )
  print "Instantiation done..."

  model.elaborate()
  print "Elaboration done..."
  if opts.elaborate_only: return

  sim = sim_class( model )
  print "Simulator Creation done..."

  if opts.no_verify:
    for i in range( opts.nassigns ):
      model.in_.value = i
      sim.eval_combinational()
  else:
    for i in range( opts.nassigns ):
      model.in_.value = i
      sim.eval_combinational()
      assert model.out.value == i

  print "Simulation done!"

main()
