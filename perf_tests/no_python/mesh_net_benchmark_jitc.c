#include <stdio.h>  // printf()
#include <stdlib.h> // atoi()
#include <assert.h> // assert()
#include <iostream>
#include <vector>
#include <queue>

extern "C" void cycle(
 unsigned int   _top_clk,
 unsigned int   _top_reset,
 unsigned int   _top_in__IDX000_msg,
 unsigned int   _top_in__IDX000_val,
 unsigned int   _top_in__IDX001_msg,
 unsigned int   _top_in__IDX001_val,
 unsigned int   _top_in__IDX002_msg,
 unsigned int   _top_in__IDX002_val,
 unsigned int   _top_in__IDX003_msg,
 unsigned int   _top_in__IDX003_val,
 unsigned int   _top_in__IDX004_msg,
 unsigned int   _top_in__IDX004_val,
 unsigned int   _top_in__IDX005_msg,
 unsigned int   _top_in__IDX005_val,
 unsigned int   _top_in__IDX006_msg,
 unsigned int   _top_in__IDX006_val,
 unsigned int   _top_in__IDX007_msg,
 unsigned int   _top_in__IDX007_val,
 unsigned int   _top_in__IDX008_msg,
 unsigned int   _top_in__IDX008_val,
 unsigned int   _top_in__IDX009_msg,
 unsigned int   _top_in__IDX009_val,
 unsigned int   _top_in__IDX010_msg,
 unsigned int   _top_in__IDX010_val,
 unsigned int   _top_in__IDX011_msg,
 unsigned int   _top_in__IDX011_val,
 unsigned int   _top_in__IDX012_msg,
 unsigned int   _top_in__IDX012_val,
 unsigned int   _top_in__IDX013_msg,
 unsigned int   _top_in__IDX013_val,
 unsigned int   _top_in__IDX014_msg,
 unsigned int   _top_in__IDX014_val,
 unsigned int   _top_in__IDX015_msg,
 unsigned int   _top_in__IDX015_val,
 unsigned int   _top_out_IDX000_rdy,
 unsigned int   _top_out_IDX001_rdy,
 unsigned int   _top_out_IDX002_rdy,
 unsigned int   _top_out_IDX003_rdy,
 unsigned int   _top_out_IDX004_rdy,
 unsigned int   _top_out_IDX005_rdy,
 unsigned int   _top_out_IDX006_rdy,
 unsigned int   _top_out_IDX007_rdy,
 unsigned int   _top_out_IDX008_rdy,
 unsigned int   _top_out_IDX009_rdy,
 unsigned int   _top_out_IDX010_rdy,
 unsigned int   _top_out_IDX011_rdy,
 unsigned int   _top_out_IDX012_rdy,
 unsigned int   _top_out_IDX013_rdy,
 unsigned int   _top_out_IDX014_rdy,
 unsigned int   _top_out_IDX015_rdy,
 unsigned int * _top_in__IDX000_rdy,
 unsigned int * _top_in__IDX001_rdy,
 unsigned int * _top_in__IDX002_rdy,
 unsigned int * _top_in__IDX003_rdy,
 unsigned int * _top_in__IDX004_rdy,
 unsigned int * _top_in__IDX005_rdy,
 unsigned int * _top_in__IDX006_rdy,
 unsigned int * _top_in__IDX007_rdy,
 unsigned int * _top_in__IDX008_rdy,
 unsigned int * _top_in__IDX009_rdy,
 unsigned int * _top_in__IDX010_rdy,
 unsigned int * _top_in__IDX011_rdy,
 unsigned int * _top_in__IDX012_rdy,
 unsigned int * _top_in__IDX013_rdy,
 unsigned int * _top_in__IDX014_rdy,
 unsigned int * _top_in__IDX015_rdy,
 unsigned int * _top_out_IDX000_msg,
 unsigned int * _top_out_IDX000_val,
 unsigned int * _top_out_IDX001_msg,
 unsigned int * _top_out_IDX001_val,
 unsigned int * _top_out_IDX002_msg,
 unsigned int * _top_out_IDX002_val,
 unsigned int * _top_out_IDX003_msg,
 unsigned int * _top_out_IDX003_val,
 unsigned int * _top_out_IDX004_msg,
 unsigned int * _top_out_IDX004_val,
 unsigned int * _top_out_IDX005_msg,
 unsigned int * _top_out_IDX005_val,
 unsigned int * _top_out_IDX006_msg,
 unsigned int * _top_out_IDX006_val,
 unsigned int * _top_out_IDX007_msg,
 unsigned int * _top_out_IDX007_val,
 unsigned int * _top_out_IDX008_msg,
 unsigned int * _top_out_IDX008_val,
 unsigned int * _top_out_IDX009_msg,
 unsigned int * _top_out_IDX009_val,
 unsigned int * _top_out_IDX010_msg,
 unsigned int * _top_out_IDX010_val,
 unsigned int * _top_out_IDX011_msg,
 unsigned int * _top_out_IDX011_val,
 unsigned int * _top_out_IDX012_msg,
 unsigned int * _top_out_IDX012_val,
 unsigned int * _top_out_IDX013_msg,
 unsigned int * _top_out_IDX013_val,
 unsigned int * _top_out_IDX014_msg,
 unsigned int * _top_out_IDX014_val,
 unsigned int * _top_out_IDX015_msg,
 unsigned int * _top_out_IDX015_val
);

