#!/usr/bin/env python3
"""Generate the Zed theme from spec/palette.json, and optionally install it.

Usage:
  python3 zed/build.py              # write themes/one-dark-graphite.json
  python3 zed/build.py --check      # exit 1 if the generated theme file is out of date
  python3 zed/build.py --install    # write it and copy it to the Zed config's themes folder

Everything color-related comes from the spec through role lookups. Zed-specific
choices (which slot or capture name gets which role) live in the tables below.
See spec/targets/zed.md.
"""
import json
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
THEME_FILE = HERE / "themes" / "one-dark-graphite.json"

sys.path.insert(0, str(ROOT / "spec"))
import resolve
from roles import E, P, R, T, TRANSPARENT, U, style

HUES = ("blue", "purple", "green", "orange", "cyan", "red", "yellow")


# ---------------------------------------------------------------- interface slots

def colors():
    bg = E("bg")
    c = {
        # surfaces
        "background.appearance": "opaque",
        "background": U("frame.bg"),
        "surface.background": U("popup.bg"),
        "elevated_surface.background": U("popup.bg"),
        "title_bar.background": U("titlebar.bg"),
        "title_bar.inactive_background": U("titlebar.bg-inactive"),
        "status_bar.background": U("statusbar.bg"),
        "toolbar.background": E("breadcrumb.bg"),
        "tab_bar.background": U("tab.bg"),
        "tab.inactive_background": U("tab.bg"),
        "tab.active_background": U("tab.active.bg"),
        "panel.background": U("island.bg"),
        "panel.overlay_background": U("island.bg"),
        "panel.overlay_hover": resolve.blend(U("list.hover"), U("island.bg")),
        "panel.focused_border": U("focus.border"),
        "panel.indent_guide": U("tree.guide"),
        "panel.indent_guide_hover": U("input.border"),
        "panel.indent_guide_active": U("input.border"),
        "pane.focused_border": U("focus.border"),
        "pane_group.border": U("island.separator"),

        # borders
        "border": U("popup.border"),
        "border.variant": U("island.separator"),
        "border.focused": U("focus.border"),
        "border.selected": U("focus.border"),
        "border.transparent": TRANSPARENT,
        "border.disabled": U("popup.border"),

        # controls: element = filled, ghost_element = no resting background (lists, toolbars)
        "element.background": U("button.secondary.bg"),
        "element.hover": U("button.secondary.hover"),
        "element.active": U("toolbar.pressed"),
        "element.selected": U("list.selection"),
        "element.disabled": U("button.secondary.bg"),
        "element.selection_background": E("selection"),
        "ghost_element.background": TRANSPARENT,
        "ghost_element.hover": U("list.hover"),
        "ghost_element.active": U("toolbar.pressed"),
        "ghost_element.selected": U("list.selection"),
        "ghost_element.disabled": TRANSPARENT,
        "drop_target.background": P("ui-selection/80"),
        "drop_target.border": U("focus.border"),

        # text and icons
        "text": U("text"),
        "text.muted": U("text.muted"),
        "text.placeholder": U("input.placeholder"),
        "text.disabled": U("text.disabled"),
        "text.accent": U("text.link"),
        "link_text.hover": U("text.link"),
        "icon": U("icon"),
        "icon.muted": U("text.muted"),
        "icon.placeholder": U("input.placeholder"),
        "icon.disabled": U("text.disabled"),
        "icon.accent": U("text.link"),
        "debugger.accent": style("invalid")["fg"],

        # scrollbar and minimap
        "scrollbar.thumb.background": U("scrollbar.thumb"),
        "scrollbar.thumb.hover_background": U("scrollbar.thumb-hover"),
        "scrollbar.thumb.active_background": U("scrollbar.thumb-hover"),
        "scrollbar.thumb.border": TRANSPARENT,
        "scrollbar.track.background": TRANSPARENT,
        "scrollbar.track.border": TRANSPARENT,
        "minimap.thumb.background": U("scrollbar.thumb"),
        "minimap.thumb.hover_background": U("scrollbar.thumb-hover"),
        "minimap.thumb.active_background": U("scrollbar.thumb-hover"),
        "minimap.thumb.border": TRANSPARENT,

        # editor
        "editor.foreground": E("fg"),
        "editor.background": bg,
        "editor.gutter.background": E("gutter.bg"),
        "editor.subheader.background": U("island.bg-inline"),
        "editor.active_line.background": E("current-line"),
        "editor.highlighted_line.background": E("current-line"),
        "editor.debugger_active_line.background": P("ed-debug-line/40"),
        "editor.line_number": E("line-number"),
        "editor.active_line_number": E("line-number.active"),
        "editor.hover_line_number": E("line-number.active"),
        "editor.code_lens.foreground": E("codelens"),
        "editor.invisible": E("whitespace"),
        "editor.wrap_guide": E("indent-guide"),
        "editor.active_wrap_guide": E("ruler"),
        "editor.indent_guide": E("indent-guide"),
        "editor.indent_guide_active": E("indent-guide.active"),
        "editor.document_highlight.read_background": P("fg-punct/30"),
        "editor.document_highlight.write_background": E("word.write.bg"),
        "editor.document_highlight.bracket_background": E("bracket.match.bg"),
        "search.match_background": E("search.match"),
        "search.active_match_background": E("search.current"),

        # diffs and version control
        "editor.diff_hunk.added.background": resolve.over(E("diff.added"), 0x99, bg),
        "editor.diff_hunk.added.hollow_background": resolve.over(E("diff.added"), 0x99, bg),
        "editor.diff_hunk.added.hollow_border": E("diff.added.stripe"),
        "editor.diff_hunk.deleted.background": resolve.over(E("diff.removed"), 0x99, bg),
        "editor.diff_hunk.deleted.hollow_background": resolve.over(E("diff.removed"), 0x99, bg),
        "editor.diff_hunk.deleted.hollow_border": E("diff.removed.stripe"),
        # changed words are drawn on top of the diff line, not the editor background
        "version_control.word_added": resolve.over(E("diff.added.text"), 0xCC, E("diff.added")),
        "version_control.word_deleted": resolve.over(E("diff.removed.text"), 0xCC, E("diff.removed")),
        "version_control.conflict_marker.ours": resolve.over(E("diff.added"), 0x99, bg),
        "version_control.conflict_marker.theirs": resolve.over(E("diff.modified"), 0x99, bg),
        "version_control.added": E("vcs.added"),
        "version_control.modified": E("vcs.modified"),
        "version_control.deleted": E("vcs.deleted"),
        "version_control.renamed": E("vcs.modified"),
        "version_control.conflict": E("vcs.conflict"),
        "version_control.ignored": E("vcs.ignored"),

        # terminal
        "terminal.background": T("bg"),
        "terminal.ansi.background": T("bg"),
        "terminal.foreground": T("fg"),
        "terminal.bright_foreground": T("bright-white"),
        "terminal.dim_foreground": U("text.secondary"),
    }
    for name in ("black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"):
        c[f"terminal.ansi.{name}"] = T(name)
        c[f"terminal.ansi.bright_{name}"] = T(f"bright-{name}")
        c[f"terminal.ansi.dim_{name}"] = resolve.blend(T(name) + "aa", T("bg"))

    # vim and helix mode indicators
    modes = {"normal": "normal", "insert": "insert", "replace": "replace", "visual": "visual",
             "visual_line": "visual", "visual_block": "visual",
             "helix_normal": "normal", "helix_select": "visual"}
    for slot, mode in modes.items():
        c[f"vim.{slot}.background"] = U(f"mode.{mode}")
        c[f"vim.{slot}.foreground"] = U("accent.fg") if mode == "normal" else bg
    c["vim.yank.background"] = P("yellow/40")
    c["vim.helix_jump_label.foreground"] = E("diagnostic.error")["fg"]

    # statuses: (foreground, background, border)
    def tint(fg):
        return fg + "1a", resolve.blend(fg + "60", bg)

    for slot in ("error", "warning", "info", "hint"):
        fg = E(f"diagnostic.{slot}")["fg"]
        c[slot], c[f"{slot}.background"], c[f"{slot}.border"] = fg, E(f"diagnostic.{slot}.bg"), tint(fg)[1]
    for slot, fg in {
        "created": E("vcs.added"),
        "modified": E("vcs.modified.file"),  # file names; the gutter uses version_control.*
        "deleted": E("vcs.deleted"),
        "renamed": E("vcs.modified.file"),
        "conflict": E("vcs.conflict"),
        "ignored": E("vcs.ignored"),
        "hidden": U("text.secondary"),
        "success": U("text.success"),
        "unreachable": style("unused")["fg"],
        "predictive": style("unused")["fg"],
    }.items():
        c[slot] = fg
        c[f"{slot}.background"], c[f"{slot}.border"] = tint(fg)
    return c


