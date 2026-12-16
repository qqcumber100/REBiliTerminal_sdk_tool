"""ADB 真机 / 模拟器调试桥：推送 `.rebtheme`、拉起管理页/安全恢复页与检查进程日志。"""

from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
from typing import Any

STANDARD_PACKAGE = "com.RobinNotBad.BiliClient"
COEXIST_PACKAGE = "com.RobinNotBad.BiliClient.coexist"

THEME_MANAGER_ACTIVITY = "com.RobinNotBad.BiliClient.activity.settings.ThemeManagerActivity"
SAFE_RECOVERY_ACTIVITY = "com.RobinNotBad.BiliClient.activity.settings.ThemeSafeRecoveryActivity"
SHOWCASE_ACTIVITY = "com.RobinNotBad.BiliClient.debug.AppearanceShowcaseActivity"

DEFAULT_REMOTE_DIR = "/sdcard/Download/ReBiliThemes"


def find_adb_binary(explicit: str | None = None) -> str | None:
    if explicit:
        return explicit if Path(explicit).exists() or shutil.which(explicit) else None
    return shutil.which("adb")


def parse_adb_devices(output: str) -> list[dict[str, str]]:
    """解析 `adb devices -l` 输出为结构化设备列表。"""
    devices: list[dict[str, str]] = []
    for line in output.splitlines():
        line = line.strip()
        if not line or line.startswith("List of devices") or line.startswith("*"):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        serial, state = parts[0], parts[1]
        meta = {}
        for token in parts[2:]:
            if ":" in token:
                k, v = token.split(":", 1)
                meta[k] = v
        devices.append({"serial": serial, "state": state, **meta})
    return devices


def _run_adb(adb_bin: str, args: list[str], serial: str | None = None, timeout: int = 30) -> tuple[int, str, str]:
    cmd = [adb_bin]
    if serial:
        cmd.extend(["-s", serial])
    cmd.extend(args)
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")
    return proc.returncode, proc.stdout, proc.stderr


def list_devices(adb_bin: str | None = None) -> dict[str, Any]:
    binary = find_adb_binary(adb_bin)
    if not binary:
        return {"ok": False, "errors": ["未在 PATH 中找到 adb，请安装 Android Platform-Tools 或通过 --adb 指定路径"]}
    code, out, err = _run_adb(binary, ["devices", "-l"])
    if code != 0:
        return {"ok": False, "errors": [f"adb devices 失败: {err.strip() or out.strip()}"]}
    return {"ok": True, "adb": binary, "devices": parse_adb_devices(out)}


def push_rebtheme(
    package_file: str | Path,
    serial: str | None = None,
    remote_dir: str = DEFAULT_REMOTE_DIR,
    flavor: str = "standard",
    open_manager: bool = True,
    adb_bin: str | None = None,
) -> dict[str, Any]:
    """将已校验通过的 `.rebtheme` 推送到手表/模拟器，并可选直接打开主题管理页。"""
    pkg = Path(package_file)
    if not pkg.is_file():
        return {"ok": False, "errors": [f"本地文件不存在: {pkg}"]}

    binary = find_adb_binary(adb_bin)
    if not binary:
        return {"ok": False, "errors": ["未找到 adb 可执行文件"]}

    dev_res = list_devices(binary)
    if not dev_res["ok"]:
        return dev_res
    online = [d for d in dev_res["devices"] if d.get("state") == "device"]
    if not online:
        return {"ok": False, "errors": ["未检测到在线的 Android 设备或模拟器"]}
    target_serial = serial or online[0]["serial"]
    if not any(d["serial"] == target_serial for d in online):
        return {"ok": False, "errors": [f"指定设备 `{target_serial}` 不在线"]}

    remote_path = f"{remote_dir.rstrip('/')}/{pkg.name}"
    _run_adb(binary, ["shell", "mkdir", "-p", remote_dir], serial=target_serial)
    code, out, err = _run_adb(binary, ["push", str(pkg), remote_path], serial=target_serial)
    if code != 0:
        return {"ok": False, "errors": [f"adb push 失败: {err.strip() or out.strip()}"]}

    app_id = COEXIST_PACKAGE if flavor == "coexist" else STANDARD_PACKAGE
    launched = False
    launch_note = ""
    if open_manager:
        # ThemeManagerActivity 为 android:exported="false"，需经应用内入口或 Debug 权限拉起
        l_code, l_out, l_err = _run_adb(
            binary,
            ["shell", "am", "start", "-n", f"{app_id}/{THEME_MANAGER_ACTIVITY}"],
            serial=target_serial,
        )
        launched = l_code == 0 and "SecurityException" not in (l_out + l_err)
        if not launched:
            launch_note = (
                "ThemeManagerActivity 按安全红线保持 exported=false；请在手表端打开 RE:哔哩终端 → "
                f"设置 → 外观 → 主题 → 主题包与混搭 → 导入，然后选择 `{remote_path}`。"
            )

    return {
        "ok": True,
        "serial": target_serial,
        "localFile": str(pkg),
        "remotePath": remote_path,
        "flavor": flavor,
        "appId": app_id,
        "managerLaunched": launched,
        "note": launch_note or f"已推送至 {remote_path}，可直接导入测试。",
    }
