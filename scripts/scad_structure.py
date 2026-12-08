#!/usr/bin/env python3
"""Check the structure of first-party OpenSCAD: nesting depth, module length, nested modules, file scope.

Usage: scad_structure.py
Prints one `path:line: message` per violation and exits 1 if there are any.
"""

import os
import re
import subprocess
import sys
from collections import namedtuple

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SOURCE_DIRS = ("models", "lib/pegboard", "lib/peglock")
EXCLUDED_DIRS = {"build", "dist"}
SUBMODULE_DIRS = ("lib/BOSL2", "lib/threads-scad")
MAX_DEPTH = 4
MAX_LENGTH = 50

TRANSFORMS = {"translate", "rotate", "mirror", "scale", "color", "render"}

Module = namedtuple("Module", "name line length depth nested")
Statement = namedtuple("Statement", "line allowed head")
Violation = namedtuple("Violation", "rule path line message")

_NOISE = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"', re.DOTALL)
_MODULE = re.compile(r"\bmodule\s+(\w+)\s*\(")
_DIRECTIVE = re.compile(r"(?:include|use)\s*<[^>]*>")
_DEFINITION = re.compile(r"(?:module|function)\b")
_CHECK_CALL = re.compile(r"(?:assert|echo)\s*\(")
_ASSIGNMENT = re.compile(r"\$?\w+\s*(?:\[[^\]]*\])?\s*=(?!=)")
_CALL = re.compile(r"(\w+)\s*\(")
_IF = re.compile(r"if\s*\(")
_ELSE = re.compile(r"else\b")
_CLOSERS = {"(": ")", "[": "]", "{": "}"}


def _blank(match):
    return re.sub(r"[^\n]", " ", match.group())


def strip_noise(text):
    """Blank comments and string literals, keeping offsets and newlines."""
    return _NOISE.sub(_blank, text)


def _match_close(text, open_pos):
    """Index of the bracket closing the one at open_pos, or len(text)."""
    opener = text[open_pos]
    closer = _CLOSERS[opener]
    depth = 0
    for i in range(open_pos, len(text)):
        depth += (text[i] == opener) - (text[i] == closer)
        if depth == 0:
            return i
    return len(text)


def _max_brace_depth(text):
    """Blocks nested inside the module body; the module's own brace counts 0."""
    depth = peak = 0
    for c in text:
        depth += (c == "{") - (c == "}")
        peak = max(peak, depth)
    return max(peak - 1, 0)


def _statement_end(text, start):
    directive = _DIRECTIVE.match(text, start)
    if directive:
        return directive.end()
    depth = 0
    for i in range(start, len(text)):
        c = text[i]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
            if c == "}" and depth == 0:
                return i + 1
        elif c == ";" and depth == 0:
            return i + 1
    return len(text)


def _raw_spans(text):
    """(start, end) of each top-level statement; an `else` branch is its own span."""
    spans = []
    pos = 0
    while True:
        match = re.compile(r"\S").search(text, pos)
        if not match:
            return spans
        end = _statement_end(text, match.start())
        spans.append((match.start(), end))
        pos = end


def _spans(text):
    """Top-level statements with each `else` branch joined to its `if`."""
    merged = []
    for start, end in _raw_spans(text):
        if merged and _ELSE.match(text, start):
            merged[-1] = (merged[-1][0], end)
        elif text[start:end].strip() != ";":
            merged.append((start, end))
    return merged


def _line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def _module_spans(text):
    found = []
    for match in _MODULE.finditer(text):
        params_end = _match_close(text, match.end() - 1)
        start = re.compile(r"\s*").match(text, params_end + 1).end()
        end = _statement_end(text, start)
        found.append((match.group(1), match.start(), end, _max_brace_depth(text[start:end])))
    return found


