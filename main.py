#!/usr/bin/env python3
"""Publish the committed 6 December 2026 front page to the output directory."""

import os
from pathlib import Path
import shutil
import sys


SOURCE = Path(__file__).resolve().with_name("entry.png")


def output_path():
    root = Path(os.environ.get("MAKEFUN_OUT", "/output"))
    return root / "entry.png"


def main():
    target = output_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, target)
    os.chmod(target, 0o644)
    print(f"wrote {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
