#!/usr/bin/env python3
"""Write the entry image to /output/entry.png.

Deterministic: the committed entry.png is the entry; this program copies its
bytes. No network, no external services.
"""
import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_DIR = Path(os.environ.get("MAKEFUN_OUT", "/output"))
OUT = OUT_DIR / "entry.png"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(HERE / "entry.png", OUT)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
