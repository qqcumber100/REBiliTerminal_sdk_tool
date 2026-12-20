import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy

from rebili_sdk import native_modules as nm
from rebili_sdk.contracts import export_contracts_snapshot
from rebili_sdk.host_inventory import load_inventory
from rebili_sdk.native_plan import plan_native
from rebili_sdk.packager import build_rebtheme
from rebili_sdk.validator import validate_manifest_and_theme

ROOT = Path(__file__).resolve().parents[1]
CASES = {"orbit": "30-orbit-dial", "station": "31-station-reader"}


class NativeModulesTest(unittest.TestCase):
    def test_current_and_previous_host_plans_for_actual_cli_packages(self):
        current = load_inventory()
        old = deepcopy(current)
        old["capabilities"] = [x for x in old["capabilities"] if x not in (*nm.VALIDATORS, nm.GLYPH_CAP)]
        old.pop("nativeModules", None); old.pop("hostGlyphs", None)
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            target = td / "old.json"
            target.write_text(json.dumps(old))
            for name, sample in CASES.items():
                package = td / (name + ".rebtheme")
                for command in (("build", str(ROOT / "examples" / sample), str(package)),
                                ("validate", str(package))):
                    report = json.loads(subprocess.check_output([sys.executable, "-m", "rebili_sdk", "theme",
                         *command, "--json"], text=True))
                    self.assertTrue(report["ok"], report)
                plan = plan_native(package)
                self.assertEqual(plan["nativeModules"][nm.QUICK]["status"], "requires-user-switch")
                self.assertEqual(plan["nativeModules"][nm.PLAYER]["declaredPlayHold"],
                                 "sleep_timer" if name == "orbit" else "velocity_seek")
                plan = plan_native(package, target)
                self.assertTrue(plan["ok"])
                self.assertEqual(set(plan["missingOptional"]), {*nm.VALIDATORS, nm.GLYPH_CAP})
                self.assertEqual({v["status"] for v in plan["nativeModules"].values()}, {"unsupported-optional"})

    def test_four_scenes_alone_do_not_opt_an_old_theme_into_module_mixing(self):
        from rebili_sdk.module_mix import validate_module_exports
        manifest = {"moduleExports":["player"]}
        theme = {"layouts":{"player.controls."+state:"layouts/"+state+".json"
                           for state in ("normal","more","locked","fullscreen")}}
        self.assertTrue(validate_module_exports(manifest, theme))
        theme["nativeModules"] = {nm.PLAYER:{}}
        self.assertEqual([], validate_module_exports(manifest, theme))
        del theme["layouts"]["player.controls.locked"]
        self.assertTrue(validate_module_exports(manifest, theme))

    def test_typed_bounds_rejection_and_no_callbacks(self):
        cases = {
            nm.PLAYER:[{"playHold": "other"}, {"radiusPermille": True}, {"buttonAngles": {"x": 361}},
                       {"moreArc":{"id":"a","slotAngles":[0,355]}}, {"dial":{}},
                       {"playHold":"velocity_seek","dial":{"slowDegPerSec":200,"fastDegPerSec":100}}],
            nm.MENU:[{"paging":1}, {"sectorGapDeg":float("nan")}, {"innerRadiusFraction":0.14}],
            nm.QUICK:[{"enabledSetting":"x", "actions":["@shortcut/menu","@shortcut/menu"]},
                      {"enabledSetting":"x", "distanceDp":"42"}], nm.MESSAGE:[{}, {"label":"custom"}, {"toolColumns":True}]
        }
        for capability, invalid in cases.items():
            for obj in invalid+[{"onClick":"not-a-presentation-field"}]:
                with self.subTest(capability=capability, obj=obj):
                    self.assertTrue(nm.validate_modules({"optional":[capability]}, {"nativeModules":{capability:obj}}))
        self.assertEqual([],nm.validate_modules({"optional":["menu.future_v12"]},
                                                {"nativeModules":{"menu.future_v12":{"style":"plain"}}}))
        self.assertTrue(nm.validate_modules({},{"nativeModules":{"menu.future_v12":{}}}))
        self.assertTrue(nm.validate_modules({"requires":[nm.MENU]},{"nativeModules":{nm.MENU:{}}}))

    def test_cross_repo_inventory_and_python_validator_parity(self):
        snap = export_contracts_snapshot()
        self.assertEqual(set(snap["nativeModules"]), set(nm.VALIDATORS))
        self.assertEqual(set(snap["hostGlyphs"]), set(nm.GLYPHS))
        self.assertEqual(snap["surfaces"]["player.controls.locked"]["actions"], [])
        self.assertEqual(set(snap["surfaces"]["player.controls.normal"]["shapes"]), {"round","square","rect"})
        companion = os.environ.get("REBILI_HOST_CHECKOUT")
        if companion:
            host = Path(companion)
            d = ROOT/"src/rebili_sdk"
            self.assertEqual((d/"host-inventory.json").read_bytes(),
                             (host/"app/src/test/resources/theme-preview/host-inventory.json").read_bytes())
            for name in ("native_modules","native_player","native_menu","native_quick_panel","native_message"):
                self.assertEqual((d/(name+".py")).read_bytes(), (host/"tools/appearance"/(name+".py")).read_bytes(),name)

    def test_glyph_path_and_mislabelling_fail_closed(self):
        for val in ("R.drawable.arrow_back","custom","",None):
            self.assertTrue(nm.validate_glyph({"type":"button","text":"Back","hostGlyph":val},"player.hud",[nm.GLYPH_CAP]))
        self.assertTrue(nm.validate_glyph({"type":"button","hostGlyph":"back"},"player.hud",[nm.GLYPH_CAP]))
        self.assertEqual([],nm.validate_glyph({"type":"button","text":"Back","hostGlyph":"back"},"player.hud",[nm.GLYPH_CAP]))
