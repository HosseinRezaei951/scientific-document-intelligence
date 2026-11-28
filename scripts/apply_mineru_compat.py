#!/usr/bin/env python3
"""Apply narrowly scoped compatibility/runtime tuning for the pinned MinerU build."""

from importlib.metadata import version
from pathlib import Path
import sys

EXPECTED = {"mineru": "4.2.3", "mineru-llama-cpp": "0.2.3"}
for package, expected in EXPECTED.items():
    actual = version(package)
    if actual != expected:
        raise SystemExit(f"Expected {package} {expected}, found {actual}; review this compatibility script before continuing.")

site_packages = (
    Path(sys.prefix) / "Lib" / "site-packages"
    if sys.platform == "win32"
    else Path(sys.prefix) / "lib" / "python3.12" / "site-packages"
)

# MinerU 4.2.3's GGML SONAME mismatch is specific to the Linux wheel.
if sys.platform.startswith("linux"):
    llama_lib_dir = site_packages / "mineru_llama_cpp" / "lib"
    registry_v1 = llama_lib_dir / "libggml.so.1"
    registry_v0 = llama_lib_dir / "libggml.so.0"
    if registry_v1.is_file() and not registry_v0.exists():
        registry_v0.symlink_to(registry_v1.name)
        print("Added libggml.so.0 compatibility alias to libggml.so.1")
    elif registry_v0.exists():
        print("GGML registry compatibility alias already present")
    else:
        raise SystemExit(f"Expected GGML registry library not found in {llama_lib_dir}")
else:
    print(f"Skipping Linux-only GGML SONAME alias on {sys.platform}")

# One document at a time on the 8 GB RTX 4060: keep one llama.cpp context slot.
runtime_file = site_packages / "mineru" / "model" / "vlm" / "runtime.py"
if not runtime_file.is_file():
    raise SystemExit(f"Expected MinerU runtime file not found: {runtime_file}")
source = runtime_file.read_text(encoding="utf-8")
needle = '''            for key in ("n_ctx_seq", "n_gpu_layers", "n_parallel", "verbosity", "n_threads"):
                if key in kwargs:
                    engine_kwargs[key] = kwargs.pop(key)
'''
replacement = needle + '            engine_kwargs.setdefault("n_parallel", 1)\n'
if 'engine_kwargs.setdefault("n_parallel", 1)' not in source:
    if source.count(needle) != 1:
        raise SystemExit(f"Could not safely locate the llama.cpp engine options in {runtime_file}")
    runtime_file.write_text(source.replace(needle, replacement, 1), encoding="utf-8")
    print("Set llama.cpp n_parallel=1 for the single-document 8 GB GPU workload")
else:
    print("llama.cpp single-slot configuration already present")
