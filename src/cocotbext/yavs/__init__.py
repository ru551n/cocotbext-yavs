"""cocotb runner and makefile for the yavs VHDL simulator (VHDL only)."""

import os
import shutil
from importlib import resources
from pathlib import Path

import cocotb_tools.config
from cocotb_tools import runner as r

__all__ = ["Yavs", "makefile", "vhpi_lib"]

_LIB = Path(__file__).parent / "_lib"


def makefile() -> str:
    """Path of the makefile to include in place of cocotb's Makefile.sim."""
    return str(resources.files(__package__) / "Makefile.yavs")


def vhpi_lib() -> str:
    """VHPI library for `yavs run --vhpi=`: the bundled DLL on Windows, cocotb's own NVC one elsewhere."""
    if os.name == "nt":
        import cocotb

        dll, built = _LIB / "cocotbvhpi_yavs.dll", _LIB / "COCOTB_VERSION"
        if not dll.is_file():
            raise SystemExit("ERROR: cocotbext-yavs has no VHPI DLL here: install the Windows wheel")
        if built.read_text().strip() != cocotb.__version__:
            raise SystemExit(
                f"ERROR: the VHPI DLL of cocotbext-yavs was built for cocotb {built.read_text().strip()}, "
                f"found {cocotb.__version__}: install that version"
            )
        return str(dll)
    lib = cocotb_tools.config.lib_entry("vhpi", "nvc")
    if not Path(lib).is_file():
        raise SystemExit(f"ERROR: cocotb's VHPI library {lib} not found: cocotbext-yavs needs cocotb 2.1.x")
    return lib


class Yavs(r.Runner):
    supported_gpi_interfaces = {"vhdl": ["vhpi"]}

    def _simulator_in_path(self) -> None:
        if shutil.which(self._yavs()) is None:
            raise SystemExit(f"ERROR: yavs executable not found: {self._yavs()} (set YAVS_BIN or PATH)")

    def _yavs(self) -> str:
        return os.environ.get("YAVS_BIN", "yavs")

    def _get_include_options(self, includes):
        raise RuntimeError("yavs is VHDL only: no include directories")

    def _get_define_options(self, defines):
        raise RuntimeError("yavs is VHDL only: no defines")

    def _get_parameter_options(self, parameters):
        return [f"-g{name}={value}" for name, value in parameters.items()]

    def _use_external_viewer(self) -> bool:
        return True

    def _waves_file(self):
        return f"{self.sim_hdl_toplevel}.fst"

    def _maps(self):
        build = r.get_abs_path(self.build_dir)
        return [f"--map={d.name}:{d}" for d in sorted(build.iterdir()) if (d / "_YAVS_LIB").exists()]

    def _lib(self, name):
        return f"{name}:{r.get_abs_path(self.build_dir) / name}"

    def _build_command(self):
        for s in self._sources + self._vhdl_sources:
            if s.tag is not r.VHDL:
                raise ValueError(f"yavs only supports VHDL. {str(s.value)!r} cannot be compiled.")
        (r.get_abs_path(self.build_dir) / self.hdl_library).mkdir(parents=True, exist_ok=True)
        args = [a.value for a in self._build_args if a.tag in (r.VHDL, None)]
        srcs = [str(s.value) for s in self._sources + self._vhdl_sources]
        # every library already in the build directory (earlier build() calls) is mapped
        return [[self._yavs(), "analyze", "--std=2008", f"--work={self._lib(self.hdl_library)}", *self._maps(), *args, *srcs]]

    def _test_command(self):
        res = []
        if self.timescale:
            unit = self.timescale[1].lstrip("1")
            res = [f"--resolution={'sec' if unit == 's' else unit}"]
        return [
            [
                *self._get_sim_cmd_prefix(),
                self._yavs(),
                "run",
                "--std=2008",
                f"--work={self._lib(self.hdl_toplevel_library)}",
                *self._maps(),
                *res,
                *self.elab_args,
                *self._get_parameter_options(self.parameters),
                *self.test_args,
                f"--vhpi={vhpi_lib()}",
                *([f"--wave={self._waves_file()}"] if self.waves or self.gui else []),
                self.sim_hdl_toplevel,
                *self.plusargs,
                *self._get_sim_cmd_suffix(),
            ]
        ]


# makes get_runner("yavs") work once this package is imported
r.SUPPORTED_RUNNERS["yavs"] = Yavs