def players():
    # The first entry is the user's own cursor and selection, also in the terminal.
    out = [{"cursor": E("caret"), "background": E("caret"), "selection": E("selection")}]
    for hue in HUES:
        out.append({"cursor": P(hue), "background": P(hue), "selection": P(f"{hue}/3d")})
    return out


# ---------------------------------------------------------------- syntax

# Zed key -> syntax role. Tree-sitter captures fall back to the longest dotted prefix
# listed here. Semantic token rules don't: they need the exact name.
SYNTAX = {
    "attribute": "annotation",
    "attribute.builtin": "annotation",
    "attribute.jsx": "markup.attribute",
    "boolean": "boolean",
    "charset": "css.at-rule",
    "comment": "comment",
    "comment.doc": "comment",
    "concept": "type",
    "constant": "constant",
    "constant.builtin": "constant",
    "constant.macro": "cpp:macro",  # only C and C++ use it
    "constructor": "constructor.call",
    "diff.delta": "diff.changed",
    "diff.minus": "diff.deleted",
    "diff.plus": "diff.inserted",
    "embedded": "string.interpolation.content",
    "emphasis": "md.italic",
    "emphasis.strong": "md.bold",
    "enum": "type",
    "function": "function",
    "function.builtin": "builtin",
    "function.decorator": "python:annotation",  # only Python uses it
    "function.kwargs": "argument.named",
    "function.method.constructor": "function",
    "function.special": "macro",
    "import": "css.at-rule",
    "keyframes": "css.at-rule",
    "keyword": "keyword",
    "keyword.directive": "preprocessor",
    "keyword.jsdoc": "comment.doc.tag",
    "keyword.operator.regex": "regex.meta",
    "keyword.preproc": "preprocessor",
    "label": "label",
    "lifetime": "lifetime",
    "link_text": "md.link.text",
    "link_uri": "md.link.url",
    "markup.heading": "md.heading",
    "markup.link.url": "md.link.url",
    "media": "css.at-rule",
    "module": "namespace",
    "namespace": "namespace",
    "number": "number",
    "number.quantifier.regex": "regex.meta",
    "operator": "operator",
    "operator.regex": "regex.meta",
    "predictive": "unused",
    "preproc": "preprocessor",
    "primary": "text",
    "property": "property",
    "property.definition": "type.parameter",
    "property.json_key": "data.key",
    "punctuation": "punctuation.paren",
    "punctuation.bracket": "punctuation.brace",
    "punctuation.bracket.html": "markup.tag.punctuation",
    "punctuation.bracket.jsx": "markup.tag.punctuation",
    "punctuation.bracket.regex": "regex.bracket",
    "punctuation.delimiter": "punctuation.comma",
    "punctuation.delimiter.html": "markup.tag.punctuation",
    "punctuation.delimiter.jsx": "markup.tag.punctuation",
    "punctuation.delimiter.regex": "regex",
    "punctuation.embedded.markup": "md.code",
    "punctuation.list_marker": "md.list.marker",
    "punctuation.markup": "md.table.separator",
    "punctuation.special": "operator",  # TypeScript's type colons share it with ${ }
    "selector": "css.selector.tag",
    "selector.class": "css.selector.class",
    "selector.id": "css.selector.id",
    "selector.pseudo": "css.selector.pseudo",
    "string": "string",
    "string.doc": "string",  # Python docstrings, green in Rider without its Python plugin
    "string.escape": "string.escape",
    "string.regex": "regex",
    "string.regexp": "regex",
    "string.special": "css.color",
    "string.special.path": "string",
    "string.special.symbol": "symbol",
    "supports": "css.at-rule",
    "tag": "markup.tag",
    "tag.component": "type",
    "text": "text",
    "text.literal": "md.code",
    "title": "md.heading",
    "type": "type",
    "type.builtin": "type.primitive",
    "type.class.builtin": "python:builtin",
    "type.definition": "type",
    "type.enum.member": "enum.member",
    "type.event": "field",
    "type.parameter": "type.parameter",
    "type.unit": "css.value",
    "variable": "variable",
    "variable.builtin": "variable.global",
    "variable.member": "field",
    "variable.other.member": "field",
    "variable.jsdoc": "comment.doc.value",
    "variable.parameter": "parameter",
    "variable.special": "keyword.self",
    "variable.special.class": "field",  # Ruby's @@name and @name
    "variable.special.instance": "field",
    "variant": "enum.member",
    "keyword.modifier": "keyword",
}


