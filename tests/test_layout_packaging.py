"""Layout DSL 源码 -> CLI -> .rebtheme -> CLI 解包/复验；包括旧 SDK 曾静默漏打的最小用例。"""

from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from rebili_sdk.cli import main
from rebili_sdk.contracts import MAX_SVG_BYTES
from rebili_sdk.layouts import MAX_LAYOUT_BYTES
from rebili_sdk.validator import validate_manifest_and_theme, validate_rebtheme_zip

MANIFEST = {
    "schemaVersion": 1, "id": "org.example.layout", "name": "布局", "author": "示例", "version": "1",
}
PATH = "layouts/cards/video.json"
SVG = "assets/icons/play.svg"
REF = {"item.video_card": PATH}
LAYOUT = {
    "dslVersion": 2, "target": "item.video_card",
    "root": {"type": "row", "children": [
        {"type": "svg", "svgAsset": SVG},
        {"type": "text", "bind": "video.title"},
        {"type": "button", "action": "@action/back"},
    ]},
}
ICON = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M2 2L20 12L2 22Z"/></svg>'


def cli(*args: str | Path):
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        code = main(["theme", *map(str, args), "--json"])
    return code, json.loads(stdout.getvalue())


class LayoutPackagingTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "src"
        self.out = self.root / "theme.rebtheme"
        (self.src / PATH).parent.mkdir(parents=True)
        self.manifest = self.src / "manifest.json"
        self.theme = self.src / "theme.json"
        self.manifest.write_text(json.dumps(MANIFEST), encoding="utf-8")
        self.theme.write_text(json.dumps({"layouts": REF}), encoding="utf-8")

    def test_minimal_without_requires_keeps_raw_bytes(self):
        # 宿主允许省略 requires；这正是只回报 capability 不足会漏掉的场景。
        data = b'{\r\n  "type": "text", "bind": "video.title"\r\n}\r\n'
        (self.src / PATH).write_bytes(data)
        (self.src / "layouts/unused.json").write_text('{"type":"text"}', encoding="utf-8")
        code, built = cli("build", self.src, self.out)
        self.assertEqual(code, 0, built)
        self.assertEqual(built["fileCount"], 3)
        self.assertIn("layouts/unused.json", "\n".join(built["warnings"]))
        with zipfile.ZipFile(self.out) as z:
            self.assertEqual(set(z.namelist()), {PATH, "manifest.json", "theme.json"})
            self.assertEqual(z.read(PATH), data)
        self.assertEqual(cli("validate", self.out)[0], 0)

    def test_required_capability_svg_round_trip_and_legacy_source(self):
        self.manifest.write_text(json.dumps({**MANIFEST, "requires": ["layout.dsl_v2"]}), encoding="utf-8")
        (self.src / PATH).write_bytes(json.dumps(LAYOUT).encode())
        (self.src / SVG).parent.mkdir(parents=True)
        (self.src / SVG).write_bytes(ICON)
        code, built = cli("build", self.src, self.out)
        self.assertEqual(code, 0, built)
        with zipfile.ZipFile(self.out) as z:
            self.assertEqual(z.read(PATH), (self.src / PATH).read_bytes())
            self.assertEqual(z.read(SVG), ICON)
        unpacked = self.root / "unpack"
        self.assertEqual(cli("unpack", self.out, unpacked)[0], 0)
        code, rebuilt = cli("build", unpacked, self.root / "again.rebtheme")
        self.assertEqual(code, 0, rebuilt)
        self.assertEqual(built["sha256"], rebuilt["sha256"])

        # 不声明布局的旧主题仍按普通设计令牌主题构建。
        self.manifest.write_text(json.dumps(MANIFEST), encoding="utf-8")
        self.theme.write_text('{"colors":{"primary":"#398BFF"}}', encoding="utf-8")
        code, legacy = cli("build", self.src, self.out)
        self.assertEqual(code, 0, legacy)
        self.assertNotIn(PATH, legacy["assets"])
        self.assertEqual(cli("validate", self.out)[0], 0)

    def test_missing_layout_rejects_source_and_previously_broken_archive(self):
        for args in [("validate", self.src), ("build", self.src, self.out)]:
            code, report = cli(*args)
            self.assertNotEqual(code, 0)
            self.assertIn(PATH, "\n".join(report["errors"]))
        self.assertFalse(self.out.exists())
        with zipfile.ZipFile(self.out, "w") as z:
            z.write(self.manifest, "manifest.json")
            z.write(self.theme, "theme.json")
        code, report = cli("validate", self.out)
        self.assertNotEqual(code, 0)
        self.assertIn(PATH, "\n".join(report["errors"]))
        self.assertFalse(validate_rebtheme_zip(self.out).ok)

    def test_layout_contract_and_bounds(self):
        chain = {"type": "text"}
        for _ in range(12):
            chain = {"type": "row", "children": [chain]}
        wide = {"type": "column", "children": [
            {"type": "row", "children": [{"type": "spacer"}] * 27} for _ in range(3)
        ]}
        cases = [
            (b"not JSON", "JSON"),
            (b" " * (MAX_LAYOUT_BYTES + 1), "字节"),
            (b'{"dslVersion":3,"root":{"type":"text"}}', "dslVersion"),
            (b'{"type":"unavailable"}', "节点类型"),
            (b'{"type":"button","action":"@action/unknown"}', "宿主动作"),
            (b'{"type":"slot"}', "slot ID"),
            (json.dumps({"type":"row","children":[{"type":"text"}] * 33}).encode(), "直接子节点"),
            (json.dumps(chain).encode(), "深度"),
            (json.dumps(wide).encode(), "节点总数"),
            (json.dumps(LAYOUT).encode(), "SVG 文件不存在"),
        ]
        for raw, message in cases:
            with self.subTest(message=message):
                (self.src / PATH).write_bytes(raw)
                code, report = cli("build", self.src, self.out)
                self.assertNotEqual(code, 0)
                self.assertIn(message, "\n".join(report["errors"]))
                self.assertFalse(self.out.exists())

    def test_invalid_declaration_or_svg_returns_errors(self):
        for overrides in [[], {"": PATH}, {"home.recommend": "other/file.json"},
                          {"disguise.calculator": PATH}, {"home.recommend": 2}]:
            with self.subTest(overrides=overrides):
                report = validate_manifest_and_theme(MANIFEST, {"layouts": overrides}, asset_files={})
                self.assertFalse(report.ok)
        for raw in (ICON + b" " * MAX_SVG_BYTES, b"<not-svg/>", b"<svg><not-a-supported-shape/></svg>"):
            with self.subTest(size=len(raw)):
                report = validate_manifest_and_theme(MANIFEST, {"layouts": REF},
                                                    asset_files={PATH: json.dumps(LAYOUT).encode(), SVG: raw})
                self.assertFalse(report.ok)
                self.assertIn(SVG, "\n".join(report.errors))

    def test_linked_layout_is_not_packaged(self):
        canonical = self.src / "real-file.json"
        canonical.write_text('{"type":"text"}', encoding="utf-8")
        try:
            (self.src / PATH).symlink_to(canonical)
        except OSError:
            self.skipTest("当前文件系统不支持测试符号链接")
        code, report = cli("build", self.src, self.out)
        self.assertNotEqual(code, 0)
        self.assertIn("符号链接", "\n".join(report["errors"]))
        self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
