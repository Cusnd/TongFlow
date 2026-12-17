"""Run with Python 3.10+. All edits use an isolated mock home and original script copies."""
import os
import json
import sqlite3
import hashlib
from pathlib import Path
import sys
import tempfile
import shutil
import subprocess

SOURCE = Path(__file__).resolve().parents[1] / "skills"


def trial(root):
    profile = root / "Zoë Documents"
    profile.mkdir()
    env = dict(os.environ, HOME=str(profile), USERPROFILE=str(profile), PYTHONDONTWRITEBYTECODE="1")
    for var in ("TONGFLOW_NOTES_DIR", "MY_SKILLS_HOME", "TEACH_HOME", "TONGFLOW_TEST_HOME",
                "MY_SKILLS_PYTHON", "PYTHONPATH"):
        env.pop(var, None)
    base = profile / ".config" / "tongflow"
    env["TEACH_HOME"] = str(profile / "Study Data Δ")
    installs = {}

    def install(skill, path):
        dest = root / path
        shutil.copytree(SOURCE / skill, dest)
        installs[skill] = dest

    def call(skill, tool, *args, data="", error=False, **overrides):
        script = installs[skill] / "scripts" / (tool + ".py")
        if not isinstance(data, str):
            data = json.dumps(data, ensure_ascii=False)
        run = subprocess.run([sys.executable, "-B", "-X", "utf8", str(script), *args],
                             input=data, cwd=root, env={**env, **overrides}, encoding="utf-8",
                             capture_output=True, timeout=20)
        assert bool(run.returncode) == error, (args, run.returncode, run.stderr[:256])
        return json.loads(run.stderr if error else run.stdout)

    def notes(name, *args, **kwargs):
        return call(name, "notes", *args, **kwargs)

    install("teach", "host A/lessons-π")
    result = notes("teach", "show")
    assert not base.exists() and result["skill"]["revision"] == "missing"
    assert Path(result["skill"]["path"]) == base/"teach"/"NOTE.md"
    legacy = base.parent / "my-skills"
    (legacy / "organize").mkdir(parents=True)
    old_note = legacy / "organize" / "NOTE.md"
    old_note.write_text("Previous preference", encoding="utf-8")
    assert Path(notes("teach", "paths")["skill"]["path"]) == legacy/"teach"/"NOTE.md"
    assert not base.exists()
    for skill in ("eval", "testme"):
        install(skill, "host C/" + skill + "-standalone")
        assert Path(notes(skill, "paths")["skill"]["path"]) == legacy/skill/"NOTE.md"
    base.mkdir()
    notes("teach", "init", "--scope", "both")
    assert not (base / "organize").exists()
    s = base/"teach"/"NOTE.md"
    md = "# Study notes\r\n\r\nKeep my examples. 🐦\r\n".encode("utf-8")
    s.write_bytes(md)
    (base/"NOTE.md").write_text("Use my language.", encoding="utf-8")
    rev = notes("teach", "show")["skill"]["revision"]
    s.write_bytes(md + b"\n")
    notes("teach", "write", "--input", "-", "--expect", rev, data="stale", error=True)
    notes("teach", "init", "--scope", "both")
    assert s.read_bytes() == md+b"\n"
    print("PASS read-only defaults, manual edits, concurrent change detection, non-overwriting init")

    install("organize", "host B/plugin-1.0/skills/organize")
    r = notes("organize", "show")
    assert r["global"]["text"] == "Use my language." and not r["skill"]["exists"]
    for name in ("eval", "testme"):
        assert notes(name, "show")["global"]["text"] == "Use my language."
        notes(name, "write", "--expect", "missing", "--input", "-", data=f"Only for {name}")
        assert notes(name, "show")["skill"]["text"] == f"Only for {name}"
    r = notes("organize", "show", TONGFLOW_NOTES_DIR=str(legacy), MY_SKILLS_HOME=str(base))
    assert r["skill"]["text"] == "Previous preference" and not r["global"]["exists"]
    notes("teach", "paths", TONGFLOW_NOTES_DIR="relative", error=True)
    assert old_note.read_text(encoding="utf-8") == "Previous preference"
    print("PASS shared legacy directory, new directory precedence, no implicit migration")
    notes("organize", "write", "--expect", "missing", "--input", "-", data="Keep source links.")
    assert notes("organize", "show")["skill"]["text"] == "Keep source links."
    assert notes("teach", "show")["skill"]["text"].encode("utf-8") == md+b"\n"
    other = str(profile / "second config")
    assert not notes("teach", "show", MY_SKILLS_HOME=other)["global"]["exists"]
    notes("teach", "init", MY_SKILLS_HOME=other)
    assert (Path(other)/"teach"/"NOTE.md").exists()
    assert not (Path(other)/"NOTE.md").exists()
    notes("teach", "init", MY_SKILLS_HOME=str(installs["teach"]/"local"), error=True)
    notes("teach", "init", MY_SKILLS_HOME="relative", error=True)
    print("PASS shared global, private per-skill notes, root override, package write guard")

    call("teach", "teach", "init", data=[
        {"op":"format","name":"Plain text","basis":"approved","guidance":"Use plain text."},
        {"op":"topic","id":"alpha","name":"Limits"},
        {"op":"event","kind":"question","topics":["alpha"],"text":"Why does Δx approach zero?"},
        {"op":"event","kind":"preference","topics":[],"text":"Old preference"}])
    call("teach", "teach", "init", data=[], TEACH_HOME=str(installs["teach"]), error=True)
    library = Path(env["TEACH_HOME"])/"library"
    (library/"a.md").write_bytes(md)
    call("teach", "teach", "apply",data=[
        {"op":"artifact","id":"a","path":"a.md","title":"Exercises","topics":["alpha"],
         "format":"Plain text","events":[1]}])
    ledger = profile/"demo.organize.json"
    (profile/"home.md").write_text("Index",encoding="utf-8")
    call("organize","collection","save",str(ledger),"--input","-",data={
        "title":"Collection","entry":"page","base":0,
        "sources":{"doc":{"path":str(library/"a.md")}},
        "outputs":{"page":{"path":"home.md","uses":{"doc":"Source"}}}})
    call("organize","collection","save",str(installs["organize"]/"x.organize.json"),
         "--input","-",data={"base":0,"title":"X","entry":"p","outputs":{"p":{"ref":"abc"}}},error=True)

    def fingerprints():
        return {str(p.relative_to(profile)):hashlib.sha256(p.read_bytes()).hexdigest()
                for p in profile.rglob("*") if p.is_file()}

    before = fingerprints()
    for name in ("teach", "organize", "eval", "testme"):
        dest = installs[name]
        shutil.copytree(SOURCE / name, dest, dirs_exist_ok=True)
        notes(name,"init","--scope","both")
        assert fingerprints() == before
        install(name, "other platform/2.0/" + name + "-alias")
    assert notes("teach","show")["skill"]["text"].encode("utf-8") == md+b"\n"
    assert notes("organize","show")["skill"]["text"] == "Keep source links."
    assert call("teach","teach","context","alpha")["artifacts"][0]["events"] == [1]
    assert not call("organize","collection","check",str(ledger))["affected"]
    assert fingerprints() == before
    print("PASS update and fresh paths leave all personal data byte-identical")

    def teach(*args, **kwargs):
        return call("teach", "teach", *args, **kwargs)

    # Existing libraries may already contain a folder named reference. Never opt in by discovery.
    home = library.parent
    db_file = home / ".teach" / "learning.sqlite3"
    original_db = db_file.read_bytes()
    refs = home / "reference"
    refs.mkdir()
    sample = refs / "Synthetic reference Ω.pdf"
    sample.write_bytes(b"private-source-marker")
    before = fingerprints()
    assert teach("status")["reference"]["mode"] == "unset"
    assert fingerprints() == before
    active = teach("reference", "default")["reference"]
    assert active == {"mode": "default", "path": str(refs), "available": True}
    for args in [("status",), ("context", "alpha"), ("find", "private-source-marker"), ("export",)]:
        result = teach(*args)
        if args[0] in ("status", "context"):
            assert result["reference"] == active
        assert sample.name not in str(result) and "private-source-marker" not in str(result)
    for bad in ["relative", str(library), str(library / "subdir"), str(home), str(home / ".teach"),
                str(installs["teach"] / "private"), str(sample)]:
        teach("reference", bad, error=True)
    assert teach("reference")["reference"] == active
    assert not (library / "subdir").exists()
    external = profile / "External 资料"
    teach("reference", str(external))
    assert external.is_dir() and not list(external.iterdir())
    external.rmdir()
    missing = teach("status")["reference"]
    assert missing == {"mode": "custom", "path": str(external), "available": False}
    assert not external.exists()
    teach("reference", "none")
    assert teach("status")["reference"] == {"mode": "none", "path": None, "available": False}
    assert db_file.read_bytes() == original_db and sample.read_bytes() == b"private-source-marker"
    print("PASS reference changes preserve the database and original files, with metadata-only queries")

    formats = [{"op":"format", "name":"Text", "basis":"approved", "guidance":"Use text."}]
    for mode, choice in [("default", "default"), ("none", "none"), ("custom", str(refs))]:
        separate = profile / f"Study {mode}"
        args = ("--home", str(separate))
        assert not teach(*args, "status")["initialized"] and not separate.exists()
        created = teach(*args, "init", "--reference", choice, data=formats)
        current = teach(*args, "status")["reference"]
        assert current == created["reference"] and current["mode"] == mode
        assert (separate / "reference").is_dir() == (mode == "default")
        if mode != "none":
            assert Path(current["path"]) == (refs if mode == "custom" else separate / "reference")
            assert current["available"]
    invalid = profile / "Invalid"
    for blocked in (invalid / "library", sample / "not-a-directory"):
        teach("--home", str(invalid), "init", "--reference", str(blocked), data=formats, error=True)
        assert not teach("--home", str(invalid), "status")["initialized"]
    assert not (invalid / ".teach" / "reference.json").exists()
    assert sample.read_bytes() == b"private-source-marker"
    print("PASS independent default, custom and disabled reference choices at initialization")

    notes("teach","clear","--expect",notes("teach","show")["skill"]["revision"])
    assert not notes("teach","show")["skill"]["text"]
    c = call("teach","teach","context","alpha")
    assert "Old preference" not in str(c) and c["direct"][0]["text"] == "Why does Δx approach zero?"
    assert call("teach","teach","legacy-preferences")["historical_only"][0]["text"] == "Old preference"
    assert notes("organize","show")["skill"]["text"] == "Keep source links."
    print("PASS clearing personal preferences does not revive old evidence or affect another skill")

    future = profile/"future"/".teach"
    future.mkdir(parents=True)
    with sqlite3.connect(future/"learning.sqlite3") as db:
        db.execute("PRAGMA user_version=999")
    db.close()
    new_state = profile/"future.organize.json"
    new_state.write_text('{"schema":"organize/999"}',encoding="utf-8")
    before = fingerprints()
    call("teach", "teach", "apply", data=[{"op":"topic","id":"oops","name":"x"}],
         TEACH_HOME=str(future.parent),error=True)
    teach("reference", "default", TEACH_HOME=str(future.parent), error=True)
    call("organize","collection","save",str(new_state),"--input","-",data={"base":0},error=True)
    assert fingerprints() == before
    print("PASS unknown data versions are not overwritten")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="personal-skills-") as tmp:
        trial(Path(tmp).resolve())
