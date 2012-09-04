#=========================================================================
# Modular Python Build System Subproject Makefile Fragment
#=========================================================================

plab1_imul_deps = pymtl pmlib

plab1_imul_srcs = \
  IntMulBL.py \
  IntMulIterFixedLat.py \
  IntMulIterVarLat.py \

plab1_imul_test_srcs = \
  IntMulBL_test.py \
  IntMulIterFixedLat_test.py \
  IntMulIterVarLat_test.py \

plab1_imul_prog_srcs = \
  plab1-imul-sim \

