"""Exercise standalone copies, shared goals and independent assessment snapshots in a fake home."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile

SOURCE = Path(__file__).resolve().parents[1] / "skills"


def check_teaching(call, home):
    def teach(*args, **kwargs):
        return call("teach", "--home", home, *args, tool="teach", **kwargs)

    def study(*args, reader="eval", **kwargs):
        return call(reader, "--home", home, *args, tool="study", **kwargs)

    fmt = {"op": "format", "name": "Plain", "basis": "approved", "guidance": "Text"}
    question = "Why may N depend on ε?"
    teach("init", data=[fmt, {"op": "topic", "id": "seq", "name": "Sequences"},
                        {"op": "event", "kind": "question", "text": question, "topics": ["seq"]}])
    index = home / ".teach" / "learning.sqlite3"
    before = index.read_bytes()
    old = teach("export")
    assert "teachings" not in old and not teach("context", "seq")["teaching"]
    assert study("--find", "ε")["events"][0]["text"] == question
    assert study("--teaching")["teaching"] == [] and index.read_bytes() == before

    lesson = dict(op="teaching", subject="Choosing N for 1/n", topics=["seq"],
                  depth="Derived the ε bound. Mentioned uniqueness without proof.",
                  ref="turn-21", at="2026-03-21T09:05:00+02:00")
    for bad in (dict(topics=["missing"]), dict(depth=" "), dict(depth=2), dict(subject=""),
                dict(at="2026-01-01"), dict(kind="answer"), dict(supersedes=1)):
        teach("apply", data=[{**lesson, **bad}], fail=True)
    teach("apply", data=[lesson, {"op": "remove", "id": "absent"}], fail=True)
    assert teach("export") == old
    more = dict(op="teaching", subject="Quantifier order", depth="Compared two readings of the definition.")
    batch = [lesson, more]
    ids = teach("apply", "--key", "class-a", data=batch)["changes"]
    assert teach("apply", "--key", "class-a", data=batch)["replayed"]
    overview = teach("status")
    assert len(overview["recent_teaching"]) == 2 and all("depth" not in t for t in overview["recent_teaching"])
    assert overview["outline"] == ["seq Sequences [1]"]
    assert teach("find", "uniqueness", "--topics-only") == {"topics": []}
    assert teach("find", "uniqueness")["teaching"][0]["id"] == ids[0]["id"]
    assert study("--teaching", "--limit", "1")["teaching_more"]
    assert len(study("--teaching", "--limit", "1", "--offset", "1")["teaching"]) == 1
    assert "events" not in study("--teaching") and "teaching" not in study("--goals")
    assert "events" not in study() and "teaching" not in study()
    study("--find", " ", fail=True)
    assert study("--find", "quantifier")["teaching"][0]["topics"] == []
    result = teach("context", "seq", "--limit", "1")
    assert result["direct"][0]["text"] == question and result["teaching"][0]["depth"] == lesson["depth"]
    before = index.read_bytes()
    for reader in ("eval", "testme", "organize"):
        hit = study("--find", "ε", reader=reader)
        assert not hit["topics"] and hit["events"][0]["text"] == question
        assert hit["teaching"] == result["teaching"]
        assert hit["teaching"][0]["at"] == "2026-03-21T07:05:00+00:00"
        assert study("--topic", "seq", reader=reader)["teaching"] == result["teaching"]
    assert index.read_bytes() == before
    print("PASS legacy reads, transactional teaching writes and independent search below topic granularity")

    corrected = dict(op="teaching", subject=lesson["subject"], depth="Derived the ε bound only.",
                     supersedes=ids[0]["id"])
    replacement = teach("apply", data=[corrected])["changes"][0]["id"]
    assert not study("--find", "uniqueness")["teaching"]
    assert teach("find", "uniqueness")["teaching"][0]["replaced_by"] == replacement
    updated = teach("context", "seq")["teaching"]
    assert [item["id"] for item in updated] == [replacement]
    assert updated[0]["at"] == result["teaching"][0]["at"] and updated[0]["ref"] == "turn-21"
    teach("apply", data=[
        {"op": "topic", "id": "detail", "name": "Definition"},
        {"op": "retag", "entity": "teaching", "id": ids[1]["id"], "topics": ["detail"]},
    ])
    teach("apply", data=[{"op": "remove", "id": "detail"}], fail=True)
    teach("apply", data=[
        {"op": "retag", "entity": "teaching", "id": replacement, "topics": ["seq", "detail"]},
        {"op": "merge", "id": "detail", "into": "seq"},
    ])
    exported = teach("export")
    assert exported["events"] == old["events"] and exported["event_topics"] == old["event_topics"]
    assert len(exported["teachings"]) == len(exported["teaching_topics"]) == 3
    active = study("--topic", "seq")["teaching"]
    assert len(active) == 2 and all(item["topics"] == ["seq"] for item in active)
    print("PASS teaching corrections, retagging, merges and preservation of learner statements")


def trial(tmp):
    profile = tmp / "Home Δ"
    profile.mkdir()
    env = dict(os.environ, USERPROFILE=str(profile), HOME=str(profile), TONGFLOW_NOTES_DIR=str(tmp / "notes"))
    for var in ("TONGFLOW_TEST_HOME", "TEACH_HOME", "PYTHONPATH", "MY_SKILLS_HOME"):
        env.pop(var, None)
    installs = {}
    for name in ("teach", "eval", "organize", "testme"):
        installs[name] = shutil.copytree(SOURCE / name, tmp / name / "independent copy")

    def call(skill, *args, tool="archive", data=None, fail=False, **overrides):
        script = installs[skill] / "scripts" / f"{tool}.py"
        stdin = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)
        p = subprocess.run([sys.executable, "-B", "-X", "utf8", script, *args], cwd=tmp,
                           input=stdin.encode(), env={**env, **overrides}, capture_output=True, timeout=30)
        assert bool(p.returncode) == fail, (skill, args, p.stdout, p.stderr)
        if fail:
            assert b"Traceback" not in p.stderr and p.stderr, p.stderr
            return
        return json.loads(p.stdout)

    def save(item, skill="testme", **kw):
        return call(skill, "save", "--input", "-", data=item, **kw)

    check_teaching(call, profile / "Teaching only")

    def concurrent(*actions):
        with ThreadPoolExecutor(max_workers=4) as pool:
            return list(pool.map(lambda f: f(), actions))

    default = profile / "Documents" / "Codex" / "Test"
    study = profile / "Study π"
    home = profile / "评估 Δ"
    assert not call("eval", "status")["initialized"] and not default.exists()
    assert not call("testme", tool="study")["initialized"] and not (profile / "Documents").exists()
    call("eval", "--home", "relative", "init", fail=True)
    call("eval", "--home", installs["eval"] / "private", "init", fail=True)
    call("testme", "init", "--location", home)
    for skill in installs:
        assert Path(call(skill, "status")["home"]) == home
    other = profile / "other"
    assert Path(call("eval", "status", TONGFLOW_TEST_HOME=str(other))["home"]) == other
    assert call("testme", "--home", home, "status", TONGFLOW_TEST_HOME=str(other))["initialized"]
    assert not other.exists()
    concurrent(*(lambda: call("eval", "--home", tmp / "shared", "init") for _ in range(4)))
    print("PASS independent installs, location precedence and concurrent initialization")

    call("teach", "init", "--location", study, "--reference", "default", tool="teach", data=[
        {"op": "format", "name": "Plain", "basis": "approved", "guidance": "Text"},
        {"op": "topic", "id": "alpha", "name": "Limits", "aliases": ["Boundary"]},
        {"op": "topic", "id": "beta", "name": "Series"},
        {"op": "link", "src": "beta", "kind": "prerequisite", "dst": "alpha"},
        {"op": "event", "kind": "question", "topics": ["alpha"], "text": "old"},
        {"op": "event", "kind": "correction", "topics": ["alpha"], "text": "new", "supersedes": 1},
        {"op": "event", "kind": "preference", "topics": ["alpha"], "text": "private-pref"},
        {"op": "event", "kind": "goal", "topics": [], "text": "old goal"},
        {"op": "event", "kind": "reasoning", "topics": ["beta", "alpha"], "text": "Δ"},
    ])
    (study / "reference" / "book.txt").write_bytes(b"private-reference")
    (study / "library" / "sheet.txt").write_bytes(b"private-lesson")
    call("teach", "apply", tool="teach", data=[
        {"op": "artifact", "id": "a", "path": "sheet.txt", "title": "Sheet", "format": "Plain",
         "topics": ["alpha"], "events": [2]}])
    original = {p: p.read_bytes() for p in study.rglob("*") if p.is_file()}
    call("testme", "--home", study / "library", "init", fail=True)
    assert not (study / "library" / ".test").exists()
    for skill in ("eval", "testme", "organize"):
        info = call(skill, "--find", "boundary", tool="study")
        assert info["topics"][0]["id"] == "alpha" and Path(info["reference"]["path"]) == study / "reference"
        assert call(skill, "--goals", tool="study")["events"][0]["text"] == "old goal"
        info = call(skill, "--topic", "alpha", "--topic", "beta", tool="study")
        assert {e["text"] for e in info["events"]} == {"new", "Δ"} and len(info["events"]) == 2
        assert len(info["relations"]) == 1 and info["artifacts"][0]["path"] == "sheet.txt"
        assert "private-" not in str(info)
    assert call("organize", "--topic", "alpha", "--limit", "1", tool="study")["events_more"]
    call("eval", "--topic", "absent", tool="study", fail=True)
    assert call("eval", "status")["goals"] == []
    print("PASS read-only Teach discovery, aliases, supersession, scoping and no inferred goals")

    initial = "# Proofs\r\n\r\nProve every step. ε\r\n"
    goal = call("eval", "put-goal", "proof", "--expect", "missing", "--input", "-", data=initial)
    path = Path(goal["path"])
    assert path.read_bytes() == initial.encode() and call("teach", "goal", "proof")["text"] == initial
    other_goal = call("eval", "put-goal", "quick", "--expect", "missing", "--input", "-", data="Basics")
    path.write_bytes(b"# Edited by the learner\n")
    call("eval", "delete-goal", "proof", "--expect", goal["revision"], fail=True)
    edited = call("testme", "goal", "proof")
    assert "Edited" in edited["text"] and edited["revision"] != goal["revision"]
    call("eval", "put-goal", "../escape", "--expect", "missing", "--input", "-", data="x", fail=True)
    call("testme", "put-goal", "proof", "--expect", edited["revision"], "--state", "paused", fail=True)
    call("organize", "init", fail=True)
    call("teach", "history", fail=True)

    shared = dict(goals={"proof": edited["revision"], "quick": other_goal["revision"]},
                  topics={"alpha": "Limits"})
    review = dict(shared, id="review", kind="eval", title="Review", text="Missing examples of series",
                  coverage={"alpha": {"scope": "Definition", "events": [2]}})
    paper = home / "examinations" / "test.md"
    paper.write_bytes(b"Question")
    exam = dict(shared, id="paper", kind="exam", title="Independent proof", points={"a": 2, "b": 0.5},
                files={"paper": "examinations/test.md"}, rubric="private-key")
    r, p, repeat = concurrent(lambda: save(review, "eval"), lambda: save(exam), lambda: save(exam))
    assert p == repeat and r["kind"] == "eval" and "totals" not in r
    assert len(call("organize", "history")["records"]) == 2
    save(dict(exam, title="collision"), fail=True)
    save(dict(exam, id="missing", files={"key": "missing.md"}), fail=True)
    save(dict(exam, id="outside", files={"key": "../outside"}), fail=True)
    save(dict(exam, id="root", files={"key": "."}), fail=True)
    save(dict(exam, id="bad-time", at=5), fail=True)
    save(dict(exam, id="twice", files={"paper": "examinations/test.md", "key": "examinations/test.md"}), fail=True)
    save(dict(review, id="err", scores={}), "eval", fail=True)
    save(dict(exam, id="invalid"), "eval", fail=True)
    print("PASS user edits and simultaneous evaluation, test, idempotent retry and rejected collisions")

    g = call("eval", "put-goal", "proof", "--expect", edited["revision"], "--state", "paused")
    g = call("eval", "put-goal", "proof", "--expect", g["revision"], "--state", "active",
             "--input", "-", data="# Revised\n")
    save(dict(review, id="stale"), "eval", fail=True)
    call("eval", "delete-goal", "proof", "--expect", g["revision"])
    assert not path.exists() and call("eval", "status")["goals"] == [
        {k: v for k, v in other_goal.items() if k != "text"}]
    assert call("eval", "goal", "proof", "--revision", edited["revision"])["text"] == edited["text"]
    assert call("eval", "goal", "proof", "--revision", goal["revision"])["text"] == initial
    assert len(call("eval", "goal", "proof", "--history")) == 4
    assert save(review, "eval") == r
    print("PASS state and text revisions, stale writes, goal retirement and preserved snapshots")

    submission = dict(id="try", kind="attempt", parent="paper", title="First", text="ε\nMy proof.")
    assert save(submission)["goals"] == shared["goals"]
    assert save(dict(submission, id="again", title="Retake"))["parent"] == "paper"
    grade = dict(id="grade", kind="grade", title="Initial", parent="try", text="See my notes",
                 scores={"a": 1.5, "b": None})
    for scores in ({"a": 2}, {"a": -1, "b": 0}, {"a": 2.1, "b": 0}, {"a": True, "b": 0}):
        save(dict(grade, scores=scores), fail=True)
    for parent in (None, "paper", "absent"):
        save(dict(grade, parent=parent), fail=True)
    save(dict(grade, points={"a": 8, "b": 2}), fail=True)
    first = save(grade)
    assert first["totals"] == {"earned": "1.5", "available": "2.5", "assessed": "2", "unassessed": ["b"]}
    second = save(dict(grade, id="regrade", scores={"a": 2, "b": 0}, reason="Reviewed the proof"))
    assert second["totals"]["assessed"] == "2.5" and second["totals"]["unassessed"] == []
    assert call("organize", "show", "grade") == first and call("testme", "show", "try")["text"] == submission["text"]
    result = call("organize", "history", "--parent", "try", "--kind", "grade", "--topic", "alpha", "--goal", "proof")
    assert [v["id"] for v in result["records"]] == ["regrade", "grade"]
    assert "private-key" not in str(call("organize", "history"))
    assert call("eval", "history", "--limit", "1")["more"]
    assert call("organize", "show", "review") == r
    assert call("organize", "check", "paper") == {"paper": "unchanged"}
    paper.write_bytes(b"Adapted by learner")
    assert call("testme", "check", "paper") == {"paper": "changed"}
    assert save(exam) == p and paper.read_bytes() == b"Adapted by learner"
    paper.unlink()
    assert "unavailable" in call("organize", "check", "paper")["paper"]
    raw = dict(id="outside", kind="attempt", title="External", text="Independent answer.")
    save(raw)
    save(dict(id="feedback", kind="grade", title="Comments", parent="outside", text="A valid alternative."))
    assert len(call("testme", "export")["records"]) == 8
    assert original == {p: p.read_bytes() for p in study.rglob("*") if p.is_file()}
    print("PASS partial marks, retakes, regrading, outside submissions and untouched original evidence")

    future = tmp / "future"
    index = future / ".test" / "index.sqlite3"
    index.parent.mkdir(parents=True)
    db = sqlite3.connect(index)
    db.execute("PRAGMA user_version=999")
    db.close()
    before = index.read_bytes()
    call("eval", "init", "--location", future, fail=True)
    call("testme", "--home", future, "save", "--input", "-", data=raw, fail=True)
    assert before == index.read_bytes() and Path(call("eval", "status")["home"]) == home
    call("eval", "init", "--location", "default")
    assert Path(call("organize", "status")["home"]) == default
    assert call("testme", "--home", home, "show", "grade") == first
    print("PASS location switching and future index protection")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="tongflow-") as temp:
        trial(Path(temp).resolve())