def modules_in(text):
    text = strip_noise(text)
    spans = _module_spans(text)
    return [
        Module(
            name,
            _line_of(text, start),
            _line_of(text, end - 1) - _line_of(text, start) + 1,
            depth,
            [inner for inner, s, _, _ in spans if start < s < end],
        )
        for name, start, end, depth in spans
    ]


def _is_declaration(head):
    return any(p.match(head) for p in (_DEFINITION, _DIRECTIVE, _CHECK_CALL, _ASSIGNMENT))


def _children_ok(rest, known):
    rest = rest.strip()
    if rest == ";":
        return True
    if rest.startswith("{"):
        close = _match_close(rest, 0)
        inner = rest[1:close]
        return rest[close + 1 :].strip() == "" and all(_statement_ok(inner[s:e], known) for s, e in _spans(inner))
    return _statement_ok(rest, known)


def _if_ok(stmt, known):
    rest = stmt[_match_close(stmt, _IF.match(stmt).end() - 1) + 1 :]
    spans = _raw_spans(rest)
    if not spans or not _children_ok(rest[spans[0][0] : spans[0][1]], known):
        return False
    if len(spans) == 1:
        return True
    return _children_ok(rest[spans[1][0] :].strip()[len("else") :], known)


def _statement_ok(stmt, known):
    stmt = stmt.lstrip("%#!* \t\r\n")
    if _IF.match(stmt):
        return _if_ok(stmt, known)
    call = _CALL.match(stmt)
    if not call:
        return False
    rest = stmt[_match_close(stmt, call.end() - 1) + 1 :]
    if call.group(1) in TRANSFORMS:
        return rest.strip() not in ("", ";") and _children_ok(rest, known)
    return call.group(1) in known and _children_ok(rest, known)


def file_scope_in(text, known):
    text = strip_noise(text)
    statements = []
    for start, end in _spans(text):
        head = text[start:end].lstrip()
        if not _is_declaration(head):
            statements.append(Statement(_line_of(text, start), _statement_ok(head, known), " ".join(head.split())[:60]))
    return statements


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def modules(path):
    return modules_in(_read(path))


def file_scope(path, known):
    return file_scope_in(_read(path), known)


def _tracked(root):
    out = subprocess.run(["git", "ls-files", "--"] + list(SOURCE_DIRS), cwd=root, capture_output=True, text=True, check=True)
    return [line for line in out.stdout.splitlines() if line.endswith(".scad")]


def first_party_files(root=REPO_ROOT):
    """Real paths relative to root, each file once, submodules and build output excluded."""
    seen = set()
    for rel in _tracked(root):
        real = os.path.relpath(os.path.realpath(os.path.join(root, rel)), os.path.realpath(root))
        parts = set(real.split(os.sep))
        if os.path.isfile(os.path.join(root, real)) and not parts & EXCLUDED_DIRS and not real.startswith(SUBMODULE_DIRS):
            seen.add(real)
    return sorted(seen)


def known_modules(files, root=REPO_ROOT):
    return {m.name for f in files for m in modules(os.path.join(root, f))}


def _module_violations(path, mods):
    for m in mods:
        if m.depth > MAX_DEPTH:
            yield Violation("depth", path, m.line, f"module {m.name}: block depth {m.depth} exceeds {MAX_DEPTH}")
        if m.length > MAX_LENGTH:
            yield Violation("length", path, m.line, f"module {m.name}: {m.length} lines exceeds {MAX_LENGTH}")
        for inner in m.nested:
            yield Violation("nested", path, m.line, f"module {m.name}: defines module {inner}")


def violations(root=REPO_ROOT):
    files = first_party_files(root)
    known = known_modules(files, root)
    found = []
    for f in files:
        full = os.path.join(root, f)
        found.extend(_module_violations(f, modules(full)))
        for s in file_scope(full, known):
            if not s.allowed:
                found.append(Violation("file_scope", f, s.line, f"file-scope statement not a module call: {s.head}"))
    return found


def main():
    found = violations()
    for v in found:
        print(f"{v.path}:{v.line}: {v.message}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
