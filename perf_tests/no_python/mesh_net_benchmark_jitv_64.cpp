#include <verilated.h>
//#include "verilated_vcd_c.h" # only if tracing
#include "VMeshNetworkRTL_0x2c303deb56202139.h"

#include <stdio.h>  // printf()
#include <stdlib.h> // atoi()
#include <assert.h> // assert()
#include <iostream>
#include <vector>
#include <queue>

VMeshNetworkRTL_0x2c303deb56202139 * top;

void doSim( int nrouters, int inject_rate, int sim_cycles ) {

  assert( nrouters == 64 );

  top = new VMeshNetworkRTL_0x2c303deb56202139();

  int i       = 0;
  int idx     = 0;
  int ncycles = 2;
  srand(0x4750);

  int packets_gen  = 0;
  int packets_recv = 0;

  // Message generator and source queues
  std::vector< std::queue<int> > src(nrouters, std::queue<int>());
  QData * in_msg[] = {
    &top->in___024000_msg,
    &top->in___024001_msg,
    &top->in___024002_msg,
    &top->in___024003_msg,
    &top->in___024004_msg,
    &top->in___024005_msg,
    &top->in___024006_msg,
    &top->in___024007_msg,
    &top->in___024008_msg,
    &top->in___024009_msg,
    &top->in___024010_msg,
    &top->in___024011_msg,
    &top->in___024012_msg,
    &top->in___024013_msg,
    &top->in___024014_msg,
    &top->in___024015_msg,
    &top->in___024016_msg,
    &top->in___024017_msg,
    &top->in___024018_msg,
    &top->in___024019_msg,
    &top->in___024020_msg,
    &top->in___024021_msg,
    &top->in___024022_msg,
    &top->in___024023_msg,
    &top->in___024024_msg,
    &top->in___024025_msg,
    &top->in___024026_msg,
    &top->in___024027_msg,
    &top->in___024028_msg,
    &top->in___024029_msg,
    &top->in___024030_msg,
    &top->in___024031_msg,
    &top->in___024032_msg,
    &top->in___024033_msg,
    &top->in___024034_msg,
    &top->in___024035_msg,
    &top->in___024036_msg,
    &top->in___024037_msg,
    &top->in___024038_msg,
    &top->in___024039_msg,
    &top->in___024040_msg,
    &top->in___024041_msg,
    &top->in___024042_msg,
    &top->in___024043_msg,
    &top->in___024044_msg,
    &top->in___024045_msg,
    &top->in___024046_msg,
    &top->in___024047_msg,
    &top->in___024048_msg,
    &top->in___024049_msg,
    &top->in___024050_msg,
    &top->in___024051_msg,
    &top->in___024052_msg,
    &top->in___024053_msg,
    &top->in___024054_msg,
    &top->in___024055_msg,
    &top->in___024056_msg,
    &top->in___024057_msg,
    &top->in___024058_msg,
    &top->in___024059_msg,
    &top->in___024060_msg,
    &top->in___024061_msg,
    &top->in___024062_msg,
    &top->in___024063_msg,
  };
  CData * in_val[] = {
    &top->in___024000_val,
    &top->in___024001_val,
    &top->in___024002_val,
    &top->in___024003_val,
    &top->in___024004_val,
    &top->in___024005_val,
    &top->in___024006_val,
    &top->in___024007_val,
    &top->in___024008_val,
    &top->in___024009_val,
    &top->in___024010_val,
    &top->in___024011_val,
    &top->in___024012_val,
    &top->in___024013_val,
    &top->in___024014_val,
    &top->in___024015_val,
    &top->in___024016_val,
    &top->in___024017_val,
    &top->in___024018_val,
    &top->in___024019_val,
    &top->in___024020_val,
    &top->in___024021_val,
    &top->in___024022_val,
    &top->in___024023_val,
    &top->in___024024_val,
    &top->in___024025_val,
    &top->in___024026_val,
    &top->in___024027_val,
    &top->in___024028_val,
    &top->in___024029_val,
    &top->in___024030_val,
    &top->in___024031_val,
    &top->in___024032_val,
    &top->in___024033_val,
    &top->in___024034_val,
    &top->in___024035_val,
    &top->in___024036_val,
    &top->in___024037_val,
    &top->in___024038_val,
    &top->in___024039_val,
    &top->in___024040_val,
    &top->in___024041_val,
    &top->in___024042_val,
    &top->in___024043_val,
    &top->in___024044_val,
    &top->in___024045_val,
    &top->in___024046_val,
    &top->in___024047_val,
    &top->in___024048_val,
    &top->in___024049_val,
    &top->in___024050_val,
    &top->in___024051_val,
    &top->in___024052_val,
    &top->in___024053_val,
    &top->in___024054_val,
    &top->in___024055_val,
    &top->in___024056_val,
    &top->in___024057_val,
    &top->in___024058_val,
    &top->in___024059_val,
    &top->in___024060_val,
    &top->in___024061_val,
    &top->in___024062_val,
    &top->in___024063_val,
  };
  CData * in_rdy[] = {
    &top->in___024000_rdy,
    &top->in___024001_rdy,
    &top->in___024002_rdy,
    &top->in___024003_rdy,
    &top->in___024004_rdy,
    &top->in___024005_rdy,
    &top->in___024006_rdy,
    &top->in___024007_rdy,
    &top->in___024008_rdy,
    &top->in___024009_rdy,
    &top->in___024010_rdy,
    &top->in___024011_rdy,
    &top->in___024012_rdy,
    &top->in___024013_rdy,
    &top->in___024014_rdy,
    &top->in___024015_rdy,
    &top->in___024016_rdy,
    &top->in___024017_rdy,
    &top->in___024018_rdy,
    &top->in___024019_rdy,
    &top->in___024020_rdy,
    &top->in___024021_rdy,
    &top->in___024022_rdy,
    &top->in___024023_rdy,
    &top->in___024024_rdy,
    &top->in___024025_rdy,
    &top->in___024026_rdy,
    &top->in___024027_rdy,
    &top->in___024028_rdy,
    &top->in___024029_rdy,
    &top->in___024030_rdy,
    &top->in___024031_rdy,
    &top->in___024032_rdy,
    &top->in___024033_rdy,
    &top->in___024034_rdy,
    &top->in___024035_rdy,
    &top->in___024036_rdy,
    &top->in___024037_rdy,
    &top->in___024038_rdy,
    &top->in___024039_rdy,
    &top->in___024040_rdy,
    &top->in___024041_rdy,
    &top->in___024042_rdy,
    &top->in___024043_rdy,
    &top->in___024044_rdy,
    &top->in___024045_rdy,
    &top->in___024046_rdy,
    &top->in___024047_rdy,
    &top->in___024048_rdy,
    &top->in___024049_rdy,
    &top->in___024050_rdy,
    &top->in___024051_rdy,
    &top->in___024052_rdy,
    &top->in___024053_rdy,
    &top->in___024054_rdy,
    &top->in___024055_rdy,
    &top->in___024056_rdy,
    &top->in___024057_rdy,
    &top->in___024058_rdy,
    &top->in___024059_rdy,
    &top->in___024060_rdy,
    &top->in___024061_rdy,
    &top->in___024062_rdy,
    &top->in___024063_rdy,
  };
  QData * out_msg[] = {
    &top->out__024000_msg,
    &top->out__024001_msg,
    &top->out__024002_msg,
    &top->out__024003_msg,
    &top->out__024004_msg,
    &top->out__024005_msg,
    &top->out__024006_msg,
    &top->out__024007_msg,
    &top->out__024008_msg,
    &top->out__024009_msg,
    &top->out__024010_msg,
    &top->out__024011_msg,
    &top->out__024012_msg,
    &top->out__024013_msg,
    &top->out__024014_msg,
    &top->out__024015_msg,
    &top->out__024016_msg,
    &top->out__024017_msg,
    &top->out__024018_msg,
    &top->out__024019_msg,
    &top->out__024020_msg,
    &top->out__024021_msg,
    &top->out__024022_msg,
    &top->out__024023_msg,
    &top->out__024024_msg,
    &top->out__024025_msg,
    &top->out__024026_msg,
    &top->out__024027_msg,
    &top->out__024028_msg,
    &top->out__024029_msg,
    &top->out__024030_msg,
    &top->out__024031_msg,
    &top->out__024032_msg,
    &top->out__024033_msg,
    &top->out__024034_msg,
    &top->out__024035_msg,
    &top->out__024036_msg,
    &top->out__024037_msg,
    &top->out__024038_msg,
    &top->out__024039_msg,
    &top->out__024040_msg,
    &top->out__024041_msg,
    &top->out__024042_msg,
    &top->out__024043_msg,
    &top->out__024044_msg,
    &top->out__024045_msg,
    &top->out__024046_msg,
    &top->out__024047_msg,
    &top->out__024048_msg,
    &top->out__024049_msg,
    &top->out__024050_msg,
    &top->out__024051_msg,
    &top->out__024052_msg,
    &top->out__024053_msg,
    &top->out__024054_msg,
    &top->out__024055_msg,
    &top->out__024056_msg,
    &top->out__024057_msg,
    &top->out__024058_msg,
    &top->out__024059_msg,
    &top->out__024060_msg,
    &top->out__024061_msg,
    &top->out__024062_msg,
    &top->out__024063_msg,
  };
  CData * out_val[] = {
    &top->out__024000_val,
    &top->out__024001_val,
    &top->out__024002_val,
    &top->out__024003_val,
    &top->out__024004_val,
    &top->out__024005_val,
    &top->out__024006_val,
    &top->out__024007_val,
    &top->out__024008_val,
    &top->out__024009_val,
    &top->out__024010_val,
    &top->out__024011_val,
    &top->out__024012_val,
    &top->out__024013_val,
    &top->out__024014_val,
    &top->out__024015_val,
    &top->out__024016_val,
    &top->out__024017_val,
    &top->out__024018_val,
    &top->out__024019_val,
    &top->out__024020_val,
    &top->out__024021_val,
    &top->out__024022_val,
    &top->out__024023_val,
    &top->out__024024_val,
    &top->out__024025_val,
    &top->out__024026_val,
    &top->out__024027_val,
    &top->out__024028_val,
    &top->out__024029_val,
    &top->out__024030_val,
    &top->out__024031_val,
    &top->out__024032_val,
    &top->out__024033_val,
    &top->out__024034_val,
    &top->out__024035_val,
    &top->out__024036_val,
    &top->out__024037_val,
    &top->out__024038_val,
    &top->out__024039_val,
    &top->out__024040_val,
    &top->out__024041_val,
    &top->out__024042_val,
    &top->out__024043_val,
    &top->out__024044_val,
    &top->out__024045_val,
    &top->out__024046_val,
    &top->out__024047_val,
    &top->out__024048_val,
    &top->out__024049_val,
    &top->out__024050_val,
    &top->out__024051_val,
    &top->out__024052_val,
    &top->out__024053_val,
    &top->out__024054_val,
    &top->out__024055_val,
    &top->out__024056_val,
    &top->out__024057_val,
    &top->out__024058_val,
    &top->out__024059_val,
    &top->out__024060_val,
    &top->out__024061_val,
    &top->out__024062_val,
    &top->out__024063_val,
  };
  CData * out_rdy[] = {
    &top->out__024000_rdy,
    &top->out__024001_rdy,
    &top->out__024002_rdy,
    &top->out__024003_rdy,
    &top->out__024004_rdy,
    &top->out__024005_rdy,
    &top->out__024006_rdy,
    &top->out__024007_rdy,
    &top->out__024008_rdy,
    &top->out__024009_rdy,
    &top->out__024010_rdy,
    &top->out__024011_rdy,
    &top->out__024012_rdy,
    &top->out__024013_rdy,
    &top->out__024014_rdy,
    &top->out__024015_rdy,
    &top->out__024016_rdy,
    &top->out__024017_rdy,
    &top->out__024018_rdy,
    &top->out__024019_rdy,
    &top->out__024020_rdy,
    &top->out__024021_rdy,
    &top->out__024022_rdy,
    &top->out__024023_rdy,
    &top->out__024024_rdy,
    &top->out__024025_rdy,
    &top->out__024026_rdy,
    &top->out__024027_rdy,
    &top->out__024028_rdy,
    &top->out__024029_rdy,
    &top->out__024030_rdy,
    &top->out__024031_rdy,
    &top->out__024032_rdy,
    &top->out__024033_rdy,
    &top->out__024034_rdy,
    &top->out__024035_rdy,
    &top->out__024036_rdy,
    &top->out__024037_rdy,
    &top->out__024038_rdy,
    &top->out__024039_rdy,
    &top->out__024040_rdy,
    &top->out__024041_rdy,
    &top->out__024042_rdy,
    &top->out__024043_rdy,
    &top->out__024044_rdy,
    &top->out__024045_rdy,
    &top->out__024046_rdy,
    &top->out__024047_rdy,
    &top->out__024048_rdy,
    &top->out__024049_rdy,
    &top->out__024050_rdy,
    &top->out__024051_rdy,
    &top->out__024052_rdy,
    &top->out__024053_rdy,
    &top->out__024054_rdy,
    &top->out__024055_rdy,
    &top->out__024056_rdy,
    &top->out__024057_rdy,
    &top->out__024058_rdy,
    &top->out__024059_rdy,
    &top->out__024060_rdy,
    &top->out__024061_rdy,
    &top->out__024062_rdy,
    &top->out__024063_rdy,
  };

  // initialize input vals

  for( int i = 0; i < nrouters; i++ ){
    *in_msg[i] = 0;
    *in_val[i] = 0;
    *out_rdy[i] = 1;
  }

  // reset the simulator

  top->clk   = 0;
  top->reset = 1;
  for(int j = 0; j<2; j++ ) {
    top->eval();
    top->clk = 1;
    top->eval();
    top->clk = 0;
  }
  top->reset = 0;


  // Simulation loop

  while ( ncycles < sim_cycles ) {
    //printf("---%2d\n", ncycles );
    for( int i = 0; i < nrouters; i++) {

      // Generate packet and insert into source queue
      if ( (rand() % 100) < inject_rate ) {

        // Create uniform random traffic
        int dest = rand() % nrouters;
        long msg  = dest << 27;
        printf("%9x\n", msg );
        src[i].push( msg );
        packets_gen += 1;
      }


      // Inject from source queue
      if ( src[i].size() > 0 ) {
        *in_msg[i] =  src[i].front();
        *in_val[i] =  1;
      } else {
        *in_val[i] =  0;
      }

      // Receive a packet
      if ( *out_val[i] == 1 ) {
        //printf(" out: %d (%d)\n", i, *out_msg[i] );
        packets_recv += 1;
      }

      // Pop the source queue
      if ( *in_rdy[i] == 1 and src[i].size() > 0 ) {
        //printf("path: %2x -> %2x\n", i, src[i].front() );
        src[i].pop();
      }

    }

    //------------------------------------------------------------------
    // Cycle
    //------------------------------------------------------------------
    top->eval(); top->clk = 1;
    top->eval(); top->clk = 0;

    ncycles++;
  }

  std::cout << std::endl << "Cycles Executed: " << ncycles << std::endl;
  printf("Packets gen: %d recv: %d\n", packets_gen, packets_recv );

  top->final();
}

int main( int argc, char* argv[] )
{
  assert( argc == 4 );
  doSim( atoi( argv[1] ), atoi( argv[2]), atoi(argv[3]) );
  return 0;
}