unsigned int clk;
unsigned int reset;
unsigned int in__IDX000_msg;
unsigned int in__IDX000_val;
unsigned int in__IDX001_msg;
unsigned int in__IDX001_val;
unsigned int in__IDX002_msg;
unsigned int in__IDX002_val;
unsigned int in__IDX003_msg;
unsigned int in__IDX003_val;
unsigned int in__IDX004_msg;
unsigned int in__IDX004_val;
unsigned int in__IDX005_msg;
unsigned int in__IDX005_val;
unsigned int in__IDX006_msg;
unsigned int in__IDX006_val;
unsigned int in__IDX007_msg;
unsigned int in__IDX007_val;
unsigned int in__IDX008_msg;
unsigned int in__IDX008_val;
unsigned int in__IDX009_msg;
unsigned int in__IDX009_val;
unsigned int in__IDX010_msg;
unsigned int in__IDX010_val;
unsigned int in__IDX011_msg;
unsigned int in__IDX011_val;
unsigned int in__IDX012_msg;
unsigned int in__IDX012_val;
unsigned int in__IDX013_msg;
unsigned int in__IDX013_val;
unsigned int in__IDX014_msg;
unsigned int in__IDX014_val;
unsigned int in__IDX015_msg;
unsigned int in__IDX015_val;
unsigned int out_IDX000_rdy;
unsigned int out_IDX001_rdy;
unsigned int out_IDX002_rdy;
unsigned int out_IDX003_rdy;
unsigned int out_IDX004_rdy;
unsigned int out_IDX005_rdy;
unsigned int out_IDX006_rdy;
unsigned int out_IDX007_rdy;
unsigned int out_IDX008_rdy;
unsigned int out_IDX009_rdy;
unsigned int out_IDX010_rdy;
unsigned int out_IDX011_rdy;
unsigned int out_IDX012_rdy;
unsigned int out_IDX013_rdy;
unsigned int out_IDX014_rdy;
unsigned int out_IDX015_rdy;
unsigned int in__IDX000_rdy;
unsigned int in__IDX001_rdy;
unsigned int in__IDX002_rdy;
unsigned int in__IDX003_rdy;
unsigned int in__IDX004_rdy;
unsigned int in__IDX005_rdy;
unsigned int in__IDX006_rdy;
unsigned int in__IDX007_rdy;
unsigned int in__IDX008_rdy;
unsigned int in__IDX009_rdy;
unsigned int in__IDX010_rdy;
unsigned int in__IDX011_rdy;
unsigned int in__IDX012_rdy;
unsigned int in__IDX013_rdy;
unsigned int in__IDX014_rdy;
unsigned int in__IDX015_rdy;
unsigned int out_IDX000_msg;
unsigned int out_IDX000_val;
unsigned int out_IDX001_msg;
unsigned int out_IDX001_val;
unsigned int out_IDX002_msg;
unsigned int out_IDX002_val;
unsigned int out_IDX003_msg;
unsigned int out_IDX003_val;
unsigned int out_IDX004_msg;
unsigned int out_IDX004_val;
unsigned int out_IDX005_msg;
unsigned int out_IDX005_val;
unsigned int out_IDX006_msg;
unsigned int out_IDX006_val;
unsigned int out_IDX007_msg;
unsigned int out_IDX007_val;
unsigned int out_IDX008_msg;
unsigned int out_IDX008_val;
unsigned int out_IDX009_msg;
unsigned int out_IDX009_val;
unsigned int out_IDX010_msg;
unsigned int out_IDX010_val;
unsigned int out_IDX011_msg;
unsigned int out_IDX011_val;
unsigned int out_IDX012_msg;
unsigned int out_IDX012_val;
unsigned int out_IDX013_msg;
unsigned int out_IDX013_val;
unsigned int out_IDX014_msg;
unsigned int out_IDX014_val;
unsigned int out_IDX015_msg;
unsigned int out_IDX015_val;

