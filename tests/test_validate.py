# SPDX-License-Identifier: GPL-2.0-only
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate import (validate_cmake_package_alternatives, validate_cmake_packages, validate_commands, validate_files_any,
                      validate_headers, validate_python_modules, validate_system_packages)


def test_python_module_probe_accepts_importable_module(capsys):
    assert validate_python_modules("fixture", ["json.encoder"]) == 0
    assert "Python module: json.encoder" in capsys.readouterr().out


def test_python_module_probe_rejects_missing_backend(capsys):
    assert validate_python_modules("fixture", ["sonicde_missing_python_backend_12345"]) == 1
    assert "missing Python module" in capsys.readouterr().err


def test_command_probe_accepts_and_rejects_executables(capsys):
    assert validate_commands("fixture", ["cmake"]) == 0
    assert validate_commands("fixture", ["sonicde-missing-command-12345"]) == 1
    output = capsys.readouterr()
    assert "executable: cmake:" in output.out
    assert "missing executable" in output.err


def test_header_probe_accepts_and_rejects_headers(tmp_path, monkeypatch, capsys):
    include = tmp_path / "include"
    (include / "boost").mkdir(parents=True)
    (include / "boost/version.hpp").write_text("// fixture\n")
    monkeypatch.setenv("CPATH", str(include))
    assert validate_headers("fixture", ["boost/version.hpp"]) == 0
    assert validate_headers("fixture", ["missing/header.hpp"]) == 1
    output = capsys.readouterr()
    assert "header: boost/version.hpp:" in output.out
    assert "missing header" in output.err


def test_cmake_package_probe_accepts_and_rejects_configs(capsys):
    assert validate_cmake_packages("fixture", ["Qt6Core"]) == 0
    assert validate_cmake_packages("fixture", ["SonicDEMissingCMakePackage12345"]) == 1
    output = capsys.readouterr()
    assert "CMake package: Qt6Core" in output.out
    assert "missing CMake package" in output.err


def test_cmake_probe_supplies_find_dependency_context(tmp_path, monkeypatch):
    package = tmp_path / "lib/cmake/FixtureDependency"
    package.mkdir(parents=True)
    (package / "FixtureDependencyConfig.cmake").write_text(
        "find_dependency(Qt6Core)\nset(FixtureDependency_FOUND TRUE)\n")
    monkeypatch.setenv("CMAKE_PREFIX_PATH", str(tmp_path))
    assert validate_cmake_packages("fixture", ["FixtureDependency"]) == 0


def test_cmake_probe_allows_c_checks_in_configs(tmp_path, monkeypatch):
    # Package configs may run C checks, as LLVM's does through FindLibEdit.
    package = tmp_path / "lib/cmake/FixtureCCheck"
    package.mkdir(parents=True)
    (package / "FixtureCCheckConfig.cmake").write_text(
        "include(CheckIncludeFile)\ncheck_include_file(stdio.h FIXTURE_HAVE_STDIO)\nset(FixtureCCheck_FOUND TRUE)\n")
    monkeypatch.setenv("CMAKE_PREFIX_PATH", str(tmp_path))
    assert validate_cmake_packages("fixture", ["FixtureCCheck"]) == 0


def test_cmake_package_alternatives_accept_first_available(capsys):
    assert validate_cmake_package_alternatives(
        "fixture", ["SonicDEMissingCMakePackage12345", "Qt6Core"]) == 0
    assert "CMake package alternative: Qt6Core" in capsys.readouterr().out

def test_cmake_package_alternatives_fail_when_all_missing(capsys):
    assert validate_cmake_package_alternatives(
        "fixture", ["SonicDEMissingOne12345", "SonicDEMissingTwo12345"]) == 1
    assert "missing all CMake package alternatives" in capsys.readouterr().err

