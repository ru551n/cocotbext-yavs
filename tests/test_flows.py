import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

design = Path(__file__).parent / "design"
yavs = os.environ.get("YAVS_BIN", "yavs")
needs_yavs = pytest.mark.skipif(shutil.which(yavs) is None, reason="yavs not found (set YAVS_BIN)")


@pytest.fixture
def work(tmp_path):
    shutil.copytree(design, tmp_path / "d")
    env = {**os.environ, "PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}"}
    return tmp_path / "d", env


def run(cmd, cwd, env):
    p = subprocess.run(cmd, cwd=cwd, env=env, text=True, capture_output=True, timeout=300)
    assert p.returncode == 0, p.stdout + p.stderr
    return p.stdout + p.stderr


def test_cli_paths():
    for flag in ("--makefile", "--vhpi-lib"):
        out = subprocess.run([sys.executable, "-m", "cocotbext.yavs", flag], text=True, capture_output=True, check=True)
        assert Path(out.stdout.strip()).is_file()


@needs_yavs
@pytest.mark.skipif(os.name == "nt" or shutil.which("make") is None, reason="needs make")
def test_makefile_flow(work):
    d, env = work
    out = run(["make"], d, env)
    assert "TESTS=2 PASS=2 FAIL=0" in out, out


@needs_yavs
def test_runner_flow(work):
    d, env = work
    out = run([sys.executable, "run_runner.py", str(d / "sim_build")], d, env)
    assert "TESTS=2 PASS=2 FAIL=0" in out, out


@needs_yavs
def test_extended_identifiers_differing_in_case(work):
    d, env = work
    out = run([sys.executable, "run_runner.py", str(d / "sim_build"), "ext", "test_ext"], d, env)
    assert "TESTS=1 PASS=1 FAIL=0" in out, out


def test_vhpi_lib_is_the_bundled_one():
    out = subprocess.run([sys.executable, "-m", "cocotbext.yavs", "--vhpi-lib"], text=True, capture_output=True, check=True)
    assert Path(out.stdout.strip()).parent.name == "_lib"
