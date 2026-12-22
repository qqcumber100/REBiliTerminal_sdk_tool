# Qookie 扇叶主菜单（`menu.surface` + `menu.fan_v1`）

按 `Re-BiliTerminal` 已落地的 `WheelMenuView`（`STYLE_FAN` / `gen_fan`）与 `QookieWheelPaging` 移植的圆屏扇叶主菜单。只使用公开的 `menu.surface_v1` + `menu.fan_v1` 与可选 `menu.wheel_v2`。`moduleExports: ["menu"]`，可独立使用或与 [`32-qookie-player`](../32-qookie-player/)、[`33-qookie-wheel-menu`](../33-qookie-wheel-menu/) 在主题模块混搭里组合。

## 以终端落地为准（相对 `-UI-` 图纸的改动）

图纸 `gen_第12次修正.py` 的 `gen_fan()` 是 `rin=56 / 图标中径 112 / 外缘 167 / 细分隔线` 的草图；终端 `WheelMenuView` 落地后逐项变化：

| 项 | 图纸 `gen_fan()` | 终端 `WheelMenuView(STYLE_FAN)` 已落地 | 本包 |
| --- | --- | --- | --- |
| 整盘缩放 | 440 设计域 | `MENU_SCALE_BOOST = 1.25` | 按 233dp 圆屏折算：1 设计单位 = 0.662dp |
| 扇叶本体 | 8 等分扇形，只画从 56 到 167 的分隔线 | 每片扇形本身就是按钮本体（不是扇形里套圆形按钮）；`buildSector` 从 `FAN_INNER_R=56` 到 `FAN_OUTER_R=180`，相邻扇形共享边界 | `menuGeometry: "fan"`：整片扇叶（`inner..outer`）铺色并作为命中区；模板仅是中径标签，不画圆形按钮底 |
| 外半径 | `R-8=167` | **A1 改动**：`FAN_OUTER_R=180`，×1.25 后 `225 > 220`，扇叶铺满并溢出屏幕边缘，分隔线同步延伸到 180 | `outerRadiusFraction: 1.0`（协议上限；终端 `180/176≈1.023`，被裁到屏幕半径 116.5dp，差约 2.6dp） |
| 内半径 | `rin=56` | `FAN_INNER_R=56`（约 37.1dp） | `innerRadiusFraction: 0.318`（`56/176`）；宿主会用中心保护 `max(保护半径≈46dp, 37.1dp)` 抬高实际内径，见差异 |
| 扇叶底色/描边 | 无填充 | `sectorFill = 0x4D262626`、`sectorStroke = #363636` 0.5dp；分隔线 `light`（白 40%）粗 1.5 从 56 画到 180 | 扇叶底色用模板 `bg: #4D262626`；宿主扇叶只填色不描边，用 `sectorGapDeg: 2` 的 2° 缝隙表现分隔 |
| 图标 | 中径 112，放大 1.35 | `FAN_RING=112`，仍按 `BUTTON_R×0.62` 绘制（约 31dp 直径）；高亮 tint 主题色 | 标签节点中心放在 112 设计中径（约 74.1dp）：`radiusFraction 0.816`；图标为宿主 `showIcons` 14dp |
| 中心关闭键 | `rin=56` 圆 + `rin-8=48` 内圈 + X（半长 26） | 外圈 56 仅分割线 + `CANCEL_INNER_R=48` 按钮（`icon_qookie_close`） | `layouts/menu-main.json` 在 `menu_items` 槽上叠层：`74.2dp` 分割环 + `63.6dp` 圆底按钮（`@action/back`）+ `39.4dp` 圆头 X；见下方说明 |
| 名称 | 无 | 可选常驻 10sp、最多 2 字、半径 `FAN_RING+38+12=162`（默认关）；长按 350ms 中心显示名称 | 宿主模板按钮自带 `menu.label` 文字，见差异 |
| 分页 | 无 | `QookieWheelPaging`：≤8 一页；>8 每页 6 内容 + 12 点上翻 / 6 点下翻，循环 | `pageSize: 8` + `paging: "fixedPolesCyclic"` |
| 按压/转场 | 无 | 按压 0.86 缩小 + `0x45` 白叠层；表冠滚动 ±45°；翻页 alpha 淡入 | 宿主原生按压态 |

## 关键文件

