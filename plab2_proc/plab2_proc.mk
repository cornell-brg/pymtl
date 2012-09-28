#=========================================================================
# Modular Python Build System Subproject Makefile Fragment
#=========================================================================

plab2_proc_deps = pymtl pmlib

plab2_proc_srcs = \
  ALU.py \
  RegisterFile.py \
  DecodeInstType.py \
  ParcProcMultiCycle.py \
  ParcProc5stStallDecodeCtrl.py \
  ParcProc5stStall.py \
  ParcProc5stStallCtrl.py \
  ParcProc5stStallDpath.py \
  ParcProc5stBypass.py \

plab2_proc_test_srcs = \
  ALU_test.py \
  RegisterFile_test.py \
  DecodeInstType_test.py \
  ParcProcMultiCycle_test.py \
  ParcProc5stStall_test.py \
  ParcProc5stBypass_test.py \

plab2_proc_prog_srcs = \

#-------------------------------------------------------------------------
# Rules to generate harness
#-------------------------------------------------------------------------

plab2-proc-harness :
	$(scripts_dir)/gen-harness --verbose \
    ece4750-lab2-proc \
    $(src_dir) \
    $(src_dir)/plab2_proc/plab2-proc-gen-harness-cfg

.PHONY: plab2-proc-harness

plab2_proc_junk += ece4750-lab2-proc ece4750-lab2-proc.tar.gz

