#=========================================================================
# Modular Python Build System Subproject Makefile Fragment
#=========================================================================

new_mem_deps = new_pymtl new_pmlib

new_mem_srcs = \
  SRAMs.py \
  DirectMappedWriteBackCache.py \

new_mem_test_srcs = \
  SRAMs_test.py \
  DirectMappedWriteBackCache_test.py \

new_mem_prog_srcs = \
  new-mem-sim \

#-------------------------------------------------------------------------
# Rules to generate harness
#-------------------------------------------------------------------------

new-mem-harness :
	$(scripts_dir)/gen-harness --verbose \
    ece4750-lab3-mem \
    $(src_dir) \
    $(src_dir)/new_mem/new-mem-gen-harness-cfg

.PHONY: new-mem-harness

plab1_imul_junk += ece4750-lab3-mem ece4750-lab3-mem.tar.gz

