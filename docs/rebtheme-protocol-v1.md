# `.rebtheme` Schema v1 精确协议规范

> 对齐宿主仓库 [`zisekongling/BiliTerminal-RE`](https://github.com/zisekongling/BiliTerminal-RE) 的 `appearance_system_refactoring` 分支源码（本地工程目录名 `ReBiliClient`；`ThemeContract.kt`、`ThemePackageCodec.kt`、`ThemeValidator.kt`、`ThemeResolver.kt`、`ThemeAssetManager.kt`、`DeclarativeLayoutApplier.kt`）。

## 1. 容器格式与源码目录组织

`.rebtheme` 是标准 UTF-8 编码的纯数据 ZIP 容器（**严禁包含任何可执行代码或脚本**）。

### 1.1 运行时产物结构（宿主直接加载）

```text
example.rebtheme (ZIP)
├── manifest.json            # 必填：身份、版本、继承、能力声明与作用域
├── theme.json               # 必填：编译后的完整设计令牌、明暗、页面、规则、设置与图标映射
├── layouts/**/*.json        # 可选：theme.layouts 显式引用的布局，不与 theme.json 合并
├── assets/
│   ├── fonts/*.ttf|otf|ttc  # 可选：显式授权并随包分发的字体（≤ 8 MiB）
│   ├── backgrounds/*        # 可选：静态背景图 PNG/JPG/WebP（≤ 4 MiB，≤ 2048×2048）
│   └── icons/*.png|webp|svg # 可选：PNG/WebP ≤ 512 KiB；静态 SVG ≤ 128 KiB
└── preview/                 # 可选：预览图
```

### 1.2 SDK 源码多文件组织（编译期自动合并）

使用 `rebili-sdk theme build` 时，作者可按模块化目录拆分源码，编译器会严格校验同层键冲突后自动合并为标准 `theme.json`：

- `colors/dark.json` → `theme.colors`
- `colors/light.json` → `theme.light.colors`
- `pages/<pageId>.json` → `theme.pages.<pageId>`
- `components/*.json` → `theme.components`
- `rules.json` / `rules/*.json` → `theme.rules`
- `settings.json` / `settings/*.json` → `theme.settings`
- `icons.json` → `theme.icons`

### 1.3 把布局随包交给宿主

在 `theme.json` 声明目标与相对路径，例如：

```json
{"layouts": {"item.video_card": "layouts/video_card.json"}}
```

`layouts/video_card.json` 的最小示例：

```json
{"dslVersion": 2, "root": {"type": "text", "bind": "video.title"}}
```

如主题必须依赖此功能，在 `manifest.requires` 加上 `layout.dsl_v2`。
`theme build` 原样写入显式引用的布局；如果只把文件放进 `layouts/` 而不声明，不会自动覆盖页面。
`theme validate` 对源码目录和产物检查相同的映射、节点类型、宿主动作、插槽 ID 与 SVG 引用。
引用的文件缺失、不可读取或不受支持时返回错误，而不是生成一个在设备上无法导入的包。
每包最多声明 256 个布局目标；每个布局 ≤ 256 KiB、树深 ≤ 12、总节点 ≤ 80、直接子节点 ≤ 32；仅允许相对路径与纯数据。
`svgAsset` 须指向包内 `assets/icons/*.svg`；支持宿主的静态 path、circle、ellipse、rect、line、polygon、polyline，
不支持外链、脚本、CSS 或其他 SVG 元素。SDK 校验通过不等于在每种手表上实测过外观。

## 2. 六种显式值语义与七层合并优先级

### 2.1 显式值语义

| JSON 写法 | 语义 | 行为 |
| --- | --- | --- |
| 省略字段 | `Unspecified` | 不参与覆盖，保留下层值 |
| `"@inherit"` | `Inherit` | 显式继承父主题或外层作用域 |
| `"@follow"` | `FollowTheme` | 显式跟随当前基础主题 |
| `"@off"` | `ExplicitOff` | 显式关闭布尔效果（高于下层开启态） |
| `0` / `"0dp"` | `ExplicitZero` | 显式零值（如强制直角或 0dp 描边） |
| 具体值 | `Explicit` | 如 `"#398BFF"`、`"12dp"`、`"14sp"`、`0.95` |
| `"@reset"` | `ResetToDefault` | 仅用户覆盖层用于撤回覆盖并恢复下层生效值 |

### 2.2 合并顺序（由低到高）

1. `HOST_DEFAULT`（宿主兜底默认：`ClassicTerminal` 色表 + Material 3 基础形状排版）
2. `PARENT_THEME`（`extends` 继承链，由根祖先到直接父主题，最大深度 8，禁止循环）
3. `CURRENT_THEME`（当前主题全局 → 匹配的 `pages` 局部作用域按 `global/module/page/region/component` 从粗到细 → 主题专属 `settings[]` 通过 `bindTarget` 推导的覆写）
4. `COMPONENT_MIXIN`（组件级混搭，严格按组件过滤字段，不污染全局配色或菜单）
5. `SCREEN_RULE`（`rules[]` 按继承链从父到子、按声明顺序匹配有效窗口 dp/形状/字体缩放/API/低功耗）
6. `USER_OVERRIDE`（用户显式设置覆盖）
7. `HOST_GUARD`（宿主强制安全边界：播放器恒暗、伪装页完全隔离、低性能/低功耗/API<21 静态关闭玻璃与氛围光）

## 3. 安全红线与硬上限

- **禁用扩展名**：`.dex`, `.apk`, `.so`, `.jar`, `.class`, `.js`, `.mjs`, `.cjs`, `.lua`, `.sh`, `.bat`, `.cmd`, `.ps1`, `.py`, `.exe`, `.dll`, `.dylib`。
- **ZIP 防护**：条目数 ≤ `256`；单文件解压 ≤ `4 MiB`；总解压 ≤ `16 MiB`；压缩比 ≤ `50×`；JSON 深度 ≤ `16`；拒绝绝对路径、反斜杠、`..` 路径穿越与重复条目。
- **资产魔数**：字体必须符合 TrueType/OpenType/TTC 魔数，图片必须符合 PNG/JPEG/WebP 魔数且分辨率 ≤ `2048×2048`。
- **隐私脱敏**：严禁包含 `SESSDATA`、`bili_jct`、`DedeUserID`、`/storage/emulated/`、`/data/user/`、`C:\Users\`。

开发本 SDK 时，可离线以已检出的宿主官方样例交叉验证（含 09 的布局；不会修改宿主检出）：

```sh
REBILI_HOST_CHECKOUT=/path/to/BiliTerminal-RE PYTHONPATH=src python -m unittest discover -s tests
```
