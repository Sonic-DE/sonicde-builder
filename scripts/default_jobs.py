#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Print the default compiler job count for one package build.

CPU cores minus two, minus the jobs of builds already running (any ninja or make with its -j
count; ninja without -j counts as all cores), so parallel builds share the machine. At least one.
"""
import os
import re
import subprocess

cores = os.cpu_count() or 1
try:
    commands = subprocess.run(["ps", "-axo", "args="], capture_output=True, text=True).stdout.splitlines()
except OSError:
    commands = []
busy = 0
for command in commands:
    words = command.split()
    if not words or os.path.basename(words[0]) not in ("ninja", "make", "gmake"):
        continue
    jobs = re.search(r"(?:^|\s)(?:-j\s*|--jobs[= ])(\d+)", command)
    busy += int(jobs.group(1)) if jobs else (cores if os.path.basename(words[0]) == "ninja" else 1)
print(max(1, cores - 2 - busy))
