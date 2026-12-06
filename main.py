#!/usr/bin/env python3
"""Publish the committed front page as the entry image.

The page is drawn ahead of time and committed as ``entry.png``. At run time
this program only stages those exact bytes, so every run is deterministic.
"""
import os
import sys
from pathlib import Path

IMAGE_NAME = "entry.png"
FALLBACK_OUT = "/output"


def render_target() -> Path:
    root = Path(os.environ.get("MAKEFUN_OUT", FALLBACK_OUT))
    return root / IMAGE_NAME


def main() -> int:
    source = Path(__file__).resolve().with_name(IMAGE_NAME)
    target = render_target()
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = source.read_bytes()
    target.write_bytes(payload)
    os.chmod(target, 0o644)
    print(f"wrote {target} ({len(payload)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
