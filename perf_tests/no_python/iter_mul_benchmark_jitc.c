#include <stdio.h>  // printf()
#include <stdlib.h> // atoi()
#include <assert.h> // assert()
#include "../../../parc-csrc-mtllib/examples/test_vectors.h"

extern "C" void cycle(
 unsigned int   _top_clk,
 unsigned int   _top_reset,
 unsigned int   _top_in__msga,
 unsigned int   _top_in__msgb,
 unsigned int   _top_in__val,
 unsigned int   _top_out_rdy,
 unsigned int * _top_in__rdy,
 unsigned int * _top_out_msga,
 unsigned int * _top_out_msgb,
 unsigned int * _top_out_val
);

unsigned int clk;
unsigned int reset;
unsigned int in__msga;
unsigned int in__msgb;
unsigned int in__val;
unsigned int out_rdy;
unsigned int in__rdy;
unsigned int out_msga;
unsigned int out_msgb;
unsigned int out_val;

void doSim( int nmults ) {

  clk       = 0;
  reset     = 1;
  in__msga  = 0;
  in__msgb  = 0;
  in__val   = 0;
  out_rdy   = 0;
  in__rdy  = 0;
  out_msga = 0;
  out_msgb = 0;
  out_val  = 0;

  cycle(
    clk,
    reset,
    in__msga,
    in__msgb,
    in__val,
    out_rdy,
   &in__rdy,
   &out_msga,
   &out_msgb,
   &out_val
  );
  cycle(
    clk,
    reset,
    in__msga,
    in__msgb,
    in__val,
    out_rdy,
   &in__rdy,
   &out_msga,
   &out_msgb,
   &out_val
  );

  in__val = 1;
  out_rdy = 1;

  int i       = 0;
  int idx     = 0;
  int ncycles = 1;

  while ( (i < nmults) || (out_val == 0) ) {

    if ( in__rdy == 1 ) {
      //printf(" >>> %x (%d)  == %x (%d)\n", 
      //                                 test_vectors[idx][0],
      //                                 test_vectors[idx][0],
      //                                 test_vectors[idx][1],
      //                                 test_vectors[idx][1]);
      in__msga = test_vectors[idx][0];
      in__msgb = test_vectors[idx][1];
    }

    cycle(
      clk,
      reset,
      in__msga,
      in__msgb,
      in__val,
      out_rdy,
     &in__rdy,
     &out_msga,
     &out_msgb,
     &out_val
    );

    if ( out_val == 1 ) {
      int result = out_msga;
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

