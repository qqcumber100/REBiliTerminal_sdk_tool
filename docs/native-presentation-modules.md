# 可调原生界面模块

`.rebtheme` 是静态数据，不执行主题代码。通过独立的圆盘、菜单、角滑和消息模块参数，作者可以复用终端的播放、打开菜单、输入和返回功能；无需复刻平台行为或复制 Java 代码。颜色和图标不会授予新的触摸权限。

## 从能安装的例子开始

- [腕上轨道](../examples/30-orbit-dial/theme.json)：四态圆盘、非等角按钮、更多区滚动槽、双极循环扇叶、可选快捷面板、圆角私信。**长按播放打开原生睡眠定时**，对应参考 Java 的行为。
- [站台读屏](../examples/31-station-reader/theme.json)：换成线性大字播放器、普通轮盘、窄圆角留言，**播放键长按后慢转细调、快转粗调**。这是草图的增强选项，不是原版的睡眠定时。此设置不改变视频底部进度条或全屏横划操作。

```sh
rebili-sdk theme build examples/30-orbit-dial orbit.rebtheme --json
rebili-sdk theme validate orbit.rebtheme --json
rebili-sdk theme native-plan orbit.rebtheme --json
rebili-sdk theme native-plan orbit.rebtheme --host-inventory older-host.json --json
rebili-sdk contracts --json
```

把模块写进 `theme.json.nativeModules`，并在 `manifest.json` 的 `optional` **或** `requires` 声明同名键，只能一处一次。可选模块遇到旧宿主会回到已有布局；必需模块不受支持则整包拒绝。旧包不含该块，行为不变。未知可选模块不会进入原生对象或被执行；通过较老宿主重新导出，无法保留它不认识的配置，编辑请保留原始工程。导入拒绝已知模块的损坏值，不把拼错的配置当成功。

| 能力键 | 可调内容 | 保留给宿主 |
| --- | --- | --- |
| `player.controls_v2` | 按按钮 ID 定角、半径、更多区弧槽、`inherit/sleep_timer/velocity_seek` | 需要旧 HUD 或完整四态作底；锁定、无障碍退出、媒体和时间控制仍走原生 |
| `menu.wheel_v2` | `fixedPolesCyclic/adaptive`，中心预选标签、内外半径、扇叶间隙。固定模式超过 8 项预留两个翻页槽，9 项为 6+3 | 数据、过滤及点击分发来自原菜单；拖动能预选但松手不导航 |
| `navigation.quick_panel_v1` | 角落、阈值、弧形间距、标签、边缘渐隐、表冠和四个安全目的地 | 只能引用此包的一个无绑定、默认关闭的 switch；导入不等于启用。宿主决定页面与可用目的地 |
| `message.presentation_v2` | 消息气泡、间距、输入工具列；`ordinaryDialog` 只选普通弹层几何 | 内容、图片选择/发送、登录、权限和危险确认始终原生 |

所有字段、范围和枚举见 [编辑器 Schema](../schemas/native-modules.schema.json)。CLI 还校验跨字段关系（如角距与速度阈值）及 manifest/settings 之间的引用；Schema 本身不能替代构建。配合旧宿主混搭时，显式导出 `player` 的包还须自带一份旧版 `player.hud`，仅给四态还不够；两个示例都带有可操作的单态退路。模块省略整个块才继承父包对应模块；子包明确给一个模块时整块替换，省略的字段按该模块的宿主默认值处理。同 ID 设置不会借走父包角滑授权。用户选择「原生」、隔离页面或无障碍保护均优先于主题。

## 原生图形与配色

对带非空文字的普通 DSL `button`，可在 manifest 声明 `assets.host_glyphs_v1` 后使用 `"hostGlyph":"back"`。只允许 `back/play/pause/clock/sleep` 五个公开别名；不能指定任意 drawable 名、路径或 URI，也不能同时设置 `svgAsset`。图标跟随按钮文字的最终颜色；老宿主忽略装饰，文字与动作仍在。主菜单动态模板使用已有 `showIcons`，不会接管条目的图标或动作。

颜色沿用宿主现有语义令牌：原生默认 → 父主题 → 当前主题/页面 → 混搭/屏幕规则 → 用户显式选择 → 可读性与隔离保护。两个示例均提供独立亮暗配色。离线 `native-plan` 验证协议支持和静态退路，不声称已模拟真实触感或登录状态。

## 联合验收

安装 Android SDK 后，在 SDK 项目运行 `python tools/check_native_host.py /path/to/BiliTerminal-RE`（可传 `--offline --gradle /path/to/gradle`）。它通过独立 SDK 构建两个包，把实际 ZIP 交给 Kotlin 宿主导入器，并测试导出重装、混搭、未知可选、拒绝必需、无障碍与设置归属。设置 `REBILI_HOST_CHECKOUT` 后运行 SDK 单测，还将逐字节比对公开 inventory 和四个模块的 Python 校验器。
