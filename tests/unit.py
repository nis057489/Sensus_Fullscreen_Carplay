#!/usr/bin/env python3
"""The core's test_unit.py with this app, or a part of its stories: for GitHub, where several PCs share them.

  python carplay-core/build.py --app . && python carplay-core/build.py --app . --fake30 && python tests/unit.py [2/6]"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEST = os.path.join(ROOT, "carplay-core", "tests", "test_unit.py")
sys.exit(subprocess.run([sys.executable, TEST] + (["--shard", sys.argv[1]] if len(sys.argv) > 1 else []), env=dict(os.environ, APP_PKG=os.path.join(ROOT, "build", "pkg"))).returncode)
