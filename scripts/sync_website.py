"""Copy a committed editor release into the existing website checkout.
Dry run by default. No network, commit, push, or deployment is performed.
"""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])

def blob_sha(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("website", type=Path, help="Path to GreenKappa-Labs checkout")
    parser.add_argument("--ref", default="HEAD", help="Committed release ref")
    parser.add_argument("--apply", action="store_true", help="Write the release snapshot")
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1]
    target = args.website.resolve()
    root = Path(os.fsdecode(git(target, "rev-parse", "--show-toplevel").strip())).resolve()
    if root != target or target == source:
        parser.error("Specify the separate website repository root")
    origin = git(target, "remote", "get-url", "origin").decode().strip().lower().removesuffix(".git")
    if origin not in {"https://github.com/trevlabev/greenkappa-labs", "git@github.com:trevlabev/greenkappa-labs", "ssh://git@github.com/trevlabev/greenkappa-labs"}:
        parser.error("Website origin is not Trevlabev/GreenKappa-Labs")
    rel = "tools/kappa-motion/index.html"
    dest = target / rel
    if not dest.is_file() or dest.is_symlink() or dest.resolve() != dest:
        parser.error("Expected existing regular website snapshot")
    if git(target, "status", "--porcelain", "--", rel).strip():
        parser.error("Website snapshot has uncommitted changes")
    commit = git(source, "rev-parse", "--verify", args.ref + "^{commit}").decode().strip()
    data = git(source, "show", commit + ":index.html")
    previous = dest.read_bytes()
    if not data.startswith(b"<!doctype html>") or b"window.KappaMotion" not in data:
        parser.error("Source is not a recognized editor release")
    print("Release commit:", commit)
    print("Old blob:", blob_sha(previous))
    print("New blob:", blob_sha(data))
    if data == previous:
        print("Already identical; no changes needed.")
        return
    if not args.apply:
        print("Dry run: add --apply to write the snapshot.")
        return
    fd, temp = tempfile.mkstemp(prefix=".kappa-motion-", dir=dest.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
        os.chmod(temp, dest.stat().st_mode & 0o777)
        os.replace(temp, dest)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)
    if dest.read_bytes() != data:
        raise RuntimeError("Snapshot verification failed")
    print("Snapshot copied and verified. Review diff and publish through website PR.")

if __name__ == "__main__":
    main()
