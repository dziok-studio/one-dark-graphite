#!/usr/bin/env python3
"""Generate the VS Code theme from spec/palette.json, and optionally package/install it.

Usage:
  python3 vscode/build.py              # write themes/one-dark-graphite-color-theme.json
  python3 vscode/build.py --check      # exit 1 if the committed theme file is out of date
  python3 vscode/build.py --vsix       # also build one-dark-graphite-<version>.vsix
  python3 vscode/build.py --install    # build the .vsix and install it in VSCodium and VS Code

Everything colour-related comes from the spec through role lookups. VS Code-specific
choices (which slot gets which role, TextMate scopes, semantic token names, alpha
for diff lines) live in the tables below. See spec/targets/vscode.md.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
THEME_FILE = HERE / "themes" / "one-dark-graphite-color-theme.json"

sys.path.insert(0, str(ROOT / "spec"))
import resolve
from roles import E, P, R, T, TRANSPARENT, U, style


def over(hex_color, alpha):
    """resolve.over() on the editor background.

    VS Code wants diff/merge line backgrounds translucent, while the spec gives the
    solid colour Rider shows; this keeps the visible result identical.
    """
    return resolve.over(hex_color, alpha, E("bg"))


# ---------------------------------------------------------------- workbench colours

def colors():
    c = {
        # base
        "foreground": U("text"),
        "descriptionForeground": U("text.muted"),
        "disabledForeground": U("text.disabled"),
        "errorForeground": U("text.error"),
        "focusBorder": U("focus.border"),
        "icon.foreground": U("icon"),
        "selection.background": U("list.selection"),
        "widget.shadow": U("shadow"),
        "widget.border": U("popup.border"),
        "sash.hoverBorder": U("focus.border"),
        "textLink.foreground": U("text.link"),
        "textLink.activeForeground": U("text.link"),
        "textPreformat.foreground": style("md.code")["fg"],
        "textBlockQuote.background": U("island.bg-inline"),
        "textBlockQuote.border": U("input.border"),
        "textCodeBlock.background": U("island.bg-inline"),
        "textSeparator.foreground": U("popup.border"),

        # frame: title bar, menus, activity bar, status bar
        "titleBar.activeBackground": U("titlebar.bg"),
        "titleBar.activeForeground": U("frame.fg"),
        "titleBar.inactiveBackground": U("titlebar.bg-inactive"),
        "titleBar.inactiveForeground": U("titlebar.fg-inactive"),
        "titleBar.border": U("frame.bg"),
        "commandCenter.background": U("frame.bg"),
        "commandCenter.foreground": U("frame.fg"),
        "commandCenter.border": U("input.border"),
        "commandCenter.inactiveBorder": U("popup.border"),
        "commandCenter.activeBackground": U("toolbar.hover"),
        "menu.background": U("popup.bg"),
        "menu.foreground": U("text"),
        "menu.selectionBackground": U("list.selection"),
        "menu.selectionForeground": U("list.selection.fg"),
        "menu.separatorBackground": U("popup.border"),
        "menu.border": U("popup.border"),
        "menubar.selectionBackground": U("toolbar.hover"),
        "activityBar.background": U("frame.bg"),
        "activityBar.foreground": U("accent.fg"),
        "activityBar.inactiveForeground": U("frame.fg-muted"),
        "activityBar.border": U("frame.bg"),
        "activityBar.activeBorder": TRANSPARENT,
        "activityBar.activeBackground": U("toolbar.selected"),
        "activityBarBadge.background": U("badge.bg"),
        "activityBarBadge.foreground": U("badge.fg"),
        "statusBar.background": U("statusbar.bg"),
        "statusBar.foreground": U("statusbar.fg"),
        "statusBar.border": U("statusbar.bg"),
        "statusBar.focusBorder": U("focus.border"),
        "statusBar.noFolderBackground": U("statusbar.bg"),
        "statusBar.noFolderBorder": U("statusbar.bg"),
        "statusBar.debuggingBackground": U("statusbar.debug.bg"),
        "statusBar.debuggingForeground": U("accent.fg"),
        "statusBar.debuggingBorder": U("statusbar.bg"),
        "statusBarItem.hoverBackground": U("toolbar.hover"),
        "statusBarItem.hoverForeground": U("text"),
        "statusBarItem.remoteBackground": U("accent"),
        "statusBarItem.remoteForeground": U("accent.fg"),
        "toolbar.hoverBackground": U("toolbar.hover"),
        "toolbar.activeBackground": U("toolbar.pressed"),
        "debugToolBar.background": U("popup.bg"),

        # islands: sidebar, panel, editor groups, tabs
        "sideBar.background": U("island.bg"),
        "sideBar.foreground": U("text"),
        "sideBar.border": U("island.separator"),
        "sideBarTitle.foreground": U("text"),
        "sideBarSectionHeader.background": U("island.bg"),
        "sideBarSectionHeader.foreground": U("text"),
        "sideBarSectionHeader.border": U("island.separator"),
        "panel.background": U("island.bg"),
        "panel.border": U("island.separator"),
        "panelTitle.activeForeground": U("text"),
        "panelTitle.inactiveForeground": U("text.muted"),
        "panelTitle.activeBorder": U("accent"),
        "panelSectionHeader.background": U("island.bg"),
        "editorGroup.border": U("island.separator"),
        "editorGroup.emptyBackground": U("island.bg"),
        "editorGroupHeader.tabsBackground": U("tab.bg"),
        "editorGroupHeader.tabsBorder": U("island.separator"),
        "editorGroupHeader.noTabsBackground": U("island.bg"),
        "tab.activeBackground": U("tab.active.bg"),
        "tab.activeForeground": U("tab.active.fg"),
        "tab.activeBorder": U("tab.active.underline"),
        "tab.activeBorderTop": TRANSPARENT,
        "tab.inactiveBackground": U("tab.bg"),
        "tab.inactiveForeground": U("tab.fg"),
        "tab.unfocusedActiveBackground": U("tab.active-unfocused.bg"),
        "tab.unfocusedActiveForeground": U("tab.active.fg"),
        "tab.unfocusedActiveBorder": U("tab.active-unfocused.underline"),
        "tab.unfocusedActiveBorderTop": TRANSPARENT,
        "tab.unfocusedInactiveForeground": U("text.secondary"),
        "tab.hoverBackground": U("tab.hover"),
        "tab.unfocusedHoverBackground": U("tab.hover"),
        "tab.border": U("tab.bg"),
        "tab.activeModifiedBorder": U("tab.modified"),
        "tab.inactiveModifiedBorder": U("tab.modified"),
        "tab.unfocusedActiveModifiedBorder": U("tab.modified"),
        "tab.unfocusedInactiveModifiedBorder": U("tab.modified"),

        # experimental "modern UI" layout: real islands. Its other slots default to the ones above.
        "surface.border": U("island.bg"),
        "modernActivityBar.border": U("frame.bg"),
        "modernActivityBarItem.activeBackground": U("toolbar.selected"),
        "modernActivityBarItem.activeForeground": U("accent.fg"),
        "modernEditorTab.activeBackground": U("tab.active.bg"),
        "modernEditorTab.activeHoverBackground": U("tab.active.bg"),
        "modernEditorTab.activeForeground": U("tab.active.fg"),
        "modernEditorTab.hoverBackground": U("tab.hover"),

        # lists and trees
        "list.activeSelectionBackground": U("list.selection"),
        "list.activeSelectionForeground": U("list.selection.fg"),
        "list.inactiveSelectionBackground": U("list.selection-inactive"),
        "list.inactiveSelectionForeground": U("list.selection.fg"),
        "list.hoverBackground": U("list.hover"),
        "list.hoverForeground": U("text"),
        "list.focusBackground": U("list.selection"),
        "list.focusOutline": TRANSPARENT,
        "list.highlightForeground": U("list.match"),
        "list.focusHighlightForeground": U("text.link"),
        "list.errorForeground": U("text.error"),
        "list.warningForeground": U("text.warning"),
        "list.dropBackground": U("list.selection"),
        "tree.indentGuidesStroke": U("tree.guide"),

        # inputs and buttons
        "input.background": U("input.bg"),
        "input.foreground": U("text"),
        "input.border": U("input.border"),
        "input.placeholderForeground": U("input.placeholder"),
        "inputOption.activeBorder": U("focus.border"),
        "inputOption.activeBackground": U("info.bg"),
        "inputValidation.errorBackground": U("error.bg"),
        "inputValidation.errorBorder": U("error.border"),
        "inputValidation.warningBackground": U("warning.bg"),
        "inputValidation.warningBorder": U("warning.border"),
        "inputValidation.infoBackground": U("info.bg"),
        "inputValidation.infoBorder": U("info.border"),
        "dropdown.background": U("input.bg"),
        "dropdown.listBackground": U("popup.bg"),
        "dropdown.border": U("input.border"),
        "checkbox.background": U("input.bg"),
        "checkbox.border": U("input.border"),
        "button.background": U("button.bg"),
        "button.foreground": U("button.fg"),
        "button.hoverBackground": U("button.hover"),
        "button.border": TRANSPARENT,
        "button.secondaryBackground": TRANSPARENT,
        "button.secondaryForeground": U("text"),
        "button.secondaryHoverBackground": U("button.secondary.hover"),
        "badge.background": U("badge.bg"),
        "badge.foreground": U("badge.fg"),
        "progressBar.background": U("accent"),
        "keybindingLabel.background": U("tooltip.bg"),
        "keybindingLabel.foreground": U("text"),
        "keybindingLabel.border": U("input.border"),
        "keybindingLabel.bottomBorder": U("input.border"),

        # popups
        "notifications.background": U("notification.bg"),
        "notifications.foreground": U("text"),
        "notifications.border": U("notification.bg"),
        "notificationToast.border": U("notification.bg"),
        "notificationCenterHeader.background": U("notification.bg"),
        "notificationLink.foreground": U("text.link"),
        "quickInput.background": U("popup.bg"),
        "quickInput.foreground": U("text"),
        "quickInputTitle.background": U("popup.bg"),
        "quickInputList.focusBackground": U("list.selection"),
        "pickerGroup.border": U("popup.border"),
        "pickerGroup.foreground": U("text.secondary"),
        "editorWidget.background": U("popup.bg"),
        "editorWidget.foreground": U("text"),
        "editorWidget.border": U("popup.border"),
        "editorSuggestWidget.background": E("completion.bg"),
        "editorSuggestWidget.border": U("popup.border"),
        "editorSuggestWidget.selectedBackground": E("completion.selected"),
        "editorSuggestWidget.highlightForeground": U("list.match"),
        "editorSuggestWidget.focusHighlightForeground": U("text.link"),
        "editorHoverWidget.background": E("docs.bg"),
        "editorHoverWidget.border": U("popup.border"),
        "editorMarkerNavigation.background": U("popup.bg"),
        "breadcrumbPicker.background": U("popup.bg"),
        "peekView.border": U("accent"),
        "peekViewEditor.background": E("docs.bg"),
        "peekViewEditor.matchHighlightBackground": E("search.match"),
        "peekViewResult.background": U("popup.bg"),
        "peekViewResult.selectionBackground": U("list.selection"),
        "peekViewResult.matchHighlightBackground": E("search.match"),
        "peekViewTitle.background": U("popup.bg"),

        # scrollbars
        "scrollbar.shadow": TRANSPARENT,
        "scrollbarSlider.background": U("scrollbar.thumb"),
        "scrollbarSlider.hoverBackground": U("scrollbar.thumb-hover"),
        "scrollbarSlider.activeBackground": U("scrollbar.thumb-hover"),

        # editor
        "editor.background": E("bg"),
        "editor.foreground": E("fg"),
        "editorCursor.foreground": E("caret"),
        "editor.lineHighlightBackground": E("current-line"),
        "editor.lineHighlightBorder": TRANSPARENT,
        "editor.selectionBackground": E("selection"),
        "editor.inactiveSelectionBackground": E("selection.inactive"),
        "editor.selectionHighlightBackground": E("selection.occurrence"),
        "editor.wordHighlightBackground": TRANSPARENT,
        "editor.wordHighlightBorder": E("word.read.border"),
        "editor.wordHighlightStrongBackground": E("word.write.bg"),
        "editor.findMatchBackground": E("search.current"),
        "editor.findMatchHighlightBackground": E("search.match"),
        "editor.findRangeHighlightBackground": P("ed-line/80"),
        "editor.rangeHighlightBackground": P("ed-line/80"),
        "editor.hoverHighlightBackground": E("current-line"),
        "editor.foldBackground": P("ed-fold/80"),
        "editor.snippetTabstopHighlightBorder": E("diagnostic.error")["fg"],
        "editorLink.activeForeground": E("ctrl-click"),
        "editorLineNumber.foreground": E("line-number"),
        "editorLineNumber.activeForeground": E("line-number.active"),
        "editorIndentGuide.background1": E("indent-guide"),
        "editorIndentGuide.activeBackground1": E("indent-guide.active"),
        "editorRuler.foreground": E("ruler"),
        "editorWhitespace.foreground": E("whitespace"),
        "editorCodeLens.foreground": E("codelens"),
        "editorBracketMatch.background": E("bracket.match.bg"),
        "editorBracketMatch.border": TRANSPARENT,
        # VS Code can only colour unmatched brackets' text, not give them a background
        "editorBracketHighlight.unexpectedBracket.foreground": E("vcs.deleted"),
        "editorInlayHint.foreground": E("inlay.fg"),
        "editorInlayHint.background": E("inlay.bg"),
        "editorInlayHint.parameterForeground": E("inlay.fg"),
        "editorInlayHint.parameterBackground": E("inlay.bg"),
        "editorInlayHint.typeForeground": E("inlay.fg"),
        "editorInlayHint.typeBackground": E("inlay.bg"),
        "editorUnnecessaryCode.opacity": "#00000088",
        "editorStickyScroll.background": E("bg"),
        "editorStickyScrollHover.background": E("current-line"),
        "editorGutter.background": E("gutter.bg"),
        "editorGutter.addedBackground": E("vcs.added"),
        "editorGutter.modifiedBackground": E("vcs.modified"),
        "editorGutter.deletedBackground": E("vcs.deleted"),
        "editorGutter.foldingControlForeground": E("codelens"),
        "editorError.foreground": E("diagnostic.error")["fg"],
        "editorWarning.foreground": E("diagnostic.warning")["fg"],
        "editorInfo.foreground": E("diagnostic.info")["fg"],
        "editorHint.foreground": E("diagnostic.hint")["fg"],
        "editorOverviewRuler.border": TRANSPARENT,
        "editorOverviewRuler.errorForeground": E("diagnostic.error")["fg"],
        "editorOverviewRuler.warningForeground": E("diagnostic.warning")["fg"],
        "editorOverviewRuler.infoForeground": E("diagnostic.info")["fg"],
        "editorOverviewRuler.addedForeground": E("vcs.added"),
        "editorOverviewRuler.modifiedForeground": E("vcs.modified"),
        "editorOverviewRuler.deletedForeground": E("vcs.deleted"),
        "editorOverviewRuler.findMatchForeground": E("search.stripe"),
        "editorOverviewRuler.wordHighlightForeground": E("word.read.stripe"),
        "editorOverviewRuler.wordHighlightStrongForeground": E("word.write.stripe"),
        "breadcrumb.background": E("breadcrumb.bg"),
        "breadcrumb.foreground": E("breadcrumb.fg"),
        "breadcrumb.focusForeground": E("breadcrumb.fg-active"),
        "breadcrumb.activeSelectionForeground": P("white"),
        "minimap.background": E("bg"),
        "minimap.selectionHighlight": E("selection"),

        # debugging: VS Code can't recolour text on the stopped line, so tint instead
        "editor.stackFrameHighlightBackground": P("ed-debug-line/40"),
        "editor.focusedStackFrameHighlightBackground": P("ed-debug-line/59"),
        "debugIcon.breakpointForeground": E("vcs.deleted"),
        "editor.inlineValuesForeground": E("debug.inline-value")["fg"],
        "editor.inlineValuesBackground": TRANSPARENT,

        # diff and merge
        "diffEditor.insertedLineBackground": over(E("diff.added"), 0x99),
        "diffEditor.removedLineBackground": over(E("diff.removed"), 0x99),
        "diffEditor.insertedTextBackground": over(E("diff.added.text"), 0xCC),
        "diffEditor.removedTextBackground": over(E("diff.removed.text"), 0xCC),
        "diffEditor.diagonalFill": E("indent-guide"),
        "merge.currentHeaderBackground": E("diff.added"),
        "merge.currentContentBackground": over(E("diff.added"), 0x99),
        "merge.incomingHeaderBackground": E("diff.modified"),
        "merge.incomingContentBackground": over(E("diff.modified"), 0x99),

        # source control
        "gitDecoration.addedResourceForeground": E("vcs.added"),
        "gitDecoration.modifiedResourceForeground": E("vcs.modified.file"),
        "gitDecoration.stageModifiedResourceForeground": E("vcs.modified.file"),
        "gitDecoration.deletedResourceForeground": E("vcs.deleted"),
        "gitDecoration.untrackedResourceForeground": E("vcs.untracked"),
        "gitDecoration.ignoredResourceForeground": E("vcs.ignored"),
        "gitDecoration.conflictingResourceForeground": E("vcs.conflict"),
        "gitDecoration.submoduleResourceForeground": T("cyan"),

        # terminal
        "terminal.background": T("bg"),
        "terminal.foreground": T("fg"),
        "terminal.selectionBackground": T("selection"),
        "terminalCursor.foreground": T("cursor"),
        "terminalCursor.background": T("cursor.text"),

        # misc
        "settings.headerForeground": U("text"),
        "settings.modifiedItemIndicator": U("tab.modified"),
        "welcomePage.tileBackground": U("popup.bg"),
        "walkThrough.embeddedEditorBackground": U("island.bg-inline"),
        "charts.foreground": E("fg"),
        "charts.red": T("red"),
        "charts.blue": T("blue"),
        "charts.yellow": T("yellow"),
        "charts.orange": E("vcs.modified"),
        "charts.green": T("green"),
        "charts.purple": T("magenta"),
    }
    for i in range(1, 7):
        c[f"editorBracketHighlight.foreground{i}"] = E(f"bracket.level.{i}")
    ansi = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]
    for name in ansi:
        c[f"terminal.ansi{name.capitalize()}"] = T(name)
        c[f"terminal.ansiBright{name.capitalize()}"] = T(f"bright-{name}")
    return c


# ---------------------------------------------------------------- TextMate rules
# (name, syntax role or "lang:role", scopes). Order matters: VS Code picks the most
# specific scope match, and among equals the later rule.

TOKEN_RULES = [
    ('Default text', 'text', []),
    ('Comments', 'comment', ["comment", "punctuation.definition.comment", "string.comment"]),
    ('Shebang', 'shebang', ["comment.line.shebang", "punctuation.definition.comment.shebang", "meta.shebang"]),
    ('Doc comment tags', 'comment.doc.tag', ["storage.type.class.jsdoc", "storage.type.class.javadoc", "keyword.other.documentation", "comment.block.documentation storage.type", "entity.name.tag.xml.documentation", "comment.documentation.name", "punctuation.definition.block.tag.jsdoc", "punctuation.definition.block.tag.javadoc", "comment.block.documentation keyword"]),
    ('Doc comment tag values', 'comment.doc.value', ["variable.other.jsdoc", "comment.block.documentation variable", "variable.parameter.javadoc", "entity.name.type.instance.jsdoc", "comment.documentation.attribute.name"]),
    ('TODO', 'comment.todo', ["keyword.todo", "comment.todo", "keyword.codetag.notation"]),
    ('Keywords', 'keyword', ["keyword", "storage.type", "storage.modifier", "keyword.control", "keyword.operator.new", "keyword.operator.expression", "keyword.operator.logical.python", "keyword.operator.wordlike", "keyword.operator.word", "keyword.operator.sizeof", "keyword.operator.typeof", "keyword.operator.instanceof", "keyword.operator.delete", "keyword.operator.in", "keyword.operator.of", "keyword.operator.is", "keyword.operator.as", "keyword.other.using", "keyword.other.import", "keyword.preprocessor", "meta.preprocessor", "punctuation.definition.directive", "storage.type.function.arrow", "variable.language.this", "variable.language.self", "variable.language.super", "variable.parameter.function.language.special.self", "variable.language.special.self", "variable.language.base", "keyword.type", "storage.type.primitive", "support.type.primitive", "keyword.other.unit"]),
    ('Primitive types are keywords, as in JetBrains', 'type.primitive', ["keyword.type.cs", "storage.type.primitive.java", "support.type.primitive.ts", "support.type.primitive.tsx", "support.type.builtin.ts", "support.type.builtin.tsx"]),
    ('Rust primitives are types', 'rust:type.primitive', ["entity.name.type.primitive.rust", "entity.name.type.numeric.rust", "storage.type.primitive.rust", "storage.type.numeric.rust", "storage.type.core.rust"]),
    ('Go builtin types: purple, not italic', 'go:type.primitive', ["storage.type.numeric.go", "storage.type.string.go", "storage.type.boolean.go", "storage.type.byte.go", "storage.type.rune.go", "storage.type.error.go", "storage.type.uintptr.go"]),
    ('Units in CSS numbers', 'number', ["keyword.other.unit"]),
    ('Operators', 'operator', ["keyword.operator", "punctuation.separator.key-value", "punctuation.accessor.optional", "keyword.operator.assignment", "keyword.operator.arithmetic", "keyword.operator.comparison", "keyword.operator.relational", "keyword.operator.logical", "keyword.operator.bitwise", "keyword.operator.ternary", "keyword.operator.spread", "keyword.operator.rest", "keyword.operator.type", "keyword.operator.null-coalescing", "keyword.operator.arrow"]),
    ('Punctuation: braces, brackets, commas', 'punctuation.brace', ["punctuation", "meta.brace", "punctuation.section", "punctuation.definition.block", "punctuation.definition.parameters", "punctuation.definition.arguments", "punctuation.definition.array", "punctuation.definition.dict", "punctuation.separator", "punctuation.terminator", "punctuation.accessor", "meta.delimiter"]),
    ('Parentheses and dots: plain text', 'punctuation.paren', ["meta.brace.round", "punctuation.parenthesis", "punctuation.definition.parameters", "punctuation.definition.arguments", "punctuation.section.parens", "punctuation.section.group", "punctuation.accessor", "punctuation.separator.dot", "punctuation.separator.period", "meta.delimiter.period"]),
    ('Semicolons', 'punctuation.semicolon', ["punctuation.semi", "punctuation.terminator.statement", "punctuation.terminator", "punctuation.separator.semicolon"]),
    ('Strings', 'string', ["string", "punctuation.definition.string", "string.quoted", "string.template", "string.interpolated", "string.unquoted.heredoc", "string.other.link"]),
    ('String escapes / format', 'string.escape', ["constant.character.escape", "constant.character.format", "string.regexp constant.character.escape", "constant.other.placeholder"]),
    ('Interpolation punctuation', 'string.interpolation', ["punctuation.definition.template-expression", "punctuation.section.embedded", "punctuation.definition.interpolation", "punctuation.section.interpolation"]),
    ('Interpolated expression content', 'string.interpolation.content', ["meta.template.expression", "meta.interpolation", "meta.embedded.line"]),
    ('Invalid escapes', 'string.escape.invalid', ["invalid.illegal.unrecognized-string-escape", "constant.character.escape.illegal"]),
    ('Regex', 'regex', ["string.regexp", "constant.character.character-class.regexp", "constant.other.character-class.regexp", "keyword.operator.quantifier.regexp", "punctuation.definition.group.regexp"]),
    ('Regex meta', 'regex.meta', ["keyword.control.anchor.regexp", "keyword.operator.or.regexp"]),
    ('Numbers, constants', 'constant', ["constant", "constant.numeric", "constant.language", "constant.other", "support.constant", "variable.other.constant.static", "variable.other.enummember", "entity.name.constant", "constant.other.symbol", "constant.language.boolean", "constant.language.null", "constant.other.caps"]),
    ('C# true, false, null', 'csharp:boolean', ["constant.language.boolean.true.cs", "constant.language.boolean.false.cs", "constant.language.null.cs"]),
    ('C# accessors', 'keyword.accessor', ["storage.type.accessor"]),
    ('Ruby constants', 'constant', ["variable.other.constant.ruby"]),
    ('Ruby symbols', 'symbol', ["constant.other.symbol.ruby", "constant.language.symbol"]),
    ('Functions', 'function', ["entity.name.function", "meta.function-call entity.name.function", "support.function", "meta.function-call.generic", "variable.function", "entity.name.method", "meta.method-call entity.name.function", "entity.name.function.macro", "support.function.macro", "entity.name.function.preprocessor", "support.function.builtin", "entity.name.command"]),
    ('Shell external commands', 'function.call', ["source.shell support.function", "source.shell entity.name.command", "source.fish support.function"]),
    ('Types, classes', 'type', ["entity.name.type", "entity.name.class", "entity.name.struct", "entity.name.enum", "entity.name.interface", "entity.other.inherited-class", "support.type", "support.class", "entity.name.type.class", "entity.name.type.module", "entity.name.type.parameter", "entity.name.type.type-parameter", "meta.return-type", "storage.type.java", "storage.type.generic", "new.expr entity.name.type", "entity.name.scope-resolution", "support.type.python"]),
    ('Namespaces, packages', 'namespace', ["entity.name.namespace", "entity.name.module", "entity.name.type.namespace", "entity.name.type.package"]),
    ('TypeScript and JavaScript namespaces', 'typescript:namespace', ["entity.name.type.module.ts", "entity.name.type.module.tsx", "entity.name.type.module.js"]),
    ('Python builtins', 'python:builtin', ["support.function.builtin.python", "support.type.python", "support.type.exception.python"]),
    ('Type aliases', 'type.alias', ["entity.name.type.alias", "entity.name.type.typedef"]),
    ('Annotations, attributes, decorators', 'annotation', ["meta.decorator", "entity.name.function.decorator", "punctuation.decorator", "storage.type.annotation", "meta.annotation", "punctuation.definition.annotation", "entity.name.type.attribute", "support.type.attribute", "punctuation.definition.decorator", "meta.attribute.rust"]),
    ('Python decorators', 'python:annotation', ["entity.name.function.decorator.python", "punctuation.definition.decorator.python"]),
    ('C and C++ macros', 'cpp:macro', ["entity.name.function.preprocessor.c", "entity.name.function.preprocessor.cpp"]),
    ('Annotation arguments', 'annotation.argument', ["meta.declaration.annotation variable.parameter", "meta.annotation-arguments"]),
    ('Fields, properties, members', 'field', ["variable.other.property", "variable.other.object.property", "support.variable.property", "variable.other.member", "entity.name.variable.field", "entity.name.variable.property", "meta.property.object", "variable.other.field", "entity.name.variable.member", "variable.object.property", "meta.attribute.python", "meta.class.body.java variable.other.definition.java"]),
    ('Global / special variables', 'variable.global', ["variable.other.global", "variable.other.readwrite.global", "variable.other.readwrite.instance", "variable.other.readwrite.class", "variable.other.normal.shell", "variable.other.special", "punctuation.definition.variable"]),
    ('Variables', 'variable', ["variable", "variable.other.readwrite", "variable.other.object", "entity.name.variable", "meta.definition.variable", "meta.method.body.java variable.other.definition.java"]),
    ('Parameters', 'parameter', ["variable.parameter", "meta.parameter", "entity.name.variable.parameter", "variable.parameter.function", "meta.function.parameters variable", "variable.other.block.ruby"]),
    ('Named / keyword arguments', 'argument.named', ["variable.parameter.function-call.python", "entity.name.variable.argument", "variable.other.named-argument"]),
    ('Labels', 'label', ["entity.name.label", "punctuation.definition.label"]),
    ('Java labels', 'java:label', ["entity.name.label.java"]),
    ('Rust lifetimes', 'lifetime', ["entity.name.type.lifetime", "storage.modifier.lifetime", "punctuation.definition.lifetime"]),
    ('Deprecated', 'deprecated', ["invalid.deprecated"]),
    ('Invalid', 'invalid', ["invalid", "invalid.illegal"]),
    ('HTML/XML tags', 'markup.tag', ["entity.name.tag", "meta.tag.sgml", "entity.name.tag.html", "entity.name.tag.xml", "support.class.component"]),
    ('Tag punctuation', 'markup.tag.punctuation', ["punctuation.definition.tag"]),
    ('Attributes', 'markup.attribute', ["entity.other.attribute-name"]),
    ('HTML attributes are italic', 'html:markup.attribute', ["text.html entity.other.attribute-name", "text.html.derivative entity.other.attribute-name"]),
    ('XML attributes / namespace', 'markup.attribute', ["text.xml entity.other.attribute-name", "entity.other.attribute-name.namespace", "entity.name.tag.namespace"]),
    ('HTML entities', 'markup.entity', ["constant.character.entity", "punctuation.definition.entity"]),
    ('CSS tag selectors', 'css.selector.tag', ["entity.name.tag.css", "entity.name.tag.scss", "entity.name.tag.less", "entity.name.tag.wildcard.css"]),
    ('CSS class selectors', 'css.selector.class', ["entity.other.attribute-name.class.css", "entity.other.attribute-name.class", "entity.other.attribute-name.parent-selector"]),
    ('CSS id selectors', 'css.selector.id', ["entity.other.attribute-name.id.css", "entity.other.attribute-name.id"]),
    ('CSS pseudo', 'css.selector.pseudo', ["entity.other.attribute-name.pseudo-class", "entity.other.attribute-name.pseudo-element"]),
    ('CSS properties', 'css.property', ["support.type.property-name.css", "support.type.property-name.scss", "support.type.property-name.less", "support.type.vendored.property-name", "support.type.property-name.media", "meta.property-name"]),
    ('CSS values', 'css.value', ["support.constant.property-value", "meta.property-value", "support.constant.font-name", "support.constant.media"]),
    ('CSS colors', 'css.color', ["constant.other.color", "support.constant.color", "constant.other.color.rgb-value"]),
    ('CSS functions', 'css.function', ["support.function.misc.css", "support.function.transform.css", "support.function.url.css", "support.function.calc.css"]),
    ('CSS at-rules, !important', 'css.at-rule', ["keyword.control.at-rule", "punctuation.definition.keyword.css", "keyword.other.important"]),
    ('CSS URLs', 'css.url', ["variable.parameter.url"]),
    ('SCSS/LESS variables', 'css.variable', ["variable.scss", "variable.other.less", "variable.declaration.less", "punctuation.definition.variable.scss"]),
    ('SCSS mixins', 'css.mixin', ["entity.name.function.mixin", "support.function.name.sass"]),
    ('JSON keys', 'data.key', ["support.type.property-name.json", "support.type.property-name.jsonc", "support.type.property-name.json5", "string.json support.type.property-name"]),
    ('JSON keywords', 'boolean', ["constant.language.json"]),
    ('YAML / TOML keys', 'data.key', ["entity.name.tag.yaml", "support.type.property-name.toml", "keyword.key.toml", "variable.other.key.toml"]),
    ('YAML values', 'string', ["string.unquoted.plain.out.yaml", "string.unquoted.block.yaml"]),
    ('YAML anchors', 'data.anchor', ["entity.name.type.anchor.yaml", "variable.other.anchor.yaml", "variable.other.alias.yaml", "punctuation.definition.anchor.yaml", "punctuation.definition.alias.yaml"]),
    ('INI sections', 'data.section', ["entity.name.section.group-title.ini", "punctuation.definition.entity.ini", "entity.name.section.toml", "support.type.property-name.table", "support.type.property-name.array.toml"]),
    ('Properties / INI keys', 'data.key.properties', ["keyword.other.definition.ini", "support.type.property-name.ini", "support.type.property-name.properties", "entity.name.key"]),
    ('Dockerfile instructions', 'dockerfile:keyword', ["keyword.other.special-method.dockerfile", "keyword.control.dockerfile"]),
    ('Gitignore', 'data.negation', ["keyword.operator.negation.ignore", "keyword.negation.ignore"]),
    ('Markdown headings', 'md.heading', ["markup.heading", "entity.name.section.markdown", "punctuation.definition.heading.markdown", "markup.heading.setext"]),
    ('Markdown inline code', 'md.code', ["markup.inline.raw", "markup.inline.raw.string.markdown", "punctuation.definition.raw.markdown", "markup.fenced_code.block.markdown punctuation.definition"]),
    ('Markdown link text', 'md.link.text', ["string.other.link.title.markdown", "string.other.link.description.markdown"]),
    ('Markdown URLs', 'md.link.url', ["markup.underline.link", "markup.underline.link.markdown", "markup.underline.link.image.markdown"]),
    ('Markdown bold', 'md.bold', ["markup.bold", "punctuation.definition.bold.markdown"]),
    ('Markdown italic', 'md.italic', ["markup.italic", "punctuation.definition.italic.markdown"]),
    ('Markdown strikethrough', 'md.strikethrough', ["markup.strikethrough"]),
    ('Markdown quotes', 'md.quote', ["markup.quote", "punctuation.definition.quote.begin.markdown"]),
    ('Markdown lists', 'md.list.marker', ["punctuation.definition.list.begin.markdown", "beginning.punctuation.definition.list.markdown"]),
    ('Markdown tables / separators', 'md.table.separator', ["punctuation.separator.table.markdown", "meta.separator.markdown", "punctuation.definition.table.markdown"]),
    ('Diff', 'diff.inserted', ["markup.inserted", "meta.diff.header.to-file", "punctuation.definition.inserted.diff"]),
    ('Diff deleted', 'diff.deleted', ["markup.deleted", "meta.diff.header.from-file", "punctuation.definition.deleted.diff"]),
    ('Diff changed', 'diff.changed', ["markup.changed", "meta.diff.range", "meta.diff.header"]),
    ('Log files', 'log.error', ["log.error", "markup.error"]),
    ('Log warnings', 'log.warning', ["log.warning", "markup.warning"]),
    ('Log info', 'log.info', ["log.info", "markup.info"]),
    ('Log debug', 'log.debug', ["log.debug"]),
    ('Log verbose', 'log.verbose', ["log.verbose", "log.constant"]),
    ('Java enum constants', 'java:enum.member', ["constant.other.enum.java"]),
    ('Regex character-class brackets', 'regex.bracket', ["punctuation.definition.character-class.regexp"]),
    ('Ruby local variables', 'ruby:variable', ["source.ruby variable.other.readwrite"]),
]


def textmate_settings(st):
    out = {}
    if "fg" in st:
        out["foreground"] = st["fg"]
    flags = [f for f in ("italic", "bold", "strikethrough") if st.get(f)]
    if "underline" in st:  # VS Code has no wavy underline
        flags.append("underline")
    out["fontStyle"] = " ".join(flags)
    return out


def token_colors():
    rules = []
    for name, ref, scopes in TOKEN_RULES:
        rule = {"name": name}
        if scopes:
            rule["scope"] = scopes
        rule["settings"] = textmate_settings(style(ref))
        rules.append(rule)
    return rules


# ---------------------------------------------------------------- semantic tokens
# Standard LSP token types plus the C# (Roslyn) names; "type:lang" selectors apply
# syntax-overrides.

SEMANTIC = {
    "namespace": "namespace",
    "namespace:typescript": "typescript:namespace",
    "namespace:typescriptreact": "typescript:namespace",
    "namespace:javascript": "typescript:namespace",
    "namespace:javascriptreact": "typescript:namespace",
    "type": "type",
    "class": "type",
    "struct": "type",
    "interface": "type",
    "enum": "type",
    "typeParameter": "type.parameter",
    "typeAlias": "type.alias",
    "builtinType": "rust:type.primitive",
    "enumMember": "enum.member",
    "enumMember:java": "java:enum.member",
    "enumMember:cpp": "cpp:enum.member",
    "type.defaultLibrary:go": "go:type.primitive",
    "function": "function",
    "method": "function",
    "macro": "macro",
    "macro:c": "cpp:macro",
    "macro:cpp": "cpp:macro",
    "parameter": "parameter",
    "variable": "variable",
    "variable.readonly": "variable",
    "variable.static": "variable.global",
    "variable.static.readonly": "variable.static.readonly",
    "variable.defaultLibrary": "variable.global",
    "property": "property",
    "property.readonly": "property",
    "property.static": "property",
    "field": "field",
    "event": "field",
    "decorator": "annotation",
    "decorator:python": "python:annotation",
    "label": "label",
    "keyword": "keyword",
    "selfKeyword": "keyword.self",
    "selfParameter": "keyword.self",
    "comment": "comment",
    "string": "string",
    "number": "number",
    "regexp": "regex",
    "operator": "operator",
    "lifetime": "lifetime",
    "*.deprecated": "deprecated",
    "const": "constant",  # rust-analyzer; it declares const as a kind of variable
    "variable.readonly:go": "constant",  # gopls: constants, true, false, nil
    "string.format:go": "string.escape",  # gopls: %s, %d; same as without it
    # Pylance; on a tie the later rule wins, so decorators come after builtins
    "variable.readonly:python": "constant",
    "builtinConstant:python": "constant",
    "variable.classMember:python": "property",
    "class.builtin:python": "python:builtin",
    "function.builtin:python": "python:builtin",
    "class.decorator:python": "python:annotation",
    "function.decorator:python": "python:annotation",
    # Ruby LSP: module names, and self as a kind of variable
    "namespace:ruby": "type",
    "variable.defaultLibrary:ruby": "keyword.self",
    "variable.defaultLibrary:erb": "keyword.self",
    "tomlTableKey": "data.key",
    "tomlArrayKey": "data.key",
    # C# (Roslyn)
    "constant": "constant",
    "constant.static": "constant",  # const fields; a constant is also a "variable", so variable.static would win
    "macro:csharp": "preprocessor",  # #if, #region and the like
    "markupAttributeValue": "string",  # Razor; the C# extension maps it to HTML entities
    "delegate": "type",  # the C# extension declares it as a kind of method
    "punctuation:csharp": "punctuation.semicolon",  # one token type for ; , : and brackets
    "constantName": "constant",
    "enumMemberName": "enum.member",
    "fieldName": "field",
    "propertyName": "property",
    "eventName": "field",
    "methodName": "function",
    "extensionMethodName": "function",
    "localName": "variable",
    "parameterName": "parameter",
    "className": "type",
    "recordClassName": "type",
    "structName": "type",
    "recordStructName": "type",
    "interfaceName": "type",
    "enumName": "type",
    "delegateName": "type",
    "namespaceName": "namespace",
    "typeParameterName": "type.parameter",
    "stringEscapeCharacter": "string.escape",
    "stringFormatItem": "string.format",
    "regexComment": "comment",
    "excludedCode": "code.inactive",
    "preprocessorKeyword": "preprocessor",
    "xmlDocCommentName": "comment.doc.tag",
    "xmlDocCommentAttributeName": "comment.doc.value",
    "xmlDocCommentDelimiter": "unused",
    "xmlDocCommentText": "comment",
}


def semantic_settings(st):
    out = {}
    if "fg" in st:
        out["foreground"] = st["fg"]
    # explicit flags so TextMate styles (e.g. keyword italics) never leak through
    for f in ("italic", "bold", "strikethrough"):
        out[f] = bool(st.get(f))
    out["underline"] = "underline" in st
    return out


# ---------------------------------------------------------------- output

def theme():
    return {
        "$schema": "vscode://schemas/color-theme",
        "$comment": "GENERATED by vscode/build.py from spec/palette.json. Do not edit by hand.",
        "name": R["name"],
        "type": R["variant"],
        "semanticHighlighting": True,
        "colors": colors(),
        "semanticTokenColors": {k: semantic_settings(style(v)) for k, v in SEMANTIC.items()},
        "tokenColors": token_colors(),
    }


def render():
    return json.dumps(theme(), indent=2) + "\n"


def build_vsix(pkg):
    out = HERE / f"{pkg['name']}-{pkg['version']}.vsix"
    subprocess.run(["npx", "--yes", "@vscode/vsce", "package", "--out", str(out)], cwd=HERE, check=True)
    return out


def main(argv):
    text = render()
    if "--check" in argv:
        current = THEME_FILE.read_text() if THEME_FILE.exists() else ""
        if current != text:
            print(f"{THEME_FILE.relative_to(ROOT)} is out of date; run vscode/build.py", file=sys.stderr)
            return 1
        print("up to date", file=sys.stderr)
        return 0
    THEME_FILE.write_text(text)
    print(f"wrote {THEME_FILE.relative_to(ROOT)}", file=sys.stderr)
    if "--vsix" in argv or "--install" in argv:
        pkg = json.loads((HERE / "package.json").read_text())
        vsix = build_vsix(pkg)
        print(f"wrote {vsix.relative_to(ROOT)}", file=sys.stderr)
        if "--install" in argv:
            clis = [cli for cli in ("codium", "code") if shutil.which(cli)]
            if not clis:
                sys.exit("neither codium nor code is on PATH")
            for cli in clis:
                print(f"installing with {cli}", file=sys.stderr)
                subprocess.run([cli, "--install-extension", str(vsix), "--force"], check=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
