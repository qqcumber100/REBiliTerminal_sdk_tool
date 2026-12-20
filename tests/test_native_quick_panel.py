import unittest

from rebili_sdk.native_quick_panel import ACTIONS, validate, validate_settings


class NativeQuickPanelTest(unittest.TestCase):
    def test_samples_and_bounds(self):
        validate({"enabledSetting": "quickPanel"})
        validate({"enabledSetting": "quickPanel", "corner": "both", "actions": [ACTIONS[3], ACTIONS[0]],
                  "labels": False, "crownScroll": True})
        for n in (0, 1):
            validate({"enabledSetting": "panel.enabled", "distanceDp": (20, 64)[n],
                      "safeInsetDp": (0, 24)[n], "slotStepDeg": (14, 30)[n], "labelSizeSp": (10, 20)[n]})

    def test_types_actions_and_ranges_rejected(self):
        base = {"enabledSetting": "enabled"}
        for bad in ({"corner": None}, {"enabledSetting": ""}, {"enabledSetting": "x" * 65},
                    {"actions": []}, {"actions": ["@shortcut/menu", "@shortcut/menu"]},
                    {"actions": ["intent://other"]}, {"actions": [{}]}, {"labels": 1},
                    {"distanceDp": 64.0}, {"safeInsetDp": -1}, {"crownScroll": "false"},
                    {"labelSizeSp": 21}, {"slotStepDeg": 13}, {"color": "white"}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate({**base, **bad})

    def test_unbound_default_off_switch_required(self):
        obj = {"enabledSetting": "optIn"}
        s = {"id": "optIn", "type": "switch", "default": False}
        for value in (False, "false"):
            validate_settings(obj, [{**s, "default": value}])
        for settings in ([], [s, s], None, [{**s, "type": "number"}], [{**s, "default": 0}],
                         [{**s, "default": True}], [{**s, "bindTarget": "ui.round"}]):
            with self.subTest(settings=settings), self.assertRaises(ValueError):
                validate_settings(obj, settings)
