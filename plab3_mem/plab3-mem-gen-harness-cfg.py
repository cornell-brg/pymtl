#=========================================================================
# Configuration file for generating the lab harness
#=========================================================================

include_full_subpkgs = [
  "pex_regincr",
  "pex_sorter",
  "pex_gcd",
  "plab1_imul",
  "plab2_proc",
]

include_partial_subpkgs = [
  "plab3_mem",
]

include_partial_subpkgs_full_files = [
  "plab3_mem/SRAMs.py",
  "plab3_mem/SRAMs_test.py",
  "plab3_mem/DirectMappedWriteBackCache_test.py",
]

include_partial_subpkgs_strip_files = [
  "plab3_mem/DirectMappedWriteBackCache.py",
]

