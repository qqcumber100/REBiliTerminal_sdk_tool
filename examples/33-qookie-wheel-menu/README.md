# Qookie 轮盘主菜单（`menu.surface`）

按 `Re-BiliTerminal` 已落地的 `WheelMenuView`（`STYLE_WHEEL`）与 `QookieWheelPaging` 移植的圆屏轮盘主菜单。只使用公开的 `menu.surface_v1` + 可选 `menu.wheel_v2`，不声明任何协议外字段，也不复制终端代码。`moduleExports: ["menu"]`，可和 [`32-qookie-player`](../32-qookie-player/) 在主题模块混搭里自由组合。

## 以终端落地为准（相对 `-UI-` 图纸的改动）

图纸 `gen_第12次修正.py` 的 `gen_wheel()` 是 `rr=111 / br=38 / 中心 56+48 / 外圈 R=175 双线` 的草图；终端落地后有以下差异，本包逐项跟进终端：

| 项 | 图纸 `gen_wheel()` | 终端 `WheelMenuView` 已落地 | 本包 |
| --- | --- | --- | --- |
| 整盘缩放 | 440 设计域，圆心不变 | `MENU_SCALE_BOOST = 1.25`，`scale = min(w,h)/440×1.25`，让 `R=175×1.25≈219` 正好铺到圆屏半径 | 按 233dp 圆屏折算：1 设计单位 = 0.662dp |
| 外圈线 | `R=175` + `R-8=167` 双线 | 不再绘制外圈实体（`R_OUT/R_INNER_LINE` 仅留常量）；中心只画 `CANCEL_R=56` 分割线 | 主题不画外圈（圆屏边界由设备决定） |
| 按钮 | `rr=111, r=38`，空心圆线 | 按钮底改用 `background_menu_button`：`card_bg_new #4D262626` + `card_border_new #363636` 0.5dp | `50dp` 圆按钮、`bg #4D262626`、`strokeDp 0.5` + `#363636` |
| 按钮位置 | `rr=111`，8 键 `-90°+45°×i` | 同图纸（`BUTTON_RING=111`、`START_ANGLE=-90°`、`STEP_ANGLE=45°`），整体再 ×1.25 | `radiusFraction 0.9055`：`111×0.662=73.47dp`，`(233−50√2)/2×0.9055=73.5dp` |
| 中心关闭键 | `56` 圆 + `48` 内圈 + 手画 X（半长 27） | 外圈 56 仅分割线，内圈 48 才是按钮，图标改为 `icon_qookie_close`（直径约按钮 0.62） | `layouts/menu-main.json` 在 `menu_items` 槽上叠层：`74.2dp` 分割环 + `63.6dp` 圆底按钮（`@action/back`）+ `39.4dp` 圆头 X；见下方说明 |
| 图标 | 固定 1.25 缩放 | 原版 drawable，半宽 `BUTTON_R×0.62`（约 31dp 直径）；按下/当前页图标 tint 主题色 | `showIcons: true`，由宿主给真实菜单入口图标（14dp compound top） |
| 名称 | 无 | 可选常驻（默认关）：10sp、最多 2 字、按钮外缘外 12 设计单位（半径 161）；长按 350ms 中心显示名称 | 宿主模板按钮自带 `menu.label` 文本，见限制 |
| 分页 | 无 | `QookieWheelPaging`：≤8 项一页全放；>8 时每页 6 内容 + 12 点上翻（slot 0）/ 6 点下翻（slot 4），双向循环 | `pageSize: 8` + `menu.wheel_v2.paging: "fixedPolesCyclic"`（与 `QookieWheelPaging` 数学一致） |
| 按压/转场 | 无 | 按下整体缩到 0.86 + `0x45` 白叠层；表冠滚动整盘 ±45°；翻页 alpha 淡入 | 宿主原生按压态（未暴露缩放/淡入参数） |

## 关键文件

