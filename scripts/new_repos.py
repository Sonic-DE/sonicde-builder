#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Set up the package matrix's SonicDE repositories that aren't on GitHub yet.

Creates and configures each one, pushes the upstream source branch to it, and adds it to the
builder. Without --yes it only shows what it would do. An interrupted run can be repeated.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_staged_packages import built_packages  # noqa: E402

ORG = "Sonic-DE"
SOLUTION = "config/sonicde/solutions/sonicde.yaml"
UNFINISHED = "state/unfinished-new-repos.txt"
SKIPPED = {"sonicde-meta"}
CMAKE_MODULES = "sonicde/sonic-frameworks-cmake-modules"
SETTINGS = {"allow_merge_commit": False, "allow_squash_merge": False, "allow_rebase_merge": True,
            "delete_branch_on_merge": True}
URL_VARIABLES = {"https://invent.kde.org/frameworks": "${kf6_git}", "https://invent.kde.org/plasma": "${plasma_git}",
                 "https://invent.kde.org/libraries": "${kdelibs_git}", "https://invent.kde.org/network": "${kdenet_git}"}
MANIFEST = """\
sources:
    git:
        ref: origin/${{master_branch}}
        remotes:
            origin:
                url: ${{sonicde_git}}/${{@basename}}.git
                depth: ${{sonic_depth}}
                fetch: ${{@SOLUTION::fetch::origin}}
            upstream:
                url: {url}
                depth: ${{upstream_depth}}
                fetch: ${{@SOLUTION::fetch::upstream}}
        config:
            autopick.enabled: 'true'
            autopick.upstream: upstream/{branch}
            autopick.master: origin/${{master_branch}}
            autopick.tracker: origin/{tracker}
            advice.detachedHead: 'false'
            remote.origin.tagOpt: --no-tags
            remote.upstream.tagOpt: --no-tags
        local-branch: ${{master_branch}}

master_branch: master

buildsystem: cmake

build-depends:
    - {cmake_modules}
"""


class SetupError(Exception):
    pass


