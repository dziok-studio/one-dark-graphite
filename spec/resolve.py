#!/usr/bin/env python3
"""Validate spec/palette.json and print it fully resolved.

Usage:
  python3 spec/resolve.py                 # resolved JSON to stdout
  python3 spec/resolve.py --blend         # also flatten alpha onto a background (for targets without alpha)
  python3 spec/resolve.py --check         # validate only; exit 1 on errors

Resolved output keeps the same sections. Every colour becomes "#rrggbb" or "#rrggbbaa"
(or "#rrggbb" only with --blend). "$" keys are dropped, except each section's
"$derived" list, which is kept so ports can report provenance.
"""
import json
import re
import sys
from pathlib import Path

HEX = re.compile(r"^#[0-9a-f]{6}([0-9a-f]{2})?$")
REF = re.compile(r"^([a-z0-9-]+)(?:/([0-9a-f]{2}))?$")
KEYWORDS = {"inherit"}
STYLE_KEYS = {"fg", "bg", "italic", "bold", "strikethrough", "underline"}
COLOR_SECTIONS = ("ui", "editor", "terminal")


def load(path):
    return json.loads(Path(path).read_text())


class Resolver:
    def __init__(self, spec, blend_bg=None):
        self.palette = spec["palette"]
        self.errors = []
        self.blend_bg = blend_bg
        for k, v in self.palette.items():
            if not HEX.match(v):
                self.errors.append(f"palette.{k}: not a hex colour: {v!r}")

    def color(self, value, where):
        if value in KEYWORDS:
            return value
        if HEX.match(value):
            hexv = value
        else:
            m = REF.match(value)
            if not m or m.group(1) not in self.palette:
                self.errors.append(f"{where}: unknown colour {value!r}")
                return value
            base = self.palette[m.group(1)]
            if m.group(2):
                if len(base) == 9:
                    self.errors.append(f"{where}: alpha suffix on a colour that already has alpha: {value!r}")
                hexv = base[:7] + m.group(2)
            else:
                hexv = base
        if self.blend_bg and len(hexv) == 9:
            hexv = blend(hexv, self.blend_bg)
        return hexv

    def style(self, obj, where):
        out = {}
        for k, v in obj.items():
            if k.startswith("$"):
                continue
            if k not in STYLE_KEYS:
                self.errors.append(f"{where}: unknown style key {k!r}")
            elif k in ("fg", "bg"):
                out[k] = self.color(v, f"{where}.{k}")
            elif k == "underline":
                if not isinstance(v, dict) or v.get("style") not in ("straight", "wavy"):
                    self.errors.append(f"{where}.underline: needs {{style: straight|wavy, color}}")
                else:
                    out[k] = {"style": v["style"], "color": self.color(v["color"], f"{where}.underline")}
            else:
                out[k] = bool(v)
        return out

    def section(self, sec, name):
        out = {}
        derived = sec.get("$derived", [])
        for d in derived:
            if d not in sec:
                self.errors.append(f"{name}.$derived: {d!r} is not a role in this section")
        for k, v in sec.items():
            if k.startswith("$"):
                continue
            where = f"{name}.{k}"
            if isinstance(v, dict):
                out[k] = self.style(v, where)
            elif isinstance(v, bool):
                out[k] = v
            else:
                out[k] = self.color(v, where)
        if derived:
            out["$derived"] = derived
        return out


def blend(rgba, bg):
    a = int(rgba[7:9], 16) / 255
    c = [int(rgba[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * a + y * (1 - a)):02x}" for x, y in zip(c, b))


def over(hex_color, alpha, bg):
    """Inverse of blend(): the #rrggbbaa that, drawn at `alpha` over `bg`, yields hex_color.

    For apps that want translucent backgrounds where the spec gives the solid color Rider shows.
    """
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    t = [int(hex_color[i:i + 2], 16) for i in (1, 3, 5)]
    a = alpha / 255
    c = [round((x - y * (1 - a)) / a) for x, y in zip(t, b)]
    if not all(0 <= v <= 255 for v in c):
        raise ValueError(f"{hex_color} cannot be reached at alpha {alpha:#x} over {bg}")
    return "#" + "".join(f"{v:02x}" for v in c) + f"{alpha:02x}"


def resolve(spec, blend_bg=None):
    r = Resolver(spec, blend_bg)
    out = {k: spec[k] for k in ("formatVersion", "name", "version", "variant")}
    out["font"] = {k: v for k, v in spec["font"].items() if not k.startswith("$")}
    for name in COLOR_SECTIONS + ("syntax",):
        out[name] = r.section(spec[name], name)
    out["syntax-overrides"] = {}
    for lang, roles in spec["syntax-overrides"].items():
        if lang.startswith("$"):
            continue
        out["syntax-overrides"][lang] = {}
        for role, st in roles.items():
            if role not in spec["syntax"]:
                r.errors.append(f"syntax-overrides.{lang}.{role}: no such base role")
            out["syntax-overrides"][lang][role] = r.style(st, f"syntax-overrides.{lang}.{role}")
    return out, r.errors


def main(argv):
    spec = load(Path(__file__).with_name("palette.json"))
    blend_bg = spec["palette"]["ed-bg"] if "--blend" in argv else None
    out, errors = resolve(spec, blend_bg)
    for e in errors:
        print("error:", e, file=sys.stderr)
    if "--check" in argv:
        print("ok" if not errors else f"{len(errors)} error(s)", file=sys.stderr)
    else:
        json.dump(out, sys.stdout, indent=2)
        print()
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
