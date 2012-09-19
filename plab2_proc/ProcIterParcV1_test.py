#=========================================================================
# Iterative ParcV1 Processor Test Suite
#=========================================================================

from pymtl import *
import pmlib
import random
import pmlib.mem_msgs
#from pmlib.mem_msgs import MemReqParams, MemRespParams

from ProcIterParcV1 import ProcIterParcV1
import ParcISA as isa

#-------------------------------------------------------------------------
# Test Processor with TestMemory
#-------------------------------------------------------------------------
class TestProcMem(Model):

  def __init__( self, ModelType, mem_delay ):

    # Instantiate models
    memreq_params  = pmlib.mem_msgs.MemReqParams( 32, 32 )
    memresp_params = pmlib.mem_msgs.MemRespParams( 32 )
    self.mem  = pmlib.TestMemory( memreq_params, memresp_params,
                                  nports=2, max_mem_delay=mem_delay )
    self.proc = ModelType( nbits=32 )

    connect( self.mem.memreq_msg[0],  self.proc.imem_req_msg  )
    connect( self.mem.memreq_val[0],  self.proc.imem_req_val  )
    connect( self.mem.memreq_rdy[0],  self.proc.imem_req_rdy  )
    connect( self.mem.memresp_msg[0], self.proc.imem_resp_msg )
    connect( self.mem.memresp_val[0], self.proc.imem_resp_val )
    connect( self.mem.memresp_rdy[0], self.proc.imem_resp_rdy )

    connect( self.mem.memreq_msg[1],  self.proc.dmem_req_msg  )
    connect( self.mem.memreq_val[1],  self.proc.dmem_req_val  )
    connect( self.mem.memreq_rdy[1],  self.proc.dmem_req_rdy  )
    connect( self.mem.memresp_msg[1], self.proc.dmem_resp_msg )
    connect( self.mem.memresp_val[1], self.proc.dmem_resp_val )
    connect( self.mem.memresp_rdy[1], self.proc.dmem_resp_rdy )

  def line_trace( self ):
    return ( self.proc.state_trace() + "||" +
             self.mem.line_trace() )


#=========================================================================
# ASM Test Macros
#=========================================================================

def load_mem( mem, test_insts, base=0 ):
  for i, inst in enumerate(test_insts):
    inst_bits = Bits( 32, inst )
    start = 4*i + base
    stop  = start + 4
    mem[start:stop] = [inst_bits[0:8].uint,   inst_bits[8:16].uint,
                       inst_bits[16:24].uint, inst_bits[24:32].uint]

#-------------------------------------------------------------------------
# IMM Op Inst
#-------------------------------------------------------------------------
def imm_op_test( sim, inst, src0, imm, result ):
  li  = 0b001001
  lui = 0b001111
  ori = 0b001101
  if src0 <= 0xFFFF:
    insts = [ isa.mk_itype( li,   rt=2,       imm=src0 ),
              isa.mk_itype( inst, rt=4, rs=2, imm=imm  ),
              isa.mk_itype( 0 ), # Hacky! Need to overwrite mem... better way?
            ]
  else:
    insts = [ isa.mk_itype( lui,  rt=2,       imm=((src0 & 0xFFFF0000) >> 16) ),
              isa.mk_itype( ori,  rt=2, rs=2, imm=(src0 & 0x0000FFFF) ),
              isa.mk_itype( inst, rt=4, rs=2, imm=imm ),
            ]
  #print [hex(x.uint) for x in insts]
  load_mem( sim.model.mem.mem.mem, insts )

  #import pprint
  #pprint.pprint( [hex(x) for x in sim.model.mem.mem[0:16]] )

  print
  sim.reset()
  while sim.model.proc.dpath.pc.value < (len( insts ) + 2) * 4:
    sim.print_line_trace()
    sim.cycle()


  #print "REGS", [x.value.uint for x in sim.model.proc.dpath.rf.regs ]
  assert sim.model.proc.dpath.rf.regs[ 4 ].value == result

