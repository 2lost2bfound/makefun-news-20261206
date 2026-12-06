#!/bin/sh
set -e
rm -rf /tmp/mf6a /tmp/mf6b
mkdir -p /tmp/mf6a /tmp/mf6b
MAKEFUN_OUT=/tmp/mf6a python3 main.py
MAKEFUN_OUT=/tmp/mf6b python3 main.py
h1=$(sha256sum /tmp/mf6a/entry.png | cut -d' ' -f1)
h2=$(sha256sum /tmp/mf6b/entry.png | cut -d' ' -f1)
echo "sha1 $h1"
echo "sha2 $h2"
[ "$h1" = "$h2" ] && echo "DETERMINISTIC OK"
/opt/music-video/.venv/bin/python - <<'PY'
from PIL import Image
import os
p='/tmp/mf6a/entry.png'
im=Image.open(p)
print('format', im.format, 'size', im.size, 'bytes', os.path.getsize(p))
assert im.size[0] <= 1024 and im.size[1] <= 1024
assert os.path.getsize(p) <= 1048576
assert im.format == 'PNG'
print('FORMAT OK')
PY
