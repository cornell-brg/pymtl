#=========================================================================
# Modular Python Build System Subproject Makefile Fragment
#=========================================================================

plab3_mem_deps = pymtl pmlib

plab3_mem_srcs = \
  SRAMs.py \
  DirectMappedWriteBackCacheTagArray.py \
  DirectMappedWriteBackCache.py \

plab3_mem_test_srcs = \
  SRAMs_test.py \
  DirectMappedWriteBackCacheTagArray_test.py \
  DirectMappedWriteBackCache_test.py \

plab3_mem_prog_srcs = \
  plab3-mem-sim \

#-------------------------------------------------------------------------
# Rules to generate harness
#-------------------------------------------------------------------------

plab3-mem-harness :
	$(scripts_dir)/gen-harness --verbose \
    ece4750-lab3-mem \
    $(src_dir) \
    $(src_dir)/plab3_mem/plab3-mem-gen-harness-cfg

.PHONY: plab3-mem-harness

plab1_imul_junk += ece4750-lab3-mem ece4750-lab3-mem.tar.gz

