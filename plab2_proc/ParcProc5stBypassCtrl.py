#=========================================================================
# Lab 2 - ParcProc5stBypassCtrl
#=========================================================================
# parc processor 5 stage bypassing pipeline control unit

from   pymtl import *
import pmlib

import ParcISA as isa

from   ParcProc5stBypassDecodeCtrl import ParcProc5stBypassDecodeCtrl

#-------------------------------------------------------------------------
# Constants
#-------------------------------------------------------------------------

# Control Signal Bus Width

CS_WIDTH = 46

# Control Signal Bus Definition

RS_EN        = slice(  0, 1  )
RS_RADDR     = slice(  1, 6  )
RT_EN        = slice(  6, 7  )
RT_RADDR     = slice(  7, 12 )
RF_WEN       = slice( 12, 13 )
RF_WADDR     = slice( 13, 18 )
OP0_MUX_SEL  = slice( 18, 20 )
OP1_MUX_SEL  = slice( 20, 22 )
ALU_FN       = slice( 22, 26 )
MD_EN        = slice( 26, 27 )
MD_FN        = slice( 27, 30 )
EX_MUX_SEL   = slice( 30, 31 )
MEM_REQ_EN   = slice( 31, 32 )
MEM_REQ_TYPE = slice( 33, 34 )
MEM_REQ_LEN  = slice( 34, 36 )
MEM_RESP_SEL = slice( 36, 39 )
WB_MUX_SEL   = slice( 39, 40 )
CPR_WEN      = slice( 40, 41 )
CPR_WADDR    = slice( 41, 46 )

# Control Signal Value Encoding

UNOP        =  0
X           =  0

NVAL        =  0
VAL         =  1

MEM_LW      =  0
MEM_SW      =  1

PC_PC4      =  0
PC_BR       =  1
PC_JAL      =  2
PC_JR       =  3

BYTE        =  1
HWORD       =  2
UBYTE       =  3
UHWORD      =  4
WORD        =  0

RD0_BYP_RF  =  0
RD0_BYP_X   =  1
RD0_BYP_M   =  2
RD0_BYP_W   =  3

RD1_BYP_RF  =  0
RD1_BYP_X   =  1
RD1_BYP_M   =  2
RD1_BYP_W   =  3

#-------------------------------------------------------------------------
# ParcProc5stBypassCtrl
#-------------------------------------------------------------------------

