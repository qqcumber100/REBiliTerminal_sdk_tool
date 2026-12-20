#!/usr/bin/env python3
"""Build both real SDK samples, then verify import/export/reimport in the target host JVM."""
from pathlib import Path
import argparse
import os
import subprocess
import sys
import tempfile

sdk = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("host", type=Path, help="checked-out appearance_system_refactoring with native modules")
parser.add_argument("--gradle", type=Path, help="use a local Gradle executable, e.g. for offline builds")
parser.add_argument("--offline", action="store_true")
args = parser.parse_args()
host = args.host.resolve()
gradle = (args.gradle or (host / ("gradlew.bat" if os.name == "nt" else "gradlew"))).resolve()
with tempfile.TemporaryDirectory() as tmp:
    env = {**os.environ, "PYTHONPATH": str(sdk / "src"), "REBILI_NATIVE_PACKAGE_DIR": tmp}
    for sample, output in [("30-orbit-dial", "orbit"), ("31-station-reader", "station")]:
        subprocess.run([sys.executable, "-m", "rebili_sdk", "theme", "build", str(sdk / "examples" / sample),
                        str(Path(tmp) / f"{output}.rebtheme"), "--json"], env=env, check=True)
    # Pass the precise samples as a task input so an earlier JUnit run without the sibling packages
    # cannot be reused (and unrelated tasks do not need --rerun-tasks).
    subprocess.run([str(gradle), *(["--offline"] if args.offline else []), ":app:testStandardDebugUnitTest",
                    "--tests", "*.NativeModuleContractTest", "--tests", "*.AuthorPreviewInventoryTest"],
                   env=env, cwd=host, check=True)
