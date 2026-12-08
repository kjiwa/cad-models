"""`customizer.preset_names` feeds the preset build, the compat check and the README generator.

A preset file that exists but holds no `parameterSets` object is an error in all three: read
as "no presets" it would build nothing, check nothing and drop the README section, all green.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from customizer import preset_names  # noqa: E402

MALFORMED = {
    "key missing": '{"parameterSet": {"Small": {}}}',
    "null": '{"parameterSets": null}',
    "list": '{"parameterSets": ["Small"]}',
    "top level not an object": "[]",
    "not JSON": "{not valid json",
}


class PresetNamesTestCase(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.json_path = os.path.join(self.tmpdir.name, "model.json")

    def _write(self, text):
        with open(self.json_path, "w", encoding="utf-8") as f:
            f.write(text)

    def test_absent_file_has_no_presets(self):
        self.assertEqual(preset_names(self.json_path), [])

    def test_names_keep_file_order_and_skip_empty(self):
        self._write('{"parameterSets": {"Wide": {}, "": {}, "Narrow": {}}}')
        self.assertEqual(preset_names(self.json_path), ["Wide", "Narrow"])

    def test_empty_parameter_sets_has_no_presets(self):
        self._write('{"parameterSets": {}}')
        self.assertEqual(preset_names(self.json_path), [])

    def test_malformed_file_is_an_error_naming_the_file(self):
        for label, text in MALFORMED.items():
            with self.subTest(label):
                self._write(text)
                with self.assertRaises(ValueError) as raised:
                    preset_names(self.json_path)
                self.assertIn(self.json_path, str(raised.exception))


if __name__ == "__main__":
    unittest.main()