- `manifest.json`：`requires: layout.dsl_v2, menu.surface_v1, menu.fan_v1`（扇叶必须声明 `menu.fan_v1`）；`optional: menu.wheel_v2`；`moduleExports: ["menu"]`。
- `theme.json`：Qookie 配色 + `nativeModules.menu.wheel_v2 = { paging: fixedPolesCyclic, centerPreview: label, innerRadiusFraction: 0.318, outerRadiusFraction: 1.0, sectorGapDeg: 2 }`；`layouts` 同时声明 `menu.surface` 与 `menu.main`。
- `layouts/menu.json`：`menu.surface` 根 `radial`，`items: menu.enabled`、`pageSize: 8`、`activation: tap`、`showIcons: true`、`menuGeometry: fan`、`radiusFraction: 0.816`、`bg: $transparent`；模板 `bind: menu.label`、`40×32dp`、`bg #4D262626`、文字 10sp `#FFFFFF`。模板刻意不写 `radiusDp`：`40×32dp` 只是名称 + 图标的标签布局尺寸，宿主 `MenuSurfaceView` 在扇叶模式下把每个模板 `TextView` 的背景清空（`v.background = null`），`MenuFanBlades` 用模板 `bg` 直接填充整片扇区，`MenuFanBand.hit()` 按半径 + 角度整片命中——**整片扇叶本身是按钮，不是圆形按钮**。
- `layouts/menu-main.json`：`menu.main` 整页骨架，根 `stack` 叠 `slot(menu_items)` → `assets/icons/center_ring.svg`（74.2dp）→ 63.6dp 圆底按钮（`action: @action/back`、`#131313` + `#363636` 0.5dp）→ `assets/icons/ic_close.svg`（39.4dp，白）。
- `assets/icons/center_ring.svg`、`assets/icons/ic_close.svg`：中心分割环（`CANCEL_R=56` × 0.662）与圆头 X（终端 `icon_qookie_close`，24 viewBox / 6→18 / 2.6 线宽转填充轮廓）。

几何换算（233dp 圆屏）：`112 × 0.662 = 74.13dp`；按钮对角线 `√(40²+32²)=51.23dp`；`(233−51.23)/2 × 0.816 = 74.15dp`。扇叶内径 `56 × 0.662 = 37.07dp`，占屏半径 `116.5dp` 的 `0.318`。

## 与终端实现的已知差异（协议边界）

1. **扇叶描边**：宿主 `MenuFanBlades` 只用单色 `Paint.Style.STROKE` 画环带，没有描边通道；`sectorGapDeg: 0` 时 8 片会融成整圈，因此用 `2°` 缝隙替代终端的 0 间隙 + `#363636` 0.5dp 分隔线。扇叶填充色、内/外径与终端一致。
2. **内径被中心保护抬高**：宿主中心固定 `76dp` 宽（页码/名称 + 「原生菜单」），`protectedCenter ≈ 46dp` 大于终端 `56` 设计的 `37.1dp`，实际扇叶内缘从约 46dp 开始（终端 `R=48/56` 中心圆也在 32~37dp 附近，观感接近）。
3. **外径上限**：协议 `outerRadiusFraction ≤ 1.0`，终端 `FAN_OUTER_R=180` 的 1.023 超出部分被裁到屏幕边缘。
4. **标签位置**：终端图标在扇叶中径、名称可选地放在更外侧（半径 162，默认关）；宿主把 `menu.label` 文字与 14dp 图标直接放在扇叶中径的标签节点里（宿主要求模板带文字），该节点不画按钮底（已去掉 `radiusDp`，`v.background = null`），整片扇叶本身即按钮。
5. **少于 8 项**：宿主扇叶数量 = 当前页可见格数，会均分成 6 片等；终端固定 8 片、空槽不画。超过 8 项时固定两极 + 6 内容与终端 `QookieWheelPaging` 完全一致。
6. 长按只预览不触发、推荐长按刷新、表冠整盘旋转、翻页淡入、按压缩小等交互细节由宿主原生行为接管，菜单协议未暴露参数。
7. 根背景 `$transparent`，预览图深色衬底仅作展示。
8. **中心关闭键通过 `menu.main` 骨架实现（这是唯一的圆形按钮，与扇叶本体无关）**：`menu.surface` 协议不允许主题在中心放按钮（宿主固定 `76dp` 中心区：页码/名称 + 「原生菜单」）。本包在同一包内提供 `menu.main` 布局（`menu_items` 槽 + `stack` 叠层），按终端 `CANCEL_R=56 / CANCEL_INNER_R=48` 画 `74.2dp` 分割环、`63.6dp` 圆底按钮与 `39.4dp` 圆头 X；按钮 `@action/back` → `Activity.finish()`，与终端 `onCancel()` 一致。圆底用不透明 `#131313`（终端 30% `#4D262626` 叠 `#0B0B0B` 的合成色）盖住宿主固定文案。若只在混搭中单独选 `menu` 模块，宿主只取 `menu.surface` 不挂 `menu.main`，中心回到宿主「原生菜单」文本。

## 构建与校验

```sh
rebili-sdk theme validate examples/34-qookie-fan-menu --json
rebili-sdk theme build examples/34-qookie-fan-menu qookie-fan-menu.rebtheme --json
```

校验结果：0 errors / 2 warnings —— 仅为 Qookie 原版 `onPrimary #FFFFFF` 压 `primary #FE679A` 的 2.76:1 对比度提示。
