#=========================================================================
# Modular Python Build System Subproject Makefile Fragment
#=========================================================================

plab1_imul_deps = pymtl
plab1_imul_deps = pmlib

plab1_imul_srcs = \
  IntMulSingleCycleBehav.py \
  IntMulFixedLatency.py \

plab1_imul_test_srcs = \
  IntMulSingleCycleBehav_test.py \

plab1_imul_prog_srcs = \
  plab1-imul-sim \
