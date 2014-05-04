#include <stdio.h>  // printf()
#include <stdlib.h> // atoi()
#include <assert.h> // assert()
#include <iostream>
#include <vector>
#include <queue>

typedef struct {
  unsigned int in__IDX000_msg;  // net_00041
  unsigned int in__IDX000_rdy;  // net_00313
  unsigned int in__IDX000_val;  // net_00144
  unsigned int in__IDX001_msg;  // net_00103
  unsigned int in__IDX001_rdy;  // net_00083
  unsigned int in__IDX001_val;  // net_00112
  unsigned int in__IDX002_msg;  // net_00204
  unsigned int in__IDX002_rdy;  // net_00251
  unsigned int in__IDX002_val;  // net_00026
  unsigned int in__IDX003_msg;  // net_00172
  unsigned int in__IDX003_rdy;  // net_00229
  unsigned int in__IDX003_val;  // net_00166
  unsigned int in__IDX004_msg;  // net_00281
  unsigned int in__IDX004_rdy;  // net_00165
  unsigned int in__IDX004_val;  // net_00159
  unsigned int in__IDX005_msg;  // net_00064
  unsigned int in__IDX005_rdy;  // net_00014
  unsigned int in__IDX005_val;  // net_00011
  unsigned int in__IDX006_msg;  // net_00086
  unsigned int in__IDX006_rdy;  // net_00118
  unsigned int in__IDX006_val;  // net_00326
  unsigned int in__IDX007_msg;  // net_00284
  unsigned int in__IDX007_rdy;  // net_00120
  unsigned int in__IDX007_val;  // net_00149
  unsigned int in__IDX008_msg;  // net_00153
  unsigned int in__IDX008_rdy;  // net_00042
  unsigned int in__IDX008_val;  // net_00253
  unsigned int in__IDX009_msg;  // net_00035
  unsigned int in__IDX009_rdy;  // net_00218
  unsigned int in__IDX009_val;  // net_00330
  unsigned int in__IDX010_msg;  // net_00282
  unsigned int in__IDX010_rdy;  // net_00008
  unsigned int in__IDX010_val;  // net_00319
  unsigned int in__IDX011_msg;  // net_00117
  unsigned int in__IDX011_rdy;  // net_00200
  unsigned int in__IDX011_val;  // net_00290
  unsigned int in__IDX012_msg;  // net_00260
  unsigned int in__IDX012_rdy;  // net_00175
  unsigned int in__IDX012_val;  // net_00262
  unsigned int in__IDX013_msg;  // net_00028
  unsigned int in__IDX013_rdy;  // net_00203
  unsigned int in__IDX013_val;  // net_00209
  unsigned int in__IDX014_msg;  // net_00291
  unsigned int in__IDX014_rdy;  // net_00105
  unsigned int in__IDX014_val;  // net_00246
  unsigned int in__IDX015_msg;  // net_00056
  unsigned int in__IDX015_rdy;  // net_00179
  unsigned int in__IDX015_val;  // net_00273
  unsigned int out_IDX000_msg;  // net_00075
  unsigned int out_IDX000_rdy;  // net_00221
  unsigned int out_IDX000_val;  // net_00090
  unsigned int out_IDX001_msg;  // net_00013
  unsigned int out_IDX001_rdy;  // net_00160
  unsigned int out_IDX001_val;  // net_00092
  unsigned int out_IDX002_msg;  // net_00146
  unsigned int out_IDX002_rdy;  // net_00274
  unsigned int out_IDX002_val;  // net_00258
  unsigned int out_IDX003_msg;  // net_00332
  unsigned int out_IDX003_rdy;  // net_00283
  unsigned int out_IDX003_val;  // net_00121
  unsigned int out_IDX004_msg;  // net_00010
  unsigned int out_IDX004_rdy;  // net_00140
  unsigned int out_IDX004_val;  // net_00189
  unsigned int out_IDX005_msg;  // net_00048
  unsigned int out_IDX005_rdy;  // net_00093
  unsigned int out_IDX005_val;  // net_00046
  unsigned int out_IDX006_msg;  // net_00091
  unsigned int out_IDX006_rdy;  // net_00148
  unsigned int out_IDX006_val;  // net_00324
  unsigned int out_IDX007_msg;  // net_00191
  unsigned int out_IDX007_rdy;  // net_00068
  unsigned int out_IDX007_val;  // net_00061
  unsigned int out_IDX008_msg;  // net_00266
  unsigned int out_IDX008_rdy;  // net_00125
  unsigned int out_IDX008_val;  // net_00154
  unsigned int out_IDX009_msg;  // net_00089
  unsigned int out_IDX009_rdy;  // net_00205
  unsigned int out_IDX009_val;  // net_00022
  unsigned int out_IDX010_msg;  // net_00187
  unsigned int out_IDX010_rdy;  // net_00034
  unsigned int out_IDX010_val;  // net_00265
  unsigned int out_IDX011_msg;  // net_00270
  unsigned int out_IDX011_rdy;  // net_00163
  unsigned int out_IDX011_val;  // net_00058
  unsigned int out_IDX012_msg;  // net_00208
  unsigned int out_IDX012_rdy;  // net_00063
  unsigned int out_IDX012_val;  // net_00055
  unsigned int out_IDX013_msg;  // net_00198
  unsigned int out_IDX013_rdy;  // net_00252
  unsigned int out_IDX013_val;  // net_00142
  unsigned int out_IDX014_msg;  // net_00202
  unsigned int out_IDX014_rdy;  // net_00087
  unsigned int out_IDX014_val;  // net_00101
  unsigned int out_IDX015_msg;  // net_00309
  unsigned int out_IDX015_rdy;  // net_00257
  unsigned int out_IDX015_val;  // net_00305
} iface_t;

