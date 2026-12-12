"""Validate one install ZIP against its expected addon and packaged version."""

import argparse
import re
from pathlib import Path, PurePosixPath
from zipfile import BadZipFile, ZipFile

TOC_VERSION = re.compile(r"^##\s+Version\s*:\s*(.*)$")
VERSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9.+_-]*\Z")
DEVELOPMENT_NAMES = {".git", ".github", ".gitignore", ".luacheckrc", ".pkgmeta",
                     ".release", "__pycache__", "agents.md", "tests"}


def check_package(path, addon, expected_version):
    with ZipFile(path) as archive:
        files = set()
        seen = set()
        for info in archive.infolist():
            name = info.orig_filename.rstrip("/")
            parts = name.split("/")
            if (info.orig_filename.count("\0") or "\\" in name or ":" in name
                    or parts[0] != addon or any(part in {"", ".", ".."} for part in parts)
                    or (len(parts) == 1 and not info.is_dir())):
                raise ValueError(f"unexpected archive path: {info.orig_filename!r}")
            key = name.casefold()
            if key in seen:
                raise ValueError(f"duplicate archive path: {name}")
            seen.add(key)
            if any(part.casefold() in DEVELOPMENT_NAMES for part in parts[1:]):
                raise ValueError(f"development file in install ZIP: {name}")
            if not info.is_dir():
                files.add(name)
        bad = archive.testzip()
        if bad is not None:
            raise ValueError(f"corrupt member: {bad}")
        toc_name = re.compile(rf"{re.escape(addon)}/{re.escape(addon)}(?:_[A-Za-z0-9]+)?\.toc\Z")
        tocs = sorted(name for name in files if toc_name.fullmatch(name))
        if not tocs:
            raise ValueError(f"no TOC found for {addon}")
        versions = set()
        for toc in tocs:
            declarations = []
            for row in archive.read(toc).decode("utf-8-sig").splitlines():
                line = row.strip()
                version = TOC_VERSION.fullmatch(line)
                if version:
                    declarations.append(version[1])
                if not line or line.startswith("#"):
                    continue
                entry = line.split(" [", 1)[0].replace("\\", "/")
                if "[" in entry or any(part in {"", ".", ".."} for part in entry.split("/")):
                    raise ValueError(f"{toc}: unsupported or unsafe TOC path: {entry}")
                if str(PurePosixPath(addon, entry)) not in files:
                    raise ValueError(f"{toc}: missing TOC entry: {entry}")
            if len(declarations) != 1 or not VERSION.fullmatch(declarations[0]):
                raise ValueError(f"{toc}: expected one concrete Version field")
            versions.add(declarations[0])
        if len(versions) != 1 or (expected_version is not None and versions != {expected_version}):
            raise ValueError(f"TOC versions {sorted(versions)} do not match {expected_version!r}")
        return versions.pop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--addon", required=True)
    parser.add_argument("--version", help="Exact packaged TOC version required for release builds")
    parser.add_argument("--directory", type=Path, default=Path(".release"))
    args = parser.parse_args()
    packages = sorted(args.directory.glob("*.zip"))
    if not packages:
        parser.error(f"no install ZIP found in {args.directory}")
    for package in packages:
        try:
            version = check_package(package, args.addon, args.version)
        except (BadZipFile, OSError, RuntimeError, ValueError) as error:
            parser.exit(1, f"{package}: {error}\n")
        print(f"Verified {package}: {args.addon} {version}")


if __name__ == "__main__":
    main()
