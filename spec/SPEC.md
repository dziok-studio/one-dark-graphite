# One Dark Graphite: theme specification

This spec describes the theme independently of any application, so it can be ported to new apps quickly and consistently.

- **`palette.json`** holds every color and style. It is the source of truth. If this document and the JSON disagree, the JSON wins.
- **`resolve.py`** validates the JSON and prints it with every reference replaced by a plain hex value. Ports should read its output instead of resolving names themselves.
- **This document** explains the goal, what each section means, the rules a port must keep, and how to port to a new app.
- **`targets/<app>.md`** records how each finished port maps the roles, and what that app can't reproduce.

## 1. Goal and sources

**Goal: recreate the user's JetBrains Rider look in other apps.** Where Rider defines a color or style, use Rider's value. Depart from it only when the target app can't reproduce it, or when Rider defines nothing for something the target needs. Every such role is listed in its section's `$derived` array.

| Layer | Source file (in `../jetbrains/`) | Character |
|---|---|---|
| Editor and syntax | `OneDarkDarker.xml`, from the One Dark Darker plugin 1.4.0 by Obelisk (MIT, `OneDarkDarker.LICENSE`) | One Dark syntax colors, italic keywords and comments |
| The user's own edits | `overrides.icls`, copied from Rider's `colors/` settings folder | wins over the layer above: `#191a1c` background, matching bracket color |
| Bracket colors by depth | the Rainbow Brackets plugin 2026.2.4 (`colorSchemes/rainbow-color-default-darcula.xml` in its jar) | first six of its ten default colors |
| Names of modified files | Rider's built-in file status color, read from a screenshot (2026.3) | `#6897bb`; the scheme doesn't set it |
| Inherited editor defaults | Darcula, the parent scheme (`DefaultColorSchemesManager.xml` in intellij-community) | only matters where the layers above set nothing |
| Application chrome | `ManyIslandsDark.theme.json`, from intellij-community branch `263` (Apache 2.0, `ManyIslandsDark.LICENSE`), the same file Rider 2026.3 ships | `#191a1c` panels ("islands") on a lighter `#26282c` frame, blue `#3871e1` accent |

**To update from JetBrains:** replace these files with newer copies and run `python3 spec/check_jetbrains.py`. It lists every role that no longer matches.

In JetBrains, a child scheme that defines an attribute replaces all of the parent's settings for that attribute. Attributes the child never mentions keep the parent's values. An attribute with an empty value counts as defined and means default text. That's why semicolons and CSS property names are plain `fg`, not Darcula's colors.

## 2. `palette.json` format (formatVersion 2)

| Section | Contents | Needed by |
|---|---|---|
| `palette` | Named raw colors, the only place hex values are defined | everything |
| `font` | Editor font settings (fonts are often not themeable; see §6) | any app with a font setting |
| `ui` | Application chrome: frame, panels, lists, tabs, popups, inputs, buttons, status bar | IDEs, editors, desktop/toolkit themes |
| `editor` | Code-view surfaces: background, gutter, selection, search, guides, diagnostics, VCS, diff | anything that shows code |
| `syntax` | Highlighting roles with style flags | anything that highlights code |
| `syntax-overrides` | Per-language exceptions to `syntax`, keyed by language id | targets with per-language rules |
| `terminal` | 16 ANSI colors plus background, foreground, cursor and selection | terminals, TUIs, embedded terminals |

### Values

A color value is one of:

| Form | Example | Meaning |
|---|---|---|
| palette key | `"red"` | that palette color |
| palette key + alpha | `"ed-selection/80"` | the palette color with alpha byte `80` (hex, 00–ff) |
| literal hex | `"#3b5a45"` | used rarely, for one-off derived colors |
| `"inherit"` | | keep whatever color the content already has (terminal selection text) |

Values **always** point into `palette`, never at another role, even where a role name and a palette key share a word (`comment`, `accent`, `red`).

Style values, used in `syntax`, `syntax-overrides` and a few `editor` roles, are objects:

```json
{ "fg": "<color>", "bg": "<color>", "italic": true, "bold": true, "strikethrough": true,
  "underline": { "style": "straight" | "wavy", "color": "<color>" } }
```

- A missing `fg` means "inherit the default text color". For example, `label` is bold with the normal text color.
- A missing flag means false.
- Keys starting with `$` are comments. The exception is `$derived`, which lists that section's roles that don't come from the JetBrains sources.

### Alpha

Use the `#rrggbbaa` values as given where the target supports alpha. Where it doesn't, run `resolve.py --blend`, which flattens alpha onto the editor background `#191a1c`. For hover and pressed colors on chrome, blend onto the surface underneath instead, usually `ui-frame`.

### Role names

Names are dotted and go from general to specific (`function` → `function.call`). If a target can't tell the specific role apart, use the general one.

### Versions

`formatVersion` changes when the structure changes. `version` is the theme's own version.

## 3. Design rules

Ports must keep these. They define what makes the theme look like itself.