def syntax():
    out = {}
    for key in sorted(SYNTAX):
        st = style(SYNTAX[key])
        entry = {"color": st.get("fg", style("text")["fg"])}
        # nested markdown emphasis has no color of its own
        if key.startswith("emphasis"):
            del entry["color"]
        # explicit style, so italics never leak between overlapping highlights
        entry["font_style"] = "italic" if st.get("italic") else "normal"
        if st.get("bold"):
            entry["font_weight"] = 700
        out[key] = entry
    hint = {"color": E("inlay.fg"), "background_color": E("inlay.bg"), "font_style": "normal"}
    out["hint"] = hint
    return dict(sorted(out.items()))


# ---------------------------------------------------------------- output

def theme():
    return {
        "$schema": "https://zed.dev/schema/themes/v0.2.0.json",
        "name": R["name"],
        "author": "Dziok Studio",
        "themes": [{
            "name": R["name"],
            "appearance": R["variant"],
            "style": {
                **colors(),
                "accents": [E(f"bracket.level.{i}") for i in range(1, 7)],
                "players": players(),
                "syntax": syntax(),
            },
        }],
    }


def render():
    return json.dumps(theme(), indent=2) + "\n"


def main(argv):
    text = render()
    if "--check" in argv:
        current = THEME_FILE.read_text() if THEME_FILE.exists() else ""
        if current != text:
            print(f"{THEME_FILE.relative_to(ROOT)} is out of date; run zed/build.py", file=sys.stderr)
            return 1
        print("up to date", file=sys.stderr)
        return 0
    THEME_FILE.parent.mkdir(exist_ok=True)
    THEME_FILE.write_text(text)
    print(f"wrote {THEME_FILE.relative_to(ROOT)}", file=sys.stderr)
    if "--install" in argv:
        config = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
        dest = config / "zed" / "themes" / THEME_FILE.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(THEME_FILE, dest)
        print(f"installed {dest}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
