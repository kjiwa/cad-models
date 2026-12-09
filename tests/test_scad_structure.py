"""Structure rules for first-party OpenSCAD, and the parser behind scripts/scad_structure.py."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import scad_structure  # noqa: E402


def _modules(text):
    return scad_structure.modules_in(text)


def _scope(text, known=("part",)):
    return [(s.line, s.allowed) for s in scad_structure.file_scope_in(text, set(known))]


class ModuleParserTest(unittest.TestCase):
    def test_depth_and_length(self):
        text = "module a() {\n  if (x) {\n    for (i = [0:1]) {\n      cube(1);\n    }\n  }\n}\n"
        (a,) = _modules(text)
        self.assertEqual((a.name, a.line, a.length, a.depth), ("a", 1, 7, 2))

    def test_later_module_line(self):
        (_, b) = _modules("module a() { }\n\nmodule b(p = [1, 2]) {\n  cube(1);\n}\n")
        self.assertEqual((b.name, b.line, b.length, b.depth), ("b", 3, 3, 0))

    def test_nested_module(self):
        outer, inner = _modules("module outer() {\n  module inner() { cube(1); }\n  inner();\n}\n")
        self.assertEqual(outer.nested, ["inner"])
        self.assertEqual(inner.nested, [])

    def test_braces_in_comments_and_strings_ignored(self):
        text = 'module a() {\n  // { { {\n  /* { {\n } */\n  echo("}{{{");\n}\n'
        (a,) = _modules(text)
        self.assertEqual((a.length, a.depth), (6, 0))

    def test_module_keyword_in_comment_ignored(self):
        self.assertEqual(_modules("// module fake() {}\n/* module fake2() {} */\n"), [])

    def test_single_statement_module(self):
        a, _ = _modules("module a() cube(1);\nmodule b() { }\n")
        self.assertEqual((a.length, a.depth), (1, 0))

    def test_control_without_braces_counts_as_a_level(self):
        (a,) = _modules("module a() {\n  for (i = [0:1]) for (j = [0:1]) if (i != j) translate([i, j, 0]) cube(1);\n}\n")
        self.assertEqual(a.depth, 3)

    def test_chained_calls_without_braces_are_flat(self):
        (a,) = _modules("module a() {\n  translate([1, 0, 0]) rotate(90) linear_extrude(2) circle(1);\n}\n")
        self.assertEqual(a.depth, 0)

    def test_else_if_chain_is_one_level(self):
        (a,) = _modules("module a() {\n  if (x) {\n    cube(1);\n  } else if (y) {\n    cube(2);\n  } else {\n    cube(3);\n  }\n}\n")
        self.assertEqual(a.depth, 1)

    def test_else_branch_belongs_to_a_module_without_braces(self):
        text = "module a() if (x) {\n  cube(1);\n} else {\n  for (i = [0:1]) {\n    module inner() { cube(1); }\n  }\n}\n"
        a, inner = _modules(text)
        self.assertEqual((a.length, a.depth, a.nested), (7, 2, ["inner"]))


class FileScopeTest(unittest.TestCase):
    def test_declarations_are_not_statements(self):
        text = "include <BOSL2/std.scad>\nuse <x.scad>\nw = 3;\nfunction f(a) = a * 2;\nmodule part() { cube(1); }\n"
        text += "assert(w > 1);\necho(w);\n"
        self.assertEqual(_scope(text), [])

    def test_module_call_chain_allowed(self):
        self.assertEqual(_scope("part();\ntranslate([1, 2, 3]) rotate(90) part();\n%part();\n"), [(1, True), (2, True), (3, True)])

    def test_block_of_module_calls_allowed(self):
        self.assertEqual(_scope("color(\"red\") {\n  part();\n  translate([1, 0, 0]) part();\n}\n"), [(1, True)])

    def test_builtin_geometry_disallowed(self):
        text = "cube(1);\ndifference() {\n  part();\n}\ntranslate([1, 0, 0]) cylinder(h = 1);\nfor (i = [0:1]) part();\n"
        self.assertEqual(_scope(text), [(1, False), (2, False), (5, False), (6, False)])

    def test_unknown_module_disallowed(self):
        self.assertEqual(_scope("diamond();\n"), [(1, False)])

    def test_transform_without_module_disallowed(self):
        self.assertEqual(_scope("translate([1, 0, 0]);\n"), [(1, False)])

    def test_if_else_dispatch(self):
        text = 'if (a == "x") part();\nelse if (a == "y") {\n  translate([1, 0, 0]) part();\n} else part();\n'
        self.assertEqual(_scope(text), [(1, True)])

    def test_if_with_disallowed_branch(self):
        self.assertEqual(_scope("if (a) part();\nelse cube(1);\n"), [(1, False)])
        self.assertEqual(_scope("if (a) {\n  cube(1);\n}\n"), [(1, False)])

    def test_geometry_behind_a_check_is_a_statement(self):
        text = "assert(w > 0) cube(1);\necho(w) difference() {\n  part();\n}\nassert(w > 0) echo(w) part();\nassert(w > 0) assert(w < 9);\n"
        self.assertEqual(_scope(text), [(1, False), (2, False), (5, True)])

    def test_noise_does_not_hide_statements(self):
        self.assertEqual(_scope('// part();\n/* cube(1); */\necho("cube(1);");\n'), [])


class FirstPartyFilesTest(unittest.TestCase):
    def test_submodules_and_build_output_excluded(self):
        files = scad_structure.first_party_files()
        self.assertTrue(files)
        for f in files:
            self.assertFalse(f.startswith(scad_structure.SUBMODULE_DIRS), f)
            self.assertFalse(set(f.split(os.sep)) & scad_structure.EXCLUDED_DIRS, f)
        self.assertEqual(len(files), len(set(files)))


class RepoStructureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.found = scad_structure.violations()

    def _assert_none(self, rule, what):
        offenders = [f"{v.path}:{v.line}: {v.message}" for v in self.found if v.rule == rule]
        self.assertEqual(offenders, [], f"{len(offenders)} {what}:\n" + "\n".join(offenders))

    def test_brace_depth(self):
        self._assert_none("depth", f"modules with blocks nested deeper than {scad_structure.MAX_DEPTH}")

    def test_module_length(self):
        self._assert_none("length", f"modules longer than {scad_structure.MAX_LENGTH} lines")

    def test_no_nested_modules(self):
        self._assert_none("nested", "modules defined inside a module")

    def test_file_scope_is_module_calls(self):
        self._assert_none("file_scope", "file-scope statements that are not module calls or if/else dispatch")


if __name__ == "__main__":
    unittest.main()
