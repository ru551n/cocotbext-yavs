"""The runner flow: python run_runner.py BUILD_DIR [TOPLEVEL TEST_MODULE]"""

import sys
from pathlib import Path

from cocotb_tools.runner import get_runner

import cocotbext.yavs  # noqa: F401  registers "yavs"

here = Path(__file__).parent
build = sys.argv[1]
top, module = sys.argv[2:4] if len(sys.argv) > 3 else ("counter", "test_counter")
runner = get_runner("yavs")
runner.build(sources=[here / f"{top}.vhd"], hdl_toplevel=top, build_dir=build)
runner.test(hdl_toplevel=top, test_module=module, build_dir=build,
            parameters={"WIDTH": 6} if top == "counter" else {}, test_dir=here)
