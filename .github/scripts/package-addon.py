import os
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

source = Path("LocalizedGatheringDB")
toc = source / "LocalizedGatheringDB.toc"
contents = toc.read_text(encoding="utf-8-sig")
version = "preview"
if os.environ["GITHUB_EVENT_NAME"] == "push" and os.environ["GITHUB_REF_TYPE"] == "tag":
    version = os.environ["GITHUB_REF_NAME"][1:]
    if f"## Version: {version}" not in contents.splitlines():
        raise SystemExit(f"Release tag does not match the TOC version {version}")
output = Path(".release")
output.mkdir()
with ZipFile(output / f"LocalizedGatheringDB-{version}.zip", "w", ZIP_DEFLATED) as archive:
    for file in sorted(source.rglob("*")):
        if file.is_file():
            archive.write(file, file.as_posix())
