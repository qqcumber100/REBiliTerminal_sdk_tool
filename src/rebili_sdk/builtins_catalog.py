"""宿主内置 9 套主题定义目录（2 套基础风格 + 7 套明暗配色）。

色值与参数严格同步自 `BuiltinThemeCatalog.kt`、`ColorScheme.kt` 及 `tools/appearance/themes_source.json`。
"""

from __future__ import annotations

from typing import Any

STYLE_M3_ID = "builtin.material3"
STYLE_CLASSIC_ID = "builtin.classic"
DEFAULT_SCHEME_ID = "builtin.scheme.classic_terminal"

_BASE_M3_TOKENS: dict[str, Any] = {
    "typography": {
        "pageTitleSp": "14sp",
        "cardTitleSp": "13sp",
        "bodySp": "13sp",
        "captionSp": "11sp",
        "lineSpacingMultiplier": 1.0,
    },
    "shapes": {
        "cardRadiusDp": "6dp",
        "buttonRadiusDp": "6dp",
        "dialogRadiusDp": "6dp",
        "cardStrokeDp": "0dp",
    },
    "effects": {
        "glassEnabled": "@off",
        "glassPreset": "balanced",
        "ambientGlowEnabled": "@off",
    },
    "components": {
        "switchWidgetKind": "m3_material_switch",
        "menuStyle": "icon",
        "videoCardStyle": "default",
    },
}

