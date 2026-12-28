# SonicDE Standalone Builder

This is a standalone build orchestration project for
[SonicDE](https://github.com/Sonic-DE/) (fork of KDE with full X11
compatibility). It replaces the former MPBT workspace with a Python +
CMake superbuild pipeline.

## Directory Structure

```text
sonicde-builder-wip/
├── CLAUDE.md
├── README.md
├── CMakeLists.txt                     # top-level superbuild (Qt6 probe + include)
├── sync                              # run upstream sync (autopick) for one repo argument
├── sync-all                          # run upstream sync (autopick) for all repos
├── sync-fail-cleanup                 # destructive recovery (--force required)
├── sync-success-cleanup              # reset repos to origin/master after PRs merge
├── sync-tags                         # mirror upstream release tags onto SonicDE commits
├── build-all                          # full build: config -> validate -> generate -> cmake
├── build-repo                         # one repository + every package that depends on it
├── check-api-docs                     # offline checks of the generated API reference before publishing
├── check-new-repos                    # compare GitHub org listing against managed repos
├── setup-new-repos                    # create the matrix's missing GitHub repos, add them to the builder
├── release-notes-changes              # list SonicDE changes since each repo's last release
├── fetch                              # fetch one repository argument
├── fetch-all                          # fetch all active repositories through fetch
├── generate-api-docs                  # QDoc + docbook2markdown6: API reference Markdown for sonicde.org
├── generate-depgraph                 # generate DOT dependency graph
├── install-deps                       # list OS packages needed by active system deps
├── merge-graphs                       # merge per-project graphify graphs into root graph
├── reset-trackers                     # reset autopick trackers (recovery, --yes required)
├── repo-list                          # generated compatibility artifact
├── config/
│   ├── qdoc/                          # QDoc includes that replace Qt's for the API reference
│   ├── repos.list                     # maintained SonicDE repository inventory
│   ├── sync-upstream-tags             # upstream release tag each group/repo syncs up to
│   └── sonicde/
│       ├── solutions/sonicde.yaml     # active solution (build list, prefix, env, fetch)
│       └── packages/                  # package manifests (sonicde, 3rdparty, os-installed, qt6)
├── cmake/
│   └── SonicDEProjects.cmake         # generated ExternalProject definitions
├── scripts/
│   ├── config.py                      # parse YAML, resolve closure, emit model.json
│   ├── repositories.py                # generate repository views and repo-list
│   ├── fetch.py                       # fetch Git repositories from manifest metadata
│   ├── validate.py                    # validate system deps (each manifest's checks) and Qt6 Core
│   ├── check_staged_packages.py       # after the build: SonicDE's packages came from the stage
│   ├── generate.py                    # generate CMake ExternalProject superbuild + DOT
│   ├── sync_tags.py                   # mirror upstream tags onto SonicDE commits
│   ├── api_docs.py                    # API reference from every build's ecm_generate_qdoc() modules
│   ├── api_docs_check.py              # links, Qt links and class coverage of the API reference
│   └── git-autopick                   # upstream sync (rebase tracker range onto master)
├── src/
│   ├── 3rdparty/<project>/            # one independent Git repository per project
│   └── sonicde/<project>/             # one independent Git repository per project
├── build/                             # CMake build directory (generated)
├── state/
│   ├── model.json                     # normalized active closure model (generated)
│   ├── logs/                          # per-command and test logs
│   ├── failed-sync-repos.txt          # upstream sync failure list
│   ├── failed-sync-tag-repos.txt      # tag sync failure list
│   └── success-sync-tag-repos.txt     # successful tag sync list
└── tests/                             # Python unit tests (pytest/CTest)
    ├── fixtures/                      # shared local Git repo / CMake fixtures
    ├── test_config.py
    ├── test_config_comprehensive.py
    ├── test_fetch.py
    ├── test_fetch_comprehensive.py
    ├── test_superbuild.py
    ├── test_autopick.py
    ├── test_autopick_success_cleanup.py
    ├── test_sync_tags.py
    ├── test_panelview.py
    └── test_sonic_win_rename.py
```

## Rules

This file describes the project. The rules for working on it are obey rules
in `.claude/obey.rules.local.json`, which is a local file and not in Git;
`/rules` lists them.

The repositories under `src/` are fetched by `fetch` or `fetch-all`, and the
`config/sonicde/` tree is the imported build configuration.

## Builder-Owned Dependency Chain

The builder builds the **entire SonicDE dependency chain, including all
Frameworks packages**.

Qt6 and dependencies explicitly declared under `os-installed/` remain supplied
by the operating system. They are distinct from builder-owned SonicDE packages.

