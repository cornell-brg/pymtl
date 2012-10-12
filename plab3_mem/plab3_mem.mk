#=========================================================================
# Modular Python Build System Subproject Makefile Fragment
#=========================================================================

plab3_mem_deps = pymtl pmlib

plab3_mem_srcs = \
  SRAMs.py \
  RAMs.py \
  DirectMappedCacheTagArray.py \

plab3_mem_test_srcs = \
  SRAMs_test.py \
  RAMs_test.py \
  DirectMappedCacheTagArray_test.py \

plab3_mem_prog_srcs = \

#-------------------------------------------------------------------------
# Rules to generate harness
#-------------------------------------------------------------------------
