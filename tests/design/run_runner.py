"""The runner flow: build and test the counter through cocotbext.yavs."""

import sys
from pathlib import Path

from cocotb_tools.runner import get_runner

import cocotbext.yavs  # noqa: F401  registers "yavs"

here = Path(__file__).parent
runner = get_runner("yavs")
runner.build(sources=[here / "counter.vhd"], hdl_toplevel="counter", build_dir=sys.argv[1])
runner.test(hdl_toplevel="counter", test_module="test_counter", build_dir=sys.argv[1],
            parameters={"WIDTH": 6}, test_dir=here)
