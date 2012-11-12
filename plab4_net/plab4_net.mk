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

plab4_net_prog_srcs = \

#-------------------------------------------------------------------------
# Rules to generate harness
#-------------------------------------------------------------------------
