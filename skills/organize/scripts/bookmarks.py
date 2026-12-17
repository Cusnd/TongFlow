"""Render named pages for visual reading and apply a verified outline to a new PDF."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def page_numbers(spec, count):
    numbers = {}
    for part in spec.split(","):
        first, sep, last = part.partition("-")
        start = int(first)
        stop = int(last) if sep else start
        if not 1 <= start <= stop <= count:
            raise ValueError(f"Use ascending PDF page ranges between 1 and {count}.")
        numbers.update(dict.fromkeys(range(start, stop + 1)))
    return list(numbers)


def render(doc, args):
    pages = page_numbers(args.pages, len(doc))
    if not 1 <= args.size <= 8192:
        raise ValueError("Choose an image long edge between 1 and 8192 pixels.")
    args.out.mkdir(parents=True, exist_ok=True)
    files = [args.out / f"page-{n:05d}.png" for n in pages]
    if any(p.exists() or p.is_symlink() for p in files):
        raise FileExistsError("Preview already exists. Choose a fresh output folder.")
    for n, path in zip(pages, files):
        page = doc[n - 1]
        scale = args.size / max(page.rect.width, page.rect.height)
        image = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False)
        with path.open("xb") as output:
            output.write(image.tobytes("png"))
    return {"images": [str(p) for p in files]}


def outline(plan, pages, depth):
    entries = plan.get("entries")
    if not isinstance(entries, list) or not entries:
        raise ValueError("Provide a nonempty list of [level, title, PDF page] rows.")
    if depth is not None and depth < 1:
        raise ValueError("Depth must be positive.")
    result = []
    previous = 0
    for index, row in enumerate(entries, 1):
        if not isinstance(row, list) or len(row) != 3:
            raise ValueError(f"Row {index} must contain level, title and PDF page.")
        level, title, number = row
        if type(level) is not int or not 1 <= level <= previous + 1:
            raise ValueError(f"Invalid hierarchy at row {index}. Start at level 1 and skip no levels.")
        if not isinstance(title, str) or not title.strip() or "\0" in title:
            raise ValueError(f"Invalid title at row {index}.")
        if type(number) is not int or not 1 <= number <= pages:
            raise ValueError(f"Row {index} needs a physical PDF page from 1 to {pages}.")
        if depth is None or level <= depth:
            result.append(row)
        previous = level
    return result


def write(doc, args):
    if args.out.suffix.lower() != ".pdf":
        raise ValueError("Choose a new .pdf output file.")
    if args.out.exists() or args.out.is_symlink():
        raise FileExistsError("Output exists. Choose a new file and keep the source intact.")
    if doc.get_sigflags() > 0 or not (doc.permissions & pymupdf.PDF_PERM_MODIFY):
        raise ValueError("Signature flags or edit restrictions found. Leave this PDF unchanged.")
    if doc.get_toc() and not args.replace_existing:
        raise ValueError("Bookmarks already exist. Inspect them before requesting a rebuild.")
    plan = json.loads(args.plan.read_text(encoding="utf-8-sig"))
    if not isinstance(plan, dict) or plan.get("sha256") != digest(args.pdf):
        raise ValueError("This plan does not match the source PDF. Check the edition and page mapping.")
    entries = outline(plan, len(doc), args.depth)
    doc.set_toc(entries, collapse=1)
    doc.set_pagemode("UseOutlines")
    with tempfile.TemporaryDirectory(dir=args.out.parent) as temp:
        staged = Path(temp) / "verified.pdf"
        doc.save(str(staged), encryption=pymupdf.PDF_ENCRYPT_KEEP)
        with pymupdf.open(str(staged)) as check:
            if len(check) != len(doc) or check.get_toc() != entries:
                raise ValueError("The saved PDF does not match the expected page count or outline.")
        if digest(args.pdf) != plan["sha256"]:
            raise ValueError("The source changed during processing. Review it again.")
        # Exclusive creation also protects an output created by someone else during verification.
        with staged.open("rb") as src, args.out.open("xb") as dest:
            shutil.copyfileobj(src, dest)
    return {"output": str(args.out), "pages": len(doc), "bookmarks": len(entries),
            "levels": max(row[0] for row in entries)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    inspect = commands.add_parser("inspect", help="Read the page count, source digest and current bookmarks")
    preview = commands.add_parser("render", help="Render selected physical PDF pages as PNG files")
    build = commands.add_parser("write", help="Write the supplied outline into a new PDF copy")
    for sub in (inspect, preview, build):
        sub.add_argument("pdf", type=Path)
    preview.add_argument("--pages", required=True, help="One-based pages and ranges, e.g. 1-4,7")
    preview.add_argument("--size", type=int, default=1600, help="Long edge in pixels")
    preview.add_argument("--out", type=Path, required=True, help="Image directory")
    build.add_argument("--plan", type=Path, required=True, help="Verified JSON outline")
    build.add_argument("--out", type=Path, required=True, help="New PDF filename")
    build.add_argument("--depth", type=int, help="Maximum retained level (default keeps the full plan)")
    build.add_argument("--replace-existing", action="store_true", help="Rebuild bookmarks in the copy")
    args = parser.parse_args()
    with pymupdf.open(str(args.pdf)) as doc:
        if not doc.is_pdf or doc.needs_pass:
            raise ValueError("An accessible PDF is required.")
        if args.command == "inspect":
            return {"pages": len(doc), "sha256": digest(args.pdf), "entries": doc.get_toc()}
        if args.command == "render":
            return render(doc, args)
        return write(doc, args)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        import pymupdf
    except ImportError:
        sys.exit("The optional PDF helper requires a Python environment with PyMuPDF installed.")
    try:
        print(json.dumps(main(), ensure_ascii=False))
    except (OSError, RuntimeError, ValueError, pymupdf.FileDataError, pymupdf.EmptyFileError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