#-------------------------------------------------------------------------
# RR Op Inst
#-------------------------------------------------------------------------
def rr_op_test( sim, inst_func, src0, src1, result ):
  inst, func = inst_func
  li  = 0b001001
  lui = 0b001111
  ori = 0b001101
  #insts = [ isa.mk_itype( li,   rt=2,             imm=src0  ),
  #          isa.mk_itype( li,   rt=3,             imm=src1  ),
  insts = [ isa.mk_itype( lui,  rt=2,       imm=((src0 & 0xFFFF0000) >> 16) ),
            isa.mk_itype( ori,  rt=2, rs=2, imm=(src0 & 0x0000FFFF) ),
            isa.mk_itype( lui,  rt=3,       imm=((src1 & 0xFFFF0000) >> 16) ),
            isa.mk_itype( ori,  rt=3, rs=3, imm=(src1 & 0x0000FFFF) ),
            isa.mk_rtype( inst, rs=2, rt=3, rd=4, func=func ),
          ]
  print [hex(x.uint) for x in insts]
  load_mem( sim.model.mem.mem.mem, insts )

  #import pprint
  #pprint.pprint( [hex(x) for x in sim.model.mem.mem[0:16]] )

  print
  sim.reset()
  while sim.model.proc.dpath.pc.value < (len( insts ) + 2) * 4:
    sim.print_line_trace()
    sim.cycle()

  #print "REGS", [x.value.uint for x in sim.model.proc.dpath.rf.regs ]
  assert sim.model.proc.dpath.rf.regs[ 4 ].value == result

#-------------------------------------------------------------------------
# LD Op Inst
#-------------------------------------------------------------------------
def ld_op_test( sim, inst, offset, base, result ):
  inst = inst
  li  = 0b001001
  insts = [ isa.mk_itype( li,   rt=2,       imm=base   ),
            isa.mk_itype( inst, rt=4, rs=2, imm=offset ),
          ]
  print [hex(x.uint) for x in insts]
  load_mem( sim.model.mem.mem.mem, insts )

  #import pprint
  #pprint.pprint( [hex(x) for x in sim.model.mem.mem[0:16]] )

  print
  sim.reset()
  while sim.model.proc.dpath.pc.value < (len( insts ) + 2) * 4:
    sim.print_line_trace()
    sim.cycle()

  #print "REGS", [x.value.uint for x in sim.model.proc.dpath.rf.regs ]
  #print sim.model.proc.dpath.rf.regs[ 4 ].value, result
  assert sim.model.proc.dpath.rf.regs[ 4 ].value == result

#-------------------------------------------------------------------------
# ST Op Inst
#-------------------------------------------------------------------------
def st_op_test( sim, inst, wdata, offset, base, result ):
  inst = inst
  li  = 0b001001
  lui = 0b001111
  ori = 0b001101
  insts = [ isa.mk_itype( li,   rt=2,       imm=base   ),
            isa.mk_itype( lui,  rt=3,       imm=((wdata & 0xFFFF0000) >> 16) ),
            isa.mk_itype( ori,  rt=3, rs=3, imm=(wdata & 0x0000FFFF) ),
            isa.mk_itype( inst, rt=3, rs=2, imm=offset ),
          ]
  print [hex(x.uint) for x in insts]
  load_mem( sim.model.mem.mem.mem, insts )

  #import pprint
  #pprint.pprint( [hex(x) for x in sim.model.mem.mem[0:16]] )

  print
  sim.reset()
  while sim.model.proc.dpath.pc.value < (len( insts ) + 2) * 4:
    sim.print_line_trace()
    sim.cycle()

  #print "REGS", [x.value.uint for x in sim.model.proc.dpath.rf.regs ]
  #print sim.model.proc.dpath.rf.regs[ 4 ].value, result
  data = Bits( 32 )
  start = base + offset
  print hex(start)
  print [hex(x) for x in sim.model.mem.mem.mem[start:start+4]]
  (data[0:8], data[8:16], data[16:24], data[24:32]) = \
    sim.model.mem.mem.mem[start:start+4]
  assert data == result

#-------------------------------------------------------------------------
# Br Inst
#-------------------------------------------------------------------------
def br_test( sim, inst, src0, src1, taken ):
  inst = inst
  li    = 0b001001
  addiu = 0b001001
  bne   = 0b000101
  insts = [ isa.mk_itype( li,   rt=2,       imm=src0   ),  #  0
            isa.mk_itype( li,   rt=3,       imm=src1   ),  #  4
            isa.mk_itype( li,   rt=4,       imm=0      ),  #  8
            isa.mk_itype( inst, rt=3, rs=2, imm=3      ),  # 12
            isa.mk_itype( addiu,rt=4, rs=4, imm=0x1    ),  # 16
            isa.mk_itype( addiu,rt=4, rs=4, imm=0x1    ),  # 20
            isa.mk_itype( bne,  rt=4, rs=0, imm=1      ),  # 24
            isa.mk_itype( inst, rt=3, rs=2, imm=-3     ),  # 28
          ]
  print [hex(x.uint) for x in insts]
  load_mem( sim.model.mem.mem.mem, insts )

  #import pprint
  #pprint.pprint( [hex(x) for x in sim.model.mem.mem[0:16]] )

  print
  sim.reset()
  while sim.model.proc.dpath.pc.value < (len( insts ) + 4) * 4:
    sim.print_line_trace()
    sim.cycle()

  #print "REGS", [x.value.uint for x in sim.model.proc.dpath.rf.regs ]
  if taken:
    assert sim.model.proc.dpath.rf.regs[ 4 ].value == 1
  else:
    assert sim.model.proc.dpath.rf.regs[ 4 ].value == 2

