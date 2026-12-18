"""A wheel built with a VHPI library in src/cocotbext/yavs/_lib is a platform wheel."""

import sysconfig
from pathlib import Path

from hatchling.builders.hooks.plugin.interface import BuildHookInterface


class VhpiLib(BuildHookInterface):
    def initialize(self, version, build_data):
        if any((Path(self.root) / "src/cocotbext/yavs/_lib").glob("*cocotbvhpi_yavs.*")):
            build_data["pure_python"] = False
            # linux_x86_64 here; auditwheel repair makes it manylinux
            build_data["tag"] = "py3-none-" + sysconfig.get_platform().replace("-", "_").replace(".", "_")
