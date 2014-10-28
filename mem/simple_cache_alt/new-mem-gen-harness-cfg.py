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
  "new_mem",
]

include_partial_subpkgs_full_files = [
  "new_mem/SRAMs.py",
  "new_mem/SRAMs_test.py",
  "new_mem/DirectMappedWriteBackCache_test.py",
]

include_partial_subpkgs_strip_files = [
  "new_mem/DirectMappedWriteBackCache.py",
]