class ParcProc5stBypassCtrl( Model ):

  #-----------------------------------------------------------------------
  # Constructor
  #-----------------------------------------------------------------------

  def __init__( self ):

    #---------------------------------------------------------------------
    # Interface Ports
    #---------------------------------------------------------------------

    # TestProcManager go signal

    self.go                   = InPort  ( 1  )

    self.imemreq_val          = OutPort ( 1  )
    self.imemreq_rdy          = InPort  ( 1  )
    self.dmemreq_val          = OutPort ( 1  )
    self.dmemreq_rdy          = InPort  ( 1  )
    self.dmemresp_val         = InPort  ( 1  )
    self.dmemresp_rdy         = OutPort ( 1  )
    self.num_insts            = OutPort ( 32 )

    #---------------------------------------------------------------------
    # Control Signals (ctrl -> dpath)
    #---------------------------------------------------------------------

    self.pc_mux_sel_P         = OutPort ( 2 )
    self.pc_reg_wen_P         = OutPort ( 1 )
    self.pc_bypass_mux_sel_P  = OutPort ( 1 )

    self.pipe_en_F            = OutPort ( 1 )
    self.drop_resp_F          = OutPort ( 1 )
    self.imemresp_rdy_F       = OutPort ( 1 )

    self.pipe_en_D            = OutPort ( 1 )
    self.op0_mux_sel_D        = OutPort ( 2 )
    self.op0_byp_mux_sel_D    = OutPort ( 2 )
    self.op1_mux_sel_D        = OutPort ( 2 )
    self.op1_byp_mux_sel_D    = OutPort ( 2 )
    self.muldiv_fn_D          = OutPort ( 3 )
    self.muldivreq_val_D      = OutPort ( 1 )

    self.pipe_en_X            = OutPort ( 1 )
    self.alu_fn_X             = OutPort ( 4 )
    self.execute_mux_sel_X    = OutPort ( 1 )
    self.muldivresp_rdy_X     = OutPort ( 1 )
    self.dmemreq_type_X       = OutPort ( 1 )
    self.dmemreq_len_X        = OutPort ( 2 )

    self.pipe_en_M            = OutPort ( 1 )
    self.wb_mux_sel_M         = OutPort ( 1 )
    self.dmemresp_sel_M       = OutPort ( 3 )

    self.pipe_en_W            = OutPort ( 1 )
    self.cp0_status_wen_W     = OutPort ( 1 )
    self.cp0_stats_wen_W      = OutPort ( 1 )
    self.rf_wen_W             = OutPort ( 1 )
    self.rf_waddr_W           = OutPort ( 5 )

    #---------------------------------------------------------------------
    # Status Signals  (ctrl <- dpath)
    #---------------------------------------------------------------------

    self.imemresp_val_F       = InPort ( 1  )
    self.inst_D               = InPort ( 32 )
    self.muldivreq_rdy_D      = InPort ( 1  )
    self.br_cond_eq_X         = InPort ( 1  )
    self.br_cond_zero_X       = InPort ( 1  )
    self.br_cond_neg_X        = InPort ( 1  )
    self.muldivresp_val_X     = InPort ( 1  )
    self.stats_en             = InPort ( 1  )

    #---------------------------------------------------------------------
    # P Stage
    #---------------------------------------------------------------------

    # branch/jump resolutions

    self.branch_X_taken    = Wire( 1 )
    self.jmp_D_taken       = Wire( 1 )
    self.jmp_reg_D_taken   = Wire( 1 )

    # pc_reg_full_P bit

    self.pc_reg_full_P     = Wire( 1 )

    self.imemreq_enq_val_P = Wire( 1 )
    self.imemreq_enq_rdy_P = Wire( 1 )

    self.go_bit            = Wire( 1 )
    self.valid_next_F      = Wire( 1 )

    #---------------------------------------------------------------------
    # F stage
    #---------------------------------------------------------------------

    # pipe_ctrl_F

    self.pipe_ctrl_F = pmlib.PipeCtrl()

    connect( self.pipe_ctrl_F.pvalid,     self.valid_next_F )
    connect( self.pipe_ctrl_F.pipereg_en, self.pipe_en_F    )
    connect( self.pipe_ctrl_F.psquash,    self.drop_resp_F  )

    #---------------------------------------------------------------------
    # D stage
    #---------------------------------------------------------------------

    # pipe_ctrl_D

    self.pipe_ctrl_D = pmlib.PipeCtrl()

    connect( self.pipe_ctrl_D.pvalid,     self.pipe_ctrl_F.nvalid  )
    connect( self.pipe_ctrl_D.pstall,     self.pipe_ctrl_F.nstall  )
    connect( self.pipe_ctrl_D.psquash,    self.pipe_ctrl_F.nsquash )
    connect( self.pipe_ctrl_D.pipereg_en, self.pipe_en_D           )

    self.pipe_decode_ctrl_D = ParcProc5stBypassDecodeCtrl()

    self.decode_inst_mux = pmlib.muxes.Mux2( 32 )

    connect( self.decode_inst_mux.in_[NVAL], UNOP                         )
    connect( self.decode_inst_mux.in_[VAL],  self.inst_D                  )
    connect( self.decode_inst_mux.sel,       self.pipe_ctrl_D.pipereg_val )

    connect( self.pipe_decode_ctrl_D.inst_bits, self.decode_inst_mux.out )


    #---------------------------------------------------------------------
    # X stage
    #---------------------------------------------------------------------

    # pipe_ctrl_X

    self.pipe_ctrl_X = pmlib.PipeCtrl()

    connect( self.pipe_ctrl_X.pvalid,     self.pipe_ctrl_D.nvalid  )
    connect( self.pipe_ctrl_X.pstall,     self.pipe_ctrl_D.nstall  )
    connect( self.pipe_ctrl_X.psquash,    self.pipe_ctrl_D.nsquash )
    connect( self.pipe_ctrl_X.pipereg_en, self.pipe_en_X           )

    self.pipe_cs_X = Wire( CS_WIDTH )
    self.inst_X    = Wire( 8 )

    #---------------------------------------------------------------------
    # M stage
    #---------------------------------------------------------------------

    # pipe_ctrl_M

    self.pipe_ctrl_M = pmlib.PipeCtrl()

    connect( self.pipe_ctrl_M.pvalid,     self.pipe_ctrl_X.nvalid  )
    connect( self.pipe_ctrl_M.pstall,     self.pipe_ctrl_X.nstall  )
    connect( self.pipe_ctrl_M.psquash,    self.pipe_ctrl_X.nsquash )
    connect( self.pipe_ctrl_M.pipereg_en, self.pipe_en_M           )

    self.pipe_cs_M = Wire( CS_WIDTH )
    self.inst_M    = Wire( 8 )

    #---------------------------------------------------------------------
    # W stage
    #---------------------------------------------------------------------

    # pipe_ctrl_W

    self.pipe_ctrl_W = pmlib.PipeCtrl()

    connect( self.pipe_ctrl_W.pvalid,     self.pipe_ctrl_M.nvalid  )
    connect( self.pipe_ctrl_W.pstall,     self.pipe_ctrl_M.nstall  )
    connect( self.pipe_ctrl_W.psquash,    self.pipe_ctrl_M.nsquash )
    connect( self.pipe_ctrl_W.pipereg_en, self.pipe_en_W           )

    self.pipe_cs_W = Wire( CS_WIDTH )
    self.inst_W    = Wire( 8 )

  #-----------------------------------------------------------------------
  # Pipeline Start
  #-----------------------------------------------------------------------
  # go_bit register at the start of P stage and pc_reg_full_P bit
  # calculations

  @posedge_clk
  def seq_P( self ):

    # go_bit or pipeline valid bit in P stage

    if   self.reset.value:
      self.go_bit.next = 0
    elif self.go.value:
      self.go_bit.next = self.go.value
    else:
      self.go_bit.next = self.go_bit.value

    # pc_reg_full_P calculations

    do_deq    = self.imemreq_rdy.value and self.imemreq_val.value
    do_enq    = self.imemreq_enq_rdy_P.value and self.imemreq_enq_val_P.value
    do_bypass = ~self.pc_reg_full_P.value and do_deq and do_enq

    if   self.reset.value:
      self.pc_reg_full_P.next = 1
    elif do_deq:
      self.pc_reg_full_P.next = 0
    elif do_enq and not do_bypass:
      self.pc_reg_full_P.next = 1
    else:
      self.pc_reg_full_P.next = self.pc_reg_full_P.value

  #-----------------------------------------------------------------------
  # P Stage
  #-----------------------------------------------------------------------

  @combinational
  def comb_P( self ):

    # pc_mux_sel logic

    if   self.branch_X_taken.value:
      self.pc_mux_sel_P.value = PC_BR
    elif self.jmp_D_taken.value:
      self.pc_mux_sel_P.value = PC_JAL
    elif self.jmp_reg_D_taken.value:
      self.pc_mux_sel_P.value = PC_JR
    else:
      self.pc_mux_sel_P.value = PC_PC4

    # imemreq_enq_val

    self.imemreq_enq_val_P.value = ( self.go_bit.value
                  and (   self.pipe_ctrl_F.psquash.value
                  or  (    not self.pipe_ctrl_F.psquash.value
                       and not self.pipe_ctrl_F.pstall.value ) ) )

    # pc_bypass_mux_sel

    self.pc_bypass_mux_sel_P.value = ( self.go_bit.value and
                                       not self.pc_reg_full_P.value )

    # pc_reg_wen_P

    self.pc_reg_wen_P.value = ( self.go_bit.value and
                                ( not self.pc_reg_full_P.value and
                                  self.imemreq_enq_val_P.value ) )

    # imemreq_enq_rdy_P

    self.imemreq_enq_rdy_P.value = not self.pc_reg_full_P.value

    # imemreq_val

    self.imemreq_val.value =  ( self.go_bit.value and
                                ( self.pc_reg_full_P.value or
                                ( not self.pc_reg_full_P.value and
                                  self.imemreq_enq_val_P.value ) ) )

    # next valid bit for F stage

    self.valid_next_F.value = ( self.imemreq_val.value and
                                self.imemreq_rdy.value )

  #-----------------------------------------------------------------------
  # F <- P
  #-----------------------------------------------------------------------

  # pass no control signals

  #-----------------------------------------------------------------------
  # F Stage
  #-----------------------------------------------------------------------

  @combinational
  def comb_F( self ):

    # osquash signal

    self.pipe_ctrl_F.osquash.value = 0

    # ostall signal

    self.pipe_ctrl_F.ostall.value = ( not self.imemresp_val_F.value and
                                      self.pipe_ctrl_F.pipereg_val.value )

    # imemresp_rdy calculations

    if self.pipe_ctrl_F.pipereg_val.value and not self.pipe_ctrl_F.nstall.value:
      self.imemresp_rdy_F.value = 1
    else:
      self.imemresp_rdy_F.value = 0

  #-----------------------------------------------------------------------
  # D <- F
  #-----------------------------------------------------------------------

  @posedge_clk
  def seq_D( self ):

    if self.reset.value:
      self.num_insts.next   = 0
    else:
      if self.pipe_ctrl_D.pipe_go.value and self.stats_en.value:
        self.num_insts.next = self.num_insts.value + 1

  #-----------------------------------------------------------------------
  # D Stage
  #-----------------------------------------------------------------------

  @combinational
  def comb_D( self ):

    # idempotent control signals

    self.op0_mux_sel_D.value = self.pipe_decode_ctrl_D.cs[ OP0_MUX_SEL ].value
    self.op1_mux_sel_D.value = self.pipe_decode_ctrl_D.cs[ OP1_MUX_SEL ].value
    self.muldiv_fn_D.value   = self.pipe_decode_ctrl_D.cs[ MD_FN ].value

    # osquash signal

    self.jmp_reg_D_taken.value = \
    (
      self.pipe_ctrl_D.pipereg_val.value and
      (    ( self.pipe_decode_ctrl_D.inst.value == isa.JALR )
        or ( self.pipe_decode_ctrl_D.inst.value == isa.JR   )
      )
    )

    self.jmp_D_taken.value = \
    (
      self.pipe_ctrl_D.pipereg_val.value and
      (    ( self.pipe_decode_ctrl_D.inst.value == isa.JAL )
        or ( self.pipe_decode_ctrl_D.inst.value == isa.J   )
      )
    )

    self.pipe_ctrl_D.osquash.value = ( ( self.jmp_D_taken.value or
                                         self.jmp_reg_D_taken.value )
                                     and not self.pipe_ctrl_D.pstall.value )

    # bypass rs/op0

    rs_bypass_X = (     self.pipe_ctrl_D.pipereg_val.value
                    and self.pipe_decode_ctrl_D.cs[ RS_EN ].value
                    and self.pipe_ctrl_X.pipereg_val.value
                    and self.pipe_cs_X[ RF_WEN ].value
                    and ( self.pipe_decode_ctrl_D.cs[ RS_RADDR ].value
                          == self.pipe_cs_X[ RF_WADDR ].value)
                    and self.pipe_cs_X[ RF_WADDR ].value != 0 )

    rs_bypass_M = (     self.pipe_ctrl_D.pipereg_val.value
                    and self.pipe_decode_ctrl_D.cs[ RS_EN ].value
                    and self.pipe_ctrl_M.pipereg_val.value
                    and self.pipe_cs_M[ RF_WEN ].value
                    and ( self.pipe_decode_ctrl_D.cs[ RS_RADDR ].value
                          == self.pipe_cs_M[ RF_WADDR ].value)
                    and self.pipe_cs_M[ RF_WADDR ].value != 0 )

    rs_bypass_W = (     self.pipe_ctrl_D.pipereg_val.value
                    and self.pipe_decode_ctrl_D.cs[ RS_EN ].value
                    and self.pipe_ctrl_W.pipereg_val.value
                    and self.pipe_cs_W[ RF_WEN ].value
                    and ( self.pipe_decode_ctrl_D.cs[ RS_RADDR ].value
                          == self.pipe_cs_W[ RF_WADDR ].value)
                    and self.pipe_cs_W[ RF_WADDR ].value != 0 )

    if   rs_bypass_X: self.op0_byp_mux_sel_D.value = RD0_BYP_X
    elif rs_bypass_M: self.op0_byp_mux_sel_D.value = RD0_BYP_M
    elif rs_bypass_W: self.op0_byp_mux_sel_D.value = RD0_BYP_W
    else:             self.op0_byp_mux_sel_D.value = RD0_BYP_RF
