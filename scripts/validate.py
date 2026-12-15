#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""
Validate active system dependencies and Qt6 Core for the SonicDE builder.
"""
from __future__ import annotations

import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# A platform-packages value meaning "ships with the OS itself; nothing to install or probe".
BASE_SYSTEM = "base"


def validate_pkg_config(pkg_name: str, modules: list[str]) -> int:
    """Run pkg-config --modversion for each declared module."""
    if not modules:
        # system package with no pkg-config entry is a no-op (matches MPBT)
        return 0
    errors = 0
    for mod in modules:
        r = subprocess.run(["pkg-config", "--modversion", mod],
                           capture_output=True, text=True)
        if r.returncode != 0:
            print(f"[{pkg_name}] missing pkg-config module: {mod}", file=sys.stderr)
            errors += 1
        else:
            print(f"[{pkg_name}] {mod}: {r.stdout.strip()}")
    return errors


def validate_python_modules(pkg_name: str, modules: list[str]) -> int:
    """Import required Python build modules using the active python3."""
    errors = 0
    for module in modules:
        result = subprocess.run([sys.executable, "-c", f"import {module}"],
                                capture_output=True, text=True)
        if result.returncode != 0:
            print(f"[{pkg_name}] missing Python module: {module}", file=sys.stderr)
            errors += 1
        else:
            print(f"[{pkg_name}] Python module: {module}")
    return errors


def validate_commands(pkg_name: str, commands: list[str]) -> int:
    errors = 0
    for command in commands:
        path = shutil.which(command)
        if path is None:
            print(f"[{pkg_name}] missing executable: {command}", file=sys.stderr)
            errors += 1
        else:
            print(f"[{pkg_name}] executable: {command}: {path}")
    return errors


def validate_headers(pkg_name: str, headers: list[str]) -> int:
    roots = [Path("/usr/include"), Path("/usr/local/include")]
    roots.extend(Path(path) for path in os.environ.get("CPATH", "").split(":") if path)
    errors = 0
    for header in headers:
        found = next((root / header for root in roots if (root / header).is_file()), None)
        if found is None:
            print(f"[{pkg_name}] missing header: {header}", file=sys.stderr)
            errors += 1
        else:
            print(f"[{pkg_name}] header: {header}: {found}")
    return errors


def _probe_cmake_package(package_spec: str) -> bool:
    with tempfile.TemporaryDirectory(prefix="sonicde-cmake-probe-") as temporary:
        root = Path(temporary)
        (root / "CMakeLists.txt").write_text(
            "cmake_minimum_required(VERSION 3.28)\n"
            # C as well: LLVM's config runs C checks (FindLibEdit), as consumers enabling C allow.
            "project(SonicDECMakeProbe LANGUAGES C CXX)\n"
            "include(CMakeFindDependencyMacro)\n"
            f"find_package({package_spec} REQUIRED)\n")
        # Ninja, like the builds: CMake's default generator needs GNU make (absent on FreeBSD).
        result = subprocess.run(["cmake", "-G", "Ninja", "-S", str(root), "-B", str(root / "build")],
                                capture_output=True, text=True)
    return result.returncode == 0

def validate_cmake_packages(pkg_name: str, packages: list[str]) -> int:
    errors = 0
    for package in packages:
        if not _probe_cmake_package(package):
            print(f"[{pkg_name}] missing CMake package: {package}", file=sys.stderr)
            errors += 1
        else:
            print(f"[{pkg_name}] CMake package: {package}")
    return errors


def validate_cmake_package_alternatives(pkg_name: str, packages: list[str]) -> int:
    if not packages:
        return 0
    for package in packages:
        if _probe_cmake_package(package):
            print(f"[{pkg_name}] CMake package alternative: {package}")
            return 0
    print(f"[{pkg_name}] missing all CMake package alternatives: {' OR '.join(packages)}", file=sys.stderr)
    return 1

FILE_ROOTS = [Path("/usr"), Path("/usr/local")]


def validate_files_any(pkg_name: str, patterns: list[str]) -> int:
    """Pass when any glob matches: absolute as given, relative under /usr and /usr/local."""
    if not patterns:
        return 0
    for pattern in patterns:
        if pattern.startswith("/"):
            matches = sorted(glob.glob(pattern))
        else:
            matches = sorted(m for root in FILE_ROOTS for m in glob.glob(str(root / pattern)))
        if matches:
            print(f"[{pkg_name}] file: {matches[0]}")
            return 0
    print(f"[{pkg_name}] missing all files: {' OR '.join(patterns)}", file=sys.stderr)
    return 1


CHECK_FIELDS = ("pkg_config", "python_modules", "commands", "headers", "cmake_packages", "cmake_packages_any", "files_any")


def validate_system_packages(model: dict) -> int:
    """Validate all active system packages."""
    errors = 0
    for name, pkg in sorted(model["packages"].items()):
        if pkg.get("type") != "system":
            continue
        if model.get("platform") == "freebsd" and \
                (pkg.get("platform_packages") or {}).get("freebsd") == BASE_SYSTEM:
            print(f"[{name}] part of the FreeBSD base system")
            continue
        # A manifest that lists nothing to check would pass whether or not the package is there.
        if not any(pkg.get(field) for field in CHECK_FIELDS):
            print(f"[{name}] has nothing to check: give its manifest pkg-config, commands, headers, "
                  "cmake-packages, cmake-packages-any, files-any or python-modules", file=sys.stderr)
            errors += 1
            continue
        modules = pkg.get("pkg_config") or []
        if isinstance(modules, str):
            modules = [modules]
        pkg_errors = validate_pkg_config(name, modules)
        python_modules = pkg.get("python_modules") or []
        if isinstance(python_modules, str):
            python_modules = [python_modules]
        pkg_errors += validate_python_modules(name, python_modules)
        commands = pkg.get("commands") or []
        if isinstance(commands, str):
            commands = [commands]
        pkg_errors += validate_commands(name, commands)
        headers = pkg.get("headers") or []
        if isinstance(headers, str):
            headers = [headers]
        pkg_errors += validate_headers(name, headers)
        cmake_packages = pkg.get("cmake_packages") or []
        if isinstance(cmake_packages, str):
            cmake_packages = [cmake_packages]
        pkg_errors += validate_cmake_packages(name, cmake_packages)
        cmake_packages_any = pkg.get("cmake_packages_any") or []
        if isinstance(cmake_packages_any, str):
            cmake_packages_any = [cmake_packages_any]
        pkg_errors += validate_cmake_package_alternatives(name, cmake_packages_any)
        files_any = pkg.get("files_any") or []
        if isinstance(files_any, str):
            files_any = [files_any]
        pkg_errors += validate_files_any(name, files_any)
        # Optional packages only add features; the packages using them build without them.
        if pkg_errors and pkg.get("optional"):
            print(f"[{name}] optional and missing: building without it", file=sys.stderr)
        else:
            errors += pkg_errors
    return errors


def validate_qt_core(model: dict) -> int:
    """Configure a real C++ CMake project that calls find_package(Qt6 Core)."""
    install_prefix = model.get("install_prefix", "")
    qt_probe = """cmake_minimum_required(VERSION 3.28)