1. **Two surface levels.** Content surfaces (editor, sidebar, panels, terminal, inputs) use `island.bg` `#191a1c`. Chrome around them (title bar, tool or activity bar, status bar, popups) uses `frame.bg` `#26282c`. Separators between islands use the frame color, which approximates the gaps between Islands panels. Apps that support margins and rounded corners can draw real gaps instead.
2. **Chrome is lighter than content.** This reverses the usual dark theme. Never make sidebars or panels darker than the editor.
3. **The gutter, minimap and terminal background match the editor**, `#191a1c`.
4. **Each blue has one job.**
   - `accent` `#3871e1`: interactive chrome (focus, primary buttons, active indicators).
   - `ui-selection` `#2a4371`: list selection.
   - `ed-caret` `#528bff`: the caret.
   - Syntax `blue` `#61afef`: code, plus the hint diagnostic and ANSI blue.
5. **Popups that show code use the editor scheme's colors**: completion `#21252b`, documentation and hover `#1e2227`. Menus, the command palette and the find box use `popup.bg` `#26282c`. Plain tooltips use `tooltip.bg` `#33353b`.
6. **Font styles are exactly the ones in the JSON.** The italic, bold, underline and strikethrough flags are complete. Don't add any. The main italics are keywords (including C#/Java primitive types and `this`/`self`), comments, annotations (but not Python decorators), type aliases and HTML attributes.
7. **Primitive types follow Rider per language**: purple italic like keywords by default (C#, Java, TypeScript), yellow in Rust, purple without italic in Go.
8. **Brackets are colored by nesting depth**, as the user has in Rider through the Rainbow Brackets plugin: `editor` roles `bracket.level.1` (outermost) to `bracket.level.6`. Where the app can't do that, or the user turns it off, braces and brackets are `fg-punct` and parentheses plain `fg`. Commas are always `fg-punct`, dots and semicolons plain `fg`.
9. **Local variables are plain** `fg`. Only fields and properties (red), parameters (orange) and globals (red) are colored. `const` locals stay plain. Only static read-only constants are orange. Ruby local variables are the exception (orange).
10. **Search and occurrence highlights are fills, not borders.** Rider gives them a background only. The bright blues `ed-search-stripe` and `ed-write-stripe` are scrollbar markers. The read occurrence (other uses of the word under the caret) is the one exception: a `fg-punct` box with no fill.

## 4. Color reference

### Syntax hues

| Hue | Hex | Used for |
|---|---|---|
| purple | `#c678dd` | keywords, primitive types, C# `true`/`false`/`null`, `self`/`this`, doc tags, regex meta, markdown URLs, INI sections |
| blue | `#61afef` | functions, methods, macros, C# accessors (`get`, `set`), CSS id selectors and functions, Dockerfile instructions |
| yellow | `#e5c07b` | types, classes, constructor calls, TypeScript namespaces, type parameters, annotations, Rust primitives |
| red | `#e06c75` | fields, properties, globals, tags, JSON/YAML keys, string interpolation delimiters |
| orange | `#d19a66` | numbers, constants, booleans, enum members, parameters, attributes, CSS values, `.properties` keys, C and C++ macros |
| green | `#98c379` | strings, markdown code and link text, Java enum constants |
| cyan | `#56b6c2` | operators, escapes, regex, symbols, CSS colors and pseudo-classes, markdown headings, Python builtins |
| fg | `#abb2bf` | default text, local variables, parentheses, dots, semicolons, CSS property names |
| fg-punct | `#9da5b4` | braces, brackets, commas, tag punctuation, active line number |
| comment | `#7f848e` | comments (italic), unused and deprecated code, inlay hints |
| inactive-code | `#536c46` | `#if`-excluded code (italic) |
| error / warning | `#f44747` / `#ff8c00` | diagnostics, invalid code, TODO |

### Surfaces, light to dark

| Hex | Role |
|---|---|
| `#40434a` | input and control borders |
| `#33353b` | popup borders, tooltips, inactive selection, notifications, tree guides |
| `#26282c` | frame, popups, status bar, title bar |
| `#212326` | inline panels, alternate list rows |
| `#21252b` / `#1e2227` | completion list / documentation and hover |
| `#191a1c` | editor, sidebar, panels, terminal, gutter, inputs |

### Terminal

The JetBrains console palette is too dark on `#191a1c` (its white is `#646a73`). So the terminal is derived from the editor palette, as the user decided:

| Slot | Normal | Bright |
|---|---|---|
| black | `#3f4451` | `#7f848e` (comment gray, 4.6:1 contrast, readable dim text) |
| red, green, yellow, blue, magenta, cyan | the syntax hues | the same hues mixed 20% toward white |
| white | `#abb2bf` (fg) | `#d7dae0` |

The cursor is `#528bff` with `#191a1c` text under it. Selection is `#404859` and keeps the text's own color. Bold text is not brightened.

## 5. Porting procedure

1. **Run `python3 spec/resolve.py --check`** and `python3 spec/check_jetbrains.py`, and fix any errors before starting. Then generate a resolved copy (`resolve.py > resolved.json`, or `--blend` for targets without alpha).
2. **Find the target's theme format** and list every slot it supports. Prefer an official template or the default theme's full source, so no slot is overlooked.
3. **Map each slot to a role by meaning, not by name.** A "sidebar" in one app may be a "panel" or "pane" in another. Apply `syntax-overrides` where the target can scope rules by language.
4. **Fill slots the spec doesn't cover** with the derivation rules below. Don't invent new hues. If the slot will matter for other targets too, add it to `palette.json` as a role, list it in `$derived`, and re-run the check.
5. **Where the target can't reproduce a role** (no backgrounds on bracket matches, no per-text foreground on the debug line, and so on), choose the nearest approximation and record it in `targets/<app>.md`.
6. **Write a generator**, not a hand-made file. Copy the pattern of `vscode/build.py`: look up roles through `spec/roles.py`, keep the target's slot → role table in the script, write the target file, and support `--check`.
7. **Verify** against the checklist (section 7) using a real sample file per language: C#, TypeScript, Python, Rust, Go, JSON, YAML, CSS, Markdown, a shell script and a diff.
8. **Add `targets/<app>.md`** (format, generator or manual steps, non-obvious mappings, limitations), and add a row to the table in section 8.

### Deriving slots the spec doesn't name

| Missing slot kind | Use |
|---|---|
| Hover on any surface | `list.hover` for lists, `toolbar.hover` for buttons, tabs and toolbars |
| Pressed or active state | `toolbar.pressed` |
| A less important text variant | one step down: `text` → `text.muted` → `text.secondary` → `text.disabled` |
| A border around something on `island.bg` | `island.separator`; around something on `frame.bg`, use `popup.border` |
| A color-coded tint (badge, highlight) | the matching syntax hue at alpha `1a`–`30` |
| Anything else | `fg` on `ed-bg`; note it as an open question in the target's notes |

## 6. Deviations from JetBrains

All decided; don't change them without asking the user.

- **Terminal palette** is derived from the editor palette instead of the JetBrains console colors (§4).
- **Gutter** uses the editor background. The scheme stores `#23272e`, but Rider's new UI and Islands' own scheme (`GUTTER_BACKGROUND 191A1C`) use the editor background.
- **No real islands** in apps without rounded panels or margins. Frame-colored separators stand in for the gaps. VS Code's experimental `workbench.experimental.modernUI` layout does draw them.
- **Markdown bold, italic, quote and list marker** styles are not in the scheme; they come from common editor conventions.
- **Fonts** are often not themeable. Apply the `font` section in the app's own settings, and explain how in the target's README.

Everything else listed in a `$derived` array exists because Rider defines nothing for it, not because Rider was overridden.

## 7. Verification checklist

- [ ] Editor, gutter, minimap and terminal background are all `#191a1c`, with no visible seams.
- [ ] Chrome (title, status, tool bars) is the lighter `#26282c`. Sidebars and panels are not darker than the editor.
- [ ] Keywords and comments are italic. In C#, `int` and `string` are purple italic; in Rust, `i32` is yellow. Class names are yellow and not italic.
- [ ] Nested brackets go gold `#e8ba36`, green `#54a857`, blue `#359ff4` from the outside in. With bracket coloring off, braces and brackets are `#9da5b4` and parentheses plain. Commas are `#9da5b4`, semicolons plain.
- [ ] Fields are red, parameters orange, locals plain, function calls blue.
- [ ] Current line `#2c313c` is visible, and the selection `#404859` stands out against it.
- [ ] Search matches and write occurrences are fills with no border. Read occurrences are a box outline.
- [ ] Errors have a `#f44747` and warnings a `#ff8c00` wavy underline. VCS gutter marks: added green, modified orange, deleted red.
- [ ] Diffs: added lines `#2d4134`, removed lines gray `#353c46`, modified `#2c4957`.
- [ ] Focus rings and primary buttons are `#3871e1`. Badges are gray `#73767c` with black text. List selection is `#2a4371`.
- [ ] Completion popup is `#21252b`, documentation popup `#1e2227`, menus and palette `#26282c`, tooltips `#33353b`.
- [ ] In the terminal, `ls --color`, `git log --oneline --graph` and `git diff` are readable, including bright-black text.

## 8. Targets

| App | Status | Location | Notes |
|---|---|---|---|
| JetBrains Rider | source | `../jetbrains/` | One Dark Darker editor scheme plus the stock Islands Dark UI |
| VS Code / VSCodium | done (generated) | `../vscode/` | `vscode/build.py`; see `targets/vscode.md` |
| Zed | done (generated), not in its store yet | `../zed/` | `zed/build.py`; see `targets/zed.md` |

Suggested target types and which sections each needs:

| Target type | Examples | Sections |
|---|---|---|
| Terminal emulator | Kitty, Alacritty, WezTerm, Konsole, foot, Ghostty | `terminal`, `font` |
| Code editor | Sublime Text, Neovim, Helix, Kate | `editor`, `syntax`, `syntax-overrides`, `ui`, `terminal` (Neovim/Helix also use `ui.mode.*`) |
| CLI highlighter or pager | bat, delta, fzf, lazygit, btop | `syntax` (bat uses tmTheme), `editor.diff.*`, `terminal`, `ui.accent` |
| Desktop or toolkit | KDE color scheme, GTK, Firefox | `ui` only, with editor colors for text views |