_BUILTIN_SCHEMES: list[dict[str, Any]] = [
    {
        "id": "builtin.scheme.classic_terminal",
        "name": "经典终端",
        "dark": {
            "primary": "#FFFF6699",
            "primaryDark": "#FFE84B85",
            "primaryLight": "#FFFF8CB0",
            "secondary": "#FFFFB3CA",
            "background": "#FF000000",
            "surface": "#FF262626",
            "card": "#CC262626",
            "textPrimary": "#FFEBE0E2",
            "textSecondary": "#FFB8AEB2",
            "onPrimary": "#FFFFFFFF",
            "onSurface": "#FFEBE0E2",
            "error": "#FFE84B85",
            "link": "#FF66CCFF",
        },
        "light": {
            "primary": "#FFFF6699",
            "primaryDark": "#FFE84B85",
            "primaryLight": "#FFD9437A",
            "secondary": "#FFFFB3CA",
            "background": "#FFEBDFCF",
            "surface": "#FFF6EDDF",
            "card": "#CCFDF6EC",
            "textPrimary": "#FF2A2326",
            "textSecondary": "#FF6B6266",
            "onPrimary": "#FFFFFFFF",
            "onSurface": "#FF2A2326",
            "error": "#FFE84B85",
            "link": "#FF1E88C8",
        },
    },
    {
        "id": "builtin.scheme.bilibili_pink",
        "name": "B站粉",
        "dark": {
            "primary": "#FFFF6699",
            "primaryDark": "#FFE84B85",
            "primaryLight": "#FFFF8CB0",
            "secondary": "#FFFFB3CA",
            "background": "#FF1B1B24",
            "surface": "#FF24242E",
            "card": "#FF2A2A35",
            "textPrimary": "#FFF0E8EC",
            "textSecondary": "#FFB0A0AA",
            "onPrimary": "#FFFFFFFF",
            "onSurface": "#FFF0E8EC",
            "error": "#FFE84B85",
            "link": "#FF66CCFF",
        },
        "light": {
            "primary": "#FFFF6699",
            "primaryDark": "#FFE84B85",
            "primaryLight": "#FFE84B85",
            "secondary": "#FFFFB3CA",
            "background": "#FFF4E7DF",
            "surface": "#FFFAF0E8",
            "card": "#FFFEF7F1",
            "textPrimary": "#FF2B2026",
            "textSecondary": "#FF6B5862",
            "onPrimary": "#FFFFFFFF",
            "onSurface": "#FF2B2026",
            "error": "#FFE84B85",
            "link": "#FF1A8FD8",
        },
    },
    {
        "id": "builtin.scheme.zhihu_blue",
        "name": "知乎蓝",
        "dark": {
            "primary": "#FF056DE8",
            "primaryDark": "#FF0354B5",
            "primaryLight": "#FF3B8AF2",
            "secondary": "#FF6DB0FF",
            "background": "#FF1B1B24",
            "surface": "#FF24242E",
            "card": "#FF2A2A35",
            "textPrimary": "#FFF0F7FF",
            "textSecondary": "#FF8BB8E8",
            "onPrimary": "#FFFFFFFF",
            "onSurface": "#FFF0F7FF",
            "error": "#FFFF4D4F",
            "link": "#FF6DB0FF",
        },
        "light": {
            "primary": "#FF056DE8",
            "primaryDark": "#FF0354B5",
            "primaryLight": "#FF2F7FE6",
            "secondary": "#FF6DB0FF",
            "background": "#FFEEE9E1",
            "surface": "#FFF6F1E9",
            "card": "#FFFBF8F1",
            "textPrimary": "#FF15202E",
            "textSecondary": "#FF4F5F73",
            "onPrimary": "#FFFFFFFF",
            "onSurface": "#FF15202E",
            "error": "#FFFF4D4F",
            "link": "#FF0A63C9",
        },
    },
    {
        "id": "builtin.scheme.iqiyi_green",
        "name": "爱奇艺绿",
        "dark": {
            "primary": "#FF00DC5A",
            "primaryDark": "#FF00B347",
            "primaryLight": "#FF33E67A",
            "secondary": "#FF66F0A3",
            "background": "#FF1B1B24",
            "surface": "#FF24242E",
            "card": "#FF2A2A35",
            "textPrimary": "#FFE6FDF0",
            "textSecondary": "#FF80E6AB",
            "onPrimary": "#FF000000",
            "onSurface": "#FFE6FDF0",
            "error": "#FFFF4D4F",
            "link": "#FF66F0A3",
        },
        "light": {
            "primary": "#FF00A84E",
            "primaryDark": "#FF008A3F",
            "primaryLight": "#FF00873E",
            "secondary": "#FF33D47A",
            "background": "#FFEDEADC",
            "surface": "#FFF5F1E6",
            "card": "#FFFBF8F0",
            "textPrimary": "#FF13241A",
            "textSecondary": "#FF4A6656",
            "onPrimary": "#FFFFFFFF",
            "onSurface": "#FF13241A",
            "error": "#FFFF4D4F",
            "link": "#FF008A3F",
        },
    },
    {
        "id": "builtin.scheme.purple_fantasy",
        "name": "紫色空灵",
        "dark": {
            "primary": "#FF7B2CBF",
            "primaryDark": "#FF5A1F8F",
            "primaryLight": "#FF9B59D0",
            "secondary": "#FFBA7FE8",
            "background": "#FF1B1B24",
            "surface": "#FF24242E",
            "card": "#FF2A2A35",
            "textPrimary": "#FFF5EBFC",
            "textSecondary": "#FFC4A8E0",
            "onPrimary": "#FFFFFFFF",
            "onSurface": "#FFF5EBFC",
            "error": "#FFFF4D4F",
            "link": "#FFC9A0F0",
        },
        "light": {
            "primary": "#FF7B2CBF",
            "primaryDark": "#FF5A1F8F",
            "primaryLight": "#FF8A45C8",
            "secondary": "#FFBA7FE8",
            "background": "#FFF2E8E1",
            "surface": "#FFF8F0E9",
            "card": "#FFFDF7F1",
            "textPrimary": "#FF231A2E",
            "textSecondary": "#FF5D4D70",
            "onPrimary": "#FFFFFFFF",
            "onSurface": "#FF231A2E",
            "error": "#FFFF4D4F",
            "link": "#FF6A22AD",
        },
    },
    {
        "id": "builtin.scheme.rainbow_fantasy",
        "name": "彩虹幻境",
        "dark": {
            "primary": "#FFFF6B6B",
            "primaryDark": "#FFCC5555",
            "primaryLight": "#FFFFE66D",
            "secondary": "#FFFF8E8E",
            "background": "#FF1B1B24",
            "surface": "#FF24242E",
            "card": "#FF2A2A35",
            "textPrimary": "#FFFFF5F5",
            "textSecondary": "#FFFFAFAF",
            "onPrimary": "#FFFFFFFF",
            "onSurface": "#FFFFF5F5",
            "error": "#FFFF4D4F",
            "link": "#FF45B7D1",
        },
        "light": {
            "primary": "#FFF25C5C",
            "primaryDark": "#FFC94444",
            "primaryLight": "#FFB87D00",
            "secondary": "#FFFF8E8E",
            "background": "#FFF5E7DA",
            "surface": "#FFFAF0E5",
            "card": "#FFFEF7EF",
            "textPrimary": "#FF2D1D1D",
            "textSecondary": "#FF6D5454",
            "onPrimary": "#FFFFFFFF",
            "onSurface": "#FF2D1D1D",
            "error": "#FFFF4D4F",
            "link": "#FF1F8FB0",
        },
    },
    {
        "id": "builtin.scheme.classic_gray",
        "name": "经典灰",
        "dark": {
            "primary": "#FF8787FB",
            "primaryDark": "#FF6B6BDC",
            "primaryLight": "#FFA3A3FD",
            "secondary": "#FFC8C8FF",
            "background": "#FF1B1B24",
            "surface": "#FF24242E",
            "card": "#FF2A2A35",
            "textPrimary": "#FFEBE0E2",
            "textSecondary": "#FFA09098",
            "onPrimary": "#FFFFFFFF",
            "onSurface": "#FFEBE0E2",
            "error": "#FFE84B85",
            "link": "#FF66CCFF",
        },
        "light": {
            "primary": "#FF6E6EE6",
            "primaryDark": "#FF5555C8",
            "primaryLight": "#FF6464DC",
            "secondary": "#FFA3A3FD",
            "background": "#FFF0E8E1",
            "surface": "#FFF7F1E9",
            "card": "#FFFCF7F1",
            "textPrimary": "#FF1E1E2A",
            "textSecondary": "#FF595968",
            "onPrimary": "#FFFFFFFF",
            "onSurface": "#FF1E1E2A",
            "error": "#FFE84B85",
            "link": "#FF1E88C8",
        },
    },
]


