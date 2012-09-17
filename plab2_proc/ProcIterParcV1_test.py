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
# TestHarness
#-------------------------------------------------------------------------

class TestHarness (Model):

  def __init__( self, ModelType, src_msgs, sink_msgs,
                src_delay, sink_delay ):

    # Instantiate models

    # TODO: replace 67/35 with pmlib.MemMsg constants
    self.sink = pmlib.TestSink   ( 67, sink_msgs, sink_delay )
    self.proc = ModelType        ( 32 )
    self.src  = pmlib.TestSource ( 35, src_msgs,  src_delay  )

    # Connect chain

    connect( self.sink.in_msg, self.proc.imem_req_msg  )
    connect( self.sink.in_val, self.proc.imem_req_val  )
    connect( self.sink.in_rdy, self.proc.imem_req_rdy  )
    connect( self.src.out_msg, self.proc.imem_resp_msg )
    connect( self.src.out_val, self.proc.imem_resp_val )
    connect( self.src.out_rdy, self.proc.imem_resp_rdy )

  def done( self ):
    return self.src.done.value and self.sink.done.value

  def line_trace( self ):
    return ( self.proc.ireq_trace()  + " > " +
             self.sink.line_trace()  + " | " +
             self.src.line_trace()   + " > " +
             self.proc.iresp_trace() + " | " +
             self.proc.ctrl_trace()  )
             #self.proc.state_trace() )

#-------------------------------------------------------------------------
# Test Driver
#-------------------------------------------------------------------------
def run_test( dump_vcd, vcd_file_name,
              ModelType, src_delay, sink_delay, test_msgs ):

  sink_msgs = test_msgs[::2]
  src_msgs  = test_msgs[1::2]

  # Instantiate and elaborate the model

  model = TestHarness( ModelType, src_msgs, sink_msgs,
                       src_delay, sink_delay )
  model.elaborate()

  # Create a simulator using the simulation tool

  sim = SimulationTool( model )
  if dump_vcd:
    sim.dump_vcd( vcd_file_name )

  # Run the simulation

  print ""

  sim.reset()
  while not model.done() and sim.num_cycles < 50:
    sim.print_line_trace()
    sim.cycle()

  print "DONE:", model.done()
  assert model.done()

  # Add a couple extra ticks so that the VCD dump is nicer

  sim.cycle()
  sim.cycle()
  sim.cycle()

  return sim

#-------------------------------------------------------------------------
# Temp Test
#-------------------------------------------------------------------------
#def test_proc_fetch( dump_vcd ):
#  mreq  = pmlib.mem_msgs.MemReqParams( 32, 32 )
#  mresp = pmlib.mem_msgs.MemRespParams( 32 )
#
#  test_msgs = [
#      # Inst Req            Inst Resp
#      mreq.mk_req(0,  0, 0, 0),  mresp.mk_resp(0, 0, 0x24440000), # addiu
#      mreq.mk_req(0,  4, 0, 0),  mresp.mk_resp(0, 0, 0x3463beef), # ori
#      mreq.mk_req(0,  8, 0, 0),  mresp.mk_resp(0, 0, 0x3c030000), # lui
#      mreq.mk_req(0, 12, 0, 0),  mresp.mk_resp(0, 0, 0x00432021), # addu
#      mreq.mk_req(0, 16, 0, 0),  mresp.mk_resp(0, 0, 0x00000000), # nop
#      mreq.mk_req(0, 20, 0, 0),  mresp.mk_resp(0, 0, 0x8c440004), # lw
#      mreq.mk_req(0, 24, 0, 0),  mresp.mk_resp(0, 0, 0xac430008), # sw
#      mreq.mk_req(0, 28, 0, 0),  mresp.mk_resp(0, 0, 0x0c000110), # jal
#      mreq.mk_req(0, 32, 0, 0),  mresp.mk_resp(0, 0, 0x00400008), # jr
#      mreq.mk_req(0, 36, 0, 0),  mresp.mk_resp(0, 0, 0x149e0104), # bne
#      # Pseudo-instructions?
#      #mreq.mk_req(0, 36, 0, 0), mresp.mk_resp(0, 0, 0x17a000a6), # bnez
#      mreq.mk_req(0, 40, 0, 0),  mresp.mk_resp(0, 0, 0x24040001), # li
#      mreq.mk_req(0, 44, 0, 0),  mresp.mk_resp(0, 0, 0x00000000), # nop
#      ]
#  run_test( dump_vcd, "proc_temp.vcd", ProcIterParcV1, 0, 0, test_msgs )

