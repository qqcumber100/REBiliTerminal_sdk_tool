# Qookie 圆屏私信（`message.composer_v1` + `message.presentation_v2`）

按 `Re-BiliTerminal` 已落地的 Qookie 私信样式（`PrivateMsgActivity` + `activity_private_msg_qookie.xml` + `BowSendButton` + `SettingQookiePrivateMsgActivity`，对应 `-UI-` README §⑥ 私信）移植为纯数据 `.rebtheme` 主题包。只使用公开协议 `message.composer_v1` 与原生模块 `message.presentation_v2`，不声明协议外字段，也不复制终端代码。

## 以终端落地为准（相对图纸的改动）

图纸 `gen_第12次修正.py` 的 `gen_dm_keyboard()` 画的是 440 设计域里的「三工具行 + 输入行 + 底部同心圆弧弓形发送键」；终端落地后把几何、颜色和交互拆进原生控件，本包逐项跟进：

| 项 | 图纸 `gen_dm_keyboard()` | 终端 Qookie 私信已落地 | 本包 |
| --- | --- | --- | --- |
| 初始入口 | 底部 `R-12=163` 同心圆弧弓形键（弦半宽 92.1、弓高 39.3，设计域跨度 212.2 ≈ 60.6% 屏宽），文字「发私信」 | `BowSendButton` 按图纸自绘：`primary` 填充 + `primaryBorder` 2dp 描边 + `onPrimary` 文字；点击展开输入区，展开态变右向箭头 `→`（发送） | `messageComposer.launcher: "center"`：宿主 `InlinePrivateComposer` 把底部 `write_msg_btn` 改为 `WRAP_CONTENT` 居中（原生文案「写私信」，展开态变「发送」键） |
| 展开输入区 | 3 个等宽工具（图片 / 表情 / 换行）+ 输入行（输入框 + ➕），整体等比缩放到与弓形键左右对齐 | `activity_private_msg_qookie.xml`：`layout_extra_new` 三等分工具行（`background_privatemsg_aux`：`#4D262626` + 0.5dp `#363636` + 10dp 圆角）、输入框（`#a0242424` + 0.5dp `#363636` + 10dp 圆角）右侧 `+` 按钮 | 宿主固定面板：`EditText` → `更多工具`/`发送` 控件行 → 工具槽 → `收起输入框`；`controls: "row"` 让「更多/发送」同一行 |
| 工具 | 图片 / 表情 / 换行（细线图标） | 默认新版三工具一行；旧版可选 2×2（表情/图片/换行/收起） | `messageComposer.tools: ["image","emote","newline","phrases"]`：保持终端顺序前三项；宿主强制第 4 项「快捷短语」放末位，`toolColumns: 2` |
| 气泡 | 无（图纸只画输入区） | `cell_private_msg`：自己 `primary` 无描边、对方 `surface` 1dp 描边；卡片 `card_round_new=10dp`、内文 `layout_margin=8dp`、卡外 `5dp` 间距 | `bubbleRadiusDp: 10`、`bubbleInsetDp: 8`、`rowGapDp: 0`（沿用宿主 XML 5dp 气泡外边距，不叠加行距） |
| 弹窗 | 无 | `dialog_adaptive.xml`：`card_round_new=10dp`、0.5dp `#363636` 描边、选项紧排（`item_dialog_choice` 最小 44dp） | `ordinaryDialog: { panelRadiusDp: 10, rowGapDp: 0, rowMinHeightDp: 48 }`（宿主行高下限 48dp） |
| 收起交互 | 点空白 / 滚动收起，不清空输入 | 点列表空白、拖动列表、表冠滚动收起；草稿/选图/光标保留 | 宿主 `InlinePrivateComposer` + `ComposerBlankTap` 原生行为；`controls: row` 仅影响布局 |
| 长按回底 | 长按「发私信」回到底部 | 收起态长按弓形键 `revealNewestMessages()`；`QOOKIE_PM_LONG_PRESS_BOTTOM` 默认开 | 宿主启动器 `OnLongClickListener` 固定回底（协议不暴露开关） |
| 新消息提示 | 有新消息时「发私信」→「新消息」并闪烁；仅收起态响应 | 收起态离底新增才提示；点击只回底不发送、不展开 | `messageComposer.jumpOnNew: true`：宿主 `MessageComposerState` 在收起态显示「新消息，回到底部」，展开态不提示 |
| 配色 | 强调色 / 描边 / 字色 | `ThemeManager` 取色：`primary #FE679A`、`onPrimary #FFFFFF`、`primaryDark/primaryBorder #C2185B`、`primaryLight #FF9CBE`、`surface #1C1C1C`、`background #0B0B0B`、`textPrimary #EBE0E2`、`textSecondary #999999`、`card #262626`、`card_border_new #363636` | 同 `32-qookie-player` 的 Qookie 配色；`shapes.cardRadiusDp 12dp / buttonRadiusDp 16dp / cardStrokeDp 0.5dp`；`typography.bodySp 12sp / captionSp 11sp` |

