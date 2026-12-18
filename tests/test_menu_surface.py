import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class MenuSurfaceTests(unittest.TestCase):
    def cli(self, *args):
        p = subprocess.run([sys.executable, "-m", "rebili_sdk", *map(str,args), "--json"], cwd=ROOT,
            env={**os.environ, "PYTHONPATH":str(ROOT/"src")}, capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def test_actual_source_and_package_entry_points(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=ROOT/"examples/11-dynamic-menu"
            out=Path(tmp)/"satellite.rebtheme"
            rc, built = self.cli("theme","build",src,out)
            self.assertEqual(0,rc,built)
            self.assertEqual(0,self.cli("theme","validate",out)[0])
            with zipfile.ZipFile(out) as z:
                root=json.loads(z.read("layouts/navigation.json"))["root"]
                self.assertEqual("menu.enabled",root["items"])
                self.assertNotIn("action",root["children"][0])
                self.assertEqual("menu.label",root["children"][0]["bind"])

    def test_we_do_not_advertise_capability_that_did_not_validate(self):
        ex=ROOT/"examples/11-dynamic-menu"
        for name,mutate in [
            ("theme.json",lambda d:d["layouts"].update({"menu.main":d["layouts"]["menu.surface"]})),
            ("manifest.json",lambda d:d.update(requires=["layout.dsl_v2"],optional=["menu.surface_v1"])),
            ("layouts/navigation.json",lambda d:d["root"]["children"][0].update(action="@action/open_settings")),
            ("layouts/navigation.json",lambda d:d["root"].update(activation="automatic")),
            ("layouts/navigation.json",lambda d:d["root"].update(pageSize=5)),
            ("layouts/navigation.json",lambda d:d["root"].update(showIcons="yes")),
            ("layouts/navigation.json",lambda d:d["root"].update(items="private.messages")),
        ]:
            with tempfile.TemporaryDirectory() as tmp:
                source=Path(tmp)/"source";shutil.copytree(ex,source)
                p=source/name; data=json.loads(p.read_text()); mutate(data); p.write_text(json.dumps(data))
                self.assertNotEqual(0,self.cli("theme","build",source,Path(tmp)/"bad.rebtheme")[0])