#-------------------------------------------------------------------------
# Temp Test 2
#-------------------------------------------------------------------------
def test_proc_reg( dump_vcd ):
  mreq  = pmlib.mem_msgs.MemReqParams( 32, 32 )
  mresp = pmlib.mem_msgs.MemRespParams( 32 )
  test_msgs = [
      # Inst Req            Inst Resp
      mreq.mk_req(0,  0, 0, 0),  mresp.mk_resp(0, 0, 24020001),
      #mreq.mk_req(0,  4, 0, 0),  mresp.mk_resp(0, 0, 24030001),
      #mreq.mk_req(0,  8, 0, 0),  mresp.mk_resp(0, 0, 00432021),
      ]
  sim = run_test( dump_vcd, "proc_temp.vcd", ProcIterParcV1, 0, 0, test_msgs )
  print sim.model.proc.dpath.rf.line_trace()


#-------------------------------------------------------------------------
# Test Processor with TestMemory
#-------------------------------------------------------------------------
class TestProcMem(Model):

  def __init__( self, ModelType, mem_delay ):

    # Instantiate models
    memreq_params  = pmlib.mem_msgs.MemReqParams( 32, 32 )
    memresp_params = pmlib.mem_msgs.MemRespParams( 32 )
    self.mem  = pmlib.TestSimpleMemory( memreq_params, memresp_params, nports=2 )
    self.proc = ModelType( nbits=32 )

    connect( self.mem.memreq_msg[0],  self.proc.imem_req_msg  )
    connect( self.mem.memreq_val[0],  self.proc.imem_req_val  )
    connect( self.mem.memreq_rdy[0],  self.proc.imem_req_rdy  )
    connect( self.mem.memresp_msg[0], self.proc.imem_resp_msg )
    connect( self.mem.memresp_val[0], self.proc.imem_resp_val )
    connect( self.mem.memresp_rdy[0], self.proc.imem_resp_rdy )

    #connect( self.mem.memreq_msg[1],  self.proc.dmem_req_msg  )
    #connect( self.mem.memreq_val[1],  self.proc.dmem_req_val  )
    #connect( self.mem.memreq_rdy[1],  self.proc.dmem_req_rdy  )
    #connect( self.mem.memresp_msg[1], self.proc.dmem_resp_msg )
    #connect( self.mem.memresp_val[1], self.proc.dmem_resp_val )
    #connect( self.mem.memresp_rdy[1], self.proc.dmem_resp_rdy )

  def line_trace( self ):
    return ( #self.proc.ctrl_trace()  +
             self.proc.state_trace() + "||" +
             self.mem.line_trace() )


#-------------------------------------------------------------------------
# ASM Test Macros
#-------------------------------------------------------------------------
def load_mem( mem, test_insts ):
  for i, inst in enumerate(test_insts):
    inst_bits = Bits( 32, inst )
    mem[4*i:4*i+4] = [inst_bits[0:8].uint,   inst_bits[8:16].uint,
                      inst_bits[16:24].uint, inst_bits[24:32].uint]

