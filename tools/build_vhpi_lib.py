"""Build the VHPI library of the wheel: libcocotbvhpi_yavs.so (Linux) or cocotbvhpi_yavs.dll (Windows).

  python tools/build_vhpi_lib.py --cocotb-src DIR [--exports FILE]

cocotb's VHPI sources (DIR: a checkout of the tag of the installed cocotb) are compiled without
simulator defines and linked against the libraries of the installed cocotb. The result goes to
src/cocotbext/yavs/_lib/, next to COCOTB_VERSION: the library is good for that cocotb only.

Linux (c++): the library finds cocotb's libgpi through an rpath relative to site-packages, so it
needs no LD_LIBRARY_PATH. Windows (MSVC tools on PATH: cl, lib, dumpbin): --exports FILE
(crates/yavs-vhpi/src/exports.txt of the yavs source) is required: an import library for yavs.exe,
which must keep its name, is made from it, and one for each DLL of cocotb.
"""

import argparse
import os
import subprocess
import tempfile
from pathlib import Path

import cocotb
import cocotb_tools.config as cfg

ap = argparse.ArgumentParser()
ap.add_argument("--cocotb-src", type=Path, required=True)
ap.add_argument("--exports", type=Path)
a = ap.parse_args()
WINDOWS = os.name == "nt"
if WINDOWS and not a.exports:
    raise SystemExit("error: --exports is required on Windows")

src, libs = a.cocotb_src.resolve(), Path(cfg.libs_dir)
share = src / "src/cocotb/share"
out = Path(__file__).resolve().parents[1] / "src/cocotbext/yavs/_lib"
out.mkdir(parents=True, exist_ok=True)


def run(cmd):
    p = subprocess.run([str(c) for c in cmd], text=True, capture_output=True)
    if p.returncode:
        raise SystemExit(f"error: {cmd[0]} failed:\n{(p.stdout + p.stderr)[-3000:]}")
    return p.stdout


gpi = sorted((share / "lib/gpi/vhpi").glob("*.cpp"))
if not WINDOWS:
    lib = out / "libcocotbvhpi_yavs.so"
    # the libstdc++ string ABI must be that of cocotb's libgpi (its wheels differ: the x86_64 one
    # has the old ABI, GpiObjHdl::initialise(std::string const&, ...) is mangled with `Ss`)
    old_abi = b"_ZN9GpiObjHdl10initialiseERKSsS1_" in (libs / "libgpi.so").read_bytes()
    run([os.environ.get("CXX", "c++"), "-std=c++11", "-O2", "-shared", "-fPIC", "-DCOCOTBVHPI_EXPORTS", "-D__STDC_FORMAT_MACROS",
         f"-D_GLIBCXX_USE_CXX11_ABI={0 if old_abi else 1}", f"-I{share / 'include'}", f"-I{src / 'src/cocotb'}", *gpi,
         "-o", lib, f"-L{libs}", "-lgpi", "-Wl,-rpath,$ORIGIN/../../../cocotb/libs"])
else:
    lib = out / "cocotbvhpi_yavs.dll"
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)

        def implib(name, exports):
            d = tmp / f"{name}.def"
            d.write_text(f"LIBRARY {name}\nEXPORTS\n" + "".join(f"  {e}\n" for e in exports))
            res = tmp / f"{Path(name).stem}.lib"
            run(["lib", "/NOLOGO", "/MACHINE:X64", f"/DEF:{d}", f"/OUT:{res}"])
            return res

        listed = a.exports.read_text().splitlines()
        imports = [implib("yavs.exe", [x.strip() for x in listed if x.strip() and not x.startswith("#")])]
        for dll in sorted(libs.glob("*.dll")):
            # the table of `dumpbin /exports`: ordinal, hint, RVA, name
            rows = [ln.split() for ln in run(["dumpbin", "/NOLOGO", "/EXPORTS", dll]).splitlines()]
            names = [r[3] for r in rows if len(r) >= 4 and r[0].isdigit()]
            if names:
                imports.append(implib(dll.name, names))
        run(["cl", "/nologo", "/std:c++17", "/EHsc", "/O2", "/LD", "/MD", "/DCOCOTBVHPI_EXPORTS", "/D__STDC_FORMAT_MACROS",
             f"/I{share / 'include'}", f"/I{src / 'src/cocotb'}", *gpi, f"/Fe{lib}", f"/Fo{tmp}\\",
             "/link", *imports])
(out / "COCOTB_VERSION").write_text(cocotb.__version__ + "\n")
print(f"built {lib} for cocotb {cocotb.__version__}")
