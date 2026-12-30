"""Generate Level 01–05 drawings in the compact published Level 06 style."""
from pathlib import Path
import os
import subprocess
import sys

HERE = Path(__file__).resolve().parent
for level in range(1, 6):
    env = os.environ.copy()
    env['FASTBABY_LEVEL'] = str(level)
    subprocess.run([sys.executable, str(HERE / 'compact_render.py')], cwd=HERE, env=env, check=True)
print('Generados los esquemas compactos 01–05 en PDF, SVG y PNG.')