def imm_op_test( sim, inst, src0, imm, result ):
  li  = 0b001001
  lui = 0b001111
  ori = 0b001101
  if src0 <= 0xFFFF:
    insts = [ isa.mk_itype( li,   rt=2,       imm=src0 ),
              isa.mk_itype( inst, rt=4, rs=2, imm=imm  ),
            ]
  else:
    insts = [ isa.mk_itype( lui,  rt=2,       imm=((src0 & 0xFFFF0000) >> 16) ),
              isa.mk_itype( ori,  rt=2, rs=2, imm=(src0 & 0x0000FFFF) ),
              isa.mk_itype( inst, rt=4, rs=2, imm=imm ),
            ]
  load_mem( sim.model.mem.mem, insts )

  #import pprint
  #pprint.pprint( [hex(x) for x in sim.model.mem.mem[0:16]] )

  print
  sim.reset()
  while sim.model.proc.ctrl.pc.value < (len( insts ) + 2) * 4:
    sim.print_line_trace()
    sim.cycle()


  #print "REGS", [x.value.uint for x in sim.model.proc.dpath.rf.regs ]
  assert sim.model.proc.dpath.rf.regs[ 4 ].value == result

#-------------------------------------------------------------------------
# Test Driver 2
#-------------------------------------------------------------------------
#def run_test2( dump_vcd, vcd_file_name,
#               ModelType, mem_delay, test_msgs ):
#
#  # Instantiate and elaborate the model
#
#  model = TestProcMem( ModelType, mem_delay )
#  model.elaborate()
#  for i, inst in enumerate(test_msgs):
#    inst_bits = Bits( 32, inst )
#    model.mem.mem[4*i:4*i+4] = [inst_bits[0:8].uint,   inst_bits[8:16].uint,
#                                inst_bits[16:24].uint, inst_bits[24:32].uint]
#
#  import pprint
#  pprint.pprint( [hex(x) for x in model.mem.mem[0:16]] )
#
#  # Create a simulator using the simulation tool
#
#  sim = SimulationTool( model )
#  if dump_vcd:
#    sim.dump_vcd( vcd_file_name )
#
#  # Run the simulation
#
#  print ""
#
#  sim.reset()
#  while not model.done() and sim.num_cycles < 20:
#    sim.print_line_trace()
#    sim.cycle()
#
#  print [x.value.uint for x in model.proc.dpath.rf.regs]
#  print "DONE:", model.done()
#  assert model.done()
#
#  # Add a couple extra ticks so that the VCD dump is nicer
#
#  sim.cycle()
#  sim.cycle()
#  sim.cycle()
#
#
#def test_mem( dump_vcd ):
#  test_insts = [
#       0x24020001, #        li      v1,0
#       0x24030000, #        li      a0,0
#       0x00432021, #        addu    a1,v1,a0
#
#  ]
#  run_test2( dump_vcd, "proc_test_mem.vcd", ProcIterParcV1, 0, test_insts )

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
# Addiu
#-------------------------------------------------------------------------
def test_addiu( dump_vcd ):
  #sim = setup_sim( dump_vcd, 'proc_test_addiu.vcd', ProcIterParcV1, 0 )
  sim = setup_sim( dump_vcd, 'proc_test_mem.vcd', ProcIterParcV1, 0 )
  addiu = 0b001001

  imm_op_test( sim, addiu, 0x00000000, 0x0000, 0x00000000 )
  imm_op_test( sim, addiu, 0x00000001, 0x0001, 0x00000002 )
  imm_op_test( sim, addiu, 0x00000003, 0x0007, 0x0000000a )

  imm_op_test( sim, addiu, 0x00000000, 0x8000, 0xffff8000 )
  #imm_op_test( sim, addiu, 0x80000000, 0x0000, 0x80000000 )
  #imm_op_test( sim, addiu, 0x80000000, 0x8000, 0x7fff8000 )

  imm_op_test( sim, addiu, 0x00000000, 0x7fff, 0x00007fff )
  imm_op_test( sim, addiu, 0x7fffffff, 0x0000, 0x7fffffff )
  #imm_op_test( sim, addiu, 0x7fffffff, 0x7fff, 0x80007ffe )

  #imm_op_test( sim, addiu, 0x80000000, 0x7fff, 0x80007fff )
  #imm_op_test( sim, addiu, 0x7fffffff, 0x8000, 0x7fff7fff )

  #imm_op_test( sim, addiu, 0x00000000, 0xffff, 0xffffffff )
  #imm_op_test( sim, addiu, 0xffffffff, 0x0001, 0x00000000 )
  #imm_op_test( sim, addiu, 0xffffffff, 0xffff, 0xfffffffe )

