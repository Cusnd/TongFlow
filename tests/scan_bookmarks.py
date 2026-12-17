"""Exercise scanned-book navigation on a private, synthetic image-only PDF."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import pymupdf


TOOL = Path(__file__).resolve().parents[1] / "skills/organize/scripts/bookmarks.py"


def run(*args, fail=False):
    result = subprocess.run([sys.executable, "-B", "-X", "utf8", str(TOOL), *map(str, args)],
                            capture_output=True, encoding="utf-8", timeout=30)
    assert bool(result.returncode) == fail, (args, result.stderr, result.stdout)
    response = json.loads(result.stderr if fail else result.stdout)
    if fail:
        assert response.get("error")
    return response


def make_scan(path):
    with pymupdf.open() as scan, pymupdf.open() as layout:
        for title in ("Cover", "Contents", "1. Start", "Plate", "1.1 Step", "2. Finish"):
            page = layout.new_page(width=240, height=320)
            page.insert_text((20, 45), title, fontsize=20)
            dest = scan.new_page(width=240, height=320)
            dest.insert_image(dest.rect, pixmap=page.get_pixmap())
        scan.save(str(path))


def trial(root):
    book = root / "图书 A.pdf"
    make_scan(book)
    original = run("inspect", book)
    assert original == {"sha256": hashlib.sha256(book.read_bytes()).hexdigest(), "pages": 6, "entries": []}
    preview = root / "previews"
    images = run("render", book, "--pages", "1-2,5,5", "--size", "480", "--out", preview)["images"]
    assert len(images) == 3 and pymupdf.Pixmap(images[-1]).height == 480
    run("render", book, "--pages", "2", "--out", preview, fail=True)
    run("render", book, "--pages", "1,7", "--out", preview, fail=True)
    print("PASS image-only input, explicit physical pages and preview collision checks")

    plan = root / "plan.json"
    full = root / "full.pdf"
    rows = [[1, "第一章", 3], [2, "1.1 Step", 5], [3, "Example", 5], [1, "第二章", 6]]

    def build(target, *options, source=book, entries=rows, sha=original["sha256"], fail=False):
        plan.write_text(json.dumps({"sha256": sha, "entries": entries}, ensure_ascii=False), encoding="utf-8")
        return run("write", source, "--plan", plan, "--out", target, *options, fail=fail)

    assert build(full)["levels"] == 3
    assert run("inspect", full)["entries"] == rows
    with pymupdf.open(str(book)) as before, pymupdf.open(str(full)) as after:
        assert len(before) == len(after) == 6
        for a, b in zip(before, after):
            assert not a.get_text() and not b.get_text()
            assert a.get_pixmap().samples == b.get_pixmap().samples
    short = root / "chapters.pdf"
    build(short, "--depth", 1)
    assert run("inspect", short)["entries"] == [rows[0], rows[-1]]
    custom = root / "custom.pdf"
    build(custom, entries=rows[:2] + rows[-1:])
    assert run("inspect", custom)["entries"] == rows[:2] + rows[-1:]
    print("PASS exact Unicode outline, shared destinations, insert, depth choices and unchanged pixels")

    invalid = root / "invalid.pdf"
    for bad in ([], [[2, "Orphan", 1]], [rows[0], rows[2]], [[1, " ", 1]], [[1, "A", 0]],
                [[1, "A", 7]], [[1, "A", True]], [[1, "No destination"]]):
        build(invalid, entries=bad, fail=True)
    build(invalid, "--depth", 0, fail=True)
    build(invalid, sha="wrong-edition", fail=True)
    build(book, fail=True)
    build(short, fail=True)
    other = run("inspect", full)
    build(invalid, source=full, sha=other["sha256"], fail=True)
    assert not invalid.exists()
    revised = root / "revised.pdf"
    build(revised, "--replace-existing", "--depth", 2, source=full, sha=other["sha256"])
    assert run("inspect", revised)["entries"] == [r for r in rows if r[0] <= 2]
    assert run("inspect", book) == original and run("inspect", full) == other
    print("PASS incorrect editions, invalid destinations, existing outlines and original file protection")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="organize-pdf-") as work:
        trial(Path(work))
