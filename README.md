# One Dark Graphite

A dark theme for [VS Code](vscode/README.md) and [Zed](zed/README.md): One Dark syntax colors on a neutral graphite background, inside the look of JetBrains' Islands Dark.

![Python code in One Dark Graphite, in VS Code](vscode/screenshots/python.png)

## How it works

Both themes are generated from one file, `spec/palette.json`. Don't edit the files in `themes/` by hand.

| Folder | Contents |
|---|---|
| `spec/` | The palette, its rules (`SPEC.md`) and notes per app (`targets/`) |
| `vscode/`, `zed/` | A generator and the finished extension for each app |
| `jetbrains/` | The JetBrains files the palette is based on |

```sh
python3 vscode/build.py --install   # build and install in VSCodium and VS Code (needs npx)
python3 zed/build.py --install      # build and copy to Zed's themes folder
```

## Checks

```sh
python3 spec/resolve.py --check       # the palette is valid
python3 spec/check_jetbrains.py       # the palette matches the JetBrains files
python3 vscode/build.py --check       # the generated themes are up to date
python3 zed/build.py --check
ELECTRON_RUN_AS_NODE=1 "/Applications/Visual Studio Code.app/Contents/MacOS/Code" vscode/test.js   # real grammars and slot names
```

## Publishing

VS Code Marketplace: raise `version` in `vscode/package.json`, push to `main`, then run the *Publish to VS Code Marketplace* workflow in GitHub Actions. It uses Trusted Publishing, so there is no token to store.

## License

[MIT](LICENSE). The files in `jetbrains/` keep their own licenses, which sit next to them: `OneDarkDarker.xml` by Obelisk (MIT) and `ManyIslandsDark.theme.json`, Copyright (C) JetBrains s.r.o. (Apache 2.0).

Not affiliated with or endorsed by JetBrains.