void doSim( int nrouters, int inject_rate, int sim_cycles ) {

  clk = 0;
  reset = 1;
  in__IDX000_msg = 0;
  in__IDX000_val = 0;
  in__IDX001_msg = 0;
  in__IDX001_val = 0;
  in__IDX002_msg = 0;
  in__IDX002_val = 0;
  in__IDX003_msg = 0;
  in__IDX003_val = 0;
  in__IDX004_msg = 0;
  in__IDX004_val = 0;
  in__IDX005_msg = 0;
  in__IDX005_val = 0;
  in__IDX006_msg = 0;
  in__IDX006_val = 0;
  in__IDX007_msg = 0;
  in__IDX007_val = 0;
  in__IDX008_msg = 0;
  in__IDX008_val = 0;
  in__IDX009_msg = 0;
  in__IDX009_val = 0;
  in__IDX010_msg = 0;
  in__IDX010_val = 0;
  in__IDX011_msg = 0;
  in__IDX011_val = 0;
  in__IDX012_msg = 0;
  in__IDX012_val = 0;
  in__IDX013_msg = 0;
  in__IDX013_val = 0;
  in__IDX014_msg = 0;
  in__IDX014_val = 0;
  in__IDX015_msg = 0;
  in__IDX015_val = 0;
  out_IDX000_rdy = 1;
  out_IDX001_rdy = 1;
  out_IDX002_rdy = 1;
  out_IDX003_rdy = 1;
  out_IDX004_rdy = 1;
  out_IDX005_rdy = 1;
  out_IDX006_rdy = 1;
  out_IDX007_rdy = 1;
  out_IDX008_rdy = 1;
  out_IDX009_rdy = 1;
  out_IDX010_rdy = 1;
  out_IDX011_rdy = 1;
  out_IDX012_rdy = 1;
  out_IDX013_rdy = 1;
  out_IDX014_rdy = 1;
  out_IDX015_rdy = 1;
  in__IDX000_rdy = 0;
  in__IDX001_rdy = 0;
  in__IDX002_rdy = 0;
  in__IDX003_rdy = 0;
  in__IDX004_rdy = 0;
  in__IDX005_rdy = 0;
  in__IDX006_rdy = 0;
  in__IDX007_rdy = 0;
  in__IDX008_rdy = 0;
  in__IDX009_rdy = 0;
  in__IDX010_rdy = 0;
  in__IDX011_rdy = 0;
  in__IDX012_rdy = 0;
  in__IDX013_rdy = 0;
  in__IDX014_rdy = 0;
  in__IDX015_rdy = 0;
  out_IDX000_msg = 0;
  out_IDX000_val = 0;
  out_IDX001_msg = 0;
  out_IDX001_val = 0;
  out_IDX002_msg = 0;
  out_IDX002_val = 0;
  out_IDX003_msg = 0;
  out_IDX003_val = 0;
  out_IDX004_msg = 0;
  out_IDX004_val = 0;
  out_IDX005_msg = 0;
  out_IDX005_val = 0;
  out_IDX006_msg = 0;
  out_IDX006_val = 0;
  out_IDX007_msg = 0;
  out_IDX007_val = 0;
  out_IDX008_msg = 0;
  out_IDX008_val = 0;
  out_IDX009_msg = 0;
  out_IDX009_val = 0;
  out_IDX010_msg = 0;
  out_IDX010_val = 0;
  out_IDX011_msg = 0;
  out_IDX011_val = 0;
  out_IDX012_msg = 0;
  out_IDX012_val = 0;
  out_IDX013_msg = 0;
  out_IDX013_val = 0;
  out_IDX014_msg = 0;
  out_IDX014_val = 0;
  out_IDX015_msg = 0;
  out_IDX015_val = 0;

  // reset the simulator

  for(int j = 0; j<2; j++ ) {
   cycle(
       clk,
       reset,
       in__IDX000_msg,
       in__IDX000_val,
       in__IDX001_msg,
       in__IDX001_val,
       in__IDX002_msg,
       in__IDX002_val,
       in__IDX003_msg,
       in__IDX003_val,
       in__IDX004_msg,
       in__IDX004_val,
       in__IDX005_msg,
       in__IDX005_val,
       in__IDX006_msg,
       in__IDX006_val,
       in__IDX007_msg,
       in__IDX007_val,
       in__IDX008_msg,
       in__IDX008_val,
       in__IDX009_msg,
       in__IDX009_val,
       in__IDX010_msg,
       in__IDX010_val,
       in__IDX011_msg,
       in__IDX011_val,
       in__IDX012_msg,
       in__IDX012_val,
       in__IDX013_msg,
       in__IDX013_val,
       in__IDX014_msg,
       in__IDX014_val,
       in__IDX015_msg,
       in__IDX015_val,
       out_IDX000_rdy,
       out_IDX001_rdy,
       out_IDX002_rdy,
       out_IDX003_rdy,
       out_IDX004_rdy,
       out_IDX005_rdy,
       out_IDX006_rdy,
       out_IDX007_rdy,
       out_IDX008_rdy,
       out_IDX009_rdy,
       out_IDX010_rdy,
       out_IDX011_rdy,
       out_IDX012_rdy,
       out_IDX013_rdy,
       out_IDX014_rdy,
       out_IDX015_rdy,
     & in__IDX000_rdy,
     & in__IDX001_rdy,
     & in__IDX002_rdy,
     & in__IDX003_rdy,
     & in__IDX004_rdy,
     & in__IDX005_rdy,
     & in__IDX006_rdy,
     & in__IDX007_rdy,
     & in__IDX008_rdy,
     & in__IDX009_rdy,
     & in__IDX010_rdy,
     & in__IDX011_rdy,
     & in__IDX012_rdy,
     & in__IDX013_rdy,
     & in__IDX014_rdy,
     & in__IDX015_rdy,
     & out_IDX000_msg,
     & out_IDX000_val,
     & out_IDX001_msg,
     & out_IDX001_val,
     & out_IDX002_msg,
     & out_IDX002_val,
     & out_IDX003_msg,
     & out_IDX003_val,
     & out_IDX004_msg,
     & out_IDX004_val,
     & out_IDX005_msg,
     & out_IDX005_val,
     & out_IDX006_msg,
     & out_IDX006_val,
     & out_IDX007_msg,
     & out_IDX007_val,
     & out_IDX008_msg,
     & out_IDX008_val,
     & out_IDX009_msg,
     & out_IDX009_val,
     & out_IDX010_msg,
     & out_IDX010_val,
     & out_IDX011_msg,
     & out_IDX011_val,
     & out_IDX012_msg,
     & out_IDX012_val,
     & out_IDX013_msg,
     & out_IDX013_val,
     & out_IDX014_msg,
     & out_IDX014_val,
     & out_IDX015_msg,
     & out_IDX015_val
    );
  }

  int i       = 0;
  int idx     = 0;
  int ncycles = 0;
  srand(0x4750);

  int packets_gen  = 0;
  int packets_recv = 0;

  // Message generator and source queues
  std::vector< std::queue<int> > src(nrouters, std::queue<int>());
  unsigned int * in_msg[] = {
    &in__IDX000_msg,
    &in__IDX001_msg,
    &in__IDX002_msg,
    &in__IDX003_msg,
    &in__IDX004_msg,
    &in__IDX005_msg,
    &in__IDX006_msg,
    &in__IDX007_msg,
    &in__IDX008_msg,
    &in__IDX009_msg,
    &in__IDX010_msg,
    &in__IDX011_msg,
    &in__IDX012_msg,
    &in__IDX013_msg,
    &in__IDX014_msg,
    &in__IDX015_msg
  };
  unsigned int * in_val[] = {
    &in__IDX000_val,
    &in__IDX001_val,
    &in__IDX002_val,
    &in__IDX003_val,
    &in__IDX004_val,
    &in__IDX005_val,
    &in__IDX006_val,
    &in__IDX007_val,
    &in__IDX008_val,
    &in__IDX009_val,
    &in__IDX010_val,
    &in__IDX011_val,
    &in__IDX012_val,
    &in__IDX013_val,
    &in__IDX014_val,
    &in__IDX015_val
  };
  unsigned int * out_val[] = {
    &out_IDX000_val,
    &out_IDX001_val,
    &out_IDX002_val,
    &out_IDX003_val,
    &out_IDX004_val,
    &out_IDX005_val,
    &out_IDX006_val,
    &out_IDX007_val,
    &out_IDX008_val,
    &out_IDX009_val,
    &out_IDX010_val,
    &out_IDX011_val,
    &out_IDX012_val,
    &out_IDX013_val,
    &out_IDX014_val,
    &out_IDX015_val
  };
  unsigned int * in_rdy[] = {
    &in__IDX000_rdy,
    &in__IDX001_rdy,
    &in__IDX002_rdy,
    &in__IDX003_rdy,
    &in__IDX004_rdy,
    &in__IDX005_rdy,
    &in__IDX006_rdy,
    &in__IDX007_rdy,
    &in__IDX008_rdy,
    &in__IDX009_rdy,
    &in__IDX010_rdy,
    &in__IDX011_rdy,
    &in__IDX012_rdy,
    &in__IDX013_rdy,
    &in__IDX014_rdy,
    &in__IDX015_rdy
  };

  // Simulation loop

  while ( ncycles < sim_cycles ) {
    for( int i = 0; i < nrouters; i++) {

      // Generate packet and insert into source queue
      if ( (rand() % 100) < inject_rate ) {

        // Create uniform random traffic
        int dest = rand() % nrouters;
        int msg  = dest;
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
      if ( *out_val[i] == 1 )
        packets_recv += 1;

      // Pop the source queue
      if ( *in_rdy[i] == 1 and src[i].size() > 0 )
        src[i].pop();

    }

     cycle(
         clk,
         reset,
         in__IDX000_msg,
         in__IDX000_val,
         in__IDX001_msg,
         in__IDX001_val,
         in__IDX002_msg,
         in__IDX002_val,
         in__IDX003_msg,
         in__IDX003_val,
         in__IDX004_msg,
         in__IDX004_val,
         in__IDX005_msg,
         in__IDX005_val,
         in__IDX006_msg,
         in__IDX006_val,
         in__IDX007_msg,
         in__IDX007_val,
         in__IDX008_msg,
         in__IDX008_val,
         in__IDX009_msg,
         in__IDX009_val,
         in__IDX010_msg,
         in__IDX010_val,
         in__IDX011_msg,
         in__IDX011_val,
         in__IDX012_msg,
         in__IDX012_val,
         in__IDX013_msg,
         in__IDX013_val,
         in__IDX014_msg,
         in__IDX014_val,
         in__IDX015_msg,
         in__IDX015_val,
         out_IDX000_rdy,
         out_IDX001_rdy,
         out_IDX002_rdy,
         out_IDX003_rdy,
         out_IDX004_rdy,
         out_IDX005_rdy,
         out_IDX006_rdy,
         out_IDX007_rdy,
         out_IDX008_rdy,
         out_IDX009_rdy,
         out_IDX010_rdy,
         out_IDX011_rdy,
         out_IDX012_rdy,
         out_IDX013_rdy,
         out_IDX014_rdy,
         out_IDX015_rdy,
       & in__IDX000_rdy,
       & in__IDX001_rdy,
       & in__IDX002_rdy,
       & in__IDX003_rdy,
       & in__IDX004_rdy,
       & in__IDX005_rdy,
       & in__IDX006_rdy,
       & in__IDX007_rdy,
       & in__IDX008_rdy,
       & in__IDX009_rdy,
       & in__IDX010_rdy,
       & in__IDX011_rdy,
       & in__IDX012_rdy,
       & in__IDX013_rdy,
       & in__IDX014_rdy,
       & in__IDX015_rdy,
       & out_IDX000_msg,
       & out_IDX000_val,
       & out_IDX001_msg,
       & out_IDX001_val,
       & out_IDX002_msg,
       & out_IDX002_val,
       & out_IDX003_msg,
       & out_IDX003_val,
       & out_IDX004_msg,
       & out_IDX004_val,
       & out_IDX005_msg,
       & out_IDX005_val,
       & out_IDX006_msg,
       & out_IDX006_val,
       & out_IDX007_msg,
       & out_IDX007_val,
       & out_IDX008_msg,
       & out_IDX008_val,
       & out_IDX009_msg,
       & out_IDX009_val,
       & out_IDX010_msg,
       & out_IDX010_val,
       & out_IDX011_msg,
       & out_IDX011_val,
       & out_IDX012_msg,
       & out_IDX012_val,
       & out_IDX013_msg,
       & out_IDX013_val,
       & out_IDX014_msg,
       & out_IDX014_val,
       & out_IDX015_msg,
       & out_IDX015_val
      );


    ncycles++;
  }

  std::cout << std::endl << "Cycles Executed: " << ncycles << std::endl;
  printf("Packets gen: %d recv: %d\n", packets_gen, packets_recv );
}


int main( int argc, char* argv[] )
{
  assert( argc == 4 );
  doSim( atoi( argv[1] ), atoi( argv[2]), atoi(argv[3]) );
  return 0;
}

