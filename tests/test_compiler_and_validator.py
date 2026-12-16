"""测试多文件编译器冲突检测、ZIP 安全防护、资产魔数检验与协议校验。"""

from __future__ import annotations

import io
import json
from pathlib import Path
import struct
import tempfile
import unittest
import zipfile
import zlib

from rebili_sdk.compiler import compile_theme_directory
from rebili_sdk.packager import build_rebtheme, unpack_rebtheme
from rebili_sdk.validator import validate_manifest_and_theme, validate_rebtheme_zip

VALID_MANIFEST = {
    "schemaVersion": 1,
    "id": "org.example.ocean",
    "name": "深海",
    "author": "测试作者",
    "version": "1.0.0",
    "extends": "builtin.material3",
    "requires": ["colors.semantic"],
    "optional": ["effects.glass"],
    "supportedScopes": ["global", "page"],
}

VALID_THEME = {
    "colors": {"primary": "#398BFF", "secondary": "#24C8D8"},
    "shapes": {"cardRadiusDp": "12dp", "cardStrokeDp": "1dp"},
}


def _zip_bytes(entries: list[tuple[str, bytes | str]]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, content in entries:
            data = content.encode("utf-8") if isinstance(content, str) else content
            zf.writestr(name, data)
    return buf.getvalue()


def _make_png(w: int = 16, h: int = 16) -> bytes:
    def _chunk(ctype: bytes, data: bytes) -> bytes:
        c = ctype + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + b"\x22\xd3\xee\xff" * w for _ in range(h))
    return (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
        + _chunk(b"IDAT", zlib.compress(raw))
        + _chunk(b"IEND", b"")
    )


class CompilerAndValidatorTest(unittest.TestCase):
    def test_modular_compile_and_deterministic_build_unpack(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src"
            (src / "colors").mkdir(parents=True)
            (src / "pages").mkdir(parents=True)
            (src / "assets/icons").mkdir(parents=True)
            (src / "manifest.json").write_text(json.dumps(VALID_MANIFEST), encoding="utf-8")
            (src / "theme.json").write_text(json.dumps({"shapes": {"cardRadiusDp": "12dp"}}), encoding="utf-8")
            (src / "colors/dark.json").write_text(json.dumps({"primary": "#398BFF"}), encoding="utf-8")
            (src / "colors/light.json").write_text(json.dumps({"primary": "#0284C7"}), encoding="utf-8")
            (src / "pages/video.detail.json").write_text(json.dumps({"template": "compact"}), encoding="utf-8")
            (src / "assets/icons/badge.png").write_bytes(_make_png())
            (src / "icons.json").write_text(json.dumps({"badge": "assets/icons/badge.png"}), encoding="utf-8")

            out1 = Path(tmp) / "a.rebtheme"
            out2 = Path(tmp) / "b.rebtheme"
            res1 = build_rebtheme(src, out1)
            res2 = build_rebtheme(src, out2)
            self.assertTrue(res1["ok"], res1)
            self.assertEqual(res1["sha256"], res2["sha256"])

            unpacked = Path(tmp) / "unpacked"
            u_res = unpack_rebtheme(out1, unpacked)
            self.assertTrue(u_res["ok"])
            self.assertIn("assets/icons/badge.png", u_res["extractedFiles"])

    def test_compiler_rejects_same_level_duplicate_key_conflict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "conflict"
            (src / "colors").mkdir(parents=True)
            (src / "manifest.json").write_text(json.dumps(VALID_MANIFEST), encoding="utf-8")
            (src / "theme.json").write_text(json.dumps({"colors": {"primary": "#112233"}}), encoding="utf-8")
            (src / "colors/dark.json").write_text(json.dumps({"primary": "#445566"}), encoding="utf-8")
            comp = compile_theme_directory(src)
            self.assertFalse(comp.ok)
            self.assertTrue(any("冲突" in e for e in comp.errors))

    def test_zip_security_blocks_traversal_duplicates_executables_and_bomb(self) -> None:
        bad_zip = _zip_bytes([
            ("manifest.json", json.dumps(VALID_MANIFEST)),
            ("theme.json", json.dumps(VALID_THEME)),
            ("../evil.txt", "boom"),
            ("/etc/passwd", "boom"),
            ("theme.json", json.dumps(VALID_THEME)),
            ("hack.dex", b"dex"),
        ])
        rep = validate_rebtheme_zip(bad_zip)
        self.assertFalse(rep.ok)
        self.assertTrue(any("穿越" in e for e in rep.errors))
        self.assertTrue(any("绝对路径" in e for e in rep.errors))
        self.assertTrue(any("重复条目" in e for e in rep.errors))
        self.assertTrue(any("可执行" in e for e in rep.errors))

        bomb_zip = _zip_bytes([
            ("manifest.json", json.dumps(VALID_MANIFEST)),
            ("theme.json", json.dumps(VALID_THEME)),
            ("assets/pad.txt", b"0" * (2 * 1024 * 1024)),
        ])
        rep_bomb = validate_rebtheme_zip(bomb_zip)
        self.assertFalse(rep_bomb.ok)
        self.assertTrue(any("压缩炸弹" in e for e in rep_bomb.errors))

    def test_asset_magic_and_pixel_bounds_checked(self) -> None:
        fake_png = _zip_bytes([
            ("manifest.json", json.dumps(VALID_MANIFEST)),
            ("theme.json", json.dumps({**VALID_THEME, "icons": {"ic": "assets/icons/fake.png"}})),
            ("assets/icons/fake.png", b"NOT_A_REAL_PNG"),
        ])
        rep = validate_rebtheme_zip(fake_png)
        self.assertFalse(rep.ok)
        self.assertTrue(any("魔数" in e for e in rep.errors))

        huge_png = _zip_bytes([
            ("manifest.json", json.dumps(VALID_MANIFEST)),
            ("theme.json", json.dumps({**VALID_THEME, "effects": {"backgroundAsset": "assets/backgrounds/big.png"}})),
            ("assets/backgrounds/big.png", _make_png(2050, 10)),
        ])
        rep_huge = validate_rebtheme_zip(huge_png)
        self.assertFalse(rep_huge.ok)
        self.assertTrue(any("2048" in e for e in rep_huge.errors))

    def test_rejects_disguise_override_cycle_ppi_and_sensitive_leak(self) -> None:
        bad_m = {**VALID_MANIFEST, "extends": VALID_MANIFEST["id"], "requires": ["unknown.cap"]}
        bad_t = {
            **VALID_THEME,
            "pages": {
                "disguise.calculator": {"colors": {"primary": "#FF0000"}},
                "home.recommend": {"addActions": ["action_watch_later"], "hiddenComponents": ["topbar_back"]},
            },
            "rules": [{"id": "bad_ppi", "when": {"physicalPpi": 320}, "apply": {"shapes": {"cardRadiusDp": "8dp"}}}],
            "settings": [{"id": "leak", "title": "坏绑定", "type": "switch", "default": "false", "bindTarget": "global.theme"}],
            "meta": {"cookie": "SESSDATA=abc", "path": "C:\\Users\\alice\\bg.png"},
        }
        rep = validate_manifest_and_theme(bad_m, bad_t)
        self.assertFalse(rep.ok)
        joined = "\n".join(rep.errors)
        for keyword in ("循环继承", "未知必需能力", "独立隔离伪装页", "跨页", "必留组件", "物理 PPI", "全局偏好", "敏感信息"):
            self.assertIn(keyword, joined)


if __name__ == "__main__":
    unittest.main()
