"""Read both personal Notes or edit one explicitly. No database or network dependency."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

SKILL = "organize"  # Keep this stable across versioned, renamed or namespaced installations.
PACKAGE = Path(__file__).resolve().parents[1]


def outside_package(path):
    target = path.resolve()
    if target.is_relative_to(PACKAGE) or any(
        folder.name in ("teach", "organize", "eval", "testme") and (folder / "SKILL.md").is_file()
        for folder in (target, *target.parents)
    ):
        raise ValueError("Choose a private location outside the installed skill folders")
    return target


def note_directory():
    for key in ("TONGFLOW_NOTES_DIR", "MY_SKILLS_HOME"):
        if os.environ.get(key):
            path = Path(os.environ[key]).expanduser()
            if not path.is_absolute():
                raise ValueError(f"{key} must be absolute")
            return path

    config = Path.home() / ".config"
    current, legacy = config / "tongflow", config / "my-skills"
    # Pick a single root for all skills. Never merge or restore individual Notes.
    if not current.exists() and any(
        (legacy / folder / "NOTE.md").is_file() for folder in ("", "teach", "organize")
    ):
        return legacy
    return current


def note_path(scope):
    base = note_directory()
    file = (base if scope == "global" else base / SKILL) / "NOTE.md"
    if file.is_symlink():
        raise ValueError("Use MY_SKILLS_HOME for a custom folder instead of a NOTE.md symlink")
    return outside_package(file)


def snapshot(path, with_text=False):
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        data = None
    info = {"path": str(path), "exists": data is not None,
            "revision": "missing" if data is None else hashlib.sha256(data).hexdigest()}
    if with_text:
        info["text"] = "" if data is None else data.decode("utf-8-sig")
    return info


def create(path, data):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as out:
        out.write(data)
        out.flush()
        os.fsync(out.fileno())


def write(path, expected, data):
    data.decode("utf-8-sig")  # Validate input without normalizing Markdown whitespace.
    if not data.strip() and expected != "missing":
        raise ValueError("Use clear to explicitly empty a Note")
    return replace(path, expected, data)


def replace(path, expected, data):
    if expected == "missing":
        create(path, data)
        return snapshot(path)
    lock = path.with_name(".NOTE.md.lock")
    with lock.open("x", encoding="utf-8") as handle:
        handle.write(str(os.getpid()))
    tmp = None
    try:
        before = snapshot(path)
        if before["revision"] != expected:
            raise ValueError("Note changed. Re-read and reconcile the user's edits.")
        if hashlib.sha256(data).hexdigest() == expected:
            return before
        with NamedTemporaryFile(dir=path.parent, delete=False) as out:
            tmp = Path(out.name)
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        if snapshot(path)["revision"] != expected:
            raise ValueError("Note changed while writing. Re-read before retrying.")
        tmp.replace(path)
        return snapshot(path)
    finally:
        if tmp:
            tmp.unlink(missing_ok=True)
        lock.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(required=True, dest="action")
    for action in ("show", "paths", "init", "write", "clear"):
        p = actions.add_parser(action)
        edit = action in ("write", "clear")
        p.add_argument("--scope", choices=("skill", "global") if edit else ("skill", "global", "both"),
                       default="skill" if edit or action == "init" else "both")
        if edit:
            p.add_argument("--expect", required=True, help="revision from show, or missing for a new Note")
        if action == "write":
            p.add_argument("--input", required=True, help="complete UTF-8 Markdown file, or - for stdin")
    args = parser.parse_args()
    scopes = ("global", "skill") if args.scope == "both" else (args.scope,)
    result = {"skill_id": SKILL}
    for scope in scopes:
        path = note_path(scope)
        if args.action == "init":
            try:
                create(path, b"")
            except FileExistsError:
                if not path.is_file():
                    raise
        if args.action == "write":
            data = sys.stdin.buffer.read() if args.input == "-" else Path(args.input).read_bytes()
            result[scope] = write(path, args.expect, data)
        elif args.action == "clear":
            if args.expect == "missing":
                raise ValueError("Note does not exist")
            result[scope] = replace(path, args.expect, b"")
        else:
            result[scope] = snapshot(path, args.action == "show")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        print(json.dumps(main(), ensure_ascii=False))
    except (ValueError, OSError, RuntimeError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
