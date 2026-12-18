"""设置 REBILI_HOST_CHECKOUT 即可在临时目录构建宿主官方样例并进行双端 CLI 校验。"""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from rebili_sdk.packager import build_rebtheme


@unittest.skipUnless(os.environ.get("REBILI_HOST_CHECKOUT"), "可选：需要宿主 appearance_system_refactoring 检出")
class HostSampleInteropTest(unittest.TestCase):
    def test_sdk_builds_importable_layout_examples(self):
        tools = Path(os.environ["REBILI_HOST_CHECKOUT"]).resolve() / "tools/appearance"
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            subprocess.run(
                [sys.executable, str(tools / "build_examples.py"), "--out", str(work / "host")],
                env=env, cwd=work, check=True, capture_output=True,
            )
            inputs = sorted((work / "host/src").glob("*/theme.json"))
            self.assertTrue(inputs)
            has_layout = False
            for theme in inputs:
                with self.subTest(sample=theme.parent.name):
                    artifact = work / f"{theme.parent.name}.rebtheme"
                    built = build_rebtheme(theme.parent, artifact)
                    self.assertTrue(built["ok"], built)
                    refs = json.loads(theme.read_bytes()).get("layouts", {})
                    has_layout |= bool(refs)
                    with zipfile.ZipFile(artifact) as z:
                        for path in refs.values():
                            self.assertEqual(z.read(path), (theme.parent / path).read_bytes())
                    validation = subprocess.run(
                        [sys.executable, str(tools / "theme_pack.py"), "validate", str(artifact)],
                        env=env, cwd=work, capture_output=True, text=True,
                    )
                    self.assertEqual(validation.returncode, 0, validation.stdout + validation.stderr)
            self.assertTrue(has_layout, "需要含 layouts 的宿主官方示例（如 09-dsl-redesign-cyber）")
