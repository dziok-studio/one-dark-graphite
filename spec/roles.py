"""Role lookups shared by the port generators (vscode/build.py, zed/build.py).

U() ui, E() editor, T() terminal, P() palette expression, style() syntax.
A name that isn't in the spec stops the build.
"""
import sys
from pathlib import Path

import resolve

_SPEC = resolve.load(Path(__file__).with_name("palette.json"))
R, _ERRORS = resolve.resolve(_SPEC)
if _ERRORS:
    sys.exit("spec/palette.json has errors:\n  " + "\n  ".join(_ERRORS))
_RESOLVER = resolve.Resolver(_SPEC)
TRANSPARENT = "#00000000"


def _get(section, role):
    if role not in R[section]:
        sys.exit(f"unknown role {section}.{role}")
    return R[section][role]


def U(role):
    return _get("ui", role)


def E(role):
    return _get("editor", role)


def T(role):
    return _get("terminal", role)


def P(expr):
    """A palette expression such as 'ed-debug-line/40', for tints only one app needs."""
    out = _RESOLVER.color(expr, f"P({expr!r})")
    if _RESOLVER.errors:
        sys.exit("\n".join(_RESOLVER.errors))
    return out


def style(ref):
    """Syntax style for 'role' or 'lang:role' (applies syntax-overrides)."""
    lang, _, role = ref.rpartition(":")
    if not lang:
        return _get("syntax", role)
    st = R["syntax-overrides"].get(lang, {}).get(role)
    if st is None:
        sys.exit(f"no syntax-override {lang}.{role}")
    return st