## Building and installing

- **Building against freshly built packages needs no install command.** Every `./build-all` and
  `./build-repo <repo>` (without `--install`) configures packages for `/usr` (`--prefix PATH` overrides) and runs each
  package's build as `cmake --build <dir> --target install` with `DESTDIR` into the private staging tree
  `state/install-stage`, so packages land in `state/install-stage/usr`. Every package is configured with
  `CMAKE_PREFIX_PATH` pointing there, so a dependent built afterwards finds the new package (e.g.
  `state/install-stage/usr/lib64/cmake/SonicLogging/`).
- Tools that take a builder prefix (e.g. sonic-terminal's `tools/parity`) get `<builder>/state/install-stage/usr`.
- The "No install step" line in the build output is only ExternalProject's empty separate step.
- A package must be in the solution `build:` list (`config/sonicde/solutions/sonicde.yaml`) for `build-repo` to
  select it.

## Logging in SonicDE Code

SonicDE's logging framework is **Sonic Logging** (`sonic-frameworks-logging`,
`Sonic::Logging`). `sonicFatal()` logs a critical line and aborts.

## Communication Between SonicDE Components

SonicDE components talk to each other through **Sonic IPC**
(`sonic-frameworks-ipc`, `Sonic::Ipc`): framed messages over Unix domain
sockets, with no message bus. Examples already converted from D-Bus: the
keyboard layout applet and the keyboard service; the login manager's greeter,
settings page and helper; the screen locker and its unlock screen.

- **A D-Bus client is easy to judge:** it's external when the service it calls
  isn't provided by one of our repositories (logind, NetworkManager, UPower,
  polkit, a third-party application, ...).

## Release Notes

Every SonicDE repository keeps a `RELEASE-NOTES.md` at its root that records
what SonicDE changed in that package. When a release is tagged, the
`Unreleased` heading becomes the release's version.

Release order for a group (`core`, `frameworks` or `system`):

1. `./version-bump-<group> <version>` commits and pushes the version bump.
2. `/release-notes <group> <version>` (the `release-notes` skill) writes the
   release's sections from `./release-notes-changes <group>`, which lists
   SonicDE's own changes since each repository's last release.
3. After review, `./version-bump-tag-<group> <version>` commits and pushes each
   repository's `RELEASE-NOTES.md` to master, then tags that commit. It refuses
   to tag a repository whose notes have no section for the version.

The builder root's `RELEASE-NOTES.md` is different: it's for packagers and is
organised by release, newest first.

## Releasing SonicDE Packages

Release version edits and tagging are separate: `version-bump-core`,
`version-bump-frameworks`, and `version-bump-system` only update/commit CMake
versions (for Core and System also the release line in the AppStream files) and
push `master`. `version-bump-tag-core`,
`version-bump-tag-frameworks`, and `version-bump-tag-system` only tag the accepted
`origin/master` commit and push that specific tag. `version-bump-project-dep`
remains dependency-only and never tags.

### SonicDE and Upstream Release Tags

SonicDE release tags are **unprefixed**, for example `6.8.0`. Tags beginning
with **`v`**, such as `v6.8.0`, are KDE upstream tags, not SonicDE releases.

## Build Pipeline

The builder operates in distinct phases, each implemented as a Python
module invoked by the root command scripts:

1. **Config** (`scripts/config.py`): Parse the solution and package YAML,
   interpolate `${...}` variables, resolve the active dependency closure
   (exact names then unique `provides`), detect cycles, and write
   `state/model.json` atomically.
2. **Validate** (`scripts/validate.py`): Run every check a system
   package's manifest lists (`pkg-config`, `commands`, `headers`,
   `cmake-packages`, `cmake-packages-any`, `files-any`, `python-modules`),
   fail a system package that lists none, only warn for a missing one
   marked `optional: true`, and configure a real C++ CMake
   probe for `find_package(Qt6 REQUIRED COMPONENTS Core)`.
3. **Fetch** (`scripts/fetch.py`): Clone or update Git repositories from
   manifest metadata. Existing checkouts are updated without mutating
   HEAD, branch, index, or untracked files.
4. **Generate** (`scripts/generate.py`): Emit `cmake/SonicDEProjects.cmake`
   with `ExternalProject_Add` targets and `DEPENDS` edges from the
   resolved closure.
5. **Build** (`build-all`): Configure the parent CMake project and build
   the requested targets.
6. **Check staged packages** (`scripts/check_staged_packages.py`): fail
   when a package's CMake cache found a package that a SonicDE package
   installs (known from install manifests and `<Name>Config.cmake.in`
   templates) outside `state/install-stage`. The fix is the missing
   dependency in its manifest, then removing that package's build directory.

