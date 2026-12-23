#!/usr/bin/env python
"""Minimal test runner (pytest is not installed in the project venv): runs every test_* function in tests/."""
import importlib.util, os, sys, traceback

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
fail = n = 0
for f in sorted(os.listdir(f"{ROOT}/tests")):
    if f.startswith("test_") and f.endswith(".py"):
        spec = importlib.util.spec_from_file_location(f[:-3], f"{ROOT}/tests/{f}")
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        for name in sorted(dir(mod)):
            if name.startswith("test_") and callable(getattr(mod, name)):
                n += 1
                try:
                    getattr(mod, name)(); print(f"ok    {f}::{name}")
                except Exception:
                    fail += 1; print(f"FAIL  {f}::{name}"); traceback.print_exc()
print(f"{n - fail}/{n} passed")
sys.exit(1 if fail else 0)