#    print "bypass signal from X stage is" , rs_bypass_X
#    print "bypass signal from M stage is" , rs_bypass_M
#    print "bypass final choice is" , self.op0_byp_mux_sel_D.value

    # bypass rt/op1

    rt_bypass_X = (     self.pipe_ctrl_D.pipereg_val.value
                    and self.pipe_decode_ctrl_D.cs[ RT_EN ].value
                    and self.pipe_ctrl_X.pipereg_val.value
                    and self.pipe_cs_X[ RF_WEN ].value
                    and ( self.pipe_decode_ctrl_D.cs[ RT_RADDR ].value
                          == self.pipe_cs_X[ RF_WADDR ].value)
                    and self.pipe_cs_X[ RF_WADDR ].value != 0 )

    rt_bypass_M = (     self.pipe_ctrl_D.pipereg_val.value
                    and self.pipe_decode_ctrl_D.cs[ RT_EN ].value
                    and self.pipe_ctrl_M.pipereg_val.value
                    and self.pipe_cs_M[ RF_WEN ].value
                    and ( self.pipe_decode_ctrl_D.cs[ RT_RADDR ].value
                          == self.pipe_cs_M[ RF_WADDR ].value)
                    and self.pipe_cs_M[ RF_WADDR ].value != 0 )

    rt_bypass_W = (     self.pipe_ctrl_D.pipereg_val.value
                    and self.pipe_decode_ctrl_D.cs[ RT_EN ].value
                    and self.pipe_ctrl_W.pipereg_val.value
                    and self.pipe_cs_W[ RF_WEN ].value
                    and ( self.pipe_decode_ctrl_D.cs[ RT_RADDR ].value
                          == self.pipe_cs_W[ RF_WADDR ].value)
                    and self.pipe_cs_W[ RF_WADDR ].value != 0 )

    if   rt_bypass_X: self.op1_byp_mux_sel_D.value = RD1_BYP_X
    elif rt_bypass_M: self.op1_byp_mux_sel_D.value = RD1_BYP_M
    elif rt_bypass_W: self.op1_byp_mux_sel_D.value = RD1_BYP_W
    else:             self.op1_byp_mux_sel_D.value = RD1_BYP_RF

    # ostall

    is_inst_X_Load = ( self.inst_X.value == isa.LB
                    or self.inst_X.value == isa.LBU
                    or self.inst_X.value == isa.LH
                    or self.inst_X.value == isa.LHU
                    or self.inst_X.value == isa.LW )

    data_hazard_stall_X =  \
      ( self.pipe_ctrl_D.pipereg_val.value and
        ( (     self.pipe_decode_ctrl_D.cs[ RS_EN ].value
            and self.pipe_ctrl_X.pipereg_val.value
            and self.pipe_cs_X[ RF_WEN ].value
            and ( self.pipe_decode_ctrl_D.cs[ RS_RADDR ].value
                  ==  self.pipe_cs_X[ RF_WADDR ].value )
            and self.pipe_cs_X[ RF_WADDR ].value != 0
            and is_inst_X_Load )
        or
          (     self.pipe_decode_ctrl_D.cs[ RT_EN ].value
            and self.pipe_ctrl_X.pipereg_val.value
            and self.pipe_cs_X[ RF_WEN ].value
            and ( self.pipe_decode_ctrl_D.cs[ RT_RADDR ].value
                  ==  self.pipe_cs_X[ RF_WADDR ].value )
            and self.pipe_cs_X[ RF_WADDR ].value != 0
            and is_inst_X_Load )

        )
      )

