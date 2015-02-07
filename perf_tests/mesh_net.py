#!/usr/bin/env python
#=========================================================================
# mesh_net.py [options] nrouters injection_rate ncycles
#=========================================================================
#
#  -h --help           Display this message
#  -v --verbose        Verbose mode
#
#  --kernel            Choose pymtl implementation (default v1)
#                       v1   : pymtl v1
#                       jitv : verilog->verilator->cffi jit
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
#  --stats             Collect and dump simulator stats.
#
# Benchmark testing of a variable latency iterative multiplier.
#

import argparse
import sys
import random

from cffi        import FFI
from collections import deque
from pclib   import NetMsg
from NetObject   import NetObject

#-------------------------------------------------------------------------
# Constants
#-------------------------------------------------------------------------

NMESSAGES         = 2*16
PAYLOAD_NBITS     = 16
NENTRIES          = 4
INVALID_TIMESTAMP = 0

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
  p.add_argument( "--stats",          action="store_true" )

  p.add_argument( "--kernel", default="v1", choices=["v1","jitv"] )

  p.add_argument( "--impl", default="bl", choices=["bl","cl","rtl"] )

  p.add_argument( "nrouters",       type=int )
  p.add_argument( "injection_rate", type=int )
  #p.add_argument( "npackets",       type=int )
  p.add_argument( "ncycles" ,       type=int )

  opts = p.parse_args()
  if opts.help: p.error()
  return opts

#-------------------------------------------------------------------------
# get_filename
#-------------------------------------------------------------------------
# Get the current filename.
def get_filename():
  from os.path import basename
  from os.path import splitext
  return splitext( basename( __file__ ) )[0]

#-------------------------------------------------------------------------
# srand/rand
#-------------------------------------------------------------------------
# Using C random allows verification against C implementations.
ffi = FFI()
ffi.cdef("""
  void srand( unsigned int seed );
  int  rand ( void );
""")
libc = ffi.dlopen(None)

#-------------------------------------------------------------------------
# simulate
#-------------------------------------------------------------------------
def simulate( model, sim, opts,  ):

  # Simulation Variables

  packets_gen  = 0
  packets_recv = 0
  sim_done     = False
  verbose      = opts.verbose

  # Message generator

  if opts.impl == 'rtl':
    mk_net_msg = NetMsg( opts.nrouters, NMESSAGES, PAYLOAD_NBITS ).mk_msg
  else:
    mk_net_msg = NetObject

  # Source queues

  src = [ deque() for x in xrange( opts.nrouters ) ]

  # Reset the simulator

  for i in xrange( opts.nrouters ):
    model.out[i].rdy.value = 1
  sim.reset()

  # Simulation loop

  while not sim_done:
    for i in xrange( opts.nrouters ):

      # Generate packet and insert into source queue
      #if ( packets_gen < opts.npackets and
      #     random.randint( 0, 100 ) < opts.injection_rate ):
      #if ( random.randint( 0, 100 ) < opts.injection_rate ):
      if ( (libc.rand() % 100) < opts.injection_rate ):

        # Create uniform random traffic
        #dest = random.randint( 0, opts.nrouters-1 )
        dest = libc.rand() % opts.nrouters
        msg  = mk_net_msg( dest, i, 0, INVALID_TIMESTAMP )
        src[i].append( msg )
        packets_gen += 1

      # Inject from source queue
      if ( len( src[i] ) > 0 ):
        model.in_[i].msg.value = src[i][0]
        model.in_[i].val.value = 1
      else:
        model.in_[i].val.value = 0

      # Receive a packet
      if ( model.out[i].val.value == 1 ):
        packets_recv += 1

      # Pop the source queue
      if ( model.in_[i].rdy.value == 1 ) and ( len( src[i] ) > 0 ):
        src[i].popleft()

    # Increment simulator and print line trace
    sim.cycle()
    if verbose: sim.print_line_trace()

    # Check for completion after drain phase
    #if ( packets_gen >= opts.npackets and packets_gen == packets_recv ):
    if ( sim.ncycles >= opts.ncycles ):
      sim_done = True
      break

    # Debug
    #if sim.ncycles % 100 == 1:
    #  print "{:4}: gen {:5} recv {:5}".format( sim.ncycles,
    #                                           packets_gen,
    #                                           packets_recv )
  print "Packets Sent/Recv: {}/{}".format(packets_gen, packets_recv)

#-------------------------------------------------------------------------
# test_func
#-------------------------------------------------------------------------

def test_func( model_class, sim_class, opts, TranslationTool ):

  model = model_class( opts.nrouters, NMESSAGES, PAYLOAD_NBITS, NENTRIES )
  print "Instantiation done..."

  model = TranslationTool( model )
  model.elaborate()
  print "Elaboration done..."
  if opts.elaborate_only: return

  if   not opts.stats: sim = sim_class( model )
  else:                sim = sim_class( model, collect_metrics = True )
  print "Simulator Creation done..."

  results = simulate( model,                 # model
                      sim,                   # simulator
                      opts,                  # options
                    )

  print "Simulation done! Executed: {} cycles".format( sim.ncycles )

  if opts.stats:
    sim.metrics.print_metrics()
    filename = ("{pfx}-{kernel}-{impl}-{nmults}-e{elaborate_only}.p"
                .format( pfx = get_filename(), **vars( opts ) ) )
    sim.metrics.pickle_metrics( filename )

#-------------------------------------------------------------------------
# main
#-------------------------------------------------------------------------

def main():

  # Parse commandline, set seed for reproducible results
  opts = parse_cmdline()
  #random.seed( 0x4750 )
  libc.srand( 0x4750 )

  v = lambda x : x

  # Import proper model
  if   opts.kernel == "v1" and opts.impl == "bl":
    from mesh_net_BL_v1  import SimulationTool   as sim_class
    from mesh_net_BL_v1  import Bits             as Bits
    from mesh_net_BL_v1  import MeshNetworkBL    as model_class
  elif opts.kernel == "v1" and opts.impl == "cl":
    from mesh_net_CL_v1  import SimulationTool   as sim_class
    from mesh_net_CL_v1  import Bits             as Bits
    from mesh_net_CL_v1  import MeshNetworkCL    as model_class
  elif opts.kernel == "v1" and opts.impl == "rtl":
    from mesh_net_RTL_v1 import SimulationTool   as sim_class
    from mesh_net_RTL_v1 import Bits             as Bits
    from mesh_net_RTL_v1 import MeshNetworkRTL   as model_class
  elif opts.kernel == "jitv":
    assert opts.impl == "rtl"
    from mesh_net_RTL_v1 import SimulationTool   as sim_class
    from mesh_net_RTL_v1 import Bits             as Bits
    from mesh_net_RTL_v1 import MeshNetworkRTL   as model_class
    from mesh_net_RTL_v1 import TranslationTool  as v
  else:
    raise Exception("Invalid kernel+impl configuration!")

  # Run the test, profile if necessary
  if opts.profile:
    import cProfile
    filename = ("{pfx}-{kernel}-{impl}-{nrouters}-{injection_rate}-{npackets}-e{elaborate_only}.prof"
                 .format( pfx = get_filename(), **vars( opts ) ) )
    cProfile.runctx('test_func( model_class, sim_class, opts )',
                    globals(), locals(), filename=filename )
  else:
    test_func( model_class, sim_class, opts, v )

main()
