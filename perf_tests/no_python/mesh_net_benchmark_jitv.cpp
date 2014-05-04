#include <verilated.h>
//#include "verilated_vcd_c.h" # only if tracing
#include "VMeshNetworkRTL_0x30a9abddbd5c969.h"

#include <stdio.h>  // printf()
#include <stdlib.h> // atoi()
#include <assert.h> // assert()
#include <iostream>
#include <vector>
#include <queue>

VMeshNetworkRTL_0x30a9abddbd5c969 * top;

void doSim( int nrouters, int inject_rate, int sim_cycles ) {

  assert( nrouters == 16 );

  top = new VMeshNetworkRTL_0x30a9abddbd5c969();
  top->in___024000_msg = 0;
  top->in___024000_val = 0;
  top->in___024001_msg = 0;
  top->in___024001_val = 0;
  top->in___024002_msg = 0;
  top->in___024002_val = 0;
  top->in___024003_msg = 0;
  top->in___024003_val = 0;
  top->in___024004_msg = 0;
  top->in___024004_val = 0;
  top->in___024005_msg = 0;
  top->in___024005_val = 0;
  top->in___024006_msg = 0;
  top->in___024006_val = 0;
  top->in___024007_msg = 0;
  top->in___024007_val = 0;
  top->in___024008_msg = 0;
  top->in___024008_val = 0;
  top->in___024009_msg = 0;
  top->in___024009_val = 0;
  top->in___024010_msg = 0;
  top->in___024010_val = 0;
  top->in___024011_msg = 0;
  top->in___024011_val = 0;
  top->in___024012_msg = 0;
  top->in___024012_val = 0;
  top->in___024013_msg = 0;
  top->in___024013_val = 0;
  top->in___024014_msg = 0;
  top->in___024014_val = 0;
  top->in___024015_msg = 0;
  top->in___024015_val = 0;
  top->out__024000_rdy = 1;
  top->out__024001_rdy = 1;
  top->out__024002_rdy = 1;
  top->out__024003_rdy = 1;
  top->out__024004_rdy = 1;
  top->out__024005_rdy = 1;
  top->out__024006_rdy = 1;
  top->out__024007_rdy = 1;
  top->out__024008_rdy = 1;
  top->out__024009_rdy = 1;
  top->out__024010_rdy = 1;
  top->out__024011_rdy = 1;
  top->out__024012_rdy = 1;
  top->out__024013_rdy = 1;
  top->out__024014_rdy = 1;
  top->out__024015_rdy = 1;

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

  int i       = 0;
  int idx     = 0;
  int ncycles = 2;
  srand(0x4750);

  int packets_gen  = 0;
  int packets_recv = 0;

  // Message generator and source queues
  std::vector< std::queue<int> > src(nrouters, std::queue<int>());
  IData * in_msg[] = {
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
    &top->in___024015_msg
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
    &top->in___024015_val
  };
  IData * out_msg[] = {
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
    &top->out__024015_msg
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
    &top->out__024015_val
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
    &top->in___024015_rdy
  };

  // Simulation loop

  while ( ncycles < sim_cycles ) {
    //printf("---%2d\n", ncycles );
    for( int i = 0; i < nrouters; i++) {

      // Generate packet and insert into source queue
      if ( (rand() % 100) < inject_rate ) {

        // Create uniform random traffic
        int dest = rand() % nrouters;
        int msg  = dest << 25;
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