- `manifest.json`：`requires: layout.dsl_v2, menu.surface_v1`；`optional: menu.wheel_v2`；`moduleExports: ["menu"]`。
- `theme.json`：Qookie 原版配色（`primary #FE679A` 等）+ `nativeModules.menu.wheel_v2 = { paging: fixedPolesCyclic, centerPreview: label, innerRadiusFraction: 0.32, outerRadiusFraction: 1.0, sectorGapDeg: 0 }`；`layouts` 同时声明 `menu.surface` 与 `menu.main`。
- `layouts/menu.json`：`menu.surface` 根 `radial`，`items: menu.enabled`、`pageSize: 8`、`activation: tap`、`menuGeometry: wheel`、`radiusFraction: 0.9055`、`bg: $transparent`；唯一模板是 `bind: menu.label` 的圆按钮。
- `layouts/menu-main.json`：`menu.main` 整页骨架，根 `stack` 叠 `slot(menu_items)` → `assets/icons/center_ring.svg`（74.2dp）→ 63.6dp 圆底按钮（`action: @action/back`、`#131313` + `#363636` 0.5dp）→ `assets/icons/ic_close.svg`（39.4dp，白）。
- `assets/icons/center_ring.svg`、`assets/icons/ic_close.svg`：中心分割环（`CANCEL_R=56` × 0.662）与圆头 X（终端 `icon_qookie_close`，24 viewBox / 6→18 / 2.6 线宽转填充轮廓）。

## 与终端实现的已知差异（协议边界）

1. **中心关闭键通过 `menu.main` 骨架实现**：`menu.surface` 协议本身不允许主题在中心放按钮（中心固定为 `页码/当前名称 + 「原生菜单」` 逃生键，且保留不遮挡检查）。本包在同一包内提供 `menu.main` 页面骨架（`menu_items` 槽 + `stack` 叠层），把 `74.2dp` 分割环、`63.6dp` 圆底按钮与 `39.4dp` 圆头 X 叠在宿主中心上；按钮 `@action/back` 调 `Activity.finish()`，与终端 `onCancel()` 语义一致。圆底采用不透明 `#131313`（= 终端 30% `#4D262626` 叠在 Qookie `#0B0B0B` 上的合成色）以盖住宿主固定文案；终端中心后面没有文字，所以用半透明底。
   - **混搭注意**：若只在「主题模块混搭」里单独选择本包的 `menu` 模块，宿主只取 `menu.surface`，不会挂本包的 `menu.main` 骨架，此时中心会回到宿主「原生菜单」文本；整包应用或单页主题指向本包时才显示 X 关闭键。
   - `menu.wheel_v2.centerPreview: "label"` 仍对应终端按住划过时中心显示名称的反馈（显示在 X 之外的宿主中心文案，通常被关闭键圆底盖住；关闭键是整包关闭的主入口）。
2. **按钮强制带文字**：协议要求模板必须是 `bind: menu.label` 的文本按钮，宿主会同时显示 `menu.label` 与 `showIcons` 图标；终端的「纯图标 + 按钮外可选名称」无法完全复刻。文字为宿主强制加粗的 10sp 白字。
3. **图标尺寸**：宿主 `showIcons` 固定 14dp compound drawable，不是终端的约 31dp 大图标。
4. **少于 8 项**：`fixedPolesCyclic` 只在超过 8 项时分页；宿主对 ≤8 项会把现有条目均分整圈，终端则保留 8 格 45° 固定槽（尾部空置）。常见登录态菜单 ≥8 项时两者槽位完全一致。
5. **交互细节**：长按预选不跳转、推荐键长按刷新、表冠整盘旋转 45°、翻页淡入、按压缩小 0.86 均未在菜单协议里暴露；宿主仍保留自己的长按续播详情与原生无障碍操作。
6. 根背景为 `$transparent` 以贴合终端透明覆盖；预览图里的深色衬底只是展示用。

## 构建与校验

```sh
rebili-sdk theme validate examples/33-qookie-wheel-menu --json
rebili-sdk theme build examples/33-qookie-wheel-menu qookie-wheel-menu.rebtheme --json
```

校验结果：0 errors / 2 warnings —— 仅为 Qookie 原版 `onPrimary #FFFFFF` 压 `primary #FE679A` 的 2.76:1 对比度提示（与 `32-qookie-player` 相同）。
