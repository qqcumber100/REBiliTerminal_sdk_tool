"""测试 ADB 调试桥输出解析与无设备安全失败语义。"""

from __future__ import annotations

import unittest

from rebili_sdk.adb_bridge import parse_adb_devices, push_rebtheme


class AdbBridgeTest(unittest.TestCase):
    def test_parse_adb_devices_output(self) -> None:
        sample = """List of devices attached
emulator-5554          device product:watch37 model:WearOS_Watch device:generic
192.168.1.88:5555      offline
"""
        parsed = parse_adb_devices(sample)
        self.assertEqual(len(parsed), 2)
        self.assertEqual(parsed[0]["serial"], "emulator-5554")
        self.assertEqual(parsed[0]["state"], "device")
        self.assertEqual(parsed[0]["model"], "WearOS_Watch")
        self.assertEqual(parsed[1]["state"], "offline")

    def test_push_missing_file_fails_cleanly(self) -> None:
        res = push_rebtheme("non_existent_theme.rebtheme")
        self.assertFalse(res["ok"])
        self.assertTrue(any("不存在" in e for e in res["errors"]))


if __name__ == "__main__":
    unittest.main()
