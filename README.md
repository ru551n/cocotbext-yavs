# cocotbext-yavs

Run [cocotb](https://www.cocotb.org) testbenches on [yavs](https://github.com/ru551n/yavs), a VHDL simulator.
Two flows: a makefile (cocotb's `Makefile.sim` style) and cocotb's Python runner. VHDL only.

## How it works

yavs speaks VHPI. The wheel carries a VHPI library built from cocotb's own VHPI sources, without any
simulator-specific defines, and `yavs run --vhpi=` loads it. Names are case-sensitive, as VHDL has
it for extended identifiers: `\Cnt\` and `\cnt\` are two objects and both are reachable. The
library uses the cocotb you have installed (it finds cocotb's `libgpi` through an rpath relative to
`site-packages`, so no `LD_LIBRARY_PATH` is needed) and is built for one exact release, so the
package pins `cocotb==2.1.0`.

Wheels: Linux `manylinux_2_28` (x86_64, aarch64) and Windows (x86_64), each tested in CI. Windows has no
`make`, so only the Python runner flow applies there. There is no library for other platforms: the
sdist installs, but `--vhpi-lib` then stops with an error.

## Install

```
pip install cocotbext-yavs
```

You also need `yavs` on `PATH` (or `YAVS_BIN` set to the executable). Supported: cocotb 2.1.0, yavs
0.22.1 or later.

## Makefile flow

```make
TOPLEVEL_LANG = vhdl
TOPLEVEL = counter
COCOTB_TEST_MODULES = test_counter
VHDL_SOURCES = $(CURDIR)/counter.vhd

include $(shell python -m cocotbext.yavs --makefile)
```

Include it where you would include `$(shell cocotb-config --makefiles)/Makefile.sim`; do not set
`SIM`. cocotb picks `Makefile.$(SIM)` from its own install directory, so a separate package cannot
add `SIM=yavs` there. The included file repeats the few setup lines of `Makefile.sim` instead and
then runs `yavs analyze` and `yavs run`. Variables work as in cocotb's makefiles: `VHDL_SOURCES`,
`VHDL_SOURCES_<lib>` with `VHDL_LIB_ORDER`, `TOPLEVEL_LIBRARY`, `COMPILE_ARGS` (analyze), `SIM_ARGS`
(`-g...` goes to elaboration, the rest to `yavs run`), `SIM_CMD_PREFIX`. `make help` is not provided.

## Python runner flow

```python
from cocotbext.yavs import Yavs  # or: import cocotbext.yavs; get_runner("yavs")

runner = Yavs()
runner.build(sources=["counter.vhd"], hdl_toplevel="counter")
runner.test(hdl_toplevel="counter", test_module="test_counter", parameters={"WIDTH": 6}, waves=True)
```

Parameters become `-g` generics, `timescale` becomes `--resolution`, `waves=True` writes
`<toplevel>.fst`. Several `build()` calls into one build directory work: every library already there is mapped.

Use `python -m cocotbext.yavs --vhpi-lib` to print the VHPI library path, for your own `yavs run` line.

## Tests

```
uv run --with . pytest        # needs yavs on PATH or YAVS_BIN
```

Runs a small counter through both flows and checks that extended identifiers differing only in case are
both reachable.

## Licence

MIT OR Apache-2.0, at your option. The wheels also contain code compiled from cocotb
(BSD-3-Clause, `LICENSE-COCOTB`).
