
def asm_force_fail( reg_, value_ ):
  return """

    li    $29, 11111111;
    bne   $29, $0, _fail;

  """.format( **locals() )


def genasm_test_imm_op( inst, src0, imm, result ):
    return """

      li      $2, {src0};
      {inst}  $4, $2, {imm};
      li     $29, 11111111;
      bne     $4, {result}, _fail

    """.format( **locals() )

def genasm_test_rr_op( inst, src0, src1, result ):
    return """

    li      $2, {src0};
    li      $3, {src1};
    {inst}  $4, $2, $3;
    li     $29, 11111111;
    bne     $4, {result}, _fail

    """.format( **locals() )
