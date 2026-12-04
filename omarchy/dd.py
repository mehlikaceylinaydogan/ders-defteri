#!/usr/bin/env python3
"""Launcher for the core CLI, which lives with the shared Python code.

The plugin folder is the shell's copy; the CLI stays in core/ so the macOS and
Windows builds run exactly the same file. readlink keeps ../core resolved when
this folder is a symlink into ~/.config/omarchy/plugins.
"""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
# Installed plugin: a copy sits beside this launcher. Straight from the repo:
# the CLI is one level up in core/.
for candidate in (os.path.join(HERE, "core", "dd.py"), os.path.join(HERE, "..", "core", "dd.py")):
    if os.path.exists(candidate):
        CORE = os.path.realpath(candidate)
        break
else:
    sys.stderr.write("ders-defteri: core/dd.py not found next to the plugin\n")
    sys.exit(2)

sys.argv[0] = CORE
runpy.run_path(CORE, run_name="__main__")
