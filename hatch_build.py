"""A wheel built with the Windows VHPI DLL in src/cocotbext/yavs/_lib is a platform wheel."""

from pathlib import Path

from hatchling.builders.hooks.plugin.interface import BuildHookInterface


class WindowsDll(BuildHookInterface):
    def initialize(self, version, build_data):
        if (Path(self.root) / "src/cocotbext/yavs/_lib/cocotbvhpi_yavs.dll").is_file():
            build_data["pure_python"] = False
            build_data["tag"] = "py3-none-win_amd64"
