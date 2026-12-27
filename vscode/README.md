# One Dark Graphite

One Dark syntax colors on a neutral graphite background, inside the frame-and-islands look of JetBrains' Islands Dark. For VS Code and VSCodium.

![Python code in One Dark Graphite](https://raw.githubusercontent.com/dziok-studio/one-dark-graphite/main/vscode/screenshots/python.png)

- Near-black, neutral gray surfaces (`#191a1c`) in a slightly lighter frame (`#26282c`)
- Italic keywords and comments
- Brackets colored by nesting depth
- Matching terminal, diff, Git and debugger colors

Install the extension, then pick **One Dark Graphite** in *Preferences: Color Theme*.

## Screenshots

Taken with the settings below and each language's own extension.

![TypeScript code in One Dark Graphite](https://raw.githubusercontent.com/dziok-studio/one-dark-graphite/main/vscode/screenshots/typescript.png)

![C# code in One Dark Graphite](https://raw.githubusercontent.com/dziok-studio/one-dark-graphite/main/vscode/screenshots/csharp.png)

![Go code in One Dark Graphite](https://raw.githubusercontent.com/dziok-studio/one-dark-graphite/main/vscode/screenshots/go.png)

## Recommended settings

A theme can't change the layout or fonts. The rounded islands with gaps between them come from a new, experimental VS Code layout. If you don't see them, turn on `modernUI` as below. The font is [JetBrainsMono Nerd Font](https://www.nerdfonts.com/font-downloads):

```jsonc
{
  "workbench.experimental.modernUI": true,
  "editor.fontFamily": "'JetBrainsMono Nerd Font', monospace",
  "editor.fontSize": 15,
  "editor.lineHeight": 1.2,
  "editor.fontLigatures": true
}
```

For plain brackets, set `"editor.bracketPairColorization.enabled": false`.

Some colors, such as Rust fields and C# attributes, need the language's own extension: the built-in grammars don't tell them apart.

## Credits

- Based on [One Dark Darker](https://github.com/lzxgh/OneDarkDarker) by Obelisk (MIT)
- Interface colors from Islands Dark in [IntelliJ IDEA](https://github.com/JetBrains/intellij-community), Copyright (C) JetBrains s.r.o. (Apache 2.0)
- Bracket colors from the [Rainbow Brackets](https://github.com/izhangzhihao/intellij-rainbow-brackets) defaults

Not affiliated with or endorsed by JetBrains.
