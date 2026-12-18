"""从 CLI 验证主题对比的输入隔离、内置继承和作用域。"""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SDK_ROOT = Path(__file__).resolve().parents[1]


class ThemeDiffCliTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def source(self, folder: str, tid: str, theme: dict, extends: str = "builtin.material3") -> Path:
        directory = self.root / folder
        directory.mkdir()
        manifest = {
            "schemaVersion": 1, "id": tid, "name": "测试主题", "author": "test",
            "version": "1.0.0", "extends": extends, "supportedScopes": ["global", "page"],
        }
        for filename, data in (("manifest.json", manifest), ("theme.json", theme)):
            (directory / filename).write_text(json.dumps(data), encoding="utf-8")
        return directory

    def cli(self, *args: str | Path) -> dict:
        proc = subprocess.run(
            [sys.executable, "-m", "rebili_sdk", "theme", *map(str, args), "--json"],
            env={**os.environ, "PYTHONPATH": str(SDK_ROOT / "src"), "PYTHONIOENCODING": "utf-8"},
            capture_output=True, text=True, encoding="utf-8", check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def test_same_id_source_and_package_keep_their_own_color(self) -> None:
        tid = "org.test.ocean"
        a = self.source("v1", tid, {"colors": {"primary": "#398BFF"}})
        b = self.source("v2", tid, {"colors": {"primary": "#FF8800"}})
        package = self.root / "v2.rebtheme"
        self.cli("build", b, package)
        for left, right, before, after in (
            (a, package, "#FF398BFF", "#FFFF8800"),
            (package, a, "#FFFF8800", "#FF398BFF"),
        ):
            with self.subTest(left=left):
                diff = self.cli("diff", left, right)
                self.assertEqual((diff["baseThemeId"], diff["targetThemeId"]), (tid, tid))
                self.assertEqual(diff["diffCount"], 1)
                self.assertEqual(diff["changes"], [{"token": "colors.primary", "before": before, "after": after}])
        self.assertEqual(self.cli("diff", b, package)["diffCount"], 0)

    def test_distinct_ids_can_explicitly_inherit_the_other_input(self) -> None:
        parent = self.source("parent", "org.test.parent", {"colors": {"primary": "#398BFF"}})
        child = self.source("child", "org.test.child", {"colors": {"primary": "@inherit"}}, "org.test.parent")
        for left, right in ((parent, child), (child, parent)):
            self.assertEqual(self.cli("diff", left, right)["diffCount"], 0)

    def test_builtin_reference_and_page_override(self) -> None:
        base = "builtin.scheme.zhihu_blue"
        local = self.source("scoped", "org.test.scoped", {
            "colors": {"primary": "@inherit"},
            "pages": {"video.detail": {"colors": {"primary": "#FF8800"}}},
        }, base)
        self.assertEqual(self.cli("diff", base, local)["changes"], [])
        scoped = self.cli("diff", base, local, "--page", "video.detail", "--light")
        self.assertEqual(scoped["scope"], "page:video.detail")
        self.assertEqual(scoped["changes"], [{"token": "colors.primary", "before": "#FF056DE8", "after": "#FFFF8800"}])
