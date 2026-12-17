# RE:哔哩终端插件架构与演进路线

本 SDK 在命令与内部注册模型（`rebili_sdk.plugin_registry`）上采用**通用插件层 + 专有协议层**分离设计，但严格区分**已正式落地能力**与**规划中能力**：

## 1. 已正式落地：`theme`（`.rebtheme` Schema v1）

- 对应主仓分支：[`zisekongling/BiliTerminal-RE`](https://github.com/zisekongling/BiliTerminal-RE) 的 `appearance_system_refactoring` 分支（本地工程目录名 `ReBiliClient`）
- 运行方式：纯数据 ZIP 包，安装期安全校验 + 解包资产，零第三方代码执行。
- 宿主已落地的完整生命周期：
  - `ThemePackageCodec` + `ThemeValidator` + `ThemeAssetManager`
  - `ThemeResolver`（7 层合并 + 5 级作用域 + `TracedValue` 溯源）
  - `DeclarativeLayoutApplier`（安全模板/非必要组件显隐/同容器重排）
  - `ThemeStore` + `ThemeStorePersistence`（15 秒试用 + 冷启崩溃自动回滚 + 脱敏导出）
  - 手表端 `ThemeManagerActivity`、`ThemeSettingsActivity`（全 8 种动态表单）、`ThemeSafeRecoveryActivity`（独立无依赖恢复页）

## 2. 已预留宿主接口：`extension`（通用功能扩展插件）

- 宿主 `HostExtensionContracts.kt` 已预留 `PageRegistry`、`ComponentRegistry`、`ActionRegistry`、`ExtensionSlot`。
- 当前边界：在通用插件系统的权限、签名与隔离机制落地前，**主题包禁止新增跨页功能入口或隐藏必留入口**。未来通用扩展落地后，可由其向插槽注册业务组件与操作，主题仅负责排版和视觉修饰。

## 3. 只读规划阶段：`playback-source`（播放与视频源插件）

- 对应主仓规划文档：`docs/superpowers/specs/2026-12-04-playback-source-plugin-roadmap.md`。
- 第一阶段将在 App 进程内建立 `VideoSource` / `SourceSession` / `PlaybackEngine` 解耦架构，B 站保留为首个内置源；**暂不开放第三方外部 APK/DEX 插件加载**。待宿主正式定稿外部协议后，本 SDK 将在 `rebili-sdk plugin` 与对应子命令下无缝接入。
