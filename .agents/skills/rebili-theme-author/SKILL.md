---
name: rebili-theme-author
description: 从零设计、编写、分文件组织、调优并打包 RE:哔哩终端（ReBiliClient）的 .rebtheme Schema v1 主题插件。当用户要求创建新主题、制作配色包/单页主题/组件混搭包/可配置主题、或修改现有 .rebtheme 工程时触发。
---

# RE:哔哩终端 `.rebtheme` 主题插件开发指南（AI Agent 执行规程）

## 适用范围

用于开发面向 RE:哔哩终端 `appearance_system_refactoring` 分支的 `.rebtheme` Schema v1 纯数据主题包。

## 第 1 步：先查宿主契约，确认需求边界

在写任何 JSON 前，先运行：

```bash
rebili-sdk contracts --json
```

向用户确认（若未明确）：
1. **作用域**：全局完整主题（`minimal` / `modular` / `configurable`）、单页独立主题（`single-page`）、还是仅卡片/按钮组件混搭（`component-mixin`）？
2. **明暗支持**：仅暗色，还是暗色 + 独立亮色校色？
3. **交互定制**：是否需要手表端专属设置页（`settings[]`）或圆/方屏自适应规则（`rules[]`）？

## 第 2 步：初始化 AI 友好的工程骨架

```bash
rebili-sdk theme init my-theme \
  --id org.example.my_theme \
  --name "示例主题" \
  --author "作者名" \
  --template modular \
  --json
```

模板选择原则：
- `minimal`：仅改主色/圆角/描边，根目录只需 `manifest.json` + `theme.json`。
- `modular`（推荐完整主题）：拆分为 `colors/dark.json`、`colors/light.json`、`pages/<pageId>.json`、`rules.json`、`settings.json`，打包时由 SDK 自动校验冲突并编译合并为标准单文件 `theme.json`，直接兼容当前 APK。
- `single-page`：仅影响单个页面（如 `video.detail`），不污染全局或首页。
- `component-mixin`：仅影响指定组件（如 `card`），供用户在手表端混搭。
- `configurable`：内置 `settings[]` 与实时 `bindTarget`，手表端 `ThemeSettingsActivity` 自动生成动态表单。

## 第 3 步：设计配色、排版、布局与资产（关键规则）

1. **核心 13 色键**（宿主 `ThemePackageCodec` 直接解析）：
   `primary`、`primaryDark`、`primaryLight`、`secondary`、`surface`、`card`、`background`、`textPrimary`、`textSecondary`、`onPrimary`、`onSurface`、`error`、`link`。
   - 务必同时给 `onPrimary` 显式高对比色，保证实心主按钮文字清晰。
   - 若同时做亮色，须在 `colors/light.json`（或 `theme.json` 的 `light.colors`）中重新校准 `background`/`surface`/`card`/`textPrimary`/`textSecondary`/`link`，切忌直接复用暗色背景！
2. **六种显式值语义**：
   - 省略字段 = 未指定（继承下层）；
   - `"0dp"` / `0` = 显式零值（例如强制直角卡片或 0dp 描边，覆盖父主题）；
   - `"@off"` = 显式关闭（例如在低功耗规则中关闭 `glassEnabled` 和 `ambientGlowEnabled`）；
   - `"@inherit"` / `"@follow"` = 显式继承或跟随基础主题。
3. **手表多屏规则（`rules[]`）**：
   - 使用 `shape`（`round`/`square`/`rect`）、`maxWidthDp`、`minWidthDp`、`minFontScale`、`maxApiLevel`、`lowPowerOnly`。
   - 推荐至少补一条 `maxWidthDp: 200` 紧凑屏字号收紧规则 + 一条 `lowPowerOnly: true` 关闭玻璃与氛围光的规则。
   - 严禁使用物理 PPI！
4. **专属声明式设置（`settings[]`）**：
   - 支持 8 种类型：`section` / `switch` / `single_choice` / `slider` / `number` / `color` / `image` / `font`。
   - 需要实时生效时，`bindTarget` 必须从 `rebili-sdk contracts --json` 的 `settingBindTargets`（20 项白名单）中选择，如 `colors.primary`、`shapes.cardRadiusDp`、`effects.glassEnabled`、`typography.fontAsset`。
   - 严禁绑定 `global.*` 或 `prefs.*`。
5. **声明式页面布局（`pages.<pageId>`）**：
   - 可设置 `template`（必须在页面 `allowed_templates` 内，如 `compact`）、`hiddenComponents`（如 `["topbar_clock"]`）、`reorderedComponents`。
   - 严禁隐藏 `topbar_back`、`topbar_title`、`action_play`、`action_play_pause`；严禁写 `addActions` 跨页引入功能或 `newEntries`；严禁覆盖 `disguise.calculator` / `disguise.bluetooth`。
6. **包内静态资产**：
   - 字体放 `assets/fonts/*.ttf|otf|ttc`（≤ 8 MiB，需真实魔数）并在 `typography.fontAsset` 引用；
   - 背景放 `assets/backgrounds/*.png|jpg|jpeg|webp`（≤ 4 MiB，≤ 2048×2048）并在 `effects.backgroundAsset` 引用；
   - 图标放 `assets/icons/*.png|webp`（≤ 512 KiB，建议 ≤ 128×128）并在 `icons` 映射（如 `"icon_back": "assets/icons/back.png"`）。

## 第 4 步：自动化校验与自修复闭环

每次编辑完成后，必须跑完以下 4 条命令并确认 `ok: true`：

```bash
rebili-sdk theme validate my-theme --json
rebili-sdk theme inspect my-theme --screen round_466 --json
rebili-sdk theme inspect my-theme --screen rect_378x496 --light --json
rebili-sdk theme build my-theme dist/my-theme.rebtheme --json
```

检查要点：
- `errors` 必须为空数组 `[]`。
- 检查 `contrastChecks`：确保暗色和亮色的 `textPrimary / background`、`textPrimary / card` ≥ 4.5:1，`textSecondary / card`、`onPrimary / primary`、`link / background` ≥ 3.0:1；若不达标则调整色值重新校验。
- 生成离线预览 HTML 或提示用户运行 `rebili-sdk theme studio my-theme` 做视觉确认：

```bash
rebili-sdk theme preview my-theme dist/preview.html --json
```
