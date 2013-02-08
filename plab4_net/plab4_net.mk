#=========================================================================
# Modular Python Build System Subproject Makefile Fragment
#=========================================================================

plab4_net_deps = pymtl pmlib

plab4_net_srcs = \
  Crossbar.py \
  InputTerminalCtrl.py \
  InputCtrl.py \
  OutputCtrl.py \
  RouteCompute.py \
  Router.py \
  Ring.py \

plab4_net_test_srcs = \
  Crossbar_test.py \
  Router_test.py \
  Ring_test.py \

plab4_net_vtest_srcs = \
  Crossbar_v_test.py \
  Router_v_test.py \
  Ring_v_test.py \

plab4_net_prog_srcs = \
  plab4-net-sim \
  plab4-bmark-sim \

#-------------------------------------------------------------------------
# Rules to generate harness
#-------------------------------------------------------------------------

plab4-net-harness :
	$(scripts_dir)/gen-harness --verbose \
    ece4750-lab4-net \
    $(src_dir) \
    $(src_dir)/plab4_net/plab4-net-gen-harness-cfg

.PHONY: plab4-net-harness

plab4_net_junk += ece4750-lab4-net ece4750-lab4-net.tar.gz
