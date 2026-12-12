"""Prove RC and stable packages differ only by the primary TOC version."""

import runpy
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

scripts = Path(__file__).parent
build = runpy.run_path(str(scripts / "package-addon.py"))
check = runpy.run_path(str(scripts / "check-package.py"))["check_package"]
source = Path(sys.argv[1])
addon = source.name
toc = f"{addon}/{addon}.toc"
with TemporaryDirectory() as directory:
    root = Path(directory)
    paths = [build["package"](source, root, version) for version in ("1.2.3-rc.1", "1.2.3")]
    for path, version in zip(paths, ("1.2.3-rc.1", "1.2.3")):
        check(path, addon, version)
    with ZipFile(paths[0]) as rc, ZipFile(paths[1]) as stable:
        assert sorted(rc.namelist()) == sorted(stable.namelist())
        for name in rc.namelist():
            original = rc.read(name)
            if name == toc:
                original = build["VERSION_LINE"].sub(lambda m: m["prefix"] + b"1.2.3", original)
            assert original == stable.read(name), name
print(f"Verified {addon} RC/stable package parity")
