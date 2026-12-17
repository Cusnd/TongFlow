"""Optional offline checks for Testme's sample assets. Use Playwright, PyMuPDF and XeLaTeX."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from playwright.sync_api import sync_playwright
import pymupdf

ASSETS = Path(__file__).resolve().parents[1] / "skills/testme/assets"


def check_html(folder, chromium):
    quiz = folder / "quiz.html"
    shutil.copyfile(ASSETS / quiz.name, quiz)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chromium)
        page = browser.new_page(offline=True)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(quiz.as_uri())
        for width in (1100, 345):
            page.set_viewport_size({"width": width, "height": 850})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator('input[value="2"]').check()
        answer = "Choose N > 1/ε.\nThen 1/(n+1) < ε. <em>Δ</em>"
        page.locator("textarea").fill(answer)
        draft = folder / "draft.json"
        with page.expect_download() as event:
            page.locator("#save").click()
        event.value.save_as(draft)
        payload = json.loads(draft.read_text(encoding="utf-8"))
        assert payload["answers"] == {"q1": ["2"], "q2": [answer]} and payload["kind"] == "draft"
        wrong = folder / "other.json"
        wrong.write_text(json.dumps(dict(payload, exam="other")), encoding="utf-8")
        page.reload()
        page.locator("#file").set_input_files(wrong)
        page.locator("#message").filter(has_text="Choose").wait_for()
        assert not page.locator("textarea").input_value()
        page.locator("#file").set_input_files(draft)
        page.locator("#message").filter(has_text="restored").wait_for()
        assert page.locator('input[value="2"]').is_checked() and page.locator("textarea").input_value() == answer
        with page.expect_download() as event:
            page.locator('button[type="submit"]').click()
        submission = folder / "submission.json"
        event.value.save_as(submission)
        assert json.loads(submission.read_text(encoding="utf-8")) == dict(payload, kind="answers")
        assert not errors, errors
        browser.close()
    print("PASS offline narrow and desktop HTML, draft isolation and answer round-trip")


def check_tex(folder):
    shutil.copyfile(ASSETS / "paper.tex", folder / "paper.tex")
    subprocess.run(["xelatex", "-no-shell-escape", "-halt-on-error", "-interaction=nonstopmode", "paper.tex"],
                   cwd=folder, check=True, timeout=120, stdout=subprocess.DEVNULL)
    log = (folder / "paper.log").read_text(encoding="utf-8", errors="replace")
    assert "Missing character" not in log and "Overfull " not in log
    with pymupdf.open(folder / "paper.pdf") as pdf:
        assert len(pdf) and all(abs(p.rect.width - 595.28) < 1 and abs(p.rect.height - 841.89) < 1 for p in pdf)
        assert all(page.get_text().strip() for page in pdf)
    print("PASS printable A4 paper")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chromium", help="Path to Chrome or Chromium instead of Playwright's default")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="tongflow-paper-") as tmp:
        check_html(Path(tmp), args.chromium)
        check_tex(Path(tmp))
