# Qookie 圆屏播放器（player.hud）

把 `Re-BiliTerminal` 里的 qookie 播放器 HUD 按 `-UI-` 仓库的播放器图纸（`播放器.py` / `播放器（展开）.py`）移植为纯数据 `.rebtheme` 主题包。本包只做播放器 HUD，不涉及菜单、私信、快捷面板等其它 qookie 页面。

只使用宿主已经公开的能力：`layout.dsl_v2` + `player.hud_v1`。不修改协议、不声明 `nativeModules`（声明 `player.controls_v2` 会被宿主额外内缩 38dp 顶部逃逸通道，导致圆心偏移），因此视口仍是整圆屏，所有元素与屏幕同心。

## 几何基准（图纸 → 主题）

图纸 `viewBox=440`，圆心 `(220,220)`，**最外圈半径 175 就是模拟圆屏边界，不绘制**；缩放基准取圆屏直径 `2R=350`。在 466×466 @ 320dpi（233dp 直径）圆屏上，1 图纸单位 = 0.6657dp：

| 图纸元素 | 图纸数值 | 主题实现 |
| --- | --- | --- |
| 圆屏边界 | 圆心 (220,220)，R=175 | 不绘制；布局铺满视口，所有元素以屏幕中心对称定位 |
| 按钮轨道 | `ORBIT = 135`（= R−40 = 0.7714R） | 单子节点 `radial`，`startDeg` 逐键定角、`radiusFraction: 0.957`，使 233dp 视口下轨道半径 = 89.87dp（= 135/175 × 116.5dp） |
| 圆形按钮 | `BTN_R = 24`（直径 48） | `32dp × 32dp`、`radiusDp: 16`；底色 `#B31C1C1C`（player_chrome_bg），描边 0.5dp `#363636` |
| 8 键槽位 | `-142°/-38°/38°/64°/90°/116°/142°/180°`（0°=3 点钟，顺时针） | 换算为宿主 0°=正上方顺时针：`-52°/52°/128°/154°/180°/206°/232°/270°` |
| 顶部时间胶囊 | 弧段 `-116°..-64°`，中线半径 135，厚度 38 | `assets/icons/capsule_top.svg`（采样弧胶囊路径，viewBox 160.27×55.62）→ 106.7×37dp，距屏顶 12.7dp |
| 胶囊内文字 | 时间 `11:45`（17 单位）、电量 `14%+`（12 单位） | `player.clock`（11sp 粗体白） + `player.battery`（9sp 白）行，居中于弧中线（距屏顶约 26.6dp） |
| 进度条 | `y = 圆心+50`，半宽 78（总宽 156） | `seek` 宽 103.9dp、高 20dp，顶边 139.8dp，水平居中 |
| 进度时间码 | `y = 圆心+74` | `player.elapsed` / `/` / `player.duration` 行，顶边 158.8dp |
| 「更多」展开态 | 弧段 `-38°..38°`，厚度 48（= 按钮直径，端帽圆心与两端按钮圆心重合） | `assets/icons/more_arc.svg`（仅描边，50% 白），53.6×145dp，右边距 9.3dp，`visibleWhen: expanded` |
| 展开态新增槽位 | `-17° / 4° / 25°` | 宿主 `73° / 94° / 115°`，`visibleWhen: expanded`，与 `52°` 加号、`128°` 菜单同排 |

## 交互映射

| 槽位 | 图纸/原版 | 主题动作 |
| --- | --- | --- |
| -52°（左上） | 返回/退出 | `@player/back`（HUD 协议强制保留） |
| 52°（右上加号） | 随心按钮，默认弹幕开关 | `actionSetting: top_shortcut`（默认 `@player/danmaku`），`bind: player.actionLabel` 显示当前动作名 |
| 128°（右下） | 更多（三横线） | `@player/more`，切换展开态 |
| 154°（右中） | 音量+ | `@player/volume_up` |
| 180°（正下） | 播放/暂停，长按拖动定位 | `@player/toggle`，`bind: player.playLabel`，`gesture: dialSeek`（一周 60 秒，松手提交） |
| 206°（左中） | 音量− | `@player/volume_down` |
| 232°（左下加号） | 随心按钮，默认倍速 | `actionSetting: bottom_shortcut`（默认 `@player/speed`），`bind: player.actionLabel` |
| 270°（正左） | 锁定锁头（无圆底） | `@player/lock`，透明底 32dp 热区，图标 75% 透明 `$primary` |
| 展开态 73° / 94° / 115° | 图纸为 收藏 / 稍后再看 / 历史 | 见下方「协议限制」：映射为 qookie「更多」里宿主可执行的 `@player/danmaku` / `@player/loop` / `@player/quality` |

两项设置（`theme.json.settings`）都是 `single_choice`，选项都在宿主 `player.hud_v1` 白名单内：`@player/danmaku`、`@player/speed`、`@player/quality`、`@player/loop`、`@player/seek_forward`、`@player/seek_back`、`@player/more`。

## 协议限制与取舍

`player.hud_v1` 是宿主公开的有界协议，本包不新增字段，因此以下原版/图纸细节无法逐像素表达：

- **动态图标**：`button` 的 `bind` 与 `svgAsset` 互斥，播放键用 `player.playLabel` 中文标签（播放/暂停）而不是随状态切换的播放/暂停图标；可自定义加号键同理显示动作中文名（`player.actionLabel`），不会随动作更换图标。
- **展开态三项语义**：图纸画的是收藏 / 稍后再看 / 历史，但 `player.hud_v1` 的 `@player/*` 动作白名单没有收藏夹、稍后再看、历史入口。这里保留图纸角度与图标风格，内容改为原版「更多」菜单中宿主确实支持的 弹幕开关 / 循环播放 / 清晰度（`@player/danmaku`、`@player/loop`、`@player/quality`）。
- **观看人数**：`player.hud_v1` 的文本绑定只有 `elapsed/duration/remaining/playLabel/clock/battery/title/actionLabel`，没有在线人数，故图纸中进度条下方的眼睛 + 人数不渲染。
- **顶部胶囊点击**（切换已播/剩余或退出）与**音量键长按无极调音**：单态 `player.hud` 没有对应动作/手势（`holdRepeat` 只属于四态控制层），音量键只做单击调节。
- **锁定态**：单态 `player.hud` 锁定后由宿主原生锁定层接管并隐藏本 HUD，本包不绘制独立锁定画面。
- **顶层「原生控件」小标签**：宿主固定叠加在屏幕顶部正中（64×30dp），会压住胶囊上沿的一小块，这是宿主逃生入口，主题无法移开。
- **可读性提示**：`onPrimary(#FFFFFF)` 压 `primary(#FE679A)` 对比度 2.76:1，是 qookie 原版浅色图标压粉底的配色；校验器只给建议级 warning，不影响构建与导入。

## 构建

```sh
rebili-sdk theme validate examples/32-qookie-player --json
rebili-sdk theme build examples/32-qookie-player qookie.rebtheme --json
```
