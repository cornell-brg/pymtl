#include <stdio.h>  // printf()
#include <stdlib.h> // atoi()
#include <assert.h> // assert()
#include "../../../parc-csrc-mtllib/examples/test_vectors.h"

typedef struct {
  unsigned int in__msga;  // net_00008
  unsigned int in__msgb;  // net_00002
  unsigned int in__rdy;  // net_00001
  unsigned int in__val;  // net_00000
  unsigned int out_msga;  // net_00009
  unsigned int out_msgb;  // net_00003
  unsigned int out_rdy;  // net_00004
  unsigned int out_val;  // net_00006
} iface_t;

extern "C" void cycle(
  unsigned int   _top_clk,
  unsigned int   _top_reset,
  iface_t * top
);

iface_t top;

void doSim( int nmults ) {

  unsigned int clk   = 0;
  unsigned int reset = 1;
  top.in__msga  = 0;
  top.in__msgb  = 0;
  top.in__val   = 0;
  top.out_rdy   = 0;
  top.in__rdy   = 0;
  top.out_msga  = 0;
  top.out_msgb  = 0;
  top.out_val   = 0;

  for(int j = 0; j<2; j++ ) {
    cycle( clk, reset, &top);
  }

  top.in__val = 1;
  top.out_rdy = 1;

  int i       = 0;
  int idx     = 0;
  int ncycles = 1;

  while ( (i < nmults) || (top.out_val == 0) ) {

    if ( top.in__rdy == 1 ) {
      //printf(" >>> %x (%d)  == %x (%d)\n", 
      //                                 test_vectors[idx][0],
      //                                 test_vectors[idx][0],
      //                                 test_vectors[idx][1],
      //                                 test_vectors[idx][1]);
      top.in__msga = test_vectors[idx][0];
      top.in__msgb = test_vectors[idx][1];
    }

    cycle( clk, reset, &top);

    if ( top.out_val == 1 ) {
      int result = top.out_msga;
      //printf(" <<< %x (%d)  == %x (%d)\n", result, result, 
      //                                 test_vectors[idx][2],
      //                                 test_vectors[idx][2]);
      assert( result == test_vectors[idx][2] );
      i++;
      idx = i % 1000;
    }

    ncycles += 1;
  }

  printf("Cycles Executed: %d\n", ncycles );
}


int main( int argc, char* argv[] )
{
  assert( argc == 2 );
  doSim( atoi( argv[1] ) );
  return 0;
}