#    data_hazard_stall_M =  \
#      ( self.pipe_ctrl_D.pipereg_val.value and
#        ( (     self.pipe_decode_ctrl_D.cs[ RS_EN ].value
#            and self.pipe_ctrl_M.pipereg_val.value
#            and self.pipe_cs_M[ RF_WEN ].value
#            and ( self.pipe_decode_ctrl_D.cs[ RS_RADDR ].value
#                  ==  self.pipe_cs_M[ RF_WADDR ].value )
#            and self.pipe_cs_M[ RF_WADDR ].value != 0 )
#        or
#          (     self.pipe_decode_ctrl_D.cs[ RT_EN ].value
#            and self.pipe_ctrl_M.pipereg_val.value
#            and self.pipe_cs_M[ RF_WEN ].value
#            and ( self.pipe_decode_ctrl_D.cs[ RT_RADDR ].value
#                  ==  self.pipe_cs_M[ RF_WADDR ].value )
#            and self.pipe_cs_M[ RF_WADDR ].value != 0 )
#
#        )
#      )
#
#    data_hazard_stall_W =  \
#      ( self.pipe_ctrl_D.pipereg_val.value and
#        ( (     self.pipe_decode_ctrl_D.cs[ RS_EN ].value
#            and self.pipe_ctrl_W.pipereg_val.value
#            and self.pipe_cs_W[ RF_WEN ].value
#            and ( self.pipe_decode_ctrl_D.cs[ RS_RADDR ].value
#                  ==  self.pipe_cs_W[ RF_WADDR ].value )
#            and ( self.pipe_cs_W[ RF_WADDR ].value != 0 ) )
#        or
#          (     self.pipe_decode_ctrl_D.cs[ RT_EN ].value
#            and self.pipe_ctrl_W.pipereg_val.value
#            and self.pipe_cs_W[ RF_WEN ].value
#            and ( self.pipe_decode_ctrl_D.cs[ RT_RADDR ].value
#                  ==  self.pipe_cs_W[ RF_WADDR ].value )
#            and ( self.pipe_cs_W[ RF_WADDR ].value != 0 ) )
#
#        )
#      )

    data_hazard_stall = \
      (   data_hazard_stall_X
#       or data_hazard_stall_M
#       or data_hazard_stall_W
      )

    struct_hazard_mult_X = \
      (     self.pipe_ctrl_D.pipereg_val.value
        and not self.muldivreq_rdy_D.value
        and self.pipe_decode_ctrl_D.cs[ MD_EN ].value
      )

    # aggregate stall signal

    self.pipe_ctrl_D.ostall.value = \
    ( data_hazard_stall or struct_hazard_mult_X )

    # muldivreq_val_D calculations

    if (    self.pipe_ctrl_D.pipereg_val.value
        and not self.pipe_ctrl_D.nstall.value
        and not data_hazard_stall
        and self.pipe_decode_ctrl_D.cs[ MD_EN ].value ):
      self.muldivreq_val_D.value = 1
    else:
      self.muldivreq_val_D.value = 0

    # no architectural state modifications

  #-----------------------------------------------------------------------
  # X <- D
  #-----------------------------------------------------------------------
  # control signal register at the start of X stage

  @posedge_clk
  def seq_DX( self ):

    if self.pipe_ctrl_X.pipereg_en.value:
      self.pipe_cs_X.next = self.pipe_decode_ctrl_D.cs.value
      self.inst_X.next    = self.pipe_decode_ctrl_D.inst.value
    else:
      self.pipe_cs_X.next = self.pipe_cs_X.value
      self.inst_X.next    = self.inst_X.value

  #-----------------------------------------------------------------------
  # X Stage
  #-----------------------------------------------------------------------

  @combinational
  def comb_X( self ):

    # idempotent control signals

    self.alu_fn_X.value          = self.pipe_cs_X[ ALU_FN ].value
    self.execute_mux_sel_X.value = self.pipe_cs_X[ EX_MUX_SEL ].value
    self.dmemreq_type_X.value    = self.pipe_cs_X[ MEM_REQ_TYPE ].value
    self.dmemreq_len_X.value     = self.pipe_cs_X[ MEM_REQ_LEN  ].value

    # osquash signal

    bne_taken = \
    (
      (
            self.pipe_ctrl_X.pipereg_val.value
        and ( self.inst_X.value == isa.BNE )
        and not self.br_cond_eq_X.value
      )
    )

    beq_taken = \
    (
      (
            self.pipe_ctrl_X.pipereg_val.value
        and ( self.inst_X.value == isa.BEQ )
        and self.br_cond_eq_X.value
      )
    )

    blez_taken = \
    (
      (
            self.pipe_ctrl_X.pipereg_val.value
        and ( self.inst_X.value == isa.BLEZ )
        and ( self.br_cond_zero_X.value or self.br_cond_neg_X.value )
      )
    )

    bgtz_taken = \
    (
      (
            self.pipe_ctrl_X.pipereg_val.value
        and ( self.inst_X.value == isa.BGTZ )
        and not ( self.br_cond_zero_X.value or self.br_cond_neg_X.value )
      )
    )

    bltz_taken = \
    (
      (
            self.pipe_ctrl_X.pipereg_val.value
        and ( self.inst_X.value == isa.BLTZ )
        and self.br_cond_neg_X.value
      )
    )

    bgez_taken = \
    (
      (
            self.pipe_ctrl_X.pipereg_val.value
        and ( self.inst_X.value == isa.BGEZ )
        and ( self.br_cond_zero_X.value or not self.br_cond_neg_X.value )
      )
    )

    self.branch_X_taken.value = \
    (
          bne_taken
      or  beq_taken
      or  blez_taken
      or  bgtz_taken
      or  bltz_taken
      or  bgez_taken
    )

    self.pipe_ctrl_X.osquash.value = (   self.branch_X_taken.value
                                     and not self.pipe_ctrl_X.pstall.value )

    # ostall signal

    muldiv_busy_stall_X = \
      ( self.pipe_ctrl_X.pipereg_val.value
        and not self.muldivresp_val_X.value
        and self.pipe_cs_X[ MD_EN ].value
      )

    dmemreq_busy_stall_X = \
      ( self.pipe_ctrl_X.pipereg_val.value
        and not self.dmemreq_rdy.value
        and self.pipe_cs_X[ MEM_REQ_EN].value
      )

    self.pipe_ctrl_X.ostall.value  \
    = ( dmemreq_busy_stall_X or muldiv_busy_stall_X )

    # muldivresp_rdy calculations

    if (    self.pipe_ctrl_X.pipereg_val.value
        and not self.pipe_ctrl_X.nstall.value
        and self.pipe_cs_X[ MD_EN ].value ):
      self.muldivresp_rdy_X.value = 1
    else:
      self.muldivresp_rdy_X.value = 0

    # dmemreq_val calculations

    if (    self.pipe_ctrl_X.pipereg_val.value
        and not self.pipe_ctrl_X.nstall.value
        and self.pipe_cs_X[ MEM_REQ_EN ].value ):
      self.dmemreq_val.value = 1
    else:
      self.dmemreq_val.value = 0

  #-----------------------------------------------------------------------
  # M <- X
  #-----------------------------------------------------------------------
  # control signal register at the start of M stage

  @posedge_clk
  def seq_XM( self ):

    if self.pipe_ctrl_M.pipereg_en.value:
      self.pipe_cs_M.next = self.pipe_cs_X.value
      self.inst_M.next    = self.inst_X.value
    else:
      self.pipe_cs_M.next = self.pipe_cs_M.value
      self.inst_M.next    = self.inst_M.value

  #-----------------------------------------------------------------------
  # M Stage
  #-----------------------------------------------------------------------

  @combinational
  def comb_M( self ):

    # idempotent control signals

    self.wb_mux_sel_M.value   = self.pipe_cs_M[ WB_MUX_SEL ].value
    self.dmemresp_sel_M.value = self.pipe_cs_M[ MEM_RESP_SEL ].value

    # osquash signal

    self.pipe_ctrl_M.osquash.value = 0

    # ostall signal

    self.pipe_ctrl_M.ostall.value  = (  self.pipe_ctrl_M.pipereg_val.value
                                and not self.dmemresp_val.value
                                and self.pipe_cs_M[ MEM_REQ_EN].value  )

    # dmemresp_rdy calculations

    if (    self.pipe_ctrl_M.pipereg_val.value
        and not self.pipe_ctrl_M.nstall.value
        and self.pipe_cs_M[ MEM_REQ_EN].value ):
      self.dmemresp_rdy.value = 1
    else:
      self.dmemresp_rdy.value = 0

  #-----------------------------------------------------------------------
  # W <- M
  #-----------------------------------------------------------------------
  # control signal register at the start of W stage

  @posedge_clk
  def seq_MW( self ):

    if self.pipe_ctrl_W.pipereg_en.value:
      self.pipe_cs_W.next = self.pipe_cs_M.value
      self.inst_W.next    = self.inst_M.value
    else:
      self.pipe_cs_W.next = self.pipe_cs_W.value
      self.inst_W.next    = self.inst_W.value

  #-----------------------------------------------------------------------
  # W Stage
  #-----------------------------------------------------------------------

  @combinational
  def comb_W( self ):

    # idempotent control signals

    self.rf_waddr_W.value = self.pipe_cs_W[ RF_WADDR ].value

    # osquash signal

    self.pipe_ctrl_W.osquash.value = 0

    # ostall signal

    self.pipe_ctrl_W.ostall.value  = 0

    # architectural state modifications

    if self.pipe_ctrl_W.pipe_go.value:

      self.cp0_status_wen_W.value = \
      (
             self.pipe_cs_W[ CPR_WEN ].value
        and  self.pipe_cs_W[ CPR_WADDR].value == 1
      )

      self.cp0_stats_wen_W.value = \
      (
             self.pipe_cs_W[ CPR_WEN ].value
        and  self.pipe_cs_W[ CPR_WADDR].value == 10
      )

      self.rf_wen_W.value = self.pipe_cs_W[ RF_WEN ].value

    else:
      self.cp0_status_wen_W.value = 0
      self.cp0_stats_wen_W.value  = 0
      self.rf_wen_W.value = 0