def build_builtin_themes() -> dict[str, dict[str, Any]]:
    """返回内置 9 套主题映射：`theme_id -> {"manifest": ..., "theme": ...}`。"""
    catalog: dict[str, dict[str, Any]] = {}

    catalog[STYLE_M3_ID] = {
        "manifest": {
            "schemaVersion": 1,
            "id": STYLE_M3_ID,
            "name": "Material 3",
            "author": "ReBiliClient",
            "version": "1.0.0",
            "requires": [],
            "optional": [],
            "supportedScopes": ["global"],
            "source": "BUILTIN",
        },
        "theme": {
            **_BASE_M3_TOKENS,
            "light": dict(_BASE_M3_TOKENS),
        },
    }

    classic_tokens = {
        "shapes": {"cardStrokeDp": "1dp"},
        "components": {
            "switchWidgetKind": "classic_switch_material",
            "menuStyle": "text",
        },
    }
    catalog[STYLE_CLASSIC_ID] = {
        "manifest": {
            "schemaVersion": 1,
            "id": STYLE_CLASSIC_ID,
            "name": "经典",
            "author": "ReBiliClient",
            "version": "1.0.0",
            "extends": STYLE_M3_ID,
            "requires": [],
            "optional": [],
            "supportedScopes": ["global"],
            "source": "BUILTIN",
        },
        "theme": {
            **classic_tokens,
            "light": dict(classic_tokens),
        },
    }

    for scheme in _BUILTIN_SCHEMES:
        catalog[scheme["id"]] = {
            "manifest": {
                "schemaVersion": 1,
                "id": scheme["id"],
                "name": scheme["name"],
                "author": "ReBiliClient",
                "version": "1.0.0",
                "extends": STYLE_M3_ID,
                "requires": [],
                "optional": [],
                "supportedScopes": ["global", "page"],
                "source": "BUILTIN",
            },
            "theme": {
                "colors": dict(scheme["dark"]),
                "light": {"colors": dict(scheme["light"])},
            },
        }

    return catalog


def get_host_default_palette(is_light: bool) -> dict[str, str]:
    """宿主兜底色板（对齐 `ThemeResolver.kt` 的 `ClassicTerminal`）。"""
    first = _BUILTIN_SCHEMES[0]
    return dict(first["light"] if is_light else first["dark"])
