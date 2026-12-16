---
name: rebili-theme-device-debug
description: 通过 ADB 将 .rebtheme 主题包推送至 RE:哔哩终端手表真机或 Android 模拟器，执行导入、15 秒试用、超时/冷启回滚、单页验证与安全恢复等设备级 L1/L2 调试。当用户要求推包到手表、在模拟器/真机测试主题或排查导入失败时触发。
---

# RE:哔哩终端 `.rebtheme` 真机 / 模拟器 ADB 调试规程（AI Agent）

## 前置安全原则

- 推送前必须先通过 `rebili-sdk theme validate <target> --json` 静态校验，避免把明显损坏的包推到设备。
- `ThemeManagerActivity` 与 `ThemeSafeRecoveryActivity` 按宿主安全红线保持 `android:exported="false"`，常规 Release 包无法直接由外部 `am start` 强拉，需从应用内「设置 → 界面与外观 → 主题 → 主题包与混搭」进入。
- 设备实测遵循两轮止损原则：能通过日志/文件/状态读出的结论用 L1 命令核验；主观观感与真机流畅度交由用户做 L2 确认。

## 操作步骤

### 1. 检测在线设备

```bash
rebili-sdk adb devices --json
```

若有多台设备，记下目标 `serial`（例如 `emulator-5554` 或手表无线 ADB 地址），后续全部显式传 `--serial`。

### 2. 一键编译并推送 `.rebtheme`

```bash
rebili-sdk theme push <dir_or_pkg> \
  --serial <serial> \
  --flavor standard \
  --remote-dir /sdcard/Download/ReBiliThemes \
  --json
```

- 普通版用 `--flavor standard`（`com.RobinNotBad.BiliClient`）；
- 共存版用 `--flavor coexist`（`com.RobinNotBad.BiliClient.coexist`）。
- 若传入的是源码目录，CLI 会自动执行多文件编译 + 安全校验再推送。

### 3. 手表端标准回归检查清单

引导用户（或在 Debug 隔离模拟器上）完成以下验证：
1. **导入校验**：打开「主题包与混搭 → 导入」，选中 `/sdcard/Download/ReBiliThemes/<name>.rebtheme`，确认成功提示且无越权报错。
2. **15 秒试用闭环**：
   - 点击主题进入 15 秒试用；
   - 测试「不确认等待超时」是否自动回滚至上一可用主题；
   - 再次试用并点击「确认应用」，验证生效。
3. **专属设置页**（若声明了 `settings[]`）：进入主题设置页，修改参数并观察顶部预览卡与真实业务页是否同步生效。
4. **单页独立性**（若声明了 `pages`）：进入目标页面验证局部变化，再切回首页推荐验证未被污染。
5. **安全恢复兜底**：确认「安全恢复」页（`ThemeSafeRecoveryActivity`）在任何情况下均清晰可读且可一键恢复内置默认。

### 4. 故障排查（抓取日志）

如设备端出现导入被拒或异常闪退，抓取崩溃与主题日志：

```bash
adb -s <serial> logcat -d -s AndroidRuntime:E BiliTerminal:W ThemeManagerActivity:W
```
