#=========================================================================
# Configuration file for generating the lab harness
#=========================================================================

include_full_subpkgs = [
  "pex_regincr",
  "pex_sorter",
  "pex_gcd",
  "plab1_imul",
  "plab2_proc",
  "plab3_mem",
]

include_partial_subpkgs = [
  "plab4_net",
]

include_partial_subpkgs_full_files = [
  "plab4_net/Crossbar.py",
  "plab4_net/Crossbar_test.py",
  "plab4_net/Router_test.py",
]

include_partial_subpkgs_strip_files = [
  "plab4_net/InputTerminalCtrl.py",
  "plab4_net/InputCtrl.py",
  "plab4_net/OutputCtrl.py",
  "plab4_net/RouteCompute.py",
  "plab4_net/Router.py",
  "plab4_net/Ring.py",
  "plab4_net/Ring_test.py",
]