def read_matrix(path: Path) -> dict[str, tuple[str, str]]:
    """SonicDE repository name -> (upstream URL, source branch)."""
    repos: dict[str, tuple[str, str]] = {}
    with open(path, encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            name = (row["SonicDE Repo"] or "").strip()
            if not name or name in SKIPPED:
                continue
            url = (row["Upstream Repo"] or "").strip().rstrip("/").removesuffix(".git")
            entry = (url, (row["Source Branch"] or "").strip())
            if repos.setdefault(name, entry) != entry:
                raise SetupError(f"{name} is in the matrix twice with different sources")
    return repos


def run(command: list[str], secret: str = "", stdin: str | None = None, cwd: Path | None = None) -> str:
    """Run a command and return its output. The webhook URL never reaches an error message."""
    result = subprocess.run(command, input=stdin, capture_output=True, text=True, cwd=cwd,
                            env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    if result.returncode:
        message = (result.stderr.strip() or result.stdout.strip())
        if secret:
            message = message.replace(secret, "<webhook>")
        raise SetupError(f"{' '.join(command[:3])} failed: {message}")
    return result.stdout


def github_repos() -> set[str]:
    return set(run(["gh", "repo", "list", ORG, "--limit", "1000", "--json", "name", "-q", ".[].name"]).split())


def api(method: str, path: str, body: dict, secret: str = "") -> None:
    run(["gh", "api", "--method", method, path, "--input", "-"], secret, stdin=json.dumps(body))


def configure_github(name: str, webhook: str) -> None:
    api("PATCH", f"repos/{ORG}/{name}", SETTINGS)
    hooks = json.loads(run(["gh", "api", f"repos/{ORG}/{name}/hooks"], webhook))
    if not any(hook["config"].get("url") == webhook for hook in hooks):
        api("POST", f"repos/{ORG}/{name}/hooks",
            {"name": "web", "active": True, "events": ["*"],
             "config": {"url": webhook, "content_type": "json", "insecure_ssl": "0"}}, webhook)


def tracker_branch(branch: str) -> str:
    return "tracking/" + branch.lower().replace("/", "-")


def push_source(root: Path, name: str, url: str, branch: str) -> None:
    """Push the upstream branch as master, with the sync tracker at the same commit."""
    target = f"https://github.com/{ORG}/{name}.git"
    existing = run(["git", "ls-remote", "--heads", target])
    wanted = [ref for ref in ("master", tracker_branch(branch)) if f"refs/heads/{ref}\n" not in existing]
    if not wanted:
        return
    if len(wanted) == 1:
        raise SetupError(f"only {wanted[0]} is missing on GitHub; push it by hand from the right commit")
    clone = root / "state/new-repos" / f"{name}.git"
    if not clone.is_dir():
        clone.parent.mkdir(parents=True, exist_ok=True)
        run(["git", "clone", "--bare", "--single-branch", "--no-tags", "--branch", branch, f"{url}.git", str(clone)])
    run(["git", "push", "--atomic", target, *(f"refs/heads/{branch}:refs/heads/{ref}" for ref in wanted)], cwd=clone)


def release_list(url: str, branch: str) -> str | None:
    if branch.startswith("release/"):
        return "scripts/version-repos-system.list"
    if branch.startswith("Plasma/"):
        return "scripts/version-repos-plasma.list"
    if "/frameworks/" in url:
        return "scripts/version-repos-frameworks.list"
    return None


def insert_sorted(path: Path, line: str, start: int = 0, end: int | None = None, prefix: str = "") -> None:
    """Add a line after the last smaller one that starts with prefix, inside lines[start:end]."""
    lines = path.read_text().splitlines()
    section = [i for i in range(start, len(lines) if end is None else end)
               if lines[i].startswith(prefix) and lines[i].strip() and not lines[i].lstrip().startswith("#")]
    if any(lines[i] == line for i in section):
        return
    smaller = [i for i in section if lines[i] < line]
    position = smaller[-1] + 1 if smaller else (section[0] if section else len(lines))
    lines.insert(position, line)
    path.write_text("\n".join(lines) + "\n")


def register(root: Path, name: str, url: str, branch: str) -> None:
    """Add the repository to the builder's manifest, inventory, build list and release list."""
    manifest = root / "config/sonicde/packages/sonicde" / f"{name}.yaml"
    if not manifest.exists():
        group, _, project = url.rpartition("/")
        manifest.write_text(MANIFEST.format(url=f"{URL_VARIABLES.get(group, group)}/{project}.git", branch=branch,
                                            tracker=tracker_branch(branch), cmake_modules=CMAKE_MODULES))
    insert_sorted(root / "config/repos.list", name)
    solution = root / SOLUTION
    lines = solution.read_text().splitlines()
    start = lines.index("build:") + 1
    end = next((i for i in range(start, len(lines)) if re.match(r"\S", lines[i]) and lines[i][0] != "#"), len(lines))
    insert_sorted(solution, f"    - sonicde/{name}", start, end, "    - sonicde/")
    release = release_list(url, branch)
    if release:
        insert_sorted(root / release, name)


def needed_packages(source: Path) -> set[str]:
    """CMake packages the source looks for, leaving out its tests."""
    needed: set[str] = set()
    for directory, folders, files in os.walk(source):
        folders[:] = [f for f in folders if f not in {".git", "autotests", "tests", "examples", "graphify-out"}]
        for file in files:
            if file != "CMakeLists.txt" and not file.endswith((".cmake", ".cmake.in")):
                continue
            text = re.sub(r"#.*", "", Path(directory, file).read_text(errors="replace"))
            for call in re.findall(r"\bfind_(?:package|dependency)\s*\(([^)]*)\)", text, re.I):
                words = call.replace('"', "").split()
                if not words:
                    continue
                needed.add(words[0])
                if words[0] in ("KF6", "KPim6"):
                    needed |= {words[0] + word for word in words[1:] if re.fullmatch(r"[A-Z][A-Za-z0-9]+", word)}
    return needed


def add_dependencies(root: Path, name: str, providers: dict[str, str]) -> set[str]:
    """Write the manifest's depends from the CMake files. Returns KDE packages nothing provides."""
    needed = needed_packages(root / "src/sonicde" / name)
    manifest = root / "config/sonicde/packages/sonicde" / f"{name}.yaml"
    text = manifest.read_text()
    depends = {providers[package] for package in needed if package in providers}
    depends -= {f"sonicde/{name}", CMAKE_MODULES}
    if depends and "\ndepends:\n" not in text:
        manifest.write_text(text + "\ndepends:\n" + "".join(f"    - {item}\n" for item in sorted(depends)))
    return {p for p in needed if re.match(r"(KF6|KPim6)[A-Z]", p) and p not in providers
            and not re.fullmatch(r"(KF6|KPim6)[A-Z_]+", p)}


def write_model(root: Path) -> dict:
    run([sys.executable, "scripts/config.py", "-root", ".", "-solution", SOLUTION, "-out", "state/model.json"], cwd=root)
    return json.loads((root / "state/model.json").read_text())


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="setup-new-repos", description=__doc__.split("\n")[0])
    parser.add_argument("--matrix", type=Path, required=True, help="the package matrix CSV")
    parser.add_argument("--webhook-file", type=Path, required=True, help="file holding only the webhook URL")
    parser.add_argument("--repo", action="append", default=[], help="only set up this repository (repeatable)")
    parser.add_argument("--yes", action="store_true", help="make the changes; without it, only show them")
    args = parser.parse_args(argv)
    root = Path(__file__).resolve().parent.parent
    unfinished_file = root / UNFINISHED
    try:
        matrix = read_matrix(args.matrix)
        webhook = args.webhook_file.read_text().strip()
        if not webhook.startswith("https://") or len(webhook.split()) != 1:
            raise SetupError("the webhook file must hold one https URL and nothing else")
        unknown = set(args.repo) - matrix.keys()
        if unknown:
            raise SetupError(f"not in the matrix: {', '.join(sorted(unknown))}")
        on_github = github_repos()
        unfinished = set(unfinished_file.read_text().split()) if unfinished_file.exists() else set()
        names = sorted(n for n in matrix if (n not in on_github or n in unfinished) and (not args.repo or n in args.repo))
        for name in names:
            url, branch = matrix[name]
            if not url.startswith("https://") or not branch:
                raise SetupError(f"{name} needs an https upstream URL and a source branch in the matrix")
            print(f"{name}: {url} ({branch})")
    except (SetupError, OSError, KeyError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    if not names:
        print("Every repository in the matrix is already on GitHub.")
        return 0
    if not args.yes:
        print(f"{len(names)} to set up. Nothing was changed; run again with --yes to set them up.")
        return 0

    done, failed = [], []

    def save_unfinished() -> None:
        unfinished_file.parent.mkdir(exist_ok=True)
        unfinished_file.write_text("".join(f"{n}\n" for n in sorted(unfinished)))

    for name in names:
        url, branch = matrix[name]
        print(f"== {name}", flush=True)
        try:
            run(["git", "ls-remote", "--exit-code", "--heads", f"{url}.git", f"refs/heads/{branch}"])
            if name not in on_github:
                api("POST", f"orgs/{ORG}/repos", {"name": name, "private": False})
            unfinished.add(name)
            save_unfinished()
            configure_github(name, webhook)
            push_source(root, name, url, branch)
            register(root, name, url, branch)
            run(["./fetch", name], cwd=root)
            done.append(name)
        except (SetupError, OSError) as error:
            print(f"error: {name}: {error}", file=sys.stderr)
            failed.append(name)
    try:
        # Only now are all the new sources here, so they can also provide packages to each other.
        providers = built_packages(write_model(root)) if done else {}
        for name in done:
            missing = add_dependencies(root, name, providers)
            if missing:
                print(f"{name}: no SonicDE package provides {', '.join(sorted(missing))}")
            if release_list(*matrix[name]) is None:
                print(f"{name}: not in a release group; add its upstream tag to config/sync-upstream-tags")
        if done:
            write_model(root)
        unfinished -= set(done)
        save_unfinished()
    except (SetupError, OSError) as error:
        print(f"error: builder configuration: {error}", file=sys.stderr)
        return 1
    print(f"Set up: {len(done)}; failed: {len(failed)}.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
