"""Validate the exact manifests and local $refs seen by a Draft 2020-12-aware theme editor."""
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator
from referencing import Registry, Resource


class NativeEditorSchemaTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[1]
        docs = {p.name: json.loads(p.read_text(encoding="utf8")) for p in (self.root / "schemas").glob("*.schema.json")}
        # No network fallback: even the raw URL $id and relative native-modules $ref resolve locally.
        registry = Registry().with_resources((s["$id"], Resource.from_contents(s)) for s in docs.values())
        self.validators = {}
        for name, schema in docs.items():
            Draft202012Validator.check_schema(schema)
            self.validators[name] = Draft202012Validator(schema, registry=registry)

    def test_shipped_native_samples_validate_as_persisted(self):
        for name in ("30-orbit-dial", "31-station-reader"):
            for entry in ("manifest", "theme"):
                with self.subTest(name=name, entry=entry):
                    actual = json.loads((self.root/"examples"/name/(entry+".json")).read_text(encoding="utf8"))
                    self.validators[entry+".schema.json"].validate(actual)

    def test_module_exports_only_unique_known_slots(self):
        original = json.loads((self.root/"examples"/"30-orbit-dial"/"manifest.json").read_text(encoding="utf8"))
        check = self.validators["manifest.schema.json"]
        for bad in (["player","player"], ["other"], "menu", [0], None):
            self.assertFalse(check.is_valid(dict(original, moduleExports=bad)), bad)
        for good in ([], ["player"], ["player","menu","palette"]):
            self.assertTrue(check.is_valid(dict(original, moduleExports=good)), good)

    def test_editor_follows_native_module_ref(self):
        check = self.validators["theme.schema.json"]
        self.assertFalse(check.is_valid({"nativeModules":{"message.presentation_v2":{"toolColumns":3}}}))
        self.assertTrue(check.is_valid({"nativeModules":{"message.presentation_v2":{"toolColumns":2}}}))
