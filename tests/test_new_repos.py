# SPDX-License-Identifier: GPL-2.0-or-later
"""setup-new-repos against a fake gh, a local upstream and a small copy of the builder's lists."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import new_repos  # noqa: E402

WEBHOOK = "https://hooks.example.org/secret-token"
FAKE_GH = """#!/usr/bin/env python3
import json, os, subprocess, sys
from pathlib import Path
base = Path(os.environ["FAKE_GITHUB"])
args = sys.argv[1:]
if args[:2] == ["repo", "list"]:
    print("\\n".join(p.name[:-4] for p in base.glob("*.git")))
    sys.exit()
method = args[args.index("--method") + 1] if "--method" in args else "GET"
path = next(a for a in args if a.startswith(("repos/", "orgs/")))
body = json.load(sys.stdin) if "--input" in args else None
with open(base / "calls.jsonl", "a") as log:
    log.write(json.dumps([method, path, body, args]) + "\\n")
if path.endswith("/hooks") and os.environ.get("FAIL_HOOK"):
    sys.exit("rejected " + (body or {}).get("config", {}).get("url", ""))
if path.startswith("orgs/"):
    subprocess.run(["git", "init", "-q", "--bare", str(base / (body["name"] + ".git"))], check=True)
if method == "GET":
    print("[]")
"""


def git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def world(tmp_path, monkeypatch):
    """A builder root, a fake GitHub and a local upstream reached through the real URLs."""
    root, github, upstream = tmp_path / "builder", tmp_path / "github", tmp_path / "upstream"
    for folder in (github, upstream / "pim", root / "scripts", root / "state",
                   root / "config/sonicde/packages/sonicde", root / "config/sonicde/solutions"):
        folder.mkdir(parents=True)
    (root / "config/repos.list").write_text("sonic-x\nsonic-a\nsonic-z\n")
    (root / "scripts/version-repos-system.list").write_text("# System\nsonic-a\nsonic-z\n")
    (root / new_repos.SOLUTION).write_text(
        "name: x\nbuild:\n    - 3rdparty/q\n    - sonicde/sonic-a\n    - sonicde/sonic-z\n\nenv:\n    A: b\n")
    work = tmp_path / "work"
    git("init", "-q", "-b", "release/1.2", str(work))
    (work / "CMakeLists.txt").write_text("find_package(KF6 REQUIRED COMPONENTS Config)\nfind_package(KPim6Mime)\n")
    git("add", "CMakeLists.txt", cwd=work)
    git("-c", "user.name=T", "-c", "user.email=t@example.org", "commit", "-q", "-m", "Start", cwd=work)
    git("clone", "-q", "--bare", str(work), str(upstream / "pim/kmail.git"))
    config = tmp_path / "gitconfig"
    config.write_text(f'[url "{upstream}/"]\n\tinsteadOf = https://invent.kde.org/\n'
                      f'[url "{github}/"]\n\tinsteadOf = https://github.com/Sonic-DE/\n')
    tools = tmp_path / "tools"
    tools.mkdir()
    (tools / "gh").write_text(FAKE_GH)
    (tools / "gh").chmod(0o755)
    monkeypatch.setenv("PATH", f"{tools}:/usr/bin:/bin")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    monkeypatch.setenv("FAKE_GITHUB", str(github))
    monkeypatch.setattr(new_repos, "__file__", str(root / "scripts/new_repos.py"))
    fetch = root / "fetch"
    fetch.write_text(f'#!/bin/sh\ngit clone -q "{github}/$1.git" -b master "src/sonicde/$1"\n')
    fetch.chmod(0o755)
    monkeypatch.setattr(new_repos, "write_model", lambda root: {})
    monkeypatch.setattr(new_repos, "built_packages", lambda model: {"KF6Config": "sonicde/sonic-a"})
    matrix = tmp_path / "matrix.csv"
    matrix.write_text("\ufeffUpstream Repo,Source Branch,SonicDE Repo,Ready\n"
                      "https://invent.kde.org/pim/kmail,release/1.2,sonic-mail,\nplasma-meta,,sonicde-meta,1\n")
    webhook = tmp_path / "webhook.txt"
    webhook.write_text(WEBHOOK + "\n")
    return root, github, upstream, ["--matrix", str(matrix), "--webhook-file", str(webhook)]


def calls(github):
    log = github / "calls.jsonl"
    return [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []


def test_preview_changes_nothing(world, capsys):
    root, github, _, args = world
    before = (root / "config/repos.list").read_text()
    assert new_repos.main(args) == 0
    assert "sonic-mail" in capsys.readouterr().out
    assert calls(github) == []
    assert (root / "config/repos.list").read_text() == before


def test_sets_up_a_missing_repository(world, capsys):
    root, github, upstream, args = world
    assert new_repos.main(args + ["--yes"]) == 0
    made = calls(github)
    assert [c[2]["name"] for c in made if c[1] == "orgs/Sonic-DE/repos"] == ["sonic-mail"]
    settings = next(c[2] for c in made if c[0] == "PATCH")
    assert (settings["allow_merge_commit"], settings["allow_squash_merge"]) == (False, False)
    assert settings["delete_branch_on_merge"] is True
    assert next(c[2] for c in made if c[0] == "POST" and c[1].endswith("/hooks"))["config"]["url"] == WEBHOOK
    tip = git("rev-parse", "release/1.2", cwd=upstream / "pim/kmail.git")
    for branch in ("master", "tracking/release-1.2"):
        assert git("rev-parse", branch, cwd=github / "sonic-mail.git") == tip
    assert (root / "config/repos.list").read_text().split() == ["sonic-x", "sonic-a", "sonic-mail", "sonic-z"]
    assert "    - sonicde/sonic-a\n    - sonicde/sonic-mail\n    - sonicde/sonic-z\n\nenv:" in \
        (root / new_repos.SOLUTION).read_text()
    assert "sonic-mail" in (root / "scripts/version-repos-system.list").read_text()
    manifest = (root / "config/sonicde/packages/sonicde/sonic-mail.yaml").read_text()
    assert "url: https://invent.kde.org/pim/kmail.git" in manifest
    assert "autopick.tracker: origin/tracking/release-1.2" in manifest
    assert manifest.endswith("depends:\n    - sonicde/sonic-a\n")
    assert "KPim6Mime" in capsys.readouterr().out


def test_webhook_stays_secret_and_a_failed_setup_resumes(world, capsys, monkeypatch):
    root, github, _, args = world
    monkeypatch.setenv("FAIL_HOOK", "1")
    assert new_repos.main(args + ["--yes"]) == 1
    output = capsys.readouterr()
    assert WEBHOOK not in output.out + output.err
    assert all(WEBHOOK not in " ".join(call[3]) for call in calls(github))
    assert "sonic-mail" not in (root / "config/repos.list").read_text()
    monkeypatch.delenv("FAIL_HOOK")
    assert new_repos.main(args + ["--yes"]) == 0
    assert len([c for c in calls(github) if c[1] == "orgs/Sonic-DE/repos"]) == 1
    assert "sonic-mail" in (root / "config/repos.list").read_text()
    assert new_repos.main(args + ["--yes"]) == 0
    assert "already on GitHub" in capsys.readouterr().out


def test_missing_upstream_branch_creates_nothing(world):
    root, github, _, args = world
    matrix = Path(args[1])
    matrix.write_text(matrix.read_text().replace("release/1.2", "release/9.9"))
    assert new_repos.main(args + ["--yes"]) == 1
    assert calls(github) == []
