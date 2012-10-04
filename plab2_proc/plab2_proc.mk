#=========================================================================
# Modular Python Build System Subproject Makefile Fragment
#=========================================================================

plab2_proc_deps = pymtl pmlib plab1_imul

plab2_proc_srcs = \
  ALU.py \
  RegisterFile.py \
  DecodeInstType.py \
  ParcProc5stStall.py \
  ParcProc5stStallDecodeCtrl.py \
  ParcProc5stStallCtrl.py \
  ParcProc5stStallDpath.py \
  ParcProc5stStallTestHarness.py \
  ParcProc5stBypass.py \
  ParcProc5stBypassDecodeCtrl.py \
  ParcProc5stBypassCtrl.py \
  ParcProc5stBypassDpath.py \
  ParcProc5stBypassTestHarness.py \
	ParcISA.py \
	SnoopUnit.py \
	misc_units.py \

plab2_proc_test_srcs = \
  ALU_test.py \
  RegisterFile_test.py \
  DecodeInstType_test.py \
  ParcProc5stStall_test.py \
  ParcProc5stBypass_test.py \
	SnoopUnit_test.py \

plab2_proc_prog_srcs = \
  plab2-proc-sim \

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

