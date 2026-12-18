import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from copy import deepcopy
from pathlib import Path

from rebili_sdk.player_hud import HUD_CAPABILITY, HUD_TARGET, validate_hud_layout

ROOT = Path(__file__).resolve().parents[1]


class PlayerHudTests(unittest.TestCase):
    def cli(self, *args):
        proc = subprocess.run([sys.executable, "-m", "rebili_sdk", *map(str, args), "--json"],
                              env={**os.environ, "PYTHONPATH": str(ROOT/"src")}, cwd=ROOT,
                              capture_output=True, text=True)
        return proc.returncode, json.loads(proc.stdout)

    def test_two_author_packages_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            ids, roots = set(), set()
            for example in ("09-orbit-controls", "10-linear-controls"):
                project = ROOT/"examples"/example
                path = Path(folder)/(example + ".rebtheme")
                rc, result = self.cli("theme", "build", project, path)
                self.assertEqual(0, rc, result)
                self.assertEqual(0, self.cli("theme", "validate", path)[0])
                with zipfile.ZipFile(path) as z:
                    manifest = json.loads(z.read("manifest.json"))
                    theme = json.loads(z.read("theme.json"))
                    doc = json.loads(z.read(theme["layouts"][HUD_TARGET]))
                    ids.add(manifest["id"])
                    roots.add(doc["root"]["type"])
                    if "menu.main" in theme["layouts"]:
                        menu = json.loads(z.read(theme["layouts"]["menu.main"]))
                        self.assertTrue(any(ch["type"] == "radial" for ch in menu["root"]["children"]))
            self.assertEqual(2, len(ids))
            self.assertEqual({"column", "stack"}, roots)

    def test_capability_and_target_actions_are_fail_closed_in_real_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)/"src"
            shutil.copytree(ROOT/"examples"/"10-linear-controls", src)
            p = src/"manifest.json"
            manifest = json.loads(p.read_text())
            manifest["requires"].remove(HUD_CAPABILITY)
            manifest["optional"] = [HUD_CAPABILITY]
            p.write_text(json.dumps(manifest))
            self.assertNotEqual(0, self.cli("theme", "build", src, Path(tmp)/"bad.rebtheme")[0])
            p = src/"theme.json"; theme = json.loads(p.read_text())
            theme["layouts"]["menu.main"] = theme["layouts"].pop(HUD_TARGET); p.write_text(json.dumps(theme))
            self.assertNotEqual(0, self.cli("theme", "build", src, Path(tmp)/"bad.rebtheme")[0])

    def test_hud_rejects_bad_inputs(self):
        ex = ROOT/"examples"/"09-orbit-controls"
        theme = json.loads((ex/"theme.json").read_text()); doc = json.loads((ex/"layouts/watch.json").read_text())
        for bad in ({"type":"button","action":"@action/open_search"}, {"type":"text","bind":"player.url"},
                    {"type":"slot","slot":"page_body"}, {"type":"radial","sweepDeg":400},
                    {"type":"seek","action":"@player/toggle"}, {"type":"button","gesture":"dialSeek"},
                    {"type":"button","actionSetting":"does_not_exist"}):
            with self.subTest(bad=bad):
                d = deepcopy(doc)
                d["root"]["children"].append(bad)
                self.assertTrue(validate_hud_layout(d, HUD_TARGET, [HUD_CAPABILITY], theme["settings"]))
        settings = deepcopy(theme["settings"]); settings[0]["options"].append("@player/unknown")
        self.assertTrue(validate_hud_layout(doc, HUD_TARGET, [HUD_CAPABILITY], settings))
        self.assertTrue(validate_hud_layout({"target":HUD_TARGET, "root":{"type":"text","text":"no exit"}}, HUD_TARGET, [HUD_CAPABILITY]))
