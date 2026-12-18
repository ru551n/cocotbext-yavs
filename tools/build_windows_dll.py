"""Build the VHPI library of the Windows wheel (MSVC tools on PATH: cl, lib, dumpbin).

  python tools/build_windows_dll.py --cocotb-src DIR --exports FILE

cocotb's VHPI sources (DIR: a checkout of the tag of the installed cocotb) are compiled without
simulator defines and linked against the installed cocotb's DLLs and an import library for
yavs.exe, made from FILE (crates/yavs-vhpi/src/exports.txt of the yavs source). The result goes to
src/cocotbext/yavs/_lib/, next to COCOTB_VERSION: the library is good for that cocotb only.
yavs.exe must keep its name: the import library binds to it.
"""

import argparse
import subprocess
import tempfile
from pathlib import Path

import cocotb
import cocotb_tools.config as cfg

ap = argparse.ArgumentParser()
ap.add_argument("--cocotb-src", type=Path, required=True)
ap.add_argument("--exports", type=Path, required=True)
a = ap.parse_args()

src, libs = a.cocotb_src.resolve(), Path(cfg.libs_dir)
share = src / "src/cocotb/share"
out = Path(__file__).resolve().parents[1] / "src/cocotbext/yavs/_lib"
out.mkdir(parents=True, exist_ok=True)


def run(cmd):
    p = subprocess.run([str(c) for c in cmd], text=True, capture_output=True)
    if p.returncode:
        raise SystemExit(f"error: {cmd[0]} failed:\n{(p.stdout + p.stderr)[-3000:]}")
    return p.stdout


with tempfile.TemporaryDirectory() as t:
    tmp = Path(t)

    def implib(name, exports):
        d = tmp / f"{name}.def"
        d.write_text(f"LIBRARY {name}\nEXPORTS\n" + "".join(f"  {e}\n" for e in exports))
        lib = tmp / f"{Path(name).stem}.lib"
        run(["lib", "/NOLOGO", "/MACHINE:X64", f"/DEF:{d}", f"/OUT:{lib}"])
        return lib

    listed = a.exports.read_text().splitlines()
    imports = [implib("yavs.exe", [x.strip() for x in listed if x.strip() and not x.startswith("#")])]
    for dll in sorted(libs.glob("*.dll")):
        # the table of `dumpbin /exports`: ordinal, hint, RVA, name
        rows = [ln.split() for ln in run(["dumpbin", "/NOLOGO", "/EXPORTS", dll]).splitlines()]
        names = [r[3] for r in rows if len(r) >= 4 and r[0].isdigit()]
        if names:
            imports.append(implib(dll.name, names))
    gpi = sorted((share / "lib/gpi/vhpi").glob("*.cpp"))
    run(["cl", "/nologo", "/std:c++17", "/EHsc", "/O2", "/LD", "/MD", "/DCOCOTBVHPI_EXPORTS", "/D__STDC_FORMAT_MACROS",
         f"/I{share / 'include'}", f"/I{src / 'src/cocotb'}", *gpi, f"/Fe{out / 'cocotbvhpi_yavs.dll'}", f"/Fo{tmp}\\",
         "/link", *imports])
(out / "COCOTB_VERSION").write_text(cocotb.__version__ + "\n")
print(f"built {out / 'cocotbvhpi_yavs.dll'} for cocotb {cocotb.__version__}")
