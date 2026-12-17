"""Optional per-collection metadata and change detection. No crawls, moves or network I/O."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

sys.dont_write_bytecode = True
from notes import outside_package

SCHEMA = "organize/1"
GROUPS = ("sources", "outputs")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def unique_keys(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, f"Duplicate field or ID {k!r}.")
        result[k] = v
    return result


def load_json(raw):
    obj = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_keys)
    require(isinstance(obj, dict), "Expected a JSON object.")
    return obj


def load_state(file):
    if not file.exists():
        return dict(schema=SCHEMA, revision=0, decisions={}, sources={}, outputs={})
    obj = load_json(file.read_bytes())
    require(obj.get("schema") == SCHEMA and type(obj.get("revision")) is int
            and all(isinstance(obj.get(k), dict) for k in GROUPS),
            "Unrecognized record format. The original file is unchanged.")
    return obj


def file_digest(path):
    require(path.is_file(), f"Could not find a readable regular file at {path}.")
    before = path.stat()
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    after = path.stat()
    require((before.st_mtime_ns, before.st_size) == (after.st_mtime_ns, after.st_size),
            f"The file changed during reading. Check {path} again.")
    return digest.hexdigest()


def location(file, item):
    if "path" in item:
        path = (file.parent / item["path"]).resolve()
        require(path != file, "The collection record cannot reference itself as material.")
        return path
    return item["ref"]


def validate_item(item, group):
    require(isinstance(item, dict), "Each entry must be an object.")
    allowed = {"path", "ref", "url", "version", "label"}
    if group == "outputs":
        allowed.add("uses")
    require(not set(item) - allowed, f"Unsupported entry fields {set(item) - allowed}.")
    require(("path" in item) != ("ref" in item), "Specify either path for a local file or ref for an external item.")
    require(all(text(v) for k, v in item.items() if k != "uses"), "Entry values must be nonempty strings.")
    require("path" not in item or ("version" not in item and "url" not in item),
            "Local files are fingerprinted automatically. Only external items can specify url and version.")
    uses = item.get("uses", {})
    require(isinstance(uses, dict) and all(text(v) for v in uses.values()),
            "uses must map source IDs to location descriptions.")


def plan(old, patch):
    allowed = {"base", "title", "entry", "decisions", "forget", *GROUPS}
    require(not set(patch) - allowed, f"Unsupported fields {set(patch) - allowed}.")
    if "base" in patch:
        require(type(patch["base"]) is int and patch["base"] == old["revision"],
                "The record has changed. Read the latest revision and merge your changes.")
    new = dict(old)
    for name in ("title", "entry"):
        if name in patch:
            require(text(patch[name]), f"{name} must be a nonempty string.")
            new[name] = patch[name]
    notes = patch.get("decisions", {})
    require(isinstance(notes, dict) and all(text(v) for v in notes.values()),
            "decisions must contain short descriptions of organizing choices.")
    new["decisions"] = {**old["decisions"], **notes}
    forget = patch.get("forget", [])
    require(isinstance(forget, list) and all(text(k) for k in forget), "forget must be a list of IDs.")
    for key in forget:
        require(any(key in old[g] for g in GROUPS), f"No entry is registered for {key}.")
    for group in GROUPS:
        edits = patch.get(group, {})
        require(isinstance(edits, dict), f"{group} must map IDs to entries.")
        new[group] = {k: v for k, v in old[group].items() if k not in forget}
        for key, item in edits.items():
            require(text(key) and key not in forget, f"Invalid or conflicting ID {key}.")
            validate_item(item, group)
            new[group][key] = dict(item)
    require(not new["sources"].keys() & new["outputs"].keys(), "Sources and outputs must have distinct IDs.")
    if new.get("entry"):
        require(new["entry"] in new["outputs"], "entry must refer to a registered output ID.")
    for key, output in new["outputs"].items():
        missing = output.get("uses", {}).keys() - new["sources"].keys()
        require(not missing, f"{key} references unregistered sources {sorted(missing)}.")
    return new


def inspect(file, old, patch, save):
    new = plan(old, patch)
    report = {"base": old["revision"], "forget": patch.get("forget", []), "changes": {},
              "unverified": {}, "affected": [], "same_bytes": []}
    require(not save or "base" in patch, "Saving requires a base revision. Use 0 for a new collection.")
    require(not save or (new.get("title") and new.get("entry")), "Provide the collection title and entry ID.")
    digests = {}
    locations = {}
    for group in GROUPS:
        for key, item in new[group].items():
            submitted = key in patch.get(group, {})
            prior = old[group].get(key)
            where = location(file, item)
            if where in locations and locations[where][0] != group:
                raise ValueError(f"The same item cannot be both a source and an output ({locations[where][1]} and {key}).")
            locations[where] = (group, key)
            if save and not submitted:
                continue  # Never advance the baseline of unreviewed files.
            flags = []
            if not prior:
                flags.append("new")
            elif where != location(file, prior) or item.get("url") != prior.get("url"):
                flags.append("location")
            if "path" in item:
                try:
                    current = file_digest(where)
                except (OSError, ValueError) as exc:
                    if save:
                        raise
                    report["unverified"][key] = str(exc)
                else:
                    digests.setdefault(current, []).append(key)
                    if prior and current != prior.get("sha256"):
                        flags.append("content")
                    if save:
                        item["sha256"] = current
            elif not submitted or not item.get("version"):
                report["unverified"][key] = "No current version supplied. Verify this item on its original platform."
            elif prior and item["version"] != prior.get("version"):
                flags.append("version")
            if prior and item.get("uses") != prior.get("uses"):
                flags.append("mapping")
            if prior and item.get("label") != prior.get("label"):
                flags.append("label")
            if flags:
                report["changes"][key] = flags
    report["same_bytes"] = [keys for keys in digests.values() if len(keys) > 1]
    touched = set(report["changes"]) | set(report["unverified"])
    report["affected"] = [key for key, val in new["outputs"].items()
                          if key in touched or touched.intersection(val.get("uses", {}))]
    return new, report


def commit(file, patch):
    file.parent.mkdir(parents=True, exist_ok=True)
    lock = file.with_name(file.name + ".lock")
    with lock.open("x", encoding="utf-8") as handle:
        handle.write(str(os.getpid()))
    tmp = None
    try:
        old = load_state(file)
        new, report = inspect(file, old, patch, save=True)
        if new == old:
            return {"revision": old["revision"], "unchanged": True}
        new["revision"] += 1
        new["saved_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with NamedTemporaryFile("w", encoding="utf-8", delete=False, dir=file.parent) as out:
            tmp = Path(out.name)
            json.dump(new, out, ensure_ascii=False, indent=2)
            out.write("\n")
            out.flush()
            os.fsync(out.fileno())
        tmp.replace(file)
        return {"revision": new["revision"], "entry": new["entry"],
                "unverified": report["unverified"]}
    finally:
        if tmp:
            tmp.unlink(missing_ok=True)
        lock.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["show", "check", "save"])
    parser.add_argument("state", type=Path, help="Private record file ending in .organize.json")
    parser.add_argument("--input", help="UTF-8 JSON patch file or - for standard input")
    args = parser.parse_args()
    path = args.state.expanduser()
    require(path.name.endswith(".organize.json") and not path.is_symlink(),
            "Choose a separate *.organize.json file that is not a symbolic link.")
    path = outside_package(path)
    if args.action == "show":
        require(not args.input, "show does not accept input.")
        return load_state(path)
    patch = {}
    if args.input:
        patch = load_json(sys.stdin.buffer.read() if args.input == "-" else Path(args.input).read_bytes())
    if args.action == "save":
        return commit(path, patch)
    return inspect(path, load_state(path), patch, save=False)[1]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        print(json.dumps(main(), ensure_ascii=False, indent=2))
    except (OSError, TypeError, ValueError, KeyError, RuntimeError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