## Autopick

`scripts/git-autopick` synchronizes forked repositories with their
upstream sources. It is run for one named repository by `sync` and for all
managed repositories by `sync-all`.

Key invariants:

- The tracker records an upstream commit that has been processed. It
  always remains on upstream history and is never replaced by a rebased
  commit identity. It's read as `refs/remotes/<autopick.tracker>`, so a tag
  with the same name (such as `tracking/master`) can't stand in for it.
- Sync stops at an upstream release tag, not the branch tip: `sync` looks
  up the repository's line in `config/sync-upstream-tags`, else its release
  group's, and passes it as `git-autopick --upto-tag`. A repository without
  a tag isn't synced; a tracker already past the tag is left alone. That
  includes a tag upstream put on a release branch, once SonicDE's own
  release tag for that version (`6.31.0` for `v6.31.0`) is on master; any
  other tag off the branch is refused.
- The temporary sync branch starts from that tag and rebases the
  tracker-to-tag work onto master.
- If the rebased branch has the same commit as master, no PR is created;
  the temporary branch is removed and the tracker advances.
- Existing remote sync branches are checked before starting new work so
  an open or unmerged sync branch is not duplicated. A branch whose
  commits are all patch-equivalent to master (merged, then history
  rewritten) counts as merged and is removed instead of getting a PR.

`sync-tags` (via `scripts/sync_tags.py`) is a separate flow: it mirrors
each upstream's latest release tag onto the patch-equivalent SonicDE
commit. It does not create PRs. Results land in
`state/{failed,success}-sync-tag-repos.txt`.

## Sync trackers

- The tracker (`origin/tracking/<branch>`) is the only record of sync progress. It sits at the last upstream
  commit that was synced, or at the last commit after it that sync would skip anyway (scripty, version bumps,
  "GIT_SILENT Update Appstream for new release"). Under the sync-tag system that is usually the commit with the
  matching release tag.
- A tracker at the release tag is correct when nothing real lies between it and the last synced commit. Moving
  a tracker to the tag does not make months of already-synced history get synced again; when that happens, look
  for what moved the tracker backwards or off its upstream line.

## Testing

Run the full test suite:

```bash
python3 -m pytest tests/ -v
```

All tests use local Git repositories, fixture CMake projects, fake
`pkg-config`, and fake `gh`. No remote repositories are contacted.

The test baseline (captured `pytest -v` output) can be regenerated into
`state/logs/test-baseline.log`; it is a local-only artifact, gitignored
along with the rest of `state/`.

## Graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file
relationships.

- `graphify query "<question>"` answers a question, `graphify path "<A>" "<B>"` shows relationships and
  `graphify explain "<concept>"` focused concepts. These return a scoped subgraph, usually much smaller than
  GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface
  enough context.
- Do not run Graphify from the project root expecting nested
  repositories under `src/` to be discovered automatically. `detect()`
  prunes `graphify-out/` at any depth and honors `.gitignore` (which
  ignores `src/*/`), so a bare `/graphify .` at the root graphs the
  builder only, never the SonicDE sub-projects.
- The root `./merge-graphs` wrapper composes the per-project graphs into
  the merged cross-repo graph at `graphify-out/graph.json`. It globs
  `src/sonicde/*/graphify-out/graph.json` and
  `src/3rdparty/*/graphify-out/graph.json`, requires at least two graphs,
  and prefixes node IDs per repo so same-named symbols across sub-projects
  do not collide. This is a full rebuild, not incremental.

## Conventions

- Only CMake and no-build source packages are supported. Meson and other
  build systems are rejected during closure validation.
- Qt6 is supplied by the operating system and is deliberately not fetched
  or built. Active `qt6/*` source dependencies are rejected.
- Binary-package images and tarballs are not implemented.
- Linux and FreeBSD are supported (`platform.system()`). A manifest's
  `platforms` list limits a package to those systems; elsewhere it is left out
  with the edges that need it, and nothing else is skipped. Package names per
  system go in `platform-packages` (`freebsd:` for FreeBSD and GhostBSD).
  FreeBSD builds for `/usr/local`; `scripts/config.py -platform` resolves for
  another system.
- The `repo-list` file is a generated compatibility artifact, not
  authoritative. Repository views derive from the normalized model.
- Root command names:
  `sync`, `sync-all`, `sync-fail-cleanup`, `sync-success-cleanup`, `sync-tags`,
   `build-all`, `build-repo`, `check-new-repos`, `setup-new-repos`, `fetch`, `fetch-all`, `generate-depgraph`,
  `install-deps`, `merge-graphs`, `reset-trackers`.
