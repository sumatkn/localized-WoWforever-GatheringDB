"""Publish one verified install ZIP without replacing a conflicting asset."""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen


def api(path, missing_ok=False):
    request = Request(
        f"{os.environ['GITHUB_API_URL']}/repos/{os.environ['GH_REPO']}/{path}",
        headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}",
                 "Accept": "application/vnd.github+json"},
    )
    try:
        with urlopen(request, timeout=20) as response:
            return json.load(response)
    except HTTPError as error:
        if missing_ok and error.code == 404:
            return None
        raise


def action_for(release, asset_name, digest, prerelease):
    if release is None:
        return "create"
    if release["draft"] or release["prerelease"] != prerelease:
        raise ValueError("Existing release has the wrong publication stage")
    matches = [asset for asset in release["assets"] if asset["name"] == asset_name]
    if not matches:
        return "upload"
    if len(matches) == 1 and matches[0]["state"] == "uploaded" and matches[0].get("digest") == digest:
        return "verified"
    raise ValueError("Existing asset differs or has no verified digest")


def publish(asset):
    tag = os.environ["GITHUB_REF_NAME"]
    tagged_commit = api(f"commits/{quote(tag, safe='')}")["sha"]
    if tagged_commit != os.environ["GITHUB_SHA"]:
        raise ValueError(f"{tag} points to {tagged_commit}, not the built commit")
    release_path = f"releases/tags/{quote(tag, safe='')}"
    digest = "sha256:" + hashlib.sha256(asset.read_bytes()).hexdigest()
    prerelease = "-" in tag
    action = action_for(api(release_path, missing_ok=True), asset.name, digest, prerelease)
    if action == "create":
        flags = ["--prerelease"] if prerelease else []
        subprocess.run(["gh", "release", "create", tag, str(asset), "--verify-tag",
                        "--generate-notes", *flags], check=True)
    if action == "upload":
        subprocess.run(["gh", "release", "upload", tag, str(asset)], check=True)
    if action_for(api(release_path), asset.name, digest, prerelease) != "verified":
        raise ValueError("Release does not contain the expected install ZIP")
    print(f"Verified {tag} {asset.name} ({digest})")


if __name__ == "__main__":
    files = sorted(Path(sys.argv[1]).glob("*.zip"))
    if len(files) != 1:
        sys.exit("Expected one verified ZIP from the package job. Check the artifact download.")
    try:
        publish(files[0])
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