def test_system_validation_checks_pkg_config_and_python(monkeypatch):
    probed = []
    monkeypatch.setattr("validate.validate_pkg_config", lambda name, modules: probed.append(("pkg", name, modules)) or 0)
    monkeypatch.setattr("validate.validate_python_modules", lambda name, modules: probed.append(("python", name, modules)) or 0)
    monkeypatch.setattr("validate.validate_commands", lambda name, commands: probed.append(("command", name, commands)) or 0)
    monkeypatch.setattr("validate.validate_headers", lambda name, headers: probed.append(("header", name, headers)) or 0)
    monkeypatch.setattr("validate.validate_cmake_packages", lambda name, packages: probed.append(("cmake", name, packages)) or 0)
    monkeypatch.setattr("validate.validate_cmake_package_alternatives",
                        lambda name, packages: probed.append(("cmake-any", name, packages)) or 0)
    model = {"packages": {"os-installed/python": {"type": "system", "pkg_config": [],
                                                    "python_modules": ["setuptools.build_meta"], "commands": ["sassc"],
                                                    "headers": ["boost/version.hpp"], "cmake_packages": ["Qt6Keychain"],
                                                    "cmake_packages_any": ["OpenCV 5", "OpenCV 4.7"]},
                          "source/package": {"type": "", "python_modules": ["ignored"]}}}
    assert validate_system_packages(model) == 0
    assert probed == [("pkg", "os-installed/python", []),
                      ("python", "os-installed/python", ["setuptools.build_meta"]),
                      ("command", "os-installed/python", ["sassc"]),
                      ("header", "os-installed/python", ["boost/version.hpp"]),
                      ("cmake", "os-installed/python", ["Qt6Keychain"]),
                      ("cmake-any", "os-installed/python", ["OpenCV 5", "OpenCV 4.7"])]

def test_freebsd_base_system_packages_are_not_probed(monkeypatch):
    probed = []
    monkeypatch.setattr("validate.validate_pkg_config", lambda name, modules: probed.append(name) or 0)
    for helper in ("validate_python_modules", "validate_commands", "validate_headers",
                   "validate_cmake_packages", "validate_cmake_package_alternatives"):
        monkeypatch.setattr(f"validate.{helper}", lambda name, values: 0)
    packages = {"os-installed/libpam": {"type": "system", "pkg_config": ["pam"],
                                        "platform_packages": {"debian": "libpam-dev", "freebsd": "base"}},
                "os-installed/icu": {"type": "system", "pkg_config": ["icu-uc"],
                                     "platform_packages": {"freebsd": "icu"}}}
    assert validate_system_packages({"platform": "freebsd", "packages": packages}) == 0
    assert probed == ["os-installed/icu"]
    probed.clear()
    assert validate_system_packages({"platform": "linux", "packages": packages}) == 0
    assert probed == ["os-installed/icu", "os-installed/libpam"]


def test_files_any_accepts_any_match_and_rejects_none(tmp_path, capsys):
    (tmp_path / "share/docbook/4.5").mkdir(parents=True)
    (tmp_path / "share/docbook/4.5/docbookx.dtd").write_text("<!-- fixture -->\n")
    assert validate_files_any("fixture", [str(tmp_path / "missing.dtd"), str(tmp_path / "share/docbook/*/docbookx.dtd")]) == 0
    assert validate_files_any("fixture", [str(tmp_path / "missing.dtd")]) == 1
    output = capsys.readouterr()
    assert "file: " in output.out
    assert "missing all files" in output.err


def test_missing_optional_package_warns_but_missing_required_fails(capsys):
    def package(optional):
        return {"type": "system", "headers": ["sonicde-missing-header-12345.h"], "optional": optional}

    assert validate_system_packages({"packages": {"os-installed/extra": package(True)}}) == 0
    assert "optional and missing" in capsys.readouterr().err
    assert validate_system_packages({"packages": {"os-installed/needed": package(False)}}) == 1


def test_system_package_with_nothing_to_check_fails(capsys):
    model = {"packages": {"os-installed/unchecked": {"type": "system", "platform_packages": {"debian": "unchecked"}}}}
    assert validate_system_packages(model) == 1
    assert "has nothing to check" in capsys.readouterr().err


def test_every_system_manifest_has_a_check():
    # A manifest without one would pass validation whether or not the package is installed.
    checks = ("pkg-config", "python-modules", "commands", "headers", "cmake-packages", "cmake-packages-any", "files-any")
    root = Path(__file__).resolve().parents[1] / "config/sonicde/packages"
    unchecked = []
    for manifest in sorted(root.rglob("*.yaml")):
        data = yaml.safe_load(manifest.read_text()) or {}
        if data.get("type") == "system" and not any(data.get(check) for check in checks):
            unchecked.append(str(manifest.relative_to(root)))
    assert unchecked == []
