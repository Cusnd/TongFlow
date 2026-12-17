"""Smoke-test a real installer with a temporary home, project and notes directory."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REPO = "Cusnd/TongFlow"
PLUGIN = "tongflow@tong-plugins"
SKILLS = ("teach", "organize", "eval", "testme")


def check_install(channel, remote, tmp):
    project = tmp / "workspace"
    home = tmp / "home"
    codex = home / ".codex"
    for path in (project, codex, home / "local", home / "roaming"):
        path.mkdir(parents=True)
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), CODEX_HOME=str(codex),
               APPDATA=str(home / "roaming"), LOCALAPPDATA=str(home / "local"),
               XDG_CONFIG_HOME=str(home / ".config"), CI="1", DISABLE_TELEMETRY="1",
               DO_NOT_TRACK="1", GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1",
               TONGFLOW_NOTES_DIR=str(tmp / "notes"), TEACH_HOME=str(tmp / "study"),
               TONGFLOW_TEST_HOME=str(tmp / "assessment"),
               npm_config_cache=str(tmp / "npm-cache"), npm_config_ignore_scripts="true")
    for key in ("GITHUB_TOKEN", "GH_TOKEN", "GIT_ASKPASS", "MY_SKILLS_HOME",
                "OPENAI_API_KEY", "CODEX_API_KEY", "AGENTS_HOME", "PYTHONPATH"):
        env.pop(key, None)

    def run(exe, *args, parse=False):
        binary = shutil.which(exe)
        if not binary:
            raise RuntimeError(f"{exe} is required")
        result = subprocess.run([binary, *map(str, args)], cwd=project, env=env,
                                capture_output=True, encoding="utf-8", errors="replace",
                                timeout=180)
        if result.returncode:
            raise RuntimeError(f"{exe} failed\n{result.stdout[-1600:]}\n{result.stderr[-1600:]}")
        if parse:
            return json.loads(result.stdout)

    source = REPO if remote else str(ROOT)
    if channel == "npx":
        run("npx", "--yes", "skills@1.11.0", "add", source, "--skill", *SKILLS,
            "-a", "codex", "-a", "antigravity-cli", "--copy", "-y")
        folder = project / ".agents" / "skills"
    elif channel == "codex":
        run("codex", "plugin", "marketplace", "add", source, "--json")
        install = run("codex", "plugin", "add", PLUGIN, "--json", parse=True)
        entries = run("codex", "plugin", "list", "--marketplace", "tong-plugins",
                      "--json", parse=True)["installed"]
        assert any(x["pluginId"] == PLUGIN and x["enabled"] for x in entries), entries
        folder = Path(install["installedPath"]) / "skills"
    else:
        target = f"https://github.com/{REPO}" if remote else source
        run("agy", "plugin", "validate", "--strict", target)
        run("agy", "plugin", "install", target)
        entries = run("agy", "plugin", "list", "--json", parse=True)
        plugin = next(p for p in entries if p["name"] == "tongflow")
        assert plugin["enabled"] and set(plugin["skills"]) == set(SKILLS), plugin
        folder = Path(plugin["path"]) / "skills"

    assert folder.resolve().is_relative_to(tmp), folder
    if channel != "npx":
        assert (folder.parent / "plugin.json").read_bytes() == (ROOT / "plugin.json").read_bytes()
    checked = 0
    for name in SKILLS:
        for source_file in (ROOT / "skills" / name).rglob("*"):
            if not source_file.is_file() or "__pycache__" in source_file.parts:
                continue
            rel = source_file.relative_to(ROOT / "skills")
            assert (folder / rel).read_bytes() == source_file.read_bytes(), rel
            checked += 1
        paths = run(sys.executable, "-B", "-X", "utf8", folder / name / "scripts" / "notes.py",
                    "paths", parse=True)
        assert Path(paths["skill"]["path"]) == tmp / "notes" / name / "NOTE.md"
    assert not (tmp / "notes").exists()
    assert not (tmp / "assessment").exists()
    print(f"PASS {channel} ({'GitHub' if remote else 'local'}): {checked} files and all Note paths")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("channel", choices=("npx", "codex", "agy"))
    parser.add_argument("--github", action="store_true", help="Compare the public default branch to this checkout")
    options = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="tongflow-") as directory:
        check_install(options.channel, options.github, Path(directory).resolve())
