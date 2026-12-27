// Checks the generated theme against the installed VS Code: every slot name must exist
// in the app, and sample code run through the app's own grammars must get the spec's colors.
//
//   ELECTRON_RUN_AS_NODE=1 "/Applications/Visual Studio Code.app/Contents/MacOS/Code" vscode/test.js
//
// shortcut: finds the app's files on macOS only, add the Linux path when someone tests there.
const fs = require("fs");
const path = require("path");

const app = path.join(path.dirname(process.execPath), "../Resources/app");
const oniguruma = path.join(app, "node_modules.asar/vscode-oniguruma");
const tm = require(path.join(app, "node_modules.asar/vscode-textmate"));
const onig = require(oniguruma);

const { palette } = JSON.parse(fs.readFileSync(path.join(__dirname, "../spec/palette.json")));
const themes = path.join(__dirname, "themes");
const theme = JSON.parse(fs.readFileSync(path.join(themes, fs.readdirSync(themes)[0])));

// scope, code, [text, palette color, "italic"?]. The first occurrence of the text is checked.
const CASES = [
  ["source.python", "print(x, arg)", ["print", "cyan"], ["x", "fg"], ["arg", "fg"]],
  ["source.python", "self.name", ["self", "purple", "italic"], ["name", "red"]],
  ["source.python", "@decorator", ["decorator", "yellow"]],
  ["source.cs", "class A { int count; void F(int arg) { var x = arg; } }",
    ["class", "purple", "italic"], ["A", "yellow"], ["int", "purple", "italic"], ["count", "red"],
    [";", "fg"], ["{", "fg-punct"], ["F", "blue"], ["arg", "orange"], ["x", "fg"], ["=", "cyan"]],
  ["source.cs", "using System.IO;", ["using", "purple", "italic"], ["System", "fg"], ["IO", "fg"]],
  ["source.cs", "class A { bool? P { get; set; } bool? F() { if (P == null) return true; return false; } }",
    ["get", "blue", "italic"], ["set", "blue", "italic"], ["null", "purple", "italic"], ["true", "purple", "italic"], ["false", "purple", "italic"]],
  ["source.go", "var ok = true", ["true", "orange"]],
  ["source.go", "package main", ["main", "fg"]],
  ["source.ts", "namespace Foo {}", ["Foo", "yellow"]],
  ["source.ts", "const s: string = `a ${b}`; // c",
    ["string", "purple", "italic"], ["`a", "green"], ["${", "red"], ["b", "fg"], ["c", "purple", "italic"], ["// c", "comment", "italic"]],
  ["source.rust", "fn f(n: i32, b: bool) { 1; }", ["i32", "yellow"], ["bool", "yellow"], [";", "fg"]],
  ["source.go", "func f(n int) {}", ["int", "purple"]],
  ["source.ruby", "MAX = 1; x = :sym", ["MAX", "orange"], ["x", "fg"], ["sym", "cyan"]],
  ["source.ruby", "a.each { |part| part }", ["part", "orange"]],
  ["source.java", "class A { int n = 1; void f() { int y = 1; } }", ["n = 1", "red"], ["y", "fg"]],
  ["source.cpp", "#define MAX 1", ["MAX", "orange"]],
  ["source.css", ".cls { width: 10px; }", ["cls", "orange-css"], ["width", "fg"], ["10", "orange"], [";", "fg"]],
  ["source.yaml", "key: &anc value", ["key", "red"], ["anc", "yellow"], ["value", "green"]],
  ["source.json", '{"key": true}', ["key", "red"], ["true", "orange"]],
  ["text.html.derivative", '<div class="x">', ["div", "red"], ["class", "orange", "italic"]],
  ["text.html.markdown", "# Title", ["Title", "cyan"]],
];

// what the app's built-in extensions define: grammars, and slots such as gitDecoration.*
function builtins() {
  const files = {};
  const slots = new Set();
  const root = path.join(app, "extensions");
  for (const dir of fs.readdirSync(root)) {
    const manifest = path.join(root, dir, "package.json");
    if (!fs.existsSync(manifest)) continue;
    const { grammars = [], colors = [] } = JSON.parse(fs.readFileSync(manifest)).contributes ?? {};
    for (const g of grammars) files[g.scopeName] = path.join(root, dir, g.path);
    for (const c of colors) slots.add(c.id);
  }
  return { files, slots };
}

async function main() {
  const errors = [];
  const { files, slots } = builtins();
  const workbench = fs.readFileSync(path.join(app, "out/vs/workbench/workbench.desktop.main.js"), "utf8");
  for (const slot of Object.keys(theme.colors))
    // slots built in loops (ansi colors, bracket levels) aren't in the bundle as one string
    if (!slots.has(slot) && !workbench.includes(`"${slot}"`) && !/^terminal\.ansi|\d$/.test(slot)) errors.push(`no such slot: ${slot}`);

  await onig.loadWASM(fs.readFileSync(path.join(oniguruma, "release/onig.wasm")).buffer);
  const registry = new tm.Registry({
    onigLib: Promise.resolve({
      createOnigScanner: (p) => new onig.OnigScanner(p),
      createOnigString: (s) => new onig.OnigString(s),
    }),
    loadGrammar: async (s) => (files[s] ? tm.parseRawGrammar(fs.readFileSync(files[s], "utf8"), files[s]) : null),
    theme: { settings: [{ settings: { foreground: theme.colors["editor.foreground"], background: theme.colors["editor.background"] } }, ...theme.tokenColors] },
  });
  const colorMap = registry.getColorMap();
  let checked = 0;
  for (const [scope, code, ...expected] of CASES) {
    const { tokens } = (await registry.loadGrammar(scope)).tokenizeLine2(code, null);
    for (const [text, color, italic] of expected) {
      const at = code.indexOf(text);
      let meta;
      for (let i = 0; i < tokens.length && tokens[i] <= at; i += 2) meta = tokens[i + 1];
      const got = [colorMap[(meta >>> 15) & 0x1ff].toLowerCase(), (meta >>> 11) & 1 ? "italic" : ""];
      const want = [palette[color], italic ?? ""];
      checked++;
      if (got.join() !== want.join()) errors.push(`${scope} "${text}" in ${code}: want ${want.join(" ")}, got ${got.join(" ")}`);
    }
  }
  errors.forEach((e) => console.error(e));
  console.error(errors.length ? `${errors.length} error(s)` : `ok: ${Object.keys(theme.colors).length} slots, ${checked} tokens`);
  process.exit(errors.length ? 1 : 0);
}

main().catch((e) => { console.error(e); process.exit(1); });
