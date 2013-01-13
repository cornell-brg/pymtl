#=========================================================================
# Modular Python Build System Subproject Makefile Fragment
#=========================================================================

plab1_imul_deps = pymtl pmlib

plab1_imul_srcs = \
  IntMulBL.py \
  IntMulIterFixedLat.py \
  IntMulIterVarLat.py \
  IntDivBL.py \
  IntDivIterCL.py \
  IntMulDivCL.py \

plab1_imul_test_srcs = \
  IntMulBL_test.py \
  IntMulIterFixedLat_test.py \
  IntMulIterVarLat_test.py \
  IntDivBL_test.py \
  IntDivIterCL_test.py \
  IntMulDivCL_test.py \

plab1_imul_vtest_srcs = \
  IntMulIterVarLat_v_test.py

plab1_imul_prog_srcs = \
  plab1-imul-sim \

#-------------------------------------------------------------------------
# Patterns to use for evaluation
#-------------------------------------------------------------------------

plab1_imul_patterns = \
  small \
  large \
  lomask \
  himask \
  lohimask \
  sparse \

#-------------------------------------------------------------------------
# Rules to run simulations for fixed latency multiplier
#-------------------------------------------------------------------------

plab1_imul_fixed_lat_stats = \
  $(patsubst %, plab1-imul-fixed-lat-%.stats, $(plab1_imul_patterns))

# The . in front of the simulator is because we use a trick to deal with
# the fact that the simulator has the same name in the build directory as
# it does in the source directory.

$(plab1_imul_fixed_lat_stats) : plab1-imul-fixed-lat-%.stats : .plab1-imul-sim
	./plab1-imul-sim --impl fixed-lat --pattern $* --stats $@

# We declare these as phony to always force rerunning sims

.PHONY: $(plab1_imul_fixed_lat_stats)

# Target to run all of the simulations

plab1-imul-fixed-lat-stats : $(plab1_imul_fixed_lat_stats)
	grep num_cycles *.stats | column -t

.PHONY: plab1-imul-fixed-lat-stats

plab1_imul_junk += $(plab1_imul_fixed_lat_stats)

#-------------------------------------------------------------------------
# Rules to run simulations for variable latency multiplier
#-------------------------------------------------------------------------

plab1_imul_var_lat_stats = \
  $(patsubst %, plab1-imul-var-lat-%.stats, $(plab1_imul_patterns))

# The . in front of the simulator is because we use a trick to deal with
# the fact that the simulator has the same name in the build directory as
# it does in the source directory.

$(plab1_imul_var_lat_stats) : plab1-imul-var-lat-%.stats : .plab1-imul-sim
	./plab1-imul-sim --impl var-lat --pattern $* --stats $@

# We declare these as phony to always force rerunning sims

.PHONY: $(plab1_imul_var_lat_stats)

# Target to run all of the simulations

plab1-imul-var-lat-stats : $(plab1_imul_var_lat_stats)
	grep num_cycles *.stats | column -t

.PHONY: plab1-imul-var-lat-stats

plab1_imul_junk += $(plab1_imul_var_lat_stats)

#-------------------------------------------------------------------------
# Rules to generate harness
#-------------------------------------------------------------------------

plab1-imul-harness :
	$(scripts_dir)/gen-harness --verbose \
    ece4750-lab1-imul \
    $(src_dir) \
    $(src_dir)/plab1_imul/plab1-imul-gen-harness-cfg

.PHONY: plab1-imul-harness

plab1_imul_junk += ece4750-lab1-imul ece4750-lab1-imul.tar.gz