#=========================================================================
# Assembly Tests
#=========================================================================

def setup_sim( dump_vcd, vcd_file_name, ModelType, mem_delay ):

  # Instantiate and elaborate the model

  model = TestProcMem( ModelType, mem_delay )
  model.elaborate()

  # Create a simulator using the simulation tool

  sim = SimulationTool( model )
  if dump_vcd:
    sim.dump_vcd( vcd_file_name )

  return sim

#-------------------------------------------------------------------------
# addiu
#-------------------------------------------------------------------------
def run_addiu( sim ):
  addiu = 0b001001

  imm_op_test( sim, addiu, 0x00000000, 0x0000, 0x00000000 )
  imm_op_test( sim, addiu, 0x00000001, 0x0001, 0x00000002 )
  imm_op_test( sim, addiu, 0x00000003, 0x0007, 0x0000000a )

  imm_op_test( sim, addiu, 0x00000000, 0x8000, 0xffff8000 )
  imm_op_test( sim, addiu, 0x80000000, 0x0000, 0x80000000 )
  imm_op_test( sim, addiu, 0x80000000, 0x8000, 0x7fff8000 )

  imm_op_test( sim, addiu, 0x00000000, 0x7fff, 0x00007fff )
  imm_op_test( sim, addiu, 0x7fffffff, 0x0000, 0x7fffffff )
  imm_op_test( sim, addiu, 0x7fffffff, 0x7fff, 0x80007ffe )

  imm_op_test( sim, addiu, 0x80000000, 0x7fff, 0x80007fff )
  imm_op_test( sim, addiu, 0x7fffffff, 0x8000, 0x7fff7fff )

  imm_op_test( sim, addiu, 0x00000000, 0xffff, 0xffffffff )
  imm_op_test( sim, addiu, 0xffffffff, 0x0001, 0x00000000 )
  imm_op_test( sim, addiu, 0xffffffff, 0xffff, 0xfffffffe )

