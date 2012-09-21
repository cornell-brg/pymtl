#=========================================================================
# Configuration file for generating the lab harness
#=========================================================================

include_full_subpkgs = [
  "pex_regincr",
  "pex_sorter",
  "pex_gcd",
]

include_partial_subpkgs = [
  "plab1_imul",
  "plab2_proc",
]

include_partial_subpkgs_full_files = [
  "plab2_proc/asm_macros.py",
  "plab2_proc/asm_parcv1_tests.py",
  "plab2_proc/misc_units.py",
  "plab2_proc/ALU.py",
  "plab2_proc/ALU_test.py",
  "plab2_proc/DecodeCtrlSignals.py",
  "plab2_proc/DecodeInstType.py",
  "plab2_proc/DecodeInstType_test.py",
  "plab2_proc/RegisterFile.py",
  "plab2_proc/RegisterFile_test.py",
  "plab2_proc/ParcISA.py",
  "plab2_proc/ParcProcMultiCycle.py",
  "plab2_proc/ParcProcMultiCycle_test.py",
  "plab2_proc/ParcProc5stStall_test.py",
  "plab2_proc/ParcProc5stBypass_test.py",
]

include_partial_subpkgs_strip_files = [
  "plab2_proc/ParcProc5stStall.py",
  "plab2_proc/ParcProc5stBypass.py",
]

