"""Local learning memory for $teach. UTF-8 JSON in/out, Python 3.10+, stdlib only."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import sys

sys.dont_write_bytecode = True
import lookup
from notes import outside_package
from store import apply


DEFAULT = Path.home() / "Documents" / "Codex" / "Teach"
POINTER = DEFAULT / ".teach" / "location.json"


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, help="本次单独指定学习库，不改默认位置")
    subs = parser.add_subparsers(dest="command", required=True)
    subs.add_parser("status", help="只读检查初始化、教学形式和最近主题")
    init = subs.add_parser("init", help="用用户认可的形式创建学习库")
    init.add_argument("--location", type=Path, help="首次选择自定义长期位置，记住该路径")
    edit = subs.add_parser("apply", help="原子执行操作数组")
    edit.add_argument("--key", help="可选，重试同一批次时复用")
    for command in (init, edit):
        command.add_argument("--input", type=Path, help="读取 UTF-8 JSON 文件，默认从 stdin 读取")
    tree = subs.add_parser("tree", help="列出主题和父节点，可指定子树 ID")
    tree.add_argument("id", nargs="?")
    find = subs.add_parser("find", help="搜索名称、别名、原话、语境或资料标题")
    find.add_argument("query")
    find.add_argument("--topics-only", action="store_true", help="只查目录和别名")
    context = subs.add_parser("context", help="提取一个或多个主题的教学上下文")
    context.add_argument("ids", nargs="+")
    context.add_argument("--legacy-preferences", action="store_true", help="兼容旧版偏好查询，仅用于历史回顾")
    subs.add_parser("legacy-preferences", help="只读查看旧库未被取代的偏好，供用户选择是否迁入 Note")
    for command in (find, context):
        command.add_argument("--limit", type=int, default=12, help="每组返回的最多记录数")
    subs.add_parser("export", help="导出可迁移的 JSON 学习记录和索引")
    args = parser.parse_args()
    if getattr(args, "limit", 1) <= 0:
        parser.error("--limit 必须大于 0")
    return args


def location(args):
    requested = getattr(args, "location", None)
    override = args.home or os.environ.get("TEACH_HOME")
    if requested is not None:
        if override or POINTER.exists() or (DEFAULT / ".teach" / "learning.sqlite3").exists():
            raise ValueError("已有学习库设置，不能覆盖。独立学习库可用 --home")
        if not requested.expanduser().is_absolute():
            raise ValueError("--location 应为绝对路径")
        return requested.expanduser().resolve()
    if override:
        return Path(override).expanduser().resolve()
    if POINTER.exists():
        path = Path(json.loads(POINTER.read_text(encoding="utf-8"))["home"])
        if not path.is_absolute():
            raise ValueError("登记的学习库位置无效")
        return path.resolve()
    return DEFAULT.resolve()


def read_ops(args, library):
    if args.input:
        if args.input.resolve().is_relative_to(library):
            raise ValueError("不能将教学成品作为操作输入")
        raw = args.input.read_bytes()
    else:
        raw = sys.stdin.buffer.read()
    return json.loads(raw.decode("utf-8-sig"))


def run(args):
    home = location(args)
    index = outside_package(home / ".teach" / "learning.sqlite3")
    library = outside_package(home / "library")
    base = {"home": str(home), "library": str(library)}
    init = args.command == "init"
    writing = init or args.command == "apply"
    if init:
        if args.location:
            outside_package(POINTER)
        if index.exists():
            raise ValueError("学习库已存在，使用 status 或 apply，不重复初始化")
        ops = read_ops(args, library)
        if not isinstance(ops, list) or not any(
                isinstance(x, dict) and x.get("op") == "format" and x.get("enabled", True) for x in ops):
            raise ValueError("初始化需至少一种用户认可的教学形式，可以是自然语言描述")
        index.parent.mkdir(parents=True, exist_ok=True)
        library.mkdir(parents=True, exist_ok=True)
    elif not index.is_file():
        if args.command == "status":
            return {**base, "initialized": False}
        raise ValueError("未初始化，请先用 status 核对位置")
    elif writing:
        ops = read_ops(args, library)

    # Build a new database at a unique temporary path, then publish without replacing another library.
    if init:
        from tempfile import mkstemp
        fd, filename = mkstemp(dir=index.parent, suffix=".tmp")
        os.close(fd)
        target = Path(filename)
    else:
        target = index
    try:
        uri = target.as_uri() + ("?mode=rw" if writing else "?mode=ro")
        with closing(sqlite3.connect(uri, uri=True, timeout=15)) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
            with db:
                if init:
                    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
                    db.executescript("BEGIN IMMEDIATE;\n" + schema)
                else:
                    db.execute("BEGIN IMMEDIATE" if writing else "BEGIN")
                if db.execute("PRAGMA user_version").fetchone()[0] != 1:
                    raise ValueError("未知的学习库版本，停止写入")
                if writing:
                    response = apply(db, ops, library, getattr(args, "key", None))
                elif args.command == "status":
                    return {**base, "initialized": True, **lookup.status(db)}
                elif args.command == "tree":
                    return lookup.tree(db, args.id)
                elif args.command == "find":
                    return lookup.find(db, args.query, args.limit, args.topics_only)
                elif args.command == "context":
                    return {**base, **lookup.context(db, args.ids, args.limit, args.legacy_preferences)}
                elif args.command == "legacy-preferences":
                    return {"historical_only": lookup.legacy_preferences(db)}
                else:
                    return lookup.export(db)
        if init:
            if os.name == "nt":
                target.rename(index)  # On Windows rename fails if the destination exists.
            else:
                os.link(target, index)
            if args.location and home != DEFAULT.resolve():
                POINTER.parent.mkdir(parents=True, exist_ok=True)
                with POINTER.open("x", encoding="utf-8") as out:
                    json.dump({"home": str(home)}, out, ensure_ascii=False)
        return {**base, "initialized": True, **response}
    finally:
        if init:
            target.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        print(json.dumps(run(arguments()), ensure_ascii=False, separators=(",", ":")))
    except (ValueError, TypeError, KeyError, sqlite3.Error, OSError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
