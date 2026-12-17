"""Validate a Git checkout and build reproducible ZIPs from tracked, public files."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
SCRIPTED_SKILLS = ("teach", "organize", "eval", "testme")
SKILLS = ("trajectory", *SCRIPTED_SKILLS)


def tracked_files():
    result = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    files = set(result.decode("utf-8").strip("\0").split("\0"))
    for name in sorted(files):
        path = ROOT / name
        assert not path.is_symlink() and path.is_file(), name
        assert path.resolve().is_relative_to(ROOT), name
        assert not re.search(
            r"(^|/)(NOTE\.md|\.NOTE\.md\.lock|\.env(\..*)?|\.teach|\.test|goals|evaluations|examinations|"
            r"reports|library|reference|node_modules|__pycache__|"
            r".*\.(organize\.json(\.lock)?|db|sqlite3?.*|pem|key|pyc|zip))($|/)", name, re.I
        ), name
        if path.suffix == ".md":
            for ref in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if ref.startswith(("https://", "#")):
                    continue
                dest = (path.parent / ref.split("#")[0]).resolve()
                target = dest.relative_to(ROOT).as_posix()
                assert target in files or any(p.startswith(target + "/") for p in files), (name, ref)
    return files


def validate(files):
    plugin = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    market = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
    assert plugin["$schema"] == "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
    assert plugin["name"] == "tongflow" and plugin["license"] == "MIT"
    assert re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"])
    assert market["name"] == "tong-plugins"
    entry, = market["plugins"]
    assert entry["name"] == plugin["name"] and entry["source"] == {"source": "local", "path": "./"}
    interface = plugin["extensions"]["com.openai"]["interface"]
    assert 0 < len(interface["shortDescription"]) <= 30
    for key in ("logo", "composerIcon"):
        assert Path(interface[key]).as_posix() in files
    assert {p for p in files if p.endswith("/SKILL.md")} == {f"skills/{s}/SKILL.md" for s in SKILLS}
    for name in SKILLS:
        base = ROOT / "skills" / name
        head, meta, body = (base / "SKILL.md").read_text(encoding="utf-8").split("---", 2)
        fields = yaml.safe_load(meta)
        assert not head and body.strip() and fields["name"] == name
        assert isinstance(fields["description"], str) and fields["description"].strip()
        ui = yaml.safe_load((base / "agents/openai.yaml").read_text(encoding="utf-8"))["interface"]
        assert all(isinstance(ui[k], str) and ui[k].strip()
                   for k in ("display_name", "short_description", "default_prompt"))

    helpers = []
    for name in SCRIPTED_SKILLS:
        helper = (ROOT / "skills" / name / "scripts/notes.py").read_text(encoding="utf-8")
        assert f'SKILL = "{name}"' in helper
        helpers.append(helper.replace(f'SKILL = "{name}"', "SKILL = ..."))
    assert len(set(helpers)) == 1, "All notes.py helpers should follow the same storage rules"
    for path, names in (
        ("scripts/archive.py", SCRIPTED_SKILLS),
        ("scripts/study.py", ("organize", "eval", "testme")),
        ("references/evidence.md", ("organize", "eval", "testme")),
        ("scripts/ledger.py", ("eval", "testme")),
        ("scripts/schema.sql", ("eval", "testme")),
        ("references/archive.md", ("eval", "testme")),
        ("references/preferences.md", ("eval", "testme")),
    ):
        copies = [f"skills/{name}/{path}" for name in names]
        assert set(copies) <= files, copies
        assert len({(ROOT / p).read_bytes() for p in copies}) == 1, f"Standalone copies differ: {path}"
    return plugin["version"]


def archive(filename, members):
    path = OUT / filename
    with ZipFile(path, "w") as z:
        for dest, source in sorted(members.items()):
            info = ZipInfo(dest)
            info.create_system = 3
            info.external_attr = (0o100755 if dest.endswith(".sh") else 0o100644) << 16
            z.writestr(info, (ROOT / source).read_bytes(), compress_type=ZIP_DEFLATED)
    with ZipFile(path) as z:
        assert z.testzip() is None and sorted(z.namelist()) == sorted(members)
        for dest, source in members.items():
            assert z.read(dest) == (ROOT / source).read_bytes()
    print(f"PASS {filename} ({len(members)} files)")
    return f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {filename}\n"


def build(tag):
    files = tracked_files()
    version = validate(files)
    if tag and tag != f"v{version}":
        raise ValueError(f"Expected tag v{version}, got {tag}")
    OUT.mkdir(exist_ok=True)
    plugin = {p: p for p in files if p.startswith("skills/") or p in
              {"LICENSE", "assets/logo.svg", "plugin.json"}}
    sums = archive(f"tongflow-{version}.zip", plugin)
    for name in SKILLS:
        members = {p.removeprefix("skills/"): p for p in plugin if p.startswith(f"skills/{name}/")}
        members[f"{name}/LICENSE"] = "LICENSE"
        sums += archive(f"{name}-{version}.zip", members)
    (OUT / "SHA256SUMS").write_text(sums, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag")
    build(parser.parse_args().tag)