project(SonicDEQtProbe LANGUAGES CXX)
find_package(Qt6 REQUIRED COMPONENTS Core)
message(STATUS "Qt6 version: ${Qt6Core_VERSION}")
message(STATUS "Qt6_DIR: ${Qt6_DIR}")
"""
    with tempfile.TemporaryDirectory(prefix="sonicde-qt-probe-") as tmpdir:
        tmp = Path(tmpdir)
        (tmp / "CMakeLists.txt").write_text(qt_probe)
        build = tmp / "build"
        build.mkdir()
        args = ["cmake", "-G", "Ninja", str(tmp)]
        if install_prefix:
            args.append(f"-DCMAKE_PREFIX_PATH={install_prefix}")
        r = subprocess.run(args + ["-B", str(build)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            print("Qt6 Core probe FAILED:", file=sys.stderr)
            print(r.stderr, file=sys.stderr)
            return 1
        # print the status lines from the output
        for line in r.stdout.splitlines():
            if "Qt6" in line:
                print(line)
    return 0


def main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Validate system deps and Qt6")
    ap.add_argument("-model", default="state/model.json")
    ap.add_argument("--skip-qt", action="store_true")
    args = ap.parse_args(argv)

    with open(args.model) as f:
        model = json.load(f)

    errs = validate_system_packages(model)
    if errs:
        print(f"\n{errs} system dependency failure(s)", file=sys.stderr)
        return 1

    if not args.skip_qt:
        errs = validate_qt_core(model)
        if errs:
            return 1

    print("validation passed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
