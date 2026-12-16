"""通用插件类型注册架构（预留未来扩展能力，同时明确当前宿主已落地的边界）。

对齐 `docs/superpowers/specs/2026-12-16-theme-plugins.md` 决定 6B（共享插件管理）
与 `docs/superpowers/specs/2026-12-04-playback-source-plugin-roadmap.md`：
- 当前 `appearance_system_refactoring` 分支已正式落地 `theme`（`.rebtheme` Schema v1，纯数据无代码）。
- `playback-source` 与 `extension`（通用页面/操作扩展）已预留类型描述与宿主四接口契约占位，
  在宿主安全隔离与外部加载机制正式定稿前处于规划态，禁止越界伪装可用。
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class PluginKindSpec:
    kind: str
    display_name: str
    status: str  # stable | planned
    package_extension: str | None
    allows_executable_code: bool
    schema_version: int | None
    host_branch: str
    summary: str
    supported_commands: tuple[str, ...]


PLUGIN_KINDS: dict[str, PluginKindSpec] = {
    "theme": PluginKindSpec(
        kind="theme",
        display_name="主题外观插件（.rebtheme）",
        status="stable",
        package_extension=".rebtheme",
        allows_executable_code=False,
        schema_version=1,
        host_branch="appearance_system_refactoring",
        summary=(
            "纯数据 ZIP 主题包，支持语义色板、明暗双色、圆角/描边/字号/行距、"
            "单页独立主题、组件级混搭、屏幕自适应规则、8 种专属声明式设置、"
            "声明式页面布局微调与包内静态字体/背景/图标资产。"
        ),
        supported_commands=("init", "validate", "build", "unpack", "inspect", "diff", "preview", "studio", "push"),
    ),
    "playback-source": PluginKindSpec(
        kind="playback-source",
        display_name="播放与视频源插件",
        status="planned",
        package_extension=None,
        allows_executable_code=False,
        schema_version=None,
        host_branch="main (roadmap only)",
        summary=(
            "规划中的视频源与播放内核解耦协议（VideoSource / SourceSession / PlaybackEngine）。"
            "当前仅处于只读规划阶段，第一阶段面向 App 内置模块，暂不开放第三方外部打包。"
        ),
        supported_commands=(),
    ),
    "extension": PluginKindSpec(
        kind="extension",
        display_name="通用功能扩展插件",
        status="planned",
        package_extension=None,
        allows_executable_code=False,
        schema_version=None,
        host_branch="appearance_system_refactoring (contracts reserved)",
        summary=(
            "宿主已预留 PageRegistry / ComponentRegistry / ActionRegistry / ExtensionSlot 四项契约，"
            "未来落地后允许注册新页面、业务组件与授权操作，并交由主题层排版渲染。"
        ),
        supported_commands=(),
    ),
}


def list_plugin_kinds() -> list[dict[str, Any]]:
    return [asdict(spec) for spec in PLUGIN_KINDS.values()]


def get_plugin_kind(kind: str) -> PluginKindSpec | None:
    return PLUGIN_KINDS.get(kind)