extern "C" void cycle(
  unsigned int   _top_clk,
  unsigned int   _top_reset,
  iface_t * top
);

iface_t top;

void doSim( int nrouters, int inject_rate, int sim_cycles ) {

  unsigned int clk = 0;
  unsigned int reset = 1;
  top.in__IDX000_msg = 0;
  top.in__IDX000_val = 0;
  top.in__IDX001_msg = 0;
  top.in__IDX001_val = 0;
  top.in__IDX002_msg = 0;
  top.in__IDX002_val = 0;
  top.in__IDX003_msg = 0;
  top.in__IDX003_val = 0;
  top.in__IDX004_msg = 0;
  top.in__IDX004_val = 0;
  top.in__IDX005_msg = 0;
  top.in__IDX005_val = 0;
  top.in__IDX006_msg = 0;
  top.in__IDX006_val = 0;
  top.in__IDX007_msg = 0;
  top.in__IDX007_val = 0;
  top.in__IDX008_msg = 0;
  top.in__IDX008_val = 0;
  top.in__IDX009_msg = 0;
  top.in__IDX009_val = 0;
  top.in__IDX010_msg = 0;
  top.in__IDX010_val = 0;
  top.in__IDX011_msg = 0;
  top.in__IDX011_val = 0;
  top.in__IDX012_msg = 0;
  top.in__IDX012_val = 0;
  top.in__IDX013_msg = 0;
  top.in__IDX013_val = 0;
  top.in__IDX014_msg = 0;
  top.in__IDX014_val = 0;
  top.in__IDX015_msg = 0;
  top.in__IDX015_val = 0;
  top.out_IDX000_rdy = 1;
  top.out_IDX001_rdy = 1;
  top.out_IDX002_rdy = 1;
  top.out_IDX003_rdy = 1;
  top.out_IDX004_rdy = 1;
  top.out_IDX005_rdy = 1;
  top.out_IDX006_rdy = 1;
  top.out_IDX007_rdy = 1;
  top.out_IDX008_rdy = 1;
  top.out_IDX009_rdy = 1;
  top.out_IDX010_rdy = 1;
  top.out_IDX011_rdy = 1;
  top.out_IDX012_rdy = 1;
  top.out_IDX013_rdy = 1;
  top.out_IDX014_rdy = 1;
  top.out_IDX015_rdy = 1;
  top.in__IDX000_rdy = 0;
  top.in__IDX001_rdy = 0;
  top.in__IDX002_rdy = 0;
  top.in__IDX003_rdy = 0;
  top.in__IDX004_rdy = 0;
  top.in__IDX005_rdy = 0;
  top.in__IDX006_rdy = 0;
  top.in__IDX007_rdy = 0;
  top.in__IDX008_rdy = 0;
  top.in__IDX009_rdy = 0;
  top.in__IDX010_rdy = 0;
  top.in__IDX011_rdy = 0;
  top.in__IDX012_rdy = 0;
  top.in__IDX013_rdy = 0;
  top.in__IDX014_rdy = 0;
  top.in__IDX015_rdy = 0;
  top.out_IDX000_msg = 0;
  top.out_IDX000_val = 0;
  top.out_IDX001_msg = 0;
  top.out_IDX001_val = 0;
  top.out_IDX002_msg = 0;
  top.out_IDX002_val = 0;
  top.out_IDX003_msg = 0;
  top.out_IDX003_val = 0;
  top.out_IDX004_msg = 0;
  top.out_IDX004_val = 0;
  top.out_IDX005_msg = 0;
  top.out_IDX005_val = 0;
  top.out_IDX006_msg = 0;
  top.out_IDX006_val = 0;
  top.out_IDX007_msg = 0;
  top.out_IDX007_val = 0;
  top.out_IDX008_msg = 0;
  top.out_IDX008_val = 0;
  top.out_IDX009_msg = 0;
  top.out_IDX009_val = 0;
  top.out_IDX010_msg = 0;
  top.out_IDX010_val = 0;
  top.out_IDX011_msg = 0;
  top.out_IDX011_val = 0;
  top.out_IDX012_msg = 0;
  top.out_IDX012_val = 0;
  top.out_IDX013_msg = 0;
  top.out_IDX013_val = 0;
  top.out_IDX014_msg = 0;
  top.out_IDX014_val = 0;
  top.out_IDX015_msg = 0;
  top.out_IDX015_val = 0;

  // reset the simulator

  for(int j = 0; j<2; j++ ) {
    cycle( clk, reset, &top);
  }
  reset = 0;

  int i       = 0;
  int idx     = 0;
  int ncycles = 0;
  srand(0x4750);

  int packets_gen  = 0;
  int packets_recv = 0;

  // Message generator and source queues
  std::vector< std::queue<int> > src(nrouters, std::queue<int>());
  unsigned int * in_msg[] = {
    &top.in__IDX000_msg,
    &top.in__IDX001_msg,
    &top.in__IDX002_msg,
    &top.in__IDX003_msg,
    &top.in__IDX004_msg,
    &top.in__IDX005_msg,
    &top.in__IDX006_msg,
    &top.in__IDX007_msg,
    &top.in__IDX008_msg,
    &top.in__IDX009_msg,
    &top.in__IDX010_msg,
    &top.in__IDX011_msg,
    &top.in__IDX012_msg,
    &top.in__IDX013_msg,
    &top.in__IDX014_msg,
    &top.in__IDX015_msg
  };
  unsigned int * in_val[] = {
    &top.in__IDX000_val,
    &top.in__IDX001_val,
    &top.in__IDX002_val,
    &top.in__IDX003_val,
    &top.in__IDX004_val,
    &top.in__IDX005_val,
    &top.in__IDX006_val,
    &top.in__IDX007_val,
    &top.in__IDX008_val,
    &top.in__IDX009_val,
    &top.in__IDX010_val,
    &top.in__IDX011_val,
    &top.in__IDX012_val,
    &top.in__IDX013_val,
    &top.in__IDX014_val,
    &top.in__IDX015_val
  };
  unsigned int * out_msg[] = {
    &top.out_IDX000_msg,
    &top.out_IDX001_msg,
    &top.out_IDX002_msg,
    &top.out_IDX003_msg,
    &top.out_IDX004_msg,
    &top.out_IDX005_msg,
    &top.out_IDX006_msg,
    &top.out_IDX007_msg,
    &top.out_IDX008_msg,
    &top.out_IDX009_msg,
    &top.out_IDX010_msg,
    &top.out_IDX011_msg,
    &top.out_IDX012_msg,
    &top.out_IDX013_msg,
    &top.out_IDX014_msg,
    &top.out_IDX015_msg
  };
  unsigned int * out_val[] = {
    &top.out_IDX000_val,
    &top.out_IDX001_val,
    &top.out_IDX002_val,
    &top.out_IDX003_val,
    &top.out_IDX004_val,
    &top.out_IDX005_val,
    &top.out_IDX006_val,
    &top.out_IDX007_val,
    &top.out_IDX008_val,
    &top.out_IDX009_val,
    &top.out_IDX010_val,
    &top.out_IDX011_val,
    &top.out_IDX012_val,
    &top.out_IDX013_val,
    &top.out_IDX014_val,
    &top.out_IDX015_val
  };
  unsigned int * in_rdy[] = {
    &top.in__IDX000_rdy,
    &top.in__IDX001_rdy,
    &top.in__IDX002_rdy,
    &top.in__IDX003_rdy,
    &top.in__IDX004_rdy,
    &top.in__IDX005_rdy,
    &top.in__IDX006_rdy,
    &top.in__IDX007_rdy,
    &top.in__IDX008_rdy,
    &top.in__IDX009_rdy,
    &top.in__IDX010_rdy,
    &top.in__IDX011_rdy,
    &top.in__IDX012_rdy,
    &top.in__IDX013_rdy,
    &top.in__IDX014_rdy,
    &top.in__IDX015_rdy
  };

  // Simulation loop

  while ( ncycles < sim_cycles ) {
    //printf("---%2d\n", ncycles );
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

    cycle( clk, reset, &top);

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

