from pathlib import Path, PurePosixPath
from zipfile import ZipFile

packages = sorted(Path(".release").glob("*.zip"))
if not packages:
    raise SystemExit("No install ZIP found")

for package in packages:
    with ZipFile(package) as archive:
        members = {PurePosixPath(info.filename) for info in archive.infolist() if not info.is_dir()}
        roots = {name.parts[0] for name in members}
        if len(roots) != 1:
            raise SystemExit(f"{package}: expected one addon folder")
        addon = roots.pop()
        toc = PurePosixPath(addon, f"{addon}.toc")
        if toc not in members:
            raise SystemExit(f"{package}: missing {toc}")
        for line in archive.read(str(toc)).decode("utf-8-sig").splitlines():
            line = line.strip()
            if line.startswith("## Version:") and "@project-version@" in line:
                raise SystemExit(f"{package}: unresolved version")
            if line and not line.startswith("#"):
                entry = PurePosixPath(addon, line.replace("\\", "/"))
                if entry not in members:
                    raise SystemExit(f"{package}: missing TOC entry {entry}")
        print(f"Verified {package}")
