#!/usr/bin/env python3
"""Check that spec/palette.json still matches the JetBrains sources in ../jetbrains/.

  python3 spec/check_jetbrains.py    # exit 1 and list every role that differs

Covers the roles that have one clear JetBrains key. overrides.icls (the user's own edits,
copied from Rider) wins over OneDarkDarker.xml, as it does in the IDE.
"""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from roles import E, U, style

JB = Path(__file__).resolve().parent.parent / "jetbrains"

SYNTAX = {
    "comment": "DEFAULT_LINE_COMMENT", "comment.doc.tag": "DEFAULT_DOC_COMMENT_TAG",
    "comment.doc.value": "DEFAULT_DOC_COMMENT_TAG_VALUE", "comment.todo": "TODO_DEFAULT_ATTRIBUTES",
    "shebang": "BASH.SHEBANG", "keyword": "DEFAULT_KEYWORD", "operator": "DEFAULT_OPERATION_SIGN",
    "punctuation.brace": "DEFAULT_BRACES", "punctuation.comma": "DEFAULT_COMMA",
    "punctuation.semicolon": "DEFAULT_SEMICOLON", "string": "DEFAULT_STRING",
    "string.escape": "DEFAULT_VALID_STRING_ESCAPE", "string.format": "ReSharper.FORMAT_STRING_ITEM",
    "regex": "JS.REGEXP", "regex.meta": "REGEXP.META", "regex.bracket": "REGEXP.BRACKETS",
    "number": "DEFAULT_NUMBER", "constant": "DEFAULT_CONSTANT", "function": "DEFAULT_FUNCTION_DECLARATION",
    "function.call": "DEFAULT_FUNCTION_CALL", "constructor.call": "CONSTRUCTOR_CALL_ATTRIBUTES",
    "namespace": "DEFAULT_IDENTIFIER",  # what Rider falls back to for C# namespaces
    "typescript:namespace": "TS.MODULE_NAME", "type": "DEFAULT_CLASS_NAME", "type.parameter": "TYPE_PARAMETER_NAME_ATTRIBUTES",
    "annotation": "DEFAULT_METADATA", "variable.global": "DEFAULT_GLOBAL_VARIABLE",
    "variable.static.readonly": "STATIC_FINAL_FIELD_ATTRIBUTES", "parameter": "DEFAULT_PARAMETER",
    "field": "DEFAULT_INSTANCE_FIELD", "label": "DEFAULT_LABEL", "lifetime": "org.rust.LIFETIME",
    "unused": "NOT_USED_ELEMENT_ATTRIBUTES", "deprecated": "DEPRECATED_ATTRIBUTES",
    "hyperlink": "HYPERLINK_ATTRIBUTES", "markup.tag": "HTML_TAG_NAME", "markup.attribute": "XML_ATTRIBUTE_NAME",
    "markup.entity": "HTML_ENTITY_REFERENCE", "data.key": "JSON.PROPERTY_KEY", "data.anchor": "YAML_ANCHOR",
    "css.selector.tag": "CSS.TAG_NAME", "css.selector.id": "CSS.HASH", "css.selector.class": "CSS.IDENT",
    "css.selector.pseudo": "CSS.PSEUDO", "css.property": "CSS.PROPERTY_NAME", "css.value": "CSS.PROPERTY_VALUE",
    "css.color": "CSS.COLOR", "css.at-rule": "CSS.KEYWORD", "css.function": "CSS.FUNCTION", "css.url": "CSS.URL",
    "md.heading": "MARKDOWN_HEADER_LEVEL_1", "md.code": "MARKDOWN_CODE_SPAN", "md.link.text": "MARKDOWN_LINK_TITLE",
    "md.bold": "MARKDOWN_BOLD", "md.italic": "MARKDOWN_ITALIC",
    "html:markup.attribute": "HTML_ATTRIBUTE_NAME", "rust:type.primitive": "org.rust.PRIMITIVE_TYPE",
    "go:type.primitive": "GO_BUILTIN_TYPE", "java:enum.member": "ENUM_CONST",
    "cpp:enum.member": "ReSharper.CPP_ENUM_ENUMERATOR_IDENTIFIER",
    "cpp:macro": "ReSharper.CPP_PREPROCESSOR_MACRO_IDENTIFIER",
    "python:builtin": "PY.BUILTIN_NAME", "python:annotation": "PY.DECORATOR",
}
EDITOR = {  # role: color key, or (attribute, property)
    "bg": ("TEXT", "BACKGROUND"), "fg": ("TEXT", "FOREGROUND"),
    "current-line": "CARET_ROW_COLOR", "caret": "CARET_COLOR", "selection": "SELECTION_BACKGROUND",
    "line-number": "LINE_NUMBERS_COLOR", "line-number.active": "LINE_NUMBER_ON_CARET_ROW_COLOR",
    "indent-guide": "INDENT_GUIDE", "indent-guide.active": "SELECTED_INDENT_GUIDE", "ruler": "RIGHT_MARGIN_COLOR",
    "docs.bg": "DOCUMENTATION_COLOR", "completion.bg": "LOOKUP_COLOR", "vcs.added": "ADDED_LINES_COLOR",
    "vcs.modified": "MODIFIED_LINES_COLOR", "vcs.deleted": "DELETED_LINES_COLOR",
    "search.match": ("SEARCH_RESULT_ATTRIBUTES", "BACKGROUND"),
    "word.read.border": ("IDENTIFIER_UNDER_CARET_ATTRIBUTES", "EFFECT_COLOR"),
    "word.write.bg": ("WRITE_IDENTIFIER_UNDER_CARET_ATTRIBUTES", "BACKGROUND"),
    "bracket.match.bg": ("MATCHED_BRACE_ATTRIBUTES", "BACKGROUND"),
    "bracket.unmatched.bg": ("UNMATCHED_BRACE_ATTRIBUTES", "BACKGROUND"),
    "fold.bg": ("FOLDED_TEXT_ATTRIBUTES", "BACKGROUND"), "inlay.bg": ("INLAY_DEFAULT", "BACKGROUND"),
    "inlay.fg": ("INLAY_DEFAULT", "FOREGROUND"), "debug.breakpoint-line": ("BREAKPOINT_ATTRIBUTES", "BACKGROUND"),
    "diff.added": ("DIFF_INSERTED", "BACKGROUND"), "diff.removed": ("DIFF_DELETED", "BACKGROUND"),
    "diff.modified": ("DIFF_MODIFIED", "BACKGROUND"), "diff.conflict": ("DIFF_CONFLICT", "BACKGROUND"),
}
UI = {
    "frame.bg": "MainWindow.background", "island.bg": "Island.borderColor", "island.bg-inline": "Table.stripeColor",
    "text": "*.foreground", "text.muted": "ToolTip.infoForeground", "text.secondary": "*.infoForeground",
    "text.disabled": "*.disabledForeground", "text.link": "Link.activeForeground",
    "text.error": "Label.errorForeground", "text.warning": "Label.warningForeground",
    "text.success": "Label.successForeground", "accent": "Button.default.startBackground",
    "accent.fg": "Button.default.foreground", "focus.border": "*.focusColor", "list.selection": "*.selectionBackground",
    "list.selection-inactive": "*.selectionInactiveBackground", "list.hover": "List.hoverBackground",
    "list.match": "CompletionPopup.matchForeground", "tree.guide": "Tree.hash", "tab.bg": "EditorTabs.background",
    "tab.active.bg": "EditorTabs.underlinedTabBackground", "tab.active.underline": "EditorTabs.underlinedBorderColor",
    "tab.active-unfocused.bg": "EditorTabs.inactiveUnderlinedTabBackground",
    "tab.active-unfocused.underline": "EditorTabs.inactiveUnderlinedTabBorderColor",
    "tab.hover": "EditorTabs.hoverBackground", "popup.bg": "Popup.background", "popup.border": "Popup.borderColor",
    "tooltip.bg": "ToolTip.background", "notification.bg": "Notification.background", "input.bg": "TextField.background",
    "input.border": "Component.borderColor", "toolbar.hover": "ActionButton.hoverBackground",
    "toolbar.pressed": "ActionButton.pressedBackground", "toolbar.selected": "ToolWindow.Button.selectedBackground",
    "badge.bg": "Counter.background", "badge.fg": "Counter.foreground", "scrollbar.thumb": "ScrollBar.thumbColor",
    "scrollbar.thumb-hover": "ScrollBar.hoverThumbColor", "statusbar.bg": "StatusBar.background",
    "titlebar.bg": "MainToolbar.background", "error.bg": "Banner.errorBackground",
    "error.border": "Banner.errorBorderColor", "warning.bg": "Banner.warningBackground",
    "warning.border": "Banner.warningBorderColor", "success.bg": "Banner.successBackground",
    "success.border": "Banner.successBorderColor", "info.bg": "Banner.infoBackground",
    "info.border": "Banner.infoBorderColor",
}


