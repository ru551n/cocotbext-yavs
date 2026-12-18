import argparse

from . import makefile, vhpi_lib

ap = argparse.ArgumentParser(prog="python -m cocotbext.yavs", description="Print where cocotbext-yavs keeps its files.")
g = ap.add_mutually_exclusive_group(required=True)
g.add_argument("--makefile", action="store_true", help="the makefile to include in place of cocotb's Makefile.sim")
g.add_argument("--vhpi-lib", action="store_true", help="the VHPI library that `yavs run --vhpi=` loads")
a = ap.parse_args()
print(makefile() if a.makefile else vhpi_lib())
