"""Check a project skill file against the Git commit used for new chats."""
import argparse
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import sys


def git(repo, *args, data=None):
    return subprocess.check_output(["git", "--literal-pathspecs", "-C", str(repo), *args], input=data)


def working_file(path):
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return None
    if stat.S_ISLNK(mode):
        return b"120000", os.fsencode(os.readlink(path)), path.read_bytes()
    if stat.S_ISREG(mode):
        return (b"100755" if mode & stat.S_IXUSR else b"100644"), path.read_bytes(), None
    raise ValueError(f"Expected a file at {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, help="project repository used by OpenResearch")
    parser.add_argument("baseline", help="base Git branch or revision")
    parser.add_argument("file", type=PurePosixPath, help="skill file relative to the Git root")
    parser.add_argument("copies", type=Path, nargs="*", help="the file selected in other working copies")
    parser.add_argument("--removed", action="store_true", help="verify an intentional deletion everywhere")
    args = parser.parse_args()
    if args.file.is_absolute() or ".." in args.file.parts or not args.file.parts:
        parser.error("The file must be relative to the Git root")
    repo = Path(os.fsdecode(git(args.repo, "rev-parse", "--show-toplevel").removesuffix(b"\n")))
    commit = git(repo, "rev-parse", "--verify", "--end-of-options", args.baseline + "^{commit}").decode().strip()
    entry = git(repo, "ls-tree", "-z", "--full-tree", commit, "--", str(args.file))
    expected = None
    if entry:
        meta, name = entry.rstrip(b"\0").split(b"\t", 1)
        mode, kind, oid = meta.split()
        if kind != b"blob" or os.fsdecode(name) != str(args.file):
            raise ValueError(f"Expected one file at {args.file} in {commit}")
        target = None
        if mode == b"120000":
            query = os.fsencode(f"{commit}:{args.file}") + b"\0"
            reply = git(repo, "cat-file", "--batch-check", "--follow-symlinks", "-z", data=query)
            header = reply.partition(b"\n")[0].split()
            if len(header) != 3 or header[1] != b"blob":
                raise ValueError(f"Git cannot resolve the link {args.file} to a file in {commit}")
            target = git(repo, "cat-file", "blob", header[0].decode())
        expected = mode, git(repo, "cat-file", "blob", oid.decode()), target
    if (expected is None) != args.removed:
        state = "missing" if expected is None else "still present"
        raise ValueError(f"{args.file} is {state} in {args.baseline} ({commit})")
    for path in [repo / args.file, *args.copies]:
        if working_file(path) != expected:
            raise ValueError(f"{path} differs from {args.baseline}:{args.file} ({commit})")
    print(f"Verified {args.file} against {args.baseline} ({commit}) and all supplied copies")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