def hexa(value):
    return "#" + value.lstrip("#").lower()


def load_scheme():
    colors, attrs = {}, {}
    for name in ("OneDarkDarker.xml", "overrides.icls"):
        root = ET.parse(JB / name).getroot()
        colors.update((o.get("name"), o.get("value")) for o in root.iterfind("colors/option"))
        for o in root.iterfind("attributes/option"):
            v = o.find("value")
            if v is not None:  # an empty <value/> counts: it means default text, not "inherit"
                attrs[o.get("name")] = {p.get("name"): p.get("value") for p in v}
    return colors, attrs


def load_ui():
    theme = json.loads((JB / "ManyIslandsDark.theme.json").read_text())
    flat = {}

    def walk(node, prefix):
        for k, v in node.items():
            if isinstance(v, dict):
                walk(v, prefix + k + ".")
            else:
                flat[prefix + k] = v

    walk(theme["ui"], "")

    def resolve(value):
        while value in theme["colors"]:
            value = theme["colors"][value]
        return value

    return {k: resolve(v) for k, v in flat.items() if isinstance(v, str)}


def main():
    colors, attrs = load_scheme()
    ui = load_ui()
    default = attrs["TEXT"]["FOREGROUND"]
    pairs = []
    for role, key in SYNTAX.items():
        a, s = attrs[key], style(role)
        font = int(a.get("FONT_TYPE", 0))  # 1 bold, 2 italic
        pairs.append((role, key, (hexa(a.get("FOREGROUND", default)), bool(font & 2), bool(font & 1)),
                      (s.get("fg", hexa(default)), bool(s.get("italic")), bool(s.get("bold")))))
    for role, key in EDITOR.items():
        want = colors[key] if isinstance(key, str) else attrs[key[0]][key[1]]
        pairs.append((role, key, hexa(want), E(role)))
    for role, key in UI.items():
        pairs.append((role, key, hexa(ui[key]), U(role)))
    bad = [p for p in pairs if p[2] != p[3]]
    for role, key, want, have in bad:
        print(f"{role}: JetBrains {key} is {want}, spec has {have}", file=sys.stderr)
    print(f"{len(pairs) - len(bad)} of {len(pairs)} roles match", file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