## 关键文件

- `manifest.json`：`requires: ["message.composer_v1"]`（字段与能力必须成对声明）；`optional: ["message.presentation_v2"]`；`supportedScopes: ["page"]`（可作为单页主题覆盖 `message.private`）。不声明 `layout.dsl_v2`，本包不需要额外布局文件。
- `theme.json`：
  - `messageComposer`：`{ "launcher": "center", "controls": "row", "tools": ["image","emote","newline","phrases"], "jumpOnNew": true }`
  - `nativeModules.message.presentation_v2`：`{ "bubbleRadiusDp": 10, "bubbleInsetDp": 8, "rowGapDp": 0, "toolColumns": 2, "ordinaryDialog": { "panelRadiusDp": 10, "rowGapDp": 0, "rowMinHeightDp": 48 } }`
  - 其余为 Qookie 配色、形状与排版令牌（与 `32-qookie-player` 同套）。

## 与终端实现的已知差异（协议边界）

1. **弓形发送键不可复刻**：`message.composer_v1` 只提供 `launcher / controls / tools / jumpOnNew` 四个布局选项，启动器是宿主原生 `MaterialButton`；无法画 `BowSendButton` 的同心圆弧轮廓（`R_ARC=163`、弓高 `39.3/212.2`、60.6% 屏宽），也不能自绘展开态箭头 `→`。启动器文案固定为宿主字符串（收起态「写私信」、新消息待回底「新消息，回到底部」），不能改成终端的「发私信」。
2. **展开态控件顺序与分级配色**：宿主固定 `EditText → 更多工具/发送 → 工具槽 → 收起输入框`，而终端是「三工具行 → 输入行（输入框+➕）→ 弓形发送键」。协议不暴露各按钮的底色/描边/图标：终端工具键是灰底半透明 + 0.5dp 描边、仅发送键用 `primary`，宿主全部走原生 `MaterialButton` 样式，主题只能通过全局 `primary / onPrimary / shapes.buttonRadiusDp` 影响。
3. **工具数量与列数**：终端默认三工具一行（3 列）；宿主强制保留四个工具（多「快捷短语」）且 `toolColumns` 上限 2。本包保持「图片 → 表情 → 换行」顺序并把「快捷短语」放最后，按 2×2 排列。
4. **输入区几何与滚动**：宿主面板最大占屏高 70% 且内部可滚动，协议不能改输入框圆角/底色（终端的 `#a0242424` + 0.5dp `#363636` + 10dp）或工具键尺寸；也不能删除宿主的「收起输入框」显式按钮。
5. **交互细节**：终端的滚动隐藏阈值（`QOOKIE_PM_HIDE_THRESHOLD_DP` 默认 48dp）、新消息提示闪烁动画、长按回底开关（`QOOKIE_PM_LONG_PRESS_BOTTOM`）与距离跟随阈值未在协议中暴露；宿主保留自己的新消息提示（常开 `jumpOnNew`、无闪烁、仅收起态）、长按回底与空白/拖动/表冠收起。
6. **气泡正文颜色**：宿主 `PrivateMsgAdapter` 把自己气泡涂成 `ColorScheme.PRIMARY`、对方涂成 `ColorScheme.SURFACE`（与终端相同），但正文色沿用控件默认主题文字色，协议不提供逐气泡文字色（终端自己按 `onPrimary/onSurface` 设置）；气泡描边宽度、头像、时间等也不可调。
7. **适用范围**：与终端一致，只有普通用户会话启用内联输入区；系统 / 粉丝团会话仍走原生界面（由宿主判定，主题不参与）。消息中心会话列表页不在 `message.composer_v1` 范围，仅由全局配色统一（需要页头外框可另加 `native.frame.message.center`）。
8. **可读性提示**：`onPrimary #FFFFFF` 压 `primary #FE679A` 为 2.76:1，是 Qookie 原版浅色文字压粉底的配色；校验器给 2 条建议级 warning（与 `32-qookie-player` 相同），不影响构建与导入。

## 构建与校验

```sh
rebili-sdk theme validate examples/35-qookie-message --json
rebili-sdk theme build examples/35-qookie-message qookie-message.rebtheme --json
```

校验结果：0 errors / 2 warnings（仅上述 `onPrimary/primary` 对比度建议）。
