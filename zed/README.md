# One Dark Graphite

One Dark syntax colors on a neutral graphite background, with the interface colors of JetBrains' Islands Dark. For Zed.

![Python code in One Dark Graphite](https://raw.githubusercontent.com/dziok-studio/one-dark-graphite/main/zed/screenshots/python.png)

Install the extension, then pick **One Dark Graphite** with *theme selector: toggle*.

## Screenshots

Taken with all the settings below.

![TypeScript code in One Dark Graphite](https://raw.githubusercontent.com/dziok-studio/one-dark-graphite/main/zed/screenshots/typescript.png)

![C# code in One Dark Graphite](https://raw.githubusercontent.com/dziok-studio/one-dark-graphite/main/zed/screenshots/csharp.png)

![Go code in One Dark Graphite](https://raw.githubusercontent.com/dziok-studio/one-dark-graphite/main/zed/screenshots/go.png)

## Recommended settings

A theme can't set fonts. The look it was made for uses [JetBrainsMono Nerd Font](https://www.nerdfonts.com/font-downloads), with brackets colored by nesting depth:

```jsonc
{
  "buffer_font_family": "JetBrainsMono Nerd Font",
  "buffer_font_size": 15,
  "buffer_line_height": { "custom": 1.2 },
  "colorize_brackets": true
}
```

For more exact colors, turn on semantic tokens. C# fields become red and Rust primitive types yellow, for example. This needs a language server that supports them.

```jsonc
{
  "semantic_tokens": "combined"
}
```

## Credits

- Based on [One Dark Darker](https://github.com/lzxgh/OneDarkDarker) by Obelisk (MIT)
- Interface colors from Islands Dark in [IntelliJ IDEA](https://github.com/JetBrains/intellij-community), Copyright (C) JetBrains s.r.o. (Apache 2.0)
- Bracket colors from the [Rainbow Brackets](https://github.com/izhangzhihao/intellij-rainbow-brackets) defaults

Not affiliated with or endorsed by JetBrains.
