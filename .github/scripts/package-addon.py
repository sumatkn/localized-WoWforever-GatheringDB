"""Build a nested addon ZIP without modifying its source files."""

import argparse
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

RELEASE_VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+(?:-rc\.[1-9][0-9]*)?\Z")
VERSION_LINE = re.compile(rb"^(?P<prefix>(?:\xef\xbb\xbf)?##[ \t]+Version[ \t]*:[ \t]*)[^\r\n]+", re.M)


def package(source, output, version=None):
    addon = source.name
    toc = source / f"{addon}.toc"
    content = toc.read_bytes()
    if len(list(VERSION_LINE.finditer(content))) != 1:
        raise ValueError(f"{toc}: expected one Version field")
    if version is not None and not RELEASE_VERSION.fullmatch(version):
        raise ValueError(f"invalid release version: {version}")
    output.mkdir(parents=True, exist_ok=True)
    target = output / f"{addon}-{version or 'preview'}.zip"
    with ZipFile(target, "w", ZIP_DEFLATED) as archive:
        for path in sorted(source.rglob("*")):
            if path.is_symlink():
                raise ValueError(f"symbolic link in addon source: {path}")
            if not path.is_file():
                continue
            name = path.relative_to(source.parent).as_posix()
            if path == toc and version is not None:
                archive.writestr(name, VERSION_LINE.sub(
                    lambda match: match["prefix"] + version.encode("ascii"), content))
            else:
                archive.write(path, name)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, default=Path(".release"))
    parser.add_argument("--version")
    args = parser.parse_args()
    print(package(args.source, args.output, args.version))
