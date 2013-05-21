//========================================================================
// Simulator for Variable-Latency Iterative Multiplier Unit
//========================================================================
//
`define VC_TEST_EQ( name, tval, cval )                                  \
  casez ( tval )                                                        \
    cval :                                                              \
      if ( verbose > 1 )                                                \
         $display(                                                      \
           "     [ passed ] Test ( %s ) succeeded, [ %x == %x ]",       \
           name, tval, cval );                                          \
    default :                                                           \
     $display(                                                          \
       "     [ FAILED ] Test ( %s ) failed, [ %x != %x ]",              \
       name, tval, cval );                                              \
  endcase

//------------------------------------------------------------------------
// Simulator
//------------------------------------------------------------------------

module sim;

  // VCD Dump
  //initial begin
  //  $dumpfile("run.vcd");
  //  $dumpvars;
  //end

  // Generate Clock

  reg clk = 1'b0;

  always #5 clk = ~clk;

  // MulDiv Unit

  reg   [1:0] verbose;
  reg   [2:0] src_msg_fn;
  reg  [31:0] nmults;
  reg  [31:0] src_msg_a;
  reg  [31:0] src_msg_b;
  reg         src_val = 1'b0;
  wire        src_rdy;

  //wire [63:0] sink_msg;
  wire [31:0] sink_msg;
  wire        sink_val;
  wire        sink_rdy = 1'b1; // Always ready to accept result

  wire        muldivreq_go  = src_val  && src_rdy;
  wire        muldivresp_go = sink_val && sink_rdy;

  reg reset = 1'b1;

  imuldiv_IntMulVariable imul
  (
    .clk                (clk),
    .reset              (reset),
    .mulreq_msg_a       (src_msg_a),
    .mulreq_msg_b       (src_msg_b),
    .mulreq_val         (src_val),
    .mulreq_rdy         (src_rdy),
    .mulresp_msg_result (sink_msg),
    .mulresp_val        (sink_val),
    .mulresp_rdy        (sink_rdy)
  );

  //---------------------------------------------------------------------------
  // Test Vectors
  //---------------------------------------------------------------------------

  integer idx;
  reg [31:0] in0[10000:0];
  reg [31:0] in1[10000:0];
  reg [31:0] out[10000:0];

  initial begin
    idx = 0;
    in0[ 0]=32'h67f34f6d; in1[ 0]=32'h24c617a0; out[ 0]=32'h96826f20;
    in0[ 1]=32'hb5d9ed18; in1[ 1]=32'h7eb389c5; out[ 1]=32'h285d4b78;
    in0[ 2]=32'h5786f1db; in1[ 2]=32'h435acae1; out[ 2]=32'hc06f5f7b;
    in0[ 3]=32'h70047e7d; in1[ 3]=32'hff3e1308; out[ 3]=32'hfacd3ae8;
    in0[ 4]=32'h5530cbf5; in1[ 4]=32'hc4984d96; out[ 4]=32'h4568328e;
    in0[ 5]=32'h34147951; in1[ 5]=32'hf65b9385; out[ 5]=32'hc6178a15;
    in0[ 6]=32'h75174485; in1[ 6]=32'h2920e6bc; out[ 6]=32'hc245cfac;
    in0[ 7]=32'h26171439; in1[ 7]=32'h8c871861; out[ 7]=32'h6eb30199;
    in0[ 8]=32'h117cb918; in1[ 8]=32'h2c809d62; out[ 8]=32'hdb429330;
    in0[ 9]=32'h4164f86c; in1[ 9]=32'h7995f109; out[ 9]=32'hfd4667cc;
  end

  //---------------------------------------------------------------------------
  // Initial Block
  //---------------------------------------------------------------------------

  initial begin

    // Reset signal

    #10 reset = 1'b0;

    // Parse Arguments

    if ( !$value$plusargs( "nmults=%d", nmults ) ) begin
      $display( "No nmults specified!  Example: ./simv +nmults=10" ); $finish;
    end

    if ( !$value$plusargs( "verbose=%d", verbose ) ) begin
      verbose = 0;
    end

    // Set request valid high

    src_val = 1'b1;

    // Always end simulation after a set time to prevent renegade simulations
    // from filling up our drives with a huge VCD file...
    #10000000
    $display( "###  ERROR: Simulation timed out!!!  ###" );
    $finish;

  end

  //---------------------------------------------------------------------------
  // Begin Sim Loop
  //---------------------------------------------------------------------------


  reg        busy = 1'b0;
  reg [31:0] cycle_count = 32'b0;

  always @ ( * ) begin
    src_msg_a <= in0[ idx ];
    src_msg_b <= in1[ idx ];
  end

  //

  always @ ( posedge clk ) begin

    // Computation has started

    if ( muldivreq_go ) begin
      busy <= 1'b1;
    end

    // Result is ready, display output, increment index.

    else if ( muldivresp_go ) begin
      // Weird first one fails, second passes... hmm.
      //$display( "%h, %d", sink_msg, sink_msg );
      //$display( "%h, %d", out[idx], out[idx] );
      //$display( "%h, %d", src_msg_a * src_msg_b, src_msg_a * src_msg_b );
      //`VC_TEST_EQ( "MulVar", sink_msg, out[ idx ])
      //`VC_TEST_EQ( "MulVar", sink_msg, src_msg_a*src_msg_b)
      //$display( "%h * %h = %h", src_msg_a, src_msg_b, sink_msg );
      `VC_TEST_EQ( "MulVar", sink_msg, out[ idx ])
      idx = idx + 1;
    end

    // We've done all the multiplies! Print cycle count and terminate.

    if ( idx == nmults ) begin
      $display( "Cycle Count = %d", cycle_count );
      $finish;
    end

    // Reset val signal after operands have been accepted
    //if ( src_val ) begin
    //  src_val <= 1'b0;
    //end

    // If computation has started, start counting cycles. We need to
    // count starting the clock edge when new operands are flopped in to
    // accurately measure the total clock cycles since the simulation
    // terminates before the final clock cycle can be flopped into the register.

    if ( muldivreq_go || busy ) begin
      cycle_count <= cycle_count + 1;
    end
  end

endmodule

