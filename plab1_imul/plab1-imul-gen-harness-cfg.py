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
]

include_partial_subpkgs_full_files = [
  "plab1_imul/IntMulBL.py",
  "plab1_imul/IntMulBL_test.py",
  "plab1_imul/IntMulIterFixedLat_test.py",
  "plab1_imul/plab1-imul-sim",
]

include_partial_subpkgs_strip_files = [
  "plab1_imul/IntMulIterFixedLat.py",
  "plab1_imul/IntMulIterVarLat.py",
  "plab1_imul/IntMulIterVarLat_test.py",
]

