#=========================================================================
# Modular Python Build System Subproject Makefile Fragment
#=========================================================================

plab3_mem_deps = pymtl pmlib

plab3_mem_srcs = \
  SRAMs.py \
  RAMs.py \
  DirectMappedWriteBackCacheTagArray.py \
  DirectMappedWriteBackCache.py \

plab3_mem_test_srcs = \
  SRAMs_test.py \
  RAMs_test.py \
  DirectMappedWriteBackCacheTagArray_test.py \
  DirectMappedWriteBackCache_test.py \

plab3_mem_prog_srcs = \
  plab3-mem-sim \

#-------------------------------------------------------------------------
# Rules to generate harness
#-------------------------------------------------------------------------
