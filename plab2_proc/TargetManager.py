#=========================================================================
# TargetManager
#=========================================================================

from pymtl import *
import pmlib
from pmlib import mem_msgs

from pmlib.SparseMemoryImage import SparseMemoryImage
from pmlib.TestMemory        import TestMemory
from pmlib.TestProcManager   import TestProcManager
from ProcIterParcV1          import ProcIterParcV1

class TargetManager(Model):

  #-------------------------------------------------------------------------
  # Constructor
  #-------------------------------------------------------------------------

  def __init__( s, memreq_params, memresp_params,
                mem_delay, sparse_mem_img ):

    # Instantiate models

    s.proc     = ProcIterParcV1( 32, reset_vector=0x808000 )

    s.mem      = TestMemory( memreq_params, memresp_params, 2,
                             mem_delay, mem_nbytes=2**24  )

    s.proc_mgr = TestProcManager( s.mem, sparse_mem_img )

    # Connect Manager Signals

    connect( s.proc_mgr.proc_go,     s.proc.go         )
    connect( s.proc_mgr.proc_status, s.proc.status     )

    # Instruction Memory Request/Response Signals

    connect( s.proc.imemreq_msg  , s.mem.memreq_msg[0]   )
    connect( s.proc.imemreq_val  , s.mem.memreq_val[0]   )
    connect( s.proc.imemreq_rdy  , s.mem.memreq_rdy[0]   )

    connect( s.proc.imemresp_msg , s.mem.memresp_msg[0]  )
    connect( s.proc.imemresp_val , s.mem.memresp_val[0]  )
    connect( s.proc.imemresp_rdy , s.mem.memresp_rdy[0]  )

    # Data Memory Request/Response Signals

    connect( s.proc.dmemreq_msg  , s.mem.memreq_msg[1]   )
    connect( s.proc.dmemreq_val  , s.mem.memreq_val[1]   )
    connect( s.proc.dmemreq_rdy  , s.mem.memreq_rdy[1]   )

    connect( s.proc.dmemresp_msg , s.mem.memresp_msg[1]  )
    connect( s.proc.dmemresp_val , s.mem.memresp_val[1]  )
    connect( s.proc.dmemresp_rdy , s.mem.memresp_rdy[1]  )

  #-------------------------------------------------------------------------
  # Done
  #-------------------------------------------------------------------------

  def done( s ):
    return s.proc_mgr.done.value

  #-------------------------------------------------------------------------
  # Line Trace
  #-------------------------------------------------------------------------

  def line_trace( s ):
    return s.proc_mgr.line_trace() + " | " + \
           s.proc.line_trace() + " | " + \
           s.mem.line_trace()