def test_addiu( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_addiu.vcd', ProcIterParcV1, 0 )
  run_addiu( sim )

def test_addiu_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_addiu_d.vcd', ProcIterParcV1, 2 )
  run_addiu( sim )

#-------------------------------------------------------------------------
# ori
#-------------------------------------------------------------------------
def run_ori( sim ):
  ori = 0b001101

  imm_op_test( sim, ori,   0xff00ff00, 0x0f0f, 0xff00ff0f )
  imm_op_test( sim, ori,   0x0ff00ff0, 0xf0f0, 0x0ff0fff0 )
  imm_op_test( sim, ori,   0x00ff00ff, 0x0f0f, 0x00ff0fff )
  imm_op_test( sim, ori,   0xf00ff00f, 0xf0f0, 0xf00ff0ff )

def test_ori( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_ori.vcd', ProcIterParcV1, 0 )
  run_ori( sim )

def test_ori_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_ori_d.vcd', ProcIterParcV1, 2 )
  run_ori( sim )

#-------------------------------------------------------------------------
# lui
#-------------------------------------------------------------------------
def run_lui( sim ):
  lui = 0b001111

  imm_op_test( sim, lui, 0, 0x0000, 0x00000000 )
  imm_op_test( sim, lui, 0, 0xffff, 0xffff0000 )
  imm_op_test( sim, lui, 0, 0x7fff, 0x7fff0000 )
  imm_op_test( sim, lui, 0, 0x8000, 0x80000000 )

def test_lui( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_lui.vcd', ProcIterParcV1, 0 )
  run_lui( sim )

def test_lui_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_lui_d.vcd', ProcIterParcV1, 2 )
  run_lui( sim )

#-------------------------------------------------------------------------
# addu
#-------------------------------------------------------------------------
def run_addu( sim ):
  addu = (0b000000, 0b100001)

  rr_op_test( sim, addu, 0x00000000, 0x00000000, 0x00000000 )
  rr_op_test( sim, addu, 0x00000001, 0x00000001, 0x00000002 )
  rr_op_test( sim, addu, 0x00000003, 0x00000007, 0x0000000a )

  rr_op_test( sim, addu, 0x00000000, 0xffff8000, 0xffff8000 )
  rr_op_test( sim, addu, 0x80000000, 0x00000000, 0x80000000 )
  rr_op_test( sim, addu, 0x80000000, 0xffff8000, 0x7fff8000 )

  rr_op_test( sim, addu, 0x00000000, 0x00007fff, 0x00007fff )
  rr_op_test( sim, addu, 0x7fffffff, 0x00000000, 0x7fffffff )
  rr_op_test( sim, addu, 0x7fffffff, 0x00007fff, 0x80007ffe )

  rr_op_test( sim, addu, 0x80000000, 0x00007fff, 0x80007fff )
  rr_op_test( sim, addu, 0x7fffffff, 0xffff8000, 0x7fff7fff )

  rr_op_test( sim, addu, 0x00000000, 0xffffffff, 0xffffffff )
  rr_op_test( sim, addu, 0xffffffff, 0x00000001, 0x00000000 )
  rr_op_test( sim, addu, 0xffffffff, 0xffffffff, 0xfffffffe )

def test_addu( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_addu.vcd', ProcIterParcV1, 0 )
  run_addu( sim )

def test_addu_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_addu_d.vcd', ProcIterParcV1, 2 )
  run_addu( sim )

#-------------------------------------------------------------------------
# lw
#-------------------------------------------------------------------------
def run_lw( sim ):
  lw = 0b100011

  data = [0x000000ff,
          0x00007f00,
          0x00000ff0,
          0x0000700f,
         ]

  load_mem( sim.model.mem.mem.mem, data, base=0x400 )

  ld_op_test( sim, lw,   0, 0x400, 0x000000ff )
  ld_op_test( sim, lw,   4, 0x400, 0x00007f00 )
  ld_op_test( sim, lw,   8, 0x400, 0x00000ff0 )
  ld_op_test( sim, lw,  12, 0x400, 0x0000700f )
  ld_op_test( sim, lw, -12, 0x40C, 0x000000ff )
  ld_op_test( sim, lw,  -8, 0x40C, 0x00007f00 )
  ld_op_test( sim, lw,  -4, 0x40C, 0x00000ff0 )
  ld_op_test( sim, lw,   0, 0x40C, 0x0000700f )

  # TODO: Test with a negative base
  # la    $2, tdata_0
  # addiu $2, $2, -32
  # lw    $4, 32($2)
  # TEST_CHECK_EQ( $4, 0x000000ff )

  # TODO: Test with unaligned base
  # la    $2, tdata_0
  # addiu $2, $2, -3
  # lw    $4, 7($2)
  # TEST_CHECK_EQ( $4, 0x00007f00 )

def test_lw( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_lw.vcd', ProcIterParcV1, 0 )
  run_lw( sim )

def test_lw_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_lw_d.vcd', ProcIterParcV1, 2 )
  run_lw( sim )

#-------------------------------------------------------------------------
# sw
#-------------------------------------------------------------------------
def run_sw( sim ):
  sw = 0b101011

  st_op_test( sim, sw, 0x000000ff,   0, 0x400, 0x000000ff )
  st_op_test( sim, sw, 0x00007f00,   4, 0x400, 0x00007f00 )
  st_op_test( sim, sw, 0x00000ff0,   8, 0x400, 0x00000ff0 )
  st_op_test( sim, sw, 0x0000700f,  12, 0x400, 0x0000700f )
  st_op_test( sim, sw, 0xdeadbeef, -12, 0x40C, 0xdeadbeef )
  st_op_test( sim, sw, 0xdeadbeef,  -8, 0x40C, 0xdeadbeef )
  st_op_test( sim, sw, 0xdeadbeef,  -4, 0x40C, 0xdeadbeef )
  st_op_test( sim, sw, 0xdeadbeef,   0, 0x40C, 0xdeadbeef )

  # TODO: Test with a negative base
  #      la    $2, tdata_5
  #      li    $3, 0xbeefdead
  #      addiu $5, $2, -32
  #      sw    $3, 32($5)
  #      lw    $4, 0($2)
  #      TEST_CHECK_EQ( $4, 0xbeefdead )

  # TODO: Test with unaligned base
  #      la    $2, tdata_6
  #      li    $3, 0xabcdef01
  #      addiu $5, $2, -3
  #      sw    $3, 7($5)
  #      la    $5, tdata_7
  #      lw    $4, 0($5)
  #      TEST_CHECK_EQ( $4, 0xabcdef01 )

def test_sw( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_sw.vcd', ProcIterParcV1, 0 )
  run_sw( sim )

def test_sw_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_sw_d.vcd', ProcIterParcV1, 2 )
  run_sw( sim )

#-------------------------------------------------------------------------
# bne
#-------------------------------------------------------------------------
def run_bne( sim ):
  bne = 0b000101

  br_test( sim, bne,  0,  1, taken=True )
  br_test( sim, bne,  1,  0, taken=True )
  br_test( sim, bne, -1,  1, taken=True )
  br_test( sim, bne,  1, -1, taken=True )

  br_test( sim, bne,  0,  0, taken=False )
  br_test( sim, bne,  1,  1, taken=False )
  br_test( sim, bne, -1, -1, taken=False )

def test_bne( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_bne.vcd', ProcIterParcV1, 0 )
  run_bne( sim )

def test_bne_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_bne_d.vcd', ProcIterParcV1, 2 )
  run_bne( sim )

#-------------------------------------------------------------------------
# jal
#-------------------------------------------------------------------------
def run_jal( sim ):
  nop   = 0
  li    = 0b001001
  jal   = 0b000011

  insts = [ isa.mk_itype( li,   rt=31,  imm=0   ),  #  0
            isa.mk_itype( li,   rt=3,   imm=0   ),  #  4
            isa.mk_jtype( jal,          tgt=6   ),  #  8
            isa.mk_itype( nop                   ),  # 12
            isa.mk_itype( nop                   ),  # 16
            isa.mk_itype( li,   rt=3,   imm=4   ),  # 20
            isa.mk_itype( li,   rt=4,   imm=8   ),  # 24
          ]

  load_mem( sim.model.mem.mem.mem, insts )

  print
  sim.reset()
  while sim.model.proc.dpath.pc.value < (len( insts ) + 2) * 4:
    sim.print_line_trace()
    sim.cycle()

  assert sim.model.proc.dpath.rf.regs[ 3 ].value  ==  0
  assert sim.model.proc.dpath.rf.regs[ 4 ].value  ==  8
  assert sim.model.proc.dpath.rf.regs[ 31 ].value == 12

def test_jal( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_jal.vcd', ProcIterParcV1, 0 )
  run_jal( sim )

def test_jal_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_jal_d.vcd', ProcIterParcV1, 2 )
  run_jal( sim )

#-------------------------------------------------------------------------
# jr
#-------------------------------------------------------------------------
def run_jr( sim ):
  nop   = 0
  li    = 0b001001
  jr    = 0b000000
  jr_f  = 0b001000

  insts = [ isa.mk_itype( li,   rt=31,  imm=0     ),  #  0
            isa.mk_itype( li,   rt=3,   imm=24    ),  #  4
            isa.mk_rtype( jr,   rs=3,   func=jr_f ),  #  8
            isa.mk_itype( nop                     ),  # 12
            isa.mk_itype( nop                     ),  # 16
            isa.mk_itype( li,   rt=3,   imm=4     ),  # 20
            isa.mk_itype( li,   rt=4,   imm=8     ),  # 24
          ]

  load_mem( sim.model.mem.mem.mem, insts )

  print
  sim.reset()
  while sim.model.proc.dpath.pc.value < (len( insts ) + 2) * 4:
    sim.print_line_trace()
    sim.cycle()

  assert sim.model.proc.dpath.rf.regs[ 3 ].value  ==  24
  assert sim.model.proc.dpath.rf.regs[ 4 ].value  ==   8
  assert sim.model.proc.dpath.rf.regs[ 31 ].value ==   0

def test_jr( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_jr.vcd', ProcIterParcV1, 0 )
  run_jr( sim )

def test_jr_delay( dump_vcd ):
  sim = setup_sim( dump_vcd, 'proc_test_jr_d.vcd', ProcIterParcV1, 2 )
  run_jr( sim )

#-------------------------------------------------------------------------
# Debugging: Block Diagram
#-------------------------------------------------------------------------
#def test_viz():
#  model = ProcIterParcV1( 32 )
#  model.elaborate()
#  #import VisualizationTool
#  plot = VisualizationTool(model)
#  plot.generate()
#  plot.to_diagram('proc.png')

